"""
錄製控制器

封裝錄製操作，供 GUI 呼叫。在背景執行緒中執行。
參考：contracts/gui-contract.md §2 RecordingController
"""

from __future__ import annotations

import logging
import shutil
from datetime import datetime
from pathlib import Path

logger = logging.getLogger("record_ai.gui.recording")

from PySide6.QtCore import QObject, QThread, QTimer, Signal

from src.models.recording import Recording, RecordingConfig
from src.services.recorder import ScreenRecorder

MIN_DISK_SPACE_MB = 500


class _RecordingWorker(QObject):
    """錄製背景工作執行緒"""

    stopped = Signal(object)  # Recording
    failed = Signal(str)

    def __init__(self, recorder: ScreenRecorder) -> None:
        super().__init__()
        self._recorder = recorder

    def wait(self) -> None:
        """等待錄製結束（在背景執行緒中呼叫）"""
        try:
            recording = self._recorder.wait_for_recording()
            self.stopped.emit(recording)
        except Exception as e:
            # FR-023: 失敗時檢查是否有部分錄製內容
            if self._recorder._recording and self._recorder._recording.video_path.exists():
                self.stopped.emit(self._recorder._recording)
            else:
                self.failed.emit(str(e))


class RecordingController(QObject):
    """錄製控制器"""

    recording_started = Signal()
    recording_stopped = Signal(object)  # Recording
    recording_failed = Signal(str)
    elapsed_updated = Signal(float)

    def __init__(self, parent: QObject | None = None) -> None:
        super().__init__(parent)
        self._recorder = ScreenRecorder()
        self._worker: _RecordingWorker | None = None
        self._thread: QThread | None = None
        self._start_time: datetime | None = None

        self._timer = QTimer(self)
        self._timer.setInterval(1000)
        self._timer.timeout.connect(self._update_elapsed)

    def start(self, config: RecordingConfig) -> None:
        """開始錄製（非同步）"""
        logger.info("開始錄製: %s", config.output_path)

        # T044: 磁碟空間檢查
        try:
            output_dir = config.output_path.parent
            output_dir.mkdir(parents=True, exist_ok=True)
            usage = shutil.disk_usage(output_dir)
            free_mb = usage.free / (1024 * 1024)
            if free_mb < MIN_DISK_SPACE_MB:
                self.recording_failed.emit(
                    f"磁碟空間不足: 僅剩 {free_mb:.0f} MB，"
                    f"建議至少 {MIN_DISK_SPACE_MB} MB"
                )
                return
        except OSError:
            pass  # 無法檢查時不阻擋錄製

        try:
            self._recorder.start_recording(config)
        except Exception as e:
            self.recording_failed.emit(str(e))
            return

        self._start_time = datetime.now()

        # 啟動背景執行緒等待錄製結束
        self._thread = QThread()
        self._worker = _RecordingWorker(self._recorder)
        self._worker.moveToThread(self._thread)

        self._thread.started.connect(self._worker.wait)
        self._worker.stopped.connect(self._on_stopped)
        self._worker.failed.connect(self._on_failed)

        self._thread.start()
        self._timer.start()
        self.recording_started.emit()

    def stop(self) -> None:
        """停止錄製"""
        try:
            self._recorder.stop_recording()
        except Exception as e:
            # FR-023: 即使 stop 失敗也嘗試保留檔案
            if self._recorder._recording and self._recorder._recording.video_path.exists():
                self._on_stopped(self._recorder._recording)
            else:
                self.recording_failed.emit(str(e))

    @property
    def is_recording(self) -> bool:
        return self._recorder.is_recording

    def _update_elapsed(self) -> None:
        """更新已錄製時間"""
        if self._start_time:
            elapsed = (datetime.now() - self._start_time).total_seconds()
            self.elapsed_updated.emit(elapsed)

    def _on_stopped(self, recording: Recording) -> None:
        """錄製停止回呼"""
        logger.info("錄製完成: %s", recording.video_path)
        self._cleanup()
        self.recording_stopped.emit(recording)

    def _on_failed(self, error: str) -> None:
        """錄製失敗回呼"""
        logger.error("錄製失敗: %s", error)
        self._cleanup()
        self.recording_failed.emit(error)

    def _cleanup(self) -> None:
        """清理資源"""
        self._timer.stop()
        self._start_time = None
        if self._thread and self._thread.isRunning():
            self._thread.quit()
            self._thread.wait(5000)
        self._thread = None
        self._worker = None
