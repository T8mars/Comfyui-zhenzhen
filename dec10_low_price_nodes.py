"""Independent December 10 generation nodes for the Zhenzhen Low Price service."""

import json
from math import isfinite

import numpy as np
from PIL import Image

from .execution_seed import EXECUTION_SEED_SPEC
from .image_artifacts import download_file, output_target
from .kling_v4_low_price_nodes import probe_video
from .nov21_contracts import image_bytes, public_url, text
from .nov21_low_price_nodes import OPTIONS, Error, _LegacyVideoNode, _LowPriceNode, api, combo, result, slots
from .preview_muse_flux_low_price_nodes import references
from .seedream55_contracts import download_original

FAST = "minimax-h3-comfyui-charswap-fast-token"
LAYERS = "zhenzhen-image-nb-3-layer-decomposition"
NB3 = "zhenzhen-image-nb-3-lowprice"
SECONDS = [str(i) for i in range(5, 16)]
RATIOS = ["auto", "1:1", "1:4", "1:8", "2:3", "3:2", "3:4", "4:1", "4:3", "4:5",
          "5:4", "8:1", "9:16", "16:9", "21:9"]
NATIVE_SEED = ("INT", {**EXECUTION_SEED_SPEC[1], "min": -1, "max": 2**53 - 1, "default": -1,
                        "tooltip": "-1 不向 API 发送种子；非负整数传给图层拆分接口。"})
KEYS = ("T8Zhenzhen_Minimax_H3_CharSwap_Fast_Token_LowPrice", "T8Zhenzhen_NB_3_Layer_Decomposition_LowPrice",
        "T8Zhenzhen_NB_3_Discount_LowPrice")


def image_url(url):
    if not public_url(url, https=True):
        raise Error("The API did not provide a public HTTPS image URL")
    return url


class H3CharSwapFastToken(_LegacyVideoNode):
    DESCRIPTION = "极速单人替换：连接一张人物参考图和一段单人 MP4。保留源视频比例，无需提示词。"

    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {"image1": ("IMAGE",), "video1": (api.VIDEO_TYPE,),
                             "seconds": combo(SECONDS, "5")},
                "optional": OPTIONS.copy()}

    @staticmethod
    def plan(values, strict=False):
        seconds = values.get("seconds", "5")
        if seconds not in SECONDS:
            raise Error("seconds must be an integer string from 5 to 15")
        if strict and (values.get("image1") is None or values.get("video1") is None):
            raise Error("Connect exactly one character IMAGE and one source MP4")
        return {"model": FAST, "seconds": seconds, "metadata": {}}

    def prepare(self, values):
        body = self.plan(values, True)
        image = image_bytes(values["image1"], "image1", 10 * 1024 * 1024)
        video, format_ = api.video_to_upload_bytes(values["video1"])
        if format_.lower() != "mp4" or video[4:8] != b"ftyp" or len(video) > 50 * 1024 * 1024:
            raise Error("Source video must be a decodable MP4 no larger than 50 MiB")
        try:
            duration = probe_video(video, "mp4")["duration"]
        except Exception as error:
            raise Error("Cannot decode the source MP4 or determine its length") from error
        if not isfinite(duration) or duration < int(body["seconds"]):
            raise Error("Requested seconds exceed the source video duration")
        return body, [("images", "character.png", "image/png", image),
                      ("video_url", "source.mp4", "video/mp4", video)]


def ordered_layers(final, expected):
    record = final.get("data") if isinstance(final, dict) else None
    nested = record.get("data") if isinstance(record, dict) else None
    content = next((item["content"] for item in (nested, record)
                    if isinstance(item, dict) and isinstance(item.get("content"), dict)
                    and "image_urls" in item["content"]), {})
    urls = content.get("image_urls")
    if not isinstance(urls, list) or len(urls) != expected:
        got = len(urls) if isinstance(urls, list) else 0
        raise Error(f"Expected {expected} ordered layers, received {got}; a lone background is not a complete result")
    urls = [image_url(url) for url in urls]
    if content.get("image_url") not in (None, urls[0]):
        raise Error("The reported background differs from the bottom layer")
    metadata = content.get("layers")
    if metadata is None:
        return urls, []
    if (not isinstance(metadata, list) or len(metadata) != len(urls) or any(
            not isinstance(layer, dict) or type(layer.get("zindex")) is not int for layer in metadata)):
        raise Error("Invalid layer metadata")
    metadata = sorted(metadata, key=lambda value: value["zindex"])
    if any(layer["zindex"] != index or layer.get("url") != urls[index] for index, layer in enumerate(metadata)):
        raise Error("Layer metadata disagrees with ordered image URLs")
    return urls, metadata


