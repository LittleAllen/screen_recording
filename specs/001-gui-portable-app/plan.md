# Implementation Plan: GUI Portable App for AI Screen Recorder

**Branch**: `001-gui-portable-app` | **Date**: 2026-01-30 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/specs/001-gui-portable-app/spec.md`

## Summary

為現有的 AI 螢幕錄製 CLI 工具新增圖形使用者介面，並打包為可攜式應用程式（Portable folder）。使用者可在 Ubuntu 20.04+ 桌面環境下載後直接執行，無需安裝。GUI 提供繁體中文介面，支援螢幕錄製、字幕生成（流程式/語音式）、預覽與匯出等完整工作流程。錄製時自動最小化至系統匣。

## Technical Context

**Language/Version**: Python 3.10+（與現有 CLI 一致）
**Primary Dependencies**:
- PySide6（GUI 框架 - LGPL 授權、Qt 官方支援、系統匣）
- click>=8.0（現有 CLI）
- faster-whisper + CTranslate2（語音轉文字，取代 openai-whisper - 4x 效能提升、免 PyTorch）
- FFmpeg（影片處理 - 需打包）
- PyInstaller（打包為可攜式應用）

**Storage**: JSON 設定檔（./config/settings.json）
**Testing**: pytest + pytest-qt（GUI 測試）
**Target Platform**: Ubuntu 20.04+ with X11, GNOME/KDE desktop
**Project Type**: single（擴展現有專案）
**Performance Goals**:
- 應用程式啟動 < 5 秒
- UI 回應 < 200ms
- 套件大小 < 500MB

**Constraints**:
- 免安裝（portable folder）
- 離線運作（內建 Whisper small 模型 ~250MB）
- 僅繁體中文介面
- X11 螢幕擷取

**Scale/Scope**: 單一使用者桌面應用程式

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

Constitution 尚未針對此專案配置（使用預設模板）。採用以下原則：

| Gate | Status | Notes |
|------|--------|-------|
| Library-First | ✅ Pass | GUI 模組獨立於現有 CLI，可重用現有 services |
| CLI Interface | ✅ Pass | 保留現有 CLI，GUI 為額外介面 |
| Test-First | ✅ Pass | 將為 GUI 元件撰寫測試 |
| Simplicity | ✅ Pass | 使用成熟框架 PySide6，不過度工程化 |

## Project Structure

### Documentation (this feature)

```text
specs/001-gui-portable-app/
├── plan.md              # This file
├── research.md          # Phase 0 output
├── data-model.md        # Phase 1 output
├── quickstart.md        # Phase 1 output
├── contracts/           # Phase 1 output
└── tasks.md             # Phase 2 output (via /speckit.tasks)
```

### Source Code (repository root)

```text
src/
├── __init__.py
├── main.py              # CLI 入口點（現有）
├── cli/                 # CLI 模組（現有）
│   ├── commands.py
│   └── validators.py
├── gui/                 # GUI 模組（新增）
│   ├── __init__.py
│   ├── main_window.py   # 主視窗
│   ├── tray_icon.py     # 系統匣圖示
│   ├── screen_discovery.py  # 螢幕偵測
│   ├── state.py         # 應用程式狀態
│   ├── controllers/     # 控制器（GUI ↔ Service 橋接）
│   │   ├── recording_controller.py
│   │   ├── subtitle_controller.py
│   │   └── export_controller.py
│   ├── widgets/         # UI 元件
│   │   ├── recording_panel.py
│   │   ├── subtitle_panel.py
│   │   └── preview_panel.py
│   ├── dialogs/         # 對話框
│   │   ├── settings_dialog.py
│   │   ├── error_dialog.py
│   │   └── log_viewer_dialog.py
│   └── resources/       # 資源檔案
│       ├── icons/
│       └── translations/
├── lib/                 # 共用函式庫（現有）
├── models/              # 資料模型（現有，需擴展）
├── services/            # 業務邏輯（現有，需擴展）
└── config/              # 設定管理（新增）
    ├── __init__.py
    └── settings.py

tests/
├── unit/
│   ├── test_cli/        # 現有 CLI 測試
│   └── test_gui/        # GUI 元件測試
├── integration/
│   └── test_gui_workflow.py
└── contract/

build/                   # 打包腳本與輸出
├── build.py             # PyInstaller 打包腳本
├── hooks/               # PyInstaller hooks
└── dist/                # 輸出的可攜式資料夾
```

**Structure Decision**: 採用 Option 1 (Single project) 結構，在現有 `src/` 下新增 `gui/` 模組。GUI 重用現有的 `services/` 和 `models/`，保持架構一致性。

## Constitution Re-Check (Post Phase 1 Design)

| Gate | Status | Notes |
|------|--------|-------|
| Library-First | ✅ Pass | GUI 模組（`src/gui/`）獨立於 CLI（`src/cli/`），共用 services 層 |
| CLI Interface | ✅ Pass | 現有 CLI 完全保留，GUI 為獨立入口點 |
| Test-First | ✅ Pass | 規劃 pytest-qt 測試 GUI 元件 |
| Simplicity | ✅ Pass | Controllers 使用 Qt Signals/Slots 標準模式，無自定框架 |

**All gates pass.** 設計未引入新的複雜度違規。

## Phase 0 Research Summary

詳見 [research.md](./research.md)。關鍵決策：

| 項目 | 決策 | 原因 |
|------|------|------|
| GUI 框架 | PySide6 | LGPL 授權、Qt 官方維護 |
| 打包工具 | PyInstaller | Qt6 支援成熟、hooks 完善 |
| Whisper | faster-whisper + INT8 | 4x 效能、不需 PyTorch（省 ~500MB） |
| 系統匣 | QSystemTrayIcon + fallback | 跨桌面環境支援 |
| 螢幕錄製 | 重用現有 FFmpeg x11grab | 穩定、已驗證 |
| 設定管理 | JSON 檔案 in app folder | 可攜性 |
| 套件大小預估 | ~385MB | 符合 <500MB 限制 |

## Phase 1 Design Artifacts

| 文件 | 說明 |
|------|------|
| [data-model.md](./data-model.md) | 資料模型定義（AppSettings, AppState, ScreenInfo） |
| [contracts/gui-contract.md](./contracts/gui-contract.md) | GUI 元件介面合約與信號流程 |
| [quickstart.md](./quickstart.md) | 開發環境設定與快速入門 |

## Complexity Tracking

> 無需記錄 - Constitution Check 全部通過，無違規需要說明。
