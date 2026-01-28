# Quickstart Guide: record-ai

快速上手 AI 輔助螢幕錄製與字幕系統。

---

## 系統需求

- **作業系統**: Ubuntu 20.04+
- **Python**: 3.10+
- **FFmpeg**: 4.2+
- **顯示伺服器**: X11（或 Xvfb 用於 CI）

---

## 安裝

### 1. 系統依賴

```bash
# 安裝 FFmpeg 和虛擬顯示器（CI 用）
sudo apt-get update
sudo apt-get install -y ffmpeg xvfb pulseaudio
```

### 2. Python 套件

```bash
# 建議使用虛擬環境
python3 -m venv venv
source venv/bin/activate

# 安裝專案（開發模式）
pip install -e .

# 或直接安裝依賴
pip install click openai-whisper
```

### 3. 驗證安裝

```bash
# 檢查 FFmpeg
ffmpeg -version

# 檢查 CLI
record-ai --version
```

---

## 快速範例

### 範例 1：基本螢幕錄製

```bash
# 錄製 10 秒螢幕（預設 24fps, 720p）
record-ai record --duration 10 -o demo.mp4
```

### 範例 2：Flow-Based 字幕

建立步驟檔案 `steps.json`：

```json
{
  "events": [
    {"start": 0.0, "end": 3.0, "text": "歡迎使用 record-ai"},
    {"start": 3.5, "end": 7.0, "text": "這是自動生成的字幕"},
    {"start": 7.5, "end": 10.0, "text": "感謝觀看"}
  ]
}
```

生成字幕並合併：

```bash
# 生成 SRT 字幕
record-ai subtitle --mode flow --video demo.mp4 --steps steps.json -o demo.srt

# 合併為軟字幕
record-ai merge --video demo.mp4 --subtitle demo.srt -o demo_subtitled.mp4
```

### 範例 3：Speech-Based 字幕

```bash
# 錄製包含語音的影片
record-ai record --audio --duration 30 -o narration.mp4

# 使用 Whisper 生成字幕（自動語言偵測）
record-ai subtitle --mode speech --video narration.mp4 -o narration.srt

# 合併為硬字幕
record-ai merge --video narration.mp4 --subtitle narration.srt --mode hard -o final.mp4
```

### 範例 4：一站式工作流程

```bash
# 錄製 + flow 字幕 + 合併（一個命令完成）
record-ai run --subtitle-mode flow --steps steps.json -o final.mp4

# 錄製 + speech 字幕 + 硬字幕
record-ai run --subtitle-mode speech --merge-mode hard --audio -o final.mp4
```

---

## CI/CD 使用

### GitHub Actions 範例

```yaml
jobs:
  record-demo:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4

      - name: Setup environment
        run: |
          sudo apt-get update
          sudo apt-get install -y ffmpeg xvfb
          pip install -e .

      - name: Record demo
        run: |
          # 啟動虛擬顯示器
          Xvfb :99 -screen 0 1280x720x24 &
          export DISPLAY=:99

          # 錄製並生成字幕
          record-ai run \
            --screen :99 \
            --subtitle-mode flow \
            --steps demo-steps.json \
            -o artifacts/demo.mp4

      - name: Upload artifact
        uses: actions/upload-artifact@v4
        with:
          name: demo-video
          path: artifacts/demo.mp4
```

### 無頭錄製腳本

```bash
#!/bin/bash
# ci-record.sh - 在無頭環境中錄製

# 啟動虛擬顯示器
Xvfb :99 -screen 0 1280x720x24 &
XVFB_PID=$!
export DISPLAY=:99

# 等待 Xvfb 就緒
sleep 2

# 執行錄製
record-ai record --screen :99 --duration 60 -o output.mp4
EXIT_CODE=$?

# 清理
kill $XVFB_PID

exit $EXIT_CODE
```

---

## 常見問題

### Q: 錄製時顯示 "Cannot open display"

確保 X11 顯示器可用：
```bash
echo $DISPLAY  # 應該輸出 :0 或類似值
```

在無頭環境中使用 Xvfb：
```bash
Xvfb :99 -screen 0 1280x720x24 &
export DISPLAY=:99
```

### Q: Whisper 模型下載太慢

首次執行會下載模型。可以預先下載：
```python
import whisper
whisper.load_model("base")  # 約 140MB
```

或使用較小的模型：
```bash
record-ai subtitle --mode speech --model tiny --video demo.mp4 -o demo.srt
```

### Q: 音訊錄製沒有聲音

確保 PulseAudio 正在運行：
```bash
pulseaudio --check
pulseaudio --start  # 如果沒有運行
```

### Q: 輸出檔案太大

調整錄製參數：
```bash
# 降低解析度和幀率
record-ai record --resolution 854x480 --fps 15 -o small.mp4
```

---

## 下一步

- 閱讀完整 [CLI 合約](./contracts/cli-contract.md) 了解所有選項
- 查看 [資料模型](./data-model.md) 了解內部結構
- 參考 [研究筆記](./research.md) 了解技術決策
