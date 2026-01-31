"""
主視窗

應用程式主視窗框架，包含面板佈局與選單。
參考：contracts/gui-contract.md §6 MainWindow
"""

from __future__ import annotations

from pathlib import Path

from PySide6.QtGui import QAction, QIcon
from PySide6.QtWidgets import (
    QMainWindow,
    QMenuBar,
    QMessageBox,
    QStatusBar,
    QSystemTrayIcon,
    QTabWidget,
    QWidget,
)

from src.config.settings import AppSettings, SettingsManager
from src.gui.controllers.export_controller import ExportController
from src.gui.controllers.recording_controller import RecordingController
from src.gui.controllers.subtitle_controller import SubtitleController
from src.gui.dialogs.error_dialog import show_confirm_dialog, show_error_dialog
from src.gui.tray_icon import RecordingTrayIcon
from src.gui.widgets.preview_panel import PreviewPanel
from src.gui.widgets.recording_panel import RecordingPanel
from src.gui.widgets.subtitle_panel import SubtitlePanel
from src.models.recording import RecordingConfig
from src.models.subtitle import MergeMode, SubtitleFormat


class MainWindow(QMainWindow):
    """主視窗"""

    def __init__(
        self,
        config_dir: Path,
        app_dir: Path,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)

        self._app_dir = app_dir
        self._settings_manager = SettingsManager(config_dir)
        self._settings = self._settings_manager.load()
        self._is_recording = False

        self._setup_controllers()
        self._setup_ui()
        self._setup_tray_icon()
        self._connect_signals()
        self._restore_geometry()

    # ── Setup ──────────────────────────────────────────────

    def _setup_controllers(self) -> None:
        """初始化控制器"""
        self._recording_controller = RecordingController(self)
        self._subtitle_controller = SubtitleController(self)
        self._export_controller = ExportController(self)

    def _setup_ui(self) -> None:
        """初始化 UI 元件"""
        self.setWindowTitle("Record AI - 螢幕錄製與字幕系統")
        self.setMinimumSize(800, 600)

        icon_path = self._app_dir / "src" / "gui" / "resources" / "icons" / "app.svg"
        if icon_path.exists():
            self.setWindowIcon(QIcon(str(icon_path)))

        # 選項卡面板
        self._tabs = QTabWidget()
        self.setCentralWidget(self._tabs)

        # 錄製面板 (US2)
        self._recording_panel = RecordingPanel()
        self._tabs.addTab(self._recording_panel, "錄製")

        # 字幕面板 (US4)
        self._subtitle_panel = SubtitlePanel()
        self._tabs.addTab(self._subtitle_panel, "字幕")

        # 預覽與匯出面板 (US5)
        self._preview_panel = PreviewPanel()
        self._tabs.addTab(self._preview_panel, "預覽與匯出")

        # 選單列
        self._setup_menu_bar()

        # 狀態列
        self._status_bar = QStatusBar()
        self.setStatusBar(self._status_bar)
        self._status_bar.showMessage("就緒")

    def _setup_menu_bar(self) -> None:
        """設定選單列"""
        menu_bar = QMenuBar()
        self.setMenuBar(menu_bar)

        # 檔案選單
        file_menu = menu_bar.addMenu("檔案")

        settings_action = QAction("設定...", self)
        settings_action.triggered.connect(self.show_settings)
        file_menu.addAction(settings_action)

        file_menu.addSeparator()

        quit_action = QAction("結束", self)
        quit_action.triggered.connect(self.close)
        file_menu.addAction(quit_action)

        # 檢視選單
        view_menu = menu_bar.addMenu("檢視")

        log_action = QAction("日誌檢視器...", self)
        log_action.triggered.connect(self.show_log_viewer)
        view_menu.addAction(log_action)

        # 說明選單
        help_menu = menu_bar.addMenu("說明")

        about_action = QAction("關於...", self)
        about_action.triggered.connect(self._show_about)
        help_menu.addAction(about_action)

    def _setup_tray_icon(self) -> None:
        """設定系統匣圖示"""
        self._tray_icon = RecordingTrayIcon(self._app_dir, self)
        if QSystemTrayIcon.isSystemTrayAvailable():
            self._tray_icon.show()

    def _connect_signals(self) -> None:
        """連接信號與插槽"""
        # RecordingPanel → Controller
        self._recording_panel.start_requested.connect(self._on_start_recording)
        self._recording_panel.stop_requested.connect(self._recording_controller.stop)

        # Controller → UI
        self._recording_controller.recording_started.connect(self._on_recording_started)
        self._recording_controller.recording_stopped.connect(self._on_recording_stopped)
        self._recording_controller.recording_failed.connect(self._on_recording_failed)
        self._recording_controller.elapsed_updated.connect(self._on_elapsed_updated)

        # TrayIcon → Controller / Window
        self._tray_icon.stop_requested.connect(self._recording_controller.stop)
        self._tray_icon.show_requested.connect(self._restore_from_tray)

        # SubtitlePanel → Controller
        self._subtitle_panel.generate_requested.connect(self._on_generate_subtitle)
        self._subtitle_panel.cancel_requested.connect(self._subtitle_controller.cancel)

        # SubtitleController → UI
        self._subtitle_controller.generation_started.connect(
            self._subtitle_panel.set_generating_state
        )
        self._subtitle_controller.generation_progress.connect(
            self._subtitle_panel.update_progress
        )
        self._subtitle_controller.generation_completed.connect(self._on_subtitle_completed)
        self._subtitle_controller.generation_failed.connect(self._on_subtitle_failed)

        # PreviewPanel → ExportController
        self._preview_panel.export_requested.connect(self._on_export_requested)

        # ExportController → UI
        self._export_controller.export_started.connect(self._preview_panel.set_exporting_state)
        self._export_controller.export_progress.connect(
            self._preview_panel.update_export_progress
        )
        self._export_controller.export_completed.connect(self._on_export_completed)
        self._export_controller.export_failed.connect(self._on_export_failed)

    # ── Recording Workflow (T021-T024) ─────────────────────

    def _on_start_recording(self) -> None:
        """處理開始錄製請求"""
        screen = self._recording_panel.get_selected_screen()
        rec = self._settings.recording

        # 解析解析度
        parts = rec.resolution.split("x")
        width = int(parts[0]) if len(parts) == 2 else 1280
        height = int(parts[1]) if len(parts) == 2 else 720

        # 如果有選擇螢幕，使用螢幕的解析度
        if screen:
            width = screen.width
            height = screen.height
            display = screen.display
        else:
            display = rec.screen

        # 建立輸出路徑
        from datetime import datetime
        output_folder = Path(rec.output_folder).expanduser()
        output_folder.mkdir(parents=True, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_path = output_folder / f"recording_{timestamp}.mp4"

        config = RecordingConfig(
            output_path=output_path,
            display=display,
            fps=rec.fps,
            width=width,
            height=height,
            audio_enabled=rec.audio_enabled,
            max_duration=rec.max_duration,
        )

        self._recording_controller.start(config)

    def _on_recording_started(self) -> None:
        """錄製已開始"""
        self._is_recording = True
        self._recording_panel.set_recording_state()
        self._tray_icon.set_recording(True)
        self._status_bar.showMessage("錄製中...")

        # 最小化到系統匣 (FR-010a) 或最小化到工作列 (T024 fallback)
        if self._settings.ui.minimize_to_tray and QSystemTrayIcon.isSystemTrayAvailable():
            self.hide()
        else:
            self.showMinimized()

    def _on_recording_stopped(self, recording) -> None:
        """錄製已停止"""
        self._is_recording = False
        self._recording_panel.set_idle_state()
        self._tray_icon.set_recording(False)
        self._tray_icon.setToolTip("Record AI")

        # 還原視窗
        self._restore_from_tray()

        duration = f"{int(recording.duration // 60):02d}:{int(recording.duration % 60):02d}"
        self._status_bar.showMessage(
            f"錄製完成: {recording.video_path.name} ({duration})"
        )

    def _on_recording_failed(self, error: str) -> None:
        """錄製失敗"""
        self._is_recording = False
        self._recording_panel.set_idle_state()
        self._tray_icon.set_recording(False)
        self._restore_from_tray()
        self._status_bar.showMessage("錄製失敗")
        self.show_error("錄製失敗", error)

    def _on_elapsed_updated(self, seconds: float) -> None:
        """更新已錄製時間"""
        self._recording_panel.update_elapsed(seconds)
        mins = int(seconds // 60)
        secs = int(seconds % 60)
        formatted = f"{mins:02d}:{secs:02d}"
        self._tray_icon.update_duration(formatted)

    def _restore_from_tray(self) -> None:
        """從系統匣還原視窗"""
        self.show()
        self.raise_()
        self.activateWindow()

    # ── Subtitle Workflow (T034-T035) ─────────────────────

    def _on_generate_subtitle(self, params: dict) -> None:
        """處理字幕生成請求"""
        mode = params.get("mode", "speech")
        fmt_str = params.get("format", "srt")
        subtitle_format = SubtitleFormat.ASS if fmt_str == "ass" else SubtitleFormat.SRT

        if mode == "flow":
            steps_path = params.get("steps_path", "")
            if not steps_path:
                self.show_error("缺少檔案", "請選擇步驟檔案 (steps.json)")
                return

            sp = Path(steps_path)
            output_path = sp.with_suffix(f".{fmt_str}")

            self._subtitle_controller.generate_flow(
                steps_path=sp,
                output_path=output_path,
                subtitle_format=subtitle_format,
            )
        else:
            video_path = params.get("video_path", "")
            if not video_path:
                self.show_error("缺少檔案", "請選擇影片檔案")
                return

            vp = Path(video_path)
            output_path = vp.with_suffix(f".{fmt_str}")
            sub = self._settings.subtitle

            self._subtitle_controller.generate_speech(
                video_path=vp,
                output_path=output_path,
                subtitle_format=subtitle_format,
                model_name=sub.whisper_model,
                language=sub.language if sub.language != "auto" else None,
            )

    def _on_subtitle_completed(self, output_path) -> None:
        """字幕生成完成"""
        sub_path = Path(str(output_path))
        self._subtitle_panel.set_completed(sub_path)
        self._status_bar.showMessage(f"字幕生成完成: {sub_path.name}")

        # T041: 連接到預覽面板
        video_path = self._subtitle_panel.get_video_path()
        if video_path:
            self._preview_panel.set_paths(Path(video_path), sub_path)

    def _on_subtitle_failed(self, error: str) -> None:
        """字幕生成失敗"""
        self._subtitle_panel.set_idle_state()
        self._status_bar.showMessage("字幕生成失敗")
        self.show_error("字幕生成失敗", error)

    # ── Export Workflow (T040) ────────────────────────────

    def _on_export_requested(self, params: dict) -> None:
        """處理匯出請求"""
        video_path = params.get("video_path", "")
        subtitle_path = params.get("subtitle_path", "")
        output_path = params.get("output_path", "")
        merge_mode_str = params.get("merge_mode", "soft")

        if not video_path:
            self.show_error("缺少檔案", "請選擇影片檔案")
            return
        if not subtitle_path:
            self.show_error("缺少檔案", "請選擇字幕檔案")
            return
        if not output_path:
            self.show_error("缺少路徑", "請指定輸出路徑")
            return

        merge_mode = MergeMode.HARD if merge_mode_str == "hard" else MergeMode.SOFT

        self._export_controller.export(
            video_path=Path(video_path),
            subtitle_path=Path(subtitle_path),
            output_path=Path(output_path),
            merge_mode=merge_mode,
        )

    def _on_export_completed(self, output_path) -> None:
        """匯出完成"""
        op = Path(str(output_path))
        self._preview_panel.set_export_completed(op)
        self._status_bar.showMessage(f"匯出完成: {op.name}")

    def _on_export_failed(self, error: str) -> None:
        """匯出失敗"""
        self._preview_panel.set_idle_state()
        self._status_bar.showMessage("匯出失敗")
        self.show_error("匯出失敗", error)

    # ── Settings ───────────────────────────────────────────

    @property
    def settings(self) -> AppSettings:
        return self._settings

    @property
    def settings_manager(self) -> SettingsManager:
        return self._settings_manager

    def show_settings(self) -> None:
        """開啟設定對話框"""
        from src.gui.dialogs.settings_dialog import SettingsDialog

        dialog = SettingsDialog(self._settings, self)
        if dialog.exec():
            self._settings = dialog.get_settings()
            self._settings_manager.save(self._settings)
            self._apply_settings()

    def show_error(self, title: str, message: str) -> None:
        """顯示錯誤對話框"""
        show_error_dialog(self, title, message)

    def show_log_viewer(self) -> None:
        """顯示日誌檢視器"""
        from src.gui.dialogs.log_viewer_dialog import LogViewerDialog

        log_path = self._app_dir / "logs" / "app.log"
        dialog = LogViewerDialog(log_path, self)
        dialog.exec()

    def _show_about(self) -> None:
        """顯示關於對話框"""
        QMessageBox.about(
            self,
            "關於 Record AI",
            "Record AI - 螢幕錄製與字幕系統\n\n"
            "版本: 0.1.0\n"
            "授權: MIT",
        )

    def _apply_settings(self) -> None:
        """套用設定變更到各面板"""
        # 更新系統匣行為（minimize_to_tray 由 _on_recording_started 讀取）
        # 更新狀態列提示
        self._status_bar.showMessage("設定已更新")

    # ── Window State ───────────────────────────────────────

    def _restore_geometry(self) -> None:
        """還原視窗大小與位置"""
        geo = self._settings.ui.window_geometry
        if geo:
            from PySide6.QtCore import QByteArray
            self.restoreGeometry(QByteArray.fromHex(geo.encode()))

    def _save_geometry(self) -> None:
        """儲存視窗大小與位置"""
        geo_hex = self.saveGeometry().toHex().data().decode()
        self._settings.ui.window_geometry = geo_hex
        self._settings_manager.save(self._settings)

    def closeEvent(self, event) -> None:
        """視窗關閉事件"""
        # 如果正在錄製，詢問使用者
        if self._is_recording:
            result = show_confirm_dialog(
                self,
                "錄製進行中",
                "目前正在錄製中。\n\n"
                "• 選擇「是」停止錄製並結束\n"
                "• 選擇「否」繼續錄製（最小化）\n"
                "• 選擇「取消」回到應用程式",
                QMessageBox.StandardButton.Yes
                | QMessageBox.StandardButton.No
                | QMessageBox.StandardButton.Cancel,
            )
            if result == QMessageBox.StandardButton.Yes:
                self._recording_controller.stop()
            elif result == QMessageBox.StandardButton.No:
                if QSystemTrayIcon.isSystemTrayAvailable():
                    self.hide()
                else:
                    self.showMinimized()
                event.ignore()
                return
            else:
                event.ignore()
                return

        elif self._settings.ui.confirm_on_close:
            result = show_confirm_dialog(
                self,
                "確認結束",
                "確定要結束應用程式嗎？",
            )
            if result != QMessageBox.StandardButton.Yes:
                event.ignore()
                return

        self._save_geometry()
        self._tray_icon.hide()
        event.accept()
