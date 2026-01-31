"""
預覽與匯出面板

提供影片預覽播放與字幕匯出控制。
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


class PreviewPanel(QWidget):
    """預覽與匯出面板"""

    export_requested = Signal(dict)  # 匯出參數字典

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._video_path: str = ""
        self._subtitle_path: str = ""
        self._setup_ui()

    def _setup_ui(self) -> None:
        layout = QVBoxLayout(self)

        # 輸入檔案群組
        input_group = QGroupBox("輸入檔案")
        input_layout = QVBoxLayout()

        # 影片檔案
        video_row = QHBoxLayout()
        video_row.addWidget(QLabel("影片:"))
        self._video_path_edit = QLineEdit()
        self._video_path_edit.setReadOnly(True)
        self._video_path_edit.setPlaceholderText("選擇影片檔案...")
        video_row.addWidget(self._video_path_edit, 1)
        video_btn = QPushButton("瀏覽...")
        video_btn.clicked.connect(self._browse_video)
        video_row.addWidget(video_btn)
        input_layout.addLayout(video_row)

        # 字幕檔案
        sub_row = QHBoxLayout()
        sub_row.addWidget(QLabel("字幕:"))
        self._subtitle_path_edit = QLineEdit()
        self._subtitle_path_edit.setReadOnly(True)
        self._subtitle_path_edit.setPlaceholderText("選擇字幕檔案...")
        sub_row.addWidget(self._subtitle_path_edit, 1)
        sub_btn = QPushButton("瀏覽...")
        sub_btn.clicked.connect(self._browse_subtitle)
        sub_row.addWidget(sub_btn)
        input_layout.addLayout(sub_row)

        input_group.setLayout(input_layout)
        layout.addWidget(input_group)

        # 預覽區域（佔位）
        preview_group = QGroupBox("預覽")
        preview_layout = QVBoxLayout()
        self._preview_label = QLabel("選擇影片與字幕檔案後即可預覽")
        self._preview_label.setStyleSheet(
            "color: #888; padding: 40px; "
            "border: 1px dashed #555; border-radius: 4px;"
        )
        self._preview_label.setMinimumHeight(200)
        preview_layout.addWidget(self._preview_label)
        preview_group.setLayout(preview_layout)
        layout.addWidget(preview_group)

        # 匯出設定群組
        export_group = QGroupBox("匯出設定")
        export_layout = QVBoxLayout()

        settings_row = QHBoxLayout()
        settings_row.addWidget(QLabel("字幕模式:"))
        self._merge_mode_combo = QComboBox()
        self._merge_mode_combo.addItem("軟字幕（外部軌道）", "soft")
        self._merge_mode_combo.addItem("硬字幕（燒入影片）", "hard")
        settings_row.addWidget(self._merge_mode_combo)
        settings_row.addStretch()
        export_layout.addLayout(settings_row)

        # 輸出路徑
        output_row = QHBoxLayout()
        output_row.addWidget(QLabel("輸出:"))
        self._output_path_edit = QLineEdit()
        self._output_path_edit.setPlaceholderText("自動生成輸出路徑...")
        output_row.addWidget(self._output_path_edit, 1)
        output_btn = QPushButton("瀏覽...")
        output_btn.clicked.connect(self._browse_output)
        output_row.addWidget(output_btn)
        export_layout.addLayout(output_row)

        # 進度
        self._export_progress = QProgressBar()
        self._export_progress.setRange(0, 100)
        self._export_progress.setValue(0)
        export_layout.addWidget(self._export_progress)

        self._export_status = QLabel("就緒")
        self._export_status.setStyleSheet("color: #888; padding: 4px;")
        export_layout.addWidget(self._export_status)

        # 匯出按鈕
        self._export_btn = QPushButton("匯出")
        self._export_btn.setMinimumHeight(40)
        self._export_btn.setStyleSheet(
            "QPushButton { background-color: #4a90d9; color: white; "
            "font-size: 14px; font-weight: bold; border-radius: 6px; }"
            "QPushButton:hover { background-color: #3a7bc8; }"
            "QPushButton:disabled { background-color: #666; }"
        )
        self._export_btn.clicked.connect(self._on_export_clicked)
        export_layout.addWidget(self._export_btn)

        export_group.setLayout(export_layout)
        layout.addWidget(export_group)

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
            self._video_path = path
            self._update_preview_state()
            self._auto_output_path()

    def _browse_subtitle(self) -> None:
        path, _ = QFileDialog.getOpenFileName(
            self,
            "選擇字幕檔案",
            str(Path.home()),
            "字幕檔案 (*.srt *.ass);;所有檔案 (*)",
        )
        if path:
            self._subtitle_path_edit.setText(path)
            self._subtitle_path = path
            self._update_preview_state()

    def _browse_output(self) -> None:
        path, _ = QFileDialog.getSaveFileName(
            self,
            "選擇輸出路徑",
            self._output_path_edit.text() or str(Path.home() / "output.mp4"),
            "影片檔案 (*.mp4 *.mkv);;所有檔案 (*)",
        )
        if path:
            self._output_path_edit.setText(path)

    def _auto_output_path(self) -> None:
        if self._video_path and not self._output_path_edit.text():
            vp = Path(self._video_path)
            self._output_path_edit.setText(
                str(vp.parent / f"{vp.stem}_subtitled{vp.suffix}")
            )

    def _update_preview_state(self) -> None:
        if self._video_path:
            name = Path(self._video_path).name
            sub_name = Path(self._subtitle_path).name if self._subtitle_path else "未選擇"
            self._preview_label.setText(
                f"影片: {name}\n字幕: {sub_name}\n\n"
                f"（完整預覽播放功能開發中）"
            )
            self._preview_label.setStyleSheet(
                "color: #ccc; padding: 20px; "
                "border: 1px dashed #555; border-radius: 4px;"
            )

    # ── Export ───────────────────────────────────────────

    def _on_export_clicked(self) -> None:
        params = {
            "video_path": self._video_path_edit.text(),
            "subtitle_path": self._subtitle_path_edit.text(),
            "output_path": self._output_path_edit.text(),
            "merge_mode": self._merge_mode_combo.currentData(),
        }
        self.export_requested.emit(params)

    # ── State Updates ────────────────────────────────────

    def set_exporting_state(self) -> None:
        """設為匯出中狀態"""
        self._export_btn.setEnabled(False)
        self._export_progress.setValue(0)
        self._export_status.setText("匯出中...")
        self._export_status.setStyleSheet("color: #ccc; padding: 4px;")

    def set_idle_state(self) -> None:
        """設為閒置狀態"""
        self._export_btn.setEnabled(True)
        self._export_progress.setValue(0)
        self._export_status.setText("就緒")
        self._export_status.setStyleSheet("color: #888; padding: 4px;")

    def update_export_progress(self, value: float, status: str) -> None:
        """更新匯出進度"""
        self._export_progress.setValue(int(value * 100))
        self._export_status.setText(status)

    def set_export_completed(self, output_path: Path) -> None:
        """匯出完成"""
        self.set_idle_state()
        self._export_progress.setValue(100)
        self._export_status.setText(f"匯出完成: {output_path.name}")
        self._export_status.setStyleSheet("color: #6c6; padding: 4px;")

    def set_paths(self, video_path: Path, subtitle_path: Path) -> None:
        """設定影片與字幕路徑（從字幕生成完成後呼叫）"""
        self._video_path = str(video_path)
        self._subtitle_path = str(subtitle_path)
        self._video_path_edit.setText(str(video_path))
        self._subtitle_path_edit.setText(str(subtitle_path))
        self._update_preview_state()
        self._auto_output_path()
