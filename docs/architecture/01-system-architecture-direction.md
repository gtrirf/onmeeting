# OnMeeting System Architecture Direction

Architecture direction · Phase 2 input

This document elaborates the accepted direction in [ADR-0001](../adr/0001-modular-monolith-architecture.md), [ADR-0002](../adr/0002-hybrid-ai-provider-architecture.md), [ADR-0003](../adr/0003-livekit-plane-and-recall-integrations.md), [ADR-0004](../adr/0004-native-tasks-module.md), [ADR-0005](../adr/0005-core-technology-stack.md), and [ADR-0006](../adr/0006-attendee-meeting-bot-provider.md). Module names, process names, queue names, and Compose layout are **proposals** for Phase 2 review. This document does not replace the required C4, sequence, ER, and LangGraph design pack ([original assignment](../requirements/original-task.md) § 3). The diagram is illustrative.

## 1. Architecture Summary

| Accepted direction | Meaning for OnMeeting |
| --- | --- |
| Modular monolith | One Python codebase and one FastAPI backend, with internal modules that own their data and expose service interfaces. |
| Separate worker processes | The same codebase starts additional entrypoints for batch, integration, and scheduled work, each consuming its own queues. |
| Independent AI inference | Local models run in separate containers, selected per capability by configuration. Cloud providers are reached through the same ports. |
| Independent external services | LiveKit (server and Egress) runs as its own deployment. Attendee runs as an independently deployed, self-hosted meeting bot service ([ADR-0006](../adr/0006-attendee-meeting-bot-provider.md)). |
| Task management | **Removed (2026-11-27, [ADR-0007](../adr/0007-phase-a-scope-refocus.md)).** ADR-0004 is superseded. Verified action items are delivered in the approved recap email. |
| Phase A and Phase B | Phase A delivers external meeting bot capture, live microphone, upload, verified intelligence, output files, and delivery. Native LiveKit meetings are Phase B and must not be blocked by Phase A. |
| Single repository, Docker Compose | One repository contains application code, configuration, and Compose files for the three-week delivery. |
| No premature microservices | Extraction requires an operational reason recorded in a new ADR. |

## 2. Process Inventory (Proposed)

| Process or service | Built from | Responsibility | Workload class |
| --- | --- | --- | --- |
| `web` | Frontend codebase | Browser application | Static or SSR |
| `proxy` | Reverse proxy image (candidate: Nginx, Caddy, or Traefik) | TLS, routing, WebSocket upgrade, protected media delivery | Edge |
| `api` | OnMeeting backend | FastAPI REST, authentication, authorization, approval decisions, job submission | Interactive request and response |
| `realtime` | OnMeeting backend, separate entrypoint | Live recording ingest WebSocket and cited text assistant sessions. Voice turns and barge-in are deferred (DEC-016). | Real-time and latency-sensitive |
| `worker-media` | OnMeeting backend | Media validation, normalization, segmentation, batch STT and diarization orchestration, alignment | Batch, long-running |
| `worker-ai` | OnMeeting backend | Meeting Intelligence graph, document parsing and indexing, re-verification after revisions | Batch, model-bound |
| `worker-integrations` | OnMeeting backend | Approval execution (approved recap email), Attendee bot lifecycle, recording import, and reconciliation, LiveKit Egress completion handling | Side-effect and external I/O |
| `scheduler` | OnMeeting backend | Periodic sweeps: stale-job recovery, approval resume reconciliation, provider reconciliation, retention, and checkpoint pruning | Periodic |
| `meeting-agent` (Phase B) | OnMeeting backend, using LiveKit Agents as a candidate | AI participant in native rooms, with audience checks before speech | Real-time media session |
| `postgres` | PostgreSQL image | Application data, pgvector, LangGraph checkpoints ([ADR-0005](../adr/0005-core-technology-stack.md)) | Data |
| `redis` | Redis | Celery broker, cache, coordination and cancellation signals. Not a source of truth. | Data |
| `object-storage` | S3-compatible store (open, see ADR-0005) | Original media, documents, derived audio, Egress outputs | Data |
| `inference-*` | Model-serving images | Local AI inference (see [Hybrid AI provider architecture](02-hybrid-ai-provider-architecture.md)) | AI inference |
| `livekit`, `livekit-egress` | LiveKit images | Native meetings and recording | External, independently deployed |
| Attendee | Official Attendee deployment: a separate Compose project in development, Kubernetes in production | External meeting bots and recording | External, independently deployed |

