from __future__ import annotations

import argparse
from datetime import datetime
from pathlib import Path

from .capture import capture_screen_region
from .config import CaptureRegion, OUTPUTS_DIR, TEMP_DIR, RunConfig, ensure_dirs, load_environment
from .extract_audio import extract_audio
from .extract_frames import extract_frames
from .ffmpeg_utils import FFmpegError, list_windows_audio_devices, safe_rmtree, safe_unlink
from .ocr_frames import run_ocr
from .summarize import SummaryInput, generate_summary, write_markdown
from .transcribe import transcribe_audio


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Local playback-based Douyin short video summary prototype.")
    subparsers = parser.add_subparsers(dest="command")

    subparsers.add_parser("list-audio-devices", help="List Windows DirectShow audio devices visible to FFmpeg.")

    run_parser = subparsers.add_parser("run", help="Capture, transcribe, OCR, and summarize one playback session.")
    run_parser.add_argument("--url", dest="source_url", help="Optional source URL saved into the summary.")
    run_parser.add_argument("--duration", type=int, default=60, help="Capture duration in seconds. Default: 60.")
    run_parser.add_argument("--x", type=int, default=0, help="Capture region left offset. Default: 0.")
    run_parser.add_argument("--y", type=int, default=0, help="Capture region top offset. Default: 0.")
    run_parser.add_argument("--width", type=int, default=720, help="Capture region width. Default: 720.")
    run_parser.add_argument("--height", type=int, default=1280, help="Capture region height. Default: 1280.")
    run_parser.add_argument("--audio-device", help='FFmpeg dshow audio device, for example "Stereo Mix".')
    run_parser.add_argument("--frame-interval", type=int, default=2, help="Extract one frame every N seconds. Default: 2.")
    run_parser.add_argument("--keep-raw", action="store_true", help="Keep temporary video, audio, and frame files.")
    run_parser.add_argument("--skip-ocr", action="store_true", help="Skip PaddleOCR and summarize transcript only.")
    run_parser.add_argument("--input-video", type=Path, help="Use an existing local video file instead of recording.")

    return parser


def make_run_config(args: argparse.Namespace) -> RunConfig:
    if args.duration <= 0:
        raise SystemExit("--duration must be greater than 0.")
    if args.frame_interval <= 0:
        raise SystemExit("--frame-interval must be greater than 0.")
    if args.x < 0 or args.y < 0:
        raise SystemExit("--x and --y must be 0 or greater.")
    if args.width <= 0 or args.height <= 0:
        raise SystemExit("--width and --height must be greater than 0.")

    return RunConfig(
        source_url=args.source_url,
        duration_seconds=args.duration,
        frame_interval_seconds=args.frame_interval,
        region=CaptureRegion(x=args.x, y=args.y, width=args.width, height=args.height),
        audio_device=args.audio_device,
        keep_raw=args.keep_raw,
        skip_ocr=args.skip_ocr,
        skip_capture=args.input_video is not None,
        input_video=args.input_video,
    )


def run_pipeline(config: RunConfig) -> Path:
    ensure_dirs()
    run_id = datetime.now().strftime("%Y%m%d_%H%M%S")
    session_temp = TEMP_DIR / run_id
    session_temp.mkdir(parents=True, exist_ok=True)

    video_path = config.input_video or (session_temp / "capture.mp4")
    audio_path = session_temp / "audio.wav"
    frames_dir = session_temp / "frames"
    output_path = OUTPUTS_DIR / f"summary_{run_id}.md"

    try:
        if config.input_video is None:
            print("Starting screen capture. Play the video now...")
            capture_screen_region(
                video_path,
                region=config.region,
                duration_seconds=config.duration_seconds,
                audio_device=config.audio_device,
            )
        else:
            print(f"Using existing video: {video_path}")

        transcript = ""
        if config.input_video is not None or config.audio_device:
            print("Extracting audio...")
            try:
                extract_audio(video_path, audio_path)
                print("Transcribing audio...")
                transcript = transcribe_audio(audio_path)
            except FFmpegError as exc:
                transcript = f"Audio extraction failed or no audio stream was found: {exc}"
        else:
            transcript = "No audio device was provided, so audio transcription was skipped."

        print("Extracting frames...")
        frames = extract_frames(video_path, frames_dir, interval_seconds=config.frame_interval_seconds)

        if config.skip_ocr:
            print("Skipping OCR...")
            ocr_observations = []
        else:
            print(f"Running OCR on {len(frames)} frames...")
            try:
                ocr_observations = run_ocr(frames, interval_seconds=config.frame_interval_seconds)
            except RuntimeError as exc:
                print(f"OCR skipped: {exc}")
                ocr_observations = []

        print("Generating summary...")
        markdown = generate_summary(
            SummaryInput(
                source_url=config.source_url,
                transcript=transcript,
                ocr_observations=ocr_observations,
            )
        )
        write_markdown(output_path, markdown)
        print(f"Summary written to: {output_path}")
        return output_path
    finally:
        if not config.keep_raw:
            if config.input_video is None:
                safe_unlink(video_path)
            safe_unlink(audio_path)
            safe_rmtree(frames_dir)
            try:
                session_temp.rmdir()
            except OSError:
                pass


def main() -> None:
    load_environment()
    parser = build_parser()
    args = parser.parse_args()

    if args.command == "list-audio-devices":
        print(list_windows_audio_devices())
        return

    if args.command == "run":
        run_pipeline(make_run_config(args))
        return

    parser.print_help()


if __name__ == "__main__":
    main()
