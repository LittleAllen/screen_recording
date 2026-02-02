# Record AI

AI 輔助螢幕錄製與字幕生成系統，提供繁體中文 GUI 介面與免安裝可攜式版本。

## 功能特色

- **繁體中文 GUI 介面**: 直覺式圖形操作，無需記憶指令
- **免安裝可攜式**: 下載即用，不需安裝、不修改系統設定
- **螢幕錄製**: 使用 FFmpeg x11grab 進行高品質螢幕錄製，支援多螢幕選擇
- **系統匣整合**: 錄製時自動最小化至系統匣，顯示錄製時間與狀態
- **AI 字幕生成**: 支援 Whisper 語音辨識（speech）與步驟檔案（flow）兩種模式
- **字幕合併匯出**: 支援軟字幕（外部軌道）和硬字幕（燒入影片）
- **CLI 命令列**: 一站式命令，支援 CI/CD 無人值守自動化

## 系統需求

- Ubuntu 20.04 LTS 或更新版本
- X11 桌面環境（GNOME、KDE 等）
- FFmpeg
- Python 3.10+（開發模式）

> 可攜式版本已包含所有相依套件，無需額外安裝 Python 或其他程式庫。

## 快速開始（GUI）

### 可攜式版本

```bash
# 1. 解壓縮可攜式資料夾
tar xzf record-ai-portable.tar.gz

# 2. 直接執行
cd record-ai/
./record-ai
```

資料夾結構：

```
record-ai/
├── record-ai          # 主程式
├── config/            # 設定檔（自動建立）
├── models/            # Whisper 模型
├── logs/              # 應用程式日誌
└── lib/               # 內建程式庫
```

### 從原始碼執行

```bash
# 安裝系統相依
sudo apt install -y ffmpeg libgl1-mesa-dev libxcb-xinerama0 libxcb-cursor0 libxkbcommon-x11-0

# 安裝 Python 相依
pip install -e .

# 啟動 GUI
record-ai-gui
```

## GUI 使用說明

### 錄製

1. 開啟應用程式，預設顯示「錄製」分頁
2. 從下拉選單選擇要錄製的螢幕
3. 點擊「開始錄製」，視窗自動最小化至系統匣
4. 從系統匣圖示可查看錄製時間，點擊「停止錄製」結束
5. 錄製完成後視窗自動還原，錄影檔案儲存至輸出資料夾

### 字幕生成

1. 切換至「字幕」分頁
2. 選擇影片檔案
3. 選擇生成模式（語音辨識 或 流程式）
4. 點擊「開始生成」，進度列顯示處理狀態
5. 生成完成後可在「預覽與匯出」分頁中進行後續處理

### 預覽與匯出

1. 切換至「預覽與匯出」分頁
2. 選擇影片與字幕檔案（字幕生成完成後會自動帶入）
3. 選擇字幕模式：軟字幕（外部軌道）或硬字幕（燒入影片）
4. 點擊「匯出」產生最終影片

### 設定

從選單「檔案 → 設定」開啟設定對話框，可調整：

| 分頁 | 設定項目 |
|------|----------|
| 錄製 | X11 顯示器、解析度、幀率、最大錄製時間、音訊開關、輸出資料夾 |
| 字幕 | 預設模式、Whisper 模型（tiny/base/small/medium）、輸出格式、語言 |
| 介面 | 最小化到系統匣、螢幕預覽、關閉確認 |

設定會自動儲存並在下次啟動時載入。

## CLI 使用（命令列介面）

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

## 打包可攜式版本

```bash
# 安裝打包工具
pip install -e ".[build]"

# 下載 Whisper 模型
python -c "
from faster_whisper import WhisperModel
model = WhisperModel('small', device='cpu', compute_type='int8')
print('Model downloaded')
"

# 執行打包
python build/build.py
```

打包完成後輸出至 `build/dist/record-ai/`。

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

## 專案架構

```
src/
├── gui/                        # GUI 模組（PySide6）
│   ├── __init__.py             # GUI 入口點
│   ├── main_window.py          # 主視窗
│   ├── tray_icon.py            # 系統匣圖示
│   ├── screen_discovery.py     # 螢幕偵測
│   ├── state.py                # 執行時狀態
│   ├── controllers/            # 控制器（橋接 GUI ↔ 服務層）
│   │   ├── recording_controller.py
│   │   ├── subtitle_controller.py
│   │   └── export_controller.py
│   ├── widgets/                # UI 面板
│   │   ├── recording_panel.py
│   │   ├── subtitle_panel.py
│   │   └── preview_panel.py
│   ├── dialogs/                # 對話框
│   │   ├── settings_dialog.py
│   │   ├── error_dialog.py
│   │   └── log_viewer_dialog.py
│   └── resources/icons/        # SVG 圖示
├── config/
│   └── settings.py             # 設定管理與持久化
├── services/                   # 服務層（業務邏輯）
│   ├── recorder.py
│   ├── subtitle_stt.py
│   ├── subtitle_flow.py
│   └── merger.py
├── models/                     # 資料模型
└── lib/                        # 共用工具
build/
└── build.py                    # PyInstaller 打包腳本
```

## 開發

```bash
# 安裝開發依賴
pip install -e ".[dev]"

# 執行測試
pytest

# 程式碼檢查
ruff check .

# 啟動 GUI（開發模式）
record-ai-gui
```

## 授權

MIT License
