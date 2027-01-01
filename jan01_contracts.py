"""Gateway contracts: Qwen 4 speech, Qwen 3.5, Seedance Discount and studio video tools."""

import json
from math import isfinite

from io import BytesIO
import mimetypes
import av
from .nov21_low_price_nodes import Error, api
from .h3_comfy_contracts import slots
from .nov21_contracts import audio_bytes, boolean, choice, image_bytes, public_url, text

DISCOUNT = ["seedance-2.6-discount-t2v", "seedance-2.6-discount-i2v"]
DISCOUNT_RES = ["720p", "1080p", "2k", "4k"]
DISCOUNT_RATIOS = ["16:9", "4:3", "1:1", "3:4", "9:16", "21:9"]

TTS = "qwen-audio-4-tts"
ASR = "qwen-audio-4-asr"
QWEN = ["qwen-image-3.5-t2i", "qwen-image-3.5-i2i"]
DRAMA = "drama-script"
ERASE = "smart-erase"
ASTRA = "comfyui-astra-fi"
AVATAR = "comfyui-h3-dasiwa-avatar"
EVER = "comfyui-everworld-omni-1"
DASIWA = "comfyui-h3-dasiwa-v6"
SINGULAR = "comfyui-h3-singularity-v3"
EDIT = "comfyui-h3-video-edit"
MAGI = "magi-2-5"
# Number of numbered sockets, in upload order: images, videos, audio.
CAPS = {
    DRAMA: (0, 100, 0),
    ERASE: (0, 1, 0),
    ASTRA: (0, 1, 0),
    AVATAR: (3, 0, 1),
    EVER: (2, 0, 0),
    DASIWA: (9, 0, 0),
    SINGULAR: (3, 0, 1),
    EDIT: (4, 1, 0),
    MAGI: (50, 10, 10),
}
RATIOS = ["16:9", "1:1", "2:3", "3:2", "3:4", "4:3", "9:16", "21:9"]
Q_RATIOS = ["adaptive", *RATIOS[:-1]]
MAGI_RATIOS = ["16:9", "9:16", "4:3", "1:1", "3:4", "21:9"]
PRESETS = ["all", "subtitle", "watermark", "subtitle+watermark"]
LANGS = (
    "auto zh-CN en-US ja-JP id-ID es-MX pt-BR de-DE fr-FR ko-KR fil-PH ms-MY th-TH "
    "ar-SA it-IT bn-BD el-GR nl-NL ru-RU tr-TR vi-VN pl-PL ro-RO ne-NP uk-UA yue-CN"
).split()
SIZES = ["auto", "ratio", "custom"]
EXTENSIONS = {"mp4", "mov", "flv", "ts", "avi", "wmv", "mkv"}


def number(opts, name, default, low, high, integer=True):
    value = opts.get(name, default)
    if (
        type(value) not in ((int,) if integer else (int, float))
        or not isfinite(value)
        or not low <= value <= high
    ):
        raise Error(f"{name}: expected {'integer ' if integer else ''}{low}–{high}")
    return value


def image_plan(opts, strict=False):
    model = choice(opts, "model", QWEN)
    edit = model == QWEN[1]
    images = slots(opts, "image", 10 if edit else 0)
    if strict and edit and not images:
        raise Error("Qwen 3.5 editing requires 1–10 images")
    meta = {}
    body = {"model": model, "prompt": text(opts, "prompt", 3000, required=strict).strip(), "metadata": meta}
    body["n"] = number(opts, "n", 1, 1, 6)
    size = choice(opts, "size_mode", SIZES)
    if size == "custom":
        dims = [number(opts, name, 1024, 512, 2048) for name in ("width", "height")]
        body["size"] = f"{dims[0]}*{dims[1]}"
    elif size == "ratio":
        meta.update(ratio=choice(opts, "ratio", Q_RATIOS), resolution=choice(opts, "resolution", ["1k", "2k"]))
    for key in ("prompt_extend", "enable_thinking"):
        meta[key] = boolean(opts, key) if key in opts else True
    if meta["prompt_extend"]:
        meta["prompt_extend_mode"] = choice(opts, "prompt_extend_mode", ["agent", "direct"])
    meta["force_rgba"] = boolean(opts, "force_rgba")
    if edit:
        meta["consistent_edit"] = boolean(opts, "consistent_edit")
        if meta["consistent_edit"] and meta["force_rgba"]:
            raise Error("consistent_edit and force_rgba are mutually exclusive")
    seed = number(opts, "seed", -1, -1, 2147483647)
    if seed >= 0:
        meta["seed"] = seed
    return body, images


