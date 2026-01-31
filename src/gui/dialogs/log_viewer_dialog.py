"""
日誌檢視器對話框

顯示最近的應用程式日誌。
參考：FR-024
"""

from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QDialog,
    QDialogButtonBox,
    QHBoxLayout,
    QPushButton,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)


class LogViewerDialog(QDialog):
    """日誌檢視器對話框"""

    MAX_LINES = 500

    def __init__(self, log_path: Path, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._log_path = log_path
        self._setup_ui()
        self._load_log()

    def _setup_ui(self) -> None:
        self.setWindowTitle("日誌檢視器")
        self.setMinimumSize(700, 500)

        layout = QVBoxLayout(self)

        # 日誌內容
        self._text_edit = QTextEdit()
        self._text_edit.setReadOnly(True)
        self._text_edit.setStyleSheet(
            "QTextEdit { font-family: monospace; font-size: 12px; "
            "background-color: #1e1e1e; color: #d4d4d4; }"
        )
        layout.addWidget(self._text_edit)

        # 按鈕列
        btn_row = QHBoxLayout()

        refresh_btn = QPushButton("重新載入")
        refresh_btn.clicked.connect(self._load_log)
        btn_row.addWidget(refresh_btn)

        clear_btn = QPushButton("清除日誌")
        clear_btn.clicked.connect(self._clear_log)
        btn_row.addWidget(clear_btn)

        btn_row.addStretch()

        close_btn = QPushButton("關閉")
        close_btn.clicked.connect(self.accept)
        btn_row.addWidget(close_btn)

        layout.addLayout(btn_row)

    def _load_log(self) -> None:
        """載入日誌檔案"""
        if not self._log_path.exists():
            self._text_edit.setPlainText("（尚無日誌檔案）")
            return

        try:
            text = self._log_path.read_text(encoding="utf-8", errors="replace")
            lines = text.splitlines()
            if len(lines) > self.MAX_LINES:
                lines = lines[-self.MAX_LINES:]
                text = f"（僅顯示最後 {self.MAX_LINES} 行）\n\n" + "\n".join(lines)
            else:
                text = "\n".join(lines)
            self._text_edit.setPlainText(text)
            # 捲動到底部
            scrollbar = self._text_edit.verticalScrollBar()
            scrollbar.setValue(scrollbar.maximum())
        except OSError:
            self._text_edit.setPlainText("（無法讀取日誌檔案）")

    def _clear_log(self) -> None:
        """清除日誌檔案"""
        try:
            if self._log_path.exists():
                self._log_path.write_text("", encoding="utf-8")
            self._text_edit.setPlainText("（日誌已清除）")
        except OSError:
            self._text_edit.setPlainText("（無法清除日誌檔案）")
