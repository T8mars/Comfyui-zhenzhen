"""Low Price channel: December 24 video and image generation nodes."""
import re

from .dec06_low_price_nodes import video_material
from .dec18_low_price_nodes import volc_public_url
from .dec19_low_price_nodes import MiB, RATIOS, URL_INPUTS, apply_urls, inputs, references
from .dec20_low_price_nodes import _OriginalPNG
from .dec24_text_audio import Embeddings, InworldSTT, InworldTTS, SubQ, VoxtralSTT, VoxtralTTS
from .h3_comfy_contracts import slots as linked_slots
from .kling_v4_low_price_nodes import probe_video
from .nov21_contracts import audio_bytes, choice, image_bytes, text
from .nov21_low_price_nodes import OPTIONS, PROMPT, Error, _LegacyVideoNode, api, combo


def integer(v, key, default, minimum, maximum):
    value = v.get(key, default)
    if type(value) is not int or not minimum <= value <= maximum:
        raise Error(f"{key} must be an integer in {minimum}–{maximum}")
    return value


class TudouDrama(_LegacyVideoNode):
    MODEL = "minimax-h3-turbo/se-tudou-drama"
    RESOLUTIONS = ["480p", "608p", "672p", "704p", "768p", "1088p"]
    DESCRIPTION = ("土豆文武短剧。最多 9 张图（单张 20 MiB，合计 80 MiB）、3 段音频（共 15 秒、10 MiB）。"
                   "参考顺序按已连接的插口编号排列。仅本节点的 seed 发送给模型。")
    SEEDANCE_EXPLICIT_CACHE_ONLY_SEED = False
    validate_upload_url = staticmethod(volc_public_url)

    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {
            "model": combo([cls.MODEL]),
            "prompt": ("STRING", {"multiline": True, "default": "", "tooltip":
                                  "最多 10000 UTF-8 字节，<Picture 1>、<Audio 1> 分别指第一张图和第一段音频。"}),
            "seconds": ("INT", {"default": 5, "min": 3, "max": 15}),
            "resolution": combo(cls.RESOLUTIONS), "ratio": combo(RATIOS[:-1]),
        }, "optional": {**inputs((9, 0, 3)), "image_urls": URL_INPUTS["image_urls"],
                        "audio_urls": URL_INPUTS["audio_urls"], **OPTIONS,
                        "seed": ("INT", {"default": -1, "min": -1, "max": 2147483647,
                                         "control_after_generate": True, "tooltip": "-1 不发送 seed；0 也是有效种子。"})}}

    @classmethod
    def plan(cls, v, strict):
        prompt = text(v, "prompt", required=strict).strip()
        if len(prompt.encode("utf-8")) > 10000:
            raise Error("Prompt exceeds 10000 UTF-8 bytes")
        if v.get("video_url"):
            raise Error("Tudou does not support video references")
        local, urls = references(v, (9, 0, 3))
        if strict:
            for tag, family in (("Picture", "image"), ("Audio", "audio")):
                count = len(local[family]) + len(urls[family])
                valid = {str(i) for i in range(1, count + 1)}
                for n in re.findall(r"<" + tag + r"\s+([0-9]+)>", prompt, re.IGNORECASE):
                    if n.lstrip("0") not in valid:
                        raise Error(f"<{tag} {n}> does not match any supplied reference")
        meta = {"resolution": choice(v, "resolution", cls.RESOLUTIONS), "ratio": choice(v, "ratio", RATIOS[:-1])}
        seed = integer(v, "seed", -1, -1, 2147483647)
        if seed >= 0:
            meta["seed"] = seed
        body = {"model": choice(v, "model", [cls.MODEL]), "prompt": prompt,
                "seconds": str(integer(v, "seconds", 5, 3, 15)), "metadata": meta}
        return apply_urls(body, urls), local

    def execute(self, api_config=None, skip_error=False, seed=-1, **values):
        return super().execute(api_config=api_config, skip_error=skip_error, seed=seed, **values)

    def prepare(self, values):
        body, refs = self.plan(values, True)
        materials = []
        size = 0
        for i, image in refs["image"]:
            data = image_bytes(image, f"image{i}", 20 * MiB)
            size += len(data)
            if size > 80 * MiB:
                raise Error("Total reference image size exceeds 80 MiB")
            materials.append(("images", f"image{i}.png", "image/png", data))
        size, seconds = 0, 0
        for i, clip in refs["audio"]:
            data = audio_bytes(clip, 10 * MiB)
            size += len(data)
            seconds += clip["waveform"].shape[-1] / clip["sample_rate"]
            if seconds > 15 or size > 10 * MiB:
                raise Error("Total audio must not exceed 15 seconds or 10 MiB")
            materials.append(("audio_urls", f"audio{i}.wav", "audio/wav", data))
        return body, materials


