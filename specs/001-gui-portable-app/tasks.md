# Tasks: GUI Portable App for AI Screen Recorder

**Input**: Design documents from `/specs/001-gui-portable-app/`
**Prerequisites**: plan.md (required), spec.md (required for user stories), research.md, data-model.md, contracts/

**Tests**: Not explicitly requested in spec. Test tasks are omitted.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization, dependency setup, and GUI module scaffolding

- [x] T001 Update pyproject.toml to add PySide6, faster-whisper, and pytest-qt dependencies
- [x] T002 Create GUI module directory structure: src/gui/__init__.py, src/gui/widgets/, src/gui/dialogs/, src/gui/resources/icons/
- [x] T003 [P] Create config module: src/config/__init__.py and src/config/settings.py with AppSettings, RecordingSettings, SubtitleSettings, UISettings dataclasses
- [x] T004 [P] Create GUI entry point in src/gui/__init__.py with QApplication initialization and main() function
- [x] T005 [P] Create build directory structure: build/build.py (PyInstaller spec scaffold), build/hooks/

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [x] T006 Implement SettingsManager in src/config/settings.py with load(), save(), reset() methods and JSON serialization per contracts/gui-contract.md §1
- [x] T007 Implement AppState and AppMode in src/gui/state.py with RecordingSession, SubtitleJob, ExportJob dataclasses per data-model.md §2
- [x] T008 [P] Implement ScreenDiscovery in src/gui/screen_discovery.py with get_available_screens() and get_primary_screen() using Qt API per contracts/gui-contract.md §5
- [x] T009 [P] Create icon resource files in src/gui/resources/icons/ (app icon, recording indicator, idle indicator, tray icons)
- [x] T010 Implement MainWindow scaffold in src/gui/main_window.py with QMainWindow, menu bar, tab/panel layout, show_error(), and show_settings() per contracts/gui-contract.md §6
- [x] T011 Implement error dialog in src/gui/dialogs/error_dialog.py with actionable Traditional Chinese error messages per FR-022

**Checkpoint**: Foundation ready - user story implementation can now begin

---

## Phase 3: User Story 1 - Launch Portable Application (Priority: P1) 🎯 MVP

**Goal**: Users can download and execute the application on Ubuntu 20.04+ without installation; GUI main window appears within 5 seconds

**Independent Test**: Execute the main entry point; verify the main window appears with all panels, Traditional Chinese labels, and no dependency errors

### Implementation for User Story 1

- [x] T012 [US1] Wire SettingsManager into MainWindow initialization in src/gui/main_window.py: load settings on startup, pass config_dir relative to app executable path per FR-004
- [x] T013 [US1] Add Traditional Chinese labels to all MainWindow UI elements (menu bar, status bar, panel titles) in src/gui/main_window.py per FR-006a
- [x] T014 [US1] Implement window close event handler in src/gui/main_window.py: save window_geometry to UISettings, handle confirm_on_close per edge case (close during recording)
- [x] T015 [US1] Create PyInstaller build spec in build/build.py: bundle PySide6, faster-whisper, CTranslate2, FFmpeg binaries, Whisper small INT8 model, icon resources per research.md §2 and §3
- [x] T016 [US1] Create portable folder layout script in build/build.py: output to build/dist/record-ai/ with config/, models/, logs/ subdirectories per research.md §7
- [x] T017 [US1] Add startup validation in src/gui/__init__.py: verify FFmpeg available, verify Whisper model present, show error dialog if missing per FR-005

**Checkpoint**: Application launches as a portable folder, displays Traditional Chinese main window, stores settings within app directory

---

## Phase 4: User Story 2 - Start Screen Recording via GUI (Priority: P1) 🎯 MVP

**Goal**: Users can start/stop screen recordings via GUI buttons with real-time timer and system tray minimization

**Independent Test**: Click "Start Recording", observe timer and red indicator, click "Stop" from tray, verify output MP4 saved to ~/Videos

### Implementation for User Story 2

- [x] T018 [US2] Implement RecordingPanel widget in src/gui/widgets/recording_panel.py with start/stop buttons, screen selector dropdown, elapsed timer display, status indicator per contracts/gui-contract.md §6 RecordingPanel
- [x] T019 [US2] Implement RecordingController in src/gui/controllers/recording_controller.py wrapping existing ScreenRecorder service with Qt Signals (recording_started, recording_stopped, recording_failed, elapsed_updated); on failure, preserve any captured content before emitting recording_failed per FR-023 and contracts/gui-contract.md §2
- [x] T020 [US2] Implement RecordingTrayIcon in src/gui/tray_icon.py with context menu (stop, show window, quit), recording status icon switching, duration tooltip per contracts/gui-contract.md §6 RecordingTrayIcon
- [x] T021 [US2] Wire RecordingPanel signals to RecordingController in src/gui/main_window.py: start_requested → controller.start(), stop_requested → controller.stop() per signal flow diagram
- [x] T022 [US2] Wire recording state transitions in src/gui/main_window.py: on recording_started → minimize to tray + set recording state; on recording_stopped → restore window + set idle state per FR-010a, FR-010b
- [x] T023 [US2] Integrate ScreenDiscovery into RecordingPanel in src/gui/widgets/recording_panel.py: populate screen dropdown on panel init, display selected screen resolution and position info as preview, pass selected screen to RecordingConfig per FR-010
- [x] T024 [US2] Implement tray icon fallback in src/gui/main_window.py: if QSystemTrayIcon.isSystemTrayAvailable() is False, showMinimized() instead per research.md §4

