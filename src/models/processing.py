"""
處理任務資料模型

參考：data-model.md §6 ProcessingJob
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from src.models.subtitle import MergeMode


@dataclass
class ProcessingJob:
    """
    後處理任務配置

    Attributes:
        video_path: 輸入影片路徑
        subtitle_path: 輸入字幕路徑
        output_path: 輸出影片路徑
        merge_mode: 合併模式 (SOFT/HARD)
    """

    video_path: Path
    subtitle_path: Path
    output_path: Path
    merge_mode: MergeMode

    def __post_init__(self) -> None:
        """確保路徑為 Path 物件"""
        if not isinstance(self.video_path, Path):
            self.video_path = Path(self.video_path)
        if not isinstance(self.subtitle_path, Path):
            self.subtitle_path = Path(self.subtitle_path)
        if not isinstance(self.output_path, Path):
            self.output_path = Path(self.output_path)
