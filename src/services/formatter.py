"""
字幕格式化服務

提供 SRT/ASS 格式輸出功能。
參考：research.md §4 字幕格式實作
"""

from __future__ import annotations

from pathlib import Path

from src.lib.errors import FileAccessError
from src.models.subtitle import SubtitleFormat, SubtitleTrack


def format_srt(track: SubtitleTrack) -> str:
    """
    格式化為 SRT 格式

    Args:
        track: 字幕軌道

    Returns:
        SRT 格式字串
    """
    return track.to_srt()


def format_ass(track: SubtitleTrack) -> str:
    """
    格式化為 ASS 格式

    Args:
        track: 字幕軌道

    Returns:
        ASS 格式字串
    """
    return track.to_ass()


def save_subtitle(
    track: SubtitleTrack,
    path: Path,
    subtitle_format: SubtitleFormat | None = None,
) -> Path:
    """
    儲存字幕到檔案

    Args:
        track: 字幕軌道
        path: 輸出檔案路徑
        subtitle_format: 字幕格式（如果為 None，根據副檔名決定）

    Returns:
        輸出檔案路徑

    Raises:
        FileAccessError: 輸出目錄不存在或無寫入權限時
    """
    import os

    # 確保輸出目錄存在
    output_dir = path.parent
    if not output_dir.exists():
        raise FileAccessError(f"輸出目錄不存在: {output_dir}")
    if not os.access(output_dir, os.W_OK):
        raise FileAccessError(f"輸出目錄無寫入權限: {output_dir}")

    # 決定格式
    if subtitle_format is None:
        ext = path.suffix.lower()
        if ext == ".ass":
            subtitle_format = SubtitleFormat.ASS
        else:
            subtitle_format = SubtitleFormat.SRT

    # 格式化內容
    if subtitle_format == SubtitleFormat.ASS:
        content = format_ass(track)
    else:
        content = format_srt(track)

    # 寫入檔案
    path.write_text(content, encoding="utf-8")
    return path
