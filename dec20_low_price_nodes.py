"""MOSS Portrait, Wonder 3.5 and Seedance 2.6 LowPrice provider nodes."""
from .dec06_low_price_nodes import _Image
from .dec18_low_price_nodes import volc_public_url
from .dec19_low_price_nodes import URL_INPUTS, RATIOS, apply_urls, duration, inputs, reference_media, references
from .h3_comfy_contracts import slots as linked_slots
from .nov21_contracts import choice, image_bytes, text
from .nov21_low_price_nodes import OPTIONS, PROMPT, Error, _LegacyVideoNode, combo
from .seedream55_contracts import download_original

MOSS = "comfyui-moss-portrait"
WONDER = "comfyui-wonder-3.5"
SEEDANCE = "seedance-2.6-lowprice"
FLASH = "seedance-2.6-flash-lowprice"
REFERENCE_LIMITS = {SEEDANCE: (30, 10, 10), FLASH: (10, 5, 5)}
MOSS_RATIOS = ["3:4", "1:1", "2:3", "3:2", "4:3", "9:16", "16:9", "21:9"]
UPSCALE = ["2k", "4k"]
VIDEO_RES = ["720p", "1080p"]
KEYS = ("T8Zhenzhen_ComfyUI_Moss_Portrait_LowPrice", "T8Zhenzhen_ComfyUI_Wonder_35_LowPrice",
        "T8Zhenzhen_Seedance_26_Discount_LowPrice")


class _OriginalPNG(_Image):
    RETURN_TYPES = (*_Image.RETURN_TYPES, "STRING")
    RETURN_NAMES = (*_Image.RETURN_NAMES, "local_path")
    PREFIX = "zhenzhen"

    def read_image(self, url):
        image, _mask, path, info = download_original(url, self.PREFIX)
        if not str(path).lower().endswith(".png"):
            raise Error("Expected a static PNG from the provider")
        return image, url, path

    def run(self, prepared, config, progress):
        outputs = super().run(prepared, config, progress)
        image, url, path, task, response = outputs["result"]
        outputs["result"] = (image, url, task, response, path)
        return outputs

    def error_result(self, message):
        out = super().error_result(message)
        out["result"] += ("",)
        return out


class MossPortrait(_OriginalPNG):
    PREFIX = "zhenzhen/moss-portrait"
    DESCRIPTION = "MOSS Portrait: text-only, 1–4000 characters, default 3:4. Saves the original PNG."

    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {"prompt": PROMPT, "ratio": combo(MOSS_RATIOS)}, "optional": OPTIONS.copy()}

    @staticmethod
    def plan(v, strict):
        linked_slots(v, "image", 0)
        return {"model": MOSS, "prompt": text(v, "prompt", maximum=4000, required=strict).strip(),
                "metadata": {"ratio": choice(v, "ratio", MOSS_RATIOS)}}

    def prepare(self, values):
        return self.plan(values, True), []


class Wonder35(_OriginalPNG):
    PREFIX = "zhenzhen/wonder-35"
    DESCRIPTION = "Upscale a single RGB image (no alpha). 64–8192 px per edge, up to 32 MP, aspect ratio ≤10:1, up to 20 MB. No prompt."

    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {"resolution": combo(UPSCALE)}, "optional": {
            "image1": ("IMAGE",), **OPTIONS, "image_url": ("STRING", {"default": "", "tooltip":
                "Public HTTPS PNG/JPEG/WebP (without transparency). Use instead of image1."})}}

    @staticmethod
    def plan(v, strict):
        local = linked_slots(v, "image", 1)
        url = v.get("image_url", "")
        if not isinstance(url, str) or (url.strip() and not volc_public_url(url.strip())):
            raise Error("image_url must be a public HTTPS link")
        url = url.strip()
        count = len(local) + bool(url)
        if count > 1 or (strict and count != 1):
            raise Error("Connect one RGB image or enter one public HTTPS URL, not both")
        body = {"model": WONDER, "metadata": {"resolution": choice(v, "resolution", UPSCALE)}}
        if url:
            body["images"] = [url]
        return body, local

    def prepare(self, values):
        body, local = self.plan(values, True)
        media = []
        for _, image in local:
            shape = getattr(image, "shape", ())
            if len(shape) != 4 or shape[0] != 1 or shape[-1] != 3:
                raise Error("Wonder requires one RGB image without an alpha channel")
            h, w = shape[1:3]
            if min(h,w) < 64 or max(h,w) > 8192 or h*w > 32_000_000 or max(h,w) > 10*min(h,w):
                raise Error("Wonder requires 64–8192 px per edge, at most 32 MP and 10:1")
            media.append(("images", "wonder_source.png", "image/png", image_bytes(image, "image1", 20_000_000)))
        return body, media


class Seedance26Discount(_LegacyVideoNode):
    DESCRIPTION = ("Seedance 2.6 特价版：文生或多模态参考，不支持首尾帧。图片/视频/音频上限："
                   "原版 30/10/10，Flash 10/5/5。原版单段音视频 2–30 秒，视频和音频分别合计不超过 30 秒。")
    validate_upload_url = staticmethod(volc_public_url)

    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {
            "prompt": PROMPT, "seconds": ("INT", {"default": 5, "min": 4, "max": 30}),
            "resolution": combo(VIDEO_RES), "ratio": combo(RATIOS[:-1])},
            "optional": {**inputs(REFERENCE_LIMITS[SEEDANCE]), **OPTIONS, **URL_INPUTS,
                         # Append only: v2.6.21 stored prompt ... audio_urls positionally.
                         "model": combo(list(REFERENCE_LIMITS), SEEDANCE)}}

    @staticmethod
    def plan(v, strict):
        model = choice(v, "model", list(REFERENCE_LIMITS))
        body = {"model": model, "prompt": text(v, "prompt", maximum=15000, required=strict).strip(),
                "seconds": str(duration(v)), "metadata": {"resolution": choice(v, "resolution", VIDEO_RES),
                                                          "ratio": choice(v, "ratio", RATIOS[:-1])}}
        local, urls = references(v, REFERENCE_LIMITS[model])
        return apply_urls(body, urls), local

    def prepare(self, values):
        body, local = self.plan(values, True)
        if body["model"] == FLASH:
            return body, reference_media(local)
        return body, reference_media(local, video_limit=30, audio_limit=30, check_clips=True)


CLASSES = (MossPortrait, Wonder35, Seedance26Discount)
TITLES = ("zhenzhen-MOSS Portrait 人像生成（平价小屋）",
          "zhenzhen-Wonder 3.5 图像放大（平价小屋）",
          "zhenzhen-Seedance 2.6 特价版 文生 / 多模态（平价小屋）")
