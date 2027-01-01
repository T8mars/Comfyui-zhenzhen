"""Native nodes for Qwen, studio tools and Seedance Discount on the Low Price gateway."""

import json
import torch
from comfy_api.latest import io

from . import jan01_contracts as spec
from .dec18_low_price_nodes import volc_public_url
from .dec19_low_price_nodes import synchronous_json
from .dec26_video import Video, group, integer, prompt, require, select
from .h3_comfy_contracts import slots
from .image_artifacts import download_file
from .nov21_contracts import choice, text, image_bytes, audio_bytes
from .nov21_low_price_nodes import Error, api, _LowPriceNode, result
from .seedream55_contracts import download_original


def multiline(name, default=""):
    return io.String.Input(name, default=default, multiline=True)


class Speech(_LowPriceNode):
    DESCRIPTION = "Qwen Audio 4 语音合成。最多 2000 字，语速须大于 0。"
    RETURN_TYPES = ("AUDIO", "STRING")
    RETURN_NAMES = ("audio", "info")
    COMFLY_CONCURRENT_DISABLED = True
    plan = staticmethod(spec.speech_plan)

    @classmethod
    def inputs(cls):
        return [
            multiline("text"),
            select("response_format", ["wav", "mp3"]),
            io.Float.Input("speed", default=1.0, min=0.01, step=0.05),
        ]

    def prepare(self, values):
        return self.plan(values, True)

    def run(self, body, config, progress):
        audio = spec.speech(body, config)
        length = audio["waveform"].shape[-1]
        if not length:
            raise Error("Empty speech response")
        progress(100)
        return {"result": (audio, json.dumps({"sample_rate": audio["sample_rate"], "samples": length}))}

    def error_result(self, message):
        return {"result": (api.make_error_audio(), json.dumps({"error": message})), "ui": {"text": [message]}}


class Transcribe(_LowPriceNode):
    DESCRIPTION = "Qwen Audio 4 语音识别。输入音频，返回转写文本和完整 JSON。"
    RETURN_TYPES = ("STRING", "STRING")
    RETURN_NAMES = ("text", "response")
    COMFLY_CONCURRENT_DISABLED = True

    @classmethod
    def inputs(cls):
        return [io.Audio.Input("audio")]

    @staticmethod
    def plan(v, strict):
        require(v, strict, "audio")
        return {"model": spec.ASR, "response_format": "json"}

    def prepare(self, v):
        return self.plan(v, True), audio_bytes(v["audio"])

    def run(self, prepared, config, progress):
        body, data = prepared
        payload = synchronous_json(
            config,
            "/v1/audio/transcriptions",
            self.MODEL,
            data=body,
            files={"file": ("input.wav", data, "audio/wav")},
        )
        transcript = text(payload, "text", required=True)
        progress(100)
        return {"ui": {"text": [transcript]}, "result": (transcript, json.dumps(payload, ensure_ascii=False))}

    def error_result(self, message):
        return {"result": ("", json.dumps({"error": message})), "ui": {"text": [message]}}


class Qwen35(_LowPriceNode):
    DESCRIPTION = "文生图不接图片；编辑接 1–10 张图。size_mode 选 ratio 使用比例和分辨率，custom 使用宽高。一致性编辑与透明背景互斥。"
    RETURN_TYPES = ("IMAGE", "STRING", "STRING", "STRING", "MASK", "STRING")
    RETURN_NAMES = ("image", "image_urls", "task_id", "response", "mask", "local_paths")
    SEEDANCE_EXPLICIT_CACHE_ONLY_SEED = False
    SEED_SPEC = dict(
        default=-1, min=-1, max=2147483647, step=1, control_after_generate=True, tooltip="-1 不向接口传种子。"
    )
    plan = staticmethod(spec.image_plan)

    @classmethod
    def inputs(cls):
        return [
            prompt(),
            integer("n", 1, 1, 6),
            select("size_mode", spec.SIZES),
            select("ratio", spec.Q_RATIOS),
            select("resolution", ["1k", "2k"]),
            integer("width", 1024, 512, 2048),
            integer("height", 1024, 512, 2048),
            io.Boolean.Input("prompt_extend", default=True),
            select("prompt_extend_mode", ["agent", "direct"]),
            io.Boolean.Input("enable_thinking", default=True),
            io.Boolean.Input("consistent_edit", default=False),
            io.Boolean.Input("force_rgba", default=False),
            group("image", 10),
        ]

    def prepare(self, v):
        body, refs = self.plan(v, True)
        return body, [(f"image{i}.png", image_bytes(im, f"image{i}", 10_000_000)) for i, im in refs]

    def run(self, prepared, config, progress):
        body, refs = prepared
        for name, data in refs:
            url = api.upload_media(data, name, "image/png", config)
            if not volc_public_url(url):
                raise Error("Expected a public HTTPS image URL")
            body.setdefault("images", []).append(url)
        task, _ = api.submit_image_task(body, config, retry_server_errors=False)
        final = api.poll_image_task(task, config, on_progress=lambda v: progress(v * 0.9))
        urls = api.extract_image_urls(final)
        if not urls:
            raise Error("Qwen Image 3.5 returned no image")
        images, masks, paths, _ = zip(*(download_original(url, "zhenzhen_qwen35") for url in urls))
        out = result((torch.cat([im[..., :3] for im in images]), "\n".join(urls)), task, final, urls)
        out["result"] += (torch.cat(masks), "\n".join(map(str, paths)))
        progress(100)
        return out

    def error_result(self, message):
        out = result((torch.zeros((1, 64, 64, 3)), ""), "", {"error": message}, [message])
        out["result"] += (torch.zeros((1, 64, 64)), "")
        return out


