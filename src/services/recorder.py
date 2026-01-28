"""
螢幕錄製服務

提供螢幕錄製功能，支援 SIGINT/SIGTERM 訊號處理。
參考：research.md §1 FFmpeg X11 螢幕錄製
"""

from __future__ import annotations

import os
import signal
import subprocess
import threading
from datetime import datetime
from pathlib import Path
from typing import TYPE_CHECKING

from src.lib.errors import FFmpegError, FileAccessError, RecordingError
from src.models.recording import Recording, RecordingConfig, RecordingState

if TYPE_CHECKING:
    from types import FrameType


class ScreenRecorder:
    """
    螢幕錄製器

    支援 SIGINT/SIGTERM 訊號處理以優雅停止錄製。
    """

    def __init__(self) -> None:
        self._process: subprocess.Popen[bytes] | None = None
        self._recording: Recording | None = None
        self._stop_event = threading.Event()
        self._original_sigint_handler: signal.Handlers | None = None
        self._original_sigterm_handler: signal.Handlers | None = None

    def _get_ffmpeg_path(self) -> str:
        """取得 FFmpeg 執行檔路徑"""
        return os.environ.get("RECORD_AI_FFMPEG_PATH", "ffmpeg")

    def _signal_handler(self, signum: int, frame: FrameType | None) -> None:
        """處理中斷訊號"""
        self._stop_event.set()
        if self._process:
            # 發送 'q' 給 FFmpeg 以優雅停止
            try:
                self._process.stdin.write(b"q")  # type: ignore
                self._process.stdin.flush()  # type: ignore
            except (BrokenPipeError, OSError):
                # 如果管道已關閉，直接終止程序
                self._process.terminate()

    def _setup_signal_handlers(self) -> None:
        """設定訊號處理器"""
        self._original_sigint_handler = signal.signal(signal.SIGINT, self._signal_handler)
        self._original_sigterm_handler = signal.signal(signal.SIGTERM, self._signal_handler)

    def _restore_signal_handlers(self) -> None:
        """還原原本的訊號處理器"""
        if self._original_sigint_handler is not None:
            signal.signal(signal.SIGINT, self._original_sigint_handler)
        if self._original_sigterm_handler is not None:
            signal.signal(signal.SIGTERM, self._original_sigterm_handler)

    def start_recording(self, config: RecordingConfig) -> Recording:
        """
        開始錄製

        Args:
            config: 錄製配置

        Returns:
            Recording 物件（狀態為 RECORDING）

        Raises:
            FileAccessError: 輸出目錄無法存取時
            FFmpegError: FFmpeg 啟動失敗時
        """
        output_path = config.output_path

        # 驗證輸出目錄可寫入
        output_dir = output_path.parent
        if not output_dir.exists():
            raise FileAccessError(f"輸出目錄不存在: {output_dir}")
        if not os.access(output_dir, os.W_OK):
            raise FileAccessError(f"輸出目錄無寫入權限: {output_dir}")

        # 建構 FFmpeg 命令
        ffmpeg_path = self._get_ffmpeg_path()
        cmd = [
            ffmpeg_path,
            "-y",  # 覆寫輸出檔案
            "-f", "x11grab",
            "-video_size", f"{config.width}x{config.height}",
            "-framerate", str(config.fps),
            "-i", config.display,
        ]

        # 加入音訊錄製（如果啟用）
        if config.audio_enabled:
            cmd.extend([
                "-f", "pulse",
                "-i", "default",
            ])

        # 視訊編碼設定
        cmd.extend([
            "-c:v", "libx264",
            "-preset", "ultrafast",
            "-crf", "23",
        ])

        # 音訊編碼設定（如果啟用）
        if config.audio_enabled:
            cmd.extend([
                "-c:a", "aac",
                "-b:a", "128k",
            ])

        # 最大錄製時間
        cmd.extend([
            "-t", str(config.max_duration),
        ])

        # 輸出檔案
        cmd.append(str(output_path))

        # 設定訊號處理器
        self._setup_signal_handlers()

        try:
            self._process = subprocess.Popen(
                cmd,
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
            )
        except FileNotFoundError:
            self._restore_signal_handlers()
            raise FFmpegError(
                f"找不到 FFmpeg 執行檔: {ffmpeg_path}\n"
                "請安裝 FFmpeg 或設定 RECORD_AI_FFMPEG_PATH 環境變數"
            )
        except OSError as e:
            self._restore_signal_handlers()
            raise FFmpegError(f"無法啟動 FFmpeg: {e}")

        # 建立 Recording 物件
        self._recording = Recording(
            video_path=output_path,
            duration=0.0,
            config=config,
            state=RecordingState.RECORDING,
        )

        return self._recording

    def stop_recording(self) -> Recording:
        """
        停止錄製

        Returns:
            完成的 Recording 物件

        Raises:
            RecordingError: 沒有進行中的錄製時
            FFmpegError: FFmpeg 執行失敗時
        """
        if self._process is None or self._recording is None:
            raise RecordingError("沒有進行中的錄製")

        # 發送 'q' 給 FFmpeg 以優雅停止
        try:
            self._process.stdin.write(b"q")  # type: ignore
            self._process.stdin.flush()  # type: ignore
        except (BrokenPipeError, OSError):
            pass

        # 等待程序結束
        try:
            stdout, stderr = self._process.communicate(timeout=10)
        except subprocess.TimeoutExpired:
            self._process.kill()
            stdout, stderr = self._process.communicate()

        # 還原訊號處理器
        self._restore_signal_handlers()

        # 更新錄製狀態
        if self._process.returncode != 0 and not self._stop_event.is_set():
            self._recording.state = RecordingState.FAILED
            raise FFmpegError(
                f"FFmpeg 執行失敗（返回代碼 {self._process.returncode}）\n"
                f"stderr: {stderr.decode('utf-8', errors='replace')}"
            )

        self._recording.state = RecordingState.COMPLETED
        self._recording.created_at = datetime.now()

        # 取得實際錄製時長（從檔案元資料）
        if self._recording.video_path.exists():
            self._recording.duration = self._get_video_duration(self._recording.video_path)

        return self._recording

    def wait_for_recording(self) -> Recording:
        """
        等待錄製完成（到達時間限制或使用者中斷）

        Returns:
            完成的 Recording 物件
        """
        if self._process is None or self._recording is None:
            raise RecordingError("沒有進行中的錄製")

        # 等待程序結束
        stdout, stderr = self._process.communicate()

        # 還原訊號處理器
        self._restore_signal_handlers()

        # 檢查是否被訊號中斷
        was_interrupted = self._stop_event.is_set()

        # 更新錄製狀態
        if self._process.returncode != 0 and not was_interrupted:
            self._recording.state = RecordingState.FAILED
            raise FFmpegError(
                f"FFmpeg 執行失敗（返回代碼 {self._process.returncode}）\n"
                f"stderr: {stderr.decode('utf-8', errors='replace')}"
            )

        self._recording.state = RecordingState.COMPLETED
        self._recording.created_at = datetime.now()

        # 取得實際錄製時長
        if self._recording.video_path.exists():
            self._recording.duration = self._get_video_duration(self._recording.video_path)

        return self._recording

    def _get_video_duration(self, video_path: Path) -> float:
        """
        取得影片時長

        Args:
            video_path: 影片檔案路徑

        Returns:
            影片時長（秒），如果無法取得則返回 0.0
        """
        ffmpeg_path = self._get_ffmpeg_path()
        # 使用 ffprobe（如果可用）或 ffmpeg 取得時長
        ffprobe_path = ffmpeg_path.replace("ffmpeg", "ffprobe")

        try:
            result = subprocess.run(
                [
                    ffprobe_path,
                    "-v", "error",
                    "-show_entries", "format=duration",
                    "-of", "default=noprint_wrappers=1:nokey=1",
                    str(video_path),
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            if result.returncode == 0:
                return float(result.stdout.strip())
        except (FileNotFoundError, ValueError, OSError):
            pass

        return 0.0

    @property
    def is_recording(self) -> bool:
        """檢查是否正在錄製"""
        return self._process is not None and self._process.poll() is None

    @property
    def was_interrupted(self) -> bool:
        """檢查錄製是否被中斷"""
        return self._stop_event.is_set()


def start_recording(config: RecordingConfig) -> tuple[ScreenRecorder, Recording]:
    """
    開始螢幕錄製（便利函式）

    Args:
        config: 錄製配置

    Returns:
        (ScreenRecorder, Recording) 元組
    """
    recorder = ScreenRecorder()
    recording = recorder.start_recording(config)
    return recorder, recording


def stop_recording(recorder: ScreenRecorder) -> Recording:
    """
    停止螢幕錄製（便利函式）

    Args:
        recorder: 錄製器實例

    Returns:
        完成的 Recording 物件
    """
    return recorder.stop_recording()
