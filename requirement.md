# 🛠 Technical Specification

**Project:** AI-Assisted Screen Recording & Subtitle System
**Target Platform:** Ubuntu 20.04+
**Primary Audience:** spec-kit / AI Agents / Engineers

---

## 1. Purpose

This document defines the authoritative technical specification for an AI-assisted screen recording and subtitle generation system running on Ubuntu.

It is intended to:

* Serve as the **single source of truth** for architecture and constraints
* Be consumed by **spec-kit** and AI agents as design and behavior guidance
* Enable consistent, repeatable, and automatable implementation

---

## 2. Technology Stack Overview

| Layer           | Technology        | Responsibility                             |
| --------------- | ----------------- | ------------------------------------------ |
| Orchestrator    | **Python 3**      | Workflow control, timeline, AI integration |
| Screen Capture  | **FFmpeg**        | Screen & audio recording                   |
| Subtitle Format | **SRT / ASS**     | Subtitle storage & styling                 |
| AI / NLP        | **LLM / STT**     | Subtitle generation & refinement           |
| OS              | **Ubuntu 20.04+** | Runtime environment                        |

---

## 3. System Architecture

### 3.1 Logical Architecture

```text
User / CI
 └─ CLI Command
     └─ Python Orchestrator
         ├─ Screen Recording Controller (FFmpeg)
         ├─ Event / Timeline Recorder
         ├─ AI Subtitle Generator
         ├─ Subtitle Formatter (SRT / ASS)
         └─ Video Post-Processor (FFmpeg)
```

### 3.2 Design Principles

* **Automation First** – All capabilities must be CLI-driven
* **Separation of Concerns** – Recording, subtitles, AI are isolated
* **Deterministic Timeline** – Video timing is source-of-truth
* **AI as Assistant** – AI enhances content, not control flow
* **Fail-Safe by Default** – Recording must succeed without AI

---

## 4. Module Specifications

### 4.1 Python Orchestrator

**Responsibilities**

* Start and stop screen recording
* Track timestamps and logical steps
* Invoke AI services (STT / LLM)
* Coordinate subtitle generation
* Handle errors and fallback behavior

**Constraints**

* Must not re-encode video directly
* Must not embed UI logic

---

### 4.2 Screen Recording Module

**Implementation**

* FFmpeg-based recording
* Uses `x11grab` or Wayland-compatible capture

**Capabilities**

* Full screen capture
* Configurable FPS and resolution
* Optional audio capture

**Constraints**

* Recording must not depend on AI availability
* Failure must be reported but not silent

---

### 4.3 Timeline & Event Recorder

**Purpose**

* Provide deterministic timestamps for subtitles

**Data Model (Example)**

```python
SubtitleEvent(
  start=5.2,
  end=12.8,
  text="Login to system and validate account"
)
```

**Notes**

* Timeline is authoritative
* AI cannot alter start/end times

---

## 5. Subtitle Generation Strategies

### 5.1 Strategy A – Flow-Based Subtitles (Primary)

**Description**

* Subtitle content is driven by predefined steps or events
* No dependency on audio or AI

**Use Cases**

* Automated tests
* System demos
* CI recordings

**Guarantees**

* Fully deterministic
* Reproducible

---

### 5.2 Strategy B – Speech-Based Subtitles (Optional)

**Description**

* Audio extracted from video
* Speech-to-text (STT) generates raw transcript
* LLM refines text and segmentation

**Constraints**

* Timeline alignment must respect original audio timestamps
* STT/LLM failures must not block pipeline

---

## 6. Subtitle Formatting

### 6.1 Supported Formats

| Format | Use Case                         |
| ------ | -------------------------------- |
| SRT    | Default, simple subtitles        |
| ASS    | Advanced styling and positioning |

### 6.2 Responsibilities

* Subtitle generation is separate from video rendering
* Formatting must be deterministic
* Styling must not affect timing

---

## 7. Video Post-Processing

**Implementation**

* FFmpeg subtitle merging

**Modes**

* **Soft Subtitles** – External subtitle tracks
* **Hard Subtitles** – Burned into video

**Constraints**

* Original video must remain unchanged until final stage

---

## 8. AI Usage Contract

### 8.1 AI Is Allowed To

* Improve subtitle wording
* Correct grammar
* Translate subtitles
* Summarize spoken content

### 8.2 AI Is NOT Allowed To

* Control recording start/stop
* Modify timestamps
* Decide video structure
* Drop subtitle events

### 8.3 Failure Handling

* AI failures must degrade gracefully
* Fallback = original subtitle content

---

## 9. CLI Behavior Specification

**Example Command**

```bash
record-ai \
  --screen :0.0 \
  --fps 30 \
  --steps steps.json \
  --subtitle-mode flow \
  --output demo.mp4
```

**Rules**

* CLI must be scriptable
* All options must be explicit
* No interactive prompts in CI mode

---

## 10. Non-Goals

* Live streaming or real-time subtitles
* OBS-level editing features
* GUI-first workflows
* DRM or protected content capture

---

## 11. Future Extensions (Non-Binding)

* Automatic video summaries
* Multi-language subtitle output
* PPT / Markdown documentation generation
* Optional GUI wrapper

---

## 12. Spec-Kit Alignment Rules

* This document is **authoritative**
* All future specs must reference this file
* AI agents must comply with constraints herein
* Any deviation requires spec update

---

**End of Technical Specification**

