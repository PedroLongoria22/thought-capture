from __future__ import annotations

from PyQt6.QtCore import QThread, pyqtSignal, Qt
from PyQt6.QtGui import QFont
from PyQt6.QtWidgets import (
    QApplication,
    QFrame,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from app.config import active_model_path
from app.database import fetch_all, init_db, insert_entry
from app.recorder import Recorder
from app.transcriber import Transcriber


class _WorkerThread(QThread):
    transcription_ready = pyqtSignal(str)
    error_occurred = pyqtSignal(str)

    def __init__(self, pcm: bytes, transcriber: Transcriber):
        super().__init__()
        self._pcm = pcm
        self._transcriber = transcriber

    def run(self) -> None:
        try:
            text = self._transcriber.transcribe(self._pcm)
            self.transcription_ready.emit(text)
        except Exception as exc:
            self.error_occurred.emit(str(exc))


class _ModelLoaderThread(QThread):
    loaded = pyqtSignal(object)
    failed = pyqtSignal(str)

    def __init__(self, model_path):
        super().__init__()
        self._model_path = model_path

    def run(self) -> None:
        try:
            t = Transcriber(self._model_path)
            self.loaded.emit(t)
        except Exception as exc:
            self.failed.emit(str(exc))


class MainWindow(QMainWindow):
    _RECORD_IDLE   = "● Start Recording"
    _RECORD_ACTIVE = "■  Stop Recording"

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Thought Capture")
        self.setMinimumSize(480, 640)

        self._recorder = Recorder()
        self._transcriber: Transcriber | None = None
        self._worker: _WorkerThread | None = None
        self._loader: _ModelLoaderThread | None = None
        self._recording = False

        self._conn = init_db()
        self._build_ui()
        self._load_history()
        self._start_model_load()

    def _build_ui(self) -> None:
        root = QWidget()
        self.setCentralWidget(root)
        layout = QVBoxLayout(root)
        layout.setSpacing(14)
        layout.setContentsMargins(20, 20, 20, 20)

        self._status_label = QLabel("Loading speech model…")
        self._status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._status_label.setStyleSheet("color: gray; font-style: italic;")
        layout.addWidget(self._status_label)

        self._btn = QPushButton(self._RECORD_IDLE)
        self._btn.setEnabled(False)
        self._btn.setMinimumHeight(56)
        self._btn.setFont(QFont("Segoe UI", 13, QFont.Weight.Bold))
        self._btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self._btn.clicked.connect(self._toggle_recording)
        self._apply_btn_style(active=False)
        layout.addWidget(self._btn)

        self._transcript = QTextEdit()
        self._transcript.setPlaceholderText("Your transcription will appear here…")
        self._transcript.setReadOnly(True)
        self._transcript.setMinimumHeight(120)
        self._transcript.setFont(QFont("Segoe UI", 11))
        layout.addWidget(self._transcript)

        sep = QFrame()
        sep.setFrameShape(QFrame.Shape.HLine)
        sep.setFrameShadow(QFrame.Shadow.Sunken)
        layout.addWidget(sep)

        history_label = QLabel("History")
        history_label.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
        history_label.setStyleSheet("color: gray;")
        layout.addWidget(history_label)

        self._history = QListWidget()
        self._history.setFont(QFont("Segoe UI", 10))
        self._history.setAlternatingRowColors(True)
        self._history.setSpacing(2)
        self._history.itemClicked.connect(self._on_history_click)
        layout.addWidget(self._history, stretch=1)

    def _start_model_load(self) -> None:
        model_path = active_model_path()
        if model_path is None:
            self._status_label.setText("")
            QMessageBox.warning(
                self,
                "Model Not Found",
                "No Vosk model was found in the models/ folder.\n\n"
                "Download the English model from:\n"
                "  https://alphacephei.com/vosk/models\n\n"
                "Unzip it into:\n"
                "  <app folder>\\models\\",
            )
            return

        self._loader = _ModelLoaderThread(model_path)
        self._loader.loaded.connect(self._on_model_loaded)
        self._loader.failed.connect(self._on_model_failed)
        self._loader.start()

    def _on_model_loaded(self, transcriber: Transcriber) -> None:
        self._transcriber = transcriber
        self._status_label.setText("")
        self._status_label.hide()
        self._btn.setEnabled(True)

    def _on_model_failed(self, msg: str) -> None:
        self._status_label.setText(f"Model load failed: {msg}")
        QMessageBox.critical(self, "Model Error", f"Could not load Vosk model:\n{msg}")

    def _toggle_recording(self) -> None:
        if not self._recording:
            self._start_recording()
        else:
            self._stop_recording()

    def _start_recording(self) -> None:
        self._recording = True
        self._transcript.setPlaceholderText("Listening…")
        self._transcript.clear()
        self._btn.setText(self._RECORD_ACTIVE)
        self._apply_btn_style(active=True)
        self._recorder.start()

    def _stop_recording(self) -> None:
        self._recording = False
        self._btn.setEnabled(False)
        self._btn.setText("Transcribing…")
        pcm = self._recorder.stop()

        self._worker = _WorkerThread(pcm, self._transcriber)
        self._worker.transcription_ready.connect(self._on_transcription_ready)
        self._worker.error_occurred.connect(self._on_transcription_error)
        self._worker.start()

    def _on_transcription_ready(self, text: str) -> None:
        self._btn.setEnabled(True)
        self._btn.setText(self._RECORD_IDLE)
        self._apply_btn_style(active=False)
        self._transcript.setPlaceholderText("Your transcription will appear here…")

        if not text:
            self._transcript.setPlaceholderText("Nothing detected — try again.")
            return

        self._transcript.setPlainText(text)
        entry_id = insert_entry(self._conn, text)
        self._prepend_history_row({"id": entry_id, "created_at": _now_str(), "transcript": text})

    def _on_transcription_error(self, msg: str) -> None:
        self._btn.setEnabled(True)
        self._btn.setText(self._RECORD_IDLE)
        self._apply_btn_style(active=False)
        QMessageBox.critical(self, "Transcription Error", msg)

    def _load_history(self) -> None:
        for row in fetch_all(self._conn):
            self._prepend_history_row(row)

    def _prepend_history_row(self, row: dict) -> None:
        dt = row["created_at"].replace("T", "  ")
        preview = row["transcript"][:80].replace("\n", " ")
        if len(row["transcript"]) > 80:
            preview += "…"
        item = QListWidgetItem(f"{dt}    {preview}")
        item.setData(Qt.ItemDataRole.UserRole, row["transcript"])
        self._history.insertItem(0, item)

    def _on_history_click(self, item: QListWidgetItem) -> None:
        full_text = item.data(Qt.ItemDataRole.UserRole)
        self._transcript.setPlainText(full_text)

    def _apply_btn_style(self, active: bool) -> None:
        if active:
            bg, hover, text = "#c0392b", "#e74c3c", "white"
        else:
            bg, hover, text = "#27ae60", "#2ecc71", "white"
        self._btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {bg};
                color: {text};
                border: none;
                border-radius: 8px;
                padding: 10px 24px;
            }}
            QPushButton:hover {{
                background-color: {hover};
            }}
            QPushButton:disabled {{
                background-color: #7f8c8d;
                color: #bdc3c7;
            }}
        """)

    def closeEvent(self, event) -> None:
        if self._conn:
            self._conn.close()
        super().closeEvent(event)


def _now_str() -> str:
    from datetime import datetime
    return datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