class Discount26(Video):
    DESCRIPTION = (
        "Seedance 2.6 Discount。文生视频使用 ratio，图生视频跟随首帧比例，尾帧可选且须与首帧同宽高比。"
    )

    @classmethod
    def inputs(cls):
        return [
            prompt(),
            integer("seconds", 5, 4, 30),
            select("resolution", spec.DISCOUNT_RES),
            select("ratio", spec.DISCOUNT_RATIOS),
            group("image", 2),
        ]

    @staticmethod
    def plan(v, strict):
        model = choice(v, "model", spec.DISCOUNT)
        edit = model == spec.DISCOUNT[1]
        refs = slots(v, "image", 2 if edit else 0)
        for name in ("video", "audio"):
            slots(v, name, 0)
        if edit:
            require(v, strict, "image1")
        body = {
            "model": model,
            "prompt": text(v, "prompt", 7000, required=strict).strip(),
            "seconds": str(spec.number(v, "seconds", 5, 4, 30)),
            "metadata": {
                "resolution": choice(v, "resolution", spec.DISCOUNT_RES),
                "ratio": "adaptive" if edit else choice(v, "ratio", spec.DISCOUNT_RATIOS),
            },
        }
        return body, refs

    def prepare(self, v):
        body, refs = self.plan(v, True)
        media = [("images", f"image{i}.png", "image/png", image_bytes(im, f"image{i}")) for i, im in refs]
        if len(refs) == 2:
            (h1, w1), (h2, w2) = (im.shape[1:3] for _, im in refs)
            if h1 * w2 != h2 * w1:
                raise Error("Discount I2V first and last frames must have the same aspect ratio")
        return body, media


class Studio(Video):
    DESCRIPTION = "按编号上传素材，按所选模型校验素材数量、时长及分辨率。"

    # Some studio gateways take over a minute to acknowledge creation.
    # Wait for that response rather than retrying a non-idempotent request.
    def run(self, prepared, config, progress):
        config = {**config, "timeout": max(180, config.get("timeout", 60))}
        return super().run(prepared, config, progress)

    @classmethod
    def inputs(cls):
        model = cls.MODEL
        minimum = 0 if model == spec.MAGI else 1
        refs = [
            group(name, limit, minimum) if limit > 1 else kind.Input(name + "1")
            for (name, kind), limit in zip(
                (("image", io.Image), ("video", io.Video), ("audio", io.Audio)), spec.CAPS[model]
            )
            if limit
        ]
        if model == spec.DRAMA:
            return refs + [
                select("voice_language", spec.LANGS),
                select("output_language", ["zh-CN", "en-US"]),
                io.Boolean.Input("return_pkg", default=False),
                multiline("script_format_instructions"),
                multiline("script_format_example"),
            ]
        if model == spec.ERASE:
            return refs + [
                select("presets", spec.PRESETS),
                select("mode", ["auto", "manual"]),
                multiline(
                    "erase_hint_rules", '[{"topLeftX":0,"topLeftY":0.8,"bottomRightX":1,"bottomRightY":1}]'
                ),
                select("output_format", ["mp4", "mov"]),
                select("output_encode_mode", ["Quality", "Size"]),
            ]
        if model == spec.ASTRA:
            return refs + [integer("frame_rate", 60, 2, 120)]
        fields = refs + [prompt()]
        if model == spec.MAGI:
            return fields + [
                integer("seconds", 5, 4, 30),
                select("ratio", spec.MAGI_RATIOS),
                select("resolution", ["1080p"]),
            ]
        if model == spec.EDIT:
            return fields + [
                integer("duration_seconds", 5, 5, 15),
                select("resolution", ["480p", "768p"]),
                io.Boolean.Input("enhance_prompt", default=True),
                io.Boolean.Input("compare", default=True),
            ]
        fields.append(
            integer(
                "duration_seconds", 20 if model == spec.DASIWA else 15, 5, 25 if model == spec.SINGULAR else 20
            )
        )
        if model != spec.EVER:
            fields.extend(
                [
                    select("ratio", spec.RATIOS),
                    select("resolution", ["0.3MP"] if model == spec.DASIWA else ["0.7MP", "0.3MP"]),
                ]
            )
        if model == spec.DASIWA:
            fields.append(integer("motion_strength", 2, 1, 5))
        return fields

    @classmethod
    def plan(cls, v, strict):
        return spec.video_plan(cls.MODEL, v, strict)

    def prepare(self, v):
        return spec.prepare_video(self.MODEL, v)


