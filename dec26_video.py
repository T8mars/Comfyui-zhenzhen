"""Video request contracts for the Low Price workflow endpoints."""

from comfy_api.latest import io

from .dec06_low_price_nodes import number, boolean, video_seconds
from .dec18_low_price_nodes import volc_public_url
from .dec19_low_price_nodes import reference_media
from .dec26_media import MiB, png, video, wav
from .h3_comfy_contracts import slots
from .nov21_contracts import choice, text
from .nov21_low_price_nodes import Error, _LegacyVideoNode

MP = ["0.5MP", "1MP", "1.5MP", "2MP"]
SCENE_RES = ["480p", "640p", "720p", "832p", "1024p"]
RATIOS = ["16:9", "9:16", "1:1", "3:4", "4:3", "2:3", "3:2", "21:9"]


def group(family, maximum, minimum=0):
    kind = {"image": io.Image, "video": io.Video, "audio": io.Audio}[family]
    names = [f"{family}{i}" for i in range(1, maximum + 1)]
    template = io.Autogrow.TemplateNames(kind.Input(family), names=names, min=minimum)
    return io.Autogrow.Input(family + "s", template=template, optional=minimum == 0)


def require(v, strict, *names):
    for name in names:
        if strict and v.get(name) is None:
            raise Error(f"Connect {name}")


def select(name, values, default=None):
    return io.Combo.Input(name, options=values, default=values[0] if default is None else default)


def integer(name, default, lo, hi):
    return io.Int.Input(name, default=default, min=lo, max=hi, step=1)


def prompt():
    return io.String.Input("prompt", default="", multiline=True)


class Video(_LegacyVideoNode):
    validate_upload_url = staticmethod(volc_public_url)


class Low25(Video):
    DESCRIPTION = "720p 文生或参考生成。最多 30 张图片、10 段音频，不支持首尾帧或参考视频。"

    @classmethod
    def inputs(cls):
        return [
            prompt(),
            integer("seconds", 5, 4, 30),
            select("ratio", RATIOS[:2]),
            group("image", 30),
            group("audio", 10),
        ]

    @classmethod
    def plan(cls, v, strict):
        refs = {k: slots(v, k, n) for k, n in (("image", 30), ("video", 0), ("audio", 10))}
        body = {
            "model": cls.MODEL,
            "prompt": text(v, "prompt", required=strict).strip(),
            "seconds": video_seconds(v, 4, 30, 5),
            "metadata": {"resolution": "720p", "ratio": choice(v, "ratio", RATIOS[:2])},
        }
        return body, refs

    def prepare(self, values):
        body, refs = self.plan(values, True)
        return body, reference_media(refs)


class SelfLift(Video):
    DESCRIPTION = "参考图自动等比补边至 640×360。音频驱动时取前 5 秒，不足补静音，转为 48 kHz 双声道。"
    COUNT = 1
    MUSIC = True

    @classmethod
    def inputs(cls):
        images = [io.Image.Input(f"image{i}") for i in range(1, cls.COUNT + 1)]
        return [*images, *([io.Audio.Input("audio1")] if cls.MUSIC else []), prompt()]

    @classmethod
    def plan(cls, v, strict):
        require(v, strict, *(f"image{i}" for i in range(1, cls.COUNT + 1)))
        if cls.MUSIC:
            require(v, strict, "audio1")
        body = {"model": cls.MODEL, "prompt": text(v, "prompt", 5000, required=strict).strip()}
        if cls.MUSIC:
            body["metadata"] = {}
        return body, slots(v, "image", cls.COUNT)

    def prepare(self, values):
        body, refs = self.plan(values, True)
        media = [png(x, f"image{i}", (640, 360)) for i, x in refs]
        if self.MUSIC:
            media.append(wav(values["audio1"], "audio1", stereo=True, seconds=5))
        return body, media


class Dual(SelfLift):
    MUSIC = False
    DESCRIPTION = "一张图片双采样生成竖屏视频，参考图自动等比补边至 640×360。"


class MusicVideo(SelfLift):
    DESCRIPTION = "依次接入三张图片和一段音乐。图片等比补边至 640×360，音乐截取前 5 秒，不足补静音。"
    COUNT = 3


