# Tasks: AI-Assisted Screen Recording & Subtitle System

**Input**: Design documents from `/specs/001-ai-screen-recorder/`
**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/cli-contract.md, quickstart.md

**Tests**: Not explicitly requested in feature specification. Test tasks are OPTIONAL.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

- **Single project**: `src/`, `tests/` at repository root (per plan.md)

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and basic structure

- [x] T001 Create project directory structure per plan.md Project Structure section
- [x] T002 Create `pyproject.toml` with dependencies per [research.md §8](./research.md#8-依賴版本鎖定)
- [x] T003 [P] Create `src/__init__.py` package initializer
- [x] T004 [P] Create `src/models/__init__.py` package initializer
- [x] T005 [P] Create `src/services/__init__.py` package initializer
- [x] T006 [P] Create `src/cli/__init__.py` package initializer
- [x] T007 [P] Create `src/lib/__init__.py` package initializer
- [x] T008 Verify system dependencies (ffmpeg, xvfb) per [quickstart.md](./quickstart.md#1-系統依賴)

**Checkpoint**: Project structure ready, dependencies installable with `pip install -e .`

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

### Foundation Layer (lib/)

- [x] T009 Create custom exceptions and exit codes in `src/lib/errors.py` per [research.md §6](./research.md#6-錯誤處理與退出碼)
  - ExitCode enum (0-6, 130)
  - RecordingError, SubtitleError, FFmpegError, WhisperError classes
- [x] T010 [P] Create FFmpeg wrapper in `src/lib/ffmpeg.py` per [research.md §1](./research.md#1-ffmpeg-x11-螢幕錄製) and [§5](./research.md#5-字幕合併策略)
  - `record_screen(config: RecordingConfig) -> Path`
  - `extract_audio(video_path: Path) -> Path`
  - `merge_soft_subtitle(video: Path, subtitle: Path, output: Path)`
  - `merge_hard_subtitle(video: Path, subtitle: Path, output: Path)`
- [x] T011 [P] Create Whisper wrapper in `src/lib/whisper.py` per [research.md §2](./research.md#2-whisper-本機端模型選擇)
  - `load_model(model_name: str = "base") -> Model`
  - `transcribe(audio_path: Path, language: Optional[str] = None) -> List[Segment]`

### Data Models (models/)

- [x] T012 Create RecordingConfig and Recording models in `src/models/recording.py` per [data-model.md §1-2](./data-model.md#1-recordingconfig)
  - RecordingConfig dataclass with validation (fps 1-60, resolution, duration 1-1800)
  - Recording dataclass with state tracking
- [x] T013 [P] Create SubtitleEvent and SubtitleTrack models in `src/models/subtitle.py` per [data-model.md §3-4](./data-model.md#3-subtitleevent)
  - SubtitleEvent dataclass (index, start, end, text)
  - SubtitleTrack class with `to_srt()` and `to_ass()` methods per [research.md §4](./research.md#4-字幕格式實作)
  - SubtitleFormat, MergeMode, SubtitleMode enums per [data-model.md Enums](./data-model.md#enumerations)
- [x] T014 [P] Create StepsFile model in `src/models/steps.py` per [data-model.md §5](./data-model.md#5-stepsfile) and [research.md §7](./research.md#7-steps-file-json-schema)
  - StepEvent dataclass
  - StepsFile class with `from_json(path: Path)` factory method
  - JSON schema validation

### Shared Services

- [x] T015 Create SRT/ASS formatter service in `src/services/formatter.py` per [research.md §4](./research.md#4-字幕格式實作)
  - `format_srt(track: SubtitleTrack) -> str`
  - `format_ass(track: SubtitleTrack) -> str`
  - `save_subtitle(track: SubtitleTrack, path: Path, format: SubtitleFormat)`

**Checkpoint**: Foundation ready - user story implementation can now begin

---

## Phase 3: User Story 1+2 - Record Screen with Flow-Based Subtitles & Configure Parameters (Priority: P1) 🎯 MVP

**Goal**: Record screen with configurable parameters and generate deterministic subtitles from a steps file

**Independent Test**: Run `record-ai run --subtitle-mode flow --steps steps.json -o output.mp4` and verify output video contains correct subtitles

**Why combined**: US1 (flow-based subtitles) and US2 (configure parameters) are tightly coupled - recording parameters are required for any recording operation. They share the same CLI commands and service layer.

### Implementation for User Story 1+2

- [x] T016 [US1] Implement recorder service in `src/services/recorder.py` per [research.md §1](./research.md#1-ffmpeg-x11-螢幕錄製)
  - `start_recording(config: RecordingConfig) -> Recording`
  - `stop_recording(recording: Recording) -> Path`
  - SIGINT/SIGTERM signal handling for graceful stop
  - Max duration (30 min) enforcement
- [x] T017 [US1] Implement flow-based subtitle generator in `src/services/subtitle_flow.py` per [data-model.md Data Flow](./data-model.md#flow-based-subtitle-generation)
  - `generate_from_steps(steps_file: StepsFile) -> SubtitleTrack`
  - Deterministic timestamp mapping from steps file
- [x] T018 [US2] Implement CLI validators in `src/cli/validators.py` per [data-model.md §1 Validation](./data-model.md#1-recordingconfig)
  - `validate_display(display: str) -> str`
  - `validate_fps(fps: int) -> int`
  - `validate_resolution(resolution: str) -> Tuple[int, int]`
  - `validate_duration(duration: int) -> int`
  - `validate_output_path(path: str) -> Path`
- [x] T019 [US1] Implement `record` command in `src/cli/commands.py` per [cli-contract.md §1](./contracts/cli-contract.md#1-record-ai-record)
  - All options: --screen, --fps, --resolution, --audio, --duration, -o/--output
  - Exit code handling per research.md §6
- [x] T020 [US1] Implement `subtitle` command (flow mode) in `src/cli/commands.py` per [cli-contract.md §2](./contracts/cli-contract.md#2-record-ai-subtitle)
  - Options: --mode flow, --video, --steps, --format, -o/--output
  - Steps file validation and error handling
- [x] T021 [US1] Create CLI entry point in `src/main.py` per [cli-contract.md Global Options](./contracts/cli-contract.md#global-options)
  - Click group setup with --help, --version, --verbose, --quiet
  - Register record, subtitle commands
- [x] T022 [US1] Add `console_scripts` entry point in `pyproject.toml`
  - `record-ai = "src.main:cli"`

**Checkpoint**: `record-ai record` and `record-ai subtitle --mode flow` commands work. Can record screen with custom parameters and generate flow-based subtitles.

---

## Phase 4: User Story 3 - Generate Speech-Based Subtitles (Priority: P2)

**Goal**: Generate subtitles from spoken audio using local Whisper model

**Independent Test**: Run `record-ai subtitle --mode speech --video narration.mp4 -o output.srt` and verify subtitles match spoken content

### Implementation for User Story 3

- [x] T023 [US3] Extend `extract_audio()` in `src/lib/ffmpeg.py` for Whisper-compatible output
  - Add resampling to 16kHz mono WAV format (required by Whisper)
  - Ensure function from T010 supports optional output_path parameter
- [x] T024 [US3] Implement speech-based subtitle generator in `src/services/subtitle_stt.py` per [data-model.md Data Flow](./data-model.md#speech-based-subtitle-generation) and [research.md §2](./research.md#2-whisper-本機端模型選擇)
  - `generate_from_audio(video_path: Path, model: str = "base", language: Optional[str] = None) -> SubtitleTrack`
  - Auto language detection by default
  - Fail-safe: preserve video if Whisper fails
- [x] T025 [US3] Extend `subtitle` command for speech mode in `src/cli/commands.py` per [cli-contract.md §2](./contracts/cli-contract.md#2-record-ai-subtitle)
  - Options: --mode speech, --video, --language, --model, --format, -o/--output
  - Model selection (tiny, base, small, medium, large)

**Checkpoint**: `record-ai subtitle --mode speech` command works. Can generate subtitles from video audio.

---

## Phase 5: User Story 4 - Merge Subtitles into Video (Priority: P2)

**Goal**: Combine subtitles with video (soft or hard merge)

**Independent Test**: Run `record-ai merge --video input.mp4 --subtitle input.srt -o output.mp4` and verify output has subtitles

### Implementation for User Story 4

- [x] T026 [US4] Implement merger service in `src/services/merger.py` per [research.md §5](./research.md#5-字幕合併策略) and [data-model.md §6](./data-model.md#6-processingjob)
  - `merge_subtitles(job: ProcessingJob) -> Path`
  - Soft merge: external subtitle track
  - Hard merge: burn-in subtitles
  - Preserve original video until output is ready
- [x] T027 [US4] Create ProcessingJob model in `src/models/processing.py` per [data-model.md §6](./data-model.md#6-processingjob)
  - ProcessingJob dataclass: video_path, subtitle_path, output_path, merge_mode
  - Add `src/models/processing.py` to models/__init__.py exports
- [x] T028 [US4] Implement `merge` command in `src/cli/commands.py` per [cli-contract.md §3](./contracts/cli-contract.md#3-record-ai-merge)
  - Options: --video, --subtitle, --mode (soft/hard), -o/--output

**Checkpoint**: `record-ai merge` command works. Can merge subtitles into video with soft or hard mode.

---

## Phase 6: User Story 5 - Run Recordings in CI/CD Pipeline (Priority: P2)

**Goal**: One-command workflow for CI/CD automation (record + subtitle + merge)

**Independent Test**: Run `record-ai run --subtitle-mode flow --steps steps.json -o final.mp4` in headless environment without interactive prompts

### Implementation for User Story 5

- [x] T029 [US5] Implement `run` command in `src/cli/commands.py` per [cli-contract.md §4](./contracts/cli-contract.md#4-record-ai-run)
  - Combines record + subtitle + merge in single command
  - Options: all record options + --subtitle-mode + --steps (if flow) + --merge-mode + --keep-intermediate
  - Non-interactive execution (no prompts)
- [x] T030 [US5] Add environment variable support per [cli-contract.md Environment Variables](./contracts/cli-contract.md#environment-variables)
  - RECORD_AI_FFMPEG_PATH
  - RECORD_AI_WHISPER_MODEL
  - RECORD_AI_WHISPER_DEVICE

**Checkpoint**: `record-ai run` command works. Full workflow can execute in CI/CD without interaction.

---

## Phase 7: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories

- [x] T031 [P] Add verbose/quiet logging throughout all services
- [x] T032 [P] Add progress indicators for long-running operations (recording, Whisper)
- [x] T033 Implement graceful handling for all edge cases per [spec.md Edge Cases](./spec.md#edge-cases)
  - Display not found
  - Disk space exhaustion
  - SIGINT/SIGTERM interruption
  - Invalid steps.json
  - Missing audio device
  - Duration limit exceeded
  - Whisper timeout/failure
- [x] T034 [P] Create example `steps.json` file in `examples/demo-steps.json`
- [x] T035 Validate full workflow against quickstart.md examples
- [x] T036 [P] Update README.md with installation and usage instructions
- [x] T037 [P] Configure pre-commit hook to validate ZH-TW code comments in `.pre-commit-config.yaml`
- [x] T038 Create git commit message template for ZH-TW in `.gitmessage`
  - Template format: 類型(範圍): 簡短描述
  - Configure via `git config commit.template .gitmessage`
- [x] T039 [P] Add CONTRIBUTING.md with ZH-TW documentation guidelines per constitution.md L121-122

---

## Dependencies & Execution Order

### Phase Dependencies

```
Phase 1 (Setup)
    ↓
Phase 2 (Foundational) ← BLOCKS all user stories
    ↓
┌───────────────────────────────────────────────────┐
│  Phase 3 (US1+2: Record + Flow Subtitles) 🎯 MVP  │
│  Phase 4 (US3: Speech Subtitles)                  │  ← Can run in parallel
│  Phase 5 (US4: Merge)                             │    after Phase 2
│  Phase 6 (US5: CI/CD Run)                         │
└───────────────────────────────────────────────────┘
    ↓
Phase 7 (Polish)
```

### User Story Dependencies

| User Story | Depends On | Can Start After |
|------------|------------|-----------------|
| US1+2 (P1) | Phase 2 only | Phase 2 complete |
| US3 (P2) | Phase 2 + lib/ffmpeg audio extraction | Phase 2 complete |
| US4 (P2) | Phase 2 only | Phase 2 complete |
| US5 (P2) | US1+2 + US4 (needs record + merge) | Phase 3 + Phase 5 complete |

### Within Each User Story

- Models/lib → Services → CLI commands
- Core implementation before integration
- Story complete before moving to next priority

### Parallel Opportunities

- **Phase 1**: T003-T007 can run in parallel (package initializers)
- **Phase 2**: T010-T011 can run in parallel (lib wrappers), T012-T014 can run in parallel (models)
- **Phase 3+**: After Phase 2, US1+2, US3, US4 can run in parallel (different services)
- **Phase 7**: T031, T032, T034, T036 can run in parallel

---

## Parallel Example: Phase 2 Foundation

```bash
# After T009 (errors.py), launch in parallel:
Task: "T010 [P] Create FFmpeg wrapper in src/lib/ffmpeg.py"
Task: "T011 [P] Create Whisper wrapper in src/lib/whisper.py"

# Then, launch models in parallel:
Task: "T012 Create RecordingConfig and Recording models in src/models/recording.py"
Task: "T013 [P] Create SubtitleEvent and SubtitleTrack models in src/models/subtitle.py"
Task: "T014 [P] Create StepsFile model in src/models/steps.py"
```

---

## Implementation Strategy

### MVP First (User Story 1+2 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational (CRITICAL - blocks all stories)
3. Complete Phase 3: User Story 1+2 (Record + Flow Subtitles)
4. **STOP and VALIDATE**: Test with `record-ai record` and `record-ai subtitle --mode flow`
5. Deploy/demo if ready - core value is deliverable!

### Incremental Delivery

1. **MVP**: Setup + Foundation + US1+2 → Can record with flow subtitles
2. **+Speech**: Add US3 → Can generate subtitles from audio
3. **+Merge**: Add US4 → Can merge subtitles into video
4. **+CI/CD**: Add US5 → Full automation workflow

### Quick Validation Commands

```bash
# After Phase 3 (MVP):
record-ai record --duration 10 -o demo.mp4
record-ai subtitle --mode flow --video demo.mp4 --steps steps.json -o demo.srt

# After Phase 4:
record-ai subtitle --mode speech --video demo.mp4 -o demo_speech.srt

# After Phase 5:
record-ai merge --video demo.mp4 --subtitle demo.srt -o demo_subtitled.mp4

# After Phase 6:
record-ai run --subtitle-mode flow --steps steps.json -o final.mp4
```

---

## Notes

- [P] tasks = different files, no dependencies on incomplete tasks in same phase
- [USn] label maps task to specific user story for traceability
- All file paths are relative to repository root
- Reference documents are linked for each task - follow them for implementation details
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently
