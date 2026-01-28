# Feature Specification: AI-Assisted Screen Recording & Subtitle System

**Feature Branch**: `001-ai-screen-recorder`
**Created**: 2026-01-27
**Status**: Draft
**Input**: User description: "AI-Assisted Screen Recording & Subtitle System based on requirement.md"

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Record Screen with Flow-Based Subtitles (Priority: P1)

As a developer or QA engineer, I want to record my screen with predefined step-based subtitles so that I can create automated demo videos and test recordings without manual editing.

**Why this priority**: This is the core value proposition - deterministic, reproducible screen recordings with subtitles that can be fully automated in CI/CD pipelines. No dependency on AI services means guaranteed reliability.

**Independent Test**: Can be fully tested by running a CLI command with a steps file and verifying the output video contains the expected subtitles at correct timestamps.

**Acceptance Scenarios**:

1. **Given** a steps.json file with timestamped events and subtitle text, **When** I run the recording command with `--subtitle-mode flow`, **Then** the system records my screen and generates subtitles matching the predefined steps
2. **Given** a recording is in progress, **When** the recording completes, **Then** I receive an output video file with embedded or external subtitle tracks
3. **Given** I specify output format as MP4 with SRT subtitles, **When** the recording completes, **Then** both the video file and a separate .srt file are created
4. **Given** I run the same command with the same steps file multiple times, **When** recordings complete, **Then** the subtitle timing and content are identical (deterministic)

---

### User Story 2 - Configure Recording Parameters (Priority: P1)

As a user, I want to configure screen recording parameters (screen, FPS, resolution, audio) so that I can customize the recording quality and capture settings for my specific needs.

**Why this priority**: Configurable recording is essential for any usable screen recording tool. Users need control over basic capture settings to match their hardware and quality requirements.

**Independent Test**: Can be tested by running recordings with different parameter combinations and verifying output matches requested settings.

**Acceptance Scenarios**:

1. **Given** I specify `--screen :0.0` and `--fps 30`, **When** the recording starts, **Then** the system captures from the specified display at 30 frames per second
2. **Given** I want to include system audio, **When** I include an audio capture flag, **Then** the recorded video contains the audio track
3. **Given** I specify a custom resolution, **When** the recording completes, **Then** the output video matches the requested resolution
4. **Given** invalid parameters are provided, **When** I run the command, **Then** the system displays clear error messages indicating what is wrong

---

### User Story 3 - Generate Speech-Based Subtitles (Priority: P2)

As a content creator, I want to generate subtitles from spoken audio in my recording so that I can create accessible video content without manually transcribing.

**Why this priority**: Speech-to-text subtitle generation adds significant value for content creators but depends on external AI services. It builds on the core recording functionality and provides an optional enhancement.

**Independent Test**: Can be tested by recording a video with spoken narration and verifying that subtitles are generated from the audio content.

**Acceptance Scenarios**:

1. **Given** a video recording with audio containing speech, **When** I process it with speech-based subtitle mode, **Then** subtitles are generated from the spoken content using local Whisper model
2. **Given** the Whisper model is unavailable or fails, **When** subtitle generation fails, **Then** the recording is preserved and a clear error message is shown (fail-safe)
3. **Given** successful speech recognition, **When** processing completes, **Then** the raw Whisper transcript is used directly as subtitle content

---

### User Story 4 - Merge Subtitles into Video (Priority: P2)

As a user, I want to combine my subtitles with the recorded video so that I can produce a final deliverable with embedded subtitles.

**Why this priority**: Post-processing to merge subtitles is the final step in producing usable output. Users need both soft (external track) and hard (burned-in) subtitle options.

**Independent Test**: Can be tested by providing a video and subtitle file, then verifying the output contains properly merged subtitles.

**Acceptance Scenarios**:

1. **Given** a recorded video and generated SRT file, **When** I request soft subtitles, **Then** the subtitle track is added as an external selectable track
2. **Given** a recorded video and generated ASS file, **When** I request hard subtitles, **Then** the subtitles are burned into the video permanently
3. **Given** I process a video with subtitles, **When** processing completes, **Then** the original video file remains unchanged until the final output is generated

---

### User Story 5 - Run Recordings in CI/CD Pipeline (Priority: P2)

As a DevOps engineer, I want to run screen recordings automatically in CI/CD pipelines so that I can generate demo videos or test recordings as part of automated workflows.

**Why this priority**: Automation-first design is a core principle. CI integration enables automated documentation, regression testing, and demo generation.

**Independent Test**: Can be tested by executing the CLI command in a headless environment and verifying it completes without interactive prompts.

**Acceptance Scenarios**:

1. **Given** a CI environment with display server access, **When** I run the recording command, **Then** the recording completes without any interactive prompts
2. **Given** all parameters are provided via CLI flags, **When** the command executes, **Then** no user input is required during execution
3. **Given** an error occurs during recording, **When** the command fails, **Then** a non-zero exit code is returned with descriptive error output

---

### Edge Cases

