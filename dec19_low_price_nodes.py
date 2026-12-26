"""Dec 19 provider contracts: Seedance 2.6, Magi per-task, StepAudio and Decisions."""
import json
from math import isfinite

from .dec06_low_price_nodes import image_material, video_material
from .dec18_low_price_nodes import volc_public_url
from .kling_v4_low_price_nodes import probe_video
from .nov21_contracts import audio_bytes, choice, text
from .h3_comfy_contracts import slots as linked_slots
from .nov21_low_price_nodes import (
    OPTIONS, PROMPT, Error, _LegacyVideoNode, _LowPriceNode, api, combo,
    poll_kling_task, result, slots, submit_kling_task,
)

KEYS = (
    "T8Zhenzhen_Seedance_26_LowPrice", "T8Zhenzhen_Magi_2_Per_Task_LowPrice",
    "T8Zhenzhen_StepAudio_3_ASR_Max_LowPrice", "T8Zhenzhen_StepAudio_3_TTS_LowPrice",
    "T8Zhenzhen_Gemini_Decision_LowPrice",
)
SEEDANCE_MODELS = [f"seedance-2.6-{tier}-{mode}" for tier in ("flash", "standard", "global-standard", "global-flash")
                   for mode in ("t2v", "i2v", "multi")]
MAGI = "magi-2-per-task"
ASR = "stepfun/stepaudio-3-asr-max"
TTS = "stepfun/stepaudio-3-tts"
DECISION = "zhenzhen/gm-decision-latest"
FLASH_RES = ("720p", "1080p", "480p")
GLOBAL_FLASH_RES = ("720p", "480p", "native1080p")
STANDARD_RES = ("720p", "1080p", "4k", "native1080p", "native4k")
RATIOS = ["16:9", "4:3", "1:1", "3:4", "9:16", "21:9", "adaptive"]
MULTI_MODES = ["auto", "reference", "extend", "edit"]
VOICES = ["lively-girl", "livelybreezy-female", "elegantgentle-female", "magnetic-voiced-male",
          "vibrant-youth", "soft-spoken-gentleman", "zixinnansheng"]
QUESTIONS = json.dumps({
    "team": {
        "type": "choice", "instructions": "Which team should handle the request?",
        "criteria": {"billing": "Payments and refunds", "support": "Technical help and troubleshooting"},
    }
}, ensure_ascii=False, indent=2)
TYPES = {"image": "IMAGE", "video": api.VIDEO_TYPE, "audio": api.AUDIO_TYPE}
MiB = 1024 ** 2
URL_INPUTS = {name+"_urls": ("STRING", {"default": "", "multiline": True,
    "tooltip": "Optional public HTTPS links, one per line. Leave the matching sockets disconnected."}) for name in TYPES}


def references(values, caps):
    local = get_refs(values, caps)
    urls = {}
    for family, cap in zip(TYPES, caps):
        raw = values.get(family + "_urls", "")
        if not isinstance(raw, str):
            raise Error(f"{family}_urls needs text")
        entries = [line.strip() for line in raw.splitlines() if line.strip()]
        if any(not volc_public_url(link) for link in entries):
            raise Error(f"{family}_urls only accepts public HTTPS links")
        if entries and local[family]:
            raise Error(f"Use either connected {family} inputs or {family}_urls, not both")
        if len(entries) > cap:
            raise Error(f"At most {cap} {family} links are supported")
        urls[family] = entries
    return local, urls


def apply_urls(body, urls):
    for family, key in (("image", "images"), ("video", "video_url"), ("audio", "audio_urls")):
        if urls[family]:
            target = body if family == "image" else body["metadata"]
            target[key] = urls[family]
    return body


def inputs(caps):
    return {key: item for name, cap in zip(TYPES, caps) for key, item in slots(name, cap, TYPES[name]).items()}


def get_refs(values, caps):
    return {family: linked_slots(values, family, cap) for family, cap in zip(TYPES, caps)}


def duration(values, allow_default=False):
    value = values.get("seconds", 5)
    if type(value) is not int or (not 4 <= value <= 30 and not (allow_default and value == -1)):
        raise Error("Choose a whole duration between 4 and 30 seconds, or the supported -1 preset")
    return value


