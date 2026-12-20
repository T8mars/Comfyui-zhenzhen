"""Lyria 4: asynchronous music generation on the Low Price channel."""
from .dec18_low_price_nodes import volc_public_url
from .h3_comfy_contracts import slots
from .image_artifacts import download_file
from .nb21_flux_vidu_low_price_nodes import audio_to_mp3_bytes
from .nov21_contracts import choice, text
from .nov21_low_price_nodes import OPTIONS, Error, _LowPriceNode, api, combo, result


def public_track(url):
    if not isinstance(url, str) or any(c.isspace() for c in url) or not volc_public_url(url):
        raise Error("Lyria 4 requires one public HTTPS reference URL")
    return {"audio_urls": [url]}


def decode_mp3(path):
    audio = api.audio_bytes_to_comfy(path.read_bytes(), "mp3", 48000)
    if audio["waveform"].shape[-1] == 0:
        raise ValueError("Empty Lyria 4 music result")
    return audio, "mp3"


class Lyria4(_LowPriceNode):
    MODEL = "zhenzhen/lyria-4"
    DESCRIPTION = "Lyria 4：描述曲风、乐器、节奏或歌词。可选一段纯器乐参考。自动保存原始 MP3。"
    MAX_BYTES = 10 * 1024 * 1024
    COMFLY_CONCURRENT_DISABLED = True
    RETURN_TYPES = (api.AUDIO_TYPE, "STRING", "STRING", "STRING", "STRING")
    RETURN_NAMES = ("audio", "audio_url", "local_path", "task_id", "response")

    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {
            "model": combo([cls.MODEL]),
            "prompt": ("STRING", {"multiline": True, "default": "", "tooltip": "最多 5000 个字符，可指定纯音乐。"}),
        }, "optional": {
            "audio1": (api.AUDIO_TYPE, {"tooltip": "器乐参考，3–300 秒，不含人声。和 audio_url 二选一。"}),
            "audio_url": ("STRING", {"default": "", "tooltip": "可选公开 HTTPS 器乐链接，MP3 / WAV，最多 10 MiB。"}),
            **OPTIONS,
        }}

    @classmethod
    def plan(cls, v, strict):
        body = {"model": choice(v, "model", [cls.MODEL]),
                "prompt": text(v, "prompt", maximum=5000, required=strict).strip()}
        refs = slots(v, "audio", 1)
        url = text(v, "audio_url").strip()
        if url:
            if refs:
                raise Error("Choose audio1 or audio_url, not both")
            body["metadata"] = public_track(url)
        return body

    def prepare(self, values):
        body = self.plan(values, True)
        clip = values.get("audio1")
        if clip is None:
            return body, None
        wave = clip.get("waveform") if isinstance(clip, dict) else None
        rate = clip.get("sample_rate") if isinstance(clip, dict) else None
        if (not isinstance(wave, api.torch.Tensor) or wave.ndim != 3 or wave.shape[0] != 1
                or wave.shape[1] not in (1, 2) or type(rate) is not int or rate <= 0
                or not 3 * rate <= wave.shape[-1] <= 300 * rate or not api.torch.isfinite(wave).all()):
            raise Error("Lyria 4 expects one finite mono/stereo instrumental AUDIO clip of 3–300 seconds")
        data = api.audio_to_wav_bytes(clip) if wave.numel() * 2 < self.MAX_BYTES else None
        if data and len(data) <= self.MAX_BYTES:
            return body, (data, "instrumental.wav", "audio/wav")
        try:
            data = audio_to_mp3_bytes(clip)
        except (Error, OSError) as exc:
            raise Error("Lyria 4: use a shorter clip or install FFmpeg for MP3 encoding") from exc
        if not data or len(data) > self.MAX_BYTES:
            raise Error("Lyria 4 encoded reference exceeds 10 MiB")
        return body, (data, "instrumental.mp3", "audio/mpeg")

    def run(self, prepared, config, progress):
        body, upload = prepared
        if upload:
            body["metadata"] = public_track(api.upload_media(*upload, config))
        progress(10)
        task, _ = api.submit_audio_task(body, config, retry_server_errors=False)
        progress(20)
        raw = api.poll_audio_task(task, config, on_progress=lambda p: progress(20 + p * .75))
        url = api.extract_audio_url(raw)
        path, _, (audio, _) = download_file(url, "zhenzhen/lyria4/music", inspect=decode_mp3)
        progress(100)
        return result((audio, url, path), task, raw, [path])

    def error_result(self, message):
        return result((api.make_error_audio(48000), "", ""), "", {"error": message}, [message])
