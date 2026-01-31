# GUI Contract: AI Screen Recorder

**Date**: 2026-01-30
**Feature**: 001-gui-portable-app

## Overview

此文件定義 GUI 元件之間以及 GUI 層與 Service 層之間的介面合約。本應用為桌面 GUI，無 API endpoints；合約以內部模組介面定義。

---

## 1. Settings Service Contract

### SettingsManager

管理應用程式設定的讀取、寫入與持久化。

```python
class SettingsManager:
    """設定管理器"""

    def __init__(self, config_dir: Path) -> None:
        """
        初始化設定管理器

        Args:
            config_dir: 設定檔所在目錄
        """

    def load(self) -> AppSettings:
        """
        載入設定

        Returns:
            AppSettings: 當前設定（若檔案不存在則回傳預設值）

        Raises:
            SettingsError: 檔案格式錯誤且無法修復
        """

    def save(self, settings: AppSettings) -> None:
        """
        儲存設定

        Args:
            settings: 要儲存的設定

        Raises:
            SettingsError: 寫入失敗
        """

    def reset(self) -> AppSettings:
        """
        重設為預設值

        Returns:
            AppSettings: 預設設定
        """
```

---

## 2. Recording Controller Contract

### RecordingController

封裝錄製操作，供 GUI 呼叫。在背景執行緒中執行錄製。

```python
class RecordingController(QObject):
    """錄製控制器"""

    # Signals
    recording_started = Signal()
    recording_stopped = Signal(Recording)   # 錄製結果
    recording_failed = Signal(str)          # 錯誤訊息
    elapsed_updated = Signal(float)         # 已錄製秒數

    def start(self, config: RecordingConfig) -> None:
        """
        開始錄製（非同步）

        Args:
            config: 錄製配置

        Emits:
            recording_started: 錄製開始
            recording_failed: 啟動失敗
        """

    def stop(self) -> None:
        """
        停止錄製

        Emits:
            recording_stopped: 錄製完成（帶 Recording 結果）
            recording_failed: 停止失敗
        """

    @property
    def is_recording(self) -> bool:
        """是否正在錄製"""
```

---

## 3. Subtitle Controller Contract

### SubtitleController

封裝字幕生成操作。在背景執行緒中執行。

```python
class SubtitleController(QObject):
    """字幕生成控制器"""

    # Signals
    generation_started = Signal()
    generation_progress = Signal(float, str)  # 進度 (0-1), 狀態訊息
    generation_completed = Signal(Path)        # 輸出字幕檔案路徑
    generation_failed = Signal(str)            # 錯誤訊息

    def generate_flow(
        self,
        steps_path: Path,
        output_path: Path,
        subtitle_format: SubtitleFormat,
    ) -> None:
        """
        流程式字幕生成（非同步）

        Args:
            steps_path: steps.json 檔案路徑
            output_path: 輸出字幕路徑
            subtitle_format: 輸出格式
        """

    def generate_speech(
        self,
        video_path: Path,
        output_path: Path,
        subtitle_format: SubtitleFormat,
        model_name: str = "small",
        language: str | None = None,
    ) -> None:
        """
        語音式字幕生成（非同步）

        Args:
            video_path: 輸入影片路徑
            output_path: 輸出字幕路徑
            subtitle_format: 輸出格式
            model_name: Whisper 模型名稱
            language: 語言代碼（None = 自動偵測）
        """

    def cancel(self) -> None:
        """取消進行中的生成"""
```

---

## 4. Export Controller Contract

### ExportController

封裝影片匯出（合併字幕）操作。

```python
class ExportController(QObject):
    """匯出控制器"""

    # Signals
    export_started = Signal()
    export_progress = Signal(float, str)   # 進度, 狀態訊息
    export_completed = Signal(Path)         # 輸出影片路徑
    export_failed = Signal(str)             # 錯誤訊息

    def export(
        self,
        video_path: Path,
        subtitle_path: Path,
        output_path: Path,
        merge_mode: MergeMode,
    ) -> None:
        """
        匯出影片（非同步）

        Args:
            video_path: 輸入影片
            subtitle_path: 輸入字幕
            output_path: 輸出影片路徑
            merge_mode: 合併模式
        """

    def cancel(self) -> None:
        """取消進行中的匯出"""
```

