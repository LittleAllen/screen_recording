"""
Speech-based 字幕生成服務

使用 Whisper 從影片音訊生成字幕。
參考：data-model.md Data Flow - Speech-Based Subtitle Generation
      research.md §2 Whisper 本機端模型選擇
"""

from __future__ import annotations

from pathlib import Path

from src.lib.errors import FileAccessError, WhisperError
from src.lib.ffmpeg import extract_audio
from src.lib.whisper import load_model, transcribe, DEFAULT_MODEL
from src.models.subtitle import SubtitleEvent, SubtitleFormat, SubtitleTrack


def generate_from_audio(
    video_path: Path,
    model_name: str = DEFAULT_MODEL,
    language: str | None = None,
    subtitle_format: SubtitleFormat = SubtitleFormat.SRT,
) -> tuple[SubtitleTrack, str | None]:
    """
    從影片音訊生成字幕

    Args:
        video_path: 影片檔案路徑
        model_name: Whisper 模型名稱
        language: 語言代碼（None 表示自動偵測）
        subtitle_format: 輸出字幕格式

    Returns:
        (字幕軌道, 偵測到的語言) 元組

    Raises:
        FileAccessError: 檔案不存在時
        WhisperError: Whisper 處理失敗時
    """
    if not video_path.exists():
        raise FileAccessError(f"影片檔案不存在: {video_path}")

    # 1. 提取音訊（Whisper 相容格式）
    audio_path = video_path.with_suffix(".wav")
    try:
        extract_audio(video_path, audio_path, whisper_compatible=True)
    except Exception as e:
        raise WhisperError(f"音訊提取失敗: {e}")

    try:
        # 2. 載入模型
        model = load_model(model_name)

        # 3. 執行轉錄
        segments = transcribe(
            audio_path=audio_path,
            model=model,
            language=language,
        )

        # 4. 轉換為字幕軌道
        events: list[SubtitleEvent] = []
        for i, seg in enumerate(segments, start=1):
            event = SubtitleEvent(
                index=i,
                start=seg.start,
                end=seg.end,
                text=seg.text,
            )
            events.append(event)

        # 取得偵測到的語言
        detected_language: str | None = None
        # Whisper 會在 transcribe 時偵測語言，但我們的包裝器沒有返回
        # 如果使用者指定了語言，就使用指定的
        if language:
            detected_language = language

        track = SubtitleTrack(
            events=events,
            format=subtitle_format,
            language=detected_language,
        )

        return track, detected_language

    finally:
        # 清理暫存音訊檔案
        if audio_path.exists():
            try:
                audio_path.unlink()
            except OSError:
                pass
