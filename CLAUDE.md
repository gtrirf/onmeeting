# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Read first

`AGENTS.md` holds the binding project rules (scope, phase gate, communication language, security, Git). Follow it. Key points repeated here because they are easy to miss:

- **Phase 2 — Architecture & Design.** There is no application code, build, lint, or test tooling yet. Do not create any until requirements and architecture are explicitly approved by the developer.
- **Scope (ADR-0007, 2026-11-27).**
  - **Phase A** is the core flow: Attendee bot joins Zoom, Meet, or Teams → record → transcribe and diarize → verified summary → JSON transcript and MP3 summary audio → in-platform delivery or approved recap email.
  - Live microphone, upload, enrollment, RAG with cited text Q&A, and approval stay P0, because the original assignment requires them.
  - **Phase B** is LiveKit native meetings and the meeting agent. Do not block it.
  - **Removed from current scope (2026-11-28):** live voice Q&A, a recorded deviation (DEC-016 closed). Answers can still be read aloud (FR-AST-007).
  - **Removed:** Tasks module and task reporting, Chrome extension, AI representation of absent members, analytics. Never reintroduce them without a new ADR.
- **Language:** talk to the developer in **Uzbek**. Repository documentation under `docs/` is also written in **Uzbek** (decided 2026-11-28). Only `docs/requirements/original-task.md`, `AGENTS.md`, and `CLAUDE.md` stay in English. Keep IDs, file names, code, and common technical terms unchanged.
- Do not make major architectural or provider decisions on your own — present options, trade-offs, and a recommendation, then wait for approval. Never invent benchmark results or claim functionality exists.
- Do not commit or push without developer approval. Commits and pushes are authored only by the developer: never add Co-Authored-By, Claude-Session, or "Generated with Claude Code" lines, and never change git user.name or user.email.

## Repository layout

Documentation-only repo. Everything lives under `docs/`:

