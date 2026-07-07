import json
from pathlib import Path
import vosk
from app.config import SAMPLE_RATE

# Pause-based punctuation: Vosk reports the start/end time of every word,
# so silence between words becomes punctuation. Tuned for spoken notes.
SENTENCE_GAP = 0.90  # seconds of silence that end a sentence
COMMA_GAP = 0.45     # shorter breath pause -> comma


class Transcriber:
    """Wraps a Vosk model and converts raw PCM bytes to punctuated text."""

    def __init__(self, model_path: Path):
        vosk.SetLogLevel(-1)
        self._model = vosk.Model(str(model_path))

    def transcribe(self, pcm_bytes: bytes) -> str:
        if not pcm_bytes:
            return ""
        rec = vosk.KaldiRecognizer(self._model, SAMPLE_RATE)
        rec.SetWords(True)

        words: list[dict] = []
        chunk_size = 8000 * 2  # 0.5 s of int16 samples
        offset = 0
        while offset < len(pcm_bytes):
            chunk = pcm_bytes[offset : offset + chunk_size]
            if rec.AcceptWaveform(chunk):
                words.extend(json.loads(rec.Result()).get("result", []))
            offset += chunk_size
        words.extend(json.loads(rec.FinalResult()).get("result", []))

        return _punctuate(words)


def _punctuate(words: list[dict]) -> str:
    if not words:
        return ""

    out: list[str] = []
    new_sentence = True
    for i, w in enumerate(words):
        token = w["word"]

        if token == "i":
            token = "I"
        elif token.startswith("i'"):
            token = "I" + token[1:]

        if new_sentence:
            token = token[0].upper() + token[1:]
            new_sentence = False

        if i + 1 < len(words):
            gap = words[i + 1]["start"] - w["end"]
            if gap >= SENTENCE_GAP:
                token += "."
                new_sentence = True
            elif gap >= COMMA_GAP:
                token += ","
        else:
            token += "."

        out.append(token)

    return " ".join(out)