class AudioDriven(Video):
    DESCRIPTION = "1–9 张图驱动，自动补边至 640×360。音频截取 1–15 秒；lip_sync 开启纯口播。"
    SCENE = False

    @classmethod
    def inputs(cls):
        refs = (
            [io.Image.Input("image1"), io.Image.Input("image2", optional=True, tooltip="可选场景")]
            if cls.SCENE
            else [group("image", 9, 1)]
        )
        options = (
            []
            if cls.SCENE
            else [io.Boolean.Input("lip_sync", default=False), io.Boolean.Input("enhance_prompt", default=False)]
        )
        return [
            *refs,
            io.Audio.Input("audio1"),
            prompt(),
            integer("start_time", 0, 0, 59),
            integer("end_time", 5, 1, 60),
            select("resolution", SCENE_RES if cls.SCENE else MP, "480p" if cls.SCENE else "1MP"),
            select("ratio", RATIOS),
            *options,
        ]

    @classmethod
    def plan(cls, v, strict):
        require(v, strict, "audio1")
        pictures = slots(v, "image", 2 if cls.SCENE else 9)
        if strict and (not pictures or cls.SCENE and pictures[0][0] != 1):
            raise Error("Connect the subject image")
        start = number(v, "start_time", 0, 59, 0)
        end = number(v, "end_time", 1, 60, 5)
        res = choice(v, "resolution", SCENE_RES if cls.SCENE else ["1MP", "0.5MP", "1.5MP", "2MP"])
        limit = 5 if res == "1024p" else 14 if cls.SCENE else 15
        if not 1 <= end - start <= limit:
            raise Error(f"Set end_time minus start_time to 1–{limit} seconds")
        meta = {"start_time": start, "end_time": end, "resolution": res, "ratio": choice(v, "ratio", RATIOS)}
        body = {"model": cls.MODEL, "prompt": text(v, "prompt", 5000, required=strict).strip(), "metadata": meta}
        if not cls.SCENE:
            meta["lip_sync"] = boolean(v, "lip_sync", False)
            if boolean(v, "enhance_prompt", False):
                body["enhance_prompt"] = True
        return body, pictures

    def prepare(self, values):
        body, refs = self.plan(values, True)
        clip = values["audio1"]
        sound = wav(clip, "audio1", stereo=not self.SCENE, limit=(50 if self.SCENE else 12) * MiB)
        length = clip["waveform"].shape[-1] / clip["sample_rate"]
        if length < body["metadata"]["end_time"] or (not self.SCENE and length > 60):
            raise Error("Check end_time against the audio length and the 60-second input limit")
        media = [
            png(x, f"image{i}", None if self.SCENE else (640, 360), limit=(30 if self.SCENE else 20) * MiB)
            for i, x in refs
        ]
        return body, [*media, sound]


class Scene(AudioDriven):
    SCENE = True
    DESCRIPTION = "人像接 image1，可选场景接 image2。取音频前 60 秒内的 1–14 秒，1024p 最长 5 秒。"


class Continuation(Video):
    DESCRIPTION = (
        "previous_video 为独立的上一段视频，连接即开启续写。额外参考仅限 0.5MP、5 秒。视频需 24 fps 且有音轨。"
    )
    PERSON = False

    @classmethod
    def inputs(cls):
        opts = (
            [
                io.Video.Input("video1", tooltip="640×360 原视频，带音轨"),
                select("source_compression", ["0.5MP", "0.25MP"]),
            ]
            if cls.PERSON
            else [
                group("video", 3),
                group("audio", 3),
                select("ratio", RATIOS, "9:16"),
                io.Boolean.Input("action_enabled", default=False),
            ]
        )
        return [
            group("image", 9, 1),
            io.Video.Input("previous_video", optional=True, tooltip="可选上下文：4.0–5.4 秒，带音轨"),
            *opts,
            prompt(),
            select("resolution", MP),
            select("duration_seconds", [5, 10, 15]),
            io.Boolean.Input("enhance_prompt", default=False),
        ]

    @classmethod
    def plan(cls, v, strict):
        pictures = slots(v, "image", 9)
        if strict and not pictures:
            raise Error("Connect one or more images")
        res = choice(v, "resolution", MP)
        seconds = choice(v, "duration_seconds", [5, 10, 15])
        previous = v.get("previous_video")
        context = previous is not None
        meta = {"resolution": res, "duration_seconds": seconds, "context_enabled": context}
        body = {"model": cls.MODEL, "prompt": text(v, "prompt", 5000, required=strict).strip(), "metadata": meta}
        if boolean(v, "enhance_prompt", False):
            body["enhance_prompt"] = True
        videos = slots(v, "video", 1 if cls.PERSON else 3)
        audio = slots(v, "audio", 0 if cls.PERSON else 3)
        if cls.PERSON:
            require(v, strict, "video1")
            if res in MP[2:] and seconds != 5:
                raise Error("Person swap at 1.5MP or 2MP requires 5 seconds")
            meta["source_compression"] = choice(v, "source_compression", ["0.5MP", "0.25MP"])
        else:
            meta.update(
                action_enabled=boolean(v, "action_enabled", False),
                ratio=choice(v, "ratio", ["9:16", "16:9", *RATIOS[2:]]),
            )
            if (len(pictures) > 1 or videos or audio) and (seconds != 5 or res != "0.5MP"):
                raise Error("Extra references require 0.5MP and 5 seconds")
        return body, pictures, videos, audio

    def prepare(self, values):
        body, pictures, videos, audio = self.plan(values, True)
        media = [png(x, f"image{i}", (640, 360)) for i, x in pictures]
        clips = [video(x, f"video{i}", "reference", duration=body["metadata"]["duration_seconds"]) for i, x in videos]
        if body["metadata"]["context_enabled"]:
            clips.insert(1 if self.PERSON else 0, video(values["previous_video"], "previous", "context"))
        sounds = [wav(x, f"audio{i}", stereo=True, seconds=5) for i, x in audio]
        return body, media + clips + sounds


