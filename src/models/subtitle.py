"""
字幕相關資料模型

參考：data-model.md §3-4 SubtitleEvent, SubtitleTrack
      research.md §4 字幕格式實作
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path

from src.lib.errors import ValidationError


class SubtitleFormat(Enum):
    """字幕格式"""

    SRT = "srt"
    ASS = "ass"


class MergeMode(Enum):
    """字幕合併模式"""

    SOFT = "soft"  # 外部字幕軌道
    HARD = "hard"  # 燒入影片


class SubtitleMode(Enum):
    """字幕生成模式"""

    FLOW = "flow"      # 基於步驟檔案
    SPEECH = "speech"  # 基於語音辨識


@dataclass
class SubtitleEvent:
    """
    單一字幕項目

    Attributes:
        index: 字幕序號（從 1 開始）
        start: 開始時間（秒）
        end: 結束時間（秒）
        text: 字幕文字
    """

    index: int
    start: float
    end: float
    text: str

    def __post_init__(self) -> None:
        """驗證字幕事件"""
        self._validate()

    def _validate(self) -> None:
        """
        驗證字幕事件參數

        Raises:
            ValidationError: 參數驗證失敗時
        """
        errors: list[str] = []

        if self.index < 1:
            errors.append(f"index 必須 >= 1，目前值: {self.index}")

        if self.start < 0:
            errors.append(f"start 必須 >= 0，目前值: {self.start}")

        if self.end <= self.start:
            errors.append(f"end ({self.end}) 必須大於 start ({self.start})")

        if not self.text or not self.text.strip():
            errors.append("text 不可為空字串")

        if errors:
            raise ValidationError(
                f"字幕事件 #{self.index} 驗證失敗:\n" + "\n".join(f"  - {e}" for e in errors)
            )

    @property
    def duration(self) -> float:
        """取得字幕持續時間（秒）"""
        return self.end - self.start


@dataclass
class SubtitleTrack:
    """
    字幕軌道

    Attributes:
        events: 字幕事件列表（按時間排序）
        format: 輸出格式（SRT/ASS）
        language: 語言代碼（如 'zh', 'en'）
    """

    events: list[SubtitleEvent] = field(default_factory=list)
    format: SubtitleFormat = SubtitleFormat.SRT
    language: str | None = None

    def __post_init__(self) -> None:
        """驗證字幕軌道"""
        self._validate()

    def _validate(self) -> None:
        """
        驗證字幕軌道

        Raises:
            ValidationError: 參數驗證失敗時
        """
        if not self.events:
            # 允許空軌道（可能之後會加入事件）
            return

        errors: list[str] = []

        # 檢查是否按 start 時間排序
        for i in range(1, len(self.events)):
            if self.events[i].start < self.events[i - 1].start:
                errors.append(
                    f"事件未按時間排序: 事件 #{self.events[i].index} "
                    f"(start={self.events[i].start}) 在事件 "
                    f"#{self.events[i-1].index} (start={self.events[i-1].start}) 之前"
                )

        # 檢查相鄰事件是否重疊
        for i in range(1, len(self.events)):
            if self.events[i].start < self.events[i - 1].end:
                errors.append(
                    f"事件重疊: 事件 #{self.events[i-1].index} "
                    f"(end={self.events[i-1].end}) 與事件 "
                    f"#{self.events[i].index} (start={self.events[i].start})"
                )

        if errors:
            raise ValidationError("字幕軌道驗證失敗:\n" + "\n".join(f"  - {e}" for e in errors))

    def add_event(self, event: SubtitleEvent) -> None:
        """
        新增字幕事件

        Args:
            event: 要新增的字幕事件
        """
        self.events.append(event)

    def to_srt(self) -> str:
        """
        轉換為 SRT 格式字串

        Returns:
            SRT 格式的字幕內容
        """
        lines: list[str] = []
        for event in self.events:
            lines.append(str(event.index))
            lines.append(f"{_format_srt_time(event.start)} --> {_format_srt_time(event.end)}")
            lines.append(event.text)
            lines.append("")  # 空行分隔
        return "\n".join(lines)

    def to_ass(self) -> str:
        """
        轉換為 ASS 格式字串

        Returns:
            ASS 格式的字幕內容
        """
        header = """[Script Info]
Title: Generated Subtitles
ScriptType: v4.00+
PlayResX: 1280
PlayResY: 720

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,Arial,20,&H00FFFFFF,&H000000FF,&H00000000,&H80000000,0,0,0,0,100,100,0,0,1,2,1,2,10,10,10,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
        lines = [header.strip()]
        for event in self.events:
            start = _format_ass_time(event.start)
            end = _format_ass_time(event.end)
            # 將換行符轉換為 ASS 格式的 \N
            text = event.text.replace("\n", "\\N")
            lines.append(f"Dialogue: 0,{start},{end},Default,,0,0,0,,{text}")

        return "\n".join(lines)

    def save(self, path: Path) -> None:
        """
        儲存字幕到檔案

        Args:
            path: 輸出檔案路徑
        """
        # 根據副檔名決定格式
        ext = path.suffix.lower()
        if ext == ".ass":
            content = self.to_ass()
        else:
            content = self.to_srt()

        path.write_text(content, encoding="utf-8")


def _format_srt_time(seconds: float) -> str:
    """
    將秒數轉換為 SRT 時間格式（HH:MM:SS,mmm）

    Args:
        seconds: 秒數

    Returns:
        SRT 時間格式字串
    """
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    millis = int((seconds % 1) * 1000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"


def _format_ass_time(seconds: float) -> str:
    """
    將秒數轉換為 ASS 時間格式（H:MM:SS.cc）

    Args:
        seconds: 秒數

    Returns:
        ASS 時間格式字串
    """
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    centis = int((seconds % 1) * 100)
    return f"{hours}:{minutes:02d}:{secs:02d}.{centis:02d}"
