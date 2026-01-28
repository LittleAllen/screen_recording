# Implementation Plan: AI-Assisted Screen Recording & Subtitle System

**Branch**: `001-ai-screen-recorder` | **Date**: 2026-01-27 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/specs/001-ai-screen-recorder/spec.md`

## Summary

構建一個 CLI 驅動的螢幕錄製與字幕生成系統，支援兩種字幕模式：
1. **Flow-Based**：基於預定義步驟檔案的確定性字幕生成（P1 核心功能）
2. **Speech-Based**：使用本機端 Whisper 模型的語音轉文字字幕生成（P2 可選功能）

技術方案：Python 協調器 + FFmpeg 錄製/後處理 + OpenAI Whisper 本機推理

## Technical Context

**Language/Version**: Python 3.10+（Ubuntu 20.04 LTS 相容）
**Primary Dependencies**:
- FFmpeg（螢幕錄製、音訊提取、字幕合併）
- openai-whisper（本機端語音轉文字）
- click 或 argparse（CLI 框架）

**Storage**: 檔案系統（MP4 影片、SRT/ASS 字幕、JSON 步驟檔案）
**Testing**: pytest + pytest-mock（單元測試）、pytest-bdd（驗收測試）
**Target Platform**: Ubuntu 20.04+（X11 顯示伺服器）
**Project Type**: single（CLI 工具）
**Performance Goals**:
- 字幕時間戳精確度 ≤100ms
- 1 分鐘影片的完整工作流程 ≤5 分鐘（不含錄製時間）

**Constraints**:
- 最大錄影時間 30 分鐘
- 預設畫質 24 FPS + 720p
- 完全離線運作（無網路依賴）
- 無互動式提示（CI/CD 相容）

**Scale/Scope**: 單使用者 CLI 工具、單一影片處理

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Status | Evidence |
|-----------|--------|----------|
| I. Automation First | ✅ PASS | 所有功能透過 CLI 命令驅動，支援非互動式執行 |
| II. Separation of Concerns | ✅ PASS | 錄製、字幕生成、AI 推理為獨立模組，透過檔案通訊 |
| III. AI as Assistant | ✅ PASS | Whisper 輸出可檢視（SRT/ASS 檔案），使用者可編輯或覆寫 |
| IV. Fail-Safe | ✅ PASS | 錄製不依賴 AI，STT 失敗時保留原始影片 |

**Non-Goals Alignment**:
- ❌ 即時串流：本專案為錄製工具
- ❌ GUI 影片編輯：僅 CLI 操作
- ❌ DRM 內容：明確排除
- ✅ Ubuntu 優先：符合 Phase 1 範圍

**Success Metrics Mapping**:
- SM-001 → FR-001, SC-001：單一命令完成工作流程
- SM-002 → SC-006：字幕時間戳精確度 ≤100ms（超越 500ms 要求）
- SM-003 → FR-024, SC-004：無頭環境運作
- SM-004 → 產出物為標準格式（JSON、SRT、ASS）

## Project Structure

### Documentation (this feature)

```text
specs/001-ai-screen-recorder/
├── plan.md              # This file
├── research.md          # Phase 0 output
├── data-model.md        # Phase 1 output
├── quickstart.md        # Phase 1 output
├── contracts/           # Phase 1 output (CLI contract)
└── tasks.md             # Phase 2 output (/speckit.tasks command)
```

### Source Code (repository root)

```text
src/
├── __init__.py
├── main.py              # CLI 進入點
├── models/
│   ├── __init__.py
│   ├── recording.py     # Recording 配置模型
│   ├── subtitle.py      # SubtitleEvent, SubtitleTrack 模型
│   └── steps.py         # StepsFile 解析與驗證
├── services/
│   ├── __init__.py
│   ├── recorder.py      # FFmpeg 螢幕錄製服務
│   ├── subtitle_flow.py # Flow-based 字幕生成
│   ├── subtitle_stt.py  # Whisper STT 字幕生成
│   ├── formatter.py     # SRT/ASS 格式化
│   └── merger.py        # 字幕合併服務（軟/硬字幕）
├── cli/
│   ├── __init__.py
│   ├── commands.py      # CLI 命令定義
│   └── validators.py    # CLI 參數驗證
└── lib/
    ├── __init__.py
    ├── ffmpeg.py        # FFmpeg 包裝器
    ├── whisper.py       # Whisper 包裝器
    └── errors.py        # 自定義例外

tests/
├── conftest.py          # pytest 共用 fixtures
├── unit/
│   ├── test_models.py
│   ├── test_formatter.py
│   └── test_validators.py
├── integration/
│   ├── test_recorder.py
│   ├── test_stt.py
│   └── test_merger.py
└── contract/
    ├── test_cli_exit_codes.py
    └── test_cli_output_format.py
