from __future__ import annotations

from pathlib import Path

from .ffmpeg_utils import run_ffmpeg


def extract_frames(video_path: Path, frames_dir: Path, *, interval_seconds: int) -> list[Path]:
    frames_dir.mkdir(parents=True, exist_ok=True)
    run_ffmpeg(
        [
            "-y",
            "-i",
            str(video_path),
            "-vf",
            f"fps=1/{interval_seconds},scale='min(1280,iw)':-2",
            "-q:v",
            "3",
            str(frames_dir / "frame_%05d.jpg"),
        ]
    )
    return sorted(frames_dir.glob("frame_*.jpg"))
