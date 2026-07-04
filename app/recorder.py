import queue
import threading
import numpy as np
import sounddevice as sd
from app.config import SAMPLE_RATE, CHANNELS, DTYPE


class Recorder:
    """Captures microphone audio into a PCM bytes buffer."""

    def __init__(self):
        self._q: queue.Queue[np.ndarray] = queue.Queue()
        self._stream: sd.InputStream | None = None
        self._chunks: list[np.ndarray] = []
        self._lock = threading.Lock()

    def start(self) -> None:
        self._chunks.clear()
        self._stream = sd.InputStream(
            samplerate=SAMPLE_RATE,
            channels=CHANNELS,
            dtype=DTYPE,
            callback=self._callback,
        )
        self._stream.start()

    def stop(self) -> bytes:
        if self._stream:
            self._stream.stop()
            self._stream.close()
            self._stream = None
        if not self._chunks:
            return b""
        audio = np.concatenate(self._chunks, axis=0)
        return audio.tobytes()

    def _callback(self, indata: np.ndarray, frames: int, time, status) -> None:
        self._chunks.append(indata.copy())