class PersonSwap(Continuation):
    PERSON = True
    DESCRIPTION = "video1 原视频需 640×360、24 fps、有音轨且时长一致。可选 previous_video 作为第二段上下文。"


class CharacterSwap(Video):
    DESCRIPTION = "原视频接 video1，角色图接 image1，正脸特写接 image2（可选）。跳过和读取帧数均按 24 fps 计算。"
    WAN = False
    FLAGS = ("jitter_model", "jitter_prompt", "motion_restore", "landscape")

    @classmethod
    def inputs(cls):
        res = (
            select("reference_resolution", [320, 480, 640], 640)
            if cls.WAN
            else integer("reference_resolution", 400, 320, 640)
        )
        return [
            io.Image.Input("image1"),
            io.Image.Input("image2", optional=True),
            io.Video.Input("video1"),
            res,
            integer("skip_first_frames", 0, 0, 2147483647),
            integer("frame_load_cap", 120, 24, 1080 if cls.WAN else 720),
            *[io.Boolean.Input(k, default=False) for k in cls.FLAGS],
        ]

    @classmethod
    def plan(cls, v, strict):
        require(v, strict, "image1", "video1")
        res = (
            choice(v, "reference_resolution", [640, 320, 480])
            if cls.WAN
            else number(v, "reference_resolution", 320, 640, 400)
        )
        frames = number(v, "frame_load_cap", 24, 1080 if cls.WAN and res != 640 else 720, 120)
        meta = {
            "frame_load_cap": frames,
            "skip_first_frames": number(v, "skip_first_frames", 0, 2147483647, 0),
            "reference_resolution": res,
            **{k: boolean(v, k, False) for k in cls.FLAGS},
        }
        return {"model": cls.MODEL, "metadata": meta}, slots(v, "image", 2)

    def prepare(self, values):
        body, refs = self.plan(values, True)
        m = body["metadata"]
        clip = video(values["video1"], "video1", "motion", frames=m["skip_first_frames"] + m["frame_load_cap"])
        return body, [*[png(x, f"image{i}", limit=20_000_000) for i, x in refs], clip]


class Motion(CharacterSwap):
    DESCRIPTION = "动作视频接 video1，角色图接 image1，可选脸部特写接 image2。按 24 fps 指定帧数，640 档最多 720 帧，其他档最多 1080 帧。"
    WAN = True
    FLAGS = ()


class Depth(Video):
    DESCRIPTION = "输入 16:9、1–12 秒、24 fps，最高 1280×720 的 MP4 或 MOV。输出 512×288 无声深度视频。"
    DANCE = False

    @classmethod
    def inputs(cls):
        return [io.Video.Input("video1")] + ([io.Image.Input("image1")] if cls.DANCE else [])

    @classmethod
    def plan(cls, v, strict):
        require(v, strict, "video1")
        if cls.DANCE:
            require(v, strict, "image1")
        return {"model": cls.MODEL, "metadata": {}}

    def prepare(self, values):
        body = self.plan(values, True)
        media = [video(values["video1"], "video1", "dance" if self.DANCE else "depth")]
        if self.DANCE:
            media.append(png(values["image1"], "image1", (1024, 1024), limit=20_000_000))
        return body, media


class Dance(Depth):
    DESCRIPTION = "角色图等比补边至 1024×1024，动作视频需 512×512、24 fps、49 帧 MP4。"
    DANCE = True