class Drama(Studio):
    DESCRIPTION = (
        "按顺序接入 1–100 集同分辨率视频，单集最多 120 分钟、总计最多 300 分钟。输出剧本文本及附件路径。"
    )
    COMFLY_CONCURRENT_DISABLED = True
    RETURN_TYPES = ("STRING",) * 5
    RETURN_NAMES = ("script", "file_urls", "local_paths", "task_id", "response")

    def video_result(self, final, task, progress):
        inline = (final.get("data") or {}).get("result_text")
        script = inline if isinstance(inline, str) and inline.strip() else ""
        urls = spec.result_urls(final, "file_urls", allow_empty=bool(script))
        paths = [spec.save_script(script)] if script else []
        warnings = []
        for url in urls:
            try:
                paths.append(download_file(url, "zhenzhen/drama_script", inspect=spec.script_type)[0])
            except Exception as exc:
                if not script:
                    raise
                warnings.append(f"剧本已保存，附件下载失败：{type(exc).__name__}")
        script = script or spec.read_script(paths)
        progress(100)
        return result((script, "\n".join(urls), "\n".join(paths)), task, final, [script, *paths, *warnings])

    def error_result(self, message):
        return result(("", "", ""), "", {"error": message}, [message])


class Erase(Studio):
    DESCRIPTION = "擦除字幕或水印。手动模式使用 JSON 时间段和/或归一化矩形。"

    def video_result(self, final, task, progress):
        url = api.extract_legacy_video_url(final)
        ext = "mov" if url.split("?")[0].lower().endswith(".mov") else "mp4"
        video = api.download_video(url, file_extension=ext)
        progress(100)
        return result((video, url), task, final, [url])


class Edit(Studio):
    DESCRIPTION = "输入 MP4 和 1–4 张参考图，截取开头 5–15 秒。compare 开启且接口返回对比视频时，第二个 VIDEO 输出可单独保存。"
    RETURN_TYPES = (*Video.RETURN_TYPES, api.VIDEO_TYPE, "STRING")
    RETURN_NAMES = (*Video.RETURN_NAMES, "comparison", "comparison_url")

    def video_result(self, final, task, progress):
        urls = spec.result_urls(final, "video_urls")
        out = super().video_result(final, task, lambda p: progress(p * 0.95))
        other = next((u for u in urls if u != out["result"][1]), "")
        out["result"] += (api.download_video(other) if other else None, other)
        progress(100)
        return out

    def error_result(self, message):
        out = super().error_result(message)
        out["result"] += (None, "")
        return out


CATALOG = (
    ("T8Zhenzhen_Qwen_Audio_4_TTS_LowPrice", spec.TTS, Speech, "Qwen Audio 4 TTS 语音合成"),
    ("T8Zhenzhen_Qwen_Audio_4_ASR_LowPrice", spec.ASR, Transcribe, "Qwen Audio 4 ASR 语音识别"),
    ("T8Zhenzhen_Qwen_Image_35_LowPrice", tuple(spec.QWEN), Qwen35, "Qwen Image 3.5 生成/编辑"),
    ("T8Zhenzhen_Drama_Script_LowPrice", spec.DRAMA, Drama, "Drama Script 视频转剧本"),
    ("T8Zhenzhen_Smart_Erase_LowPrice", spec.ERASE, Erase, "Smart Erase 字幕水印擦除"),
    ("T8Zhenzhen_Astra_FI_LowPrice", spec.ASTRA, Studio, "Astra FI 视频插帧"),
    ("T8Zhenzhen_H3_Dasiwa_Avatar_LowPrice", spec.AVATAR, Studio, "H3 Dasiwa Avatar 音频驱动"),
    ("T8Zhenzhen_Everworld_Omni_1_LowPrice", spec.EVER, Studio, "Everworld Omni 1 图生视频"),
    ("T8Zhenzhen_H3_Dasiwa_V6_LowPrice", spec.DASIWA, Studio, "H3 Dasiwa V6 多图视频"),
    ("T8Zhenzhen_H3_Singularity_V3_LowPrice", spec.SINGULAR, Studio, "H3 Singularity V3 音频驱动"),
    ("T8Zhenzhen_H3_Video_Edit_LowPrice", spec.EDIT, Edit, "H3 Video Edit 视频编辑"),
    ("T8Zhenzhen_Magi_25_LowPrice", spec.MAGI, Studio, "Magi 2.5 多模态视频"),
    (
        "T8Zhenzhen_Seedance_26_Discount_T2V_I2V_LowPrice",
        tuple(spec.DISCOUNT),
        Discount26,
        "Seedance 2.6 Discount 文生/首尾帧",
    ),
)
