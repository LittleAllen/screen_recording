# record-ai

AI 輔助螢幕錄製與字幕生成系統

## 功能特色

- **螢幕錄製**: 使用 FFmpeg x11grab 進行高品質螢幕錄製
- **Flow-based 字幕**: 從預定義的 steps.json 檔案生成確定性字幕
- **Speech-based 字幕**: 使用 OpenAI Whisper 本機模型進行語音辨識生成字幕
- **字幕合併**: 支援軟字幕（外部軌道）和硬字幕（燒入）
- **CI/CD 友善**: 一站式命令，支援無人值守自動化

## 系統需求

- Python 3.10+
- Ubuntu 20.04 LTS 或更新版本（X11 環境）
- FFmpeg（螢幕錄製與影片處理）
- Xvfb（CI/CD 環境的虛擬顯示器）

## 安裝

### 1. 系統依賴

```bash
sudo apt-get update
sudo apt-get install -y ffmpeg xvfb pulseaudio
```

### 2. 安裝 record-ai

```bash
# 從原始碼安裝
git clone https://github.com/your-repo/record-ai.git
cd record-ai
pip install -e .

# 或直接安裝
pip install record-ai
```

### 3. 驗證安裝

```bash
record-ai --version
record-ai --help
```

## 快速開始

### 基本錄製

```bash
# 錄製螢幕（預設 24fps, 720p, 最長 30 分鐘）
record-ai record -o demo.mp4

# 自訂參數
record-ai record --fps 30 --resolution 1920x1080 --audio -o demo.mp4

# 限制錄製時間為 5 分鐘
record-ai record --duration 300 -o demo.mp4
```

### 生成字幕

#### Flow-based 模式（從 steps.json）

```bash
# 建立 steps.json
cat > steps.json << 'EOF'
{
  "events": [
    {"start": 0.0, "end": 5.0, "text": "歡迎使用系統"},
    {"start": 5.5, "end": 12.0, "text": "步驟一：開啟設定"},
    {"start": 12.5, "end": 20.0, "text": "步驟二：修改偏好"}
  ]
}
EOF

# 生成字幕
record-ai subtitle --mode flow --video demo.mp4 --steps steps.json -o demo.srt
```

#### Speech-based 模式（語音辨識）

```bash
# 使用預設模型（base）
record-ai subtitle --mode speech --video narration.mp4 -o narration.srt

# 指定語言和模型
record-ai subtitle --mode speech --video demo.mp4 --language zh --model small -o demo.srt
```

### 合併字幕

```bash
# 軟字幕（可切換開關）
record-ai merge --video demo.mp4 --subtitle demo.srt -o demo_subtitled.mp4

# 硬字幕（燒入畫面）
record-ai merge --video demo.mp4 --subtitle demo.ass --mode hard -o demo_subtitled.mp4
```

### 一站式命令

```bash
# 完整工作流程：錄製 + 字幕 + 合併
record-ai run --subtitle-mode flow --steps steps.json -o final.mp4

# Speech 模式 + 硬字幕
record-ai run --subtitle-mode speech --merge-mode hard -o final.mp4

# 保留中間檔案
record-ai run --subtitle-mode flow --steps steps.json --keep-intermediate -o final.mp4
```

## CLI 參考

### 全域選項

| 選項 | 說明 |
|------|------|
| `--version` | 顯示版本號 |
| `-v, --verbose` | 詳細輸出 |
| `-q, --quiet` | 靜默模式（僅輸出錯誤） |
| `--help` | 顯示幫助 |

### record 命令

```
record-ai record [OPTIONS] -o OUTPUT
```

| 選項 | 預設值 | 說明 |
|------|--------|------|
| `--screen` | `:0.0` | X11 顯示器 |
| `--fps` | `24` | 幀率 (1-60) |
| `--resolution` | `1280x720` | 解析度 |
| `--audio/--no-audio` | `--no-audio` | 是否錄製音訊 |
| `--duration` | `1800` | 最大秒數 (1-1800) |
| `-o, --output` | *必填* | 輸出路徑 |

### subtitle 命令

```
record-ai subtitle [OPTIONS] --mode MODE --video VIDEO -o OUTPUT
```

| 選項 | 說明 |
|------|------|
| `--mode` | `flow` 或 `speech` (必填) |
| `--video` | 輸入影片路徑 (必填) |
| `--steps` | steps.json 路徑 (flow 模式必填) |
| `--format` | `srt` 或 `ass` (預設 srt) |
| `--language` | 語言代碼 (speech 模式) |
| `--model` | Whisper 模型 (預設 base) |
| `-o, --output` | 輸出路徑 (必填) |

### merge 命令

```
record-ai merge [OPTIONS] --video VIDEO --subtitle SUBTITLE -o OUTPUT
```

| 選項 | 說明 |
|------|------|
| `--video` | 輸入影片路徑 (必填) |
| `--subtitle` | 輸入字幕路徑 (必填) |
| `--mode` | `soft` 或 `hard` (預設 soft) |
| `-o, --output` | 輸出路徑 (必填) |

### run 命令

```
record-ai run [OPTIONS] --subtitle-mode MODE -o OUTPUT
```

包含 record、subtitle、merge 的所有選項，加上：

| 選項 | 說明 |
|------|------|
| `--subtitle-mode` | `flow` 或 `speech` (必填) |
| `--merge-mode` | `soft` 或 `hard` (預設 soft) |
| `--keep-intermediate` | 保留中間檔案 |

## 環境變數

| 變數 | 說明 | 預設值 |
|------|------|--------|
| `RECORD_AI_FFMPEG_PATH` | FFmpeg 執行檔路徑 | `ffmpeg` |
| `RECORD_AI_WHISPER_MODEL` | 預設 Whisper 模型 | `base` |
| `RECORD_AI_WHISPER_DEVICE` | Whisper 運算裝置 | `cpu` |
| `RECORD_AI_WHISPER_TIMEOUT` | Whisper 超時（秒） | `600` |

## CI/CD 使用

在無 GUI 環境中使用 Xvfb：

```bash
# 啟動虛擬顯示器
Xvfb :99 -screen 0 1280x720x24 &
export DISPLAY=:99

# 執行錄製
record-ai run --screen :99 --subtitle-mode flow --steps steps.json -o output.mp4
```

## 退出碼

| 碼 | 說明 |
|----|------|
| 0 | 成功 |
| 1 | 一般錯誤 |
| 2 | CLI 參數錯誤 |
| 3 | 檔案不存在或無法存取 |
| 4 | FFmpeg 執行失敗 |
| 5 | Whisper 處理失敗 |
| 6 | 字幕解析/生成失敗 |
| 130 | 使用者中斷 (Ctrl+C) |

## 開發

```bash
# 安裝開發依賴
pip install -e ".[dev]"

# 執行測試
pytest

# 程式碼檢查
ruff check .
```

## 授權

MIT License
