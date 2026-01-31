# Feature Specification: GUI Portable App for AI Screen Recorder

**Feature Branch**: `001-gui-portable-app`
**Created**: 2026-01-29
**Updated**: 2026-01-30
**Status**: Draft
**Input**: User description: "應用程式打算在 ubuntu gui 的環境上運行，所以希望提供 gui 介面可以使用。另外，希望可以不用安裝就可以直接使用，開啟即可運行"

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Launch Portable Application (Priority: P1)

As a user on an Ubuntu desktop, I want to download and run the screen recording application directly without any installation steps, so I can start using it immediately without affecting my system configuration.

**Why this priority**: This is the core requirement for the "portable" aspect. Users should be able to download a single package and run it instantly without system administrator privileges or complex setup.

**Independent Test**: Download the application package, double-click the executable, and verify the main window appears within seconds. No installation wizard, no dependency errors.

**Acceptance Scenarios**:

1. **Given** a user downloads the application package on Ubuntu 20.04+, **When** they execute the main file, **Then** the application's GUI window appears within 5 seconds
2. **Given** the user has no special software installed beyond a standard Ubuntu desktop, **When** they launch the application, **Then** it runs successfully without missing dependency errors
3. **Given** the application is closed, **When** the user checks their system, **Then** no files are left outside the application folder (no ~/.config entries, no system-wide changes)

---

### User Story 2 - Start Screen Recording via GUI (Priority: P1)

As a user, I want to start and stop screen recordings using graphical buttons instead of typing CLI commands, so I can create recordings intuitively without memorizing command syntax.

**Why this priority**: This addresses the primary goal of making the application accessible to users who are not comfortable with command-line interfaces.

**Independent Test**: A user can click "Start Recording", see visual feedback during recording, and click "Stop" to save the recording, all without touching the terminal.

**Acceptance Scenarios**:

1. **Given** the application is running, **When** I click the "Start Recording" button, **Then** recording begins and a visual indicator (timer/red dot) shows recording is active
2. **Given** a recording is in progress, **When** I click the "Stop Recording" button, **Then** the recording stops and the output file is saved to the designated location
3. **Given** I want to select which screen to record, **When** I open the screen selection dropdown, **Then** I see a list of available displays/monitors to choose from

---

### User Story 3 - Configure Recording Settings via GUI (Priority: P2)

As a user, I want to adjust recording parameters (resolution, FPS, audio capture, output folder) through a settings panel, so I can customize recordings without editing config files or learning CLI flags.

**Why this priority**: Configurable settings are essential for flexibility, but users can still create useful recordings with default settings, making this secondary to core recording functionality.

**Independent Test**: User opens settings panel, changes FPS to 60, enables audio capture, and verifies next recording uses these settings.

**Acceptance Scenarios**:

1. **Given** I open the Settings panel, **When** I change the FPS setting from 24 to 60, **Then** the next recording is captured at 60 frames per second
2. **Given** I enable audio capture in settings, **When** I start a new recording, **Then** the output video includes system audio
3. **Given** I set a custom output folder, **When** recordings are saved, **Then** they appear in my specified folder
4. **Given** I change settings, **When** I close and reopen the application, **Then** my settings are preserved

---

### User Story 4 - Generate Subtitles via GUI (Priority: P2)

As a content creator, I want to generate subtitles for my recordings using the GUI, choosing between flow-based (predefined steps) or speech-based (Whisper) modes, so I can create accessible content without command-line knowledge.

**Why this priority**: Subtitle generation is a key differentiator of this application but builds on top of the core recording capability.

**Independent Test**: User selects a recorded video, chooses "Speech-based Subtitles", clicks "Generate", and receives an SRT file.

**Acceptance Scenarios**:

1. **Given** I have a recorded video, **When** I select it and click "Generate Subtitles", **Then** I see options for flow-based or speech-based generation
2. **Given** I select speech-based subtitle mode, **When** processing completes, **Then** an SRT file is created alongside my video
3. **Given** subtitle generation is in progress, **When** I view the status, **Then** I see a progress indicator showing the processing state
4. **Given** subtitle generation fails, **When** I view the result, **Then** I see a clear error message explaining the issue

---

### User Story 5 - Preview and Export with Subtitles (Priority: P3)

As a user, I want to preview my recording with subtitles and export the final video with embedded or burned-in subtitles, all through the GUI.

**Why this priority**: This completes the end-to-end workflow but requires both recording and subtitle generation to be working first.

**Independent Test**: User loads a video and SRT file, previews the combination, and exports with hard subtitles.

**Acceptance Scenarios**:

1. **Given** I have a video and subtitle file, **When** I open the preview panel, **Then** I can see the video playing with subtitles overlaid
2. **Given** I am ready to export, **When** I choose "Hard Subtitles" and click Export, **Then** a new video is created with subtitles burned in
3. **Given** I choose "Soft Subtitles" export, **When** export completes, **Then** the video has a selectable subtitle track

---

### Edge Cases

