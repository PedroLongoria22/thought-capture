# Thought Capture — Speech-to-Text Desktop App

**Author:** Pedro Longoria
**Built with:** Python · PyQt6 · Vosk · sounddevice · SQLite — with Claude Code as pair programmer

> **[▶ Try the live browser demo](https://pedrolongoria22.github.io/thought-capture/)** — no install, just a mic and Chrome/Edge.

![Thought Capture demo](docs/demo.gif)

---

## What It Does

Thought Capture is a lightweight desktop application that listens to your voice, transcribes it in real time using an offline AI speech model, and saves every entry to a local history database — no internet required, no subscription, no cloud.

Built for operators who think faster than they type.

---

## Features

- **One-click recording** — press to start, press to stop, with a live REC indicator and elapsed timer
- **Auto-punctuation** — pause-based: Vosk's word timings turn long pauses into periods, breath pauses into commas, with sentence capitalization
- **Fully offline** — powered by the Vosk speech recognition engine, all processing happens on your machine
- **Persistent history** — every transcription is saved to a local SQLite database and displayed in a scrollable history panel
- **Edit and delete** — click any past entry to review it, edit the text in place, save it back, or delete it permanently
- **Threaded architecture** — UI stays responsive while audio is being processed in the background
- **Dark-theme desktop UI** — PyQt6 with a central design system (`app/theme.py`), runs natively on Windows

---

## Two Ways to Use It

| | Desktop app | [Browser demo](https://pedrolongoria22.github.io/thought-capture/) |
|---|---|---|
| Speech engine | Vosk — 100% offline, private | Browser built-in (Chrome/Edge) |
| History | SQLite database on your machine | localStorage in your browser |
| Install | Python + one model download | None — click and talk |

The desktop app is the real tool; the browser demo exists so you can feel it without installing anything.

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| UI | PyQt6 (desktop) · HTML/CSS/JS (web demo) |
| Speech Recognition | Vosk offline neural model (desktop) · Web Speech API (demo) |
| Audio Capture | sounddevice |
| Storage | SQLite (desktop) · localStorage (demo) |
| Audio Processing | NumPy |

---

## Project Structure

```
thought-capture/
├── main.py               # Entry point
├── requirements.txt      # Dependencies
├── Launch.bat            # Windows launcher
├── models/               # Place Vosk model folder here (see setup)
├── docs/
│   ├── index.html        # Live browser demo (GitHub Pages)
│   └── demo.gif          # Demo recording shown above
└── app/
    ├── config.py         # Audio settings, model path, DB path
    ├── database.py       # SQLite init, insert, and fetch
    ├── recorder.py       # Microphone capture via sounddevice
    ├── transcriber.py    # Vosk inference wrapper
    ├── theme.py          # Design system: palette + QSS styles
    └── main_window.py    # PyQt6 UI and application logic
```

---

## Setup

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Download a Vosk model

Get the English model from [https://alphacephei.com/vosk/models](https://alphacephei.com/vosk/models)
Recommended: `vosk-model-small-en-us-0.15` (40MB, fast)

Unzip it into a `models/` folder inside the project:

```
thought-capture/
└── models/
    └── vosk-model-small-en-us-0.15/
```

### 3. Run the app

```bash
python main.py
```

Or double-click `Launch.bat` on Windows.

---

## Why I Built This

I'm a hospitality executive who thinks in spoken sentences — not typed ones. I wanted a fast, private way to capture operational thoughts, ideas, and notes without reaching for a phone or dealing with cloud services. This app does exactly that.

It also gave me a hands-on way to learn Python application development, threading, and working with AI/ML inference models in a real project — the kind of AI fluency I believe hospitality leadership needs and mostly doesn't have yet.

---

*Part of an ongoing effort to bring genuine technical fluency into hospitality leadership.*
