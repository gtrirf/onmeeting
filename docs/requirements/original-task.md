# Project 02: AI Meeting Recorder

- **Project ID:** AI-APP-02
- **Product Type:** Full-Stack AI Web Application
- **Difficulty:** Advanced
- **Suggested Duration:** 5-7 working days
- **Primary Focus:** Long-audio speech pipelines, speaker identification, LangGraph verification workflows, and conversational RAG

## 1. Product Vision & Real-World Scenario

Every team runs dozens of product reviews, client calls, sprint standups, and technical discussions each week. Important decisions, deadlines, risks, and customer commitments get buried inside hour-long recordings that nobody has time to rewatch. Meanwhile, context that explains those calls sits in uploaded project specs, roadmaps, and past meeting notes.

Build **AI Meeting Recorder**, a complete web application where teams record live meetings directly in the browser or upload multi-hour call recordings, automatically transcribe and identify who spoke when, extract quote-verified decisions and action items, link meetings with supporting project documents, and search or talk by voice across their entire meeting history.

### End-User Journey

1. A user opens the web app and either **starts a live meeting recording** in the browser (seeing a real-time streaming transcript as people speak) or **uploads a recorded call/video** (30 to 120+ minutes) alongside related project documents (specs, proposals, PRDs).
2. Team members can optionally record a short 20-second voice sample in their profile settings so the system learns their voice and automatically labels them by name across future meetings instead of generic "Speaker 1 / Speaker 2" tags.
3. Once a meeting finishes processing, the user opens the **Meeting Workspace**: an audio/video waveform player synchronized with a speaker-labeled transcript. Clicking any sentence jumps playback to that exact moment; users can also rename unknown speakers or fix transcript lines.
4. Alongside the transcript, the app displays structured **Meeting Intelligence**: executive summary, key decisions, open questions, risks, and assigned action items. Every single item links directly back to the exact spoken quote and timestamp, and uncertain or high-impact actions (like sending a recap email or exporting tasks) wait for the user to review and approve them.
5. Across the whole workspace, the user can open **Ask Meetings** in text chat or **Live Voice Mode** to ask questions spanning weeks of calls and uploaded project docs (for example, *"What blockers did Ali raise about the payment rollout last Tuesday, and does that conflict with the launch spec?"*) and receive cited answers with clickable audio clips and doc excerpts.

## 2. Core Product Features

### 2.1 Live Capture & Long-Audio Upload Pipeline

- Record meetings live in the browser over WebSocket with incremental partial transcripts, resilient reload/disconnect recovery, and final full-audio preservation.
- Upload pre-recorded audio/video files (MP3, WAV, M4A, OGG, MP4, WEBM) processed asynchronously in the background with clear job states and failure reporting.
- Handle long multi-hour recordings reliably without exhausting memory or hitting single-request STT size/duration caps (normalizing formats, segmenting cleanly on speech pauses, and reconstructing accurate global timestamps).

### 2.2 Speaker Diarization & Voice Enrollment

- Separate multiple speakers in each recording and attach speaker turns cleanly to transcript segments.
- Allow users to enroll a short voice profile sample (with basic audio quality checks such as duration/clipping) and match speaker clusters in meetings against enrolled teammates, while keeping unmatched guests clearly labeled and editable in the UI.
- Support manual speaker merging/renaming in the meeting view, updating transcript labels and search metadata consistently.

### 2.3 Quote-Verified Meeting Intelligence

- Automatically extract structured meeting outputs: concise summary, key decisions, disagreements/risks, open questions, and owner-assigned action items.
- Every extracted decision or action item must trace back to verifiable spoken evidence (speaker, timestamp, and verbatim or normalized quote from the transcript) so the system does not invent commitments nobody made.
- Include a human-in-the-loop review and approval workflow before executing external or side-effect actions (such as publishing meeting notes, dispatching approved action items to a task board/mock integration, or sending recap summaries).

### 2.4 Cross-Meeting RAG & Spoken Assistant

- Index completed meeting transcripts together with uploaded project documents (PDF, DOCX, TXT/MD) stored in object storage.
- Support hybrid semantic + keyword search and reranking with metadata filters (date range, speaker, meeting tag/project, source type).
- Provide both chat and **Live Voice Q&A** (WebSocket STT + TTS with barge-in) where users ask spoken questions across past meetings and docs, hear concise synthesized answers, and click returned citations to play the exact audio clip or open the referenced document passage.

## 3. Project Lifecycle & Architecture Design

Follow this three-phase workflow:

1. **Phase 1: Requirements & Problem Discovery:** Study the product scenario, audio/live-recording constraints, speaker-identification edge cases, and team workflows until the system requirements are clear.
2. **Phase 2: Architecture & Design (Before Implementation):** Before writing application code, design your own system and submit four types of architecture diagrams:
   - **C4 Diagrams:** System Context, Container, and Component views showing system boundaries, speech/LLM services, storage, workers, and internal modules.
   - **Sequence Diagrams:** End-to-end interactions covering core flows (such as live recording/reconnect, long-audio batch pipeline, approval pause/resume, and live voice Q&A).
   - **Database Diagrams:** Entity-Relationship diagram modeling your chosen tables, relationships, constraints, and indexing boundaries.
   - **LangGraph Design Diagrams:** Graph topology and state-flow views showing extraction/verification nodes, conditional routing, persisted state slices, human approval interrupts, and retry/checkpoint boundaries.