- What happens when the specified display/screen does not exist? System displays error and exits with non-zero code
- How does the system handle disk space exhaustion during recording? Recording stops gracefully with error message; partial video is preserved if possible
- What happens if the recording is interrupted (SIGINT/SIGTERM)? Recording stops cleanly, saves captured content, and exits
- How does the system behave when steps.json has invalid or missing timestamps? Validation error before recording starts
- What happens when audio capture is requested but no audio device is available? Recording proceeds without audio; warning is logged
- How does the system handle recordings exceeding maximum duration? System enforces 30-minute limit; auto-stops with warning at limit
- What happens if Whisper processing times out or fails? Recording is preserved; subtitle generation skipped with error logged. Default timeout: 10 minutes (configurable via RECORD_AI_WHISPER_TIMEOUT)

## Requirements *(mandatory)*

### Functional Requirements

**Core Recording**
- **FR-001**: System MUST provide a command-line interface for all recording operations
- **FR-002**: System MUST capture screen content from a specified X11 display
- **FR-003**: System MUST support configurable frame rate (FPS) for recordings; default: 24 FPS
- **FR-004**: System MUST support configurable resolution for recordings; default: 720p (1280x720)
- **FR-005**: System MUST support optional audio capture alongside video
- **FR-006**: System MUST output recordings in MP4 format
- **FR-007**: System MUST continue recording even if AI services are unavailable (fail-safe)
- **FR-007a**: System MUST enforce a maximum recording duration of 30 minutes; auto-stop with warning at limit

**Subtitle Generation - Flow-Based**
- **FR-008**: System MUST accept a steps file (JSON format) defining subtitle events with timestamps
- **FR-009**: System MUST generate subtitles with exact timing from the steps file (deterministic)
- **FR-010**: System MUST support SRT subtitle format output
- **FR-011**: System MUST support ASS subtitle format output for advanced styling

**Subtitle Generation - Speech-Based**
- **FR-012**: System MUST extract audio from recorded video for speech processing
- **FR-013**: System MUST integrate with local Whisper model for offline speech-to-text transcript generation
- **FR-014**: System MUST preserve original audio timestamps in generated subtitles
- **FR-015**: System MUST use Whisper raw transcripts directly as subtitle content (no LLM post-processing)
- **FR-015a**: System MUST use Whisper automatic language detection by default; optional CLI override for manual language selection

**AI Integration**
- **FR-016**: Whisper STT output MUST be used directly without additional LLM processing
- **FR-017**: STT services MUST NOT modify subtitle timestamps
- **FR-018**: STT services MUST NOT control recording start/stop operations
- **FR-019**: STT service failures MUST degrade gracefully (recording preserved, subtitles skipped)

**Post-Processing**
- **FR-020**: System MUST support soft subtitle merging (external subtitle track)
- **FR-021**: System MUST support hard subtitle merging (burned into video)
- **FR-022**: System MUST preserve original video file until final output is generated

**CLI Behavior**
- **FR-023**: All CLI options MUST be explicit (no hidden defaults that affect output)
- **FR-024**: System MUST NOT require interactive input when running in CI mode
- **FR-025**: System MUST return appropriate exit codes for success and failure conditions
- **FR-026**: System MUST provide clear error messages for all failure scenarios

### Key Entities

- **Recording**: A screen capture session with associated metadata (display, FPS, resolution, audio flag, output path)
- **SubtitleEvent**: A single subtitle entry with start time, end time, and text content
- **StepsFile**: A JSON file containing an ordered list of SubtitleEvents defining the flow-based subtitle timeline
- **SubtitleTrack**: A complete set of SubtitleEvents formatted as SRT or ASS
- **ProcessingJob**: A post-processing task that combines video and subtitles with specified merge mode

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Users can start a screen recording and generate subtitles with a single CLI command
- **SC-002**: Flow-based recordings produce identical subtitle output when run with the same steps file (100% reproducibility)
- **SC-003**: Recordings complete successfully without AI services (fail-safe verification)
- **SC-004**: CI pipeline recordings complete without interactive prompts
- **SC-005**: Speech-based subtitle generation produces readable subtitles from clear audio narration
- **SC-006**: Subtitle timestamps remain within 100ms accuracy of original timing references
- **SC-007**: System handles recording failures gracefully with clear error messages and non-zero exit codes
- **SC-008**: Users can complete a full workflow (record, generate subtitles, merge) in under 5 minutes for a 1-minute video (excluding actual recording time)

## Clarifications

### Session 2026-01-27

- Q: 語音轉文字服務應使用哪種方式？ → A: 本機端 Whisper 模型（離線處理）
- Q: 字幕優化應使用哪種 LLM 服務？ → A: 不使用 LLM 優化，僅保留原始轉錄文字
- Q: 錄影時間長度限制為何？ → A: 30 分鐘（適合短片展示）
- Q: 預設錄影畫質設定為何？ → A: 24 FPS + 720p（較小檔案）
- Q: 字幕語言支援範圍為何？ → A: 自動偵測語言（Whisper 內建功能）

## Assumptions

- Ubuntu 20.04+ with X11 display server is available (Wayland support is secondary)
- FFmpeg is installed and available in the system PATH
- Whisper model is available locally for offline speech-to-text processing (no network dependency for STT)
- Display server allows screen capture (no DRM/protected content scenarios)
- Users have sufficient disk space for video output
- Steps file format follows the documented JSON schema
