# Data Model: GUI Portable App for AI Screen Recorder

**Date**: 2026-01-30
**Feature**: 001-gui-portable-app

## Overview

此文件定義 GUI 功能所需的資料模型。大部分錄製與字幕相關模型已在 `src/models/` 中實作，本功能主要新增 **設定管理** 和 **GUI 狀態** 相關模型。

## Existing Models (Reused)

以下模型已存在於 `src/models/`，GUI 將直接重用：

| 模型 | 檔案 | 用途 |
|------|------|------|
| `RecordingConfig` | recording.py | 錄製參數配置 |
| `Recording` | recording.py | 錄製結果 |
| `RecordingState` | recording.py | 錄製狀態枚舉 |
| `SubtitleEvent` | subtitle.py | 單一字幕項目 |
| `SubtitleTrack` | subtitle.py | 字幕軌道 |
| `SubtitleFormat` | subtitle.py | 字幕格式枚舉 |
| `SubtitleMode` | subtitle.py | 字幕生成模式枚舉 |
| `MergeMode` | subtitle.py | 合併模式枚舉 |

---

## New Models for GUI

### 1. AppSettings

**檔案**: `src/config/settings.py`

使用者設定，持久化儲存於 JSON 檔案。

```python
@dataclass
class AppSettings:
    """
    應用程式設定

    儲存於: {app_dir}/config/settings.json
    """

    # 錄製設定
    recording: RecordingSettings

    # 字幕設定
    subtitle: SubtitleSettings

    # 介面設定
    ui: UISettings

    # 設定檔版本（用於遷移）
    version: str = "1.0"


@dataclass
class RecordingSettings:
    """錄製相關設定"""

    screen: str = ":0.0"           # X11 顯示器
    fps: int = 24                   # 幀率
    resolution: str = "1280x720"    # 解析度
    audio_enabled: bool = False     # 是否錄音
    output_folder: str = "~/Videos" # 輸出資料夾
    max_duration: int = 1800        # 最大錄製秒數


@dataclass
class SubtitleSettings:
    """字幕相關設定"""

    default_mode: str = "speech"    # 預設模式 (flow/speech)
    whisper_model: str = "small"    # Whisper 模型
    output_format: str = "srt"      # 輸出格式 (srt/ass)
    language: str = "auto"          # 語言 (auto 或語言代碼)


@dataclass
class UISettings:
    """介面相關設定"""

    minimize_to_tray: bool = True   # 錄製時最小化到系統匣
    show_preview: bool = True       # 顯示螢幕預覽
    confirm_on_close: bool = True   # 關閉時確認
    window_geometry: str | None = None  # 視窗位置/大小
```

**驗證規則**:
- `fps`: 1-60
- `resolution`: 符合 `WIDTHxHEIGHT` 格式
- `max_duration`: 1-1800
- `output_folder`: 有效路徑

**生命週期**:
1. 應用程式啟動時載入
2. 設定變更時即時儲存
3. 應用程式關閉時儲存視窗狀態

---

### 2. AppState

**檔案**: `src/gui/state.py`

應用程式執行時狀態（記憶體中，不持久化）。

```python
@dataclass
class AppState:
    """
    應用程式執行時狀態

    使用 Qt 信號通知狀態變更
    """

    # 當前模式
    mode: AppMode = AppMode.IDLE

    # 錄製狀態
    recording_session: RecordingSession | None = None

    # 字幕處理狀態
    subtitle_job: SubtitleJob | None = None

    # 匯出狀態
    export_job: ExportJob | None = None

    # 最近的錯誤
    last_error: str | None = None


class AppMode(Enum):
    """應用程式模式"""

    IDLE = "idle"               # 閒置
    RECORDING = "recording"     # 錄製中
    PROCESSING = "processing"   # 處理中（字幕生成/匯出）


@dataclass
class RecordingSession:
    """進行中的錄製會話"""

    config: RecordingConfig         # 錄製配置
    start_time: datetime            # 開始時間
    elapsed_seconds: float = 0.0    # 已錄製秒數

    @property
    def elapsed_formatted(self) -> str:
        """格式化已錄製時間 (MM:SS)"""
        mins = int(self.elapsed_seconds // 60)
        secs = int(self.elapsed_seconds % 60)
        return f"{mins:02d}:{secs:02d}"


@dataclass
class SubtitleJob:
    """字幕生成工作"""

    video_path: Path                # 輸入影片
    mode: SubtitleMode              # 生成模式
    progress: float = 0.0           # 進度 (0.0-1.0)
    status: str = ""                # 狀態訊息
    output_path: Path | None = None # 輸出路徑


@dataclass
class ExportJob:
    """匯出工作"""

    video_path: Path                # 輸入影片
    subtitle_path: Path             # 輸入字幕
    merge_mode: MergeMode           # 合併模式
    progress: float = 0.0           # 進度 (0.0-1.0)
    status: str = ""                # 狀態訊息
    output_path: Path | None = None # 輸出路徑
```

