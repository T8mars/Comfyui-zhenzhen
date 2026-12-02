"""Hunyuan 3D 3.6 and Seed Audio 1.5 workflows for the Low Price channel."""

import io
import json
from urllib.parse import urlsplit
from zipfile import is_zipfile

from . import nov21_contracts as spec, seedance_low_price_nodes as api
from .aug22_low_price_nodes import download_glb, extract_3d_url, file3d_from_path, placeholder_file3d
from .h3_comfy_contracts import slots as media_slots
from .image_artifacts import download_file
from .kling_v4_low_price_nodes import poll_kling_task, submit_kling_task
from .nov05_low_price_nodes import poll_3d, submit_3d
from .nov21_low_price_nodes import OPTIONS, PROMPT, _LowPriceNode, combo, result, slots

Error = api.SeedanceLowPriceError
KEYS = dict(mesh="T8Zhenzhen_Hunyuan3D_36_LowPrice",
            audio="T8Zhenzhen_Seed_Audio_15_LowPrice",
            split="T8Zhenzhen_Seed_Audio_15_Separation_LowPrice",
            dub="T8Zhenzhen_Seed_Audio_15_Dubbing_LowPrice")
DISPLAY_NAMES = dict(mesh="zhenzhen-混元 3D v3.6 文生/图生（平价小屋）",
                     audio="zhenzhen-Seed Audio 1.5 音频生成/视频配音（平价小屋）",
                     split="zhenzhen-Seed Audio 1.5 音频分轨（平价小屋）",
                     dub="zhenzhen-Seed Audio 1.5 视频翻译配音（平价小屋）")
HY_TEXT = "hunyuan3d-v3.6-text-to-3d"
HY_IMAGE = "hunyuan3d-v3.6-image-to-3d"
VIEWS = "left right back top bottom left_front right_front".split()
STYLES = ["api_default", "qinghuaci", "china_style", "sculpture", "cartoon", "cyberpunk"]
GENERATE_AUDIO = "dola-seed-audio-1.5"
VOICE_MODELS = ["dola-seed-audio-1.5-video-voice-over", "doubao-seed-audio-1.5-video-voice-over"]
SPLIT_AUDIO = "dola-seed-audio-1.5-separation"
DUB_VIDEO = "dola-seed-audio-1.5-video-dubbing"
LANGUAGES = "zh en ja ko de fr pt-BR th id vi ms fil it ru nl pl tr sv es-ES es-MX ar pt-PT fi da no cs hu el ro hi".split()
RATES = ["8000", "16000", "24000", "32000", "44100", "48000"]
URL = ("STRING", {"default": ""})
FLAG = ("BOOLEAN", {"default": False})
VIDEO_INPUTS = {"video": (api.VIDEO_TYPE,), "video_url": ("STRING", {"default": "",
    "tooltip": "Public MP4/MOV URL. Use a URL when the local upload exceeds 50 MiB."})}


def default(values, field, choices, fallback):
    return spec.choice({field: fallback, **values}, field, choices)


def integer(values, name, low, high, initial):
    number = values.get(name, initial)
    if type(number) is not int or not low <= number <= high:
        raise Error(f"{name} must be an integer ({low}–{high})")
    return number


def int_spec(low, high, initial):
    return "INT", {"min": low, "max": high, "default": initial}


def public(values, key, extensions):
    url = spec.text(values, key).strip()
    if url and (not spec.public_url(url) or not urlsplit(url).path.lower().endswith(extensions)):
        raise Error(f"{key} must be a public HTTP(S) {' / '.join(extensions)} URL")
    return url


def shape(image, label, low, high):
    if not isinstance(image, api.torch.Tensor) or image.ndim != 4:
        raise Error(f"{label} requires a single IMAGE")
    height, width = image.shape[1:3]
    if not (low <= width <= high and low <= height <= high):
        raise Error(f"{label} sides must be {low}–{high} pixels")
    return width, height


