"""Native ComfyUI schemas for the Low Price media workflows."""

import json

import torch

from comfy_api.latest import io

from . import dec26_video as video
from .dec06_low_price_nodes import number
from .dec19_low_price_nodes import StepAudioTTS
from .dec20_low_price_nodes import _OriginalPNG
from .dec24_low_price_nodes import MossKrea2
from .dec26_media import png, wav
from .jan01_low_price_nodes import CATALOG as JAN_CATALOG
from .execution_seed import EXECUTION_SEED_SPEC
from .h3_comfy_contracts import slots
from .nov21_contracts import choice, text
from .nov21_low_price_nodes import Error, api, result
from .seedream55_contracts import download_original


class TryOn(_OriginalPNG):
    PREFIX = "zhenzhen/qwen-tryon"
    DESCRIPTION = "第一张人物照为 3:4，第二张服装图长短边比不超过 2。可留空使用默认换装指令。"

    @classmethod
    def inputs(cls):
        return [
            io.Image.Input("image1", display_name="person"),
            io.Image.Input("image2", display_name="clothing"),
            io.String.Input("prompt", default="", multiline=True, optional=True),
        ]

    @classmethod
    def plan(cls, v, strict):
        video.require(v, strict, "image1", "image2")
        body = {"model": cls.MODEL}
        prompt = text(v, "prompt", 300).strip()
        if prompt:
            body["prompt"] = prompt
        return body, slots(v, "image", 2)

    def prepare(self, values):
        body, refs = self.plan(values, True)
        media = []
        for i, image in refs:
            h, w = image.shape[1:3]
            if min(h, w) < 256 or max(h, w) > 2048:
                raise Error("Try-on image dimensions must be 256–2048")
            if i == 1 and abs(w / h / (3 / 4) - 1) > 0.01 or i == 2 and max(h, w) > 2 * min(h, w):
                raise Error(
                    "Use a 3:4 person photo first and a clothing image with aspect ratio between 1:2 and 2:1 second"
                )
            media.append(png(image, f"image{i}", limit=20_000_000))
        return body, media


class Klein(_OriginalPNG):
    PREFIX = "zhenzhen/klein-inpaint"
    DESCRIPTION = "白色 MASK 区域重绘，黑色保留。连接 Load Image 的透明蒙版或手绘蒙版，自动补边到 1024×1024。"

    @classmethod
    def inputs(cls):
        return [io.Image.Input("image1"), io.Mask.Input("mask"), video.prompt()]

    @classmethod
    def plan(cls, v, strict):
        video.require(v, strict, "image1", "mask")
        return {"model": cls.MODEL, "prompt": text(v, "prompt", 300, required=strict).strip()}

    def prepare(self, values):
        body = self.plan(values, True)
        return body, [png(values["image1"], "image1", (1024, 1024), mask=values["mask"], limit=20_000_000)]


class Guanlan(MossKrea2):
    PREFIX = "zhenzhen/moss-guanlan"
    DESCRIPTION = "观澜 MOSS 融合文生图。最多 4000 字符，保存原始 PNG。"

    @classmethod
    def inputs(cls):
        return [video.prompt(), video.select("ratio", cls.RATIOS), video.select("resolution", cls.RESOLUTIONS)]


