"""
進度指示器

提供長時間運行操作的進度顯示。
"""

from __future__ import annotations

import sys
import threading
import time
from contextlib import contextmanager
from typing import Iterator

from src.lib.logging import Logger


class Spinner:
    """
    旋轉指示器

    在長時間運行的操作期間顯示旋轉動畫。
    """

    FRAMES = ["⠋", "⠙", "⠹", "⠸", "⠼", "⠴", "⠦", "⠧", "⠇", "⠏"]
    INTERVAL = 0.1

    def __init__(self, message: str = "") -> None:
        self._message = message
        self._running = False
        self._thread: threading.Thread | None = None
        self._frame_index = 0

    def _spin(self) -> None:
        """旋轉動畫執行緒"""
        while self._running:
            if not Logger.is_quiet():
                frame = self.FRAMES[self._frame_index]
                sys.stdout.write(f"\r{frame} {self._message}")
                sys.stdout.flush()
                self._frame_index = (self._frame_index + 1) % len(self.FRAMES)
            time.sleep(self.INTERVAL)

    def start(self) -> None:
        """開始旋轉動畫"""
        if self._running:
            return
        self._running = True
        self._thread = threading.Thread(target=self._spin, daemon=True)
        self._thread.start()

    def stop(self, final_message: str | None = None) -> None:
        """
        停止旋轉動畫

        Args:
            final_message: 完成後顯示的訊息
        """
        self._running = False
        if self._thread:
            self._thread.join(timeout=0.5)
            self._thread = None

        if not Logger.is_quiet():
            # 清除旋轉行
            sys.stdout.write("\r" + " " * (len(self._message) + 3) + "\r")
            if final_message:
                sys.stdout.write(f"{final_message}\n")
            sys.stdout.flush()

    def update(self, message: str) -> None:
        """更新訊息"""
        self._message = message


class ProgressBar:
    """
    進度條

    顯示操作完成百分比。
    """

    WIDTH = 30

    def __init__(self, total: int, message: str = "") -> None:
        self._total = total
        self._current = 0
        self._message = message

    def update(self, current: int | None = None, increment: int = 1) -> None:
        """
        更新進度

        Args:
            current: 設定目前進度值
            increment: 增加進度值（當 current 為 None 時使用）
        """
        if current is not None:
            self._current = current
        else:
            self._current += increment

        if Logger.is_quiet():
            return

        # 計算進度
        progress = min(self._current / self._total, 1.0) if self._total > 0 else 0
        filled = int(self.WIDTH * progress)
        empty = self.WIDTH - filled

        # 顯示進度條
        bar = "█" * filled + "░" * empty
        percent = int(progress * 100)
        sys.stdout.write(f"\r{self._message} [{bar}] {percent}%")
        sys.stdout.flush()

    def finish(self, message: str | None = None) -> None:
        """完成進度條"""
        if not Logger.is_quiet():
            sys.stdout.write("\n")
            if message:
                print(message)
            sys.stdout.flush()


@contextmanager
def spinner(message: str) -> Iterator[Spinner]:
    """
    旋轉指示器上下文管理器

    Args:
        message: 顯示的訊息

    Example:
        with spinner("處理中") as s:
            # 長時間操作
            s.update("處理階段 2")
    """
    s = Spinner(message)
    s.start()
    try:
        yield s
    finally:
        s.stop()


@contextmanager
def progress_bar(total: int, message: str = "") -> Iterator[ProgressBar]:
    """
    進度條上下文管理器

    Args:
        total: 總項目數
        message: 顯示的訊息

    Example:
        with progress_bar(100, "處理檔案") as bar:
            for i in range(100):
                # 處理
                bar.update()
    """
    bar = ProgressBar(total, message)
    try:
        yield bar
    finally:
        bar.finish()


def show_recording_status(duration: int, elapsed: float) -> None:
    """
    顯示錄製狀態

    Args:
        duration: 最大錄製時間（秒）
        elapsed: 已錄製時間（秒）
    """
    if Logger.is_quiet():
        return

    remaining = max(0, duration - elapsed)
    elapsed_str = _format_time(elapsed)
    remaining_str = _format_time(remaining)

    sys.stdout.write(f"\r錄製中: {elapsed_str} (剩餘: {remaining_str})")
    sys.stdout.flush()


def _format_time(seconds: float) -> str:
    """格式化時間為 MM:SS"""
    minutes = int(seconds // 60)
    secs = int(seconds % 60)
    return f"{minutes:02d}:{secs:02d}"
