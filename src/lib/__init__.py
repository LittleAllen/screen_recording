"""
基礎設施層模組

包含外部工具包裝器：
- errors: 自定義例外與退出碼
- ffmpeg: FFmpeg 命令包裝器
- whisper: Whisper 模型包裝器
"""

from src.lib.errors import (
    ExitCode,
    FFmpegError,
    FileAccessError,
    RecordAIError,
    RecordingError,
    SubtitleError,
    ValidationError,
    WhisperError,
)
from src.lib.ffmpeg import (
    extract_audio,
    merge_hard_subtitle,
    merge_soft_subtitle,
    record_screen,
)
from src.lib.whisper import (
    DEFAULT_MODEL,
    SUPPORTED_MODELS,
    Segment,
    load_model,
    transcribe,
)

__all__ = [
    # errors
    "ExitCode",
    "RecordAIError",
    "RecordingError",
    "FFmpegError",
    "WhisperError",
    "SubtitleError",
    "FileAccessError",
    "ValidationError",
    # ffmpeg
    "record_screen",
    "extract_audio",
    "merge_soft_subtitle",
    "merge_hard_subtitle",
    # whisper
    "load_model",
    "transcribe",
    "Segment",
    "SUPPORTED_MODELS",
    "DEFAULT_MODEL",
]
