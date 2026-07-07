from __future__ import annotations

import time

from PyQt6.QtCore import QThread, QTimer, pyqtSignal, Qt
from PyQt6.QtWidgets import (
    QApplication,
    QHBoxLayout,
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
from app.database import delete_entry, fetch_all, init_db, insert_entry, update_entry
from app.recorder import Recorder
from app.theme import record_button_style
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
        self._current_id: int | None = None
        self._rec_started = 0.0
        self._rec_timer = QTimer(self)
        self._rec_timer.setInterval(500)
        self._rec_timer.timeout.connect(self._tick_recording)

        self._conn = init_db()
        self._build_ui()
        self._load_history()
        self._start_model_load()

    def _build_ui(self) -> None:
        root = QWidget()
        self.setCentralWidget(root)
        layout = QVBoxLayout(root)
        layout.setSpacing(14)
        layout.setContentsMargins(24, 24, 24, 24)

        title = QLabel("Thought Capture")
        title.setObjectName("appTitle")
        layout.addWidget(title)

        tagline = QLabel("Speak it. Keep it. Offline.")
        tagline.setObjectName("appTagline")
        layout.addWidget(tagline)

        self._status_label = QLabel("Loading speech model…")
        self._status_label.setObjectName("statusLabel")
        self._status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self._status_label)

        self._btn = QPushButton(self._RECORD_IDLE)
        self._btn.setEnabled(False)
        self._btn.setMinimumHeight(56)
        self._btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self._btn.clicked.connect(self._toggle_recording)
        self._apply_btn_style(active=False)
        layout.addWidget(self._btn)

        self._rec_indicator = QLabel("")
        self._rec_indicator.setObjectName("recIndicator")
        self._rec_indicator.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._rec_indicator.hide()
        layout.addWidget(self._rec_indicator)

        self._transcript = QTextEdit()
        self._transcript.setObjectName("transcriptBox")
        self._transcript.setPlaceholderText("Your transcription will appear here…")
        self._transcript.setMinimumHeight(120)
        layout.addWidget(self._transcript)

        actions = QHBoxLayout()
        actions.setSpacing(10)
        self._save_btn = QPushButton("Save Edit")
        self._save_btn.setObjectName("saveBtn")
        self._save_btn.setEnabled(False)
        self._save_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self._save_btn.clicked.connect(self._save_edit)
        self._delete_btn = QPushButton("Delete Entry")
        self._delete_btn.setObjectName("deleteBtn")
        self._delete_btn.setEnabled(False)
        self._delete_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self._delete_btn.clicked.connect(self._delete_entry)
        actions.addWidget(self._save_btn)
        actions.addWidget(self._delete_btn)
        actions.addStretch(1)
        layout.addLayout(actions)

        history_label = QLabel("HISTORY")
        history_label.setObjectName("historyLabel")
        layout.addWidget(history_label)

        self._history = QListWidget()
        self._history.setObjectName("historyList")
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
        self._current_id = None
        self._save_btn.setEnabled(False)
        self._delete_btn.setEnabled(False)
        self._history.clearSelection()
        self._transcript.setPlaceholderText("Listening…")
        self._transcript.clear()
        self._btn.setText(self._RECORD_ACTIVE)
        self._apply_btn_style(active=True)
        self._rec_started = time.monotonic()
        self._rec_indicator.show()
        self._tick_recording()
        self._rec_timer.start()
        self._recorder.start()

    def _stop_recording(self) -> None:
        self._recording = False
        self._rec_timer.stop()
        self._rec_indicator.hide()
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
        self._current_id = entry_id
        self._save_btn.setEnabled(True)
        self._delete_btn.setEnabled(True)

    def _on_transcription_error(self, msg: str) -> None:
        self._btn.setEnabled(True)
        self._btn.setText(self._RECORD_IDLE)
        self._apply_btn_style(active=False)
        QMessageBox.critical(self, "Transcription Error", msg)

    def _load_history(self) -> None:
        for row in fetch_all(self._conn):
            self._prepend_history_row(row)

    def _prepend_history_row(self, row: dict) -> None:
        item = QListWidgetItem(_row_label(row))
        item.setData(Qt.ItemDataRole.UserRole, dict(row))
        self._history.insertItem(0, item)

    def _on_history_click(self, item: QListWidgetItem) -> None:
        row = item.data(Qt.ItemDataRole.UserRole)
        self._transcript.setPlainText(row["transcript"])
        self._current_id = row["id"]
        self._save_btn.setEnabled(True)
        self._delete_btn.setEnabled(True)

    def _find_history_item(self, entry_id: int) -> QListWidgetItem | None:
        for i in range(self._history.count()):
            item = self._history.item(i)
            if item.data(Qt.ItemDataRole.UserRole)["id"] == entry_id:
                return item
        return None

    def _save_edit(self) -> None:
        if self._current_id is None:
            return
        text = self._transcript.toPlainText().strip()
        if not text:
            QMessageBox.warning(self, "Empty Entry",
                                "The entry is empty — use Delete Entry to remove it instead.")
            return
        update_entry(self._conn, self._current_id, text)
        item = self._find_history_item(self._current_id)
        if item:
            row = item.data(Qt.ItemDataRole.UserRole)
            row["transcript"] = text
            item.setData(Qt.ItemDataRole.UserRole, row)
            item.setText(_row_label(row))
        self._save_btn.setText("Saved ✓")
        QTimer.singleShot(1500, lambda: self._save_btn.setText("Save Edit"))

    def _delete_entry(self) -> None:
        if self._current_id is None:
            return
        answer = QMessageBox.question(self, "Delete Entry",
                                      "Delete this entry from history permanently?")
        if answer != QMessageBox.StandardButton.Yes:
            return
        delete_entry(self._conn, self._current_id)
        item = self._find_history_item(self._current_id)
        if item:
            self._history.takeItem(self._history.row(item))
        self._current_id = None
        self._transcript.clear()
        self._save_btn.setEnabled(False)
        self._delete_btn.setEnabled(False)

    def _tick_recording(self) -> None:
        seconds = time.monotonic() - self._rec_started
        elapsed = int(seconds)
        # blink the dot by alternating its color every half-second tick
        color = "#ef4444" if int(seconds * 2) % 2 == 0 else "#7f1d1d"
        self._rec_indicator.setText(
            f'<span style="color:{color}">●</span> REC {elapsed // 60}:{elapsed % 60:02d}'
        )

    def _apply_btn_style(self, active: bool) -> None:
        self._btn.setStyleSheet(record_button_style(active))

    def closeEvent(self, event) -> None:
        if self._conn:
            self._conn.close()
        super().closeEvent(event)


def _now_str() -> str:
    from datetime import datetime
    return datetime.now().strftime("%Y-%m-%dT%H:%M:%S")


def _row_label(row: dict) -> str:
    dt = row["created_at"].replace("T", "  ")
    preview = row["transcript"][:80].replace("\n", " ")
    if len(row["transcript"]) > 80:
        preview += "…"
    return f"{dt}    {preview}"