def erase_rules(raw):
    try:
        items = json.loads(raw)
    except (TypeError, ValueError) as exc:
        raise Error("erase_hint_rules: invalid JSON") from exc
    if not isinstance(items, list) or not 1 <= len(items) <= 400:
        raise Error("Manual mode requires 1–400 erase rules")
    times = {"startTime", "endTime"}
    box = {"topLeftX", "topLeftY", "bottomRightX", "bottomRightY"}
    for rule in items:
        if not isinstance(rule, dict) or not rule or rule.keys() - (times | box):
            raise Error("Each rule must contain a time range and/or rectangle")
        for keys in (times, box):
            if keys.intersection(rule) and not keys.issubset(rule):
                raise Error("Incomplete time range or rectangle")
        for key, value in rule.items():
            if (
                type(value) not in (int, float)
                or not isfinite(value)
                or value < 0
                or (key in box and value > 1)
            ):
                raise Error(f"Invalid value for {key}")
        if times.issubset(rule) and rule["startTime"] >= rule["endTime"]:
            raise Error("startTime must be before endTime")
        if box.issubset(rule) and any(rule["topLeft" + a] >= rule["bottomRight" + a] for a in "XY"):
            raise Error("Invalid rectangle: topLeft must precede bottomRight")
    return items


def video_plan(model, opts, strict=False):
    choice(opts, "model", [model])
    meta = {}
    body = {"model": model, "metadata": meta}
    refs = {}
    for name, limit in zip(("image", "video", "audio"), CAPS[model]):
        refs[name] = slots(opts, name, limit)
        if strict and model != MAGI and limit and not refs[name]:
            raise Error(f"{model} requires {name}1")
    if model == DRAMA:
        meta.update(
            return_pkg=boolean(opts, "return_pkg"),
            output_language=choice(opts, "output_language", ["zh-CN", "en-US"]),
        )
        voice = choice(opts, "voice_language", LANGS)
        if voice != "auto":
            meta["voice_language"] = voice
        for name, limit in (("script_format_instructions", 4096), ("script_format_example", 16384)):
            value = text(opts, name, limit)
            if value.strip():
                meta[name] = value
    elif model == ERASE:
        meta.update(
            presets=choice(opts, "presets", PRESETS).split("+"),
            mode=choice(opts, "mode", ["auto", "manual"]),
            output_format=choice(opts, "output_format", ["mp4", "mov"]),
            output_encode_mode=choice(opts, "output_encode_mode", ["Quality", "Size"]),
        )
        if meta["mode"] == "manual":
            meta["erase_hint_rules"] = erase_rules(opts.get("erase_hint_rules"))
    elif model == ASTRA:
        meta["frame_rate"] = number(opts, "frame_rate", 60, 2, 120)
    else:
        limit = 15000 if model == MAGI else 2000 if model == EDIT else 5000
        body["prompt"] = text(opts, "prompt", limit, required=strict).strip()
        if model == MAGI:
            body["seconds"] = str(number(opts, "seconds", 5, 4, 30))
            meta.update(
                resolution=choice(opts, "resolution", ["1080p"]), ratio=choice(opts, "ratio", MAGI_RATIOS)
            )
        else:
            default, maximum = 15, 20
            if model == EDIT:
                default, maximum = 5, 15
                meta["resolution"] = choice(opts, "resolution", ["480p", "768p"])
                for key in ("compare", "enhance_prompt"):
                    meta[key] = boolean(opts, key) if key in opts else True
            elif model != EVER:
                meta["ratio"] = choice(opts, "ratio", RATIOS)
                if model == DASIWA:
                    default = 20
                    meta.update(
                        resolution=choice(opts, "resolution", ["0.3MP"]),
                        motion_strength=number(opts, "motion_strength", 2, 1, 5),
                    )
                else:
                    meta["resolution"] = choice(opts, "resolution", ["0.7MP", "0.3MP"])
                    if model == SINGULAR:
                        maximum = 15 if meta["resolution"] == "0.7MP" else 25
            meta["duration_seconds"] = number(opts, "duration_seconds", default, 5, maximum)
    return body, refs


