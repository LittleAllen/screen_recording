"""
系統匣圖示

錄製時最小化到系統匣並提供快速操作。
參考：contracts/gui-contract.md §6 RecordingTrayIcon
"""

from __future__ import annotations

from pathlib import Path

from PySide6.QtGui import QAction, QIcon
from PySide6.QtWidgets import QMenu, QSystemTrayIcon, QWidget


class RecordingTrayIcon(QSystemTrayIcon):
    """系統匣圖示"""

    from PySide6.QtCore import Signal

    stop_requested = Signal()
    show_requested = Signal()

    def __init__(self, app_dir: Path, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._app_dir = app_dir
        self._icons_dir = app_dir / "src" / "gui" / "resources" / "icons"

        self._setup_icon()
        self._setup_menu()

        self.activated.connect(self._on_activated)

    def _setup_icon(self) -> None:
        """設定預設圖示"""
        idle_icon = self._icons_dir / "tray_idle.svg"
        if idle_icon.exists():
            self.setIcon(QIcon(str(idle_icon)))
        self.setToolTip("Record AI")

    def _setup_menu(self) -> None:
        """設定右鍵選單"""
        menu = QMenu()

        self._show_action = QAction("顯示視窗", self)
        self._show_action.triggered.connect(self.show_requested.emit)
        menu.addAction(self._show_action)

        menu.addSeparator()

        self._stop_action = QAction("停止錄製", self)
        self._stop_action.setEnabled(False)
        self._stop_action.triggered.connect(self.stop_requested.emit)
        menu.addAction(self._stop_action)

        menu.addSeparator()

        quit_action = QAction("結束", self)
        quit_action.triggered.connect(self._on_quit)
        menu.addAction(quit_action)

        self.setContextMenu(menu)

    def set_recording(self, recording: bool) -> None:
        """設定錄製狀態（切換圖示）"""
        if recording:
            icon_path = self._icons_dir / "tray_recording.svg"
            self._stop_action.setEnabled(True)
        else:
            icon_path = self._icons_dir / "tray_idle.svg"
            self._stop_action.setEnabled(False)

        if icon_path.exists():
            self.setIcon(QIcon(str(icon_path)))

    def update_duration(self, elapsed: str) -> None:
        """更新提示文字中的錄製時間"""
        self.setToolTip(f"Record AI - 錄製中: {elapsed}")

    def _on_activated(self, reason: QSystemTrayIcon.ActivationReason) -> None:
        """系統匣圖示被點擊"""
        if reason == QSystemTrayIcon.ActivationReason.Trigger:
            self.show_requested.emit()

    def _on_quit(self) -> None:
        """結束應用程式"""
        from PySide6.QtWidgets import QApplication
        QApplication.quit()