def reference_media(refs, video_limit=None, audio_limit=None, check_clips=False):
    images = image_material([(f"image{i}", value) for i, value in refs["image"]])
    videos = video_material([(f"video{i}", value) for i, value in refs["video"]])
    durations = []
    for _, filename, _, encoded in videos:
        try:
            count = probe_video(encoded, filename.rsplit(".", 1)[-1])["duration"]
        except Exception as error:
            raise Error(f"Cannot read reference duration for {filename}") from error
        if not isfinite(count) or count <= 0 or (check_clips and not 2 <= count <= 30):
            raise Error("A reference video must have a readable duration (2–30 seconds for Seedance)")
        durations.append(count)
    if video_limit and sum(durations) > video_limit:
        raise Error(f"Total reference video duration exceeds {video_limit} seconds")
    audios, durations = [], []
    for i, item in refs["audio"]:
        encoded = audio_bytes(item, 50 * MiB)
        count = item["waveform"].shape[-1] / item["sample_rate"]
        if check_clips and not 2 <= count <= 30:
            raise Error("Each reference audio clip must be 2–30 seconds")
        durations.append(count)
        audios.append(("audio_urls", f"audio{i}.wav", "audio/wav", encoded))
    if audio_limit and sum(durations) > audio_limit:
        raise Error(f"Total reference audio duration exceeds {audio_limit} seconds")
    return images + videos + audios


def tail_url(record):
    if not isinstance(record, dict):
        return ""
    for field in ("last_frame_url", "last_frame"):
        link = record.get(field)
        if isinstance(link, dict):
            link = link.get("url")
        if isinstance(link, str) and link.startswith(("https://", "http://")):
            return link
    for field in ("data", "result", "output", "content", "metadata"):
        link = tail_url(record.get(field))
        if link:
            return link
    return ""


class Seedance26(_LegacyVideoNode):
    DESCRIPTION = "Seedance 2.6：Global Flash 支持自动时长、480p / 720p / native1080p。Flash 系列限 10 图、5 视频、5 音频，标准版 30/10/10。"
    RETURN_TYPES = (*_LegacyVideoNode.RETURN_TYPES, "STRING")
    RETURN_NAMES = (*_LegacyVideoNode.RETURN_NAMES, "last_frame_url")

    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {
            "model": combo(SEEDANCE_MODELS), "prompt": PROMPT,
            "seconds": ([-1, *range(4, 31)], {"default": 5, "tooltip": "-1: domestic Standard uses 5 seconds; Global uses automatic duration."}),
            "resolution": combo([*STANDARD_RES, "480p"]), "ratio": combo(RATIOS),
            "reference_task": combo(MULTI_MODES),
        }, "optional": {
            **inputs((30, 10, 10)), **OPTIONS,
            "api_seed": ("INT", {"default": -1, "min": -1, "max": 2147483647, "tooltip": "Global only; -1 omits the provider seed. The separate seed widget controls ComfyUI caching."}),
            "return_last_frame": ("BOOLEAN", {"default": False, "tooltip": "Global only: output the final-frame URL if returned by the service."}),
            **URL_INPUTS,
        }}

    @staticmethod
    def plan(v, strict):
        model = choice(v, "model", SEEDANCE_MODELS)
        flash = "-flash-" in model
        global_ = "-global-" in model
        body = {"model": model}
        prompt = text(v, "prompt", maximum=20480, required=strict and not model.endswith("-i2v")).strip()
        if prompt:
            body["prompt"] = prompt
        seconds = duration(v, allow_default=global_ or not flash)
        resolution = v.get("resolution", "720p")
        valid_res = GLOBAL_FLASH_RES if flash and global_ else FLASH_RES if flash else STANDARD_RES
        if resolution not in valid_res:
            raise Error("Resolution is not available on the selected Seedance 2.6 tier")
        ratio = choice(v, "ratio", RATIOS)
        meta = {"resolution": resolution, "ratio": ratio}
        # The bound model dictates the available media and optional request flags.
        refs, urls = references(v, (10, 5, 5) if flash else (30, 10, 10))
        images, videos, audios = [len(refs[name]) + len(urls[name]) for name in TYPES]
        if model.endswith("-t2v"):
            if images or videos or audios:
                raise Error("T2V accepts a prompt only, without reference media")
        elif model.endswith("-i2v"):
            indexes = list(range(1, images + 1)) if urls["image"] else [i for i, _ in refs["image"]]
            if videos or audios or indexes not in ([], [1], [1, 2]) or (strict and not images):
                raise Error("I2V needs image1 (first frame) and optionally image2 (last frame)")
            meta["ratio"] = "adaptive"
        else:
            mode = choice(v, "reference_task", MULTI_MODES)
            if mode == "edit" and not global_:
                raise Error("Edit is available only on Global Multi")
            if mode in ("edit", "extend"):
                if strict and not videos:
                    raise Error("Edit/extend requires a reference video")
                meta["ratio"] = "adaptive"
            if mode == "edit":
                seconds = -1
            elif mode == "extend" and seconds == -1:
                raise Error("Set an explicit added duration for extend")
            if mode != "auto":
                meta["omni_reference_task_type"] = mode
            if strict and not (images or videos or audios):
                raise Error("Multi needs at least one reference")
        if global_:
            native = v.get("api_seed", -1)
            if type(native) is not int or not -1 <= native <= 2147483647:
                raise Error("Invalid Global API seed")
            if native >= 0:
                meta["seed"] = native
            if v.get("return_last_frame") is True:
                meta["return_last_frame"] = True
        body["seconds"] = str(seconds)
        body["metadata"] = meta
        return apply_urls(body, urls), refs

    def prepare(self, values):
        body, refs = self.plan(values, True)
        if body["model"].endswith("-i2v") and len(refs["image"]) == 2:
            dims = [getattr(item, "shape", ())[1:3] for _, item in refs["image"]]
            if len(dims[0]) != 2 or len(dims[1]) != 2 or dims[0][0] * dims[1][1] != dims[1][0] * dims[0][1]:
                raise Error("Both frame images must have the same aspect ratio")
        return body, reference_media(refs, video_limit=30, audio_limit=30, check_clips=True)

    def run(self, prepared, config, progress):
        out = super().run(prepared, config, progress)
        out["result"] += (tail_url(json.loads(out["result"][3])),)
        return out

    def error_result(self, message):
        out = super().error_result(message)
        out["result"] += ("",)
        return out


