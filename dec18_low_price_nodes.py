"""Muse 2 and Volc subtitle erase through the Low Price API."""
import io
from ipaddress import ip_address
from pathlib import Path
from urllib.parse import urlsplit

import av

from .dec06_low_price_nodes import URL, _Image, enum, number
from .nov21_contracts import public_url
from .nov21_low_price_nodes import (
    Error, OPTIONS, PROMPT, _LegacyVideoNode, api, combo,
    poll_kling_task, result, slots, submit_kling_task,
)
from .preview_muse_flux_low_price_nodes import MUSE_REFERENCE_BYTES, MUSE_SIZES, encode_references, references
from .seedream55_contracts import download_original


IMAGE = "zhenzhen-image-muse2"
VIDEO = "zhenzhen-video-muse2"
VOLC = "volc-subtitle-erase"
SIZES = [*MUSE_SIZES, "21:9"]
IMAGE_RESOLUTIONS = ["1K", "2K", "4MP"]
VIDEO_MODES = ["auto", "frame", "reference"]
VOLC_MODES = ["standard", "high_precision"]
VOLC_TYPES = ["subtitle", "text"]
VOLC_ENCODINGS = ["size", "quality"]
VIDEO_LIMIT = 500_000_000
VIDEO_MIME = {"mp4": "video/mp4", "mov": "video/quicktime", "m4v": "video/x-m4v", "webm": "video/webm"}
KEYS = (
    "T8Zhenzhen_Muse_Image_2_LowPrice",
    "T8Zhenzhen_Muse_Video_2_LowPrice",
    "T8Zhenzhen_Volc_Subtitle_Erase_LowPrice",
)


def muse_body(values, strict, model):
    prompt = values.get("prompt", "")
    if not isinstance(prompt, str) or (strict and not prompt.strip()):
        raise Error("A non-empty prompt is required")
    return {"model": model, "prompt": prompt.strip(), "n": 1, "size": enum(values, "size", SIZES)}


def muse_materials(values):
    return [("images", f"muse2_reference_{index}.png", "image/png", data)
            for index, data in encode_references(values, 10, total=MUSE_REFERENCE_BYTES)]


class MuseImage2(_Image):
    DESCRIPTION = "Muse Image 2: text-to-image or edit with up to 10 still images (11 MiB total). Saves the original image."
    RETURN_TYPES = (*_Image.RETURN_TYPES, "STRING")
    RETURN_NAMES = (*_Image.RETURN_NAMES, "local_path")

    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {"prompt": PROMPT, "size": combo(SIZES), "resolution": combo(IMAGE_RESOLUTIONS)},
                "optional": {**slots("image", 10, "IMAGE"), **OPTIONS}}

    @staticmethod
    def plan(values, strict):
        references(values, 10)
        return {**muse_body(values, strict, IMAGE), "resolution": enum(values, "resolution", IMAGE_RESOLUTIONS)}

    def prepare(self, values):
        return self.plan(values, True), muse_materials(values)

    def run(self, prepared, config, progress):
        # Adapt the common image result to append the local path without moving existing output types.
        outputs = super().run(prepared, config, progress)
        image, url, path, task, raw = outputs["result"]
        outputs["result"] = (image, url, task, raw, path)
        return outputs

    def read_image(self, url):
        image, _mask, path, _entry = download_original(url, "zhenzhen/muse-image-2")
        return image, url, path

    def error_result(self, message):
        outputs = super().error_result(message)
        outputs["result"] += ("",)
        return outputs


class MuseVideo2(_LegacyVideoNode):
    DESCRIPTION = "720p with audio, 4–30 seconds. Auto: text only or first image as first frame; Frame: exactly one image; Reference: 1–10 images."
    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {"prompt": PROMPT, "size": combo(SIZES),
                            "duration": ("INT", {"default": 10, "min": 4, "max": 30}),
                            "generation_type": combo(VIDEO_MODES)},
                "optional": {**slots("image", 10, "IMAGE"), **OPTIONS}}

    @staticmethod
    def plan(values, strict):
        body = muse_body(values, strict, VIDEO)
        mode = enum(values, "generation_type", VIDEO_MODES)
        count = len(references(values, 10))
        if mode == "frame" and (count > 1 or (strict and count != 1)):
            raise Error("Muse Video 2 frame mode requires exactly one image")
        if strict and mode == "reference" and not count:
            raise Error("Muse Video 2 reference mode requires 1–10 images")
        return {**body, "duration": number(values, "duration", 4, 30, 10),
                "resolution": "720p", "audio": True, "generation_type": mode}

    def prepare(self, values):
        return self.plan(values, True), muse_materials(values)


