"""December Low Price models: documented request contracts and ComfyUI outputs."""
import io
import json
import re

import numpy as np
from PIL import Image

from . import nov21_contracts as spec, seedance_low_price_nodes as api
from .h3_comfy_contracts import slots as linked_slots
from .image_artifacts import download_file
from .seedream55_contracts import download_original
from .nov21_low_price_nodes import Error, OPTIONS, PROMPT, _LegacyVideoNode, _LowPriceNode, combo, result, slots

RMBG = "comfyui-rmbg3-background-removal"
FLASH = "comfyui-flashvsr-plus-2k"
RELAY = "comfyui-relayvsr-x2"
BEN3_MODEL = "comfyui-ben3-background-removal"
KANDINSKY = "comfyui-kandinsky-imagesr-2"
VIVIX = ["vivix-w1.2-global" + suffix for suffix in ("", "-auto", "-fast", "-ultrafast")]
PIXVERSE = ["pixverse-v6-max" + suffix for suffix in ("-global-i2v", "-global-t2v", "-i2v", "-t2v")]
FLUX = "flux-3.1-image"
NB3_MODEL = "zhenzhen-image-nb-3"
RECRAFT = "recraft-v2"
MAI = "mai-transcribe-2.5"
KEYS = {kind: f"T8Zhenzhen_{name}_LowPrice" for kind, name in {
    "rmbg": "RMBG3", "flash": "FlashVSR_Plus_2K", "kandinsky": "Kandinsky_ImageSR_2",
    "vivix": "Vivix_W12", "pixverse": "PixVerse_V6_Max", "flux": "Flux_31_Image",
    "recraft": "Recraft_V2", "mai": "MAI_Transcribe_25",
    "relay": "RelayVSR_X2", "ben3": "BEN3", "happywan": "HappyWan",
    "nb3": "NB_3",
}.items()}
MiB = 1024 ** 2
LIVE_SEED = lambda maximum: ("INT", {"default": -1, "min": -1, "max": maximum, "control_after_generate": True})
URL = ("STRING", {"default": "", "tooltip": "Optional direct public HTTPS URL; alternatively connect media."})
URLS = ("STRING", {"default": "", "multiline": True, "tooltip": "Optional public HTTPS URLs, one per line."})


def enum(values, name, choices, default=None):
    value = values.get(name, choices[0] if default is None else default)
    if value not in choices:
        raise Error(f"{name}: select one of {', '.join(choices)}")
    return value


def number(values, name, lo, hi, default):
    value = values.get(name, default)
    if type(value) is not int or not lo <= value <= hi:
        raise Error(f"{name} must be an integer from {lo} to {hi}")
    return value


def video_seconds(values, lo, hi, default):
    # Keep the widget numeric; the legacy gateway decodes its seconds field as a string.
    return str(number(values, "seconds", lo, hi, default))


def boolean(values, name, default):
    value = values.get(name, default)
    if type(value) is not bool:
        raise Error(f"{name} must be a boolean")
    return value


def text_field(values, name, limit, required=False):
    value = values.get(name, "")
    if not isinstance(value, str):
        raise Error(f"{name} must be text")
    value = value.strip()
    if len(value) > limit or (required and not value):
        raise Error(f"{name} must contain {'1' if required else '0'}–{limit} characters")
    return value


def refs(values, family, maximum):
    connections = [(f"{family}{index}", value) for index, value in linked_slots(values, family, maximum)]
    raw = values.get(f"{family}_urls", values.get(f"{family}_url", ""))
    if not isinstance(raw, str):
        raise Error(f"{family} URL needs text")
    urls = [u.strip() for u in raw.splitlines() if u.strip()]
    if any(not spec.public_url(u, https=True) for u in urls):
        raise Error(f"{family} URL must be public HTTPS")
    if len(connections) + len(urls) > maximum:
        raise Error(f"At most {maximum} {family} inputs (including URLs)")
    return urls, connections


def image_material(connections):
    return [("images", f"{name}.png", "image/png", spec.image_bytes(image, name, 50 * MiB))
            for name, image in connections]