---

## 5. Screen Discovery Contract

### ScreenDiscovery

偵測可用螢幕/顯示器。

```python
class ScreenDiscovery:
    """螢幕偵測"""

    @staticmethod
    def get_available_screens() -> list[ScreenInfo]:
        """
        取得所有可用螢幕

        Returns:
            可用螢幕列表

        Note:
            在 X11 環境中使用 xrandr 或 Qt API 偵測
        """

    @staticmethod
    def get_primary_screen() -> ScreenInfo | None:
        """
        取得主螢幕

        Returns:
            主螢幕資訊，若無則回傳 None
        """
```

---

## 6. GUI Widget Contracts

### MainWindow

```python
class MainWindow(QMainWindow):
    """主視窗"""

    # 包含以下面板
    recording_panel: RecordingPanel
    subtitle_panel: SubtitlePanel
    preview_panel: PreviewPanel

    # 系統匣
    tray_icon: RecordingTrayIcon

    def show_settings(self) -> None:
        """開啟設定對話框"""

    def show_error(self, title: str, message: str) -> None:
        """顯示錯誤對話框"""

    def show_log_viewer(self) -> None:
        """顯示日誌檢視器"""
```

### RecordingPanel

```python
class RecordingPanel(QWidget):
    """錄製面板"""

    # Signals
    start_requested = Signal()    # 使用者按下開始
    stop_requested = Signal()     # 使用者按下停止

    def set_idle_state(self) -> None:
        """設為閒置狀態"""

    def set_recording_state(self) -> None:
        """設為錄製中狀態"""

    def update_elapsed(self, seconds: float) -> None:
        """更新已錄製時間"""

    def set_screen_list(self, screens: list[ScreenInfo]) -> None:
        """設定可用螢幕列表"""

    def get_selected_screen(self) -> ScreenInfo | None:
        """取得已選擇的螢幕"""
```

### RecordingTrayIcon

```python
class RecordingTrayIcon(QSystemTrayIcon):
    """系統匣圖示"""

    # Signals
    stop_requested = Signal()     # 從系統匣停止錄製
    show_requested = Signal()     # 顯示主視窗

    def set_recording(self, recording: bool) -> None:
        """設定錄製狀態（切換圖示）"""

    def update_duration(self, elapsed: str) -> None:
        """更新提示文字中的錄製時間"""
```

---

## 7. Signal Flow Diagram

### Recording Flow

```
User clicks "Start"
    │
    ▼
RecordingPanel.start_requested
    │
    ▼
MainWindow → RecordingController.start(config)
    │
    ├──▶ RecordingController.recording_started
    │       │
    │       ▼
    │    MainWindow:
    │    ├── RecordingPanel.set_recording_state()
    │    ├── TrayIcon.set_recording(True)
    │    └── MainWindow.hide() (minimize to tray)
    │
    ├──▶ RecordingController.elapsed_updated(seconds)
    │       │
    │       ▼
    │    ├── RecordingPanel.update_elapsed(seconds)
    │    └── TrayIcon.update_duration(formatted)
    │
    └──▶ User clicks "Stop" (panel or tray)
            │
            ▼
         RecordingController.stop()
            │
            ├──▶ RecordingController.recording_stopped(recording)
            │       │
            │       ▼
            │    MainWindow:
            │    ├── RecordingPanel.set_idle_state()
            │    ├── TrayIcon.set_recording(False)
            │    └── MainWindow.show()
            │
            └──▶ RecordingController.recording_failed(error)
                    │
                    ▼
                 MainWindow.show_error("錄製失敗", error)
```

### Subtitle Generation Flow

```
User selects video + mode, clicks "Generate"
    │
    ▼
SubtitlePanel → SubtitleController.generate_speech(...)
    │
    ├──▶ SubtitleController.generation_progress(progress, status)
    │       │
    │       ▼
    │    SubtitlePanel: update progress bar + status label
    │
    ├──▶ SubtitleController.generation_completed(output_path)
    │       │
    │       ▼
    │    SubtitlePanel: show success, enable preview
    │
    └──▶ SubtitleController.generation_failed(error)
            │
            ▼
         MainWindow.show_error("字幕生成失敗", error)
```
