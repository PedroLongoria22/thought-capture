# Thought Capture — Speech-to-Text Desktop App

**Author:** Pedro Longoria  
**Built with:** Python · PyQt6 · Vosk · sounddevice · SQLite

---

## What It Does

Thought Capture is a lightweight desktop application that listens to your voice, transcribes it in real time using an offline AI speech model, and saves every entry to a local history database — no internet required, no subscription, no cloud.

Built for operators who think faster than they type.

---

## Features

- **One-click recording** — press to start, press to stop, transcription appears instantly
- **Fully offline** — powered by the Vosk speech recognition engine, all processing happens on your machine
- **Persistent history** — every transcription is saved to a local SQLite database and displayed in a scrollable history panel
- **Click to review** — click any past entry to bring it back into the main view
- **Threaded architecture** — UI stays responsive while audio is being processed in the background
- **Clean desktop UI** — built with PyQt6, runs natively on Windows

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| UI | PyQt6 |
| Speech Recognition | Vosk (offline neural model) |
| Audio Capture | sounddevice |
| Storage | SQLite via Python's built-in `sqlite3` |
| Audio Processing | NumPy |

---

## Project Structure

```
speech-to-text-app/
├── main.py               # Entry point
├── requirements.txt      # Dependencies
├── Launch.bat            # Windows launcher
├── models/               # Place Vosk model folder here (see setup)
└── app/
    ├── config.py         # Audio settings, model path, DB path
    ├── database.py       # SQLite init, insert, and fetch
    ├── recorder.py       # Microphone capture via sounddevice
    ├── transcriber.py    # Vosk inference wrapper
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
speech-to-text-app/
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

It also gave me a hands-on way to learn Python application development, threading, and working with AI/ML inference models in a real project.

---

*Part of an ongoing effort to bring genuine technical fluency into hospitality leadership.*
