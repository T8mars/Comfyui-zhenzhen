"""Flash LowPrice and Lyria 4: offline regression tests; no external calls."""
import json
from unittest import TestCase
from unittest.mock import patch

from nov08_fixture import module

video = module("dec20_low_price_nodes")
lyria = module("lyria4_low_price_nodes")
shared = module("nov21_low_price_nodes")
api = shared.api
URL = "https://example.com/instrumental.wav"
VIDEO = "T8Zhenzhen_Seedance_26_Discount_LowPrice"
AUDIO = "T8Zhenzhen_Lyria_4_LowPrice"


class SeedanceDiscountTests(TestCase):
    def test_old_default_and_last_widget(self):
        cls = video.Seedance26Discount
        schema = cls.INPUT_TYPES()
        self.assertEqual(list(schema["required"]), ["prompt", "seconds", "resolution", "ratio"])
        self.assertEqual(list(schema["optional"])[-7:],
                         ["api_config", "skip_error", "seed", "image_urls", "video_urls", "audio_urls", "model"])
        self.assertEqual(schema["optional"]["model"], ([video.SEEDANCE, video.FLASH], {"default": video.SEEDANCE}))
        self.assertEqual(cls().prepare({"prompt": " Boat ", "seed": 123}), (
            {"model": "seedance-2.6-lowprice", "prompt": "Boat", "seconds": "5",
             "metadata": {"resolution": "720p", "ratio": "16:9"}}, []))
        self.assertIs(cls.VALIDATE_INPUTS(prompt=None, model=None, image1=None), True)

    def test_both_model_limits(self):
        for model, caps in [(video.SEEDANCE, (30, 10, 10)), (video.FLASH, (10, 5, 5))]:
            values = {"model": model, "prompt": "Boat"}
            for family, cap in zip(("image", "video", "audio"), caps):
                local = {family+str(i): i for i in range(cap, 0, -1)}
                plan, refs = video.Seedance26Discount.plan({**values, **local}, True)
                self.assertEqual(refs[family], [(i, i) for i in range(1, cap+1)])
                urls = "\n".join([URL]*cap)
                key = family+"_urls"
                video.Seedance26Discount.plan({**values, key: urls}, True)
                for bad in [{family+str(cap+1): 1}, {key: urls+"\n"+URL}, {key: URL, **local}]:
                    with self.assertRaises(shared.Error):
                        video.Seedance26Discount.plan({**values, **bad}, True)

    def test_flash_url_mapping_and_duration(self):
        node = video.Seedance26Discount()
        args = {"model": video.FLASH, "prompt": " Hi ", "resolution": "1080p", "seconds": 30,
                "image_urls": "https://example.com/1.png", "audio_urls": URL,
                "video_urls": "https://example.com/1.mp4", "seed": 42}
        body, media = node.prepare(args)
        self.assertEqual((body, media), ({"model": "seedance-2.6-flash-lowprice", "prompt": "Hi",
            "seconds": "30", "images": [args["image_urls"]], "metadata": {"ratio": "16:9",
            "resolution": "1080p", "video_url": [args["video_urls"]], "audio_urls": [URL]}}, []))
        for bad in [{"model": "other"}, {"resolution": "4k"}, {"seconds": 3}, {"seconds": 31},
                    {"ratio": "adaptive"}, {"prompt": " "}, {"prompt": "a"*15001}]:
            with self.assertRaises(shared.Error):
                node.prepare({**args, **bad})
        clip = {"waveform": api.torch.zeros(1, 1, 8000), "sample_rate": 8000}
        with self.assertRaises(shared.Error):
            node.prepare({"prompt": "A", "audio1": clip})
        self.assertEqual(len(node.prepare({"model": video.FLASH, "prompt": "A", "audio1": clip})[1]), 1)

    def test_concurrent_rejects_before_submission(self):
        cc = module("ComflyConcurrent")
        cls = cc.CONCURRENT_NODE_CLASS_MAPPINGS["ComflyConcurrent_"+VIDEO+"_Submit"]
        self.assertFalse(hasattr(cls, "VALIDATE_INPUTS"))
        self.assertEqual(cls.INPUT_TYPES(), video.Seedance26Discount.INPUT_TYPES())
        with patch.object(cc.VIDEO_EXECUTOR, "submit") as submit:
            for bad in [{"prompt": " "}, {"image11": 1}, {"video6": 1}, {"audio6": 1}]:
                with self.assertRaises(ValueError):
                    cls().submit(**{"model": video.FLASH, "prompt": "ok", **bad})
            submit.assert_not_called()

    def test_upload_rejection_before_creation(self):
        with (patch.object(api, "upload_media", return_value="http://localhost/unsafe"),
              patch.object(shared, "submit_kling_task") as submit, self.assertRaises(shared.Error)):
            video.Seedance26Discount().run(({"model": video.FLASH}, [("images", "a", "image/png", b"x")]), {}, int)
        submit.assert_not_called()