def download_layer(url, prefix, shape=None, foreground=False):
    def decode(path):
        with Image.open(path) as source:
            if source.format != "PNG" or getattr(source, "n_frames", 1) != 1:
                raise Error("The layer endpoint must return static PNG files")
            if source.width * source.height > 64 * 1024 * 1024:
                raise Error("Layer exceeds the decoded-pixel safety limit")
            if shape is not None and source.size != shape:
                raise Error("Layer dimensions differ from the background")
            rgba = source.convert("RGBA")
            if foreground and rgba.getchannel("A").getextrema()[0] == 255:
                raise Error("The foreground layer did not contain transparent pixels")
            pixels = np.array(rgba, dtype=np.float32)
            pixels /= 255.0
        image = api.torch.from_numpy(pixels).unsqueeze(0)
        return image, "png", 1 - image[..., 3]

    path, entry, (image, _, mask) = download_file(url, prefix, inspect=decode)
    return image, mask, path, entry


class NanoBanana3LayerDecomposition(_LowPriceNode):
    DESCRIPTION = "拆出 3–6 张同尺寸 PNG。第 1 张为背景，其余保留透明度，按从下到上的顺序全部保存。"
    SEEDANCE_EXPLICIT_CACHE_ONLY_SEED = False
    COMFLY_CONCURRENT_DISABLED = True
    RETURN_TYPES = ("IMAGE", "MASK", "STRING", "INT", "STRING", "STRING", "STRING", "STRING")
    RETURN_NAMES = ("images", "masks", "image_urls", "image_count", "task_id", "response", "local_paths", "layers_json")
    OUTPUT_IS_LIST = (True, True, False, False, False, False, False, False)
    PREFIX = "zhenzhen/nb3_layers"

    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {"image": ("IMAGE",),
            "prompt": ("STRING", {"default": "", "multiline": True}),
            "resolution": combo(["1K", "2K", "4K"], "2K"), "aspect_ratio": combo(RATIOS),
            "num_layers": ("INT", {"default": 4, "min": 3, "max": 6,
                                  "tooltip": "总图层数（含背景）；有逐行图层说明时按说明条数。"}),
            "layer_descriptions": ("STRING", {"default": "", "multiline": True,
                                               "tooltip": "可选，每行一个图层，背景第一；3–6 行，每行最多 500 字。"}),
            "filename_prefix": ("STRING", {"default": cls.PREFIX})},
            "optional": {**OPTIONS, "seed": NATIVE_SEED}}

    @staticmethod
    def plan(values, strict=False):
        if strict and values.get("image") is None:
            raise Error("Connect exactly one source IMAGE to split")
        prompt = text(values, "prompt", 10000).strip()
        descriptions = [line.strip() for line in text(values, "layer_descriptions").splitlines() if line.strip()]
        resolution, ratio = values.get("resolution", "2K"), values.get("aspect_ratio", "auto")
        if resolution not in ("1K", "2K", "4K") or ratio not in RATIOS:
            raise Error("Unsupported Nano Banana 3 layer size")
        metadata = {"resolution": resolution, "aspect_ratio": ratio}
        if descriptions:
            if not 3 <= len(descriptions) <= 6 or any(len(line) > 500 for line in descriptions):
                raise Error("Enter 3–6 layer descriptions of at most 500 characters each")
            metadata["layers"] = descriptions
        else:
            count = values.get("num_layers", 4)
            if type(count) is not int or not 3 <= count <= 6:
                raise Error("Choose 3–6 layers including the background")
            metadata["num_layers"] = count
        body = {"model": LAYERS, "metadata": metadata}
        seed = values.get("seed", -1)
        if type(seed) is not int or not -1 <= seed <= 2**53 - 1:
            raise Error("Seed must be a nonnegative integer, or -1 to omit")
        if seed != -1:
            body["seed"] = seed
        if prompt:
            body["prompt"] = prompt
        return body

    def execute(self, api_config=None, skip_error=False, seed=-1, **values):
        return super().execute(api_config=api_config, skip_error=skip_error, seed=seed, **values)

    def prepare(self, values):
        body = self.plan(values, True)
        prefix = values.get("filename_prefix", self.PREFIX)
        output_target(prefix)
        data = image_bytes(values["image"], "image")
        return body, prefix, data

    def run(self, prepared, config, progress):
        body, prefix, source = prepared
        body["images"] = [image_url(api.upload_media(source, "nb3_layer_source.png", "image/png", config))]
        task, _ = api.submit_image_task(body, config, retry_server_errors=False)
        progress(20)
        final = api.poll_image_task(task, config, on_progress=lambda value: progress(20 + value * .65))
        meta = body["metadata"]
        expected = len(meta["layers"]) if "layers" in meta else meta["num_layers"]
        urls, metadata = ordered_layers(final, expected)
        shape = None
        images, masks, paths, entries = [], [], [], []
        for index, url in enumerate(urls):
            image, mask, path, entry = download_layer(url, f"{prefix}_{index:02d}", shape, foreground=index != 0)
            shape = int(image.shape[2]), int(image.shape[1])
            images.append(image)
            masks.append(mask)
            paths.append(path)
            entries.append(entry)
            progress(85 + 15 * (index + 1) / len(urls))
        return {"ui": {"images": entries}, "result": (images, masks, json.dumps(urls), len(images), task,
            json.dumps(final, ensure_ascii=False), json.dumps(paths, ensure_ascii=False),
            json.dumps(metadata, ensure_ascii=False))}

    def error_result(self, message):
        image = api.torch.zeros((1, 64, 64, 4))
        return {"ui": {"text": [message]}, "result": ([image], [image.new_zeros(image.shape[:3])],
                "[]", 0, "", json.dumps({"error": message}, ensure_ascii=False), "[]", "[]")}


