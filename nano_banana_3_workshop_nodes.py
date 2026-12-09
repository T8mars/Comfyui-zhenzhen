"""Nano Banana 3 for Zhenzhen AI Workshop, not the Seedance LowPrice channel."""

import base64
import binascii
import io
import json
import re
from urllib.parse import urlsplit

import numpy as np
from PIL import Image
import requests
import torch

from .execution_seed import EXECUTION_SEED_SPEC
from .gpt_image_25_nodes import GPTImage25Error, _frame_to_png, _iter_image_frames
from .media_download import download_image_with_alpha_retry
from .nov21_contracts import public_url

BASE_URL = "https://ai.t8star.org"
GENERATIONS_URL = BASE_URL + "/v1/images/generations"
# The Workshop native endpoint uses the base path and routes tiers by imageConfig.imageSize.
NATIVE_URL = BASE_URL + "/v1beta/models/gemini-nano-banana-3:generateContent"
MODEL_SIZES = {"gemini-nano-banana-3" + suffix: size for suffix, size in (
    ("", "1K"), ("-2k", "2K"), ("-4k", "4K"), ("-8k", "8K"),
)}
ASPECT_RATIOS = ("1:1", "16:9", "9:16", "3:2", "2:3", "4:3", "3:4", "4:5", "5:4", "21:9",
                 "4:1", "1:4", "8:1", "1:8")
MAX_REFERENCES = 14
SUBMIT_TIMEOUT = (20, 600)


class WorkshopImageError(RuntimeError):
    pass


def _validate(model, aspect_ratio, prompt, api_key, strict=False):
    if (strict or model is not None) and model not in MODEL_SIZES:
        raise WorkshopImageError("Choose a supported Workshop Nano Banana 3 model")
    if (strict or aspect_ratio is not None) and aspect_ratio not in ASPECT_RATIOS:
        raise WorkshopImageError("Choose a supported aspect ratio")
    if (strict or prompt is not None) and (not isinstance(prompt, str) or not prompt.strip()):
        raise WorkshopImageError("A non-empty prompt is required")
    if strict and (not isinstance(api_key, str) or not api_key.strip()):
        raise WorkshopImageError("Enter an API key for the Zhenzhen AI Workshop")
    if isinstance(api_key, str) and ("\r" in api_key.strip() or "\n" in api_key.strip()):
        raise WorkshopImageError("Enter a single API key")


def _references(values):
    count = 0
    try:
        for index in range(1, MAX_REFERENCES + 1):
            for frame in _iter_image_frames(values.get(f"image{index}")):
                count += 1
                if count > MAX_REFERENCES:
                    raise WorkshopImageError(f"Use at most {MAX_REFERENCES} reference images, including batched images")
                if not torch.isfinite(frame).all():
                    raise WorkshopImageError("Reference images must contain only finite pixels")
                raw, _ = _frame_to_png(frame)
                yield {"inlineData": {"mimeType": "image/png", "data": base64.b64encode(raw).decode("ascii")}}
    except GPTImage25Error as error:
        raise WorkshopImageError(str(error)) from None


def _request(model, aspect_ratio, prompt, references):
    size = MODEL_SIZES[model]
    if references:
        return NATIVE_URL, {
            "contents": [{"role": "user", "parts": [*references, {"text": prompt}]}],
            "generationConfig": {
                "imageConfig": {"aspectRatio": aspect_ratio, "imageSize": size},
                "responseModalities": ["IMAGE"],
            },
        }
    return GENERATIONS_URL, {"model": model, "prompt": prompt, "aspect_ratio": aspect_ratio, "image_size": size}


def _safe_remote_message(value, key):
    if not isinstance(value, str):
        return ""
    value = value.replace(key, "[redacted]")
    value = re.sub(r"(?i)\bsk-[A-Za-z0-9_-]{16,}\b|\bhttps?://\S+", "[redacted]", value)
    return " ".join(value.split())[:400]


def _submit(url, body, key):
    try:
        with requests.post(url, headers={"Authorization": f"Bearer {key}"}, json=body,
                           timeout=SUBMIT_TIMEOUT, allow_redirects=False) as response:
            status = response.status_code
            try:
                result = response.json()
            except ValueError:
                result = None
    except (requests.RequestException, UnicodeError) as error:
        raise WorkshopImageError(
            f"Workshop submission could not be confirmed ({type(error).__name__}); not retried."
        ) from None
    if not 200 <= status < 300 or isinstance(result, dict) and result.get("error"):
        raw = result.get("error", result) if isinstance(result, dict) else None
        message = raw.get("message") if isinstance(raw, dict) else raw
        reason = _safe_remote_message(message, key)
        raise WorkshopImageError(f"Workshop Nano Banana 3 API rejected the request (HTTP {status})"
                                 + (f": {reason}" if reason else ""))
    if not isinstance(result, dict):
        raise WorkshopImageError("Workshop Nano Banana 3 API returned an invalid JSON response")
    return result