class MusicTests(TestCase):
    def setUp(self):
        self.node = lyria.Lyria4()
        self.clip = {"waveform": api.torch.zeros(1, 1, 24000), "sample_rate": 8000}

    def test_text_and_url(self):
        self.assertIs(self.node.VALIDATE_INPUTS(prompt=None, audio_url=None), True)
        self.assertEqual(self.node.prepare({"prompt": " Song ", "seed": 123}),
                         ({"model": "zhenzhen/lyria-4", "prompt": "Song"}, None))
        self.assertEqual(self.node.prepare({"prompt": "a"*5000, "audio_url": URL})[0]["metadata"],
                         {"audio_urls": [URL]})
        for bad in [{"prompt": " "}, {"prompt": "a"*5001}, {"model": "x"}, {"audio2": self.clip},
                    {"audio1": self.clip, "audio_url": URL}, {"audio_url": URL+"\n"+URL},
                    {"audio_url": "https://127.0.0.1/test.mp3"}, {"audio_url": "http://example.com/x.wav"}]:
            with self.assertRaises(shared.Error):
                self.node.prepare({"prompt": "Song", **bad})

    def test_clip_validation_and_skip(self):
        for shape in [(1, 1, 23999), (2, 1, 24000), (1, 3, 24000), (1, 1, 2400001)]:
            with self.assertRaises(shared.Error):
                self.node.prepare({"prompt": "A", "audio1": {"waveform": api.torch.zeros(shape), "sample_rate": 8000}})
        with patch.object(api, "submit_audio_task") as submit:
            out = self.node.execute(prompt=" ", skip_error=True)["result"]
            self.assertEqual(out[0]["sample_rate"], 48000)
            self.assertEqual(out[1:4], ("", "", ""))
            self.assertIn("error", json.loads(out[4]))
            submit.assert_not_called()

    def test_local_encoding_and_result(self):
        prepared = self.node.prepare({"audio1": self.clip, "prompt": "Song"})
        self.assertEqual(prepared[1][0][:4], b"RIFF")
        raw = {"data": {"result_url": "https://example.com/song.mp3"}}
        with (patch.object(api, "upload_media", return_value=URL),
              patch.object(api, "submit_audio_task", return_value=("fixture", {})) as submit,
              patch.object(api, "poll_audio_task", return_value=raw),
              patch.object(lyria, "download_file", return_value=("song.mp3", {}, (self.clip, "mp3")))):
            out = self.node.run(prepared, {}, int)["result"]
        submit.assert_called_once_with({"model": "zhenzhen/lyria-4", "prompt": "Song",
                                        "metadata": {"audio_urls": [URL]}}, {}, retry_server_errors=False)
        self.assertEqual(out[1:4], (raw["data"]["result_url"], "song.mp3", "fixture"))

    def test_compression_and_bad_upload(self):
        with (patch.object(self.node, "MAX_BYTES", 512),
              patch.object(lyria, "audio_to_mp3_bytes", return_value=b"mp3") as encode):
            prepared = self.node.prepare({"audio1": self.clip, "prompt": "Song"})
            self.assertEqual(prepared[1], (b"mp3", "instrumental.mp3", "audio/mpeg"))
            encode.return_value = b"x"*513
            with self.assertRaises(shared.Error):
                self.node.prepare({"audio1": self.clip, "prompt": "Song"})
        with (patch.object(api, "upload_media", return_value="http://localhost/file"),
              patch.object(api, "submit_audio_task") as submit, self.assertRaises(shared.Error)):
            self.node.run(prepared, {}, int)
        submit.assert_not_called()