class MagiPerTask(_LegacyVideoNode):
    DESCRIPTION = "1080p Magi 2 per-task. Text only or up to 10 image, 5 video and 3 audio references; images are not first/last frames."

    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {"prompt": PROMPT, "seconds": ("INT", {"default": 5, "min": 4, "max": 30}),
                "ratio": combo(RATIOS[:-1])}, "optional": {**inputs((10, 5, 3)), **OPTIONS, **URL_INPUTS}}

    @staticmethod
    def plan(v, strict):
        prompt = text(v, "prompt", required=strict).strip()
        metadata = {"resolution": "1080p", "ratio": choice(v, "ratio", RATIOS[:-1])}
        refs, urls = references(v, (10, 5, 3))
        return apply_urls({"model": MAGI, "prompt": prompt, "seconds": str(duration(v)), "metadata": metadata}, urls), refs

    def prepare(self, values):
        body, refs = self.plan(values, True)
        return body, reference_media(refs)


def synchronous_json(config, endpoint, label, **args):
    try:
        with api._get_session().post(config["base_url"] + endpoint,
                headers=api._headers(config["api_key"], json_content="json" in args),
                timeout=(15, max(120, config.get("timeout", 120))), allow_redirects=False, **args) as response:
            try:
                payload = response.json()
            except ValueError:
                payload = None
            if not 200 <= response.status_code < 300:
                raise Error(f"{label} returned HTTP {response.status_code}: " +
                            api.extract_error_message(payload, "provider rejected the request"))
            if not isinstance(payload, dict):
                raise Error(f"{label} expected a JSON response")
            return payload
    except api.requests.RequestException as exc:
        raise Error(f"{label} connection failed ({type(exc).__name__}); request was not repeated") from None


class StepAudioASR(_LowPriceNode):
    DESCRIPTION = "StepAudio ASR Max: synchronous transcription, JSON only; Chinese, English, Japanese, Korean, French and Spanish."
    RETURN_TYPES = ("STRING", "STRING")
    RETURN_NAMES = ("text", "response")
    COMFLY_CONCURRENT_DISABLED = True

    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {"audio": (api.AUDIO_TYPE,)},
                "optional": {key: OPTIONS[key] for key in ("api_config", "skip_error")}}

    @staticmethod
    def plan(v, strict):
        audio = v.get("audio")
        if strict and audio is None:
            raise Error("Connect an AUDIO source")
        return audio

    def prepare(self, values):
        return audio_bytes(self.plan(values, True), 50 * MiB)

    def run(self, data, config, progress):
        progress(15)
        raw = synchronous_json(config, "/v1/audio/transcriptions", "StepAudio ASR Max",
            data={"model": ASR, "response_format": "json"}, files={"file": ("source.wav", data, "audio/wav")})
        transcript = api._extract_transcription_text(raw).strip()
        if not transcript:
            raise Error("StepAudio ASR Max response had no text")
        progress(100)
        return {"result": (transcript, json.dumps(raw, ensure_ascii=False)), "ui": {"text": [transcript]}}

    def error_result(self, message):
        return {"result": ("", json.dumps({"error": message}, ensure_ascii=False)), "ui": {"text": [message]}}


