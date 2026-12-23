"""Offline Low Price contract checks. No credentials, network, or generation jobs."""
import json
from unittest import TestCase
from unittest.mock import patch

from nov08_fixture import module

media = module("dec24_low_price_nodes")
speech = module("dec24_text_audio")
shared = module("nov21_low_price_nodes")
Error = shared.Error
URL = "https://example.com/clip.mp4"


class RegistryAndMedia(TestCase):
    def test_registration_and_concurrent_contracts(self):
        plugin = module("Comfly")
        concurrent = module("ComflyConcurrent").CONCURRENT_NODE_CLASS_MAPPINGS
        models = []
        for i, (key, cls) in enumerate(zip(media.KEYS, media.CLASSES)):
            self.assertIs(plugin.NODE_CLASS_MAPPINGS[key], cls)
            self.assertIn("平价小屋", plugin.NODE_DISPLAY_NAME_MAPPINGS[key])
            models.extend(cls.INPUT_TYPES()["required"]["model"][0])
            self.assertIs(cls.VALIDATE_INPUTS(model=None, prompt=None, text=None), True)
            submit = "ComflyConcurrent_" + key + "_Submit"
            self.assertEqual(submit in concurrent, i in (0, 1, 3))
            if submit in concurrent:
                self.assertEqual(concurrent[submit].INPUT_TYPES(), cls.INPUT_TYPES())
        self.assertEqual((len(models), len(set(models))), (20, 20))

    def test_tudou_seed_duration_and_references(self):
        n = media.TudouDrama()
        args = {"prompt": "Follow <Picture 1> and <Audio 1>", "image_urls": "https://example.com/a.png",
                "audio_urls": "https://example.com/a.wav", "seconds": 3}
        body, files = n.prepare(args)
        self.assertEqual(files, [])
        self.assertEqual(body["seconds"], "3")
        self.assertEqual(body["images"], [args["image_urls"]])
        self.assertEqual(body["metadata"], {"audio_urls": [args["audio_urls"]], "ratio": "16:9", "resolution": "480p"})
        for seed in [-1, 0, 2147483647]:
            meta = n.prepare(dict(args, seed=seed))[0]["metadata"]
            self.assertEqual(meta.get("seed"), None if seed < 0 else seed)
        for bad in [{"seconds": 2}, {"seconds": 16}, {"prompt": "海"*3334}, {"prompt": "<picture 2>"},
                    {"prompt": "<Audio 0>"}, {"prompt": ""}, {"resolution": "720p"}, {"video1": 1},
                    {"video_urls": URL}, {"video_url": URL}, {"seed": 2**31}, {"seed": True},
                    {"image1": 1}, {"audio_urls": "http://example.com/a.wav"}]:
            with self.assertRaises(Error):
                n.prepare({**args, **bad})

    def test_sparse_order_and_tag_caps(self):
        n = media.TudouDrama()
        args = {"prompt": "<Picture 2> <Audio 1>", "image9": 2, "image4": 1, "audio3": 1}
        _, local = n.plan(args, True)
        self.assertEqual(local["image"], [(4, 1), (9, 2)])
        for bad in [{"image10": 1}, {"audio4": 1}, {"prompt": "<Picture 9>"}]:
            with self.assertRaises(Error):
                n.plan({**args, **bad}, True)
        clip = {"waveform": media.api.torch.zeros(1, 1, 8000 * 8), "sample_rate": 8000}
        with self.assertRaisesRegex(Error, "15 seconds"):
            n.prepare({"prompt": "test", "audio1": clip, "audio2": clip})

    def test_no_submission_on_bad_upload_or_bad_input(self):
        cc = module("ComflyConcurrent")
        submit = cc.CONCURRENT_NODE_CLASS_MAPPINGS["ComflyConcurrent_" + media.KEYS[0] + "_Submit"]
        with patch.object(cc.VIDEO_EXECUTOR, "submit") as enqueue:
            with self.assertRaises(ValueError):
                submit().submit(prompt="test", image10=1)
            enqueue.assert_not_called()
        with (patch.object(media.api, "upload_media", return_value="http://localhost/bad"),
              patch.object(shared, "submit_kling_task") as send):
            with self.assertRaises(Error):
                media.TudouDrama().run(({}, [("images", "a.png", "image/png", b"x")]), {}, lambda _: None)
            send.assert_not_called()

    def test_moss_text_only(self):
        plan = media.MossKrea2.plan
        body, files = plan({"prompt": "still life", "seed": 12}, True)
        self.assertEqual(body, {"model": "comfyui-moss-krea2", "prompt": "still life",
                                "metadata": {"ratio": "3:4", "resolution": "1k"}})
        self.assertFalse(files)
        for bad in [{"image1": 1}, {"prompt": "a"*4001}, {"resolution": "8k"}, {"ratio": "3:2"}]:
            with self.assertRaises(Error):
                plan({"prompt": "test", **bad}, True)

    def test_aliyun_one_source_and_bitrate(self):
        n = media.AliyunVideoSuperres()
        body, files = n.prepare({"video_url": URL, "seed": 7})
        self.assertEqual(body, {"model": "aliyun-video-superres", "metadata": {"video_url": [URL], "bitrate": 10}})
        self.assertFalse(files)
        for bad in [{"video_url": ""}, {"video1": 1}, {"video_url": "http://localhost/test.mp4"},
                    {"video_url": URL+"\n"+URL}, {"bitrate": 0}, {"bitrate": 21}, {"bitrate": 2.5}]:
            with self.assertRaises(Error):
                n.plan({"video_url": URL, **bad}, True)
        with patch.object(media, "video_material", return_value=[("video_url", "v.mp4", "video/mp4", b"x")]):
            for w, h in [(640, 359), (2560, 1440)]:
                with patch.object(media, "probe_video", return_value={"width": w, "height": h}), self.assertRaises(Error):
                    n.prepare({"video1": 1})


