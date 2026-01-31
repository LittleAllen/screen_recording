"""
字幕生成控制器

封裝字幕生成操作，供 GUI 呼叫。在背景執行緒中執行。
參考：contracts/gui-contract.md §3 SubtitleController
"""

from __future__ import annotations

import logging
from pathlib import Path

from PySide6.QtCore import QObject, QThread, Signal

from src.models.subtitle import SubtitleFormat, SubtitleMode

logger = logging.getLogger("record_ai.gui.subtitle")


class _SubtitleWorker(QObject):
    """字幕生成背景工作"""

    progress = Signal(float, str)
    completed = Signal(object)  # Path
    failed = Signal(str)

    def __init__(
        self,
        mode: SubtitleMode,
        video_path: Path | None,
        steps_path: Path | None,
        output_path: Path,
        subtitle_format: SubtitleFormat,
        model_name: str,
        language: str | None,
    ) -> None:
        super().__init__()
        self._mode = mode
        self._video_path = video_path
        self._steps_path = steps_path
        self._output_path = output_path
        self._subtitle_format = subtitle_format
        self._model_name = model_name
        self._language = language
        self._cancelled = False

    def cancel(self) -> None:
        self._cancelled = True

    def run(self) -> None:
        """執行字幕生成（在背景執行緒中呼叫）"""
        try:
            if self._mode == SubtitleMode.SPEECH:
                self._run_speech()
            else:
                self._run_flow()
        except Exception as e:
            if not self._cancelled:
                self.failed.emit(str(e))

    def _run_speech(self) -> None:
        from src.services.subtitle_stt import generate_from_audio

        self.progress.emit(0.1, "正在提取音訊...")

        if self._cancelled:
            return

        self.progress.emit(0.3, "正在載入 Whisper 模型...")

        track, _ = generate_from_audio(
            video_path=self._video_path,
            model_name=self._model_name,
            language=self._language if self._language != "auto" else None,
            subtitle_format=self._subtitle_format,
        )

        if self._cancelled:
            return

        self.progress.emit(0.9, "正在儲存字幕檔案...")
        track.save(self._output_path)

        self.progress.emit(1.0, "完成")
        self.completed.emit(self._output_path)

    def _run_flow(self) -> None:
        from src.services.subtitle_flow import generate_from_steps_file

        self.progress.emit(0.2, "正在解析步驟檔案...")

        if self._cancelled:
            return

        track = generate_from_steps_file(
            steps_path=self._steps_path,
            subtitle_format=self._subtitle_format,
        )

        if self._cancelled:
            return

        self.progress.emit(0.8, "正在儲存字幕檔案...")
        track.save(self._output_path)

        self.progress.emit(1.0, "完成")
        self.completed.emit(self._output_path)


class SubtitleController(QObject):
    """字幕生成控制器"""

    generation_started = Signal()
    generation_progress = Signal(float, str)
    generation_completed = Signal(object)  # Path
    generation_failed = Signal(str)

    def __init__(self, parent: QObject | None = None) -> None:
        super().__init__(parent)
        self._worker: _SubtitleWorker | None = None
        self._thread: QThread | None = None

    @property
    def is_generating(self) -> bool:
        return self._thread is not None and self._thread.isRunning()

    def generate_speech(
        self,
        video_path: Path,
        output_path: Path,
        subtitle_format: SubtitleFormat = SubtitleFormat.SRT,
        model_name: str = "small",
        language: str | None = None,
    ) -> None:
        """語音式字幕生成（非同步）"""
        self._start_worker(
            mode=SubtitleMode.SPEECH,
            video_path=video_path,
            steps_path=None,
            output_path=output_path,
            subtitle_format=subtitle_format,
            model_name=model_name,
            language=language,
        )

    def generate_flow(
        self,
        steps_path: Path,
        output_path: Path,
        subtitle_format: SubtitleFormat = SubtitleFormat.SRT,
    ) -> None:
        """流程式字幕生成（非同步）"""
        self._start_worker(
            mode=SubtitleMode.FLOW,
            video_path=None,
            steps_path=steps_path,
            output_path=output_path,
            subtitle_format=subtitle_format,
            model_name="small",
            language=None,
        )

    def cancel(self) -> None:
        """取消進行中的生成"""
        if self._worker:
            self._worker.cancel()
        self._cleanup()

    def _start_worker(
        self,
        mode: SubtitleMode,
        video_path: Path | None,
        steps_path: Path | None,
        output_path: Path,
        subtitle_format: SubtitleFormat,
        model_name: str,
        language: str | None,
    ) -> None:
        if self.is_generating:
            self.generation_failed.emit("已有字幕生成工作進行中")
            return

        self._thread = QThread()
        self._worker = _SubtitleWorker(
            mode=mode,
            video_path=video_path,
            steps_path=steps_path,
            output_path=output_path,
            subtitle_format=subtitle_format,
            model_name=model_name,
            language=language,
        )
        self._worker.moveToThread(self._thread)

        self._thread.started.connect(self._worker.run)
        self._worker.progress.connect(self._on_progress)
        self._worker.completed.connect(self._on_completed)
        self._worker.failed.connect(self._on_failed)

        self._thread.start()
        logger.info("字幕生成開始: mode=%s", mode)
        self.generation_started.emit()

    def _on_progress(self, value: float, status: str) -> None:
        self.generation_progress.emit(value, status)

    def _on_completed(self, output_path: Path) -> None:
        logger.info("字幕生成完成: %s", output_path)
        self._cleanup()
        self.generation_completed.emit(output_path)

    def _on_failed(self, error: str) -> None:
        logger.error("字幕生成失敗: %s", error)
        self._cleanup()
        self.generation_failed.emit(error)

    def _cleanup(self) -> None:
        if self._thread and self._thread.isRunning():
            self._thread.quit()
            self._thread.wait(5000)
        self._thread = None
        self._worker = None