def volc_video(source):
    if hasattr(source, "get_stream_source"):
        source = source.get_stream_source()
    ext = None
    if isinstance(source, (str, Path)):
        path = Path(source)
        ext = path.suffix.removeprefix(".").lower()
        if ext not in VIDEO_MIME:
            raise Error("Volc accepts MP4, MOV, M4V or WEBM")
        if path.stat().st_size > VIDEO_LIMIT:
            raise Error("Volc input must not exceed 500 MB")
        with path.open("rb") as f:
            data = f.read(VIDEO_LIMIT + 1)
    elif hasattr(source, "read") and hasattr(source, "seek"):
        pos = source.tell()
        try:
            source.seek(0)
            data = source.read(VIDEO_LIMIT + 1)
        finally:
            source.seek(pos)
    else:
        raise Error("Connect a video from Load Video or enter a public HTTPS URL")
    if not data or len(data) > VIDEO_LIMIT:
        raise Error("Volc needs a non-empty video up to 500 MB")
    try:
        with av.open(io.BytesIO(data)) as media:
            kinds = set(media.format.name.split(","))
            if not media.streams.video:
                raise ValueError("No video stream")
            if "webm" in kinds and b"webm" in data[:64]:
                detected = "webm"
            elif {"mp4", "mov"} & kinds:
                detected = ext if ext in ("mp4", "mov", "m4v") else "mp4"
            else:
                raise ValueError("Unsupported container")
            if ext and detected != ext:
                raise ValueError("Video container does not match file extension")
    except (av.FFmpegError, ValueError) as exc:
        raise Error("Volc requires a valid MP4, MOV, M4V or WEBM video") from exc
    return f"volc_source.{detected}", VIDEO_MIME[detected], data


def volc_public_url(url):
    if not public_url(url, https=True):
        return False
    host = urlsplit(url).hostname.lower().rstrip(".")
    if host == "localhost" or host.endswith((".localhost", ".local")):
        return False
    try:
        return ip_address(host).is_global
    except ValueError:
        return True


class VolcSubtitleErase(_LegacyVideoNode):
    DESCRIPTION = "Remove subtitles from one MP4/MOV/M4V/WEBM video (up to 500 MB). High precision adds subtitle/text and encoding controls."

    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {"mode": combo(VOLC_MODES), "erase_type": combo(VOLC_TYPES),
                             "encode_mode": combo(VOLC_ENCODINGS)},
                "optional": {"video1": (api.VIDEO_TYPE,), "video_url": URL, **OPTIONS}}

    @staticmethod
    def plan(values, strict):
        url = values.get("video_url", "")
        if not isinstance(url, str) or (url.strip() and not volc_public_url(url.strip())):
            raise Error("video_url must be public HTTPS")
        url = url.strip()
        source = values.get("video1")
        count = int(bool(url)) + int(source is not None)
        if count > 1 or (strict and count != 1):
            raise Error("Provide exactly one source: either video1 or video_url")
        mode = enum(values, "mode", VOLC_MODES)
        metadata = {"mode": mode}
        if mode == "high_precision":
            metadata.update(erase_type=enum(values, "erase_type", VOLC_TYPES),
                            encode_mode=enum(values, "encode_mode", VOLC_ENCODINGS))
        if url:
            metadata["video_url"] = url
        return {"model": VOLC, "metadata": metadata}

    def prepare(self, values):
        body = self.plan(values, True)
        return body, volc_video(values["video1"]) if values.get("video1") is not None else None

    def run(self, prepared, config, progress):
        body, material = prepared
        if material:
            name, mime, data = material
            body["metadata"]["video_url"] = api.upload_media(data, name, mime, config)
        progress(15)
        task, _ = submit_kling_task(body, config, label=VOLC)
        progress(20)
        final = poll_kling_task(task, config, label=VOLC, on_progress=lambda value: progress(20 + value * .75))
        url = api.extract_legacy_video_url(final)
        video = api.download_video(url)
        progress(100)
        return result((video, url), task, final, [url])


CLASSES = (MuseImage2, MuseVideo2, VolcSubtitleErase)
TITLES = ("zhenzhen-Muse Image 2（平价小屋）", "zhenzhen-Muse Video 2（平价小屋）", "zhenzhen-火山字幕擦除（平价小屋）")