class VectorsAndDecisions(TestCase):
    def test_batches_and_raw_text(self):
        prepare = speech.Embeddings().prepare
        for model in speech.EMBEDDINGS:
            self.assertEqual(prepare({"model": model, "text": "a\nb"}), {"model": model, "input": "a\nb"})
            self.assertEqual(prepare({"model": model, "input_mode": "lines", "text": " a\n\n b "})["input"], ["a", "b"])
        args = {"input_mode": "json", "text": '["a","b"]'}
        self.assertEqual(prepare(args)["input"], ["a", "b"])
        for value in ["[1]", '["  "]', "[]", "{}", "false", "a"]:
            with self.assertRaises(Error):
                prepare(dict(args, text=value))

    def test_order_and_ranking(self):
        n = speech.Embeddings()
        body = n.prepare({"input_mode": "lines", "text": "q\nother\nbest"})
        raw = {"data": [{"index": 2, "embedding": [2, 0]}, {"index": 0, "embedding": [1, 0]},
                        {"index": 1, "embedding": [0, 1]}]}
        with patch.object(speech, "synchronous_json", return_value=raw) as call:
            result = n.run(body, {}, lambda _: None)["result"]
            call.assert_called_once_with({}, "/v1/embeddings", "Embeddings", json=body)
        self.assertEqual(json.loads(result[0]), [[1, 0], [0, 1], [2, 0]])
        self.assertEqual(result[1:3], (2, 3))
        self.assertEqual(result[4], "best")
        self.assertEqual(json.loads(result[3])[0]["cosine"], 1.0)
        self.assertEqual(speech.rank(["a", "b"], [[0], [0]]), [])

    def test_reject_corrupt_responses(self):
        row = {"index": 0, "embedding": [1]}
        for other in [row, None, {"index": 1, "embedding": [1, 2]}, {"index": 1, "embedding": [float("nan")]},
                      {"index": 2, "embedding": [0]}, {"index": True, "embedding": [0]}]:
            with self.assertRaises(Error):
                speech.ordered_vectors({"data": [row, other]}, 2)
        with self.assertRaises(Error):
            speech.ordered_vectors({"data": []}, 0)

    def test_subq_validation_and_answer(self):
        n = speech.SubQ()
        qs = {"x": {"type": "noul", "instructions": "Is the sky blue?"}}
        body = n.prepare({"state": "Day", "questions_json": json.dumps(qs)})
        with patch.object(speech, "synchronous_json", return_value={"answers": {"x": {"noul": 0}}}):
            self.assertEqual(n.run(body, {}, lambda _: None)["result"][0], "0")
        with patch.object(speech, "synchronous_json", return_value={"answers": {}}), self.assertRaises(Error):
            n.run(body, {}, lambda _: None)
        for bad in [{"state": ""}, {"image17": 1}, {"questions_json": "{}"},
                    {"questions_json": json.dumps({"x": dict(qs["x"], criteria=["a"])})},
                    {"questions_json": json.dumps({"x": dict(qs["x"], type="score", criteria={})})}]:
            with self.assertRaises(Error):
                n.prepare({"state": "x", **bad})

    def test_subq_vision_and_json(self):
        n = speech.SubQ()
        self.assertFalse(n.INPUT_TYPES()["required"]["questions_json"][1]["dynamicPrompts"])
        body = n.prepare({"state": "sample", "image16": media.api.torch.zeros(1, 64, 64, 3)})
        self.assertEqual(body["state"][0], "sample")
        self.assertTrue(body["state"][1]["image_url"]["url"].startswith("data:image/png;base64,"))