def video_media(video, index):
    data, ext = api.video_to_upload_bytes(video, extensions=EXTENSIONS)
    filename = f"video{index}.{ext}"
    mime = {"mp4": "video/mp4", "mov": "video/quicktime"}.get(ext)
    return ext, ("video_url", filename, mime or mimetypes.guess_type(filename)[0] or "video/mp4", data)


def probe_video(data):
    with av.open(BytesIO(data)) as container:
        stream = container.streams.video[0]
        next(container.decode(video=0))
        duration = (
            float(stream.duration * stream.time_base)
            if stream.duration
            else (container.duration or 0) / av.time_base
        )
        return dict(
            duration=duration, width=stream.width, height=stream.height, fps=float(stream.average_rate or 0)
        )


def prepare_video(model, opts):
    body, refs = video_plan(model, opts, True)
    meta = body["metadata"]
    max_bytes = None if model == MAGI else 20_000_000 if model == EDIT else 30 * 1024**2
    media = [
        ("images", f"image{i}.png", "image/png", image_bytes(value, f"image{i}", max_bytes))
        for i, value in refs["image"]
    ]
    for i, value in refs["audio"]:
        wav = audio_bytes(value, None if model == MAGI else 50 * 1024**2)
        if value["waveform"].shape[-1] < value["sample_rate"] * meta.get("duration_seconds", 2):
            raise Error(f"audio{i} is shorter than the required duration")
        media.append(("audio_urls" if model == MAGI else "audio_url", f"audio{i}.wav", "audio/wav", wav))
    total, size = 0, None
    for i, video in refs["video"]:
        ext, part = video_media(video, i)
        if model == ASTRA and ext not in ("mp4", "mov"):
            raise Error("Astra FI requires MP4 or MOV")
        if model == EDIT and (ext != "mp4" or len(part[3]) > 50_000_000):
            raise Error("H3 Video Edit requires MP4 up to 50 MB")
        try:
            info = probe_video(part[3])
        except Exception as exc:
            raise Error(f"Cannot read video{i}") from exc
        length, dims = info["duration"], (info["width"], info["height"])
        if not isfinite(length) or length <= 0 or min(dims) <= 0:
            raise Error(f"Invalid video{i} duration or dimensions")
        total += length
        if model == DRAMA and (length > 7200 or total > 18000 or size and size != dims):
            raise Error("Use equal dimensions, at most 120 min per episode and 300 min total")
        size = dims
        if model == ERASE and max(dims) > 3840:
            raise Error("Smart Erase: maximum long edge 3840")
        if model == ASTRA:
            if not 5 <= length <= 45 or max(dims) > 1920 or min(dims) > 1080 or not 0 < info["fps"] <= 60:
                raise Error("Astra FI requires 5–45 seconds, up to 1920×1080 and 60 fps")
            if meta["frame_rate"] <= info["fps"]:
                raise Error("Target frame rate must exceed source frame rate")
        if model in (MAGI, EDIT) and length < meta.get("duration_seconds", 2):
            raise Error(f"video{i} is shorter than the required duration")
        media.append(part)
    return body, media


