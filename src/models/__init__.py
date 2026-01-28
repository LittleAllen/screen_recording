"""
資料模型模組

包含所有資料結構定義：
- RecordingConfig, Recording: 錄製配置與結果
- SubtitleEvent, SubtitleTrack: 字幕事件與軌道
- StepsFile, StepEvent: Flow-based 步驟檔案
- ProcessingJob: 後處理任務
"""

from src.models.recording import Recording, RecordingConfig, RecordingState
from src.models.subtitle import (
    MergeMode,
    SubtitleEvent,
    SubtitleFormat,
    SubtitleMode,
    SubtitleTrack,
)
from src.models.steps import StepEvent, StepsFile
from src.models.processing import ProcessingJob

__all__ = [
    "RecordingConfig",
    "Recording",
    "RecordingState",
    "SubtitleEvent",
    "SubtitleTrack",
    "SubtitleFormat",
    "SubtitleMode",
    "MergeMode",
    "StepsFile",
    "StepEvent",
    "ProcessingJob",
]
