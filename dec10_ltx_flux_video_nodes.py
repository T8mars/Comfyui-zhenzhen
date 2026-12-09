"""LTX cleanup and FLUX 3.1 generation on the Zhenzhen Low Price endpoint."""

from math import isfinite

from .dec06_low_price_nodes import URL, URLS, MiB, image_material, refs, video_material, video_seconds
from .kling_v4_low_price_nodes import probe_video
from .nov21_contracts import audio_bytes, choice
from .nov21_low_price_nodes import OPTIONS, Error, _LegacyVideoNode, api, combo, slots

LTX = "ltx-subtitle-watermark-remove"
FLUX = "flux-3.1-video"
KEYS = ("T8Zhenzhen_LTX_Subtitle_Watermark_Remove_LowPrice", "T8Zhenzhen_Flux_31_Video_LowPrice")
MODES = ["auto", "text", "frame", "reference"]
RESOLUTIONS = ["720p", "1080p", "2K", "4K"]
RATIOS = ["auto", "21:9", "16:9", "4:3", "1:1", "3:4", "9:16", "2:1", "9:21"]
MAX_REFS = 8


class LTXSubtitleWatermarkRemove(_LegacyVideoNode):
    DESCRIPTION = "连接一段自有或已授权的 5–20 秒源视频，清理画面内字幕和水印。也可填写一个公开 HTTPS 视频链接。"

    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {}, "optional": {
            "video1": (api.VIDEO_TYPE,),
            "video_url": ("STRING", {**URL[1], "tooltip": "公开 HTTPS 视频链接，与本地视频二选一。远程素材时长由服务端核验。"}),
            **OPTIONS,
        }}

    @staticmethod
    def plan(values, strict=False):
        remote, local = refs(values, "video", 1)
        if strict and not (remote or local):
            raise Error("Connect one source VIDEO or enter a public HTTPS video URL")
        metadata = {"video_url": remote} if remote else {}
        return {"model": LTX, "metadata": metadata}, local

    def prepare(self, values):
        body, local = self.plan(values, True)
        media = video_material(local)
        if media:
            _, filename, _, data = media[0]
            extension = filename.rsplit(".", 1)[-1]
            if data[4:8] not in (b"ftyp", b"moov", b"mdat", b"free", b"wide"):
                raise Error("Source video must be a decodable MP4 or MOV")
            try:
                duration = probe_video(data, extension)["duration"]
            except Exception as exc:
                raise Error("Could not determine the source video duration") from exc
            if not isfinite(duration) or not 5 <= duration <= 20:
                raise Error("Source video duration must be from 5 to 20 seconds")
        return body, media


class Flux31Video(_LegacyVideoNode):
    DESCRIPTION = ("支持文生、单图首帧和多模态参考，始终生成音轨。自动模式下单图会用作首帧；"
                   "希望单图只做人物或风格参考时，请选 reference。图像、视频、音频合计最多 8 项。")

    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {
            "prompt": ("STRING", {"default": "", "multiline": True}),
            "generation_type": combo(MODES),
            "seconds": ("INT", {"default": 5, "min": 5, "max": 20}),
            "resolution": combo(RESOLUTIONS),
            "quality": combo(["high", "low"]),
            "ratio": combo(RATIOS),
        }, "optional": {
            **slots("image", MAX_REFS, "IMAGE"), **slots("video", MAX_REFS, api.VIDEO_TYPE),
            **slots("audio", MAX_REFS, api.AUDIO_TYPE),
            "image_urls": URLS, "video_urls": URLS, "audio_urls": URLS,
            **OPTIONS,
        }}

    @staticmethod
    def plan(values, strict=False):
        raw = values.get("prompt", "")
        if not isinstance(raw, str) or len(raw.strip()) > 10000 or ((strict or "prompt" in values) and not raw.strip()):
            raise Error("FLUX 3.1 Video prompt must contain 1–10000 characters")
        seconds = video_seconds(values, 5, 20, 5)
        mode = choice(values, "generation_type", MODES)
        ratio = choice(values, "ratio", RATIOS)
        metadata = {"resolution": choice(values, "resolution", RESOLUTIONS),
                    "quality": choice(values, "quality", ("high", "low"))}
        materials = {media: refs(values, media, MAX_REFS) for media in ("image", "video", "audio")}
        image_count, video_count, audio_count = [sum(map(len, material)) for material in materials.values()]
        total = image_count + video_count + audio_count
        if total > MAX_REFS:
            raise Error("Images, video and audio (including HTTPS URLs) may total at most eight")
        if mode == "text" and total:
            raise Error("Text mode does not accept reference media")
        if mode == "frame" and (video_count or audio_count or image_count > 1 or strict and image_count != 1):
            raise Error("Frame mode accepts exactly one first-frame image, no end frame, video or audio")
        if strict and mode == "reference" and not total:
            raise Error("Reference mode requires at least one image, video or audio")
        if mode != "auto":
            metadata["generation_type"] = mode
        if ratio != "auto":
            metadata["ratio"] = ratio
        body = {"model": FLUX, "prompt": raw.strip(), "seconds": seconds, "metadata": metadata}
        remote, _ = materials["image"]
        if remote:
            body["images"] = remote
        for family, field in (("video", "video_url"), ("audio", "audio_urls")):
            remote, _ = materials[family]
            if remote:
                metadata[field] = remote
        return body, {family: groups[1] for family, groups in materials.items()}

    def prepare(self, values):
        body, materials = self.plan(values, True)
        encoded = image_material(materials["image"]) + video_material(materials["video"])
        encoded.extend(("audio_urls", f"{name}.wav", "audio/wav", audio_bytes(tensor, 50 * MiB))
                       for name, tensor in materials["audio"])
        return body, encoded
