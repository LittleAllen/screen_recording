"""
應用程式執行時狀態

參考：data-model.md §2 AppState
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from pathlib import Path

from src.models.recording import RecordingConfig
from src.models.subtitle import MergeMode, SubtitleMode


class AppMode(Enum):
    """應用程式模式"""

    IDLE = "idle"
    RECORDING = "recording"
    PROCESSING = "processing"


@dataclass
class RecordingSession:
    """進行中的錄製會話"""

    config: RecordingConfig
    start_time: datetime
    elapsed_seconds: float = 0.0

    @property
    def elapsed_formatted(self) -> str:
        """格式化已錄製時間 (MM:SS)"""
        mins = int(self.elapsed_seconds // 60)
        secs = int(self.elapsed_seconds % 60)
        return f"{mins:02d}:{secs:02d}"


@dataclass
class SubtitleJob:
    """字幕生成工作"""

    video_path: Path
    mode: SubtitleMode
    progress: float = 0.0
    status: str = ""
    output_path: Path | None = None


@dataclass
class ExportJob:
    """匯出工作"""

    video_path: Path
    subtitle_path: Path
    merge_mode: MergeMode
    progress: float = 0.0
    status: str = ""
    output_path: Path | None = None


@dataclass
class AppState:
    """應用程式執行時狀態（記憶體中，不持久化）"""

    mode: AppMode = AppMode.IDLE
    recording_session: RecordingSession | None = None
    subtitle_job: SubtitleJob | None = None
    export_job: ExportJob | None = None
    last_error: str | None = None
