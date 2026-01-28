# Data Model: AI-Assisted Screen Recording & Subtitle System

**Branch**: `001-ai-screen-recorder` | **Date**: 2026-01-27

## Entity Overview

```
┌─────────────────┐     ┌──────────────────┐     ┌─────────────────┐
│ RecordingConfig │────>│ Recording        │────>│ SubtitleTrack   │
└─────────────────┘     └──────────────────┘     └─────────────────┘
                                                        │
                                                        │ 1:N
                                                        ▼
┌─────────────────┐                             ┌─────────────────┐
│ StepsFile       │────────────────────────────>│ SubtitleEvent   │
└─────────────────┘                             └─────────────────┘
```

---

## Entities

### 1. RecordingConfig

錄製配置參數，從 CLI 輸入構建。

| Field | Type | Required | Default | Description |
|-------|------|----------|---------|-------------|
| display | str | Yes | `:0.0` | X11 顯示器標識符 |
| fps | int | Yes | 24 | 幀率 (1-60) |
| width | int | Yes | 1280 | 寬度（像素） |
| height | int | Yes | 720 | 高度（像素） |
| audio_enabled | bool | Yes | False | 是否錄製音訊 |
| max_duration | int | Yes | 1800 | 最大錄製時間（秒） |
| output_path | Path | Yes | - | 輸出檔案路徑 |

**Validation Rules**:
- `fps` ∈ [1, 60]
- `width` ∈ [320, 3840]
- `height` ∈ [240, 2160]
- `max_duration` ∈ [1, 1800]（30 分鐘）
- `output_path` 必須以 `.mp4` 結尾
- `output_path` 的父目錄必須存在且可寫入

---

### 2. Recording

錄製結果，包含影片檔案路徑與元資料。

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| video_path | Path | Yes | MP4 影片檔案路徑 |
| audio_path | Path | No | 提取的音訊檔案路徑（供 STT 使用） |
| duration | float | Yes | 實際錄製時長（秒） |
| config | RecordingConfig | Yes | 使用的錄製配置 |
| created_at | datetime | Yes | 錄製完成時間 |

**State Transitions**:
```
[Not Started] --start()--> [Recording] --stop()--> [Completed]
                               |
                               +--(error/timeout)--> [Failed]
```

---

### 3. SubtitleEvent

單一字幕項目。

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| index | int | Yes | 字幕序號（從 1 開始） |
| start | float | Yes | 開始時間（秒） |
| end | float | Yes | 結束時間（秒） |
| text | str | Yes | 字幕文字 |

**Validation Rules**:
- `start` >= 0
- `end` > `start`
- `text` 非空字串
- `index` >= 1

**Computed Properties**:
- `duration`: `end - start`

---

### 4. SubtitleTrack

字幕軌道，包含多個字幕事件。

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| events | List[SubtitleEvent] | Yes | 字幕事件列表（按時間排序） |
| format | SubtitleFormat | Yes | 輸出格式 (SRT/ASS) |
| language | str | No | 語言代碼（如 `zh`, `en`） |

**Validation Rules**:
- `events` 非空
- `events` 按 `start` 時間升序排列
- 相鄰事件不可重疊（`events[i].end <= events[i+1].start`）

**Methods**:
- `to_srt() -> str`: 轉換為 SRT 格式字串
- `to_ass() -> str`: 轉換為 ASS 格式字串
- `save(path: Path)`: 儲存到檔案

---

### 5. StepsFile

Flow-based 模式的步驟定義檔案。

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| events | List[StepEvent] | Yes | 步驟事件列表 |
| source_path | Path | Yes | 原始 JSON 檔案路徑 |

**StepEvent** (nested):
| Field | Type | Required | Description |
|-------|------|----------|-------------|
| start | float | Yes | 開始時間（秒） |
| end | float | Yes | 結束時間（秒） |
| text | str | Yes | 字幕文字 |

**Validation Rules**:
- JSON 必須符合定義的 schema
- `events` 非空
- 時間戳必須遞增且不重疊

**Factory Method**:
- `StepsFile.from_json(path: Path) -> StepsFile`: 從 JSON 檔案載入並驗證

---

### 6. ProcessingJob

後處理任務配置。

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| video_path | Path | Yes | 輸入影片路徑 |
| subtitle_path | Path | Yes | 輸入字幕路徑 |
| output_path | Path | Yes | 輸出影片路徑 |
| merge_mode | MergeMode | Yes | 合併模式 (SOFT/HARD) |

**Implementation File**: `src/models/processing.py`

---

## Enumerations

### SubtitleFormat
```python
class SubtitleFormat(Enum):
    SRT = "srt"
    ASS = "ass"
```

### MergeMode
```python
class MergeMode(Enum):
    SOFT = "soft"  # 外部字幕軌道
    HARD = "hard"  # 燒入影片
```

### SubtitleMode
```python
class SubtitleMode(Enum):
    FLOW = "flow"    # 基於步驟檔案
    SPEECH = "speech"  # 基於語音辨識
```

---

## Data Flow

### Flow-Based Subtitle Generation
```
StepsFile (JSON)
    │
    ▼
StepsFile.from_json()
    │
    ▼
List[StepEvent]
    │
    ▼
FlowSubtitleGenerator.generate()
    │
    ▼
SubtitleTrack
    │
    ▼
SubtitleTrack.to_srt() / to_ass()
    │
    ▼
.srt / .ass file
```

### Speech-Based Subtitle Generation
```
Recording.video_path
    │
    ▼
AudioExtractor.extract()
    │
    ▼
.wav file
    │
    ▼
WhisperTranscriber.transcribe()
    │
    ▼
List[TranscriptSegment]
    │
    ▼
SpeechSubtitleGenerator.generate()
    │
    ▼
SubtitleTrack
    │
    ▼
.srt / .ass file
```

---

## File Artifacts

| Artifact | Format | Description |
|----------|--------|-------------|
| 錄製影片 | `.mp4` | H.264 編碼的螢幕錄製 |
| 提取音訊 | `.wav` | 16kHz 單聲道 PCM（供 Whisper 使用） |
| 字幕檔案 | `.srt` / `.ass` | 生成的字幕 |
| 步驟檔案 | `.json` | Flow-based 模式輸入 |
| 合併影片 | `.mp4` | 最終輸出（含字幕） |
