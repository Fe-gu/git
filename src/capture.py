from __future__ import annotations

from pathlib import Path
from typing import Optional

from .config import CaptureRegion
from .ffmpeg_utils import run_ffmpeg


def capture_screen_region(
    output_path: Path,
    *,
    region: CaptureRegion,
    duration_seconds: int,
    audio_device: Optional[str],
) -> Path:
    output_path.parent.mkdir(parents=True, exist_ok=True)

    args = [
        "-y",
        "-f",
        "gdigrab",
        "-framerate",
        "15",
        "-offset_x",
        str(region.x),
        "-offset_y",
        str(region.y),
        "-video_size",
        f"{region.width}x{region.height}",
        "-i",
        "desktop",
    ]

    if audio_device:
        args.extend(["-f", "dshow", "-i", f"audio={audio_device}"])

    args.extend(
        [
            "-t",
            str(duration_seconds),
            "-c:v",
            "libx264",
            "-preset",
            "veryfast",
            "-pix_fmt",
            "yuv420p",
        ]
    )

    if audio_device:
        args.extend(["-c:a", "aac", "-shortest"])
    else:
        args.extend(["-an"])

    args.append(str(output_path))
    run_ffmpeg(args)
    return output_path
