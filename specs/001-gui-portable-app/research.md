# Research Report: GUI Portable App for AI Screen Recorder

**Date**: 2026-01-30
**Feature**: 001-gui-portable-app

## 1. GUI Framework Selection

### Decision: PySide6

### Rationale
- **LGPL 授權**：允許以可攜式應用程式形式發布，無需商業授權費用
- **官方支援**：由 Qt Company 官方維護，長期相容性有保障
- **API 相容**：與 PyQt6 共享 99.9% 的 API，文件和範例可互通
- **跨平台**：原生支援 Linux、Windows、macOS

### Alternatives Considered
| 框架 | 優點 | 缺點 | 拒絕原因 |
|------|------|------|----------|
| PyQt6 | 成熟穩定 | GPL/商業授權 | 授權限制較多 |
| Tkinter | Python 內建 | 外觀老舊、功能有限 | 無系統匣支援、UI 不現代 |
| GTK4 | GNOME 原生 | KDE 整合較差 | 跨桌面相容性問題 |
| Electron | 豐富生態系 | 肥大（>150MB） | 套件大小超標 |

---

## 2. Packaging Strategy

### Decision: PyInstaller + 乾淨虛擬環境

### Rationale
- **成熟度**：PyInstaller 是 Python 打包最成熟的工具，對 PySide6 支援完善
- **大小控制**：使用乾淨虛擬環境可將套件控制在 ~150MB（不含模型）
- **內建 Hooks**：自動處理 Qt6 相依性

### Configuration
```python
# build.spec
a = Analysis(
    ['src/gui_main.py'],
    datas=[
        ('src/gui/resources/icons', 'resources/icons'),
        ('models/whisper-small', 'models'),
    ],
    binaries=[
        ('/usr/bin/ffmpeg', '.'),
        ('/usr/bin/ffprobe', '.'),
    ],
    hiddenimports=['PySide6.QtMultimedia'],
    excludes=['tkinter', 'test', 'unittest'],
)
```

### Size Optimization
1. 使用乾淨 venv（非 Anaconda）：節省 ~400MB
2. UPX 壓縮：減少 20-50%
3. 排除未使用模組（tkinter, test）

### Alternatives Considered
| 方案 | 優點 | 缺點 | 拒絕原因 |
|------|------|------|----------|
| Nuitka | 更小執行檔（2-7MB） | 編譯時間長、設定複雜 | 開發迭代速度較慢 |
| cx_Freeze | 簡單 | Qt6 支援較差 | 社群支援不足 |
| AppImage | 單一檔案 | 需額外工具鏈 | 使用者選擇 Portable folder |

---

## 3. Whisper Model Integration

### Decision: faster-whisper + INT8 量化

### Rationale
- **效能**：比 openai-whisper 快 4 倍，記憶體使用量更低
- **大小**：INT8 量化後 small 模型約 150MB（原始 ~250MB）
- **可攜性**：使用 CTranslate2 後端，無需 PyTorch（省 ~500MB）

### Model Comparison
| 模型 | 原始大小 | INT8 量化後 | 相對準確度 |
|------|----------|-------------|-----------|
| tiny | 72MB | ~40MB | 基本 |
| base | 141MB | ~80MB | 良好 |
| small | 461MB | ~150MB | 很好 |
| medium | 1.5GB | ~800MB | 優秀 |

### Integration Pattern
```python
from faster_whisper import WhisperModel

# 載入量化模型（離線模式）
model = WhisperModel(
    "models/whisper-small-int8",
    device="cpu",
    compute_type="int8"
)

segments, info = model.transcribe(audio_path)
```

### Alternatives Considered
| 方案 | 優點 | 缺點 | 拒絕原因 |
|------|------|------|----------|
| openai-whisper | 官方實作 | 需要 PyTorch（大） | 套件大小超標 |
| whisper.cpp | 極小、極快 | Python 綁定不完整 | 整合複雜度高 |
| Cloud API | 無需本地模型 | 需要網路 | 違反離線需求 |

---

## 4. System Tray Implementation

### Decision: QSystemTrayIcon + 桌面環境偵測

### Rationale
- **跨桌面**：QSystemTrayIcon 在 KDE、GNOME（需 extension）、Xfce 都有支援
- **標準化**：實作 D-Bus StatusNotifierItem 規範
- **簡單**：PySide6 原生支援，無需額外相依

### Implementation Pattern
```python
from PySide6.QtWidgets import QSystemTrayIcon, QMenu
from PySide6.QtGui import QIcon

class RecordingTrayIcon(QSystemTrayIcon):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setIcon(QIcon(":/icons/recording.png"))

        menu = QMenu()
        menu.addAction("停止錄製", self.stop_recording)
        menu.addAction("顯示視窗", self.show_window)
        menu.addSeparator()
        menu.addAction("結束", self.quit)
        self.setContextMenu(menu)

    def update_status(self, duration: str):
        self.setToolTip(f"錄製中: {duration}")
```

### Desktop Compatibility
| 桌面環境 | 支援程度 | 備註 |
|----------|----------|------|
| KDE Plasma | ✅ 完整 | 最佳支援 |
| GNOME | ⚠️ 需擴充 | AppIndicator extension |
| Xfce | ✅ 完整 | 原生支援 |
| Ubuntu Unity | ✅ 完整 | 原生支援 |

