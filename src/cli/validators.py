"""
CLI 參數驗證器

參考：data-model.md §1 Validation Rules
"""

from __future__ import annotations

import os
import re
from pathlib import Path

from src.lib.errors import ValidationError


def validate_display(display: str) -> str:
    """
    驗證 X11 顯示器標識符

    Args:
        display: X11 顯示器標識符（如 ':0.0'）

    Returns:
        驗證通過的顯示器標識符

    Raises:
        ValidationError: 格式不正確時
    """
    # 基本格式檢查：應該是 :數字.數字 或 :數字
    pattern = r"^:\d+(\.\d+)?$"
    if not re.match(pattern, display):
        raise ValidationError(
            f"無效的 X11 顯示器標識符: {display}\n"
            "格式應為 :數字 或 :數字.數字（例如 :0 或 :0.0）"
        )
    return display


def validate_fps(fps: int) -> int:
    """
    驗證幀率

    Args:
        fps: 幀率值

    Returns:
        驗證通過的幀率值

    Raises:
        ValidationError: 超出範圍時
    """
    if not (1 <= fps <= 60):
        raise ValidationError(f"FPS 必須在 1-60 之間，目前值: {fps}")
    return fps


def validate_resolution(resolution: str) -> tuple[int, int]:
    """
    驗證並解析解析度

    Args:
        resolution: 解析度字串（如 '1280x720'）

    Returns:
        (寬度, 高度) 元組

    Raises:
        ValidationError: 格式不正確或超出範圍時
    """
    # 解析格式
    pattern = r"^(\d+)x(\d+)$"
    match = re.match(pattern, resolution)
    if not match:
        raise ValidationError(
            f"無效的解析度格式: {resolution}\n"
            "格式應為 WIDTHxHEIGHT（例如 1280x720）"
        )

    width = int(match.group(1))
    height = int(match.group(2))

    # 驗證範圍
    errors: list[str] = []
    if not (320 <= width <= 3840):
        errors.append(f"寬度必須在 320-3840 之間，目前值: {width}")
    if not (240 <= height <= 2160):
        errors.append(f"高度必須在 240-2160 之間，目前值: {height}")

    if errors:
        raise ValidationError("解析度驗證失敗:\n" + "\n".join(f"  - {e}" for e in errors))

    return width, height


def validate_duration(duration: int) -> int:
    """
    驗證錄製時長

    Args:
        duration: 時長（秒）

    Returns:
        驗證通過的時長值

    Raises:
        ValidationError: 超出範圍時
    """
    if not (1 <= duration <= 1800):
        raise ValidationError(f"錄製時長必須在 1-1800 秒之間，目前值: {duration}")
    return duration


def validate_output_path(path: str, extension: str = ".mp4") -> Path:
    """
    驗證輸出路徑

    Args:
        path: 輸出路徑字串
        extension: 預期的副檔名（預設 .mp4）

    Returns:
        驗證通過的 Path 物件

    Raises:
        ValidationError: 路徑無效或副檔名不正確時
    """
    output_path = Path(path)

    # 檢查副檔名
    if extension and not str(output_path).lower().endswith(extension.lower()):
        raise ValidationError(f"輸出檔案必須以 {extension} 結尾: {path}")

    # 檢查父目錄存在且可寫入
    output_dir = output_path.parent
    if output_dir and str(output_dir) != ".":
        if not output_dir.exists():
            raise ValidationError(f"輸出目錄不存在: {output_dir}")
        if not os.access(output_dir, os.W_OK):
            raise ValidationError(f"輸出目錄無寫入權限: {output_dir}")

    return output_path


def validate_input_file(path: str, extensions: list[str] | None = None) -> Path:
    """
    驗證輸入檔案路徑

    Args:
        path: 輸入路徑字串
        extensions: 允許的副檔名列表（可選）

    Returns:
        驗證通過的 Path 物件

    Raises:
        ValidationError: 檔案不存在或副檔名不正確時
    """
    input_path = Path(path)

    # 檢查檔案存在
    if not input_path.exists():
        raise ValidationError(f"檔案不存在: {path}")

    # 檢查是否為檔案
    if not input_path.is_file():
        raise ValidationError(f"路徑不是檔案: {path}")

    # 檢查副檔名
    if extensions:
        ext = input_path.suffix.lower()
        allowed = [e.lower() if e.startswith(".") else f".{e.lower()}" for e in extensions]
        if ext not in allowed:
            raise ValidationError(
                f"不支援的檔案格式: {ext}\n"
                f"支援的格式: {', '.join(allowed)}"
            )

    return input_path


def validate_model(model: str) -> str:
    """
    驗證 Whisper 模型名稱

    Args:
        model: 模型名稱

    Returns:
        驗證通過的模型名稱

    Raises:
        ValidationError: 模型名稱無效時
    """
    from src.lib.whisper import SUPPORTED_MODELS

    if model not in SUPPORTED_MODELS:
        raise ValidationError(
            f"不支援的模型: {model}\n"
            f"支援的模型: {', '.join(SUPPORTED_MODELS)}"
        )
    return model