**Checkpoint**: Full recording workflow works via GUI: select screen → start → tray minimization → timer → stop → file saved

---

## Phase 5: User Story 3 - Configure Recording Settings via GUI (Priority: P2)

**Goal**: Users can modify recording parameters through a settings panel; settings persist between sessions

**Independent Test**: Open settings, change FPS to 60 and output folder, close and reopen app, verify settings restored and next recording uses them

### Implementation for User Story 3

- [x] T025 [US3] Implement SettingsDialog in src/gui/dialogs/settings_dialog.py with tabs for Recording, Subtitle, and UI settings per FR-011
- [x] T026 [US3] Implement Recording settings tab in src/gui/dialogs/settings_dialog.py: screen selector, resolution dropdown, FPS spinbox, audio toggle, output folder picker (default ~/Videos) per FR-012, FR-014
- [x] T027 [US3] Implement Subtitle settings tab in src/gui/dialogs/settings_dialog.py: default mode selector, Whisper model selector, output format selector, language selector per data-model.md SubtitleSettings
- [x] T028 [US3] Implement UI settings tab in src/gui/dialogs/settings_dialog.py: minimize to tray toggle, show preview toggle, confirm on close toggle per data-model.md UISettings
- [x] T029 [US3] Wire SettingsDialog to SettingsManager in src/gui/main_window.py: load current settings into dialog on open, save on OK/Apply, notify panels of changes per FR-013
- [x] T030 [US3] Connect settings changes to RecordingPanel in src/gui/main_window.py: update default recording config when settings change per acceptance scenario 1-3

**Checkpoint**: Settings fully functional: edit, save, persist, and apply to recording workflow

---

## Phase 6: User Story 4 - Generate Subtitles via GUI (Priority: P2)

**Goal**: Users can generate subtitles (flow-based or speech-based) for recordings through the GUI with progress feedback

**Independent Test**: Select a recorded video, choose "Speech-based", click Generate, observe progress bar, verify SRT file created

### Implementation for User Story 4

- [x] T031 [US4] Implement SubtitlePanel widget in src/gui/widgets/subtitle_panel.py with video file picker, mode selector (flow/speech), generate button, progress bar, status label per FR-015, FR-016, FR-017
- [x] T032 [US4] Implement SubtitleController in src/gui/controllers/subtitle_controller.py wrapping existing subtitle services with Qt Signals (generation_started, generation_progress, generation_completed, generation_failed) per contracts/gui-contract.md §3
- [x] T033 [US4] Implement flow-based subtitle UI in src/gui/widgets/subtitle_panel.py: steps.json file picker, load and display steps content per FR-018
- [x] T034 [US4] Wire SubtitlePanel signals to SubtitleController in src/gui/main_window.py: generate requested → controller.generate_flow() or controller.generate_speech() based on selected mode
- [x] T035 [US4] Update SubtitleController.generate_speech() in src/gui/controllers/subtitle_controller.py to use faster-whisper with INT8 quantized model path from SettingsManager per research.md §3
- [x] T036 [US4] Implement cancel button in SubtitlePanel and wire to SubtitleController.cancel() in src/gui/widgets/subtitle_panel.py per contracts/gui-contract.md §3

**Checkpoint**: Subtitle generation works via GUI for both modes with progress feedback and error handling

---

## Phase 7: User Story 5 - Preview and Export with Subtitles (Priority: P3)

**Goal**: Users can preview recordings with subtitle overlay and export with soft or hard subtitle embedding

**Independent Test**: Load video + SRT, preview playback with subtitles visible, export with hard subtitles, verify output video

### Implementation for User Story 5

- [x] T037 [US5] Implement PreviewPanel widget in src/gui/widgets/preview_panel.py with QMediaPlayer video playback and subtitle overlay display per FR-019
- [x] T038 [US5] Implement ExportController in src/gui/controllers/export_controller.py wrapping existing merger service with Qt Signals (export_started, export_progress, export_completed, export_failed) per contracts/gui-contract.md §4
- [x] T039 [US5] Add export controls to PreviewPanel in src/gui/widgets/preview_panel.py: soft/hard subtitle mode selector, output path picker, export button, progress bar per FR-020, FR-021
- [x] T040 [US5] Wire PreviewPanel export signals to ExportController in src/gui/main_window.py: export requested → controller.export() with selected merge mode
- [x] T041 [US5] Connect subtitle generation completion to preview in src/gui/main_window.py: after SubtitleController completes → enable preview panel with video + subtitle paths

