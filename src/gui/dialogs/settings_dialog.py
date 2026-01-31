"""
設定對話框

提供錄製、字幕、介面三個設定分頁。
參考：contracts/gui-contract.md §1 SettingsManager
      data-model.md §1 AppSettings
"""

from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QFileDialog,
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QSpinBox,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)

from src.config.settings import AppSettings, RecordingSettings, SubtitleSettings, UISettings


class SettingsDialog(QDialog):
    """設定對話框"""

    def __init__(self, settings: AppSettings, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._settings = settings
        self._setup_ui()
        self._load_settings()

    def _setup_ui(self) -> None:
        self.setWindowTitle("設定")
        self.setMinimumSize(500, 400)

        layout = QVBoxLayout(self)

        # 分頁
        self._tabs = QTabWidget()
        layout.addWidget(self._tabs)

        self._setup_recording_tab()
        self._setup_subtitle_tab()
        self._setup_ui_tab()

        # 按鈕列
        button_box = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok
            | QDialogButtonBox.StandardButton.Cancel
            | QDialogButtonBox.StandardButton.RestoreDefaults,
        )
        button_box.accepted.connect(self.accept)
        button_box.rejected.connect(self.reject)
        button_box.button(QDialogButtonBox.StandardButton.RestoreDefaults).clicked.connect(
            self._restore_defaults
        )

        # 繁體中文按鈕文字
        button_box.button(QDialogButtonBox.StandardButton.Ok).setText("確定")
        button_box.button(QDialogButtonBox.StandardButton.Cancel).setText("取消")
        button_box.button(QDialogButtonBox.StandardButton.RestoreDefaults).setText("還原預設值")

        layout.addWidget(button_box)

    # ── Recording Tab (T026) ─────────────────────────────

    def _setup_recording_tab(self) -> None:
        tab = QWidget()
        layout = QVBoxLayout(tab)

        # 螢幕設定
        screen_group = QGroupBox("螢幕設定")
        screen_form = QFormLayout()

        self._screen_edit = QLineEdit()
        self._screen_edit.setPlaceholderText(":0.0")
        screen_form.addRow("X11 顯示器:", self._screen_edit)

        self._resolution_combo = QComboBox()
        self._resolution_combo.setEditable(True)
        self._resolution_combo.addItems([
            "1920x1080",
            "1280x720",
            "1024x768",
            "854x480",
        ])
        screen_form.addRow("解析度:", self._resolution_combo)

        screen_group.setLayout(screen_form)
        layout.addWidget(screen_group)

        # 錄製參數
        param_group = QGroupBox("錄製參數")
        param_form = QFormLayout()

        self._fps_spin = QSpinBox()
        self._fps_spin.setRange(1, 60)
        self._fps_spin.setSuffix(" FPS")
        param_form.addRow("幀率:", self._fps_spin)

        self._max_duration_spin = QSpinBox()
        self._max_duration_spin.setRange(1, 7200)
        self._max_duration_spin.setSuffix(" 秒")
        param_form.addRow("最大錄製時間:", self._max_duration_spin)

        self._audio_check = QCheckBox("啟用音訊錄製")
        param_form.addRow("音訊:", self._audio_check)

        param_group.setLayout(param_form)
        layout.addWidget(param_group)

        # 輸出設定
        output_group = QGroupBox("輸出設定")
        output_form = QFormLayout()

        output_row = QHBoxLayout()
        self._output_folder_edit = QLineEdit()
        self._output_folder_edit.setPlaceholderText("~/Videos")
        output_row.addWidget(self._output_folder_edit)

        browse_btn = QPushButton("瀏覽...")
        browse_btn.clicked.connect(self._browse_output_folder)
        output_row.addWidget(browse_btn)

        output_form.addRow("輸出資料夾:", output_row)

        output_group.setLayout(output_form)
        layout.addWidget(output_group)

        layout.addStretch()
        self._tabs.addTab(tab, "錄製")

    # ── Subtitle Tab (T027) ──────────────────────────────

    def _setup_subtitle_tab(self) -> None:
        tab = QWidget()
        layout = QVBoxLayout(tab)

        group = QGroupBox("字幕設定")
        form = QFormLayout()

        self._subtitle_mode_combo = QComboBox()
        self._subtitle_mode_combo.addItem("語音辨識", "speech")
        self._subtitle_mode_combo.addItem("流程式", "flow")
        form.addRow("預設模式:", self._subtitle_mode_combo)

        self._whisper_model_combo = QComboBox()
        self._whisper_model_combo.addItem("tiny (最快)", "tiny")
        self._whisper_model_combo.addItem("base", "base")
        self._whisper_model_combo.addItem("small (建議)", "small")
        self._whisper_model_combo.addItem("medium (最精確)", "medium")
        form.addRow("Whisper 模型:", self._whisper_model_combo)

        self._subtitle_format_combo = QComboBox()
        self._subtitle_format_combo.addItem("SRT", "srt")
        self._subtitle_format_combo.addItem("ASS", "ass")
        form.addRow("輸出格式:", self._subtitle_format_combo)

        self._language_combo = QComboBox()
        self._language_combo.setEditable(True)
        self._language_combo.addItem("自動偵測", "auto")
        self._language_combo.addItem("中文", "zh")
        self._language_combo.addItem("English", "en")
        self._language_combo.addItem("日本語", "ja")
        form.addRow("語言:", self._language_combo)

        group.setLayout(form)
        layout.addWidget(group)

        layout.addStretch()
        self._tabs.addTab(tab, "字幕")

    # ── UI Tab (T028) ────────────────────────────────────

    def _setup_ui_tab(self) -> None:
        tab = QWidget()
        layout = QVBoxLayout(tab)

        group = QGroupBox("介面設定")
        form = QFormLayout()

        self._minimize_to_tray_check = QCheckBox("錄製時最小化到系統匣")
        form.addRow(self._minimize_to_tray_check)

        self._show_preview_check = QCheckBox("顯示螢幕預覽")
        form.addRow(self._show_preview_check)

        self._confirm_on_close_check = QCheckBox("關閉應用程式前詢問確認")
        form.addRow(self._confirm_on_close_check)

        group.setLayout(form)
        layout.addWidget(group)

        layout.addStretch()
        self._tabs.addTab(tab, "介面")

    # ── Load / Save ──────────────────────────────────────

    def _load_settings(self) -> None:
        rec = self._settings.recording
        self._screen_edit.setText(rec.screen)
        self._set_combo_by_data(self._resolution_combo, rec.resolution)
        self._fps_spin.setValue(rec.fps)
        self._max_duration_spin.setValue(rec.max_duration)
        self._audio_check.setChecked(rec.audio_enabled)
        self._output_folder_edit.setText(rec.output_folder)

        sub = self._settings.subtitle
        self._set_combo_by_data(self._subtitle_mode_combo, sub.default_mode)
        self._set_combo_by_data(self._whisper_model_combo, sub.whisper_model)
        self._set_combo_by_data(self._subtitle_format_combo, sub.output_format)
        self._set_combo_by_data(self._language_combo, sub.language)

        ui = self._settings.ui
        self._minimize_to_tray_check.setChecked(ui.minimize_to_tray)
        self._show_preview_check.setChecked(ui.show_preview)
        self._confirm_on_close_check.setChecked(ui.confirm_on_close)

    def get_settings(self) -> AppSettings:
        """取得對話框中的設定值"""
        resolution = self._resolution_combo.currentText()
        output_folder = self._output_folder_edit.text() or "~/Videos"

        recording = RecordingSettings(
            screen=self._screen_edit.text() or ":0.0",
            fps=self._fps_spin.value(),
            resolution=resolution,
            audio_enabled=self._audio_check.isChecked(),
            output_folder=output_folder,
            max_duration=self._max_duration_spin.value(),
        )

        subtitle = SubtitleSettings(
            default_mode=self._subtitle_mode_combo.currentData() or "speech",
            whisper_model=self._whisper_model_combo.currentData() or "small",
            output_format=self._subtitle_format_combo.currentData() or "srt",
            language=self._language_combo.currentData() or "auto",
        )

        ui = UISettings(
            minimize_to_tray=self._minimize_to_tray_check.isChecked(),
            show_preview=self._show_preview_check.isChecked(),
            confirm_on_close=self._confirm_on_close_check.isChecked(),
            window_geometry=self._settings.ui.window_geometry,
        )

        return AppSettings(
            recording=recording,
            subtitle=subtitle,
            ui=ui,
            version=self._settings.version,
        )

    # ── Helpers ──────────────────────────────────────────

    def _browse_output_folder(self) -> None:
        current = self._output_folder_edit.text() or "~/Videos"
        folder = QFileDialog.getExistingDirectory(
            self,
            "選擇輸出資料夾",
            str(Path(current).expanduser()),
        )
        if folder:
            self._output_folder_edit.setText(folder)

    def _restore_defaults(self) -> None:
        defaults = AppSettings()
        defaults.ui.window_geometry = self._settings.ui.window_geometry
        self._settings = defaults
        self._load_settings()

    @staticmethod
    def _set_combo_by_data(combo: QComboBox, value: str) -> None:
        for i in range(combo.count()):
            if combo.itemData(i) == value:
                combo.setCurrentIndex(i)
                return
        # Editable combo: set text directly
        combo.setCurrentText(value)