def video_material(connections, upscale=False):
    uploads = []
    for name, video in connections:
        data, ext = api.video_to_upload_bytes(video)
        if ext not in ("mp4", "mov"):
            raise Error("Expected an MP4/MOV video")
        if upscale:
            import av
            with av.open(io.BytesIO(data)) as container:
                stream = next(iter(container.streams.video), None)
                if not stream:
                    raise Error("A video stream is required")
                if max(stream.width, stream.height) >= 2560:
                    raise Error("FlashVSR+ input long edge must be less than 2560")
                duration = float(stream.duration * stream.time_base) if stream.duration else (
                    container.duration / av.time_base if container.duration else None)
                if duration is not None and duration > 60:
                    raise Error("FlashVSR+ input duration must be at most 60 seconds")
        uploads.append(("video_url", f"{name}.{ext}", "video/quicktime" if ext == "mov" else "video/mp4", data))
    return uploads


def check_image(image, min_side=1, limit=None):
    spec.image_bytes(image, "image1", 50 * MiB)
    h, w = image.shape[1:3]
    if min(h, w) < min_side or (min_side == 256 and h * w > 50_000_000):
        raise Error("RMBG3 input must be at least 256 pixels on both sides and at most 50 megapixels")
    if limit and max(h, w) >= limit:
        raise Error(f"Input long edge must be less than {limit} for the selected resolution")


class _Image(_LowPriceNode):
    RETURN_TYPES = ("IMAGE", "STRING", "STRING", "STRING")
    RETURN_NAMES = ("image", "image_url", "task_id", "response")

    def prepare(self, values):
        body, connections = self.plan(values, True)
        return body, image_material(connections)

    def run(self, prepared, config, progress):
        body, materials = prepared
        for index, (_, name, mime, data) in enumerate(materials, 1):
            body.setdefault("images", []).append(api.upload_media(data, name, mime, config))
            progress(15 * index / len(materials))
        task, _ = api.submit_image_task(body, config, retry_server_errors=False)
        progress(20)
        final = api.poll_image_task(task, config, on_progress=lambda value: progress(20 + value * .75))
        urls = api.extract_image_urls(final)
        if len(urls) != 1:
            raise Error(f"{body['model']} expected one image, got {len(urls)}")
        output = self.image_result(body, task, final, urls)
        progress(100)
        return output

    def image_result(self, body, task, final, urls):
        return result(self.read_image(urls[0]), task, final, urls)

    def read_image(self, url):
        return api.download_image(url), url

    def error_result(self, message):
        return result((api.torch.zeros((1, 64, 64, 3)), ""), "", {"error": message}, [message])


class RMBG3(_Image):
    RETURN_TYPES = ("IMAGE", "MASK", "STRING", "STRING", "STRING", "STRING")
    RETURN_NAMES = ("image", "mask", "image_url", "local_path", "task_id", "response")
    DESCRIPTION = "Saves the original transparent PNG. Connect mask to Join Image with Alpha; white marks transparent pixels."
    RESULT_LABEL = "RMBG3"
    RESULT_PREFIX = "zhenzhen/rmbg3"

    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {"model": combo([RMBG]), "prompt": PROMPT},
                "optional": {"image1": ("IMAGE",), "image_url": URL, **OPTIONS}}

    @staticmethod
    def plan(v, strict):
        urls, local = refs(v, "image", 1)
        if strict and not (urls or local):
            raise Error("Connect one image or enter its public HTTPS URL")
        body = {"model": enum(v, "model", [RMBG])}
        prompt = text_field(v, "prompt", 300)
        if prompt:
            body["prompt"] = prompt
        if urls:
            body["images"] = urls
        return body, local

    def prepare(self, values):
        body, local = self.plan(values, True)
        for _, image in local:
            check_image(image, min_side=256)
        return body, image_material(local)

    def read_image(self, url):
        def decode(path):
            with Image.open(path) as image:
                if image.format != "PNG" or ("A" not in image.getbands() and "transparency" not in image.info):
                    raise Error(f"{self.RESULT_LABEL} did not return a PNG with alpha")
                rgba = np.array(image.convert("RGBA"))
            return rgba, "png"
        path, _, (rgba, _) = download_file(url, self.RESULT_PREFIX, inspect=decode)
        rgb = api.torch.from_numpy(np.ascontiguousarray(rgba[:, :, :3])).float()[None] / 255
        alpha = api.torch.from_numpy(np.ascontiguousarray(rgba[:, :, 3])).float()[None] / 255
        return rgb, 1.0 - alpha, url, path

    def error_result(self, message):
        return result((api.torch.zeros((1, 64, 64, 3)), api.torch.zeros((1, 64, 64)), "", ""),
                      "", {"error": message}, [message])


