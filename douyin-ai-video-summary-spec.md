# AI Short Video Summary Assistant Spec

## 1. Product Overview

### 1.1 Product Name

Working name: AI Short Video Summary Assistant

Chinese name: 短视频 AI 观看总结助手

### 1.2 Product Goal

Build an application that lets users summarize Douyin short videos without downloading the video file. The product captures what the user is already watching and hearing, then converts the playback session into text, visual observations, and structured summaries.

The product should be positioned as a user-authorized viewing assistant, not as a downloader, scraper, or platform bypass tool.

### 1.3 Core Value

Users can paste a Douyin link, open and play the video, then receive:

- A short summary
- Key points
- Timeline notes
- Extracted subtitles or on-screen text
- Important people, products, places, steps, or claims
- Optional export to notes, Markdown, or knowledge base

### 1.4 Target Users

- Content researchers
- Operators doing competitor/content analysis
- Students and knowledge workers collecting short-video notes
- Creators analyzing popular videos
- E-commerce teams reviewing product videos
- Individual users who want to save time watching videos

## 2. Compliance And Product Boundaries

### 2.1 Allowed Product Behavior

- User manually opens and plays the video.
- User explicitly authorizes screen and audio capture.
- The app analyzes the playback session.
- The app stores derived notes, transcripts, frame descriptions, and summaries.
- The app avoids storing the original full video by default.

### 2.2 Disallowed Or High-Risk Behavior

- Bypassing Douyin download restrictions.
- Extracting hidden video download URLs.
- Bulk scraping videos or comments.
- Simulating user behavior to automatically browse Douyin at scale.
- Circumventing login, DRM, access control, watermark, or anti-bot systems.
- Saving or redistributing original videos without permission.

### 2.3 Official API Note

Douyin Open Platform is useful for authorized account scenarios, such as retrieving data for videos published by an authorized user or managing publishing workflows. It should not be treated as an API for arbitrary third-party video content extraction.

For early product validation, the recommended approach is playback-based user-authorized capture.

## 3. MVP Scope

### 3.1 MVP Platform

Recommended MVP: Desktop application.

Reason:

- Screen capture is technically straightforward.
- System audio capture is more controllable than mobile.
- Users can open Douyin web, browser pages, or mirrored mobile screens.
- Development and debugging are faster than mobile app review cycles.

### 3.2 MVP User Flow

1. User opens the app.
2. User pastes a Douyin video link.
3. App shows a "Start Capture" button.
4. User opens the video in browser or mobile mirroring window.
5. User selects the target screen/window/region.
6. User clicks "Start Summary".
7. App captures audio and video frames during playback.
8. App runs speech-to-text, OCR, and visual understanding.
9. App generates a structured summary.
10. User can edit, copy, export, or save the result.

### 3.3 MVP Features

#### Required

- Link input
- Capture session start/stop
- Screen/window capture
- Audio capture
- Speech-to-text transcription
- Key frame extraction
- OCR for subtitles and on-screen text
- AI summary generation
- Markdown export
- Local history of summary records

#### Optional

- Browser extension capture
- Time-coded transcript
- Summary templates
- Tag extraction
- Product/place/person detection
- Batch processing from manually played queue
- Cloud sync

#### Out Of Scope For MVP

- Automated Douyin crawling
- Comment scraping
- Direct video download
- Mobile app
- Team workspace
- Enterprise permission model
- Creator CRM features

## 4. Technical Architecture

### 4.1 High-Level Architecture

```mermaid
flowchart LR
  A["User Plays Douyin Video"] --> B["Capture Layer"]
  B --> C["Preprocessing Layer"]
  C --> D["Understanding Layer"]
  D --> E["Fusion Layer"]
  E --> F["Summary Layer"]
  F --> G["Result UI And Export"]

  B --> B1["Screen Or Window Capture"]
  B --> B2["System Audio Capture"]

  C --> C1["Audio Chunking"]
  C --> C2["Key Frame Extraction"]
  C --> C3["Frame Deduplication"]

  D --> D1["ASR"]
  D --> D2["OCR"]
  D --> D3["Vision Model"]

  E --> E1["Timestamp Alignment"]
  E --> E2["Evidence Assembly"]

  F --> F1["Short Summary"]
  F --> F2["Timeline"]
  F --> F3["Key Claims"]
  F --> F4["Actionable Notes"]
```

### 4.2 Capture Layer

Responsibilities:

- Capture selected screen/window/region.
- Capture system audio or browser tab audio.
- Store temporary chunks during processing.
- Show recording state and permission status.

Desktop options:

- Electron `desktopCapturer`
- Tauri with native capture plugins
- Native Windows capture APIs
- FFmpeg as a local capture helper

Browser extension options:

