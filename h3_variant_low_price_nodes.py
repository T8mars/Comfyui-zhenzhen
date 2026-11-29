"""MiniMax H3 Turbo 1MP, Ref 768P and Wuxia 1440P on the Low Price channel."""

import re

from . import nov21_contracts as spec, seedance_low_price_nodes as api
from .h3_comfy_contracts import MIB, slots as media_slots
from .nov21_low_price_nodes import OPTIONS, PROMPT, _LegacyVideoNode, combo, slots

KEYS = {kind: f"T8Zhenzhen_Minimax_H3_{suffix}_LowPrice" for kind, suffix in (
    ("turbo", "Turbo_1MP"), ("ref", "Ref_768P"), ("wuxia", "Wuxia_1440P"),
)}
DISPLAY_NAMES = {KEYS[kind]: f"zhenzhen-MiniMax H3 {name}（平价小屋）" for kind, name in (
    ("turbo", "Turbo 1MP"), ("ref", "参考 768P"), ("wuxia", "武戏 1440P"),
)}
PROFILES = {
    "turbo": ("minimax-h3-comfyui-turbo-1mp", ["672p", "736p", "768p"], 6),
    "ref": ("minimax-h3-comfyui-ref-768p", ["480p", "672p", "736p", "768p"], 9),
    "wuxia": ("minimax-h3-comfyui-wuxia-1440p", ["480p", "768p", "1088p", "1440p"], 9),
}
RATIOS = ["16:9", "9:16", "1:1", "4:3", "3:4", "3:2", "2:3"]
SECONDS = [str(value) for value in range(3, 16)]
MAX_AUDIO = 3
MEDIA_LIMIT = 10 * MIB
REFERENCE_TAG = re.compile(r"<(Picture|Audio)\s+(\d+)>", re.IGNORECASE)


class _H3Variant(_LegacyVideoNode):
    @classmethod
    def INPUT_TYPES(cls):
        _, resolutions, max_images = PROFILES[cls.KIND]
        required = {
            "prompt": ("STRING", {**PROMPT[1], "tooltip": "Use <Picture n> or <Audio n> to reference connected materials in socket order."}),
            "seconds": combo(SECONDS, "5"),
            "resolution": combo(resolutions, "768p"),
            "ratio": combo(RATIOS, "16:9"),
        }
        if cls.KIND == "wuxia":
            required["wuxia"] = ("BOOLEAN", {"default": False})
        return {"required": required, "optional": {
            **slots("image", max_images, "IMAGE"), **slots("audio", MAX_AUDIO, api.AUDIO_TYPE), **OPTIONS,
        }}

    @classmethod
    def plan(cls, values, strict):
        model, resolutions, max_images = PROFILES[cls.KIND]
        images = media_slots(values, "image", max_images)
        audios = media_slots(values, "audio", MAX_AUDIO)
        media_slots(values, "video", 0)
        if values.get("video_urls"):
            raise api.SeedanceLowPriceError("This model does not accept video references")
        if strict and cls.KIND == "wuxia" and not images:
            raise api.SeedanceLowPriceError("Wuxia 1440P requires at least one reference image")
        prompt = spec.text(values, "prompt", required=strict or "prompt" in values)
        if strict:
            limits = {"picture": len(images), "audio": len(audios)}
            for family, number in REFERENCE_TAG.findall(prompt):
                if not 1 <= int(number) <= limits[family.lower()]:
                    raise api.SeedanceLowPriceError(f"<{family} {number}> has no connected reference")
        metadata = {
            "ratio": spec.choice(values, "ratio", RATIOS),
            "resolution": spec.choice({"resolution": "768p", **values}, "resolution", resolutions),
        }
        if cls.KIND == "wuxia":
            metadata["wuxia"] = spec.boolean(values, "wuxia")
        seconds = spec.choice({"seconds": "5", **values}, "seconds", SECONDS)
        return {"model": model, "prompt": prompt, "seconds": seconds, "metadata": metadata}, images, audios

    def prepare(self, values):
        body, images, audios = self.plan(values, True)
        encoded = [("images", f"image{index}.png", "image/png", spec.image_bytes(image, f"image{index}", MEDIA_LIMIT))
                   for index, image in images]
        encoded.extend(("audio_urls", f"audio{index}.wav", "audio/wav", spec.audio_bytes(audio, MEDIA_LIMIT))
                       for index, audio in audios)
        return body, encoded


class T8ZhenzhenH3Turbo1MP(_H3Variant):
    KIND = "turbo"


class T8ZhenzhenH3Ref768P(_H3Variant):
    KIND = "ref"


class T8ZhenzhenH3Wuxia1440P(_H3Variant):
    KIND = "wuxia"


CLASSES = {cls.KIND: cls for cls in (T8ZhenzhenH3Turbo1MP, T8ZhenzhenH3Ref768P, T8ZhenzhenH3Wuxia1440P)}