class Card(_OriginalPNG):
    DESCRIPTION = "同一角色 1–6 张参考图。依次返回角色卡、面部特写、三视图。IMAGE 列表可直连 Save Image。"
    PREFIX = "zhenzhen/character-card"
    COUNT = 3
    RETURN_NAMES = ("images", "urls_json", "task_id", "response", "paths_json")
    COMFLY_CONCURRENT_DISABLED = True

    @classmethod
    def inputs(cls):
        return [video.group("image", 6, 1)] if cls.COUNT == 3 else [io.Image.Input("image1")]

    @classmethod
    def plan(cls, v, strict):
        refs = slots(v, "image", 6 if cls.COUNT == 3 else 1)
        if strict and not refs:
            raise Error("Connect a character image")
        return {"model": cls.MODEL}, refs

    def prepare(self, values):
        body, refs = self.plan(values, True)
        media = []
        for i, image in refs:
            h, w = image.shape[1:3]
            if self.COUNT == 3 and (min(w, h) < 256 or max(w, h) > 4096 or w * h > 4194304):
                raise Error("Card images need 256–4096 px per side and at most 4194304 pixels")
            media.append(png(image, f"image{i}", None if self.COUNT == 3 else (1024, 1024), limit=20_000_000))
        return body, media

    def run(self, prepared, config, progress):
        body, media = prepared
        body["images"] = [api.upload_media(data, name, mime, config) for _, name, mime, data in media]
        task, _ = api.submit_image_task(body, config, retry_server_errors=False)
        final = api.poll_image_task(task, config, on_progress=lambda p: progress(p * 0.75))
        urls = api.extract_image_urls(final)
        if len(urls) < self.COUNT:
            raise Error(f"{self.MODEL}: expected at least {self.COUNT} images, got {len(urls)}")
        images, paths = [], []
        for i, url in enumerate(urls, 1):
            image, _, path, _ = download_original(url, self.PREFIX)
            images.append(image)
            paths.append(str(path))
            progress(75 + 25 * i / len(urls))
        return {
            "result": (images, json.dumps(urls), task, json.dumps(final), json.dumps(paths, ensure_ascii=False)),
            "ui": {"text": [f"{len(images)} images"]},
        }

    def error_result(self, message):
        return {
            "result": ([torch.zeros((1, 64, 64, 3))], "[]", "", json.dumps({"error": message}), "[]"),
            "ui": {"text": [message]},
        }


class Anime(Card):
    PREFIX = "zhenzhen/anime-to-photo"
    DESCRIPTION = "插画等比补边至 1024×1024，输出 6 张效果图和 1 张对比图，按接口顺序全部保存。"
    COUNT = 7


class MJ25D(_OriginalPNG):
    PREFIX = "zhenzhen_mj-25d"
    DESCRIPTION = "MJ 风格 2.5D 文生图。提示词最多 4000 字符，输出一张 PNG。种子只控制本地缓存。"
    RATIOS = ["9:16", "1:1", "2:3", "3:2", "3:4", "4:3", "16:9", "21:9"]

    @classmethod
    def inputs(cls):
        return [
            video.prompt(),
            video.select("ratio", cls.RATIOS),
            io.Float.Input("megapixels", default=2.0, min=0.1, max=2.0, step=0.1),
            io.Float.Input("scale_by", default=2.0, min=1.0, max=2.0, step=0.1),
        ]

    @classmethod
    def plan(cls, v, strict):
        metadata = {"ratio": choice(v, "ratio", cls.RATIOS)}
        for name, minimum in (("megapixels", 0.1), ("scale_by", 1.0)):
            value = v.get(name, 2.0)
            if type(value) not in (int, float) or not minimum <= value <= 2:
                raise Error(f"{name} must be between {minimum} and 2")
            metadata[name] = value
        prompt = text(v, "prompt", 4000, required=strict).strip()
        return {"model": cls.MODEL, "prompt": prompt, "metadata": metadata}, []


class _FlacAudio(StepAudioTTS):
    def run(self, body, config, progress):
        task, _ = api.submit_audio_task(body, config, retry_server_errors=False)
        final = api.poll_audio_task(task, config, on_progress=lambda p: progress(20 + p * 0.75))
        url = api.extract_audio_url(final)
        sound = api.download_audio(url, "flac", 24000)
        progress(100)
        return result((sound, url), task, final, [url])


class YuE2(_FlacAudio):
    DESCRIPTION = "描述曲风、乐器和人声。纯音乐可在歌词填写 [instrumental] 并在提示词注明无人声。输出 FLAC 音频。"
    PLANS = ["full", "melody", "off"]

    @classmethod
    def inputs(cls):
        return [
            video.prompt(),
            io.String.Input("lyrics", multiline=True, default="", optional=True, tooltip="可选分段歌词或 [instrumental]"),
            io.Int.Input("max_seconds", default=120, min=0, max=360, tooltip="时长上限，0 使用模型默认值，成品可能更短"),
            video.select("cot", cls.PLANS),
            io.String.Input("abc", multiline=True, default="", optional=True, tooltip="可选 ABC 乐谱，cot 为 off 时留空"),
        ]

    @classmethod
    def plan(cls, v, strict):
        metadata = {
            "max_seconds": number(v, "max_seconds", 0, 360, 120),
            "cot": choice(v, "cot", cls.PLANS),
        }
        for name in ("lyrics", "abc"):
            value = text(v, name).strip()
            if value:
                metadata[name] = value
        if metadata["cot"] == "off" and "abc" in metadata:
            raise Error("使用 ABC 乐谱时，请将 cot 设为 full 或 melody")
        return {"model": cls.MODEL, "prompt": text(v, "prompt", required=strict).strip(), "metadata": metadata}