def content_of(final):
    value = final
    for _ in range(4):
        if not isinstance(value, dict):
            break
        if isinstance(value.get("content"), dict):
            return value["content"]
        value = value.get("data")
    return {}


def artifact_urls(values):
    if not isinstance(values, (list, tuple)):
        return []
    return [url.strip() for url in values if isinstance(url, str) and spec.public_url(url.strip())]


class Hunyuan36(_LowPriceNode):
    CATEGORY = _LowPriceNode.CATEGORY + "/3D"
    RETURN_TYPES = ("FILE_3D_GLB", "STRING", "STRING", "STRING", "STRING", "STRING")
    RETURN_NAMES = ("model_3d", "model_url", "local_path", "artifacts_json", "task_id", "response")

    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {
            "model": combo([HY_TEXT, HY_IMAGE]), "prompt": PROMPT,
            "generate_type": combo(["Normal", "Geometry"]), "face_count": int_spec(1000, 2000000, 2000000),
            "face_strict_mode": FLAG, "enable_pbr": FLAG,
            "texture_resolution": combo(["2k", "4k", "8k"], "4k"),
            "texture_format": combo(["jpeg", "png", "webp"]), "seamless_texture": FLAG,
            "style": combo(STYLES),
            "views": ("STRING", {"default": "", "tooltip": "Optional: comma-separated views of image2 onward. image1 is always the front view."}),
            "bake_lighting": FLAG, "ao_strength": ("FLOAT", {"default": 0.0, "min": 0.0, "max": 1.0, "step": 0.01}),
        }, "optional": {**slots("image", 8, "IMAGE"), **OPTIONS}}

    @staticmethod
    def plan(values, strict):
        model = spec.choice(values, "model", [HY_TEXT, HY_IMAGE])
        image_mode = model == HY_IMAGE
        images = media_slots(values, "image", 8)
        if strict and image_mode and (not images or [i for i, _ in images] != list(range(1, len(images) + 1))):
            raise Error("Image-to-3D requires 1–8 contiguous views starting at image1 (front)")
        if strict and not image_mode and images:
            raise Error("Text-to-3D does not accept reference images")
        kind = spec.choice(values, "generate_type", ["Normal", "Geometry"])
        body = dict(model=model, generate_type=kind,
                    face_count=integer(values, "face_count", 1000, 2000000, 2000000),
                    face_strict_mode=spec.boolean(values, "face_strict_mode"))
        if kind == "Normal":
            body.update(enable_pbr=spec.boolean(values, "enable_pbr"),
                        texture_resolution=default(values, "texture_resolution", ["2k", "4k", "8k"], "4k"),
                        texture_format=spec.choice(values, "texture_format", ["jpeg", "png", "webp"]),
                        seamless_texture=spec.boolean(values, "seamless_texture"))
        if image_mode:
            names = spec.text(values, "views").strip()
            if names:
                names = [name.strip() for name in names.split(",")]
                if any(name not in VIEWS for name in names) or len(set(names)) != len(names) or (
                        strict and len(names) != len(images) - 1):
                    raise Error("views must name each additional connected image once (image2 onward)")
                body["views"] = ",".join(names)
            if kind == "Normal":
                body["bake_lighting"] = spec.boolean(values, "bake_lighting")
                ao = values.get("ao_strength", 0)
                if not isinstance(ao, (int, float)) or not 0 <= ao <= 1:
                    raise Error("ao_strength must be between 0 and 1")
                if len(images) > 1:
                    body["ao_strength"] = ao
        else:
            body["prompt"] = spec.text(values, "prompt", 1024, required=strict).strip()
            style = spec.choice(values, "style", STYLES)
            if style != "api_default":
                body["style"] = style
        return body, images

    def prepare(self, values):
        body, images = self.plan(values, True)
        material = []
        for index, image in images:
            label = f"image{index}"
            shape(image, label, 128, 5000)
            material.append((f"hunyuan_{label}.png", spec.image_bytes(image, label, 10_000_000)))
        return body, material

    def run(self, prepared, config, progress):
        body, images = prepared
        if images:
            body["images"] = [api.upload_media(data, name, "image/png", config) for name, data in images]
        task, _ = submit_3d(body, config)
        progress(20)
        final = poll_3d(task, config)
        url = extract_3d_url(final)
        path = download_glb(url)
        files = [{"format": "glb", "path": path, "url": url}]
        warnings = []
        for extra in dict.fromkeys(artifact_urls(content_of(final).get("file_urls"))):
            if extra == url or not urlsplit(extra).path.lower().endswith(".zip"):
                continue
            try:
                def zip_check(part):
                    if not is_zipfile(part):
                        raise ValueError("Expected OBJ/texture ZIP")
                    return None, "zip"
                saved, _, _ = download_file(extra, "zhenzhen/hunyuan36_material", inspect=zip_check)
                files.append({"format": "zip", "path": saved, "url": extra})
            except (Error, OSError, ValueError) as error:
                files.append({"format": "zip", "url": extra, "error": type(error).__name__})
                warnings.append("The GLB is ready; an optional OBJ/texture ZIP could not be downloaded.")
        progress(100)
        return result((file3d_from_path(path), url, path, json.dumps(files, ensure_ascii=False)), task, final, [path, *warnings])

    def error_result(self, msg):
        return result((placeholder_file3d(msg), "", "", "[]"), "", {"error": msg}, [msg])


