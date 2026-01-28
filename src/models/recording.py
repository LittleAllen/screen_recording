"""
錄製相關資料模型

參考：data-model.md §1-2 RecordingConfig, Recording
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from pathlib import Path

from src.lib.errors import ValidationError


class RecordingState(Enum):
    """錄製狀態"""

    NOT_STARTED = "not_started"
    RECORDING = "recording"
    COMPLETED = "completed"
    FAILED = "failed"


@dataclass
class RecordingConfig:
    """
    錄製配置參數

    Attributes:
        display: X11 顯示器標識符（預設 :0.0）
        fps: 幀率（1-60，預設 24）
        width: 寬度像素（320-3840，預設 1280）
        height: 高度像素（240-2160，預設 720）
        audio_enabled: 是否錄製音訊（預設 False）
        max_duration: 最大錄製時間秒數（1-1800，預設 1800）
        output_path: 輸出檔案路徑（必須以 .mp4 結尾）
    """

    output_path: Path
    display: str = ":0.0"
    fps: int = 24
    width: int = 1280
    height: int = 720
    audio_enabled: bool = False
    max_duration: int = 1800

    def __post_init__(self) -> None:
        """驗證配置參數"""
        self._validate()

    def _validate(self) -> None:
        """
        驗證所有配置參數

        Raises:
            ValidationError: 參數驗證失敗時
        """
        errors: list[str] = []

        # 驗證 fps
        if not (1 <= self.fps <= 60):
            errors.append(f"fps 必須在 1-60 之間，目前值: {self.fps}")

        # 驗證 width
        if not (320 <= self.width <= 3840):
            errors.append(f"width 必須在 320-3840 之間，目前值: {self.width}")

        # 驗證 height
        if not (240 <= self.height <= 2160):
            errors.append(f"height 必須在 240-2160 之間，目前值: {self.height}")

        # 驗證 max_duration
        if not (1 <= self.max_duration <= 1800):
            errors.append(f"max_duration 必須在 1-1800 之間，目前值: {self.max_duration}")

        # 驗證 output_path
        if not str(self.output_path).endswith(".mp4"):
            errors.append(f"output_path 必須以 .mp4 結尾: {self.output_path}")

        # 確保 output_path 是 Path 物件
        if not isinstance(self.output_path, Path):
            self.output_path = Path(self.output_path)

        if errors:
            raise ValidationError("錄製配置驗證失敗:\n" + "\n".join(f"  - {e}" for e in errors))

    @property
    def resolution(self) -> str:
        """取得解析度字串（如 '1280x720'）"""
        return f"{self.width}x{self.height}"


@dataclass
class Recording:
    """
    錄製結果

    Attributes:
        video_path: MP4 影片檔案路徑
        duration: 實際錄製時長（秒）
        config: 使用的錄製配置
        created_at: 錄製完成時間
        audio_path: 提取的音訊檔案路徑（供 STT 使用）
        state: 錄製狀態
    """

    video_path: Path
    duration: float
    config: RecordingConfig
    created_at: datetime = field(default_factory=datetime.now)
    audio_path: Path | None = None
    state: RecordingState = RecordingState.COMPLETED

    def __post_init__(self) -> None:
        """確保路徑為 Path 物件"""
        if not isinstance(self.video_path, Path):
            self.video_path = Path(self.video_path)
        if self.audio_path is not None and not isinstance(self.audio_path, Path):
            self.audio_path = Path(self.audio_path)
