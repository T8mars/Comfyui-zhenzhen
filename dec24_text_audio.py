"""Synchronous vector, decision and ASR requests; async TTS on the Low Price channel."""
import base64
import json
import math
from pathlib import Path

from .dec19_low_price_nodes import StepAudioTTS, synchronous_json
from .h3_comfy_contracts import slots as linked_slots
from .nov21_contracts import audio_bytes, choice, image_bytes, text
from .nov21_low_price_nodes import OPTIONS, PROMPT, Error, _LowPriceNode, api, combo, slots


EMBEDDINGS = [
    "zhenzhen/pplx-embed-v1-0.6b", "zhenzhen/voyage-4-lite", "baai/bge-m3",
    "qwen/qwen3-embedding-4b", "qwen/qwen3-embedding-8b", "zhenzhen/gm-embedding-001",
    "zhenzhen/gm-embedding-2", "zhenzhen/text-embedding-3-large",
    "zhenzhen/text-embedding-3-small", "zhenzhen/text-embedding-ada-002",
]
VOICE_DATA = json.loads((Path(__file__).parent / "web/data/dec24_voices.json").read_text(encoding="utf-8"))
SYNC_OPTIONS = {k: OPTIONS[k] for k in ("api_config", "skip_error")}
DEFAULT_QUESTIONS = {"team": {"type": "choice", "instructions": "Which team should handle the request?",
                              "criteria": {"delivery": "Shipping or tracking", "support": "Technical support"}}}


def dump(value):
    return json.dumps(value, ensure_ascii=False, allow_nan=False, separators=(",", ":"))


def ordered_vectors(raw, count):
    rows = raw.get("data") if isinstance(raw, dict) else None
    if count <= 0 or not isinstance(rows, list) or len(rows) != count:
        raise Error("Embedding count does not match the input")
    result = [None] * count
    dimension = None
    for row in rows:
        if not isinstance(row, dict):
            raise Error("Invalid embedding record")
        i, data = row.get("index"), row.get("embedding")
        if type(i) is not int or not 0 <= i < count or result[i] is not None:
            raise Error("Invalid or duplicate embedding index")
        if (not isinstance(data, list) or not data or (dimension and len(data) != dimension)
                or any(type(x) not in (float, int) or not math.isfinite(x) for x in data)):
            raise Error("Expected nonempty finite embedding vectors of equal dimension")
        dimension = len(data)
        result[i] = data
    return result


def rank(texts, vectors):
    # All comparisons use vectors from the same request. Undefined zero-vector scores are omitted.
    scores = []
    if len(vectors) > 1:
        query = vectors[0]
        length = math.hypot(*query)
        for index, vec in enumerate(vectors[1:], 1):
            norm = math.hypot(*vec)
            if length and norm:
                score = math.fsum((x / length) * (y / norm) for x, y in zip(query, vec))
                scores.append({"index": index, "text": texts[index], "cosine": max(-1., min(1., score))})
    return sorted(scores, key=lambda row: -row["cosine"])


class Embeddings(_LowPriceNode):
    COMFLY_CONCURRENT_DISABLED = True
    RETURN_TYPES = ("STRING", "INT", "INT", "STRING", "STRING", "STRING")
    RETURN_NAMES = ("vectors_json", "dimensions", "count", "ranking_json", "best_match", "summary")
    DESCRIPTION = ("文本向量，不是聊天或 CLIP。single 整段输入；lines 每行一条；json 输入字符串数组。"
                   "批量时以第一条为查询，按余弦相似度排序其余文本。向量按输入次序返回，请勿混用不同模型。")

    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {"model": combo(EMBEDDINGS), "input_mode": combo(["single", "lines", "json"]),
                             "text": ("STRING", {"default": "", "multiline": True, "dynamicPrompts": False})},
                "optional": SYNC_OPTIONS.copy()}

    @staticmethod
    def plan(v, strict):
        model = choice(v, "model", EMBEDDINGS)
        mode = choice(v, "input_mode", ["single", "lines", "json"])
        value = text(v, "text", required=strict)
        if strict:
            if mode == "lines":
                value = [s.strip() for s in value.splitlines() if s.strip()]
            elif mode == "json":
                try:
                    value = json.loads(value)
                except ValueError as exc:
                    raise Error("Enter a JSON array of strings") from exc
                if not isinstance(value, list) or not value or any(not isinstance(s, str) or not s.strip() for s in value):
                    raise Error("Enter a nonempty JSON array of nonblank strings")
        return {"model": model, "input": value}

    def prepare(self, values):
        return self.plan(values, True)

    def run(self, body, config, progress):
        progress(10)
        raw = synchronous_json(config, "/v1/embeddings", "Embeddings", json=body)
        texts = body["input"] if isinstance(body["input"], list) else [body["input"]]
        vectors = ordered_vectors(raw, len(texts))
        scores = rank(texts, vectors)
        best = scores[0]["text"] if scores else ""
        summary = f"{body['model']} | {len(texts)} × {len(vectors[0])}"
        if scores:
            summary += f"\n匹配：{best[:300]}  ({scores[0]['cosine']:.5f})"
        progress(100)
        return {"result": (dump(vectors), len(vectors[0]), len(texts), dump(scores), best, summary),
                "ui": {"text": [summary]}}

    def error_result(self, message):
        return {"result": ("[]", 0, 0, "[]", "", message), "ui": {"text": [message]}}


