"""
Steps File 資料模型

參考：data-model.md §5 StepsFile
      research.md §7 Steps File JSON Schema
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

from src.lib.errors import FileAccessError, ValidationError


@dataclass
class StepEvent:
    """
    步驟事件

    Attributes:
        start: 開始時間（秒）
        end: 結束時間（秒）
        text: 字幕文字
    """

    start: float
    end: float
    text: str

    def __post_init__(self) -> None:
        """驗證步驟事件"""
        self._validate()

    def _validate(self) -> None:
        """
        驗證步驟事件參數

        Raises:
            ValidationError: 參數驗證失敗時
        """
        errors: list[str] = []

        if self.start < 0:
            errors.append(f"start 必須 >= 0，目前值: {self.start}")

        if self.end <= self.start:
            errors.append(f"end ({self.end}) 必須大於 start ({self.start})")

        if not self.text or not self.text.strip():
            errors.append("text 不可為空字串")

        if errors:
            raise ValidationError(
                f"步驟事件驗證失敗:\n" + "\n".join(f"  - {e}" for e in errors)
            )


@dataclass
class StepsFile:
    """
    Steps File 資料模型

    Attributes:
        events: 步驟事件列表
        source_path: 原始 JSON 檔案路徑
    """

    events: list[StepEvent] = field(default_factory=list)
    source_path: Path | None = None

    def __post_init__(self) -> None:
        """驗證 steps file"""
        self._validate()

    def _validate(self) -> None:
        """
        驗證 steps file

        Raises:
            ValidationError: 參數驗證失敗時
        """
        if not self.events:
            return

        errors: list[str] = []

        # 檢查時間戳是否遞增且不重疊
        for i in range(1, len(self.events)):
            prev = self.events[i - 1]
            curr = self.events[i]

            if curr.start < prev.end:
                errors.append(
                    f"事件重疊或未按順序: 事件 {i} (start={prev.start}, end={prev.end}) "
                    f"與事件 {i+1} (start={curr.start}, end={curr.end})"
                )

        if errors:
            raise ValidationError("Steps file 驗證失敗:\n" + "\n".join(f"  - {e}" for e in errors))

    @classmethod
    def from_json(cls, path: Path) -> StepsFile:
        """
        從 JSON 檔案載入並驗證

        Args:
            path: JSON 檔案路徑

        Returns:
            解析後的 StepsFile 物件

        Raises:
            FileAccessError: 檔案不存在或無法讀取時
            ValidationError: JSON 格式或內容驗證失敗時
        """
        if not path.exists():
            raise FileAccessError(f"Steps file 不存在: {path}")

        try:
            content = path.read_text(encoding="utf-8")
        except OSError as e:
            raise FileAccessError(f"無法讀取 steps file: {path}\n{e}")

        try:
            data = json.loads(content)
        except json.JSONDecodeError as e:
            raise ValidationError(f"Steps file JSON 解析失敗: {path}\n{e}")

        # 驗證 JSON 結構
        if not isinstance(data, dict):
            raise ValidationError(f"Steps file 必須是 JSON 物件: {path}")

        if "events" not in data:
            raise ValidationError(f"Steps file 缺少 'events' 欄位: {path}")

        events_data = data["events"]
        if not isinstance(events_data, list):
            raise ValidationError(f"Steps file 'events' 必須是陣列: {path}")

        if not events_data:
            raise ValidationError(f"Steps file 'events' 不可為空: {path}")

        # 解析事件
        events: list[StepEvent] = []
        for i, event_data in enumerate(events_data):
            if not isinstance(event_data, dict):
                raise ValidationError(f"事件 {i+1} 必須是 JSON 物件: {path}")

            # 檢查必要欄位
            missing_fields = []
            for field_name in ("start", "end", "text"):
                if field_name not in event_data:
                    missing_fields.append(field_name)

            if missing_fields:
                raise ValidationError(
                    f"事件 {i+1} 缺少必要欄位: {', '.join(missing_fields)}: {path}"
                )

            # 驗證欄位類型
            try:
                start = float(event_data["start"])
                end = float(event_data["end"])
            except (TypeError, ValueError) as e:
                raise ValidationError(f"事件 {i+1} 時間欄位必須是數字: {path}\n{e}")

            text = event_data.get("text", "")
            if not isinstance(text, str):
                raise ValidationError(f"事件 {i+1} text 必須是字串: {path}")

            events.append(StepEvent(start=start, end=end, text=text))

        return cls(events=events, source_path=path)
