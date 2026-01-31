# Quickstart: GUI Portable App for AI Screen Recorder

**Date**: 2026-01-30
**Feature**: 001-gui-portable-app

## Prerequisites

- Ubuntu 20.04+ with graphical desktop (GNOME/KDE)
- Python 3.10+
- X11 display server
- 1GB+ free disk space

## Development Setup

### 1. Clone and setup

```bash
cd /home/allenchen/projects/screen_recording
git checkout 001-gui-portable-app
```

### 2. Install system dependencies

```bash
sudo apt install -y \
    libgl1-mesa-dev \
    libxcb-xinerama0 \
    libxcb-cursor0 \
    ffmpeg \
    libxkbcommon-x11-0
```

### 3. Install Python dependencies

```bash
pip install -e ".[dev]"
pip install PySide6 faster-whisper pytest-qt
```

### 4. Run the GUI

```bash
python -m src.gui
```

### 5. Run tests

```bash
# Unit tests
pytest tests/unit/test_gui/ -v

# All tests
pytest
```

## Building Portable Package

### 1. Install build tools

```bash
pip install pyinstaller
```

### 2. Download Whisper model

```bash
python -c "
from faster_whisper import WhisperModel
model = WhisperModel('small', device='cpu', compute_type='int8')
print('Model downloaded successfully')
"
```

### 3. Build

```bash
python build/build.py
```

### 4. Output

```
build/dist/record-ai/
├── record-ai          # Main executable
├── config/            # Default config
├── models/            # Whisper model
├── logs/              # Log directory
└── lib/               # Bundled libraries
```

### 5. Run portable version

```bash
cd build/dist/record-ai
./record-ai
```

## Key Files

| File | Purpose |
|------|---------|
| `src/gui/__init__.py` | GUI entry point |
| `src/gui/main_window.py` | Main window |
| `src/gui/tray_icon.py` | System tray icon |
| `src/gui/widgets/recording_panel.py` | Recording controls |
| `src/gui/widgets/settings_panel.py` | Settings panel |
| `src/gui/widgets/subtitle_panel.py` | Subtitle generation |
| `src/gui/widgets/preview_panel.py` | Video preview |
| `src/config/settings.py` | Settings management |
| `build/build.py` | PyInstaller build script |

## Architecture Overview

```
GUI Layer (PySide6)
    │
    ▼ (Qt Signals/Slots)
Controllers (RecordingController, SubtitleController, ExportController)
    │
    ▼ (Background QThread)
Service Layer (existing: ScreenRecorder, SubtitleGenerator, Merger)
    │
    ▼ (subprocess / library calls)
External Tools (FFmpeg, faster-whisper)
```

## Common Tasks

### Add a new setting

1. Add field to the appropriate `*Settings` dataclass in `src/config/settings.py`
2. Add UI control in the relevant panel/dialog
3. Connect signal to save settings on change

### Add a new GUI panel

1. Create widget in `src/gui/widgets/`
2. Add to `MainWindow` layout
3. Connect signals to controllers

### Test GUI components

```bash
# Run with Qt test fixtures
pytest tests/unit/test_gui/ -v --tb=short
```