def questions(raw):
    try:
        data = json.loads(raw)
    except ValueError as exc:
        raise Error("questions_json must be a valid JSON object") from exc
    if not isinstance(data, dict) or not data:
        raise Error("Provide at least one named question")
    def present(s):
        return isinstance(s, str) and bool(s.strip())
    for name, q in data.items():
        if not present(name) or not isinstance(q, dict) or not present(q.get("instructions")):
            raise Error("Each named question needs instructions")
        kind, criteria = q.get("type"), q.get("criteria")
        if kind == "choice":
            if not isinstance(criteria, dict) or not criteria or not all(present(k) and present(v) for k, v in criteria.items()):
                raise Error("choice needs named criteria with descriptions")
        elif kind == "score":
            if not isinstance(criteria, list) or not criteria or not all(map(present, criteria)):
                raise Error("score needs an ordered array of criteria")
        elif kind != "noul":
            raise Error("Question type must be choice, noul or score")
        fields = {"type", "instructions"} if kind == "noul" else {"type", "instructions", "criteria"}
        if set(q) != fields:
            raise Error(f"Unexpected fields for {kind}: {name}")
    return data


class SubQ(_LowPriceNode):
    MODEL = "zhenzhen/subq-snap-1.3"
    COMFLY_CONCURRENT_DISABLED = True
    DESCRIPTION = "图文决策：单选 choice、是非 noul、分级 score。最多 16 张图。answers_json 含所有问题及返回的概率。"
    RETURN_TYPES = ("STRING", "STRING", "STRING")
    RETURN_NAMES = ("first_answer", "answers_json", "response")

    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {"model": combo([cls.MODEL]), "state": PROMPT,
                             "questions_json": ("STRING", {"multiline": True, "dynamicPrompts": False,
                                                            "default": json.dumps(DEFAULT_QUESTIONS, indent=2)})},
                "optional": {**slots("image", 16, "IMAGE"), **SYNC_OPTIONS}}

    @classmethod
    def plan(cls, v, strict):
        refs = linked_slots(v, "image", 16)
        state = text(v, "state", required=strict).strip()
        qs = text(v, "questions_json", default=dump(DEFAULT_QUESTIONS))
        return {"model": choice(v, "model", [cls.MODEL]), "state": state,
                "questions": questions(qs) if strict else None}, refs

    def prepare(self, values):
        body, refs = self.plan(values, True)
        if refs:
            parts = [body["state"]]
            for i, image in refs:
                data = base64.b64encode(image_bytes(image, f"image{i}")).decode("ascii")
                parts.append({"type": "image_url", "image_url": {"url": "data:image/png;base64," + data}})
            body["state"] = parts
        return body

    def run(self, body, config, progress):
        progress(10)
        raw = synchronous_json(config, "/v1/decisions", "SubQ Snap 1.3", json=body)
        answers = raw.get("answers")
        if not isinstance(answers, dict) or any(answers.get(k) is None for k in body["questions"]):
            raise Error("SubQ response is missing one or more answers")
        name = next(iter(body["questions"]))
        for field, spec in body["questions"].items():
            key = spec["type"]
            answer = answers[field]
            if not isinstance(answer, dict) or answer.get(key) is None:
                raise Error(f"Invalid {key} answer for {field}")
            if key == "choice" and answer[key] not in spec["criteria"]:
                raise Error(f"Unknown choice for {field}")
        first = answers[name][body["questions"][name]["type"]]
        value = first if isinstance(first, str) else dump(first)
        progress(100)
        return {"result": (value, dump(answers), dump(raw)), "ui": {"text": [value]}}

    def error_result(self, message):
        return {"result": ("", "{}", dump({"error": message})), "ui": {"text": [message]}}


