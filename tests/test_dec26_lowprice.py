"""Low Price media schema, request mapping and output regression checks."""

import json
import wave
from io import BytesIO
from unittest import TestCase
from unittest.mock import patch

import torch
from PIL import Image

from nov08_fixture import module

nodes = module("dec26_low_price_nodes")
media = module("dec26_media")
video = module("dec26_video")
kling = module("dec16_low_price_nodes")
seed = module("dec19_low_price_nodes")
Error = nodes.Error


class LowPriceContracts(TestCase):
    def test_registrations_and_submit_inputs(self):
        registry = module("Comfly").NODE_CLASS_MAPPINGS
        parallel = module("ComflyConcurrent").CONCURRENT_NODE_CLASS_MAPPINGS
        self.assertEqual(len(set(nodes.KEYS)), 34)
        for key, model, _, _ in nodes.CATALOG:
            cls = registry[key]
            cls.GET_SCHEMA()
            fields = cls.INPUT_TYPES()
            self.assertEqual(fields["required"]["model"][1]["options"], list(model) if isinstance(model, tuple) else [model])
            self.assertIn("seed", fields["required"])
            proxy = parallel.get("ComflyConcurrent_" + key + "_Submit")
            self.assertEqual(
                proxy is None,
                model in {"comfyui-character-card", "comfyui-anime-to-photo", "comfyui-indextts2", "comfyui-voxcpm2", "comfyui-yue2-v2", "qwen-audio-4-tts", "qwen-audio-4-asr", "drama-script"},
            )
            if proxy:
                proxy.GET_SCHEMA()
                for group in ("required", "optional"):
                    self.assertEqual(proxy.INPUT_TYPES().get(group), fields.get(group))

    def test_kling_reference_order_and_frame_exclusion(self):
        v = dict(
            model="kling-v4.5-preview-i2v",
            generation_type="reference",
            seconds=4,
            prompt="图1 and Image 9",
            ratio="16:9",
            watermark=True,
            **{f"image{i}": i for i in range(9, 0, -1)},
        )
        body, refs = kling.Kling45Preview.plan(v, True)
        self.assertEqual([x for _, x in refs], list(range(1, 10)))
        self.assertEqual(body["metadata"], dict(generation_type="reference", resolution="1080p", ratio="16:9"))
        for change in [dict(first_frame=3), dict(prompt="图10"), dict(seconds=3), dict(seconds=46)]:
            with self.assertRaises(Error):
                kling.Kling45Preview.plan({**v, **change}, True)

    def test_kling_old_frame_and_draft(self):
        body, frames = kling.Kling45Preview.plan(
            dict(model="kling-v4.5-preview-i2v", prompt="zoom", first_frame="a", last_frame="b", ratio="9:16"), True
        )
        self.assertEqual(frames, [("first", "a"), ("last", "b")])
        self.assertNotIn("ratio", body["metadata"])
        body, files = kling.Kling45Draft().prepare({"draft_task_id": "draft-1"})
        self.assertEqual(files, [])
        self.assertEqual(body, {"model": "kling-v4.5-preview-draft-to-video", "metadata": {"draft_task_id": "draft-1"}})

    def test_global_flash_options(self):
        self.assertEqual(len(seed.SEEDANCE_MODELS), 12)
        for mode in ("t2v", "i2v", "multi"):
            values = dict(
                model="seedance-2.6-global-flash-" + mode,
                seconds=-1,
                prompt="test",
                api_seed=18,
                return_last_frame=True,
            )
            if mode != "t2v":
                values.update(image1=1, image2=2)
            for res in ("480p", "720p", "native1080p"):
                body, _ = seed.Seedance26.plan(dict(values, resolution=res), True)
                self.assertEqual(body["metadata"]["resolution"], res)
                self.assertEqual(body["metadata"]["seed"], 18)
                self.assertTrue(body["metadata"]["return_last_frame"])
            with self.assertRaises(Error):
                seed.Seedance26.plan(dict(values, resolution="4k"), True)

    def test_low25_and_autogrow(self):
        cls = nodes.CLASSES[3]
        data = nodes.unpack(
            {"prompt": "robot", "images": {"image2": 2, "image1": 1, "image3": None}, "audios": {"audio1": 3}}
        )
        body, refs = cls.ENGINE.plan(data, True)
        self.assertEqual(body["metadata"]["resolution"], "720p")
        self.assertEqual(refs["image"], [(1, 1), (2, 2)])
        self.assertEqual(refs["audio"], [(1, 3)])
        for group, cap in (("images", 30), ("audios", 10)):
            self.assertEqual(len(cls.INPUT_TYPES()["optional"][group][1]["template"]["names"]), cap)

    def test_continuation_context_order(self):
        args = dict(image1=1, prompt="walk", previous_video="context", video1="source")
        with (
            patch.object(video, "png", return_value="image"),
            patch.object(video, "video", side_effect=lambda x, *a, **k: x),
        ):
            for i, clips in [(9, ["context", "source"]), (10, ["source", "context"])]:
                body, items = nodes.CLASSES[i].ENGINE().prepare(args)
                self.assertEqual(items, ["image", *clips])
                self.assertIs(body["metadata"]["context_enabled"], True)
            body, items = nodes.CLASSES[9].ENGINE().prepare(dict(image1=1, prompt="walk"))
            self.assertIs(body["metadata"]["context_enabled"], False)
            self.assertEqual(items, ["image"])

    def test_h3_duration_and_cost_flags(self):
        for idx, maximum, res in ((6, 5, "1024p"), (6, 14, "480p"), (7, 15, "1MP")):
            v = dict(prompt="speak", image1=1, audio1=2, resolution=res, end_time=maximum)
            engine = nodes.CLASSES[idx].ENGINE
            body, _ = engine.plan(v, True)
            self.assertNotIn("enhance_prompt", body)
            with self.assertRaises(Error):
                engine.plan(dict(v, end_time=maximum + 1), True)

    def test_audio_profiles(self):
        clip = {"waveform": torch.zeros((1, 1, 64000)), "sample_rate": 16000}
        name, _, _, data = media.wav(clip, "voice", stereo=True, seconds=5)
        self.assertEqual(name, "audio_url")
        with wave.open(BytesIO(data)) as f:
            self.assertEqual(
                (f.getnchannels(), f.getsampwidth(), f.getframerate(), f.getnframes()), (2, 2, 48000, 240000)
            )
        for i in (1, 2):
            v = {"prompt": "hello", "audio1": clip}
            if i == 1:
                v["audio2"] = clip
            _, items = nodes.CLASSES[i].ENGINE().prepare(v)
            self.assertEqual([x[0] for x in items], ["audio_urls"] * (3 - i))

    def test_no_dropped_images(self):
        for i, count in ((4, 3), (15, 7)):
            urls = [f"https://example.com/{j}.png" for j in range(count)]
            with (
                patch.object(nodes.api, "submit_image_task", return_value=("id", {})),
                patch.object(nodes.api, "poll_image_task", return_value={}),
                patch.object(nodes.api, "extract_image_urls", return_value=urls),
                patch.object(nodes, "download_original", side_effect=lambda u, p: (u, None, u, None)),
            ):
                out = nodes.CLASSES[i].ENGINE().run(({}, []), {}, lambda x: None)["result"]
                self.assertEqual(out[0], urls)
                self.assertEqual(json.loads(out[4]), urls)

    def test_mask_direction(self):
        mask = torch.zeros((1, 16, 16))
        mask[:, :, :8] = 1
        blob = media.png(torch.zeros((1, 16, 16, 3)), "edit", (16, 16), mask)[-1]
        with Image.open(BytesIO(blob)) as im:
            self.assertEqual(im.getpixel((0, 0))[3], 0)
            self.assertEqual(im.getpixel((15, 0))[3], 255)

    def test_mj_25d_text_only(self):
        cls = module("Comfly").NODE_CLASS_MAPPINGS["T8Zhenzhen_MJ_25D_LowPrice"]
        engine = cls.ENGINE
        self.assertIs(engine.VALIDATE_INPUTS(prompt=None), True)
        body, files = engine().prepare({"prompt": "a bell", "seed": 98})
        self.assertEqual(files, [])
        self.assertEqual(body, {"model": "comfyui-mj-25d", "prompt": "a bell",
                                "metadata": {"ratio": "9:16", "megapixels": 2, "scale_by": 2}})
        for ratio in ("9:16", "1:1", "2:3", "3:2", "3:4", "4:3", "16:9", "21:9"):
            meta = dict(ratio=ratio, megapixels=0.1, scale_by=1.25)
            self.assertEqual(engine().prepare(dict(meta, prompt="x" * 4000))[0]["metadata"], meta)
        for change in (dict(prompt=" "), dict(prompt="x" * 4001), dict(megapixels=0), dict(scale_by=2.1),
                       dict(ratio="auto"), dict(scale_by=True)):
            with self.assertRaises(Error):
                engine().prepare({"prompt": "a bell", **change})

    def test_mj_25d_concurrent_validation(self):
        parallel = module("ComflyConcurrent").CONCURRENT_NODE_CLASS_MAPPINGS
        submit = parallel["ComflyConcurrent_T8Zhenzhen_MJ_25D_LowPrice_Submit"]
        with self.assertRaisesRegex(ValueError, "scale_by"):
            submit.execute(prompt="sky", model="comfyui-mj-25d", scale_by=0.5)

    def test_yue2_metadata_and_sheet(self):
        engine = module("Comfly").NODE_CLASS_MAPPINGS["T8Zhenzhen_YuE2_V2_LowPrice"].ENGINE()
        self.assertEqual(engine.prepare(dict(prompt="folk", seed=1, abc=" ", lyrics="")),
                         {"model": "comfyui-yue2-v2", "prompt": "folk", "metadata": {"max_seconds": 120, "cot": "full"}})
        for seconds in (0, 360):
            meta = dict(lyrics="[Verse]\nSinging", max_seconds=seconds, cot="melody", abc="X:1\nK:C\nCDEF|")
            self.assertEqual(engine.prepare(dict(meta, prompt="folk"))["metadata"], meta)
        self.assertEqual(engine.prepare(dict(prompt="folk", cot="off"))["metadata"]["cot"], "off")
        for change in (dict(max_seconds=-1), dict(max_seconds=361), dict(max_seconds=0.5),
                       dict(cot="off", abc="K:C"), dict(cot="auto")):
            with self.assertRaises(Error):
                engine.prepare(dict(change, prompt="folk"))

    def test_music_and_voice_flac_paths(self):
        classes = module("Comfly").NODE_CLASS_MAPPINGS
        config = {"api_key": "fixture", "base_url": nodes.api.DEFAULT_BASE_URL}
        completed = {"data": {"status": "SUCCESS", "result_url": "https://example.org/music.flac"}}
        audio = {"waveform": torch.ones(1, 2, 80), "sample_rate": 44100}
        for key, count in (("YuE2_V2", 0), ("VoxCPM2", 1), ("IndexTTS2", 2)):
            engine = classes[f"T8Zhenzhen_{key}_LowPrice"].ENGINE()
            media = [("audio_urls", "ref.wav", "audio/wav", b"x")] * count
            body = engine.prepare(dict(prompt="folk", lyrics="[instrumental]")) if not count else {"metadata": {}}
            with (
                patch.object(nodes.api, "upload_media", return_value="ref") as upload,
                patch.object(nodes.api, "submit_audio_task", return_value=("job", {})) as submit,
                patch.object(nodes.api, "poll_audio_task", return_value=completed),
                patch.object(nodes.api, "download_audio", return_value=audio) as download,
            ):
                result = engine.run((body, media) if count else body, config, lambda v: None)["result"]
            self.assertEqual(upload.call_count, count)
            self.assertEqual(body["metadata"].get("audio_urls", []), ["ref"] * count)
            submit.assert_called_once_with(body, config, retry_server_errors=False)
            download.assert_called_once_with(completed["data"]["result_url"], "flac", 24000)
            self.assertIs(result[0], audio)
            self.assertEqual(result[1:3], (completed["data"]["result_url"], "job"))
            self.assertEqual(json.loads(result[3]), completed)
