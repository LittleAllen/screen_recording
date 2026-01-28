"""
Whisper 模型包裝器

提供語音辨識功能。
參考：research.md §2 Whisper 本機端模型選擇
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from src.lib.errors import WhisperError


@dataclass
class Segment:
    """
    轉錄片段

    Attributes:
        start: 開始時間（秒）
        end: 結束時間（秒）
        text: 轉錄文字
    """

    start: float
    end: float
    text: str


# 支援的模型列表
SUPPORTED_MODELS = ("tiny", "base", "small", "medium", "large")

# 預設模型
DEFAULT_MODEL = "base"


def _get_whisper_device() -> str:
    """取得 Whisper 運算裝置"""
    return os.environ.get("RECORD_AI_WHISPER_DEVICE", "cpu")


def _get_whisper_timeout() -> int:
    """取得 Whisper 超時時間（秒）"""
    timeout_str = os.environ.get("RECORD_AI_WHISPER_TIMEOUT", "600")
    try:
        return int(timeout_str)
    except ValueError:
        return 600


def load_model(model_name: str = DEFAULT_MODEL) -> Any:
    """
    載入 Whisper 模型

    Args:
        model_name: 模型名稱（tiny, base, small, medium, large）

    Returns:
        載入的 Whisper 模型物件

    Raises:
        WhisperError: 模型載入失敗時
    """
    if model_name not in SUPPORTED_MODELS:
        raise WhisperError(
            f"不支援的模型: {model_name}\n"
            f"支援的模型: {', '.join(SUPPORTED_MODELS)}"
        )

    try:
        import whisper
    except ImportError:
        raise WhisperError(
            "無法匯入 whisper 模組\n"
            "請執行: pip install openai-whisper"
        )

    device = _get_whisper_device()

    try:
        model = whisper.load_model(model_name, device=device)
        return model
    except Exception as e:
        raise WhisperError(f"載入模型 '{model_name}' 失敗: {e}")


def transcribe(
    audio_path: Path,
    model: Any | None = None,
    model_name: str = DEFAULT_MODEL,
    language: str | None = None,
) -> list[Segment]:
    """
    轉錄音訊檔案

    Args:
        audio_path: 音訊檔案路徑（建議 16kHz 單聲道 WAV）
        model: 預先載入的模型（如果為 None 則自動載入）
        model_name: 模型名稱（當 model 為 None 時使用）
        language: 語言代碼（如 'zh', 'en'）；None 表示自動偵測

    Returns:
        轉錄片段列表

    Raises:
        WhisperError: 轉錄失敗時
    """
    from src.lib.errors import FileAccessError

    if not audio_path.exists():
        raise FileAccessError(f"音訊檔案不存在: {audio_path}")

    # 如果沒有提供模型，自動載入
    if model is None:
        # 優先使用環境變數指定的模型
        env_model = os.environ.get("RECORD_AI_WHISPER_MODEL")
        if env_model:
            model_name = env_model
        model = load_model(model_name)

    try:
        # 執行轉錄
        # language=None 表示自動偵測語言
        result = model.transcribe(
            str(audio_path),
            language=language,
            verbose=False,
        )
    except Exception as e:
        raise WhisperError(f"轉錄失敗: {e}")

    # 轉換為 Segment 列表
    segments: list[Segment] = []
    for seg in result.get("segments", []):
        segments.append(
            Segment(
                start=float(seg["start"]),
                end=float(seg["end"]),
                text=seg["text"].strip(),
            )
        )

    return segments
