from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Optional

import os


ROOT_DIR = Path(__file__).resolve().parent.parent
OUTPUTS_DIR = ROOT_DIR / "outputs"
TEMP_DIR = ROOT_DIR / "temp"


@dataclass(frozen=True)
class CaptureRegion:
    x: int = 0
    y: int = 0
    width: int = 720
    height: int = 1280


@dataclass(frozen=True)
class RunConfig:
    source_url: Optional[str] = None
    duration_seconds: int = 60
    frame_interval_seconds: int = 2
    region: CaptureRegion = CaptureRegion()
    audio_device: Optional[str] = None
    keep_raw: bool = False
    skip_capture: bool = False
    skip_ocr: bool = False
    input_video: Optional[Path] = None


def load_environment() -> None:
    env_path = ROOT_DIR / ".env"
    if not env_path.exists():
        env_path = ROOT_DIR / "api.env"
    if not env_path.exists():
        return

    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if key and key not in os.environ:
            os.environ[key] = value


def ensure_dirs() -> None:
    OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)
    TEMP_DIR.mkdir(parents=True, exist_ok=True)