def _decode_inline(encoded):
    try:
        with Image.open(io.BytesIO(base64.b64decode(encoded, validate=True))) as image:
            image.load()
            return image.copy()
    except (ValueError, binascii.Error, OSError, Image.DecompressionBombError):
        raise WorkshopImageError("Workshop returned invalid inline image data") from None


def _native_image_url(text):
    if not isinstance(text, str):
        return ""
    # Some Workshop channels return the final raster as Markdown in a native
    # parts[].text response. Only accept the observed provider's image CDN,
    # not arbitrary URLs that may have been echoed from the user's prompt.
    for url in re.findall(r"!\[image\d+\]\((https://[^\s)]+)\)", text):
        if not public_url(url, https=True):
            continue
        parsed = urlsplit(url)
        if parsed.netloc == "webstatic.aiproxy.vip" and parsed.path.startswith("/output/"):
            return url
    return ""


def _result_image(result, is_edit):
    if is_edit:
        image_url = ""
        for candidate in result.get("candidates") or []:
            for part in (candidate.get("content") or {}).get("parts") or []:
                if part.get("thought"):
                    continue
                inline = part.get("inlineData") or part.get("inline_data") or {}
                mime = inline.get("mimeType") or inline.get("mime_type") or ""
                if isinstance(inline.get("data"), str) and mime in ("image/png", "image/jpeg", "image/webp"):
                    return _decode_inline(inline["data"]), ""
                image_url = image_url or _native_image_url(part.get("text"))
        if image_url:
            return download_image_with_alpha_retry(image_url, timeout=300, max_attempts=3), image_url
        raise WorkshopImageError("Workshop native response contained no final image")
    for item in result.get("data") or []:
        url = item.get("url")
        if public_url(url, https=True):
            # The media helper downloads without the Workshop Authorization header.
            return download_image_with_alpha_retry(url, timeout=300, max_attempts=3), url
    raise WorkshopImageError("Workshop Generations response contained no HTTPS image URL")


def _image_outputs(image):
    width, height = image.size
    band = image.getchannel("A") if "A" in image.getbands() else None
    if band is None and "transparency" in image.info:
        band = image.convert("RGBA").getchannel("A")
    rgb = np.array(image.convert("RGB"), dtype=np.float32)
    rgb /= 255.0
    if band is not None and band.getextrema() != (255, 255):
        alpha = np.array(band, dtype=np.float32)
        alpha *= -1.0 / 255.0
        alpha += 1.0
        mask = torch.from_numpy(alpha).unsqueeze(0)
    else:
        # An expanded zero plane preserves the full output shape without allocating ~256 MiB at 8K.
        mask = torch.zeros((1, 1, 1), dtype=torch.float32).expand(1, height, width)
    return torch.from_numpy(rgb).unsqueeze(0), mask


class T8ZhenzhenNanoBanana3Workshop:
    CATEGORY = "zhenzhen/AI Workshop/Image"
    DESCRIPTION = ("贞贞的 AI 工坊 Nano-Banana-3。无参考图走 Generations；连接参考图走 Gemini 原生格式。"
                   "模型后缀对应输出分辨率档位。IMAGE 始终输出图片；上游返回内嵌图片时 image_url 为空。")
    RETURN_TYPES = ("IMAGE", "STRING", "MASK", "STRING")
    RETURN_NAMES = ("image", "image_url", "mask", "response")
    FUNCTION = "generate"
    OUTPUT_NODE = True

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "model": (list(MODEL_SIZES),),
                "prompt": ("STRING", {"multiline": True, "default": ""}),
                "aspect_ratio": (list(ASPECT_RATIOS),),
                "api_key": ("STRING", {"default": "", "tooltip": "贞贞的 AI 工坊 APIKEY（ai.t8star.org）"}),
            },
            "optional": {**{f"image{i}": ("IMAGE",) for i in range(1, MAX_REFERENCES + 1)}, "seed": EXECUTION_SEED_SPEC},
        }

    @classmethod
    def VALIDATE_INPUTS(cls, model=None, aspect_ratio=None, prompt=None, api_key=None):
        try:
            _validate(model, aspect_ratio, prompt, api_key)
        except WorkshopImageError as error:
            return str(error)
        return True

    def generate(self, model, prompt, aspect_ratio, api_key, seed=0, **images):
        _validate(model, aspect_ratio, prompt, api_key, strict=True)
        references = list(_references(images))
        url, body = _request(model, aspect_ratio, prompt.strip(), references)
        result = _submit(url, body, api_key.strip())
        image, image_url = _result_image(result, bool(references))
        with image:
            width, height = image.size
            rgb, mask = _image_outputs(image)
        metadata = {"model": model, "image_size": MODEL_SIZES[model], "width": width, "height": height,
                    "aspect_ratio": aspect_ratio, "mode": "edit" if references else "generate",
                    "reference_count": len(references)}
        return rgb, image_url, mask, json.dumps(metadata, ensure_ascii=False)