class StepAudioTTS(_LowPriceNode):
    DESCRIPTION = "StepAudio 3 TTS: Chinese/English/Japanese, up to 5,000 characters, 7 voices and 0.5–2× speed. No voice cloning."
    RETURN_TYPES = (api.AUDIO_TYPE, "STRING", "STRING", "STRING")
    RETURN_NAMES = ("audio", "audio_url", "task_id", "response")
    COMFLY_CONCURRENT_DISABLED = True

    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {"prompt": PROMPT, "voice": combo(VOICES),
                             "speed": ("FLOAT", {"default": 1.0, "min": .5, "max": 2., "step": .05})},
                "optional": OPTIONS.copy()}

    @staticmethod
    def plan(v, strict):
        prompt = text(v, "prompt", maximum=5000, required=strict).strip()
        speed = v.get("speed", 1.)
        if type(speed) not in (int, float) or not .5 <= speed <= 2.:
            raise Error("Choose a speech speed between 0.5 and 2.0")
        return {"model": TTS, "prompt": prompt,
                "metadata": {"voice": choice(v, "voice", VOICES), "speed": float(speed)}}

    def prepare(self, values):
        return self.plan(values, True)

    def run(self, body, config, progress):
        task, _ = api.submit_audio_task(body, config, retry_server_errors=False)
        progress(20)
        raw = api.poll_audio_task(task, config, on_progress=lambda value: progress(20 + value * .75))
        url = api.extract_audio_url(raw)
        wave = api.download_audio(url, "wav", 24000)
        progress(100)
        return result((wave, url), task, raw, [url])

    def error_result(self, message):
        return result((api.make_error_audio(), ""), "", {"error": message}, [message])


class GeminiDecision(_LowPriceNode):
    DESCRIPTION = "Gemini Decision Latest: state + named choice questions. Returns the first choice, all answers/probabilities, and JSON."
    RETURN_TYPES = ("STRING", "STRING", "STRING")
    RETURN_NAMES = ("choice", "answers_json", "response")
    COMFLY_CONCURRENT_DISABLED = True

    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {"state": PROMPT, "questions_json": ("STRING", {"default": QUESTIONS, "multiline": True})},
                "optional": {key: OPTIONS[key] for key in ("api_config", "skip_error")}}

    @staticmethod
    def plan(v, strict):
        state = v.get("state", "")
        if not isinstance(state, str) or (strict and not state.strip()):
            raise Error("Enter a non-empty decision state")
        try:
            questions = json.loads(v.get("questions_json", QUESTIONS))
        except (TypeError, ValueError) as exc:
            raise Error("questions_json must be a valid JSON object") from exc
        if not isinstance(questions, dict) or not questions:
            raise Error("Provide at least one question by name")
        for key, q in questions.items():
            if not key.strip() or not isinstance(q, dict) or q.get("type") != "choice":
                raise Error("Each named question must have type=choice")
            instructions, criteria = q.get("instructions"), q.get("criteria")
            if not isinstance(instructions, str) or not instructions.strip() or not isinstance(criteria, dict) or not criteria:
                raise Error("Each question needs instructions and named criteria")
            if any(not label.strip() or not isinstance(desc, str) or not desc.strip() for label, desc in criteria.items()):
                raise Error("Each criterion needs a name and description")
        return {"model": DECISION, "state": state.strip(), "questions": questions}

    def prepare(self, values):
        return self.plan(values, True)

    def run(self, body, config, progress):
        progress(15)
        raw = synchronous_json(config, "/v1/decisions", "Gemini Decision Latest", json=body)
        answers = raw.get("answers")
        if not isinstance(answers, dict):
            raise Error("Decision response did not include answers")
        for name, q in body["questions"].items():
            answer = answers.get(name)
            if not isinstance(answer, dict) or not isinstance(answer.get("choice"), str) or answer["choice"] not in q["criteria"]:
                raise Error(f"Decision response did not contain a valid choice for {name}")
        first = answers[next(iter(body["questions"]))]["choice"]
        encoded = json.dumps(answers, ensure_ascii=False)
        progress(100)
        return {"result": (first, encoded, json.dumps(raw, ensure_ascii=False)), "ui": {"text": [first, encoded]}}

    def error_result(self, message):
        return {"result": ("", "{}", json.dumps({"error": message}, ensure_ascii=False)), "ui": {"text": [message]}}


CLASSES = (Seedance26, MagiPerTask, StepAudioASR, StepAudioTTS, GeminiDecision)
TITLES = (
    "zhenzhen-Seedance 2.6 文生 / 首尾帧 / 多模态（平价小屋）",
    "zhenzhen-MAGI 2 按次版（平价小屋）",
    "zhenzhen-StepAudio 3 ASR Max 语音转写（平价小屋）",
    "zhenzhen-StepAudio 3 TTS 语音合成（平价小屋）",
    "zhenzhen-Gemini Decision Latest 结构化决策（平价小屋）",
)