def audio_metadata(values, split=False):
    fmt = spec.choice(values, "format", ["wav", "mp3"] if split else ["wav", "mp3", "pcm", "ogg_opus"])
    rate = default(values, "sample_rate", RATES, "44100")
    data = {"format": fmt, "sample_rate": "48000" if fmt == "ogg_opus" else rate}
    if not split:
        data.update(speech_rate=integer(values, "speech_rate", -50, 100, 0),
                    loudness_rate=integer(values, "loudness_rate", -50, 100, 0),
                    pitch_rate=integer(values, "pitch_rate", -12, 12, 0))
    return data


def audio_widgets(split=False):
    fields = {"format": combo(["wav", "mp3"] if split else ["wav", "mp3", "pcm", "ogg_opus"]),
              "sample_rate": combo(RATES, "44100")}
    if not split:
        fields.update(speech_rate=int_spec(-50, 100, 0), loudness_rate=int_spec(-50, 100, 0), pitch_rate=int_spec(-12, 12, 0))
    return fields


def audio_material(audio, seconds_max, byte_max):
    data = spec.audio_bytes(audio, byte_max)
    wave = audio["waveform"]
    if not 2 * audio["sample_rate"] <= wave.shape[-1] <= seconds_max * audio["sample_rate"]:
        raise Error(f"Reference audio must last 2–{seconds_max} seconds")
    return data


def video_source(values, strict):
    link = public(values, "video_url", (".mp4", ".mov"))
    video = values.get("video")
    if strict and (video is None) == (not link):
        raise Error("Provide exactly one VIDEO input or video_url")
    return link, video


def video_material(value, dubbing=False):
    import av
    data, extension = api.video_to_upload_bytes(value)
    if extension not in {"mp4", "mov"}:
        raise Error("Seed Audio 1.5 accepts MP4 or MOV")
    with av.open(io.BytesIO(data)) as container:
        if not container.streams.video:
            raise Error("Input has no video stream")
        stream = container.streams.video[0]
        w, h = stream.width, stream.height
        duration = (float(stream.duration * stream.time_base) if stream.duration is not None and stream.time_base
                    else (container.duration or 0) / av.time_base)
        fps = float(stream.average_rate or 0)
        if not (w and h and 407696 <= w * h <= 2086876 and .4 <= w / h <= 2.5
                and 4 <= duration <= 360 and 12 <= fps <= 60):
            raise Error("Seed Audio video requires 4–360s, 12–60 fps, ratio 0.4–2.5 and 407696–2086876 pixels")
        if dubbing and not container.streams.audio:
            raise Error("Dubbing needs an audible Chinese or English speech track")
    return f"seed_audio_source.{extension}", "video/quicktime" if extension == "mov" else "video/mp4", data