```

**Structure Decision**: 選擇 Single Project 結構，因為這是一個獨立的 CLI 工具，不需要前後端分離。模組按職責分層：models（資料結構）、services（業務邏輯）、cli（介面層）、lib（基礎設施包裝）。

## Complexity Tracking

> 無憲法違規需要正當化。設計符合所有核心原則。

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| N/A | - | - |

---

## Constitution Check (Post-Design)

*Re-evaluation after Phase 1 design completion.*

| Principle | Status | Post-Design Evidence |
|-----------|--------|----------------------|
| I. Automation First | ✅ PASS | CLI 合約定義完整（4 個命令），支援環境變數配置，CI/CD 範例已提供 |
| II. Separation of Concerns | ✅ PASS | 資料模型明確分離 6 個實體，服務層按職責劃分（recorder、subtitle_*、formatter、merger） |
| III. AI as Assistant | ✅ PASS | Whisper 輸出為標準 SRT/ASS 格式，可直接編輯；模型選擇透過 `--model` 參數暴露 |
| IV. Fail-Safe | ✅ PASS | 退出碼明確定義（0-6, 130），STT 失敗退出碼 5 不影響錄製結果保存 |

**Design Artifacts Generated**:
- ✅ `research.md` - 8 項技術決策已記錄
- ✅ `data-model.md` - 6 個實體與資料流定義
- ✅ `contracts/cli-contract.md` - 4 個 CLI 命令規格
- ✅ `quickstart.md` - 安裝與使用指南
- ✅ `CLAUDE.md` - 代理上下文已更新

---

## Implementation Sequence

本節定義實作順序與各檔案的參考文件連結。

### Phase 0: Project Setup

| 步驟 | 檔案 | 說明 | 參考 |
|------|------|------|------|
| 0.1 | `pyproject.toml` | 專案配置與依賴 | [research.md §8](./research.md#8-依賴版本鎖定) |
| 0.2 | `src/__init__.py` | 套件初始化 | - |
| 0.3 | 系統依賴 | 安裝 ffmpeg, xvfb | [quickstart.md](./quickstart.md#1-系統依賴) |

### Phase 1: Foundation Layer (lib/)

**依賴：無**

| 步驟 | 檔案 | 說明 | 參考 |
|------|------|------|------|
| 1.1 | `src/lib/errors.py` | 自定義例外與退出碼 | [research.md §6](./research.md#6-錯誤處理與退出碼) |
| 1.2 | `src/lib/ffmpeg.py` | FFmpeg 命令包裝器 | [research.md §1](./research.md#1-ffmpeg-x11-螢幕錄製), [§5](./research.md#5-字幕合併策略) |
| 1.3 | `src/lib/whisper.py` | Whisper 模型包裝器 | [research.md §2](./research.md#2-whisper-本機端模型選擇) |

**lib/ffmpeg.py 實作重點**：
- 錄製命令：參見 research.md §1 Implementation Notes
- 音訊提取：`ffmpeg -i video.mp4 -ar 16000 -ac 1 audio.wav`
- 軟字幕合併：參見 research.md §5 Soft Subtitles
- 硬字幕合併：參見 research.md §5 Hard Subtitles

**lib/whisper.py 實作重點**：
- 模型載入：`whisper.load_model(model_name)`
- 轉錄：`model.transcribe(audio_path, language=None)`
- 結果格式：`result["segments"]` 包含 `start`, `end`, `text`

### Phase 2: Data Models (models/)

**依賴：Phase 1 (lib/errors.py)**

| 步驟 | 檔案 | 說明 | 參考 |
|------|------|------|------|
| 2.1 | `src/models/recording.py` | RecordingConfig, Recording | [data-model.md §1-2](./data-model.md#1-recordingconfig) |
| 2.2 | `src/models/subtitle.py` | SubtitleEvent, SubtitleTrack, Enums | [data-model.md §3-4](./data-model.md#3-subtitleevent), [§Enums](./data-model.md#enumerations) |
| 2.3 | `src/models/steps.py` | StepsFile, StepEvent | [data-model.md §5](./data-model.md#5-stepsfile), [research.md §7](./research.md#7-steps-file-json-schema) |

**models/recording.py 實作重點**：
- RecordingConfig 欄位與驗證規則：data-model.md §1
- Recording 狀態轉換：data-model.md §2 State Transitions

**models/subtitle.py 實作重點**：
- SubtitleEvent 驗證規則：data-model.md §3
- SubtitleTrack.to_srt() 格式：research.md §4 SRT Format Reference
- SubtitleTrack.to_ass() 格式：research.md §4 ASS Format Reference

**models/steps.py 實作重點**：
- JSON Schema 驗證：research.md §7 Schema
- StepsFile.from_json() 工廠方法：data-model.md §5 Factory Method

### Phase 3: Services Layer (services/)

**依賴：Phase 1 + Phase 2**

| 步驟 | 檔案 | 說明 | 參考 |
|------|------|------|------|
| 3.1 | `src/services/recorder.py` | FFmpeg 螢幕錄製 | [research.md §1](./research.md#1-ffmpeg-x11-螢幕錄製), [data-model.md §2](./data-model.md#2-recording) |
| 3.2 | `src/services/formatter.py` | SRT/ASS 格式化輸出 | [research.md §4](./research.md#4-字幕格式實作), [data-model.md §4](./data-model.md#4-subtitletrack) |
| 3.3 | `src/services/subtitle_flow.py` | Flow-based 字幕生成 | [data-model.md Data Flow §1](./data-model.md#flow-based-subtitle-generation) |
| 3.4 | `src/services/subtitle_stt.py` | Whisper STT 字幕生成 | [data-model.md Data Flow §2](./data-model.md#speech-based-subtitle-generation), [research.md §2](./research.md#2-whisper-本機端模型選擇) |
| 3.5 | `src/services/merger.py` | 字幕合併（軟/硬） | [research.md §5](./research.md#5-字幕合併策略), [data-model.md §6](./data-model.md#6-processingjob) |

**services/recorder.py 實作重點**：
- 使用 lib/ffmpeg.py 執行錄製
- 處理 SIGINT/SIGTERM 優雅停止
- 實作最大時間限制（30 分鐘）

**services/subtitle_flow.py 資料流**：
```
StepsFile → List[StepEvent] → SubtitleTrack → .srt/.ass
```
參見 data-model.md Data Flow 圖

**services/subtitle_stt.py 資料流**：
```
video.mp4 → audio.wav → Whisper → List[Segment] → SubtitleTrack → .srt/.ass
```
參見 data-model.md Data Flow 圖

### Phase 4: CLI Layer (cli/)

**依賴：Phase 1 + Phase 2 + Phase 3**

| 步驟 | 檔案 | 說明 | 參考 |
|------|------|------|------|
| 4.1 | `src/cli/validators.py` | CLI 參數驗證 | [data-model.md §1 Validation Rules](./data-model.md#1-recordingconfig) |
| 4.2 | `src/cli/commands.py` | CLI 命令定義 | [cli-contract.md](./contracts/cli-contract.md), [research.md §3](./research.md#3-cli-框架選擇) |
| 4.3 | `src/main.py` | CLI 進入點 | [cli-contract.md Global Options](./contracts/cli-contract.md#global-options) |

**cli/commands.py 實作重點**：
- `record` 命令：cli-contract.md §1
- `subtitle` 命令：cli-contract.md §2
- `merge` 命令：cli-contract.md §3
- `run` 命令：cli-contract.md §4
- 退出碼對應：research.md §6

### Phase 5: Testing

**依賴：Phase 1-4 完成**

| 步驟 | 檔案 | 說明 | 參考 |
|------|------|------|------|
| 5.1 | `tests/unit/test_models.py` | 模型單元測試 | [data-model.md Validation Rules](./data-model.md) |
| 5.2 | `tests/unit/test_formatter.py` | 格式化測試 | [research.md §4](./research.md#4-字幕格式實作) |
| 5.3 | `tests/integration/test_recorder.py` | 錄製整合測試 | [quickstart.md CI/CD](./quickstart.md#cicd-使用) |
| 5.4 | `tests/contract/test_cli_exit_codes.py` | CLI 合約測試 | [cli-contract.md Exit Codes](./contracts/cli-contract.md) |

---

## Module Dependency Graph

```
                    ┌─────────────────┐
                    │   cli/          │  ← Phase 4
                    │  commands.py    │
                    │  validators.py  │
                    │  main.py        │
                    └────────┬────────┘
                             │ depends on
                             ▼
                    ┌─────────────────┐
                    │   services/     │  ← Phase 3
                    │  recorder.py    │
                    │  subtitle_*.py  │
                    │  formatter.py   │
                    │  merger.py      │
                    └────────┬────────┘
                             │ depends on
              ┌──────────────┼──────────────┐
              ▼              ▼              ▼
     ┌─────────────┐  ┌─────────────┐  ┌─────────────┐
     │  models/    │  │  lib/       │  │  lib/       │  ← Phase 1-2
     │ recording   │  │ ffmpeg.py   │  │ whisper.py  │
     │ subtitle    │  └─────────────┘  └─────────────┘
     │ steps       │
     └──────┬──────┘
            │ depends on
            ▼
     ┌─────────────┐
     │  lib/       │  ← Phase 1
     │ errors.py   │
     └─────────────┘
```

---

## Quick Reference: File → Document Mapping

| 檔案 | 主要參考 | 次要參考 |
|------|---------|---------|
| `lib/errors.py` | research.md §6 | - |
| `lib/ffmpeg.py` | research.md §1, §5 | - |
| `lib/whisper.py` | research.md §2 | - |
| `models/recording.py` | data-model.md §1-2 | - |
| `models/subtitle.py` | data-model.md §3-4, Enums | research.md §4 |
| `models/steps.py` | data-model.md §5 | research.md §7 |
| `services/recorder.py` | research.md §1 | data-model.md §2 |
| `services/formatter.py` | research.md §4 | data-model.md §4 |
| `services/subtitle_flow.py` | data-model.md Data Flow | - |
| `services/subtitle_stt.py` | data-model.md Data Flow | research.md §2 |
| `services/merger.py` | research.md §5 | data-model.md §6 |
| `cli/validators.py` | data-model.md §1 Validation | - |
| `cli/commands.py` | cli-contract.md | research.md §3 |
| `main.py` | cli-contract.md | - |

---

## Next Steps

執行 `/speckit.tasks` 生成任務分解檔案 `tasks.md`。
