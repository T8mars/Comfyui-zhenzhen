"""Offline contract, registration and transport regressions for the January additions."""

import json
import tempfile
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch

import torch
from nov08_fixture import module

spec = module("jan01_contracts")
nodes = module("jan01_low_price_nodes")
base = module("nov21_low_price_nodes")
mj = module("midjourney_low_price_nodes")
Error = spec.Error


class JanuaryContracts(TestCase):
    def test_catalog_and_workflow_models(self):
        registry = module("Comfly").NODE_CLASS_MAPPINGS
        root = Path(__file__).resolve().parents[1] / "workflow"
        ids = []
        for key, options, _, _ in nodes.CATALOG:
            cls = registry[key]
            cls.GET_SCHEMA()
            for model in options if isinstance(options, tuple) else [options]:
                ids.append(model)
                g = json.loads((root / (model + "-lowprice.json")).read_text(encoding="utf8"))
                self.assertEqual(g["nodes"][0]["widgets_values"], ["seedance_low_price", "", "", False])
                self.assertEqual(g["nodes"][1]["type"], key)
                self.assertEqual(g["nodes"][1]["widgets_values"][0], model)
                self.assertIn(model, cls.INPUT_TYPES()["required"]["model"][1]["options"])
        self.assertEqual(len(set(ids)), 15)
        self.assertTrue({key for key, *_ in nodes.CATALOG}.isdisjoint(module("dec20_low_price_nodes").KEYS))

    def test_legacy_mj_default_and_v9(self):
        node = mj.Comfly_midjourney_lowprice()
        opt = node.INPUT_TYPES()["optional"]
        self.assertEqual(list(opt)[-3:], ["skip_error", "thinking", "personalize"])

        def imagine(**v):
            return node._build_payload("midjourney-imagine", {}, **{"prompt": "A pine tree", **v})

        self.assertNotIn("thinking", imagine(version="8.2", thinking=True))
        self.assertEqual(imagine(niji=True)["version"], "8")
        for speed in ("unset", "turbo", "fast"):
            payload = imagine(
                version="9",
                speed=speed,
                thinking=True,
                hd=True,
                size="4:1",
                sref="random 123",
                personalize="abc",
            )
            self.assertEqual(
                payload,
                dict(
                    prompt="A pine tree",
                    version="9",
                    thinking=True,
                    hd=True,
                    size="4:1",
                    speed="fast",
                    sref="random 123",
                    personalize="abc",
                ),
            )
        self.assertTrue(imagine(prompt="a --v 9", thinking=True)["thinking"])
        self.assertEqual(imagine(extra="--version 9")["speed"], "fast")
        for invalid in [
            dict(speed="relax"),
            dict(extra="--q 2"),
            dict(extra="--ar 5:1 --hd"),
            dict(size="1:5", hd=True),
            dict(draft=True),
            dict(niji=True),
            dict(quality="1"),
            dict(cw=0),
            dict(dw=1),
            dict(cref="https://example.org/1.png"),
            dict(stop=90),
            dict(prompt="abc --v 8.2"),
            dict(prompt="x --niji 8"),
        ]:
            with self.subTest(invalid), self.assertRaisesRegex(Error, "V9"):
                imagine(version="9", **invalid)
        self.assertIn("V9", node.VALIDATE_INPUTS(operation="midjourney-edits", version="9", strict=True))

    def test_v9_before_upload(self):
        with patch.object(mj.Comfly_midjourney_lowprice, "_collect_materials") as upload:
            with self.assertRaisesRegex(Error, "V9"):
                mj.Comfly_midjourney_lowprice()._execute_inner(
                    "midjourney-imagine", None, dict(version="9", speed="relax")
                )
            upload.assert_not_called()

    def test_image_modes_and_order(self):
        values = dict(
            model=spec.QWEN[1],
            prompt="a",
            n=6,
            size_mode="custom",
            height=2048,
            width=512,
            prompt_extend=False,
            force_rgba=True,
            seed=0,
            image10=object(),
            image2=object(),
        )
        body, refs = spec.image_plan(values, True)
        self.assertEqual(body["size"], "512*2048")
        self.assertEqual([i for i, _ in refs], [2, 10])
        self.assertEqual(
            body["metadata"],
            dict(prompt_extend=False, enable_thinking=True, force_rgba=True, consistent_edit=False, seed=0),
        )
        for extra in [
            dict(image11=1),
            dict(model=spec.QWEN[0]),
            dict(consistent_edit=True),
            dict(n=7),
            dict(width=511),
            dict(seed=2147483648),
            dict(prompt="a" * 3001),
        ]:
            with self.assertRaises(Error):
                spec.image_plan({**values, **extra}, True)
        body, _ = spec.image_plan(
            dict(prompt="a", size_mode="ratio", ratio="3:4", resolution="2k", seed=-1), True
        )
        self.assertNotIn("size", body)
        self.assertNotIn("seed", body["metadata"])
        self.assertEqual(body["metadata"]["resolution"], "2k")

    def test_image_batch_preserves_all_masks(self):
        urls = ["https://example.com/a.png", "https://example.com/b.png"]
        results = [
            (torch.full((1, 2, 2, 4), i), torch.full((1, 2, 2), i), "out" + str(i), {}) for i in range(2)
        ]
        with (
            patch.object(nodes.api, "submit_image_task", return_value=("id", {})) as submit,
            patch.object(nodes.api, "poll_image_task", return_value={}),
            patch.object(nodes.api, "extract_image_urls", return_value=urls),
            patch.object(nodes, "download_original", side_effect=results),
        ):
            row = nodes.Qwen35().run(({"model": spec.QWEN[0]}, []), {}, lambda v: None)["result"]
        self.assertEqual(row[0].shape, (2, 2, 2, 3))
        self.assertEqual(row[4][:, 0, 0].tolist(), [0, 1])
        self.assertEqual(row[5], "out0\nout1")
        self.assertFalse(submit.call_args.kwargs["retry_server_errors"])

    def test_asr_and_speech(self):
        plan = spec.speech_plan(dict(text="test", response_format="mp3"), True)
        self.assertEqual(plan, dict(model=spec.TTS, input="test", response_format="mp3", speed=1))
        for opts in [dict(text="x" * 2001), dict(text="x", speed=0), dict(text="x", response_format="pcm")]:
            with self.assertRaises(Error):
                spec.speech_plan(opts, True)
        node = module("Comfly").NODE_CLASS_MAPPINGS["T8Zhenzhen_Qwen_Audio_4_ASR_LowPrice"].ENGINE()
        with patch.object(nodes, "synchronous_json", return_value={"text": "test"}) as call:
            self.assertEqual(node.run((node.plan({}, False), b"wav"), {}, lambda v: None)["result"][0], "test")
            self.assertEqual(call.call_args.args[1], "/v1/audio/transcriptions")
            self.assertEqual(call.call_args.kwargs["data"]["model"], spec.ASR)

    def test_discount(self):
        img = torch.zeros(1, 16, 24, 3)
        values = dict(
            model=spec.DISCOUNT[1],
            prompt="a",
            seconds=30,
            resolution="4k",
            image1=img,
            image2=img,
            ratio="9:16",
        )
        body, media = nodes.Discount26().prepare(values)
        self.assertEqual(body["seconds"], "30")
        self.assertEqual(body["metadata"], dict(resolution="4k", ratio="adaptive"))
        self.assertEqual([part[1] for part in media], ["image1.png", "image2.png"])
        for change in [
            dict(image1=None),
            dict(image2=img.transpose(1, 2)),
            dict(seconds=3),
            dict(seconds=31),
            dict(resolution="480p"),
            dict(model=spec.DISCOUNT[0]),
            dict(image3=img),
            dict(video1="x"),
        ]:
            with self.assertRaises(Error):
                nodes.Discount26().prepare({**values, **change})

    def test_required_and_maximum_slots(self):
        for model, caps in spec.CAPS.items():
            args = {"prompt": "test"}
            for name, cap in zip(("image", "video", "audio"), caps):
                if cap:
                    args[name + "1"] = object()
            spec.video_plan(model, args, True)
            for name, cap in zip(("image", "video", "audio"), caps):
                with self.assertRaises(Error):
                    spec.video_plan(model, {**args, name + str(cap + 1): object()}, True)
                if cap and model != spec.MAGI:
                    with self.assertRaises(Error):
                        spec.video_plan(model, {**args, name + "1": None}, True)
        body, refs = spec.video_plan(
            spec.MAGI, dict(image50=1, video10=1, audio10=1, prompt="x", seconds=4), True
        )
        self.assertEqual(body["seconds"], "4")
        self.assertEqual(refs["image"], [(50, 1)])
        self.assertNotIn("generation_type", body["metadata"])

    def test_h3(self):
        opts = dict(image1=1, audio1=1, prompt="x", duration_seconds=25, resolution="0.3MP")
        spec.video_plan(spec.SINGULAR, opts, True)
        with self.assertRaises(Error):
            spec.video_plan(spec.SINGULAR, {**opts, "resolution": "0.7MP"}, True)
        with self.assertRaises(Error):
            spec.video_plan(spec.AVATAR, opts, True)
        with self.assertRaises(Error):
            spec.video_plan(spec.DASIWA, dict(image1=1, prompt="test", motion_strength=6), True)
        payload, _ = spec.video_plan(spec.EDIT, dict(image1=1, video1=1, prompt="test", compare=False), True)
        self.assertEqual(
            payload["metadata"], dict(resolution="480p", enhance_prompt=True, compare=False, duration_seconds=5)
        )

    def test_erase_rules_and_video_container(self):
        args = dict(
            video1=1,
            presets="subtitle+watermark",
            mode="manual",
            erase_hint_rules='[{"startTime":0,"endTime":1}]',
        )
        body, _ = spec.video_plan(spec.ERASE, args, True)
        self.assertEqual(body["metadata"]["presets"], ["subtitle", "watermark"])
        for rule in ["[]", "[{}]", '[{"topLeftX":0}]', '[{"startTime":3,"endTime":2}]', '[{"unknown":1}]']:
            with self.assertRaises(Error):
                spec.erase_rules(rule)
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / "clip.ts"
            path.write_bytes(b"source")
            self.assertEqual(spec.video_media(str(path), 1)[0], "ts")
            with self.assertRaises(Error):
                nodes.api.video_to_upload_bytes(str(path))

    def test_drama_text_and_edit_comparison(self):
        video = "https://example.org/v1/videos/test/content"
        with patch.object(spec, "save_script", return_value="saved.md"):
            row = nodes.Drama().video_result(
                {"data": {"result_text": "script", "result_url": video}}, "id", lambda v: None
            )["result"]
            self.assertEqual(row[:3], ("script", "", "saved.md"))
        urls = ["https://example.org/clip.mp4", "https://example.org/compare.mp4"]
        with patch.object(nodes.api, "download_video", side_effect=["edited", "comparison"]):
            row = nodes.Edit().video_result(
                {"data": {"result_url": urls[0], "data": {"content": {"video_urls": urls}}}},
                "id",
                lambda v: None,
            )["result"]
        self.assertEqual(row[0], "edited")
        self.assertEqual(row[4:], ("comparison", urls[1]))

    def test_submit_once_and_timeout(self):
        with patch.object(base, "submit_kling_task", side_effect=Error("timeout")) as submit:
            for limit in [60, 300]:
                config = {"timeout": limit}
                with self.assertRaises(Error):
                    nodes.Studio().run(({"model": spec.EVER}, []), config, lambda v: None)
                self.assertEqual(submit.call_args.args[1]["timeout"], max(limit, 180))
                self.assertEqual(config["timeout"], limit)
            self.assertEqual(submit.call_count, 2)