class BEN3(RMBG3):
    RESULT_LABEL = "BEN3"
    RESULT_PREFIX = "zhenzhen/ben3"

    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {"model": combo([BEN3_MODEL])},
                "optional": {"image1": ("IMAGE",), "image_url": URL, **OPTIONS}}

    @staticmethod
    def plan(v, strict):
        urls, local = refs(v, "image", 1)
        if strict and not (urls or local):
            raise Error("Connect one image or enter its public HTTPS URL")
        body = {"model": enum(v, "model", [BEN3_MODEL])}
        if urls:
            body["images"] = urls
        return body, local

    def prepare(self, values):
        body, local = self.plan(values, True)
        for _, image in local:
            if isinstance(image, api.torch.Tensor) and image.ndim == 4:
                h, w = image.shape[1:3]
                if min(h, w) < 256 or h * w > 64_000_000:
                    raise Error("BEN3 requires both sides to be at least 256 pixels and at most 64 megapixels total")
        return body, image_material(local)


class Kandinsky(_Image):
    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {"model": combo([KANDINSKY]), "resolution": combo(["2k", "4k"])},
                "optional": {"image1": ("IMAGE",), "image_url": URL, **OPTIONS}}

    @staticmethod
    def plan(v, strict):
        urls, local = refs(v, "image", 1)
        if strict and not (urls or local):
            raise Error("Connect one image or enter its public HTTPS URL")
        body = {"model": enum(v, "model", [KANDINSKY]), "metadata": {"resolution": enum(v, "resolution", ["2k", "4k"])}}
        if urls:
            body["images"] = urls
        return body, local

    def prepare(self, values):
        body, local = self.plan(values, True)
        for _, image in local:
            check_image(image, limit=2048 if body["metadata"]["resolution"] == "2k" else 4096)
        return body, image_material(local)


class FlashVSRPlus(_LegacyVideoNode):
    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {"model": combo([FLASH])},
                "optional": {"video1": (api.VIDEO_TYPE,), "video_url": URL, **OPTIONS}}

    @staticmethod
    def plan(v, strict):
        urls, local = refs(v, "video", 1)
        if strict and not (urls or local):
            raise Error("Connect one VIDEO or enter its public HTTPS URL")
        return {"model": enum(v, "model", [FLASH]), "metadata": {"video_url": urls}}, local

    def prepare(self, values):
        body, local = self.plan(values, True)
        return body, video_material(local, upscale=True)


def check_relay_video(width, height, fps, duration):
    size = tuple(sorted((width, height), reverse=True))
    if size[0] > 1920:
        raise Error("RelayVSR x2 input long edge must be at most 1920 pixels")
    if fps is not None and fps > 30:
        raise Error("RelayVSR x2 input must be at most 30 fps")
    # The API publishes shorter limits for these specific size/rate pairs.
    limits = {(1920, 1080): {24: 26, 30: 21}, (1280, 720): {30: 48}}
    max_seconds = limits.get(size, {}).get(fps, 60)
    if duration is not None and duration > max_seconds:
        raise Error(f"RelayVSR x2 input at this resolution and frame rate must be at most {max_seconds} seconds")


