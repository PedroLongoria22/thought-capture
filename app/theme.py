"""Visual theme for Thought Capture.

All colors and widget styling live here so the look of the app can be
changed in one place. QSS is Qt's dialect of CSS — selectors target
widget classes (QPushButton) or objectName (#recordBtn).
"""

# Palette
BG        = "#12141a"   # window background — near-black slate
CARD      = "#1c1f27"   # panels: transcript, history
CARD_EDGE = "#2a2e3a"   # subtle border around panels
TEXT      = "#e8eaf0"   # primary text
MUTED     = "#8b90a0"   # secondary text: status line, history label
ACCENT    = "#10b981"   # emerald — idle record button
ACCENT_HI = "#34d399"   # emerald hover
DANGER    = "#ef4444"   # red — recording in progress
DANGER_HI = "#f87171"   # red hover
DISABLED  = "#3a3f4d"

APP_STYLE = f"""
QMainWindow, QWidget {{
    background-color: {BG};
    color: {TEXT};
    font-family: "Segoe UI";
}}

QLabel#appTitle {{
    font-size: 22px;
    font-weight: 700;
    color: {TEXT};
}}

QLabel#appTagline {{
    font-size: 12px;
    color: {MUTED};
}}

QLabel#statusLabel {{
    color: {MUTED};
    font-style: italic;
}}

QLabel#recIndicator {{
    font-family: "Segoe UI";
    font-size: 13px;
    font-weight: 700;
    letter-spacing: 2px;
    color: {TEXT};
}}

QPushButton#saveBtn, QPushButton#deleteBtn {{
    background-color: transparent;
    border: 1px solid {CARD_EDGE};
    border-radius: 8px;
    padding: 7px 16px;
    font-size: 12px;
    font-weight: 600;
    color: {TEXT};
}}

QPushButton#saveBtn:hover {{
    border-color: {ACCENT};
    color: {ACCENT_HI};
}}

QPushButton#deleteBtn:hover {{
    border-color: {DANGER};
    color: {DANGER_HI};
}}

QPushButton#saveBtn:disabled, QPushButton#deleteBtn:disabled {{
    color: {MUTED};
    border-color: {CARD};
}}

QLabel#historyLabel {{
    color: {MUTED};
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 1px;
}}

QTextEdit#transcriptBox {{
    background-color: {CARD};
    border: 1px solid {CARD_EDGE};
    border-radius: 10px;
    padding: 12px;
    font-size: 13px;
    selection-background-color: {ACCENT};
}}

QListWidget#historyList {{
    background-color: {CARD};
    border: 1px solid {CARD_EDGE};
    border-radius: 10px;
    padding: 6px;
    font-size: 12px;
    outline: none;
}}

QListWidget#historyList::item {{
    padding: 8px 10px;
    border-radius: 6px;
    color: {TEXT};
}}

QListWidget#historyList::item:hover {{
    background-color: {CARD_EDGE};
}}

QListWidget#historyList::item:selected {{
    background-color: {ACCENT};
    color: {BG};
}}

QScrollBar:vertical {{
    background: transparent;
    width: 10px;
    margin: 2px;
}}

QScrollBar::handle:vertical {{
    background: {CARD_EDGE};
    border-radius: 5px;
    min-height: 24px;
}}

QScrollBar::handle:vertical:hover {{
    background: {MUTED};
}}

QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
    height: 0px;
}}
"""


def record_button_style(active: bool) -> str:
    bg, hover = (DANGER, DANGER_HI) if active else (ACCENT, ACCENT_HI)
    return f"""
        QPushButton {{
            background-color: {bg};
            color: {BG};
            border: none;
            border-radius: 14px;
            padding: 14px 24px;
            font-size: 14px;
            font-weight: 700;
        }}
        QPushButton:hover {{
            background-color: {hover};
        }}
        QPushButton:pressed {{
            margin-top: 1px;
        }}
        QPushButton:disabled {{
            background-color: {DISABLED};
            color: {MUTED};
        }}
    """
