# CLI Contract: record-ai

**Version**: 0.1.0 | **Date**: 2026-01-27

## Overview

`record-ai` 是一個 CLI 工具，提供螢幕錄製與 AI 輔助字幕生成功能。

---

## Commands

### 1. `record-ai record`

錄製螢幕。

```
record-ai record [OPTIONS] -o OUTPUT
```

#### Options

| Option | Type | Required | Default | Description |
|--------|------|----------|---------|-------------|
| `--screen` | STRING | No | `:0.0` | X11 顯示器標識符 |
| `--fps` | INT | No | `24` | 幀率 (1-60) |
| `--resolution` | STRING | No | `1280x720` | 解析度 (WIDTHxHEIGHT) |
| `--audio/--no-audio` | FLAG | No | `--no-audio` | 是否錄製音訊 |
| `--duration` | INT | No | `1800` | 最大錄製秒數 (1-1800) |
| `-o, --output` | PATH | **Yes** | - | 輸出 MP4 檔案路徑 |

#### Examples

```bash
# 基本錄製（預設 24fps, 720p, 無音訊）
record-ai record -o demo.mp4

# 自訂參數
record-ai record --screen :0.0 --fps 30 --resolution 1920x1080 --audio -o demo.mp4

# 限制錄製時間為 5 分鐘
record-ai record --duration 300 -o demo.mp4
```

#### Exit Codes

| Code | Meaning |
|------|---------|
| 0 | 錄製成功完成 |
| 2 | CLI 參數錯誤 |
| 3 | 輸出路徑無法存取 |
| 4 | FFmpeg 執行失敗 |
| 130 | 使用者中斷 (Ctrl+C) |

#### Output

- 成功：`Recording saved to: <output_path>`
- 到達時間限制：`Recording stopped: maximum duration (1800s) reached`

---

### 2. `record-ai subtitle`

生成字幕。

```
record-ai subtitle [OPTIONS] --mode MODE --video VIDEO -o OUTPUT
```

#### Options

| Option | Type | Required | Default | Description |
|--------|------|----------|---------|-------------|
| `--mode` | CHOICE | **Yes** | - | 字幕模式: `flow` 或 `speech` |
| `--video` | PATH | **Yes** | - | 輸入影片路徑 |
| `--steps` | PATH | Conditional | - | 步驟檔案路徑（`flow` 模式必填） |
| `--format` | CHOICE | No | `srt` | 輸出格式: `srt` 或 `ass` |
| `--language` | STRING | No | auto | 語言代碼（`speech` 模式，`auto` 表示自動偵測） |
| `--model` | STRING | No | `base` | Whisper 模型（`speech` 模式） |
| `-o, --output` | PATH | **Yes** | - | 輸出字幕檔案路徑 |

#### Examples

```bash
# Flow-based 字幕（從步驟檔案）
record-ai subtitle --mode flow --video demo.mp4 --steps steps.json -o demo.srt

# Flow-based 字幕（ASS 格式）
record-ai subtitle --mode flow --video demo.mp4 --steps steps.json --format ass -o demo.ass

# Speech-based 字幕（自動語言偵測）
record-ai subtitle --mode speech --video demo.mp4 -o demo.srt

# Speech-based 字幕（指定語言和模型）
record-ai subtitle --mode speech --video demo.mp4 --language zh --model small -o demo.srt
```

#### Exit Codes

| Code | Meaning |
|------|---------|
| 0 | 字幕生成成功 |
| 2 | CLI 參數錯誤 |
| 3 | 輸入檔案不存在 |
| 5 | Whisper 處理失敗（僅 speech 模式） |
| 6 | 字幕解析/生成失敗 |

#### Output

- 成功：`Subtitles saved to: <output_path>`
- 成功（含語言）：`Subtitles saved to: <output_path> (detected language: zh)`

---

### 3. `record-ai merge`

合併字幕與影片。

```
record-ai merge [OPTIONS] --video VIDEO --subtitle SUBTITLE -o OUTPUT
```

#### Options

| Option | Type | Required | Default | Description |
|--------|------|----------|---------|-------------|
| `--video` | PATH | **Yes** | - | 輸入影片路徑 |
| `--subtitle` | PATH | **Yes** | - | 輸入字幕路徑 |
| `--mode` | CHOICE | No | `soft` | 合併模式: `soft` 或 `hard` |
| `-o, --output` | PATH | **Yes** | - | 輸出影片路徑 |

#### Examples

```bash
# 軟字幕（外部軌道）
record-ai merge --video demo.mp4 --subtitle demo.srt -o demo_subtitled.mp4

# 硬字幕（燒入）
record-ai merge --video demo.mp4 --subtitle demo.ass --mode hard -o demo_subtitled.mp4
```

#### Exit Codes

| Code | Meaning |
|------|---------|
| 0 | 合併成功 |
| 2 | CLI 參數錯誤 |
| 3 | 輸入檔案不存在 |
| 4 | FFmpeg 執行失敗 |

#### Output

- 成功：`Merged video saved to: <output_path>`

---

### 4. `record-ai run`

一站式命令：錄製 + 字幕 + 合併。

```
record-ai run [OPTIONS] --subtitle-mode MODE -o OUTPUT
```

#### Options

包含 `record`、`subtitle`、`merge` 的所有相關選項，加上：

| Option | Type | Required | Default | Description |
|--------|------|----------|---------|-------------|
| `--subtitle-mode` | CHOICE | **Yes** | - | 字幕模式: `flow` 或 `speech` |
| `--merge-mode` | CHOICE | No | `soft` | 合併模式: `soft` 或 `hard` |
| `--keep-intermediate` | FLAG | No | False | 保留中間檔案（原始影片、字幕） |

#### Examples

```bash
# 完整工作流程（flow 模式）
record-ai run --subtitle-mode flow --steps steps.json -o final.mp4

# 完整工作流程（speech 模式，硬字幕）
record-ai run --subtitle-mode speech --merge-mode hard -o final.mp4

# 保留中間檔案
record-ai run --subtitle-mode flow --steps steps.json --keep-intermediate -o final.mp4
```

---

## Global Options

適用於所有命令：

| Option | Description |
|--------|-------------|
| `--help` | 顯示幫助資訊 |
| `--version` | 顯示版本號 |
| `--verbose / -v` | 詳細輸出 |
| `--quiet / -q` | 靜默模式（僅輸出錯誤） |

---

## Steps File Format

用於 `--mode flow` 的 JSON 格式：

```json
{
  "events": [
    {
      "start": 5.2,
      "end": 12.8,
      "text": "步驟一：登入系統"
    },
    {
      "start": 13.0,
      "end": 20.5,
      "text": "步驟二：開啟設定"
    }
  ]
}
```

### Validation Rules

- `events` 陣列不可為空
- 每個事件必須有 `start`、`end`、`text`
- `start` >= 0
- `end` > `start`
- 事件按 `start` 排序且不可重疊

---

## Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `RECORD_AI_FFMPEG_PATH` | FFmpeg 執行檔路徑 | `ffmpeg` (PATH) |
| `RECORD_AI_WHISPER_MODEL` | 預設 Whisper 模型 | `base` |
| `RECORD_AI_WHISPER_DEVICE` | Whisper 運算裝置 | `cpu` |
| `RECORD_AI_WHISPER_TIMEOUT` | Whisper 處理超時（秒） | `600` (10 分鐘) |

---

## Signals

| Signal | Behavior |
|--------|----------|
| SIGINT (Ctrl+C) | 優雅停止錄製，儲存已錄製內容 |
| SIGTERM | 同 SIGINT |