class RelayVSR(_LegacyVideoNode):
    DESCRIPTION = ("Doubles the source width and height. Output: HEVC 10-bit MP4. "
                   "Use a public HTTPS MP4/MOV direct link if the provider rejects its uploaded-file URL.")

    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {"model": combo([RELAY]), "detail": ("FLOAT", {
                    "default": 0.75, "min": 0.5, "max": 1.0, "step": 0.01,
                    "tooltip": "Detail strength. This does not change the 2× output size."})},
                "optional": {"video1": (api.VIDEO_TYPE,), "video_url": ("STRING", {
                    "default": "", "tooltip": "Public HTTPS MP4/MOV direct link. Use this if the upstream cannot read a local VIDEO upload."}),
                             **OPTIONS}}

    @staticmethod
    def plan(v, strict):
        urls, local = refs(v, "video", 1)
        if strict and not (urls or local):
            raise Error("Connect one VIDEO or enter its public HTTPS URL")
        detail = v.get("detail", 0.75)
        if type(detail) not in (float, int) or not 0.5 <= detail <= 1:
            raise Error("detail must be between 0.5 and 1")
        return {"model": enum(v, "model", [RELAY]), "metadata": {"video_url": urls, "detail": float(detail)}}, local

    def prepare(self, values):
        import av

        body, local = self.plan(values, True)
        materials = video_material(local)
        for _, _, _, data in materials:
            with av.open(io.BytesIO(data)) as container:
                stream = next(iter(container.streams.video), None)
                if stream is None:
                    raise Error("RelayVSR x2 requires a video stream")
                if stream.duration is not None and stream.time_base is not None:
                    duration = stream.duration * stream.time_base
                else:
                    duration = container.duration / av.time_base if container.duration is not None else None
                check_relay_video(stream.width, stream.height, stream.average_rate, duration)
        return body, materials

    def run(self, prepared, config, progress):
        try:
            return super().run(prepared, config, progress)
        except Error as exc:
            if prepared[1] and "video could not be read" in str(exc).lower() and "HTTP 400" in str(exc):
                raise Error(f"{exc}. Use a public HTTPS MP4/MOV direct link in video_url instead; disconnect video1.") from None
            raise


HAPPYWAN_MODELS = [
    f"happywan-{region}{tier}-{mode}"
    for region in ("", "global-") for tier in ("standard", "prime") for mode in ("t2v", "i2v", "r2v")
]
HAPPYWAN_CAPS = {"image": 50, "video": 10, "audio": 10}


def happywan_clip_duration(data, label):
    import av

    try:
        with av.open(io.BytesIO(data)) as source:
            track = next(iter(source.streams.video), None)
            if track is None:
                raise Error(f"{label} has no video stream")
            if track.average_rate is None or not 24 <= track.average_rate <= 60:
                raise Error(f"{label} must be 24–60 fps")
            if track.duration is not None and track.time_base is not None:
                return track.duration * track.time_base
            if source.duration is not None:
                from fractions import Fraction
                return Fraction(source.duration, av.time_base)
    except (av.error.FFmpegError, OSError) as error:
        raise Error(f"Cannot read {label} as MP4/MOV") from error
    raise Error(f"Cannot determine the duration of {label}")


def happywan_durations(family, values):
    if any(not 2 <= value <= 45 for value in values) or sum(values) > 45:
        raise Error(f"HappyWan {family}: 2–45 seconds per clip, at most 45 seconds total")


