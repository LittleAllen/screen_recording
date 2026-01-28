"""
自定義例外與退出碼定義

參考：research.md §6 錯誤處理與退出碼
"""

from enum import IntEnum


class ExitCode(IntEnum):
    """CLI 退出碼定義"""

    SUCCESS = 0  # 成功
    GENERAL_ERROR = 1  # 一般錯誤
    CLI_ERROR = 2  # CLI 參數錯誤
    FILE_ERROR = 3  # 檔案不存在或無法存取
    FFMPEG_ERROR = 4  # FFmpeg 執行失敗
    WHISPER_ERROR = 5  # Whisper 處理失敗（僅 speech 模式）
    SUBTITLE_ERROR = 6  # 字幕解析/生成失敗
    USER_INTERRUPT = 130  # 使用者中斷（SIGINT）


class RecordAIError(Exception):
    """record-ai 基礎例外類別"""

    exit_code: ExitCode = ExitCode.GENERAL_ERROR

    def __init__(self, message: str, exit_code: ExitCode | None = None):
        super().__init__(message)
        if exit_code is not None:
            self.exit_code = exit_code


class RecordingError(RecordAIError):
    """錄製相關錯誤"""

    exit_code = ExitCode.FFMPEG_ERROR


class FFmpegError(RecordAIError):
    """FFmpeg 執行錯誤"""

    exit_code = ExitCode.FFMPEG_ERROR


class WhisperError(RecordAIError):
    """Whisper 處理錯誤"""

    exit_code = ExitCode.WHISPER_ERROR


class SubtitleError(RecordAIError):
    """字幕處理錯誤"""

    exit_code = ExitCode.SUBTITLE_ERROR


class FileAccessError(RecordAIError):
    """檔案存取錯誤"""

    exit_code = ExitCode.FILE_ERROR


class ValidationError(RecordAIError):
    """參數驗證錯誤"""

    exit_code = ExitCode.CLI_ERROR