class NanoBanana3LowPrice(_LowPriceNode):
    DESCRIPTION = "平价小屋低价版，独立于旧香蕉 3 和工坊版；连接参考图自动走编辑。"
    RETURN_TYPES = ("IMAGE", "STRING", "STRING", "STRING")
    RETURN_NAMES = ("image", "image_url", "task_id", "response")
    MAX_REFERENCES = 14

    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {"prompt": ("STRING", {"default": "", "multiline": True}),
            "resolution": combo(["1K", "2K", "4K", "8K"]), "aspect_ratio": combo(RATIOS)},
            "optional": {**slots("image", cls.MAX_REFERENCES, "IMAGE"), **OPTIONS}}

    @classmethod
    def plan(cls, values, strict=False):
        prompt = text(values, "prompt", 5000, required=strict).strip()
        if "prompt" in values and not prompt:
            raise Error("Prompt must not be empty")
        resolution, ratio = values.get("resolution", "1K"), values.get("aspect_ratio", "auto")
        if resolution not in ("1K", "2K", "4K", "8K") or ratio not in RATIOS:
            raise Error("Unsupported Nano Banana 3 LowPrice size")
        body = {"model": NB3, "resolution": resolution, "prompt": prompt}
        if ratio != "auto":
            body["aspect_ratio"] = ratio
        return body, references(values, cls.MAX_REFERENCES)

    def prepare(self, values):
        body, refs = self.plan(values, True)
        return body, [(index, image_bytes(tensor, f"image{index}", 10_000_000)) for index, tensor in refs]

    def run(self, prepared, config, progress):
        body, refs = prepared
        for i, (index, data) in enumerate(refs, 1):
            url = api.upload_media(data, f"nb3_ref_{index:02d}.png", "image/png", config)
            body.setdefault("images", []).append(image_url(url))
            progress(15 * i / len(refs))
        task, _ = api.submit_image_task(body, config, retry_server_errors=False)
        progress(20)
        final = api.poll_image_task(task, config, on_progress=lambda value: progress(20 + value * .75))
        urls = api.extract_image_urls(final)
        if len(urls) != 1:
            raise Error(f"Nano Banana 3 LowPrice must return exactly one image, got {len(urls)}")
        url = image_url(urls[0])
        image, _, _, _ = download_original(url, "zhenzhen/nb3_lowprice")
        progress(100)
        return result((image, url), task, final, [url])

    def error_result(self, message):
        return result((api.torch.zeros((1, 64, 64, 3)), ""), "", {"error": message}, [message])
