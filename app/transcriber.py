import json
from pathlib import Path
import vosk
from app.config import SAMPLE_RATE


class Transcriber:
    """Wraps a Vosk model and converts raw PCM bytes to text."""

    def __init__(self, model_path: Path):
        vosk.SetLogLevel(-1)
        self._model = vosk.Model(str(model_path))

    def transcribe(self, pcm_bytes: bytes) -> str:
        if not pcm_bytes:
            return ""
        rec = vosk.KaldiRecognizer(self._model, SAMPLE_RATE)
        rec.SetWords(False)

        chunk_size = 8000 * 2  # 0.5 s of int16 samples
        offset = 0
        while offset < len(pcm_bytes):
            chunk = pcm_bytes[offset : offset + chunk_size]
            rec.AcceptWaveform(chunk)
            offset += chunk_size

        result = json.loads(rec.FinalResult())
        return result.get("text", "").strip()