Separating `realtime` from `api` is proposed because voice turns and live capture must not wait behind slow REST handlers or CPU-heavy work (`NFR-PERF-002`). If early measurement shows no contention, both entrypoints may run in one container during week 1 without changing module code. That is an open decision.

## 3. Internal Module Boundaries

| Module | Owns | Exposes to other modules |
| --- | --- | --- |
| Identity and workspaces | Users, sessions, workspaces, memberships, invitations | Current principal, membership queries |
| Authorization | Roles, grants, resource policies, audience checks | `authorize(principal, action, resource)`, scoped query filters |
| Meetings and capture | Meetings, recordings, capture sessions, consent records | Capture lifecycle, recording references |
| Media processing | Media assets, processing jobs, segments, alignment data | Job submission and status |
| Transcripts and speakers | Transcript revisions, segments, speaker labels, voice profiles | Revision reads, edit commands, speaker mapping |
| Meeting intelligence | Finding sets, findings, verification records | Findings by revision, staleness updates |
| Approvals and actions | Approval requests, decisions, execution ledger, audit events | Proposal creation, decision recording, execution status |
| Tasks | **Removed (2026-11-27).** | — |
| Outputs and delivery | Transcript files, summary audio, recap email requests | Output generation and authorized download, approval-gated email sending ([ADR-0008](../adr/0008-meeting-output-files.md), [ADR-0009](../adr/0009-output-delivery.md)) |
| Knowledge and retrieval | Documents, chunks, index generations | Authorized hybrid search with citations |
| Assistant | Conversations and turns. Voice session state is deferred. | Turn execution and streaming |
| AI provider gateway | Provider registry, policies, usage records | Capability ports (ADR-0002) |
| Integrations | LiveKit adapter and the meeting bot port with the Attendee adapter (Recall.ai and Vexa as alternatives), email sender port, webhook inbox | Verified inbound events and outbound client calls |
| Observability and audit | Correlation, metrics, audit log helpers | Cross-cutting utilities |

Proposed boundary rules:

1. A module writes only its own tables. Other modules call its service interface.
2. Read-only cross-module queries go through query functions owned by the target module, so they can later become API calls.
3. Cross-module asynchronous work uses a **transactional outbox**: a record written in the same database transaction is later dispatched to a queue. This keeps events consistent with data and is the main seam for future extraction.
4. Every vendor SDK lives inside the AI provider gateway or the integrations module.
5. Authorization is a single module used by REST handlers, workers, and AI tools alike (`NFR-SEC-006`).

## 4. Illustrative Topology

```mermaid
flowchart LR
    Browser["Browser and web app"] --> Proxy["proxy"]
    Proxy --> API["api: FastAPI REST"]
    Proxy --> RT["realtime: recording and assistant WebSockets"]
    subgraph Backend["OnMeeting modular monolith: one codebase, several entrypoints"]
        API
        RT
        WM["worker-media"]
        WA["worker-ai"]
        WI["worker-integrations"]
        SCH["scheduler"]
        MA["meeting-agent, Phase B"]
    end
    subgraph Data["Data services"]
        PG[("postgres")]
        RD[("redis")]
        OS[("object storage")]
    end
    subgraph Local["Local inference, optional per capability"]
        IB["batch speech inference"]
        IR["real-time speech inference"]
        IL["LLM inference"]
        IE["embedding and rerank inference"]
    end
    Cloud["Company-provided AI APIs"]
    Backend --> Data
    WM --> IB
    WA --> IL
    WA --> IE
    RT --> IR
    RT --> IL
    RT --> IE
    Backend -.->|"policy permitting"| Cloud
    LK["LiveKit server and Egress"] --> OS
    MA --> LK
    WI --> Attendee["Attendee meeting bot service"]
    Attendee -.->|"signed webhooks"| Proxy
```

## 5. Workload and Resource Isolation

