"""
字幕面板

提供字幕生成的 GUI 控制元件。
參考：contracts/gui-contract.md §6
"""

from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import Signal
from PySide6.QtWidgets import (
    QComboBox,
    QFileDialog,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QProgressBar,
    QPushButton,
    QVBoxLayout,
    QWidget,
)


class SubtitlePanel(QWidget):
    """字幕面板"""

    generate_requested = Signal(dict)  # 生成參數字典
    cancel_requested = Signal()

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._setup_ui()

    def _setup_ui(self) -> None:
        layout = QVBoxLayout(self)

        # 輸入檔案群組
        input_group = QGroupBox("輸入檔案")
        input_layout = QVBoxLayout()

        # 影片檔案選擇
        video_row = QHBoxLayout()
        video_row.addWidget(QLabel("影片檔案:"))
        self._video_path_edit = QLineEdit()
        self._video_path_edit.setPlaceholderText("選擇影片檔案...")
        self._video_path_edit.setReadOnly(True)
        video_row.addWidget(self._video_path_edit, 1)
        video_browse_btn = QPushButton("瀏覽...")
        video_browse_btn.clicked.connect(self._browse_video)
        video_row.addWidget(video_browse_btn)
        input_layout.addLayout(video_row)

        # steps.json 檔案選擇（流程式用）
        steps_row = QHBoxLayout()
        steps_row.addWidget(QLabel("步驟檔案:"))
        self._steps_path_edit = QLineEdit()
        self._steps_path_edit.setPlaceholderText("選擇 steps.json（流程式模式）...")
        self._steps_path_edit.setReadOnly(True)
        steps_row.addWidget(self._steps_path_edit, 1)
        self._steps_browse_btn = QPushButton("瀏覽...")
        self._steps_browse_btn.clicked.connect(self._browse_steps)
        steps_row.addWidget(self._steps_browse_btn)
        input_layout.addLayout(steps_row)

        input_group.setLayout(input_layout)
        layout.addWidget(input_group)

        # 生成設定群組
        settings_group = QGroupBox("生成設定")
        settings_layout = QHBoxLayout()

        settings_layout.addWidget(QLabel("模式:"))
        self._mode_combo = QComboBox()
        self._mode_combo.addItem("語音辨識", "speech")
        self._mode_combo.addItem("流程式", "flow")
        self._mode_combo.currentIndexChanged.connect(self._on_mode_changed)
        settings_layout.addWidget(self._mode_combo)

        settings_layout.addWidget(QLabel("格式:"))
        self._format_combo = QComboBox()
        self._format_combo.addItem("SRT", "srt")
        self._format_combo.addItem("ASS", "ass")
        settings_layout.addWidget(self._format_combo)

        settings_layout.addStretch()

        settings_group.setLayout(settings_layout)
        layout.addWidget(settings_group)

        # 進度與控制群組
        control_group = QGroupBox("生成控制")
        control_layout = QVBoxLayout()

        # 進度列
        progress_row = QHBoxLayout()
        self._progress_bar = QProgressBar()
        self._progress_bar.setRange(0, 100)
        self._progress_bar.setValue(0)
        progress_row.addWidget(self._progress_bar, 1)
        control_layout.addLayout(progress_row)

        # 狀態標籤
        self._status_label = QLabel("就緒")
        self._status_label.setStyleSheet("color: #888; padding: 4px;")
        control_layout.addWidget(self._status_label)

        # 按鈕
        btn_row = QHBoxLayout()

        self._generate_btn = QPushButton("開始生成")
        self._generate_btn.setMinimumHeight(40)
        self._generate_btn.setStyleSheet(
            "QPushButton { background-color: #4a90d9; color: white; "
            "font-size: 14px; font-weight: bold; border-radius: 6px; }"
            "QPushButton:hover { background-color: #3a7bc8; }"
            "QPushButton:disabled { background-color: #666; }"
        )
        self._generate_btn.clicked.connect(self._on_generate_clicked)
        btn_row.addWidget(self._generate_btn)

        self._cancel_btn = QPushButton("取消")
        self._cancel_btn.setMinimumHeight(40)
        self._cancel_btn.setEnabled(False)
        self._cancel_btn.setStyleSheet(
            "QPushButton { background-color: #444; color: white; "
            "font-size: 14px; border-radius: 6px; }"
            "QPushButton:hover { background-color: #555; }"
            "QPushButton:disabled { background-color: #333; color: #666; }"
        )
        self._cancel_btn.clicked.connect(self.cancel_requested.emit)
        btn_row.addWidget(self._cancel_btn)

        control_layout.addLayout(btn_row)
        control_group.setLayout(control_layout)
        layout.addWidget(control_group)

        # 結果顯示
        self._result_label = QLabel("")
        self._result_label.setStyleSheet("color: #6c6; padding: 4px;")
        layout.addWidget(self._result_label)

        layout.addStretch()

        # 初始模式切換
        self._on_mode_changed(0)

    # ── Mode Switching ───────────────────────────────────

    def _on_mode_changed(self, index: int) -> None:
        mode = self._mode_combo.currentData()
        is_flow = mode == "flow"
        self._steps_path_edit.setEnabled(is_flow)
        self._steps_browse_btn.setEnabled(is_flow)
        if not is_flow:
            self._steps_path_edit.clear()

    # ── File Browsing ────────────────────────────────────

    def _browse_video(self) -> None:
        path, _ = QFileDialog.getOpenFileName(
            self,
            "選擇影片檔案",
            str(Path.home()),
            "影片檔案 (*.mp4 *.mkv *.avi *.webm);;所有檔案 (*)",
        )
        if path:
            self._video_path_edit.setText(path)

    def _browse_steps(self) -> None:
        path, _ = QFileDialog.getOpenFileName(
            self,
            "選擇步驟檔案",
            str(Path.home()),
            "JSON 檔案 (*.json);;所有檔案 (*)",
        )
        if path:
            self._steps_path_edit.setText(path)

    # ── Generate ─────────────────────────────────────────

    def _on_generate_clicked(self) -> None:
        mode = self._mode_combo.currentData()
        params = {
            "mode": mode,
            "video_path": self._video_path_edit.text(),
            "steps_path": self._steps_path_edit.text(),
            "format": self._format_combo.currentData(),
        }
        self.generate_requested.emit(params)

    # ── State Updates ────────────────────────────────────

    def set_generating_state(self) -> None:
        """設為生成中狀態"""
        self._generate_btn.setEnabled(False)
        self._cancel_btn.setEnabled(True)
        self._mode_combo.setEnabled(False)
        self._progress_bar.setValue(0)
        self._status_label.setText("生成中...")
        self._status_label.setStyleSheet("color: #ccc; padding: 4px;")
        self._result_label.setText("")

    def set_idle_state(self) -> None:
        """設為閒置狀態"""
        self._generate_btn.setEnabled(True)
        self._cancel_btn.setEnabled(False)
        self._mode_combo.setEnabled(True)
        self._progress_bar.setValue(0)
        self._status_label.setText("就緒")
        self._status_label.setStyleSheet("color: #888; padding: 4px;")

    def update_progress(self, value: float, status: str) -> None:
        """更新進度"""
        self._progress_bar.setValue(int(value * 100))
        self._status_label.setText(status)

    def set_completed(self, output_path: Path) -> None:
        """設為完成狀態"""
        self.set_idle_state()
        self._progress_bar.setValue(100)
        self._status_label.setText("生成完成")
        self._status_label.setStyleSheet("color: #6c6; padding: 4px;")
        self._result_label.setText(f"輸出: {output_path.name}")

    def get_video_path(self) -> str:
        return self._video_path_edit.text()

    def set_video_path(self, path: str) -> None:
        self._video_path_edit.setText(path)