- `docs/requirements/` — numbered requirement set (`01-product-vision` → `06-mvp-and-stretch-goals`) plus `original-task.md`, the original assignment. `original-task.md` is the authority for **mandatory baseline** scope; everything else is an OnMeeting extension.
- `docs/research/` — numbered Technical Research tasks (audio, STT/TTS/VAD, diarization, WebSocket streaming, RAG, LangGraph). Each one starts with a scope-update note. The body is research history.
- `docs/adr/` — numbered decision records (`NNNN-title.md`: Status, Context, Decision, Consequences, Alternatives, Related Requirements).
- `docs/architecture/` — architecture direction documents elaborating the ADRs.
- `docs/diagrams/` — Phase 2 design pack, **Mermaid only** (Structurizr was removed on 2026-11-28 at the developer's request). Files: `01-c4-system-context.md`, `02-c4-container.md`, `03-c4-components.md`, `04-c4-code.md`, `05-sequence-diagrams.md`, `06-er-diagram.md`, `07-langgraph-diagrams.md`. The developer wants each page to be **maximally simple**: one sentence on what it shows, one small top-to-bottom diagram with short labels and few edges (avoid nested subgraphs; let rows form from the edges), and a small table. Mention details that are left out in one line, not in the picture.

## How the requirement documents fit together

- **IDs are the cross-document glue.** Functional: `FR-<AREA>-NNN` (AUTH, WS, ACL, MTG, CAP, MED, STT, SPK, TRN, INT, TSK, DOC, RAG, AST, REP, APR, OUT, ANA) in `03`. TSK, REP, ANA, and parts of AST are **Removed** but kept for traceability. Non-functional: `NFR-<AREA>-NNN` (PERF, SCALE, REL, DUR, SEC, PRIV, AIQ, …) in `04`. Open decisions: `DEC-001`…`DEC-016` in the Open Decision Register of `06` (DEC-007 is removed). Removed or deferred items get a status note with date and reason. Never delete or renumber an ID. New docs should cite these IDs rather than restating requirements, and should say which DEC items they inform or resolve.
- **Source vs. priority are independent.** Each FR records its *Source* (Mandatory baseline / Required foundation / OnMeeting Extension) separately from *Priority*. `06` maps everything into P0 (Phase A core and mandatory baseline), P1 (Phase A supporting extensions), P2 (Phase B: LiveKit), Deferred (live voice Q&A), Removed, and P3 (stretch). Never let extension work displace P0.
- **Accepted architecture direction** (`docs/adr/0001`–`0010`): modular monolith on FastAPI with separate worker processes and independently deployed AI inference; hybrid, provider-agnostic AI (ports per capability, per-capability config, capability-aware fallback, data-class disclosure policy, mocks for tests); LiveKit as an independently deployed service (Phase B); Attendee as the self-hosted primary meeting bot provider through an HTTPX adapter (ADR-0006, practical validation pending, Elastic License 2.0 needs legal review, Recall.ai and Vexa are alternatives); task management is **removed** (ADR-0007 supersedes ADR-0004; do not reintroduce Plane or copy AGPL code into the repo); outputs are a JSON transcript and MP3 summary audio (ADR-0008), delivered in the platform or by approved recap email with the email provider open (ADR-0009); single repo + Docker Compose; no microservices without an ADR justifying it. Stack (ADR-0005): Celery + Redis workers, pgvector in PostgreSQL, LangGraph with PostgreSQL checkpointer (three separate graphs; OnMeeting tables are the source of truth), React + Vite + TypeScript SPA. Object storage is **MinIO, latest stable release** with the exact version pinned at setup (official community images stopped in Oct 2025). Email goes through **SMTP** (DEC-014). TTS must support **Uzbek, Russian, and English**. Only a workspace **Owner** approves recap emails (DEC-008). TTS uses the company's self-hosted AI server via an internal endpoint and API key, kept only in environment config (DEC-015); it reads the summary audio and assistant answers aloud (`FR-AST-007`). Next: review the Phase 2 design pack, then the Attendee proof of concept (DEC-006). Specific AI providers/models and numeric limits are **not selected** — treat any choice as a proposal.
- **Required architecture deliverables** (per `original-task.md` and `06` Definition of Done): editable C4 context, container, and component views, sequence diagrams, a database ER diagram, LangGraph design diagrams, and written trade-off rationale — all before implementation. Use Mermaid for all of them. Validate before committing by rendering every block with `minlag/mermaid-cli` via Docker.

## Cross-cutting principles to preserve in any design

These recur across all requirement and research docs and should shape every proposal:

- **Workspaces and roles (ADR-0010):** users create workspaces (no automatic personal workspace); a single-member workspace is private, and inviting people makes it shared. Roles are only **Owner** and **Member**. Admin and Project Manager are removed, and Guest is Phase B. Projects are labels, not permission scopes.
- Workspace/user isolation and per-resource authorization on every access, including retrieval, AI tool calls, media and output-file delivery, and recap emails.
- Evidence traceability: findings link to speaker, timestamp, and quote; decisions/action items are verified against the transcript before becoming "confirmed".
- Durable human approval for any external or side-effect action (the recap email is the main one); idempotent processing and sending.
- The AI assistant is a scoped service identity — it never impersonates anyone. Meeting-platform participant names are unverified labels, not identities.
- Automated tests must run without paid AI calls (fixtures and provider mocks): mock meeting bot provider, mock AI providers, and mock email sender.

## Research document conventions

Match the existing `docs/research/0N-*.md` files:

- Header line `Technical Research Task NN · <method>` and a statement of the source access date, noting that candidates are proposals and that no providers were called or benchmarks run (unless they actually were).
- Inline links to primary sources; tables for option comparisons; Mermaid flowcharts for pipelines; worked examples grounded in OnMeeting scenarios.
- Close with sections for traceability to FR/NFR/DEC IDs and open decisions, a glossary, and "Technical Defense Questions".

## Git conventions

Conventional commits scoped to the docs work, e.g. `docs: research RAG and hybrid retrieval`, `docs: define functional requirements and acceptance criteria`. One focused topic per commit.