- Chrome `tabCapture`
- Chrome `desktopCapture`
- WebRTC `getDisplayMedia`

### 4.3 Preprocessing Layer

Responsibilities:

- Split audio into chunks, for example 30 seconds each.
- Extract frames every 1-2 seconds.
- Deduplicate similar frames to reduce model cost.
- Detect black frames, loading screens, and repeated UI.
- Compress media before upload if cloud models are used.

Recommended tools:

- FFmpeg for audio/video processing
- OpenCV for frame similarity
- Local temp file manager with automatic cleanup

### 4.4 Understanding Layer

Responsibilities:

- Convert speech into transcript.
- Extract visible subtitles and text with OCR.
- Describe important frames.
- Identify scenes, objects, products, slides, steps, or UI state.

Recommended components:

- ASR: Whisper-style model, cloud ASR, or local speech recognition
- OCR: PaddleOCR, Tesseract, cloud OCR, or vision model OCR
- Vision: multimodal LLM or dedicated image captioning model

### 4.5 Fusion Layer

Responsibilities:

- Align transcript, OCR text, and visual descriptions by timestamp.
- Remove duplicate subtitles.
- Merge ASR transcript with subtitle OCR.
- Preserve evidence for each generated claim.
- Build a compact "video observation document" for the summary model.

Example fused record:

```json
{
  "start": "00:01:10",
  "end": "00:01:25",
  "speech": "这里主要讲三个投流误区...",
  "ocr": "误区一：只看点击率",
  "visual": "A presenter stands beside a slide with three bullet points.",
  "tags": ["marketing", "tutorial", "advertising"]
}
```

### 4.6 Summary Layer

Responsibilities:

- Generate summaries from fused observations.
- Support different templates.
- Provide concise and detailed modes.
- Keep uncertain details marked as uncertain.

Default output template:

- One-sentence summary
- Main points
- Timeline
- Important entities
- Actionable takeaways
- Possible missing context

## 5. Recommended Tech Stack

### 5.1 MVP Desktop Stack

Recommended stack:

- Frontend/Desktop shell: Electron + React + TypeScript
- UI: React, Tailwind CSS, Radix UI or shadcn/ui
- Local backend: Node.js worker process
- Media processing: FFmpeg
- Frame processing: OpenCV or sharp
- Local database: SQLite
- Queue/state: BullMQ optional, or local job state for MVP
- AI integration: cloud LLM/ASR/Vision APIs first
- Export: Markdown, JSON, PDF later

Why this stack:

- Electron has mature screen/window capture APIs.
- TypeScript keeps frontend and capture orchestration consistent.
- FFmpeg is reliable for audio/video chunking.
- SQLite is enough for local summary history.
- Cloud AI services reduce early model deployment complexity.

### 5.2 Alternative Lightweight Stack

If the first version should be only a browser-based prototype:

- Frontend: React + TypeScript + Vite
- Capture: WebRTC `getDisplayMedia`
- Audio: browser audio capture where supported
- Backend: Node.js + Express/Fastify
- Processing: FFmpeg server-side
- Database: SQLite or Postgres

Limitation:

- Browser audio capture can be inconsistent across browsers and operating systems.
- Capturing protected or cross-origin media may be restricted.

### 5.3 Later Enterprise Stack

When moving beyond MVP:

- Backend: Node.js/NestJS or Python/FastAPI
- Database: Postgres
- Object storage: S3-compatible storage
- Queue: Redis + BullMQ, Celery, or Temporal
- Observability: OpenTelemetry + Grafana/Prometheus
- Auth: OAuth, SSO later
- Billing: Stripe or local payment provider depending on market
- Deployment: Docker + Kubernetes or managed container service

## 6. Implementation Path

### Phase 0: Feasibility Prototype

Goal: Prove that playback-based summarization works.

Tasks:

- Build a local script that records a selected screen region for 60 seconds.
- Capture system audio.
- Extract audio transcript.
- Extract key frames.
- Run OCR on frames.
- Generate a simple summary from transcript + OCR.

Success criteria:

- Works on at least 5-10 real Douyin videos.
- Produces useful summaries without downloading source videos.
- Processing time is acceptable for short videos.

### Phase 1: Desktop MVP

Goal: Build a usable single-user desktop app.

Tasks:

- Create Electron app shell.
- Add link input and capture session UI.
- Implement window/screen selection.
- Implement start/stop capture.
- Add local processing job state.
- Add transcript, OCR, frame summary, and final summary views.
- Save sessions in SQLite.
- Export result as Markdown.

Success criteria:

- A non-technical user can summarize one video end to end.
- App gives clear permission and capture status.
- Failed capture or failed AI calls are recoverable.

### Phase 2: Quality Improvements

Goal: Improve summary quality and reduce cost.

Tasks:

- Add frame deduplication.
- Add subtitle de-duplication.
- Add timestamp alignment.
- Add summary templates.
- Add confidence and "uncertain" markings.
- Add custom prompts per use case.
- Add processing progress indicator.

Success criteria:

- Less duplicated text.
- Better timeline summaries.
- Lower AI processing cost per video.

### Phase 3: Browser Extension

Goal: Improve workflow for Douyin web users.

Tasks:

- Build Chrome extension.
- Capture current tab with user permission.
- Send audio/frame chunks to local app or backend.
- Add one-click summarize from browser toolbar.
- Support page metadata extraction where allowed.

Success criteria:

- User can summarize a web video without manually selecting a screen region.
- Permissions remain explicit and understandable.

### Phase 4: Team And Cloud Version

Goal: Support power users and teams.

Tasks:

- Add account system.
- Sync summaries.
- Add shared workspaces.
- Add tags and search.
- Add team prompt templates.
- Add cloud job queue.
- Add billing and usage limits.

Success criteria:

- Teams can build a reusable short-video research library.
- Product can support paid usage.

## 7. Data Model

### 7.1 Summary Session

```json
{
  "id": "session_001",
  "source_url": "https://www.douyin.com/...",
  "title": "optional user-entered title",
  "created_at": "2026-06-09T12:00:00Z",
  "duration_seconds": 132,
  "status": "completed",
  "summary": "...",
  "tags": ["tutorial", "ecommerce"],
  "exported": false
}
```

### 7.2 Transcript Segment

```json
{
  "session_id": "session_001",
  "start_ms": 30000,
  "end_ms": 45000,
  "text": "这条视频主要讲的是...",
  "source": "asr"
}
```

### 7.3 Frame Observation

```json
{
  "session_id": "session_001",
  "timestamp_ms": 42000,
  "ocr_text": "核心步骤",
  "vision_description": "A presenter points at a phone screen showing a product page.",
  "frame_hash": "..."
}
```

## 8. User Interface Structure

### 8.1 Main Views

- Capture view
- Processing view
- Summary result view
- History view
- Settings view

### 8.2 Capture View

Elements:

- Link input
- Source type selector: browser, screen, window, mobile mirror
- Start capture button
- Stop capture button
- Audio permission status
- Screen permission status
- Live timer

### 8.3 Result View

Elements:

- Summary tabs: concise, detailed, timeline, transcript, evidence
- Copy button
- Export Markdown button
- Regenerate button
- Template selector

## 9. Risks And Mitigations

### 9.1 Platform Compliance Risk

Risk:

The product may be perceived as bypassing Douyin platform controls.

Mitigation:

- Do not implement hidden download extraction.
- Require user-initiated playback and capture authorization.
- Avoid automated browsing and bulk collection.
- Store summaries by default, not original videos.

### 9.2 Copyright Risk

Risk:

Users may summarize or redistribute copyrighted content.

Mitigation:

- Add terms that users must have rights or legitimate use.
- Avoid storing full video by default.
- Add export warnings for commercial use.

### 9.3 Privacy Risk

Risk:

Screen capture may record unrelated sensitive content.

Mitigation:

- Support window/region capture instead of full-screen-only capture.
- Show clear recording indicator.
- Auto-delete raw temporary media.
- Let users delete sessions.

### 9.4 Technical Quality Risk

Risk:

ASR, OCR, and visual recognition may miss details.

Mitigation:

- Combine ASR + OCR + visual frame descriptions.
- Mark uncertain content.
- Show evidence snippets.
- Allow users to edit final notes.

## 10. Development Milestones

### Milestone 1: Local Feasibility

Duration: 1-2 weeks

Deliverables:

- Local capture prototype
- Audio transcript
- OCR extraction
- Basic summary output

### Milestone 2: Desktop MVP

Duration: 3-5 weeks

Deliverables:

- Electron app
- Capture UI
- Processing pipeline
- Local history
- Markdown export

### Milestone 3: Quality And Templates

Duration: 2-4 weeks

Deliverables:

- Better timestamp alignment
- Summary templates
- Frame deduplication
- Cost optimization

### Milestone 4: Browser Extension

Duration: 3-5 weeks

Deliverables:

- Chrome extension
- Tab capture
- One-click summarize
- Desktop app or cloud backend integration

## 11. Recommended First Build

The first build should be a desktop MVP using Electron, React, TypeScript, FFmpeg, SQLite, and cloud AI services.

The most important technical proof is not Douyin API access. The most important proof is whether the app can reliably convert a user-authorized playback session into a useful summary.

If that works, the product can later expand into browser extension, team workspace, creator research workflows, and authorized official API integrations.

