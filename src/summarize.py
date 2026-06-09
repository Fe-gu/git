from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

from .ocr_frames import OcrObservation


@dataclass(frozen=True)
class SummaryInput:
    source_url: Optional[str]
    transcript: str
    ocr_observations: list[OcrObservation]


def build_observation_document(summary_input: SummaryInput) -> str:
    source_line = summary_input.source_url or "not provided"
    ocr_lines = []
    for item in summary_input.ocr_observations:
        ocr_lines.append(f"[{item.timestamp_seconds:>4}s] {item.text}")

    return "\n\n".join(
        [
            f"Source URL: {source_line}",
            "Transcript:\n" + (summary_input.transcript.strip() or "(empty)"),
            "OCR observations:\n" + ("\n\n".join(ocr_lines) if ocr_lines else "(empty)"),
        ]
    )


def fallback_markdown(summary_input: SummaryInput) -> str:
    observation_doc = build_observation_document(summary_input)
    return f"""# 短视频总结

## 状态

未配置 `OPENAI_API_KEY`，因此没有调用 AI 生成最终总结。下面保留本次捕获得到的转写和 OCR 证据，配置 API Key 后可重新运行生成完整总结。

## 原始观察

```text
{observation_doc}
```
"""


def generate_summary(summary_input: SummaryInput) -> str:
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        return fallback_markdown(summary_input)

    try:
        from openai import OpenAI
    except ImportError:
        return fallback_markdown(summary_input)

    client = OpenAI(api_key=api_key)
    model = os.getenv("OPENAI_SUMMARY_MODEL", "gpt-4o-mini")
    observation_doc = build_observation_document(summary_input)

    prompt = f"""你是一个合规的短视频观看总结助手。用户已经手动播放视频，并授权本地工具捕获播放过程。

请只基于下面的转写和 OCR 观察生成 Markdown，总结时不要声称你下载了、抓取了或绕过了平台。

输出结构必须包含：
- 一句话总结
- 主要要点
- 时间线
- 画面/字幕证据
- 可行动结论
- 可能遗漏或不确定信息

观察材料：
{observation_doc}
"""

    try:
        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": "你擅长把短视频播放观察材料整理成清晰、谨慎的中文 Markdown 笔记。"},
                {"role": "user", "content": prompt},
            ],
            temperature=0.2,
        )
        content = response.choices[0].message.content
        return (content or "").strip()
    except Exception as exc:
        observation_doc = build_observation_document(summary_input)
        return f"""# 短视频总结

## 状态

AI 总结失败：`{type(exc).__name__}: {exc}`

## 原始观察

```text
{observation_doc}
```
"""


def write_markdown(output_path: Path, markdown: str) -> Path:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(markdown.strip() + "\n", encoding="utf-8")
    return output_path