3. **Phase 3: Build, Test & Evaluate:** Implement the containerized web application incrementally, verify reliability with automated tests, and measure transcription alignment, extraction quality, retrieval accuracy, and voice latency.

### Diagramming Tool Options

Choose any tool that lets you keep editable diagram sources alongside your repository:

- Mermaid (Markdown-native diagrams, great for C4, Sequence, ERDs, and LangGraph state/flow graphs)
- Draw.io / diagrams.net
- Excalidraw
- PlantUML
- Structurizr (specialized for C4 models)
- D2
- dbdiagram.io (specialized for Database ERDs)

## 4. Recommended Technology Stack & Options

You are building a complete web application. Focus your primary engineering rigor on the **audio/speech processing pipeline, speaker attribution, RAG over transcripts and docs, LangGraph verification workflows, and backend reliability**. You are encouraged to use coding agents to build a clean, responsive frontend quickly.

The options below define what tools you can choose from, not a single forced architecture. Justify your picks in your design phase.

### Backend, Data & Infrastructure

| Layer                      | Options                                                                |
| -------------------------- | ---------------------------------------------------------------------- |
| API & Real-Time Server     | FastAPI, Litestar, WebSockets, Server-Sent Events (SSE)                |
| Validation & ORM           | Pydantic, SQLAlchemy 2.x, SQLModel                                     |
| Persistence & Migrations   | PostgreSQL, Alembic                                                    |
| Vector Search              | pgvector, Qdrant, Milvus, Weaviate, Chroma                             |
| Object Storage             | MinIO, Garage, SeaweedFS (S3-compatible)                               |
| Async Jobs & Broker        | Celery, ARQ, Taskiq, Dramatiq, NATS JetStream, RabbitMQ, Redis Streams |
| Cache & Coordination       | Redis, Valkey                                                          |
| Media & Audio              | FFmpeg, Silero VAD, WebRTC VAD                                         |
| Containers & Reverse Proxy | Docker, Docker Compose, Nginx, Caddy, Traefik                          |
| Testing                    | Pytest, HTTPX, Playwright                                              |

### AI Components

| Capability                   | Options                                                                                       |
| ---------------------------- | --------------------------------------------------------------------------------------------- |
| LLM Orchestration            | LangGraph, PydanticAI, custom stateful workflow engine                                        |
| Language Models              | vLLM (OpenAI-compatible), OpenAI, Anthropic, Google Gemini                                    |
| Embeddings                   | Sentence-Transformers (BGE-M3, Qwen3-Embedding), Text Embeddings Inference, OpenAI Embeddings |
| Reranking                    | BGE-Reranker, Cohere Rerank, Jina Reranker, FlashRank                                         |
| Speech-to-Text & Diarization | faster-whisper, PyAnnote Audio, OpenAI Whisper, Deepgram                                      |
| Speaker Embeddings           | WeSpeaker, SpeechBrain, PyAnnote Embedding                                                    |
| Text-to-Speech               | Kokoro, Piper, XTTS, ElevenLabs, OpenAI TTS                                                   |
| Observability & Evaluation   | OpenTelemetry, Prometheus, Grafana, Langfuse, Ragas                                           |

### Frontend Web Application

| Layer                   | Options                                                                 |
| ----------------------- | ----------------------------------------------------------------------- |
| Web Framework           | React, Next.js, Vite, TypeScript                                        |
| Styling & UI Components | Tailwind CSS, shadcn/ui, Radix UI, Lucide                               |
| State & Data Fetching   | TanStack Query, Zustand                                                 |
| Audio & Waveform UI     | WaveSurfer.js, Web Audio API, MediaRecorder, WebSocket streaming client |

## 5. Engineering Expectations & Constraints

Designing the database schema, audio chunking/alignment mechanics, API contracts, and agent workflows is your responsibility.

- **Architecture Ownership:** Justify your design decisions before implementation (for example: how long recordings are segmented and aligned, speaker-matching thresholds, and how approval state survives restarts).
- **Long-Audio Reliability:** Long recordings must never crash workers from out-of-memory errors or silently drift out of sync. Reprocessing a meeting after prompt, model, or speaker updates must be idempotent without creating duplicate transcript chunks or action items.
- **Evidence Grounding:** Your extraction workflow must verify proposed decisions and action items against the actual transcript before persisting them as confirmed outputs.
- **Durable Approval State:** Any human review/approval pause must persist state cleanly across server or worker restarts.
- **Security & Privacy:** Enforce user/team access boundaries on recordings, voice profiles, transcripts, and uploaded documents. Stream media safely without exposing raw storage credentials or filesystem paths, and avoid logging sensitive audio or full private transcripts unnecessarily.
- **Reproducible Local Stack:** All services (frontend, API, workers, database, vector store, broker, object storage, reverse proxy) must start cleanly via Docker Compose.