class MossKrea2(_OriginalPNG):
    MODEL = "comfyui-moss-krea2"
    PREFIX = "zhenzhen/moss-krea2"
    RATIOS = ["3:4", "1:1", "4:3", "16:9", "9:16"]
    RESOLUTIONS = ["1k", "2k", "4k"]
    DESCRIPTION = "MOSS + Krea 2：纯文生图，最多 4000 字符。保存一张原始 PNG。"

    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {"model": combo([cls.MODEL]), "prompt": PROMPT,
                             "ratio": combo(cls.RATIOS), "resolution": combo(cls.RESOLUTIONS)},
                "optional": OPTIONS.copy()}

    @classmethod
    def plan(cls, v, strict):
        linked_slots(v, "image", 0)
        return {"model": choice(v, "model", [cls.MODEL]),
                "prompt": text(v, "prompt", maximum=4000, required=strict).strip(),
                "metadata": {"ratio": choice(v, "ratio", cls.RATIOS),
                             "resolution": choice(v, "resolution", cls.RESOLUTIONS)}}, []


class AliyunVideoSuperres(_LegacyVideoNode):
    MODEL = "aliyun-video-superres"
    DESCRIPTION = "阿里云视频超分：宽高各 2 倍，最高 4K。短边 ≥360，宽×高 ≤3584000。MP4/MOV 本地上传最多 50 MB，更大文件请用公开链接（≤1024 MB）。"
    validate_upload_url = staticmethod(volc_public_url)

    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {"model": combo([cls.MODEL]),
                             "bitrate": ("INT", {"default": 10, "min": 1, "max": 20, "tooltip": "输出码率 Mbps"})},
                "optional": {"video1": (api.VIDEO_TYPE,), "video_url": ("STRING", {
                    "default": "", "tooltip": "单条公开 HTTPS MP4/MOV 地址，与本地 video1 二选一。"}), **OPTIONS}}

    @classmethod
    def plan(cls, v, strict):
        local = linked_slots(v, "video", 1)
        url = text(v, "video_url").strip()
        if url and (any(c.isspace() for c in url) or not volc_public_url(url)):
            raise Error("Expected one public HTTPS video URL")
        if (url and local) or (strict and not (local or url)):
            raise Error("Choose exactly one of video1 or video_url")
        meta = {"bitrate": integer(v, "bitrate", 10, 1, 20)}
        if url:
            meta["video_url"] = [url]
        return {"model": choice(v, "model", [cls.MODEL]), "metadata": meta}, local

    def prepare(self, values):
        body, local = self.plan(values, True)
        media = video_material([("video1", value) for _, value in local])
        for _, filename, _, data in media:
            try:
                info = probe_video(data, filename.rsplit(".", 1)[-1])
            except Exception as exc:
                raise Error("Cannot decode the source MP4/MOV video") from exc
            width, height = info["width"], info["height"]
            if min(width, height) < 360 or width * height > 3584000:
                raise Error("Short edge must be at least 360px and total pixels at most 3584000")
        return body, media


CLASSES = (TudouDrama, MossKrea2, Embeddings, AliyunVideoSuperres, InworldSTT, InworldTTS, SubQ, VoxtralSTT, VoxtralTTS)
KEYS = tuple(f"T8Zhenzhen_{name}_LowPrice" for name in (
    "H3_Tudou_Drama", "MOSS_Krea2", "Text_Embeddings", "Aliyun_Video_Superres", "Inworld_STT", "Inworld_TTS2",
    "SubQ_Snap_13", "Voxtral_Transcribe_31", "Voxtral_TTS_31"))
TITLES = tuple(f"zhenzhen-{title}（平价小屋）" for title in (
    "MiniMax H3 Turbo 土豆文武短剧", "MOSS Krea 2 文生图", "Embeddings 文本向量 / 相似度",
    "Aliyun 阿里云视频超分 2×", "Inworld STT 1.5 语音转写", "Inworld TTS 2 / Flash 语音合成",
    "SubQ Snap 1.3 图文决策", "Voxtral Transcribe 3.1 语音转写", "Voxtral Mini TTS 3.1 语音合成"))
