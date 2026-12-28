"""Offline transparent PNG and legacy workflow checks for both Low Price NB3 nodes."""

import io
import json
from contextlib import ExitStack
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import Mock, patch

import torch
from PIL import Image

from nov08_fixture import api, module

artifacts = module("image_artifacts")
standard = module("dec06_low_price_nodes")
discount = module("dec10_low_price_nodes")
concurrent = module("ComflyConcurrent")
registry = module("Comfly").NODE_CLASS_MAPPINGS
keys = (standard.KEYS["nb3"], discount.KEYS[2])
config = {"base_url": api.DEFAULT_BASE_URL, "api_key": "unit-test"}
url = "https://example.org/image.png"


def encoded(alpha=(0, 127, 255), fmt="PNG"):
    image = Image.new("RGB", (3, 1), (12, 28, 240))
    if alpha is not None:
        image.putalpha(Image.frombytes("L", image.size, bytes(alpha)))
    stream = io.BytesIO()
    image.save(stream, format=fmt)
    return stream.getvalue()


class BananaBackgroundTests(TestCase):
    def setUp(self):
        stack = ExitStack()
        self.addCleanup(stack.close)
        self.folder = Path(stack.enter_context(TemporaryDirectory()))
        stack.enter_context(patch.object(artifacts, "output_target", return_value=(self.folder, self.folder / "banana")))
        self.download = stack.enter_context(patch.object(artifacts, "get_media_response"))
        self.upload = stack.enter_context(patch.object(api, "upload_media", return_value="https://example.org/reference.png"))
        self.submit = stack.enter_context(patch.object(api, "submit_image_task", return_value=("unit", {})))
        stack.enter_context(patch.object(api, "poll_image_task", return_value={"data": {"result_url": url}}))
        self.legacy = stack.enter_context(patch.object(api, "download_image", return_value=torch.ones(1, 1, 3, 3)))
        self.serve(encoded())

    def serve(self, data):
        response = Mock(headers={"Content-Length": str(len(data))})
        response.iter_content.return_value = [data]
        self.download.return_value = response

    def test_legacy_widgets_and_payload(self):
        self.serve(encoded(None))
        for key in keys:
            cls = registry[key]
            proxy = concurrent.CONCURRENT_NODE_CLASS_MAPPINGS["ComflyConcurrent_" + key + "_Submit"]
            spec = cls.INPUT_TYPES()
            self.assertEqual(proxy.INPUT_TYPES(), spec)
            tail = ["skip_error", "seed", "image_urls", "background"] if key == keys[0] else ["skip_error", "seed", "background"]
            self.assertEqual(list(spec["optional"])[-len(tail):], tail)
            widget = spec["optional"]["background"]
            self.assertEqual(widget[0], ["opaque", "transparent"])
            self.assertEqual(widget[1]["default"], "opaque")
            self.assertEqual(cls.RETURN_NAMES, ("image", "image_url", "task_id", "response", "mask", "local_path"))
            opts = {"prompt": "bell", "resolution": "1K"}
            legacy, _ = cls.plan(opts, True)
            self.assertNotIn("background", legacy)
            self.assertEqual(legacy, cls.plan(dict(opts, background="opaque"), True)[0])
            self.assertEqual(cls.plan(dict(opts, resolution="8k", background="transparent"), True)[0],
                             dict(legacy, resolution="8K", background="transparent"))
            self.assertIs(cls.VALIDATE_INPUTS(prompt=None, background=None), True)
            with self.assertRaisesRegex(ValueError, "background"):
                proxy().submit(prompt="bell", background="auto")
            out = cls().execute(**opts, api_config=config)["result"]
            self.assertEqual(self.submit.call_args.args[0], legacy)
            self.assertEqual(out[0].shape, (1, 1, 3, 3))
            self.assertEqual(out[4].shape, (1, 1, 3))
            self.assertFalse(out[4].any())
            self.assertEqual(out[5], "")
        self.legacy.assert_called_once_with(url)

    def test_rgba_and_mask_on_direct_and_concurrent_paths(self):
        for key, model in zip(keys, (standard.NB3_MODEL, discount.NB3)):
            for parallel in (False, True):
                args = dict(api_config=config, prompt="bell", image1=torch.zeros(1, 12, 12, 3),
                            background="transparent", seed=321, aspect_ratio="1:1")
                if parallel:
                    proxy = concurrent.CONCURRENT_NODE_CLASS_MAPPINGS["ComflyConcurrent_" + key + "_Submit"]
                    ticket, = proxy().submit(**args)
                    out = ticket.future.result(timeout=15)
                    collected = concurrent.ComflyConcurrentImageAwait().wait_all("fail_fast", task_1=ticket)
                    self.assertTrue(torch.equal(collected[0], out["result"][0]))
                else:
                    out = registry[key]().execute(**args)
                image, link, task, response, mask, path = out["result"]
                self.assertEqual(image.shape, (1, 1, 3, 4))
                self.assertEqual((image[..., 3] * 255).round().tolist(), [[[0, 127, 255]]])
                self.assertTrue(torch.allclose(mask, torch.tensor([[[1., 128/255, 0.]]])))
                self.assertEqual(Path(path).read_bytes(), encoded())
                self.assertEqual(out["ui"]["images"][0]["filename"], Path(path).name)
                self.assertEqual((link, task, json.loads(response)["data"]["result_url"]), (url, "unit", url))
                self.assertEqual(self.submit.call_args.args[0], dict(model=model, prompt="bell", resolution="1K",
                    aspect_ratio="1:1", images=[self.upload.return_value], background="transparent"))
                self.assertFalse(self.submit.call_args.kwargs["retry_server_errors"])
        self.assertEqual((self.upload.call_count, self.submit.call_count, self.download.call_count), (4, 4, 4))
        self.legacy.assert_not_called()

    def test_wrong_format_or_opaque_png_never_published(self):
        for key in keys:
            for data in (encoded(None), encoded((255, 255, 255)), encoded(None, "JPEG")):
                self.serve(data)
                args = dict(prompt="bell", api_config=config, background="transparent")
                with self.assertRaisesRegex(standard.Error, "transparent"):
                    registry[key]().execute(**args)
                values = registry[key]().execute(**args, skip_error=True)["result"]
                self.assertEqual(len(values), 6)
                self.assertEqual(values[4].shape, values[0].shape[:3])
                self.assertEqual(values[5], "")
        self.assertFalse(list(self.folder.iterdir()))

    def test_reference_order_and_existing_limit(self):
        body, refs = standard.NanoBanana3.plan(dict(prompt="bell", image_urls=url, image1=1,
                                                   background="transparent"), True)
        self.assertEqual(body["images"], [url])
        self.assertEqual(refs, [("image1", 1)])
        for key in keys:
            cls = registry[key]
            values = {f"image{i}": i for i in range(1, 15)}
            self.assertEqual(len(cls.plan(dict(values, prompt="bell", background="transparent"), True)[1]), 14)
            self.assertEqual(sum(n.startswith("image") and n[5:].isdigit() for n in cls.INPUT_TYPES()["optional"]), 14)

    def test_new_workflows_save_primary_image(self):
        folder = Path(__file__).resolve().parents[1] / "workflow"
        for key, name in zip(keys, ("zhenzhen-image-nb-3-transparent-lowprice", "zhenzhen-image-nb-3-lowprice-transparent")):
            doc = json.loads((folder / (name + ".json")).read_text("utf8"))
            cfg, node, save = doc["nodes"]
            self.assertEqual(cfg["widgets_values"], ["seedance_low_price", "", "", False])
            self.assertEqual(node["type"], key)
            self.assertEqual(node["widgets_values"][-1], "transparent")
            self.assertEqual([x["name"] for x in node["outputs"]], list(registry[key].RETURN_NAMES))
            self.assertEqual(save["type"], "SaveImage")
            self.assertEqual(doc["links"][-1][1:], [node["id"], 0, save["id"], 0, "IMAGE"])
