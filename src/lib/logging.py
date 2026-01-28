"""
日誌與輸出管理

提供統一的日誌輸出介面，支援 verbose/quiet 模式。
"""

from __future__ import annotations

import sys
from contextlib import contextmanager
from enum import Enum
from typing import Iterator


class LogLevel(Enum):
    """日誌等級"""

    QUIET = 0    # 僅輸出錯誤
    NORMAL = 1   # 預設等級
    VERBOSE = 2  # 詳細輸出


class Logger:
    """
    日誌輸出器

    支援 verbose/quiet 模式的統一日誌介面。
    """

    _instance: Logger | None = None
    _level: LogLevel = LogLevel.NORMAL

    def __new__(cls) -> Logger:
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    @classmethod
    def set_level(cls, level: LogLevel) -> None:
        """設定日誌等級"""
        cls._level = level

    @classmethod
    def set_verbose(cls, verbose: bool) -> None:
        """設定詳細模式"""
        if verbose:
            cls._level = LogLevel.VERBOSE

    @classmethod
    def set_quiet(cls, quiet: bool) -> None:
        """設定靜默模式"""
        if quiet:
            cls._level = LogLevel.QUIET

    @classmethod
    def configure(cls, verbose: bool = False, quiet: bool = False) -> None:
        """
        配置日誌等級

        Args:
            verbose: 是否啟用詳細模式
            quiet: 是否啟用靜默模式（優先於 verbose）
        """
        if quiet:
            cls._level = LogLevel.QUIET
        elif verbose:
            cls._level = LogLevel.VERBOSE
        else:
            cls._level = LogLevel.NORMAL

    @classmethod
    def info(cls, message: str) -> None:
        """輸出一般訊息（NORMAL 以上等級）"""
        if cls._level.value >= LogLevel.NORMAL.value:
            print(message)

    @classmethod
    def verbose(cls, message: str) -> None:
        """輸出詳細訊息（僅 VERBOSE 等級）"""
        if cls._level.value >= LogLevel.VERBOSE.value:
            print(f"  {message}")

    @classmethod
    def error(cls, message: str) -> None:
        """輸出錯誤訊息（所有等級）"""
        print(message, file=sys.stderr)

    @classmethod
    def success(cls, message: str) -> None:
        """輸出成功訊息（NORMAL 以上等級）"""
        if cls._level.value >= LogLevel.NORMAL.value:
            print(message)

    @classmethod
    def step(cls, step_num: int, total: int, message: str) -> None:
        """輸出步驟訊息（NORMAL 以上等級）"""
        if cls._level.value >= LogLevel.NORMAL.value:
            print(f"[{step_num}/{total}] {message}")

    @classmethod
    def is_quiet(cls) -> bool:
        """檢查是否為靜默模式"""
        return cls._level == LogLevel.QUIET

    @classmethod
    def is_verbose(cls) -> bool:
        """檢查是否為詳細模式"""
        return cls._level == LogLevel.VERBOSE


# 便利函式
def info(message: str) -> None:
    """輸出一般訊息"""
    Logger.info(message)


def verbose(message: str) -> None:
    """輸出詳細訊息"""
    Logger.verbose(message)


def error(message: str) -> None:
    """輸出錯誤訊息"""
    Logger.error(message)


def success(message: str) -> None:
    """輸出成功訊息"""
    Logger.success(message)


def step(step_num: int, total: int, message: str) -> None:
    """輸出步驟訊息"""
    Logger.step(step_num, total, message)


def configure(verbose: bool = False, quiet: bool = False) -> None:
    """配置日誌等級"""
    Logger.configure(verbose, quiet)


@contextmanager
def progress_context(message: str) -> Iterator[None]:
    """
    進度上下文管理器

    用於長時間運行的操作，顯示開始和完成訊息。

    Args:
        message: 操作描述

    Example:
        with progress_context("處理影片"):
            # 長時間操作
            pass
    """
    Logger.info(f"{message}...")
    try:
        yield
    finally:
        pass  # 完成訊息由呼叫者處理