class HappyWan(_LegacyVideoNode):
    DESCRIPTION = ("HappyWan Standard / Prime, domestic and global. I2V: image1 is the first frame; image2 is optional. "
                   "R2V: reference, edit or Prime-only extend. Local video uploads use the gateway's 50 MB limit; "
                   "for files above that limit, use a public direct URL (up to 100 MB per clip).")
    RATIOS = ["adaptive", "16:9", "9:16", "4:3", "3:4", "1:1", "21:9"]

    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {
                    "model": combo(HAPPYWAN_MODELS), "prompt": PROMPT,
                    "seconds": ("INT", {"default": 5, "min": 2, "max": 45, "step": 1}),
                    "resolution": combo(["480p", "720p", "1080p"], "720p"),
                    "ratio": (cls.RATIOS, {"default": "adaptive", "tooltip": "Use adaptive for edit and extend."}),
                    "generate_audio": ("BOOLEAN", {"default": True}),
                }, "optional": {
                    **slots("image", HAPPYWAN_CAPS["image"], "IMAGE"),
                    **slots("video", HAPPYWAN_CAPS["video"], api.VIDEO_TYPE),
                    **slots("audio", HAPPYWAN_CAPS["audio"], api.AUDIO_TYPE),
                    **OPTIONS,
                    "reference_task_type": (["reference", "edit", "extend"], {"default": "reference",
                        "tooltip": "R2V only. Edit follows the first video; extend is Prime only and outputs the new segment."}),
                    "duration_mode": (["fixed", "auto"], {"default": "fixed",
                        "tooltip": "Auto is available on Prime; edit always follows the source duration."}),
                    **{f"{family}_urls": ("STRING", {"default": "", "multiline": True,
                        "tooltip": "Public HTTPS direct URL per line. In R2V, URLs precede connected inputs."})
                       for family in HAPPYWAN_CAPS},
                }}

    @classmethod
    def plan(cls, v, strict):
        model = enum(v, "model", HAPPYWAN_MODELS)
        mode = model.rsplit("-", 1)[-1]
        prime = "-prime-" in model
        task = enum(v, "reference_task_type", ["reference", "edit", "extend"]) if mode == "r2v" else "reference"
        duration_mode = enum(v, "duration_mode", ["fixed", "auto"])
        refs_by_kind = {kind: refs(v, kind, cap) for kind, cap in HAPPYWAN_CAPS.items()}
        count = {kind: len(urls) + len(local) for kind, (urls, local) in refs_by_kind.items()}
        ratio = enum(v, "ratio", cls.RATIOS)
        if strict:
            if mode == "t2v" and any(count.values()):
                raise Error("T2V does not accept reference media")
            if mode == "i2v":
                urls, local = refs_by_kind["image"]
                if not 1 <= count["image"] <= 2 or count["video"] or count["audio"]:
                    raise Error("I2V requires a first image and accepts only one optional last image")
                if urls and local:
                    raise Error("For I2V use image sockets or URLs, not both")
                if local and [name for name, _ in local] not in (["image1"], ["image1", "image2"]):
                    raise Error("Connect image1 as the first frame before connecting image2")
            if mode == "r2v" and not any(count.values()):
                raise Error("R2V requires at least one image, video, or audio reference")
            if task == "extend" and not prime:
                raise Error("Extend is available only on HappyWan Prime")
            if task in ("edit", "extend") and (not count["video"] or ratio != "adaptive"):
                raise Error("Edit and extend require a reference video and ratio=adaptive")
            if duration_mode == "auto" and not prime and task != "edit":
                raise Error("Automatic duration is available on Prime or when editing an existing video")

        meta = {"resolution": enum(v, "resolution", ["480p", "720p", "1080p"], "720p"),
                "ratio": ratio, "generate_audio": boolean(v, "generate_audio", True)}
        body = {"model": model, "prompt": text_field(v, "prompt", 20000, strict), "metadata": meta}
        if task == "edit" or duration_mode == "auto":
            meta["duration"] = -1
        else:
            body["seconds"] = video_seconds(v, 2, 45, 5)
        if mode == "r2v":
            meta["reference_task_type"] = task
        for kind, field in (("image", "images"), ("video", "video_url"), ("audio", "audio_urls")):
            urls, _ = refs_by_kind[kind]
            if urls:
                (body if kind == "image" else meta)[field] = urls
        return body, {kind: local for kind, (_, local) in refs_by_kind.items()}

    def prepare(self, values):
        from fractions import Fraction

        body, local = self.plan(values, True)
        images = [("images", f"{name}.png", "image/png", spec.image_bytes(img, name, 30_000_000))
                  for name, img in local["image"]]
        videos = video_material(local["video"])
        happywan_durations("video", [happywan_clip_duration(data, name) for _, name, _, data in videos])
        audios, durations = [], []
        for name, audio in local["audio"]:
            data = spec.audio_bytes(audio, 15_000_000)
            durations.append(Fraction(audio["waveform"].shape[-1], audio["sample_rate"]))
            audios.append(("audio_urls", f"{name}.wav", "audio/wav", data))
        happywan_durations("audio", durations)
        return body, [*images, *videos, *audios]


class PixVerse(_LegacyVideoNode):
    RATIOS = ["16:9", "4:3", "1:1", "3:4", "9:16", "2:3", "3:2", "21:9"]
    RESOLUTIONS = ["360p", "540p", "720p", "1080p"]

    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {"model": combo(PIXVERSE), "prompt": PROMPT,
                            "seconds": ("INT", {"default": 5, "min": 1, "max": 15}),
                            "resolution": combo(cls.RESOLUTIONS, "720p"), "ratio": combo(cls.RATIOS),
                            "generate_audio": ("BOOLEAN", {"default": True})},
                "optional": {"image1": ("IMAGE",), "image_url": URL, **OPTIONS}}

    @classmethod
    def plan(cls, v, strict):
        model = enum(v, "model", PIXVERSE)
        i2v = model.endswith("-i2v")
        urls, local = refs(v, "image", 1)
        if strict and i2v != bool(urls or local):
            raise Error("I2V requires one image; T2V does not accept reference images")
        body = {"model": model, "prompt": text_field(v, "prompt", 10000, strict),
                "seconds": video_seconds(v, 1, 15, 5),
                "metadata": {"resolution": enum(v, "resolution", cls.RESOLUTIONS, "720p"),
                             "generate_audio": boolean(v, "generate_audio", True)}}
        if i2v and urls:
            body["images"] = urls
        if not i2v:
            body["metadata"]["ratio"] = enum(v, "ratio", cls.RATIOS)
        return body, local if i2v else []

    def prepare(self, values):
        body, local = self.plan(values, True)
        return body, image_material(local)


