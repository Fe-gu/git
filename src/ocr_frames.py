from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class OcrObservation:
    frame: str
    timestamp_seconds: int
    text: str


def _flatten_paddle_result(result: object) -> str:
    texts: list[str] = []
    if not result:
        return ""

    pages = result if isinstance(result, list) else [result]
    for page in pages:
        if not page:
            continue
        for line in page:
            try:
                text = line[1][0]
            except (TypeError, IndexError):
                continue
            if isinstance(text, str) and text.strip():
                texts.append(text.strip())

    seen: set[str] = set()
    deduped: list[str] = []
    for text in texts:
        if text not in seen:
            seen.add(text)
            deduped.append(text)
    return "\n".join(deduped)


def run_ocr(frames: list[Path], *, interval_seconds: int, lang: str = "ch") -> list[OcrObservation]:
    try:
        from paddleocr import PaddleOCR
    except ImportError as exc:
        raise RuntimeError("PaddleOCR is not installed. Run: pip install -r requirements.txt") from exc

    ocr = PaddleOCR(use_angle_cls=True, lang=lang, show_log=False)
    observations: list[OcrObservation] = []

    for index, frame in enumerate(frames):
        result = ocr.ocr(str(frame), cls=True)
        text = _flatten_paddle_result(result)
        if text:
            observations.append(
                OcrObservation(
                    frame=frame.name,
                    timestamp_seconds=index * interval_seconds,
                    text=text,
                )
            )

    return observations