def upload_all(body, materials, config, progress):
    for index, (field, name, mime, data) in enumerate(materials, 1):
        url = api.upload_media(data, name, mime, config)
        if field == "images":
            body.setdefault(field, []).append(url)
        elif field == "audio_urls":
            body["metadata"].setdefault(field, []).append(url)
        else:
            body["metadata"][field] = url
        progress(15 * index / len(materials))


def audio_job(prepared, config, progress):
    body, materials = prepared
    upload_all(body, materials, config, progress)
    task, _ = api.submit_audio_task(body, config, retry_server_errors=False)
    progress(20)
    final = api.poll_audio_task(task, config, on_progress=lambda value: progress(20 + .75 * value))
    return task, final, body["metadata"]


class SeedAudio15(_LowPriceNode):
    RETURN_TYPES = (api.AUDIO_TYPE, "STRING", "STRING", "STRING")
    RETURN_NAMES = ("audio", "audio_url", "task_id", "response")

    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {"model": combo([GENERATE_AUDIO, *VOICE_MODELS]), "prompt": PROMPT, **audio_widgets()},
                "optional": {"image1": ("IMAGE",), **slots("audio", 6, api.AUDIO_TYPE), **VIDEO_INPUTS, **OPTIONS}}

    @staticmethod
    def plan(values, strict):
        model = spec.choice(values, "model", [GENERATE_AUDIO, *VOICE_MODELS])
        metadata = audio_metadata(values)
        image = values.get("image1")
        audios = media_slots(values, "audio", 6)
        link = ""
        video = values.get("video")
        if model in VOICE_MODELS:
            link, video = video_source(values, strict)
            if strict and image is not None:
                raise Error("Video voice-over does not accept reference images")
        elif strict and (video is not None or values.get("video_url")):
            raise Error("Select a video voice-over model to use VIDEO")
        if strict and image is not None and audios:
            raise Error("Choose either one reference image or up to six reference audios")
        if link:
            metadata["video_url"] = link
        return {"model": model, "prompt": spec.text(values, "prompt", 5000, required=strict).strip(),
                "metadata": metadata}, image, audios, video

    def prepare(self, values):
        body, image, audios, video = self.plan(values, True)
        materials = []
        if image is not None:
            w, h = shape(image, "image1", 300, 6000)
            if not .4 <= w / h <= 2.5:
                raise Error("Seed Audio reference image ratio must be 0.4–2.5")
            materials.append(("images", "audio_reference.png", "image/png", spec.image_bytes(image, "image1", 9_999_999)))
        for idx, audio in audios:
            materials.append(("audio_urls", f"audio{idx}.wav", "audio/wav", audio_material(audio, 30, 15_000_000)))
        if video is not None:
            materials.append(("video_url", *video_material(video)))
        return body, materials

    def run(self, prepared, config, progress):
        task, final, metadata = audio_job(prepared, config, progress)
        url = api.extract_audio_url(final)
        audio = api.download_audio(url, metadata["format"], int(metadata["sample_rate"]))
        progress(100)
        return result((audio, url), task, final, [url])

    def error_result(self, msg):
        return result((api.make_error_audio(), ""), "", {"error": msg}, [msg])


def separation_records(final):
    content = content_of(final)
    rows = [row for row in content.get("stems", []) or [] if isinstance(row, dict)]
    urls = artifact_urls(content.get("audio_urls"))
    if not urls and rows:
        urls = artifact_urls([row.get("audio_url") for row in rows])
    if not urls:
        urls = api.extract_audio_urls(final)
    by_url = {row.get("audio_url"): row for row in rows if isinstance(row.get("audio_url"), str)}
    return [{**by_url.get(url, {}), "audio_url": url} for url in urls]


