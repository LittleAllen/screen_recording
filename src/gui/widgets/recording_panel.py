"""
錄製面板

提供螢幕錄製的 GUI 控制元件。
參考：contracts/gui-contract.md §6 RecordingPanel
"""

from __future__ import annotations

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QComboBox,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from src.gui.screen_discovery import ScreenDiscovery, ScreenInfo


class RecordingPanel(QWidget):
    """錄製面板"""

    start_requested = Signal()
    stop_requested = Signal()

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._screens: list[ScreenInfo] = []
        self._setup_ui()
        self._load_screens()

    def _setup_ui(self) -> None:
        layout = QVBoxLayout(self)

        # 螢幕選擇群組
        screen_group = QGroupBox("螢幕選擇")
        screen_layout = QVBoxLayout()

        screen_selector_row = QHBoxLayout()
        screen_selector_row.addWidget(QLabel("螢幕:"))
        self._screen_combo = QComboBox()
        self._screen_combo.currentIndexChanged.connect(self._on_screen_changed)
        screen_selector_row.addWidget(self._screen_combo, 1)
        screen_layout.addLayout(screen_selector_row)

        # 螢幕資訊預覽
        self._screen_info_label = QLabel("選擇螢幕以檢視資訊")
        self._screen_info_label.setStyleSheet("color: #888; padding: 8px;")
        screen_layout.addWidget(self._screen_info_label)

        screen_group.setLayout(screen_layout)
        layout.addWidget(screen_group)

        # 錄製控制群組
        control_group = QGroupBox("錄製控制")
        control_layout = QVBoxLayout()

        # 狀態顯示
        status_row = QHBoxLayout()
        self._status_indicator = QLabel("●")
        self._status_indicator.setStyleSheet("color: #888; font-size: 24px;")
        status_row.addWidget(self._status_indicator)

        self._status_label = QLabel("閒置")
        self._status_label.setStyleSheet("font-size: 16px; font-weight: bold;")
        status_row.addWidget(self._status_label)

        status_row.addStretch()

        self._elapsed_label = QLabel("00:00")
        self._elapsed_label.setStyleSheet("font-size: 24px; font-family: monospace;")
        status_row.addWidget(self._elapsed_label)

        control_layout.addLayout(status_row)

        # 按鈕
        btn_row = QHBoxLayout()

        self._start_btn = QPushButton("開始錄製")
        self._start_btn.setMinimumHeight(48)
        self._start_btn.setStyleSheet(
            "QPushButton { background-color: #e94560; color: white; "
            "font-size: 16px; font-weight: bold; border-radius: 8px; }"
            "QPushButton:hover { background-color: #c73a52; }"
            "QPushButton:disabled { background-color: #666; }"
        )
        self._start_btn.clicked.connect(self.start_requested.emit)
        btn_row.addWidget(self._start_btn)

        self._stop_btn = QPushButton("停止錄製")
        self._stop_btn.setMinimumHeight(48)
        self._stop_btn.setEnabled(False)
        self._stop_btn.setStyleSheet(
            "QPushButton { background-color: #444; color: white; "
            "font-size: 16px; font-weight: bold; border-radius: 8px; }"
            "QPushButton:hover { background-color: #555; }"
            "QPushButton:disabled { background-color: #333; color: #666; }"
        )
        self._stop_btn.clicked.connect(self.stop_requested.emit)
        btn_row.addWidget(self._stop_btn)

        control_layout.addLayout(btn_row)
        control_group.setLayout(control_layout)
        layout.addWidget(control_group)

        layout.addStretch()

    def _load_screens(self) -> None:
        """載入可用螢幕列表"""
        self._screens = ScreenDiscovery.get_available_screens()
        self._screen_combo.clear()
        for s in self._screens:
            self._screen_combo.addItem(s.display_label)
        if self._screens:
            self._on_screen_changed(0)

    def _on_screen_changed(self, index: int) -> None:
        """螢幕選擇變更"""
        if 0 <= index < len(self._screens):
            s = self._screens[index]
            self._screen_info_label.setText(
                f"解析度: {s.resolution}  |  位置: ({s.x}, {s.y})  |  "
                f"顯示器: {s.display}"
            )
            self._screen_info_label.setStyleSheet("color: #ccc; padding: 8px;")

    def set_screen_list(self, screens: list[ScreenInfo]) -> None:
        """設定可用螢幕列表"""
        self._screens = screens
        self._screen_combo.clear()
        for s in screens:
            self._screen_combo.addItem(s.display_label)

    def get_selected_screen(self) -> ScreenInfo | None:
        """取得已選擇的螢幕"""
        idx = self._screen_combo.currentIndex()
        if 0 <= idx < len(self._screens):
            return self._screens[idx]
        return None

    def set_idle_state(self) -> None:
        """設為閒置狀態"""
        self._status_indicator.setStyleSheet("color: #888; font-size: 24px;")
        self._status_label.setText("閒置")
        self._elapsed_label.setText("00:00")
        self._start_btn.setEnabled(True)
        self._stop_btn.setEnabled(False)
        self._screen_combo.setEnabled(True)

    def set_recording_state(self) -> None:
        """設為錄製中狀態"""
        self._status_indicator.setStyleSheet("color: #e94560; font-size: 24px;")
        self._status_label.setText("錄製中")
        self._start_btn.setEnabled(False)
        self._stop_btn.setEnabled(True)
        self._screen_combo.setEnabled(False)

    def update_elapsed(self, seconds: float) -> None:
        """更新已錄製時間"""
        mins = int(seconds // 60)
        secs = int(seconds % 60)
        self._elapsed_label.setText(f"{mins:02d}:{secs:02d}")
