"""
字幕合併服務

將字幕合併到影片中。
參考：research.md §5 字幕合併策略
"""

from __future__ import annotations

from pathlib import Path

from src.lib.errors import FileAccessError
from src.lib.ffmpeg import merge_hard_subtitle, merge_soft_subtitle
from src.models.processing import ProcessingJob
from src.models.subtitle import MergeMode


def merge_subtitles(job: ProcessingJob) -> Path:
    """
    合併字幕到影片

    Args:
        job: 處理任務配置

    Returns:
        輸出影片路徑

    Raises:
        FileAccessError: 輸入檔案不存在時
        FFmpegError: FFmpeg 執行失敗時
    """
    if not job.video_path.exists():
        raise FileAccessError(f"影片檔案不存在: {job.video_path}")
    if not job.subtitle_path.exists():
        raise FileAccessError(f"字幕檔案不存在: {job.subtitle_path}")

    if job.merge_mode == MergeMode.HARD:
        return merge_hard_subtitle(
            video=job.video_path,
            subtitle=job.subtitle_path,
            output=job.output_path,
        )
    else:
        return merge_soft_subtitle(
            video=job.video_path,
            subtitle=job.subtitle_path,
            output=job.output_path,
        )
