"""Input conversion at the Low Price workflow boundary."""

from io import BytesIO

import av
import numpy as np
import torch
from PIL import Image, ImageOps

from .nov21_contracts import audio_bytes, image_bytes
from .nov21_low_price_nodes import Error, api

MiB = 1024**2


def png(image, name, size=None, mask=None, limit=20 * MiB):
    source = image_bytes(image, name)
    with Image.open(BytesIO(source)) as img:
        if mask is None and img.mode == "RGB" and (not size or size == img.size):
            data = source
        else:
            if "A" in img.getbands() and mask is None:
                rgb = Image.new("RGB", img.size, "white")
                rgb.paste(img, mask=img.getchannel("A"))
            else:
                rgb = img.convert("RGB")
            if mask is not None:
                if mask.ndim == 3 and mask.shape[0] == 1:
                    mask = mask[0]
                if mask.ndim != 2 or tuple(mask.shape) != (img.height, img.width):
                    raise Error("Connect one MASK matching the image dimensions")
                alpha = Image.fromarray(np.where(mask.detach().cpu().numpy() >= 0.5, 0, 255).astype(np.uint8))
                if alpha.getextrema() != (0, 255):
                    raise Error("Paint a white region in the mask; keep the rest black")
                if rgb.size != size:
                    rgb = ImageOps.pad(rgb, size, Image.Resampling.LANCZOS, color="white")
                    alpha = ImageOps.pad(alpha, size, Image.Resampling.NEAREST, color=255)
                rgb.putalpha(alpha)
            elif size and rgb.size != size:
                rgb = ImageOps.pad(rgb, size, Image.Resampling.LANCZOS, color="white")
            with BytesIO() as buf:
                rgb.save(buf, format="PNG")
                data = buf.getvalue()
    if len(data) > limit:
        raise Error(f"{name} exceeds the upload size for this model")
    return "images", name + ".png", "image/png", data


def wav(clip, name, *, seconds=None, stereo=False, voice=False, limit=2 * MiB, field="audio_url"):
    data = audio_bytes(clip, 50 * MiB)
    wave, rate = clip["waveform"], clip["sample_rate"]
    length = wave.shape[-1] / rate
    if voice and not 3 <= length <= 8:
        raise Error("Provide 3–8 seconds of authorized reference speech per recording")
    target = 48000 if stereo else min(48000, max(16000, rate)) if voice else rate
    if target != rate:
        # Resample each channel without changing the duration or pitch.
        layout = "mono" if wave.shape[1] == 1 else "stereo"
        frame = av.AudioFrame.from_ndarray(
            wave[0].detach().cpu().float().contiguous().numpy(), format="fltp", layout=layout
        )
        frame.sample_rate = rate
        resampler = av.AudioResampler(format="fltp", layout=layout, rate=target)
        frames = resampler.resample(frame) + resampler.resample(None)
        wave = torch.from_numpy(np.concatenate([f.to_ndarray() for f in frames], axis=1)).unsqueeze(0)
    if stereo and wave.shape[1] == 1:
        wave = wave.expand(-1, 2, -1)
    if seconds:
        count = target * seconds
        wave = wave[..., :count]
        if wave.shape[-1] < count:
            wave = torch.nn.functional.pad(wave, (0, count - wave.shape[-1]))
    if seconds or stereo or rate != target:
        data = audio_bytes({"waveform": wave, "sample_rate": target}, limit)
    if len(data) > limit:
        raise Error(f"{name} is too large for this model")
    return field, name + ".wav", "audio/wav", data


def video(value, name, profile, *, duration=5, frames=0):
    data, ext = api.video_to_upload_bytes(value)
    if ext != "mp4" and not (profile == "depth" and ext == "mov"):
        raise Error(f"{name}: connect an MP4 video")
    with av.open(BytesIO(data)) as container:
        if not container.streams.video:
            raise Error(f"{name}: missing video stream")
        stream = container.streams.video[0]
        w, h = stream.width, stream.height
        fps = float(stream.average_rate or 0)
        length = (
            float(stream.duration * stream.time_base) if stream.duration else (container.duration or 0) / av.time_base
        )
        if profile == "motion":
            if length and frames > round(length * 24):
                raise Error("Reduce frame_load_cap or skip_first_frames to fit the source at 24 fps")
        elif abs(fps - 24) > 0.001:
            raise Error(f"{name}: expected 24 fps")
        elif profile == "depth":
            if w * 9 != h * 16 or w > 1280 or not 1 <= length <= 12:
                raise Error("DepthCrafter needs 16:9, at most 1280×720, 1–12 seconds")
        elif profile == "dance":
            count = stream.frames or sum(1 for _ in container.decode(video=0))
            if (w, h, count) != (512, 512, 49):
                raise Error("Wan Dance needs a 512×512 MP4 with exactly 49 frames")
        elif not container.streams.audio or len(data) > 40 * MiB:
            raise Error(f"{name}: H3 expects an audio track and a maximum size of 40 MiB")
        elif profile == "context":
            if not (4 <= length <= 5.4 and 320 <= min(w, h) and max(w, h) <= 1120 and w * h <= 550000):
                raise Error("Previous video must be 4–5.4 s, sides 320–1120 px, ≤550000 pixels")
        elif (w, h) != (640, 360) or abs(length - duration) > 1 / 48:
            raise Error(f"{name}: expected 640×360 and {duration} seconds")
    return "video_url", name + "." + ext, "video/mp4" if ext == "mp4" else "video/quicktime", data