class IndexSpeech(_FlacAudio):
    DESCRIPTION = "仅使用已授权的 3–8 秒录音。audio1 提供音色，audio2 提供情绪。朗读文本限 1–48 字符。"
    COUNT = 2

    @classmethod
    def inputs(cls):
        return [*[io.Audio.Input(f"audio{i}") for i in range(1, cls.COUNT + 1)], video.prompt()]

    @classmethod
    def plan(cls, v, strict):
        video.require(v, strict, *(f"audio{i}" for i in range(1, cls.COUNT + 1)))
        return {"model": cls.MODEL, "prompt": text(v, "prompt", 48, required=strict).strip(), "metadata": {}}, slots(
            v, "audio", cls.COUNT
        )

    def prepare(self, values):
        body, refs = self.plan(values, True)
        return body, [wav(x, f"audio{i}", voice=True, field="audio_urls") for i, x in refs]

    def run(self, prepared, config, progress):
        body, media = prepared
        body["metadata"]["audio_urls"] = [api.upload_media(data, name, mime, config) for _, name, mime, data in media]
        return super().run(body, config, progress)


class VoxSpeech(IndexSpeech):
    DESCRIPTION = "仅使用已授权的 3–8 秒音色参考。自动识别录音内容，朗读文本限 1–48 字符。"
    COUNT = 1


CATALOG = (
    ("T8Zhenzhen_Qwen_2511_Tryon_LowPrice", "comfyui-qwen-2511-tryon", TryOn, "Qwen 2511 虚拟试衣"),
    ("T8Zhenzhen_IndexTTS2_LowPrice", "comfyui-indextts2", IndexSpeech, "IndexTTS2 情绪语音克隆"),
    ("T8Zhenzhen_VoxCPM2_LowPrice", "comfyui-voxcpm2", VoxSpeech, "VoxCPM2 语音克隆"),
    ("T8Zhenzhen_Seedance_25_LowPrice", "seedance-2.5-lowprice", video.Low25, "Seedance 2.5 特价版"),
    ("T8Zhenzhen_Character_Card_LowPrice", "comfyui-character-card", Card, "Character Card 角色卡"),
    (
        "T8Zhenzhen_H3_SelfLift_Avatar_LowPrice",
        "comfyui-h3-selflift-avatar",
        video.SelfLift,
        "H3 SelfLift Avatar 音频驱动",
    ),
    ("T8Zhenzhen_H3_SelfLift_Scene_LowPrice", "comfyui-h3-selflift-scene", video.Scene, "H3 SelfLift Scene 音乐数字人"),
    ("T8Zhenzhen_H3_Audio_LowPrice", "comfyui-h3-audio", video.AudioDriven, "H3 Audio 音频驱动视频"),
    (
        "T8Zhenzhen_H3_Character_Swap_LowPrice",
        "comfyui-h3-character-swap",
        video.CharacterSwap,
        "H3 Character Swap 角色替换",
    ),
    ("T8Zhenzhen_H3_Continue_LowPrice", "comfyui-h3-continue", video.Continuation, "H3 Continue 视频续写"),
    ("T8Zhenzhen_H3_Person_Swap_LowPrice", "comfyui-h3-person-swap", video.PersonSwap, "H3 Person Swap 人物替换"),
    ("T8Zhenzhen_H3_SelfLift_Dual_LowPrice", "comfyui-h3-selflift-dual", video.Dual, "H3 SelfLift Dual 双采样"),
    ("T8Zhenzhen_H3_SelfLift_MV_LowPrice", "comfyui-h3-selflift-mv", video.MusicVideo, "H3 SelfLift MV 三图音乐视频"),
    ("T8Zhenzhen_Wan_Animate_Dance_LowPrice", "comfyui-wan-animate-dance", video.Dance, "Wan Animate Dance 舞蹈迁移"),
    (
        "T8Zhenzhen_Wan_Animate_Motion_LowPrice",
        "comfyui-wan-animate-motion",
        video.Motion,
        "Wan Animate Motion 全身动作",
    ),
    ("T8Zhenzhen_Anime_To_Photo_LowPrice", "comfyui-anime-to-photo", Anime, "Anime to Photo 动漫转真人"),
    ("T8Zhenzhen_Flux_2_Klein_Inpaint_LowPrice", "comfyui-flux-2-klein-inpaint", Klein, "FLUX 2 Klein 局部重绘"),
    ("T8Zhenzhen_MOSS_Guanlan_LowPrice", "comfyui-moss-guanlan", Guanlan, "MOSS Guanlan 观澜"),
    ("T8Zhenzhen_DepthCrafter_LowPrice", "comfyui-depthcrafter", video.Depth, "DepthCrafter 深度视频"),
    ("T8Zhenzhen_MJ_25D_LowPrice", "comfyui-mj-25d", MJ25D, "MJ 2.5D 文生图"),
    ("T8Zhenzhen_YuE2_V2_LowPrice", "comfyui-yue2-v2", YuE2, "YuE2 V2 歌曲与纯音乐"),
) + JAN_CATALOG