class Vivix(_LegacyVideoNode):
    SEEDANCE_EXPLICIT_CACHE_ONLY_SEED = False
    MODES = ["auto", "text", "frame", "reference"]
    RATIOS = ["16:9", "9:16", "1:1", "4:3", "3:4"]
    RESOLUTIONS = ["720p", "1080p", "1440p"]

    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {"model": combo(VIVIX), "prompt": PROMPT, "generation_type": combo(cls.MODES),
                  "seconds": ("INT", {"default": 5, "min": 5, "max": 15}), "resolution": combo(cls.RESOLUTIONS),
                  "ratio": combo(cls.RATIOS), "pe_mode": combo(["standard", "enhanced"])},
                "optional": {**slots("image", 8, "IMAGE"), **slots("video", 4, api.VIDEO_TYPE),
                             **slots("audio", 4, api.AUDIO_TYPE), "image_urls": URLS, "video_urls": URLS,
                             "audio_urls": URLS, **OPTIONS, "seed": LIVE_SEED(2147483647)}}

    @classmethod
    def plan(cls, v, strict):
        imgs, local_imgs = refs(v, "image", 8)
        videos, local_videos = refs(v, "video", 4)
        audios, local_audios = refs(v, "audio", 4)
        ni = len(imgs) + len(local_imgs)
        other = bool(videos or audios or local_videos or local_audios)
        mode = enum(v, "generation_type", cls.MODES)
        if mode == "auto":
            mode = "reference" if other or ni >= 3 else "frame" if ni else "text"
        if strict and ((mode == "text" and (ni or other))
                       or (mode == "frame" and (other or ni not in (1, 2)))
                       or (mode == "reference" and not (ni or other))):
            raise Error("Text requires no media; frame requires 1–2 images; reference requires media")
        meta = {"generation_type": mode, "resolution": enum(v, "resolution", cls.RESOLUTIONS),
                "ratio": enum(v, "ratio", cls.RATIOS), "peMode": enum(v, "pe_mode", ["standard", "enhanced"])}
        body = {"model": enum(v, "model", VIVIX), "prompt": text_field(v, "prompt", 10000, strict),
                "seconds": video_seconds(v, 5, 15, 5), "metadata": meta}
        seed = number(v, "seed", -1, 2147483647, -1)
        if seed >= 0:
            meta["seed"] = seed
        if imgs:
            body["images"] = imgs
        if videos:
            meta["video_url"] = videos
        if audios:
            meta["audio_urls"] = audios
        return body, local_imgs, local_videos, local_audios

    def prepare(self, values):
        body, images, videos, audios = self.plan(values, True)
        return body, [*image_material(images), *video_material(videos),
            *(("audio_urls", f"{name}.wav", "audio/wav", spec.audio_bytes(audio, 50 * MiB)) for name, audio in audios)]


class Flux31(_Image):
    SEEDANCE_EXPLICIT_CACHE_ONLY_SEED = False
    RATIOS = ["21:9", "2:1", "16:9", "3:2", "7:5", "4:3", "5:4", "1:1", "4:5", "3:4", "5:7", "2:3", "9:16", "1:2", "9:21"]
    RES = ["1K", "1.5K", "2K", "2.5K", "3.5K", "4K"]
    MAX_SEED = 2**53 - 1

    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {"model": combo([FLUX]), "prompt": PROMPT,
                  "aspect_ratio": combo(cls.RATIOS, "1:1"), "resolution": combo(cls.RES),
                  "quality": combo(["low", "high"]), "output_format": combo(["png", "jpeg"])},
                "optional": {**slots("image", 10, "IMAGE"), "image_urls": URLS, **OPTIONS, "seed": LIVE_SEED(cls.MAX_SEED)}}

    @classmethod
    def plan(cls, v, strict):
        urls, local = refs(v, "image", 10)
        body = {"model": enum(v, "model", [FLUX]), "prompt": text_field(v, "prompt", 10000, strict),
                "aspect_ratio": enum(v, "aspect_ratio", cls.RATIOS, "1:1"), "resolution": enum(v, "resolution", cls.RES),
                "quality": enum(v, "quality", ["low", "high"]), "output_format": enum(v, "output_format", ["png", "jpeg"])}
        seed = number(v, "seed", -1, cls.MAX_SEED, -1)
        if seed >= 0:
            body["seed"] = seed
        if urls:
            body["images"] = urls
        return body, local