class SeedAudio15Separation(_LowPriceNode):
    RETURN_TYPES = (api.AUDIO_TYPE, "STRING", "STRING", "STRING")
    RETURN_NAMES = ("stems", "stems_json", "task_id", "response")
    OUTPUT_IS_LIST = (True, False, False, False)

    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {"prompt": PROMPT, **audio_widgets(split=True)},
                "optional": {"audio": (api.AUDIO_TYPE,), "audio_url": URL, **OPTIONS}}

    @staticmethod
    def plan(values, strict):
        audio = values.get("audio")
        url = public(values, "audio_url", (".wav", ".mp3"))
        if strict and (audio is None) == (not url):
            raise Error("Provide exactly one mixed AUDIO or public audio_url")
        metadata = audio_metadata(values, split=True)
        if url:
            metadata["audio_urls"] = [url]
        return {"model": SPLIT_AUDIO, "prompt": spec.text(values, "prompt", required=strict).strip(),
                "metadata": metadata}, audio

    def prepare(self, values):
        body, audio = self.plan(values, True)
        return body, [("audio_urls", "seed_audio_mix.wav", "audio/wav",
                       audio_material(audio, 360, 90_000_000))] if audio is not None else []

    def run(self, prepared, config, progress):
        task, final, metadata = audio_job(prepared, config, progress)
        records = separation_records(final)
        urls = [row["audio_url"] for row in records]
        tracks = [api.download_audio(url, metadata["format"], int(metadata["sample_rate"])) for url in urls]
        progress(100)
        return result((tracks, json.dumps(records, ensure_ascii=False)), task, final, urls)

    def error_result(self, msg):
        return result(([api.make_error_audio()], "[]"), "", {"error": msg}, [msg])


class SeedAudio15Dubbing(_LowPriceNode):
    COMFLY_CONCURRENT_DISABLED = True
    RETURN_TYPES = (api.VIDEO_TYPE, api.AUDIO_TYPE, "STRING", "STRING", "STRING", "STRING")
    RETURN_NAMES = ("video", "audio_tracks", "video_url", "audio_urls_json", "task_id", "response")
    OUTPUT_IS_LIST = (False, True, False, False, False, False)

    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {"target_language": combo(LANGUAGES, "ja"),
                             "dialogue_enhancement": combo(["off", "low", "medium", "high"])},
                "optional": {**VIDEO_INPUTS, "custom_subtitle_url": URL, **OPTIONS}}

    @staticmethod
    def plan(values, strict):
        link, video = video_source(values, strict)
        metadata = dict(target_language=default(values, "target_language", LANGUAGES, "ja"),
                        dialogue_enhancement=spec.choice(values, "dialogue_enhancement", ["off", "low", "medium", "high"]))
        subtitle = public(values, "custom_subtitle_url", (".srt",))
        if subtitle:
            metadata["custom_subtitle_url"] = subtitle
        if link:
            metadata["video_url"] = link
        return {"model": DUB_VIDEO, "metadata": metadata}, video

    def prepare(self, values):
        body, video = self.plan(values, True)
        return body, [("video_url", *video_material(video, dubbing=True))] if video is not None else []

    def run(self, prepared, config, progress):
        body, materials = prepared
        upload_all(body, materials, config, progress)
        task, _ = submit_kling_task(body, config, label=DUB_VIDEO)
        progress(20)
        final = poll_kling_task(task, config, label=DUB_VIDEO, on_progress=lambda value: progress(20 + .75 * value))
        url = api.extract_legacy_video_url(final)
        video = api.download_video(url)
        urls = artifact_urls(content_of(final).get("audio_urls"))
        tracks = [api.download_audio(track, "wav", 44100) for track in urls]
        progress(100)
        return result((video, tracks, url, json.dumps(urls)), task, final, [url, *urls])

    def error_result(self, msg):
        return result((api.make_error_video(msg), [api.make_error_audio()], "", "[]"), "", {"error": msg}, [msg])


CLASSES = dict(mesh=Hunyuan36, audio=SeedAudio15, split=SeedAudio15Separation, dub=SeedAudio15Dubbing)
