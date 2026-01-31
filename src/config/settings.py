"""
設定管理

提供應用程式設定的資料模型與持久化管理。
參考：data-model.md §1 AppSettings
      contracts/gui-contract.md §1 SettingsManager
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from pathlib import Path

from src.lib.errors import RecordAIError


class SettingsError(RecordAIError):
    """設定相關錯誤"""


@dataclass
class RecordingSettings:
    """錄製相關設定"""

    screen: str = ":0.0"
    fps: int = 24
    resolution: str = "1280x720"
    audio_enabled: bool = False
    output_folder: str = "~/Videos"
    max_duration: int = 1800


@dataclass
class SubtitleSettings:
    """字幕相關設定"""

    default_mode: str = "speech"
    whisper_model: str = "small"
    output_format: str = "srt"
    language: str = "auto"


@dataclass
class UISettings:
    """介面相關設定"""

    minimize_to_tray: bool = True
    show_preview: bool = True
    confirm_on_close: bool = True
    window_geometry: str | None = None


@dataclass
class AppSettings:
    """
    應用程式設定

    儲存於: {app_dir}/config/settings.json
    """

    recording: RecordingSettings = field(default_factory=RecordingSettings)
    subtitle: SubtitleSettings = field(default_factory=SubtitleSettings)
    ui: UISettings = field(default_factory=UISettings)
    version: str = "1.0"


class SettingsManager:
    """
    設定管理器

    負責設定的載入、儲存與重設。
    """

    SETTINGS_FILENAME = "settings.json"

    def __init__(self, config_dir: Path) -> None:
        self._config_dir = config_dir
        self._settings_path = config_dir / self.SETTINGS_FILENAME

    @property
    def config_dir(self) -> Path:
        return self._config_dir

    def load(self) -> AppSettings:
        """
        載入設定

        Returns:
            當前設定（若檔案不存在則回傳預設值）

        Raises:
            SettingsError: 檔案格式錯誤且無法修復
        """
        if not self._settings_path.exists():
            return AppSettings()

        try:
            text = self._settings_path.read_text(encoding="utf-8")
            data = json.loads(text)
        except (json.JSONDecodeError, OSError) as e:
            raise SettingsError(f"設定檔讀取失敗: {e}")

        return self._from_dict(data)

    def save(self, settings: AppSettings) -> None:
        """
        儲存設定

        Args:
            settings: 要儲存的設定

        Raises:
            SettingsError: 寫入失敗
        """
        self._config_dir.mkdir(parents=True, exist_ok=True)

        data = asdict(settings)
        try:
            text = json.dumps(data, ensure_ascii=False, indent=2)
            self._settings_path.write_text(text, encoding="utf-8")
        except OSError as e:
            raise SettingsError(f"設定檔寫入失敗: {e}")

    def reset(self) -> AppSettings:
        """
        重設為預設值

        Returns:
            預設設定
        """
        settings = AppSettings()
        self.save(settings)
        return settings

    @staticmethod
    def _from_dict(data: dict) -> AppSettings:
        """從字典建立 AppSettings"""
        recording_data = data.get("recording", {})
        subtitle_data = data.get("subtitle", {})
        ui_data = data.get("ui", {})

        return AppSettings(
            recording=RecordingSettings(**{
                k: v for k, v in recording_data.items()
                if k in RecordingSettings.__dataclass_fields__
            }),
            subtitle=SubtitleSettings(**{
                k: v for k, v in subtitle_data.items()
                if k in SubtitleSettings.__dataclass_fields__
            }),
            ui=UISettings(**{
                k: v for k, v in ui_data.items()
                if k in UISettings.__dataclass_fields__
            }),
            version=data.get("version", "1.0"),
        )