class NanoBanana3(_Image):
    DESCRIPTION = ("Nano Banana 3 text-to-image or reference editing (up to 14 images). "
                   "The seed only controls ComfyUI caching; it is not sent to the API.")
    RATIOS = ["1:1", "1:4", "1:8", "2:3", "3:2", "3:4", "4:1", "4:3", "4:5", "5:4", "8:1", "9:16", "16:9", "21:9"]
    RESOLUTIONS = ["1K", "2K", "4K", "8K"]
    MAX_IMAGES = 14
    RETURN_TYPES = (*_Image.RETURN_TYPES, "MASK", "STRING")
    RETURN_NAMES = (*_Image.RETURN_NAMES, "mask", "local_path")
    BACKGROUND = (["opaque", "transparent"], {
        "default": "opaque",
        "tooltip": "opaque：保留原有输出；transparent：保存透明 PNG 原图，输出 RGBA、遮罩和文件路径。",
    })
    PREFIX = "zhenzhen/nb3"

    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {"model": combo([NB3_MODEL]), "prompt": PROMPT,
                    "aspect_ratio": combo(cls.RATIOS), "resolution": combo(cls.RESOLUTIONS)},
                "optional": {**slots("image", cls.MAX_IMAGES, "IMAGE"), **OPTIONS,
                    "image_urls": ("STRING", {"default": "", "multiline": True,
                        "tooltip": "Optional public HTTPS image URLs, one per line. URLs precede linked images, in prompt order."}),
                    "background": cls.BACKGROUND}}

    @classmethod
    def apply_background(cls, body, values):
        if enum(values, "background", cls.BACKGROUND[0]) == "transparent":
            body["background"] = "transparent"

    @classmethod
    def plan(cls, values, strict):
        urls, local = refs(values, "image", cls.MAX_IMAGES)
        resolution = values.get("resolution", "1K")
        if not isinstance(resolution, str) or resolution.upper() not in cls.RESOLUTIONS:
            raise Error("resolution must be 1K, 2K, 4K, or 8K")
        body = {"model": enum(values, "model", [NB3_MODEL]), "prompt": text_field(values, "prompt", 10000, strict),
                "aspect_ratio": enum(values, "aspect_ratio", cls.RATIOS), "resolution": resolution.upper()}
        cls.apply_background(body, values)
        if urls:
            body["images"] = urls
        return body, local

    @staticmethod
    def _with_empty_mask(output):
        image = output["result"][0]
        output["result"] += (image.new_zeros(image.shape[:3]), "")
        return output

    def image_result(self, body, task, final, urls):
        if body.get("background") != "transparent":
            return self._with_empty_mask(super().image_result(body, task, final, urls))
        image, mask, path, entry = download_original(urls[0], self.PREFIX, require_transparent_png=True)
        output = result((image, urls[0]), task, final, urls)
        output["result"] += (mask, path)
        output["ui"]["images"] = [entry]
        return output

    def error_result(self, message):
        return self._with_empty_mask(super().error_result(message))


class Recraft(_Image):
    RATIOS = ["1:1", "2:1", "1:2", "3:2", "2:3", "4:3", "3:4", "5:4", "4:5", "16:9", "9:16"]

    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {"model": combo([RECRAFT]), "prompt": PROMPT, "aspect_ratio": combo(cls.RATIOS)},
                "optional": OPTIONS.copy()}

    @classmethod
    def plan(cls, v, strict):
        return {"model": enum(v, "model", [RECRAFT]), "prompt": text_field(v, "prompt", 10000, strict),
                "aspect_ratio": enum(v, "aspect_ratio", cls.RATIOS)}, []