class _Transcription(_LowPriceNode):
    COMFLY_CONCURRENT_DISABLED = True
    RETURN_TYPES = ("STRING", "STRING", "STRING")
    RETURN_NAMES = ("text", "timestamps_json", "response")

    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {"model": combo(cls.MODELS), "audio": (api.AUDIO_TYPE,),
                             "response_format": combo(["json", "verbose_json"]),
                             "language": ("STRING", {"default": "", "tooltip": "留空自动识别，或指定语言，如 zh。"})},
                "optional": SYNC_OPTIONS.copy()}

    @classmethod
    def plan(cls, v, strict):
        fields = {"model": choice(v, "model", cls.MODELS),
                  "response_format": choice(v, "response_format", ["json", "verbose_json"])}
        language = text(v, "language").strip()
        if language:
            fields["language"] = language
        if strict and v.get("audio") is None:
            raise Error("Connect one AUDIO input")
        return fields

    def prepare(self, values):
        return self.plan(values, True), audio_bytes(values.get("audio"))

    def run(self, prepared, config, progress):
        fields, wav = prepared
        progress(10)
        raw = synchronous_json(config, "/v1/audio/transcriptions", fields["model"],
                               data=fields, files={"file": ("input.wav", wav, "audio/wav")})
        obj = raw["data"] if isinstance(raw.get("data"), dict) else raw
        transcript = api._extract_transcription_text(raw).strip()
        if not transcript and "text" not in obj:
            raise Error("Missing transcription text")
        stamps = obj.get(self.TIMING, [])
        progress(100)
        return {"result": (transcript, dump(stamps), dump(raw)), "ui": {"text": [transcript]}}

    def error_result(self, message):
        return {"result": ("", "[]", dump({"error": message})), "ui": {"text": [message]}}


class InworldSTT(_Transcription):
    MODELS = ["inworld-stt-1.5"]
    TIMING = "words"
    DESCRIPTION = "Inworld 1.5 自动转写，verbose_json 输出逐词起止时间。"


class VoxtralSTT(_Transcription):
    MODELS = ["voxtral-mini-transcribe-3.1", "voxtral-small-transcribe-3.1"]
    TIMING = "segments"
    DESCRIPTION = "Voxtral 3.1 Mini / Small，verbose_json 输出分段起止时间。"


class _Speech(StepAudioTTS):
    @classmethod
    def INPUT_TYPES(cls):
        required = {"model": combo(cls.MODELS), "prompt": PROMPT, "voice": combo(list(cls.VOICES))}
        if cls.FAMILY == "inworld":
            required.update(speed=("FLOAT", {"default": 1., "min": .5, "max": 1.5, "step": .05}),
                            instructions=("STRING", {"default": "", "multiline": True, "tooltip": "仅标准版，最多 1000 字符。"}))
        return {"required": required, "optional": OPTIONS.copy()}

    @classmethod
    def plan(cls, v, strict):
        model = choice(v, "model", cls.MODELS)
        prompt = text(v, "prompt", maximum=cls.LIMIT, required=strict).strip()
        voice = v.get("voice", next(iter(cls.VOICES)))
        if not isinstance(voice, str) or (voice not in cls.VOICES and voice not in cls.VOICES.values()):
            raise Error("Choose a documented voice for this model")
        meta = {"voice": cls.VOICES.get(voice, voice)}
        if cls.FAMILY == "inworld":
            speed = v.get("speed", 1.)
            if type(speed) not in (float, int) or not .5 <= speed <= 1.5:
                raise Error("Inworld speed must be between 0.5 and 1.5")
            meta["speed"] = speed
            if model == "inworld-tts-2":
                instructions = text(v, "instructions", maximum=1000).strip()
                if instructions:
                    meta["instructions"] = instructions
        return {"model": model, "prompt": prompt, "metadata": meta}


class InworldTTS(_Speech):
    FAMILY = "inworld"
    MODELS = ["inworld-tts-2", "inworld-tts-2-flash"]
    LIMIT = 4000
    VOICES = VOICE_DATA[FAMILY]
    DESCRIPTION = "Inworld TTS 2：499 个预设音色，4000 字符。Flash 只使用音色和语速，不发送 instructions。"


class VoxtralTTS(_Speech):
    FAMILY = "voxtral"
    MODELS = ["voxtral-mini-tts-3.1"]
    LIMIT = 5000
    VOICES = VOICE_DATA[FAMILY]
    DESCRIPTION = "Voxtral Mini TTS 3.1：66 个音色，最多 5000 字符。在正文中使用 [pause] 或 [pace=slow] 等标签。"
