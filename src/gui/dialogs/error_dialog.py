"""
錯誤對話框

顯示操作性錯誤訊息。
參考：FR-022
"""

from __future__ import annotations

from PySide6.QtWidgets import QMessageBox, QWidget


def show_error_dialog(
    parent: QWidget | None,
    title: str,
    message: str,
) -> None:
    """
    顯示錯誤對話框

    Args:
        parent: 父視窗
        title: 對話框標題
        message: 錯誤訊息
    """
    dialog = QMessageBox(parent)
    dialog.setIcon(QMessageBox.Icon.Critical)
    dialog.setWindowTitle(title)
    dialog.setText(message)
    dialog.setStandardButtons(QMessageBox.StandardButton.Ok)
    dialog.exec()


def show_warning_dialog(
    parent: QWidget | None,
    title: str,
    message: str,
) -> None:
    """顯示警告對話框"""
    dialog = QMessageBox(parent)
    dialog.setIcon(QMessageBox.Icon.Warning)
    dialog.setWindowTitle(title)
    dialog.setText(message)
    dialog.setStandardButtons(QMessageBox.StandardButton.Ok)
    dialog.exec()


def show_confirm_dialog(
    parent: QWidget | None,
    title: str,
    message: str,
    buttons: QMessageBox.StandardButton = (
        QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
    ),
) -> QMessageBox.StandardButton:
    """顯示確認對話框"""
    dialog = QMessageBox(parent)
    dialog.setIcon(QMessageBox.Icon.Question)
    dialog.setWindowTitle(title)
    dialog.setText(message)
    dialog.setStandardButtons(buttons)
    return QMessageBox.StandardButton(dialog.exec())