def transcribe(data, form, config):
    response = api._get_session().post(config["base_url"] + "/v1/audio/transcriptions",
        headers=api._headers(config["api_key"], json_content=False), data=form,
        files={"file": ("transcribe.wav", data, "audio/wav")}, timeout=max(120, config.get("timeout", 120)))
    try:
        raw = response.json()
    except ValueError:
        raw = None
    if not 200 <= response.status_code < 300:
        raise Error(f"MAI transcription rejected (HTTP {response.status_code}): "
                    + api.extract_error_message(raw, response.text[:300]))
    if not isinstance(raw, dict):
        raise Error("MAI transcription did not return a JSON object")
    return raw


class MaiTranscribe(_LowPriceNode):
    RETURN_TYPES = ("STRING", "STRING", "STRING", "STRING")
    RETURN_NAMES = ("text", "segments_json", "words_json", "response")
    COMFLY_CONCURRENT_DISABLED = True
    FORMATS = ["json", "verbose_json"]
    TIMESTAMPS = ["none", "segment", "word", "segment+word"]

    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {"model": combo([MAI]), "audio": (api.AUDIO_TYPE,),
                  "response_format": combo(cls.FORMATS, "verbose_json"),
                  "language": ("STRING", {"default": "", "tooltip": "Blank = auto; otherwise ISO 639-1, e.g. en or zh"}),
                  "timestamps": combo(cls.TIMESTAMPS, "segment"),
                  "diarize": ("BOOLEAN", {"default": False})}, "optional": OPTIONS.copy()}

    @classmethod
    def plan(cls, v, strict):
        fmt = enum(v, "response_format", cls.FORMATS, "verbose_json")
        lang = text_field(v, "language", 2).lower()
        stamps = enum(v, "timestamps", cls.TIMESTAMPS, "segment")
        dia = boolean(v, "diarize", False)
        if lang and not re.fullmatch("[a-z]{2}", lang):
            raise Error("language must be a two-letter ISO 639-1 code")
        if strict and fmt == "json" and (dia or stamps != "none"):
            raise Error("Use verbose_json for timestamps or diarization, or choose none/false")
        if strict and v.get("audio") is None:
            raise Error("Connect AUDIO")
        form = [("model", enum(v, "model", [MAI])), ("response_format", fmt)]
        if lang:
            form.append(("language", lang))
        if stamps != "none" and fmt == "verbose_json":
            form.extend(("timestamp_granularities[]", name) for name in stamps.split("+"))
        if dia:
            form.append(("diarize", "true"))
        return form, v.get("audio")

    def prepare(self, values):
        form, audio = self.plan(values, True)
        return spec.audio_bytes(audio), form

    def run(self, prepared, config, progress):
        progress(15)
        raw = transcribe(*prepared, config)
        data = raw.get("data")
        record = data if isinstance(data, dict) else raw
        transcript = api._extract_transcription_text(raw).strip()
        if not transcript:
            raise Error("MAI transcription response had no text")
        progress(100)
        return {"result": (transcript, json.dumps(record.get("segments") or [], ensure_ascii=False),
                json.dumps(record.get("words") or [], ensure_ascii=False), json.dumps(raw, ensure_ascii=False)),
                "ui": {"text": [transcript]}}

    def error_result(self, message):
        return {"result": ("", "[]", "[]", json.dumps({"error": message}, ensure_ascii=False)), "ui": {"text": [message]}}


CLASSES = {"rmbg": RMBG3, "flash": FlashVSRPlus, "kandinsky": Kandinsky, "vivix": Vivix,
           "pixverse": PixVerse, "flux": Flux31, "recraft": Recraft, "mai": MaiTranscribe,
           "relay": RelayVSR, "ben3": BEN3, "happywan": HappyWan, "nb3": NanoBanana3}
DISPLAY_NAMES = {kind: f"zhenzhen-{name}（平价小屋）" for kind, name in {
    "rmbg": "RMBG3 去背景", "flash": "FlashVSR Plus 视频超分 2K", "kandinsky": "Kandinsky ImageSR 2 图像超分",
    "vivix": "Vivix W1.2 视频", "pixverse": "PixVerse V6 Max 视频", "flux": "FLUX 3.1 图像生成/编辑",
    "recraft": "Recraft V2 文生图", "mai": "MAI Transcribe 2.5 音频转录",
    "relay": "RelayVSR 视频超分 ×2", "ben3": "BEN3 极速抠图",
    "happywan": "HappyWan 文生 / 图生 / 参考生视频",
    "nb3": "Nano Banana 3 文生图 / 参考图编辑",
}.items()}
