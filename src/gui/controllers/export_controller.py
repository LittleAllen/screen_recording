"""
匯出控制器

封裝影片匯出（合併字幕）操作。在背景執行緒中執行。
參考：contracts/gui-contract.md §4 ExportController
"""

from __future__ import annotations

import logging
from pathlib import Path

from PySide6.QtCore import QObject, QThread, Signal

from src.models.processing import ProcessingJob
from src.models.subtitle import MergeMode

logger = logging.getLogger("record_ai.gui.export")


class _ExportWorker(QObject):
    """匯出背景工作"""

    progress = Signal(float, str)
    completed = Signal(object)  # Path
    failed = Signal(str)

    def __init__(self, job: ProcessingJob) -> None:
        super().__init__()
        self._job = job
        self._cancelled = False

    def cancel(self) -> None:
        self._cancelled = True

    def run(self) -> None:
        """執行匯出（在背景執行緒中呼叫）"""
        try:
            from src.services.merger import merge_subtitles

            mode_label = "硬字幕" if self._job.merge_mode == MergeMode.HARD else "軟字幕"
            self.progress.emit(0.1, f"正在合併{mode_label}...")

            if self._cancelled:
                return

            output = merge_subtitles(self._job)

            if self._cancelled:
                return

            self.progress.emit(1.0, "完成")
            self.completed.emit(output)

        except Exception as e:
            if not self._cancelled:
                self.failed.emit(str(e))


class ExportController(QObject):
    """匯出控制器"""

    export_started = Signal()
    export_progress = Signal(float, str)
    export_completed = Signal(object)  # Path
    export_failed = Signal(str)

    def __init__(self, parent: QObject | None = None) -> None:
        super().__init__(parent)
        self._worker: _ExportWorker | None = None
        self._thread: QThread | None = None

    @property
    def is_exporting(self) -> bool:
        return self._thread is not None and self._thread.isRunning()

    def export(
        self,
        video_path: Path,
        subtitle_path: Path,
        output_path: Path,
        merge_mode: MergeMode,
    ) -> None:
        """匯出影片（非同步）"""
        if self.is_exporting:
            self.export_failed.emit("已有匯出工作進行中")
            return

        job = ProcessingJob(
            video_path=video_path,
            subtitle_path=subtitle_path,
            output_path=output_path,
            merge_mode=merge_mode,
        )

        self._thread = QThread()
        self._worker = _ExportWorker(job)
        self._worker.moveToThread(self._thread)

        self._thread.started.connect(self._worker.run)
        self._worker.progress.connect(self._on_progress)
        self._worker.completed.connect(self._on_completed)
        self._worker.failed.connect(self._on_failed)

        self._thread.start()
        logger.info("匯出開始: %s → %s", job.video_path, job.output_path)
        self.export_started.emit()

    def cancel(self) -> None:
        """取消進行中的匯出"""
        if self._worker:
            self._worker.cancel()
        self._cleanup()

    def _on_progress(self, value: float, status: str) -> None:
        self.export_progress.emit(value, status)

    def _on_completed(self, output_path: Path) -> None:
        logger.info("匯出完成: %s", output_path)
        self._cleanup()
        self.export_completed.emit(output_path)

    def _on_failed(self, error: str) -> None:
        logger.error("匯出失敗: %s", error)
        self._cleanup()
        self.export_failed.emit(error)

    def _cleanup(self) -> None:
        if self._thread and self._thread.isRunning():
            self._thread.quit()
            self._thread.wait(5000)
        self._thread = None
        self._worker = None
