# ADR-0005: Core Technology Stack for Workers, Vector Search, AI Orchestration, and Frontend

- **Status** — Accepted (developer decision)
- **Date** — 2026-11-27
- **Scope** — Technology labels for the Phase 2 container view and implementation

## Context

[ADR-0001](0001-modular-monolith-architecture.md) fixed the process model but left the worker library, vector store, AI orchestration framework, and frontend approach as candidates. These choices appear on the C4 container diagram and shape the sequence, ER, and LangGraph diagrams. All chosen options come from the original assignment's stack lists ([original assignment](../requirements/original-task.md) § 4).

## Decision

| Concern | Decision | Main reason |
| --- | --- | --- |
| Background jobs and broker | **Celery** with **Redis** as broker | Mature and widely documented. Supports separate queues per workload class (media, AI batch, integrations, scheduled) as required by [System architecture direction](../architecture/01-system-architecture-direction.md) § 5. |
| Vector search | **pgvector** inside the main **PostgreSQL** database | No extra service. Authorization filters, metadata, and lexical search share one database and transaction boundary. This is the starting point identified in [RAG and retrieval](../research/05-rag-and-retrieval.md). |
| AI orchestration | **LangGraph** with the **PostgreSQL checkpointer** (`PostgresSaver` / `AsyncPostgresSaver`) | Matches the assignment's LangGraph design deliverables. Provides interrupt and resume and checkpointed durability ([LangGraph and AI workflows](../research/06-langgraph-and-ai-workflows.md)). |
| Frontend | **React + Vite + TypeScript** single-page application | The backend is FastAPI, so no additional Node server is needed. UI candidates include TanStack Query, shadcn/ui, WaveSurfer.js, and dnd-kit ([ADR-0004](0004-native-tasks-module.md)). |

The LangGraph usage rules follow research 06:

- Use three separate graphs: Meeting Intelligence, Assistant Turn, and Action Approval.
- OnMeeting tables remain the source of truth for findings, approvals, and the execution ledger. Checkpoints are an execution log.
- Use `sync` durability for Meeting Intelligence and Action Approval.
- Side effects happen only after interrupts and rechecks, guarded by idempotency keys.
- Enable strict msgpack deserialization and a retention job for checkpoints.

## Consequences

- **Positive.** The container view has concrete labels: `api`, `realtime`, and Celery workers, with `postgres` (application data, pgvector, LangGraph checkpoints), `redis` (Celery broker, cache, signals), and object storage.
- **Positive.** One PostgreSQL instance simplifies backup, restore, and deletion across application data, vectors, and checkpoints (`NFR-DUR-003`, `NFR-PRIV-004`).
- **Negative.**
  - Celery is primarily synchronous, so async LangGraph nodes and provider clients need an explicit event-loop strategy inside tasks. This must be validated in the first slice.
  - Celery delivery is at-least-once in failure scenarios, so task handlers must be idempotent and use the single-runner lease proposed in research 06.
- **Negative.** PostgreSQL carries transactional, vector, and checkpoint load together. Index size and query latency must be benchmarked (DEC-011). [System architecture direction](../architecture/01-system-architecture-direction.md) § 7 lists retrieval extraction as the future path.
- **Negative.** Redis is not a source of truth. Lost broker messages must be recoverable from PostgreSQL state by `scheduler` sweeps.

## Related Integration Decisions

| Concern | Decision |
| --- | --- |
| Native meetings | LiveKit, independently deployed ([ADR-0003](0003-livekit-plane-and-recall-integrations.md)). Phase B since 2026-11-27. |
| External meeting bots | Attendee, self-hosted and independently deployed. Integrated through a provider adapter using its REST API and **HTTPX**. Developer-approved primary, with validation pending ([ADR-0006](0006-attendee-meeting-bot-provider.md)). |
| Task management | **Removed (2026-11-27).** ADR-0004 is superseded by [ADR-0007](0007-phase-a-scope-refocus.md). |
| Output delivery | JSON transcript and MP3 summary audio ([ADR-0008](0008-meeting-output-files.md)). In-platform delivery and approved recap email, with the email provider open ([ADR-0009](0009-output-delivery.md)). |
| HTTP client for provider adapters | HTTPX (assignment option), with per-provider timeout and retry profiles ([ADR-0002](0002-hybrid-ai-provider-architecture.md)) |

## Not Decided by This ADR

| Concern | Status |
| --- | --- |
| Object storage | **Decided (2026-11-28): MinIO, latest stable release, with the exact version pinned at setup.** Caveat: public reports state that MinIO stopped publishing official Community Edition Docker images and binaries in October 2025 and that the community repository is in maintenance mode. We therefore build the MinIO image from source, or pin a verified existing image, and record the exact version. MinIO's license (AGPL-3.0) and maintenance status must be checked when the version is pinned. It runs unmodified as a separate service, and no MinIO code is copied into the repository. LiveKit Egress requires an `https://` S3 endpoint ([ADR-0003](0003-livekit-plane-and-recall-integrations.md)). Attendee's storage configuration is documented for AWS, and S3-compatible support must be validated ([ADR-0006](0006-attendee-meeting-bot-provider.md)). |
| ORM and migrations | Proposed: SQLAlchemy 2.x with Alembic, and Pydantic for validation (assignment options). Must cover LangGraph checkpointer table setup. |
| Reverse proxy | Proposed among Nginx, Caddy, and Traefik. TLS and WebSocket upgrade are the main requirements. |
| Authentication approach | Session and token model under DEC-003. |
| AI providers and models | DEC-010 ([ADR-0002](0002-hybrid-ai-provider-architecture.md)). |

## Related Requirements

`NFR-PORT-001`, `NFR-PORT-002`, `NFR-SCALE-002`, `NFR-DUR-002`, `NFR-CONS-001`, `NFR-CONS-003`, `FR-RAG-001`, `FR-RAG-003`, `FR-APR-002`, `FR-INT-002`. Resolves the orchestration, worker, vector store, and frontend parts of DEC-002.