### Fallback Strategy
如果系統匣不可用，保持主視窗在工作列顯示：
```python
if QSystemTrayIcon.isSystemTrayAvailable():
    self.tray.show()
    self.hide()  # 最小化到系統匣
else:
    self.showMinimized()  # 最小化到工作列
```

---

## 5. Screen Capture Architecture

### Decision: 使用現有 FFmpeg CLI + X11

### Rationale
- **重用現有**：現有 CLI 已實作完整的 FFmpeg 螢幕錄製功能
- **穩定性**：FFmpeg 的 X11grab 是最成熟的 Linux 螢幕錄製方案
- **GUI 整合**：GUI 只需管理 subprocess，無需重新實作錄製邏輯

### Architecture
```
┌─────────────────────────────────────────────┐
│                   GUI Layer                  │
│  ┌─────────┐  ┌─────────┐  ┌─────────────┐  │
│  │Recording│  │Settings │  │  Subtitle   │  │
│  │ Panel   │  │ Panel   │  │   Panel     │  │
│  └────┬────┘  └────┬────┘  └──────┬──────┘  │
└───────┼────────────┼───────────────┼────────┘
        │            │               │
        ▼            ▼               ▼
┌─────────────────────────────────────────────┐
│              Service Layer (現有)            │
│  ┌──────────┐  ┌───────────┐  ┌──────────┐  │
│  │ Screen   │  │ Subtitle  │  │  Merger  │  │
│  │ Recorder │  │ Generator │  │ Service  │  │
│  └────┬─────┘  └─────┬─────┘  └────┬─────┘  │
└───────┼──────────────┼─────────────┼────────┘
        │              │             │
        ▼              ▼             ▼
   ┌─────────┐   ┌──────────┐   ┌─────────┐
   │ FFmpeg  │   │ faster-  │   │ FFmpeg  │
   │(x11grab)│   │ whisper  │   │ (merge) │
   └─────────┘   └──────────┘   └─────────┘
```

### Qt6 Alternative (Not Recommended)
Qt6 的 QScreenCapture 在 X11 上可用但：
- Wayland 支援實驗性且功能有限
- 不如 FFmpeg x11grab 成熟
- 需要額外處理音訊同步

---

## 6. Ubuntu 20.04 Compatibility

### Challenge
Qt6/PySide6 不在 Ubuntu 20.04 官方套件庫中（官方支援從 22.04 開始）

### Decision: 使用 pip 安裝 + 打包時內建

### Solution
1. **開發環境**：透過 pip 安裝 PySide6（自動包含 Qt6 libraries）
2. **發布**：PyInstaller 打包時會包含所有 Qt6 相依

### System Dependencies (Ubuntu 20.04)
```bash
# 必要系統套件
sudo apt install -y \
    libgl1-mesa-dev \
    libxcb-xinerama0 \
    libxcb-cursor0 \
    ffmpeg
```

### Testing Matrix
| Ubuntu 版本 | Python | PySide6 | 狀態 |
|-------------|--------|---------|------|
| 20.04 LTS | 3.10+ | via pip | ✅ 需測試 |
| 22.04 LTS | 3.10+ | via pip | ✅ 主要目標 |
| 24.04 LTS | 3.12+ | via pip | ✅ 應相容 |

---

## 7. Configuration Management

### Decision: JSON 設定檔 + 應用程式目錄內

### Rationale
- **可攜性**：設定檔放在應用程式目錄，整個資料夾可搬移
- **簡單**：JSON 格式易於人類閱讀和編輯
- **標準**：符合可攜式應用程式慣例

### Structure
```
record-ai-portable/
├── record-ai              # 主程式
├── config/
│   └── settings.json      # 使用者設定
├── models/
│   └── whisper-small/     # Whisper 模型
├── logs/
│   └── app.log            # 應用程式日誌
└── lib/                   # 相依函式庫
```

### Settings Schema
```json
{
  "recording": {
    "screen": ":0.0",
    "fps": 24,
    "resolution": "1280x720",
    "audio_enabled": false,
    "output_folder": "~/Videos"
  },
  "subtitle": {
    "default_mode": "speech",
    "whisper_model": "small",
    "output_format": "srt"
  },
  "ui": {
    "minimize_to_tray": true,
    "show_preview": true
  }
}
```

---

## 8. Package Size Estimation

| 組件 | 預估大小 |
|------|----------|
| PySide6 + Qt6 libraries | ~80MB |
| faster-whisper + CTranslate2 | ~30MB |
| Whisper small INT8 模型 | ~150MB |
| FFmpeg binaries | ~70MB |
| 應用程式程式碼 + 資源 | ~5MB |
| Python runtime | ~50MB |
| **總計** | **~385MB** |

**結論**：在 500MB 限制內 ✅

---

## Summary of Decisions

| 項目 | 決策 | 主要原因 |
|------|------|----------|
| GUI 框架 | PySide6 | LGPL 授權、官方支援 |
| 打包工具 | PyInstaller | 成熟、Qt6 支援好 |
| Whisper | faster-whisper + INT8 | 4x 效能、50% 大小 |
| 系統匣 | QSystemTrayIcon | 跨桌面、原生支援 |
| 螢幕錄製 | 現有 FFmpeg CLI | 重用、穩定 |
| 設定檔 | JSON in app folder | 可攜性 |
