# Research Notes: AI-Assisted Screen Recording & Subtitle System

**Branch**: `001-ai-screen-recorder` | **Date**: 2026-01-27

## Research Summary

本文件記錄技術決策的研究結果與替代方案評估。

---

## 1. FFmpeg X11 螢幕錄製

### Decision
使用 FFmpeg `x11grab` 設備進行螢幕錄製。

### Rationale
- FFmpeg 是 Ubuntu 預裝的標準工具，無需額外安裝
- `x11grab` 是成熟穩定的 X11 螢幕擷取方案
- 支援自訂 FPS、解析度、音訊擷取
- CI/CD 環境可使用 Xvfb 虛擬顯示器

### Alternatives Considered
| Alternative | Rejected Because |
|-------------|------------------|
| OBS CLI (obs-cli) | 需要完整 OBS 安裝，過於重量級 |
| RecordMyDesktop | 專案已停止維護 |
| SimpleScreenRecorder | 需要 GUI，不符合自動化原則 |
| Wayland (wf-recorder) | Ubuntu 20.04 預設仍為 X11 |

### Implementation Notes
```bash
# 基本錄製命令範例
ffmpeg -f x11grab -video_size 1280x720 -framerate 24 -i :0.0 \
       -c:v libx264 -preset ultrafast -crf 23 output.mp4

# 包含音訊（PulseAudio）
ffmpeg -f x11grab -video_size 1280x720 -framerate 24 -i :0.0 \
       -f pulse -i default \
       -c:v libx264 -preset ultrafast -crf 23 \
       -c:a aac -b:a 128k output.mp4
```

---

## 2. Whisper 本機端模型選擇

### Decision
使用 OpenAI Whisper `base` 模型作為預設，允許使用者透過參數切換其他模型。

### Rationale
- `base` 模型平衡準確度與效能（~1GB VRAM/RAM）
- 支援自動語言偵測
- 本機執行無網路依賴，符合離線優先原則
- 可在 CPU 上運行（較慢但可行）

### Model Comparison
| Model | Size | VRAM | Speed (CPU) | Accuracy |
|-------|------|------|-------------|----------|
| tiny | 39M | ~1GB | 最快 | 較低 |
| base | 74M | ~1GB | 快 | 中等 ✅ 預設 |
| small | 244M | ~2GB | 中等 | 良好 |
| medium | 769M | ~5GB | 慢 | 很好 |
| large | 1550M | ~10GB | 很慢 | 最佳 |

### Alternatives Considered
| Alternative | Rejected Because |
|-------------|------------------|
| Google Speech-to-Text API | 需要網路，違反離線原則 |
| Azure Speech Services | 需要網路，違反離線原則 |
| Vosk | 準確度較 Whisper 低 |
| DeepSpeech | 專案已停止維護 |
| faster-whisper | 可作為未來優化選項，但增加依賴複雜度 |

### Implementation Notes
```python
import whisper

# 載入模型（首次會下載）
model = whisper.load_model("base")

# 轉錄音訊
result = model.transcribe("audio.wav", language=None)  # None = 自動偵測

# 結果包含時間戳
for segment in result["segments"]:
    print(f"{segment['start']:.2f} -> {segment['end']:.2f}: {segment['text']}")
```

### Timeout Configuration

| Scenario | Default Timeout | Rationale |
|----------|-----------------|-----------|
| Model loading | 60 seconds | 首次載入需下載模型檔案 |
| Transcription | 5 minutes per 30 min video | 基於 base 模型 CPU 處理速度估算 |
| Overall process | 10 minutes | 包含音訊提取 + 轉錄 |

**Environment Variable**: `RECORD_AI_WHISPER_TIMEOUT` (seconds, default: 600)

**Failure Behavior**: 超時時拋出 `WhisperError`，錄製檔案保留，字幕生成標記為失敗。

---

## 3. CLI 框架選擇

### Decision
使用 `click` 作為 CLI 框架。

### Rationale
- 聲明式語法，程式碼簡潔
- 內建參數驗證和幫助文字生成
- 支援命令組合（command groups）
- 廣泛使用，文件完善

### Alternatives Considered
| Alternative | Rejected Because |
|-------------|------------------|
| argparse | 標準庫但語法較冗長 |
| typer | 基於 type hints，但額外依賴 |
| fire | 過於自動化，控制力不足 |

