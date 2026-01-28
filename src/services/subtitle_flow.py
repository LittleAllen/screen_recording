"""
Flow-based 字幕生成服務

從 steps file 生成確定性字幕。
參考：data-model.md Data Flow - Flow-Based Subtitle Generation
"""

from __future__ import annotations

from pathlib import Path

from src.lib.errors import SubtitleError
from src.models.steps import StepsFile
from src.models.subtitle import SubtitleEvent, SubtitleFormat, SubtitleTrack


def generate_from_steps(
    steps_file: StepsFile,
    subtitle_format: SubtitleFormat = SubtitleFormat.SRT,
) -> SubtitleTrack:
    """
    從 steps file 生成字幕軌道

    Args:
        steps_file: Steps file 資料
        subtitle_format: 輸出字幕格式

    Returns:
        生成的字幕軌道

    Raises:
        SubtitleError: 字幕生成失敗時
    """
    if not steps_file.events:
        raise SubtitleError("Steps file 沒有任何事件")

    events: list[SubtitleEvent] = []

    for i, step in enumerate(steps_file.events, start=1):
        event = SubtitleEvent(
            index=i,
            start=step.start,
            end=step.end,
            text=step.text,
        )
        events.append(event)

    track = SubtitleTrack(
        events=events,
        format=subtitle_format,
    )

    return track


def generate_from_steps_file(
    steps_path: Path,
    subtitle_format: SubtitleFormat = SubtitleFormat.SRT,
) -> SubtitleTrack:
    """
    從 steps file 路徑生成字幕軌道（便利函式）

    Args:
        steps_path: Steps file 路徑
        subtitle_format: 輸出字幕格式

    Returns:
        生成的字幕軌道

    Raises:
        FileAccessError: 檔案不存在時
        ValidationError: JSON 格式或內容驗證失敗時
        SubtitleError: 字幕生成失敗時
    """
    steps_file = StepsFile.from_json(steps_path)
    return generate_from_steps(steps_file, subtitle_format)