- What happens if the user tries to run the application on a non-Ubuntu Linux distribution? The application attempts to run and displays a compatibility warning if unsupported features are detected.
- What happens if the application folder is moved while the application is running? Settings and output paths continue to work using relative paths where possible.
- How does the application handle a recording when disk space runs out? Recording stops gracefully with a warning dialog showing how much was captured.
- What happens if the user closes the window during an active recording? A confirmation dialog appears asking whether to stop and save, continue recording minimized, or cancel the close action.
- What happens if the Whisper model file is missing or corrupted? A clear error dialog explains the issue and offers to re-download or locate the model file.

## Requirements *(mandatory)*

### Functional Requirements

**Portable Application**
- **FR-001**: The application MUST be distributed as a portable folder containing all executables, libraries, and resources
- **FR-002**: The application MUST run on Ubuntu 20.04+ desktop without requiring system installation
- **FR-003**: The application MUST NOT require root/sudo privileges to run
- **FR-004**: The application MUST store all configuration and temporary files within its own directory or a user-specified location
- **FR-005**: The application MUST bundle all required dependencies (including Whisper small model, ~250MB) to enable offline operation

**GUI - Main Window**
- **FR-006**: The application MUST provide a graphical window with controls for all recording operations
- **FR-006a**: The GUI MUST display all text, labels, and messages in Traditional Chinese (繁體中文)
- **FR-007**: The GUI MUST display current recording status (idle, recording, processing) with clear visual indicators
- **FR-008**: The GUI MUST provide Start and Stop buttons for recording control
- **FR-009**: The GUI MUST display recording duration in real-time during capture
- **FR-010**: The GUI MUST show a preview of the selected screen/monitor before recording starts
- **FR-010a**: The application MUST automatically minimize to system tray when recording starts, displaying a status icon
- **FR-010b**: The system tray icon MUST provide quick access to stop recording and show current recording duration

**GUI - Settings**
- **FR-011**: The GUI MUST provide a Settings panel accessible from the main window
- **FR-012**: Users MUST be able to configure: screen/monitor selection, resolution, FPS, audio capture toggle, output folder (default: ~/Videos)
- **FR-013**: The application MUST save settings persistently between sessions (in portable storage)
- **FR-014**: The Settings panel MUST show current/default values for all configurable options

**GUI - Subtitle Generation**
- **FR-015**: The GUI MUST provide interface for subtitle generation from existing recordings
- **FR-016**: Users MUST be able to select between flow-based and speech-based subtitle modes
- **FR-017**: The GUI MUST display progress during subtitle generation
- **FR-018**: The GUI MUST allow users to load and edit a steps.json file for flow-based subtitles

**GUI - Preview and Export**
- **FR-019**: The application MUST provide video preview functionality with subtitle overlay
- **FR-020**: Users MUST be able to choose between soft and hard subtitle embedding for export
- **FR-021**: The GUI MUST display export progress and notify upon completion

**Error Handling**
- **FR-022**: All errors MUST be displayed to users via dialog boxes with actionable messages
- **FR-023**: Recording failures MUST preserve any captured content where possible
- **FR-024**: The application MUST provide a way to view recent activity/error logs

### Key Entities

- **Application Package**: The self-contained portable folder containing all executables, libraries, models, and default configurations
- **User Settings**: Persistent configuration including recording parameters, UI preferences, and output paths. Stored in a portable configuration file within the application directory
- **Recording Session**: An active or completed screen capture with associated metadata (duration, settings used, output file path)
- **Subtitle Project**: A pairing of video file and subtitle file (SRT/ASS) with generation mode and status

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: A new user can download the application and start their first recording within 2 minutes, without reading documentation
- **SC-002**: The application launches and displays the main window in under 5 seconds on standard hardware
- **SC-003**: The complete application package is under 500 MB in size (including Whisper model)
- **SC-004**: 95% of user actions receive visual feedback within 200 milliseconds
- **SC-005**: Users can complete a full workflow (record, generate subtitles, export) using only mouse clicks and the GUI
- **SC-006**: The application runs successfully on a fresh Ubuntu 20.04 LTS installation without additional package installation
- **SC-007**: User satisfaction rating of at least 4/5 for "ease of use" in feedback surveys

## Clarifications

### Session 2026-01-30

- Q: Whisper 模型大小選擇？ → A: small 模型（約 250MB）- 平衡速度與準確度
- Q: 介面語言？ → A: 僅繁體中文介面
- Q: 發布格式？ → A: Portable folder（資料夾含多個檔案）
- Q: 預設輸出位置？ → A: 使用者家目錄的「影片」資料夾（~/Videos）
- Q: 錄製時視窗行為？ → A: 自動最小化到系統匣（顯示錄製狀態圖示）

## Assumptions

- Users have Ubuntu 20.04+ with a graphical desktop environment (GNOME, KDE, etc.)
- X11 display server is available (Wayland support is not required in initial version)
- Users have at least 1GB of free disk space for the application and recordings
- Target machines have at least 4GB RAM for Whisper model loading
- Users have permission to execute downloaded files (no enterprise restrictions blocking execution)
- Display server allows screen capture (no DRM/protected content scenarios)