def result_urls(final, key, *, allow_empty=False):
    data = final.get("data") or {}
    urls = ((data.get("data") or {}).get("content") or {}).get(key) or []
    if key == "file_urls" and not urls:
        single = ((data.get("data") or {}).get("content") or {}).get("file_url")
        if single:
            urls = [single]
    if not isinstance(urls, list):
        raise Error(f"Invalid {key} in response")
    primary = data.get("result_url") or final.get("result_url")
    # The gateway also synthesizes a video-content URL for text-only scripts.
    # It is not a downloadable file; their payload is already in result_text.
    if (
        key == "file_urls"
        and primary
        and "/v1/videos/" in primary
        and primary.endswith("/content")
        and (allow_empty or urls)
    ):
        primary = None
    if primary and primary not in urls:
        urls = [primary, *urls]
    if (not urls and not allow_empty) or not all(public_url(u) for u in urls):
        raise Error(f"Missing or invalid {key} in response")
    return list(dict.fromkeys(urls))


def speech_plan(opts, strict):
    fmt = choice(opts, "response_format", ["wav", "mp3"])
    speed = opts.get("speed", 1.0)
    if type(speed) not in (float, int) or not isfinite(speed) or speed <= 0:
        raise Error("speed must be positive")
    body = {
        "model": TTS,
        "input": text(opts, "text", 2000, required=strict),
        "speed": speed,
        "response_format": fmt,
    }
    return body


def speech(body, config):
    # Synchronous binary response; do not repeat a possibly accepted POST.
    try:
        with api._get_session().post(
            config["base_url"] + "/v1/audio/speech",
            headers=api._headers(config["api_key"]),
            json=body,
            timeout=(15, max(120, config.get("timeout", 120))),
            allow_redirects=False,
        ) as response:
            if (
                response.status_code != 200
                or not response.content
                or "json" in response.headers.get("Content-Type", "")
            ):
                raise Error(
                    f"Speech rejected (HTTP {response.status_code}): "
                    + api.extract_error_message(api._response_json(response), "no audio returned")
                )
            return api.audio_bytes_to_comfy(response.content, body["response_format"], 24000)
    except api.requests.RequestException as exc:
        raise Error(f"Speech connection failed ({type(exc).__name__}); request was not repeated") from None


def script_type(path):
    with path.open("rb") as stream:
        header = stream.read(512)
    if header.startswith(b"\x1f\x8b"):
        return None, "gz"
    if header.startswith(b"PK"):
        return None, "zip"
    if b"\x00" in header or header.lstrip().lower().startswith((b"<html", b"<!doctype")):
        raise Error("Invalid script attachment")
    return None, "md"


def save_script(script):
    import uuid
    from .image_artifacts import output_target

    _, stem = output_target("zhenzhen/drama_script")
    stem.parent.mkdir(parents=True, exist_ok=True)
    path = stem.with_name(stem.name + "_" + uuid.uuid4().hex + ".md")
    with path.open("x", encoding="utf8", newline="") as f:
        f.write(script)
    return str(path)


def read_script(paths):
    """Preview Markdown if available. Never unpack a downloaded archive onto disk."""
    import gzip
    import tarfile
    from pathlib import Path

    limit = 4 * 1024**2
    for name in paths:
        path = Path(name)
        if path.suffix.lower() in (".md", ".markdown", ".txt"):
            with path.open("rb") as f:
                return f.read(limit).decode("utf-8-sig", errors="replace")
    for name in paths:
        with open(name, "rb") as f:
            if f.read(2) != b"\x1f\x8b":
                continue
        with gzip.open(name, "rb") as f:
            data = f.read(limit)
        if data.lstrip().startswith((b"{", b"[")):
            return data.decode("utf8", errors="replace")
        try:
            with tarfile.open(name, "r|gz") as package:
                for member in package:
                    if member.offset > 32 * 1024**2:
                        break
                    if member.isfile() and member.name.lower().endswith((".md", ".markdown")):
                        return package.extractfile(member).read(limit).decode("utf-8-sig", errors="replace")
        except tarfile.TarError:
            continue
    return "\n".join(paths)