## 6. Verification & Quality Bar

- Write automated unit, API, and integration tests covering audio validation, segmentation/timestamp math, speaker-matching thresholds, extraction/verification logic, authorization checks, WebSocket lifecycle/disconnects, retries/idempotency, and end-to-end pipelines using mocked AI providers.
- Create a small evaluation set of multi-speaker recordings and reference questions to measure and report:
  - Transcription/diarization accuracy and timeline alignment on a manually reviewed sample.
  - Action-item/decision extraction precision and quote verification rate.
  - Cross-meeting RAG Recall@k (with and without reranking) and voice Q&A turn latency.

## 7. Documentation & Resources

### Diagramming Tools

- [Mermaid](https://mermaid.js.org/)
- [Draw.io](https://www.drawio.com/)
- [Excalidraw](https://excalidraw.com/)
- [PlantUML](https://plantuml.com/)
- [Structurizr](https://structurizr.com/)
- [D2](https://d2lang.com/)
- [dbdiagram.io](https://dbdiagram.io/)

### Backend, Data & Infrastructure

- [FastAPI](https://fastapi.tiangolo.com/)
- [Pydantic](https://docs.pydantic.dev/)
- [SQLAlchemy](https://docs.sqlalchemy.org/)
- [SQLModel](https://sqlmodel.tiangolo.com/)
- [Alembic](https://alembic.sqlalchemy.org/)
- [PostgreSQL](https://www.postgresql.org/docs/)
- [pgvector](https://github.com/pgvector/pgvector)
- [Qdrant](https://qdrant.tech/documentation/)
- [Milvus](https://milvus.io/docs)
- [MinIO](https://min.io/docs/)
- [Celery](https://docs.celeryq.dev/)
- [ARQ](https://arq-docs.helpmanual.io/)
- [NATS JetStream](https://docs.nats.io/nats-concepts/jetstream)
- [RabbitMQ](https://www.rabbitmq.com/docs)
- [Redis](https://redis.io/docs/)
- [FFmpeg](https://ffmpeg.org/documentation.html)
- [Docker](https://docs.docker.com/)
- [Nginx](https://nginx.org/en/docs/)
- [Pytest](https://docs.pytest.org/)
- [HTTPX](https://www.python-httpx.org/)

### AI, RAG & Speech

- [LangGraph](https://langchain-ai.github.io/langgraph/)
- [LangChain](https://python.langchain.com/docs/)
- [PydanticAI](https://ai.pydantic.dev/)
- [OpenAI API](https://platform.openai.com/docs/)
- [vLLM](https://docs.vllm.ai/)
- [Sentence Transformers](https://www.sbert.net/)
- [Text Embeddings Inference](https://huggingface.co/docs/text-embeddings-inference/)
- [faster-whisper](https://github.com/SYSTRAN/faster-whisper)
- [PyAnnote Audio](https://github.com/pyannote/pyannote-audio)
- [Silero VAD](https://github.com/snakers4/silero-vad)
- [SpeechBrain](https://speechbrain.github.io/)
- [Deepgram](https://developers.deepgram.com/)
- [ElevenLabs](https://elevenlabs.io/docs)
- [Piper TTS](https://github.com/rhasspy/piper)
- [OpenTelemetry](https://opentelemetry.io/docs/)
- [Langfuse](https://langfuse.com/docs)
- [Ragas](https://docs.ragas.io/)

### Frontend

- [React](https://react.dev/)
- [Next.js](https://nextjs.org/docs)
- [Vite](https://vite.dev/)
- [TypeScript](https://www.typescriptlang.org/docs/)
- [Tailwind CSS](https://tailwindcss.com/docs)
- [shadcn/ui](https://ui.shadcn.com/)
- [TanStack Query](https://tanstack.com/query/latest/docs/framework/react/overview)
- [WaveSurfer.js](https://wavesurfer.xyz/)
- [MDN WebSockets API](https://developer.mozilla.org/en-US/docs/Web/API/WebSockets_API)
- [MDN MediaStream Recording API](https://developer.mozilla.org/en-US/docs/Web/API/MediaStream_Recording_API)

## 8. Deliverables

1. Git repository with meaningful commit history.
2. Architecture design pack containing editable C4, Sequence, Database, and LangGraph design diagrams plus written rationale for key trade-offs.
3. Full-stack containerized web application (frontend, FastAPI backend, workers, storage, reverse proxy, Docker Compose).
4. Automated test suite passing without paid external AI calls.
5. Evaluation dataset and brief quality/latency report.
6. Clear README with setup instructions and a demonstration covering live capture, long-recording processing, speaker labeling, verified action items, and cross-meeting voice Q&A.

## 9. Stretch Goals

- Add live meeting coaching alerts (detecting unanswered questions, contradictions with uploaded specs, or one speaker dominating).
- Support audio-enhancement filtering for noisy recordings before playback while keeping ASR inputs clean.
- Add calendar/webhook simulation for automatic post-meeting recap distribution after approval.
- Add bilingual or mixed-language meeting support (for example, English/Russian/Uzbek code-switching).
