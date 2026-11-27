# ADR-0001: Modular Monolith with Separate Workers and Inference Components

- **Status** — Accepted (architecture direction from the developer)
- **Date** — 2026-11-27
- **Scope** — System decomposition, process model, repository, and initial deployment

Details marked **proposed** below are elaborations for Phase 2 review, not part of the accepted direction.

## Context

OnMeeting combines latency-sensitive interaction (live recording, voice Q&A, native meetings) with long-running batch work (multi-hour media processing, extraction, indexing). The assignment names a FastAPI backend, workers, Docker Compose, and a reproducible local stack. It also names a three-week delivery window ([original assignment](../requirements/original-task.md) §§ 5, 8, and [MVP plan](../requirements/06-mvp-and-stretch-goals.md) § 5). A full microservices architecture would add network contracts, deployment units, and distributed failure modes that the schedule and team size cannot justify. A single process, on the other hand, would let batch inference starve real-time voice.

## Decision

1. Build OnMeeting as a **modular monolith** with **FastAPI** as the core backend. Use one Python codebase with explicit internal module boundaries.
2. Run **background workers as separate processes** from the same codebase, with separate queues for different workload classes.
3. Deploy **resource-intensive AI inference components independently**, as separate containers, when local inference is used. See [ADR-0002](0002-hybrid-ai-provider-architecture.md).
4. Do **not** introduce full microservices unless a specific operational requirement justifies it. The justification must be recorded in a new ADR.
5. Use a **single repository** and **Docker Compose** for the initial three-week delivery.
6. Document service boundaries and **future extraction paths** without extracting services prematurely.

## Consequences

- **Positive.**
  - Simple local development and transactional consistency inside one PostgreSQL database.
  - One authorization implementation shared by API, workers, and AI tools.
  - Fewer deployment units to test.
- **Positive.** Separate processes and inference containers give the resource isolation needed between batch processing and real-time voice (`NFR-PERF-002`, `NFR-SCALE-002`).
- **Negative.** Module boundaries are enforced by convention, review, and tests rather than by the network. Without discipline they erode.
- **Negative.** Scaling is per process type, not per module. This is acceptable for the declared local operating envelope, which remains open under DEC-011.
- **Follow-up.** Module ownership rules, process inventory, and extraction triggers are documented in [System architecture direction](../architecture/01-system-architecture-direction.md).

## Alternatives Considered

| Alternative | Reason not chosen |
| --- | --- |
| Single-process monolith | Batch speech and LLM work would compete with WebSocket voice sessions and API requests. |
| Full microservices | Distributed transactions, service discovery, and per-service deployment are unjustified for a three-week, Compose-based delivery. |
| Serverless functions | Poor fit for long media jobs, persistent WebSockets, GPU inference, and the reproducible local stack requirement. |

## Related Requirements

`NFR-MAINT-001`, `NFR-MAINT-002`, `NFR-PORT-001`, `NFR-PORT-002`, `NFR-PERF-003`, `NFR-SCALE-001`, `NFR-SCALE-002`, `NFR-DUR-002`. This decision partially resolves DEC-002, covering module and integration boundaries and the process model. The persistence, data model, and API choices remain open.