class Speech(TestCase):
    def test_voice_catalog_and_bounds(self):
        for cls, count, default in [(speech.InworldTTS, 499, "Mei"), (speech.VoxtralTTS, 66, "voice_3142")]:
            self.assertEqual(len(set(cls.VOICES.values())), count)
            self.assertEqual(cls().prepare({"prompt": "hello"})["metadata"]["voice"], default)
            for args in [{"voice": "invalid"}, {"prompt": "a"*(cls.LIMIT+1)}, {"prompt": " "}]:
                with self.assertRaises(Error):
                    cls().prepare({"prompt": "x", **args})

    def test_flash_omits_instructions(self):
        n = speech.InworldTTS()
        args = {"prompt": "hello", "instructions": "slow", "speed": 1.2, "seed": 2}
        self.assertEqual(n.prepare(args)["metadata"], {"voice": "Mei", "instructions": "slow", "speed": 1.2})
        self.assertEqual(n.prepare(dict(args, model="inworld-tts-2-flash"))["metadata"], {"voice": "Mei", "speed": 1.2})
        self.assertEqual(speech.VoxtralTTS().prepare(args)["metadata"], {"voice": "voice_3142"})
        for bad in [{"speed": 1.51}, {"speed": 0.49}, {"instructions": "a"*1001}]:
            with self.assertRaises(Error):
                n.prepare({**args, **bad})

    def test_transcription_transport_and_time_unit(self):
        for cls, timing in [(speech.InworldSTT, "words"), (speech.VoxtralSTT, "segments")]:
            n = cls()
            fields = n.plan({"audio": 1, "response_format": "verbose_json"}, True)
            self.assertNotIn("language", fields)
            fake = {"text": "hi", timing: [{"start": 0, "end": 0.5}]}
            with patch.object(speech, "synchronous_json", return_value=fake) as request:
                result = n.run((fields, b"wav"), {}, lambda _: None)["result"]
                self.assertEqual(request.call_args.args[1], "/v1/audio/transcriptions")
                self.assertEqual(request.call_args.kwargs["files"]["file"][1], b"wav")
                self.assertEqual(json.loads(result[1]), fake[timing])
            for bad in [{"audio": None}, {"audio": 1, "response_format": "vtt"}]:
                with self.assertRaises(Error):
                    n.plan(bad, True)
