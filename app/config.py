from pathlib import Path

# Audio
SAMPLE_RATE = 16000
CHANNELS = 1
DTYPE = "int16"

# Storage
DB_PATH = Path.home() / ".thoughtcapture" / "entries.db"

# Vosk models — place unzipped model folders inside the models/ directory
MODEL_DIR = Path(__file__).parent.parent / "models"

# The first subdirectory found inside MODEL_DIR is used as the active model.
def active_model_path() -> Path | None:
    if not MODEL_DIR.exists():
        return None
    subdirs = [p for p in MODEL_DIR.iterdir() if p.is_dir()]
    return subdirs[0] if subdirs else None