**Checkpoint**: Complete end-to-end workflow available via GUI: record → generate subtitles → preview → export

---

## Phase 8: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories

- [x] T042 [P] Implement log viewer dialog in src/gui/dialogs/log_viewer_dialog.py: display recent activity and errors from logs/app.log per FR-024
- [x] T043 [P] Add application logging throughout src/gui/ modules: log user actions, errors, and state transitions to logs/app.log
- [x] T044 [P] Implement disk space check before recording in src/gui/controllers/recording_controller.py: warn user if less than 500MB free per edge case
- [x] T045 Verify all UI text is Traditional Chinese across all src/gui/ files per FR-006a
- [x] T046 Optimize PyInstaller build in build/build.py: add UPX compression, exclude unused modules (tkinter, test, unittest), verify package size < 500MB per SC-003
- [ ] T047 Test portable folder on fresh Ubuntu 20.04 and 22.04: verify launch, recording, subtitle generation, export work without additional apt packages per SC-006
- [ ] T048 Run quickstart.md validation: follow all steps on clean environment and verify each works

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **US1 - Launch Portable (Phase 3)**: Depends on Foundational (Phase 2)
- **US2 - Screen Recording (Phase 4)**: Depends on Foundational (Phase 2) + US1 MainWindow
- **US3 - Settings (Phase 5)**: Depends on Foundational (Phase 2) + US1 MainWindow
- **US4 - Subtitles (Phase 6)**: Depends on Foundational (Phase 2) + US1 MainWindow
- **US5 - Preview/Export (Phase 7)**: Depends on Foundational (Phase 2) + US2 (needs recordings) + US4 (needs subtitles)
- **Polish (Phase 8)**: Depends on all desired user stories being complete

### User Story Dependencies

- **User Story 1 (P1)**: Can start after Foundational - No dependencies on other stories
- **User Story 2 (P1)**: Requires US1 MainWindow scaffold as host for RecordingPanel
- **User Story 3 (P2)**: Requires US1 MainWindow scaffold as host for SettingsDialog
- **User Story 4 (P2)**: Requires US1 MainWindow scaffold as host for SubtitlePanel
- **User Story 5 (P3)**: Requires US2 (recordings exist) and US4 (subtitles exist) for full workflow

### Within Each User Story

- Models/dataclasses before controllers
- Controllers before UI widgets (signals must exist)
- UI widgets before wiring in MainWindow
- Wiring before integration testing

### Parallel Opportunities

- T003, T004, T005 can run in parallel (Phase 1: different files)
- T008, T009 can run in parallel (Phase 2: different files)
- T025, T026, T027, T028 can be developed together (Phase 5: tabs in same dialog but independent)
- US3, US4 can run in parallel after US1 is complete (different panels, different controllers)
- T042, T043, T044 can run in parallel (Phase 8: different files)

---

## Parallel Example: User Story 2

```bash
# After Foundational phase, launch these in parallel:
Task: "Implement RecordingPanel widget in src/gui/widgets/recording_panel.py"
Task: "Implement RecordingController in src/gui/controllers/recording_controller.py"
Task: "Implement RecordingTrayIcon in src/gui/tray_icon.py"

# Then wire them together sequentially:
Task: "Wire RecordingPanel signals to RecordingController in src/gui/main_window.py"
Task: "Wire recording state transitions in src/gui/main_window.py"
```

---

## Implementation Strategy

### MVP First (User Stories 1 + 2)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational (CRITICAL - blocks all stories)
3. Complete Phase 3: User Story 1 - Launch Portable Application
4. Complete Phase 4: User Story 2 - Screen Recording via GUI
5. **STOP and VALIDATE**: Test recording workflow end-to-end via GUI
6. Deploy/demo if ready - users can already record screens via GUI

### Incremental Delivery

1. Setup + Foundational → Foundation ready
2. Add US1 (Launch) + US2 (Recording) → MVP! Users can record screens
3. Add US3 (Settings) → Configurable recording
4. Add US4 (Subtitles) → Subtitle generation via GUI
5. Add US5 (Preview/Export) → Complete workflow
6. Polish → Production-ready portable application

---

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps task to specific user story for traceability
- Each user story should be independently completable and testable
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently
- Existing CLI services (ScreenRecorder, subtitle generators, merger) are reused - controllers wrap them with Qt Signals
- All UI text must be Traditional Chinese (繁體中文) per FR-006a
- faster-whisper replaces openai-whisper per research.md decision
