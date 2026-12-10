"""Seedance Discount video families and Nano Banana 3 LowPrice decomposition."""

from math import isfinite
import re

from .dec06_low_price_nodes import MiB, image_material, video_material
from .dec10_low_price_nodes import NanoBanana3LayerDecomposition
from .execution_seed import EXECUTION_SEED_SPEC
from .h3_comfy_contracts import slots as connected_slots
from .kling_v4_low_price_nodes import probe_video
from .nov21_contracts import audio_bytes, choice
from .nov21_low_price_nodes import OPTIONS, Error, _LegacyVideoNode, api, combo, slots

NB3_LAYERS = "zhenzhen-image-nb-3-layer-decomposition-lowprice"
LAYER_KEY = "T8Zhenzhen_NB_3_Layer_Decomposition_Discount_LowPrice"


class NanoBanana3LayerDecompositionDiscount(NanoBanana3LayerDecomposition):
    DESCRIPTION = "香蕉 3 图层拆分低价版。保存全部 3–6 层原始 PNG，第 1 层是补全的不透明背景。"
    SEEDANCE_EXPLICIT_CACHE_ONLY_SEED = True
    PREFIX = "zhenzhen/nb3_layers_lowprice"

    @classmethod
    def INPUT_TYPES(cls):
        schema = super().INPUT_TYPES()
        schema["optional"]["seed"] = EXECUTION_SEED_SPEC
        return schema

    @staticmethod
    def plan(values, strict=False):
        request = NanoBanana3LayerDecomposition.plan({**values, "seed": -1}, strict=strict)
        request["model"] = NB3_LAYERS
        return request

    def run(self, prepared, config, progress):
        completed = super().run(prepared, config, progress)
        if completed["result"][1][0].count_nonzero().item():
            raise Error("Nano Banana 3 LowPrice returned a non-opaque background")
        return completed

VIDEO_KEYS = ("T8Zhenzhen_Seedance_20_Discount_LowPrice", "T8Zhenzhen_Seedance_25_Discount_LowPrice")
PROFILES = {
    "2.0": {"images": 9, "videos": 3, "audios": 3, "total": 12, "seconds": 15, "video_seconds": 15},
    "2.5": {"images": 30, "videos": 10, "audios": 10, "total": 50, "seconds": 30, "video_seconds": 30},
}
SUFFIXES = ("t2v", "i2v", "multi")
RESOLUTIONS = ["480p", "720p"]
RATIOS = ["16:9", "4:3", "1:1", "3:4", "9:16", "21:9"]


class _SeedanceDiscount(_LegacyVideoNode):
    DESCRIPTION = "独立折扣版模型。首尾帧图生跟随首帧比例；多模态参考按各类素材的连接顺序引用。"
    VERSION = None

    @classmethod
    def models(cls):
        return [f"seedance-{cls.VERSION}-discount-{suffix}" for suffix in SUFFIXES]

    @classmethod
    def INPUT_TYPES(cls):
        p = PROFILES[cls.VERSION]
        duration_help = ("4–30 秒；多模态连接参考视频时最多 20 秒。"
                         if cls.VERSION == "2.5" else "4–15 秒。")
        return {"required": {
            "model": combo(cls.models(), cls.models()[2]),
            "prompt": ("STRING", {"default": "", "multiline": True, "tooltip": "1–7000 字符；用 @Image 1、@Video 1、@Audio 1 按类型引用素材。"}),
            "seconds": ([str(s) for s in range(4, p["seconds"] + 1)], {"default": "5", "tooltip": duration_help}),
            "resolution": combo(RESOLUTIONS),
            "ratio": combo(RATIOS, "16:9"),
        }, "optional": {
            **slots("image", p["images"], "IMAGE"), **slots("video", p["videos"], api.VIDEO_TYPE),
            **slots("audio", p["audios"], api.AUDIO_TYPE), **OPTIONS,
        }}

    @classmethod
    def plan(cls, values, strict=False):
        p = PROFILES[cls.VERSION]
        model = choice(values, "model", cls.models())
        prompt = values.get("prompt", "")
        if (not isinstance(prompt, str) or len(prompt.strip()) > 7000
                or (strict or "prompt" in values) and not prompt.strip()):
            raise Error("Discount models require a prompt of 1–7000 characters")
        resolution = choice(values, "resolution", RESOLUTIONS)
        ratio = choice(values, "ratio", RATIOS)
        groups = {
            "image": connected_slots(values, "image", p["images"]),
            "video": connected_slots(values, "video", p["videos"]),
            "audio": connected_slots(values, "audio", p["audios"]),
        }
        images, videos, audios = [len(records) for records in groups.values()]
        count = images + videos + audios
        maximum = 20 if cls.VERSION == "2.5" and videos else p["seconds"]
        seconds = values.get("seconds", "5")
        if seconds not in tuple(str(s) for s in range(4, maximum + 1)):
            raise Error(f"Duration must be a whole number from 4 to {maximum} seconds")
        if model.endswith("-t2v") and count:
            raise Error("Text-to-video accepts no reference media")
        if model.endswith("-i2v"):
            if videos or audios or any(index not in (1, 2) for index, _ in groups["image"]):
                raise Error("I2V accepts only the first and optional last image")
            if strict and (not images or groups["image"][0][0] != 1):
                raise Error("Connect image1 as the first frame")
            ratio = "adaptive"
        if model.endswith("-multi"):
            if count > p["total"] or strict and not count:
                raise Error(f"Multi needs 1–{p['total']} total references")
            if strict:
                for label, quantity in (("Image", images), ("Video", videos), ("Audio", audios)):
                    if any(not 1 <= int(index) <= quantity for index in
                           re.findall(r"@" + label + r"\s+([0-9]{1,4})\b", prompt, flags=re.IGNORECASE)):
                        raise Error(f"@{label} n references a missing input")
        body = {"model": model, "prompt": prompt.strip(), "seconds": seconds,
                "metadata": {"resolution": resolution, "ratio": ratio}}
        return body, groups

    def prepare(self, values):
        body, groups = self.plan(values, True)
        p = PROFILES[self.VERSION]
        images = image_material([(f"image{index}", value) for index, value in groups["image"]])
        if body["model"].endswith("-i2v") and len(images) == 2:
            first, last = [tensor.shape[1:3] for _, tensor in groups["image"]]
            if first[0] * last[1] != first[1] * last[0]:
                raise Error("First and last frame must have the same aspect ratio")
        videos = video_material([(f"video{index}", value) for index, value in groups["video"]])
        duration_sum = 0
        for _, filename, _, data in videos:
            try:
                duration = probe_video(data, filename.rsplit(".", 1)[-1])["duration"]
            except Exception as exc:
                raise Error(f"Cannot read reference duration for {filename}") from exc
            if not isfinite(duration) or duration < 2:
                raise Error("Each reference video must have at least 2 seconds of readable video")
            duration_sum += duration
        if duration_sum > p["video_seconds"]:
            raise Error(f"Total reference video duration cannot exceed {p['video_seconds']} seconds")
        audios = [("audio_urls", f"audio{index}.wav", "audio/wav", audio_bytes(tensor, 50 * MiB))
                  for index, tensor in groups["audio"]]
        return body, images + videos + audios


class Seedance20Discount(_SeedanceDiscount):
    VERSION = "2.0"


class Seedance25Discount(_SeedanceDiscount):
    VERSION = "2.5"