---

### 3. ScreenInfo

**檔案**: `src/gui/widgets/screen_selector.py`

可用螢幕資訊（用於螢幕選擇下拉選單）。

```python
@dataclass
class ScreenInfo:
    """螢幕資訊"""

    display: str            # X11 顯示器標識符（如 :0.0）
    name: str               # 顯示名稱（如 "主螢幕"）
    width: int              # 寬度
    height: int             # 高度
    x: int                  # X 位置
    y: int                  # Y 位置
    is_primary: bool        # 是否為主螢幕

    @property
    def resolution(self) -> str:
        """解析度字串"""
        return f"{self.width}x{self.height}"

    @property
    def display_label(self) -> str:
        """顯示標籤（用於 UI）"""
        primary = " (主要)" if self.is_primary else ""
        return f"{self.name} - {self.resolution}{primary}"
```

---

## State Transitions

### Recording State Machine

```
          ┌─────────────────────────────────┐
          │                                 │
          ▼                                 │
    ┌──────────┐    start()    ┌───────────┤
    │   IDLE   │──────────────▶│ RECORDING │
    └──────────┘               └───────────┘
          ▲                          │
          │                          │ stop() / timeout / error
          │                          ▼
          │                    ┌───────────┐
          └────────────────────│ COMPLETED │
               reset()         │  / FAILED │
                               └───────────┘
```

### Subtitle Job State

```
                    create()
    ┌─────────┐ ─────────────▶ ┌────────────┐
    │  None   │                │ PROCESSING │
    └─────────┘                └────────────┘
         ▲                           │
         │                           │ complete() / error()
         │                           ▼
         │                     ┌───────────┐
         └─────────────────────│ COMPLETED │
               clear()         │  / FAILED │
                               └───────────┘
```

---

## Settings File Format

**路徑**: `{app_dir}/config/settings.json`

```json
{
  "version": "1.0",
  "recording": {
    "screen": ":0.0",
    "fps": 24,
    "resolution": "1280x720",
    "audio_enabled": false,
    "output_folder": "~/Videos",
    "max_duration": 1800
  },
  "subtitle": {
    "default_mode": "speech",
    "whisper_model": "small",
    "output_format": "srt",
    "language": "auto"
  },
  "ui": {
    "minimize_to_tray": true,
    "show_preview": true,
    "confirm_on_close": true,
    "window_geometry": null
  }
}
```

---

## Entity Relationships

```
AppSettings (persisted)
├── RecordingSettings
├── SubtitleSettings
└── UISettings

AppState (runtime)
├── AppMode (enum)
├── RecordingSession?
│   └── RecordingConfig (existing)
├── SubtitleJob?
│   └── SubtitleMode (existing)
└── ExportJob?
    └── MergeMode (existing)

ScreenInfo[] (runtime, queried from system)
```

---

## Validation Summary

| Model | Field | Rule |
|-------|-------|------|
| RecordingSettings | fps | 1-60 |
| RecordingSettings | resolution | `^\d+x\d+$` |
| RecordingSettings | max_duration | 1-1800 |
| RecordingSettings | output_folder | 有效可寫入路徑 |
| SubtitleSettings | default_mode | flow \| speech |
| SubtitleSettings | whisper_model | tiny \| base \| small \| medium |
| SubtitleSettings | output_format | srt \| ass |
| RecordingSession | elapsed_seconds | >= 0 |
| SubtitleJob | progress | 0.0-1.0 |
| ExportJob | progress | 0.0-1.0 |