| Concern | Proposed control |
| --- | --- |
| Batch vs. real-time compute | Separate processes (`worker-media` and `worker-ai` vs. `realtime`). Separate local inference instances for batch speech and real-time speech. The voice path never consumes from batch queues. |
| Queue separation | Distinct queues for media, AI batch, integrations, and scheduled sweeps, each with its own concurrency limit and backpressure signal (`NFR-SCALE-002`). |
| Container limits | Compose resource limits per service. GPU access through Compose device reservations where a GPU is available. [Compose GPU support](https://docs.docker.com/compose/how-tos/gpu-support/). |
| Shared GPU risk | If only one GPU exists, batch and real-time inference compete for it. Options include a CPU fallback for real-time, a scheduling priority, or a time-shared single server with request priority. Pending hardware information (DEC-011). |
| Side effects | Only `worker-integrations` executes approved external actions, which keeps ledgers and retries in one place (`NFR-CONS-003`). |
| Meeting bots | Attendee bots run outside OnMeeting's processes on a separate resource pool, one bot per worker in development and one pod per bot in production, so bot load cannot degrade `realtime` voice latency. |
| Memory safety | Media workers process bounded segments and stream files to and from object storage (`NFR-PERF-004`, `NFR-COST-002`). |

## 6. Repository and Compose Layout (Proposed)

- One repository holding backend, frontend, deployment, and documentation. Within the backend, the module boundaries in Section 3 map to top-level packages.
- One primary Compose file for the core stack: `web`, `proxy`, `api`, `realtime`, workers, `scheduler`, `postgres`, `redis`, and `object-storage`.
- **Compose profiles** for optional groups, such as `local-ai` for inference containers, `livekit` for the LiveKit server and Egress, and `agent` for the Phase B meeting agent. Each delivery mode then starts only what it needs.
- **Email** needs no container in development: a mock sender is used. The real provider is open (DEC-014).
- **Attendee** runs from its own development Compose project, with its own PostgreSQL and Redis, on a separate resource pool. Its default Celery mode kills bots on restart and can mix audio between bots in one worker, so development runs one bot per worker. Webhooks require an `https://` URL, so local development needs a tunnel or locally trusted TLS, or recorded-event replay. Automated tests use the mock provider (`NFR-TEST-001`). See [Attendee meeting bot integration](03-attendee-meeting-bot-integration.md).

## 7. Future Extraction Paths

Extraction is a response to evidence, not a goal. Each candidate below lists the trigger that would justify a new ADR.

| Candidate | Trigger for extraction | Path that keeps it cheap later |
| --- | --- | --- |
| `realtime` gateway | Concurrent voice or recording sessions need independent scaling, or a different runtime | It is already a separate entrypoint. Keep session state in Redis and PostgreSQL, not in process memory. |
| Local inference servers | Already separate. They may move to dedicated GPU hosts. | Reach them only through provider ports with configurable endpoints. |
| Retrieval service | Index size or query load exceeds PostgreSQL capacity, or a dedicated vector database is adopted | All search goes through the knowledge module interface with authorization filters applied inside it. |
| Media processing | Media throughput needs separate hosts or autoscaling | Jobs are already queue-driven with idempotent inputs and object-storage handoff. |
| Integrations and webhook intake | High inbound event volume, or isolation of third-party credentials | Use an inbound webhook inbox table and outbound adapter interfaces. Secrets stay scoped to this module. |
| Meeting agent | Many simultaneous native rooms with AI participants | LiveKit Agents already runs as dispatched workers. Keep authorization calls through backend APIs. |

The following should remain in the monolith unless a strong reason appears: identity, authorization, approvals, and the execution ledger. Splitting them would turn local transactions into distributed consistency problems on the most security-sensitive paths.

## 8. Traceability and Open Items

| Area | References |
| --- | --- |
| Process model and isolation | `NFR-PERF-002`, `NFR-PERF-003`, `NFR-PERF-004`, `NFR-SCALE-001`, `NFR-SCALE-002`, `NFR-COST-002` |
| Modularity and deployment | `NFR-MAINT-001`, `NFR-MAINT-002`, `NFR-PORT-001`, `NFR-PORT-002` |
| Integrations and outputs | `FR-MTG-001` (Phase B), `FR-CAP-003` (Phase B), `FR-CAP-004`, `FR-CAP-008`, `FR-OUT-001`–`FR-OUT-004`, `NFR-INT-001`, `NFR-INT-002`, `NFR-SEC-005` |
| Consistency and security | `NFR-CONS-003`, `NFR-DUR-002`, `NFR-SEC-002`, `NFR-SEC-006` |

Open items:

- Whether `api` and `realtime` start combined or separate (DEC-011).
- MinIO image source and pinned version ([ADR-0005](../adr/0005-core-technology-stack.md): MinIO decided 2026-11-28).
- The LiveKit Egress TLS path to local MinIO (DEC-006).
- Hardware and GPU availability (DEC-011).
- Whether the meeting agent uses LiveKit Agents or a custom participant (DEC-002).
- Attendee validation tasks ([Attendee meeting bot integration](03-attendee-meeting-bot-integration.md) § 12).

[LangGraph and AI workflows research](../research/06-langgraph-and-ai-workflows.md) describes where the three proposed graphs run. [MVP decision register](../requirements/06-mvp-and-stretch-goals.md).
