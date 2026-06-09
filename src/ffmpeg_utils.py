from __future__ import annotations

import shutil
import subprocess
import time
from pathlib import Path
from typing import Optional


class FFmpegError(RuntimeError):
    pass


def find_ffmpeg() -> Optional[str]:
    bundled = Path("D:/ffmpeg/bin/ffmpeg.exe")
    if bundled.exists():
        return str(bundled)
    return shutil.which("ffmpeg")


def require_ffmpeg() -> str:
    ffmpeg = find_ffmpeg()
    if not ffmpeg:
        raise FFmpegError(
            "FFmpeg was not found. Put ffmpeg in PATH or install it at D:/ffmpeg/bin/ffmpeg.exe."
        )
    return ffmpeg


def run_ffmpeg(args: list[str]) -> None:
    command = [require_ffmpeg(), "-hide_banner", *args]
    result = subprocess.run(command, text=True, encoding="utf-8", errors="replace", capture_output=True)
    if result.returncode != 0:
        raise FFmpegError(result.stderr.strip() or result.stdout.strip())


def list_windows_audio_devices() -> str:
    ffmpeg = require_ffmpeg()
    result = subprocess.run(
        [ffmpeg, "-hide_banner", "-list_devices", "true", "-f", "dshow", "-i", "dummy"],
        text=True,
        encoding="utf-8",
        errors="replace",
        capture_output=True,
    )
    stdout = result.stdout.strip() if result.stdout else ""
    stderr = result.stderr.strip() if result.stderr else ""
    return "\n".join(part for part in [stdout, stderr] if part)


def safe_unlink(path: Path) -> None:
    try:
        path.unlink(missing_ok=True)
    except OSError:
        pass


def safe_rmtree(path: Path) -> None:
    for _ in range(3):
        try:
            shutil.rmtree(path)
            return
        except FileNotFoundError:
            return
        except OSError:
            time.sleep(0.2)