def unpack(values):
    values = values.copy()
    for key in ("images", "videos", "audios"):
        for name, item in (values.pop(key, None) or {}).items():
            if item is not None:
                values[name] = item
    return values


def node_class(key, model, engine, title):
    # The existing transport classes own validation, upload, polling, error outputs and caching.
    models = list(model) if isinstance(model, tuple) else [model]
    backend = type(engine.__name__ + "Request", (engine,), {"MODEL": models[0], "MODELS": models})
    label = f"zhenzhen-{title}（平价小屋）"

    class MediaNode(io.ComfyNode):
        ENGINE = backend
        COMFLY_CONCURRENT_DISABLED = getattr(engine, "COMFLY_CONCURRENT_DISABLED", False)

        @classmethod
        def define_schema(cls):
            inputs = [
                video.select("model", models),
                *backend.inputs(),
                io.Custom(api.CONFIG_TYPE).Input("api_config"),
                io.Boolean.Input("skip_error", default=False),
                io.Int.Input("seed", **getattr(engine, "SEED_SPEC", EXECUTION_SEED_SPEC[1])),
            ]
            kinds = {"IMAGE": io.Image, "MASK": io.Mask, "VIDEO": io.Video, "AUDIO": io.Audio, "STRING": io.String}
            outputs = [
                kinds[getattr(kind, "value", kind)].Output(name, is_output_list=i == 0 and issubclass(engine, Card))
                for i, (kind, name) in enumerate(zip(engine.RETURN_TYPES, engine.RETURN_NAMES, strict=True))
            ]
            return io.Schema(
                node_id=key,
                display_name=label,
                category=engine.CATEGORY,
                search_aliases=models,
                description=engine.DESCRIPTION,
                inputs=inputs,
                outputs=outputs,
                is_output_node=True,
            )

        @classmethod
        def execute(cls, **values):
            options = unpack(values)
            choice(options, "model", models)
            return io.NodeOutput.from_dict(backend().execute(**options))

    MediaNode.__name__ = key
    return MediaNode


def concurrent_node(original, submit, name, task_type):
    class Submit(io.ComfyNode):
        ORIGINAL_NODE_KEY = original.__name__
        ORIGINAL_NODE_CLASS = original

        @classmethod
        def define_schema(cls):
            schema = original.define_schema()
            return io.Schema(
                node_id="ComflyConcurrent_" + schema.node_id + "_Submit",
                display_name=name,
                category=schema.category + "/Concurrent Submit",
                description=schema.description,
                inputs=schema.inputs,
                outputs=[io.Custom(task_type).Output("task")],
            )

        @classmethod
        def execute(cls, **values):
            options = unpack(values)
            choice(options, "model", original.ENGINE.MODELS)
            return io.NodeOutput(*submit().submit(**options))

    Submit.__name__ = "ComflyConcurrent_" + original.__name__ + "_Submit"
    return Submit


KEYS = tuple(row[0] for row in CATALOG)
CLASSES = tuple(node_class(*row) for row in CATALOG)
TITLES = tuple(f"zhenzhen-{row[3]}（平价小屋）" for row in CATALOG)