### CLI Design Preview
```python
@click.group()
def cli():
    """AI 輔助螢幕錄製與字幕系統"""
    pass

@cli.command()
@click.option('--screen', default=':0.0', help='X11 顯示器')
@click.option('--fps', default=24, help='幀率')
@click.option('--resolution', default='1280x720', help='解析度')
@click.option('--audio/--no-audio', default=False, help='是否錄製音訊')
@click.option('--duration', default=1800, help='最大錄製秒數')
@click.option('--output', '-o', required=True, help='輸出檔案路徑')
def record(screen, fps, resolution, audio, duration, output):
    """錄製螢幕"""
    pass

@cli.command()
@click.option('--mode', type=click.Choice(['flow', 'speech']), required=True)
@click.option('--steps', type=click.Path(exists=True), help='步驟檔案（flow 模式）')
@click.option('--video', type=click.Path(exists=True), required=True)
@click.option('--format', type=click.Choice(['srt', 'ass']), default='srt')
@click.option('--output', '-o', required=True)
def subtitle(mode, steps, video, format, output):
    """生成字幕"""
    pass

@cli.command()
@click.option('--video', type=click.Path(exists=True), required=True)
@click.option('--subtitle', type=click.Path(exists=True), required=True)
@click.option('--mode', type=click.Choice(['soft', 'hard']), default='soft')
@click.option('--output', '-o', required=True)
def merge(video, subtitle, mode, output):
    """合併字幕與影片"""
    pass
```

---

## 4. 字幕格式實作

### Decision
同時支援 SRT（預設）和 ASS 格式。

### Rationale
- SRT：簡單、通用、所有播放器支援
- ASS：支援樣式（字體、顏色、位置），適合進階使用者

### SRT Format Reference
```
1
00:00:05,200 --> 00:00:12,800
登入系統並驗證帳戶

2
00:00:13,000 --> 00:00:20,500
開啟設定頁面
```

### ASS Format Reference
```
[Script Info]
Title: Demo Subtitles
ScriptType: v4.00+

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, ...
Style: Default,Arial,20,&H00FFFFFF,&H000000FF,...

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
Dialogue: 0,0:00:05.20,0:00:12.80,Default,,0,0,0,,登入系統並驗證帳戶
```

### Implementation Notes
使用 Python 字串格式化生成，不需要外部字幕庫。

---

## 5. 字幕合併策略

### Decision
使用 FFmpeg 進行軟/硬字幕合併。

### Soft Subtitles (外部軌道)
```bash
ffmpeg -i video.mp4 -i subtitles.srt \
       -c copy -c:s mov_text \
       output.mp4
```

### Hard Subtitles (燒入)
```bash
# SRT
ffmpeg -i video.mp4 -vf "subtitles=subtitles.srt" \
       -c:a copy output.mp4

# ASS（支援樣式）
ffmpeg -i video.mp4 -vf "ass=subtitles.ass" \
       -c:a copy output.mp4
```

---

## 6. 錯誤處理與退出碼

### Decision
定義標準化退出碼。

### Exit Code Specification
| Code | Meaning |
|------|---------|
| 0 | 成功 |
| 1 | 一般錯誤 |
| 2 | CLI 參數錯誤 |
| 3 | 檔案不存在或無法存取 |
| 4 | FFmpeg 執行失敗 |
| 5 | Whisper 處理失敗（僅 speech 模式） |
| 6 | 字幕解析/生成失敗 |
| 130 | 使用者中斷（SIGINT） |

---

## 7. Steps File JSON Schema

### Decision
定義 JSON Schema 供步驟檔案驗證。

### Schema
```json
{
  "$schema": "http://json-schema.org/draft-07/schema#",
  "type": "object",
  "required": ["events"],
  "properties": {
    "events": {
      "type": "array",
      "items": {
        "type": "object",
        "required": ["start", "end", "text"],
        "properties": {
          "start": {
            "type": "number",
            "minimum": 0,
            "description": "開始時間（秒）"
          },
          "end": {
            "type": "number",
            "minimum": 0,
            "description": "結束時間（秒）"
          },
          "text": {
            "type": "string",
            "minLength": 1,
            "description": "字幕文字"
          }
        }
      }
    }
  }
}
```

### Example Steps File
```json
{
  "events": [
    {"start": 5.2, "end": 12.8, "text": "登入系統並驗證帳戶"},
    {"start": 13.0, "end": 20.5, "text": "開啟設定頁面"},
    {"start": 21.0, "end": 30.0, "text": "修改使用者偏好設定"}
  ]
}
```

---

## 8. 依賴版本鎖定

### Decision
使用 `pyproject.toml` + `pip-tools` 管理依賴。

### Core Dependencies
```toml
[project]
name = "record-ai"
version = "0.1.0"
requires-python = ">=3.10"
dependencies = [
    "click>=8.0",
    "openai-whisper>=20231117",
]

[project.optional-dependencies]
dev = [
    "pytest>=7.0",
    "pytest-mock>=3.0",
]
```

### System Dependencies (Ubuntu)
```bash
sudo apt-get install ffmpeg xvfb pulseaudio
```

---

## Research Gaps (None)

所有 NEEDS CLARIFICATION 項目已在先前的 `/speckit.clarify` 階段解決。本研究階段無未解決問題。
