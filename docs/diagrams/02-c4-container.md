# C4 Level 2 — Containers

Phase 2 draft for review

This diagram opens the OnMeeting box from the [system context](01-c4-system-context.md). A "container" here means a separately running part, such as an app, a process, or a database, not specifically a Docker container. All OnMeeting backend parts come from **one repository and one Python codebase** (modular monolith) and start through Docker Compose ([ADR-0001](../adr/0001-modular-monolith-architecture.md), [ADR-0005](../adr/0005-core-technology-stack.md)).

The source model is [`structurizr/workspace.dsl`](structurizr/workspace.dsl) (view `Containers`). The Mermaid version below shows the same model for reading on GitHub.

```mermaid
flowchart TB
    users["<b>Owner · Admin · Project Manager · Member · Guest</b>"]

    subgraph OnMeeting["OnMeeting — system boundary"]
        direction TB

        subgraph Clients["Clients"]
            direction LR
            web["<b>Web Application</b><br/>React + Vite + TypeScript"]
            ext["<b>Chrome Extension</b><br/>TypeScript · P2"]
        end

        proxy["<b>Reverse Proxy</b><br/>TLS, routing, WebSocket upgrade<br/>Product open"]

        subgraph Backend["Backend — FastAPI"]
            direction LR
            api["<b>API Application</b><br/>REST, auth, meetings, approvals,<br/>tasks, documents, webhooks"]
            rt["<b>Realtime Gateway</b><br/>Live recording and<br/>voice assistant WebSockets"]
            agent["<b>Meeting Agent</b><br/>AI participant in LiveKit rooms<br/>P1"]
        end

        subgraph Data["Data"]
            direction LR
            db[("<b>Database</b><br/>PostgreSQL + pgvector")]
            broker[("<b>Message Broker</b><br/>Redis")]
            s3[("<b>Object Storage</b><br/>S3-compatible · product open")]
        end

        subgraph Workers["Background Workers — Celery"]
            direction LR
            mw["<b>Media Worker</b><br/>FFmpeg, STT, diarization"]
            aw["<b>AI Worker</b><br/>LangGraph, RAG indexing"]
            iw["<b>Integration Worker</b><br/>Approvals, Attendee · HTTPX"]
            sch["<b>Scheduler</b><br/>Celery beat sweeps"]
        end

        Local["<b>Local AI Inference</b> · optional<br/>LLM · STT · TTS · Embeddings · Rerank · Diarization<br/>vLLM, TEI, faster-whisper, pyannote (candidates)"]
    end

    subgraph External["External Systems"]
        direction LR
        livekit["<b>LiveKit</b><br/>Native meetings + Egress"]
        attendee["<b>Attendee</b><br/>External meeting bots"]
        aiapi["<b>Company AI APIs</b><br/>Hosted AI · policy permitting"]
        email["<b>Email Service</b><br/>Provider open"]
    end

    platforms["<b>Google Meet · Zoom · MS Teams</b>"]

    users -->|"HTTPS"| Clients
    Clients -->|"HTTPS · WebSocket"| proxy
    proxy -->|"REST · WebSocket"| Backend
    Backend -->|"Read/write · enqueue jobs"| Data
    Data -->|"Jobs, records, media"| Workers
    Workers -->|"Inference"| Local
    OnMeeting <-->|"LiveKit API · Attendee REST + webhooks · AI APIs · email"| External
    attendee -->|"Bot joins and records"| platforms

    classDef app fill:#2563eb,stroke:#1e40af,color:#ffffff
    classDef infra fill:#1e293b,stroke:#475569,color:#ffffff
    classDef ai fill:#0f766e,stroke:#115e59,color:#ffffff
    classDef external fill:#64748b,stroke:#475569,color:#ffffff
    classDef later fill:#2563eb,stroke:#f59e0b,color:#ffffff,stroke-width:3px
    classDef open fill:#1e293b,stroke:#94a3b8,color:#ffffff,stroke-dasharray:5 5
    class web,api,rt,mw,aw,iw,sch app
    class ext,agent later
    class db,broker infra
    class s3,proxy open
    class Local ai
    class livekit,attendee,aiapi,platforms external
    class email open
    class users app
```

## How to Read the Flow

1. Users work in the **Web Application**, or capture browser meetings with the **Chrome Extension**.
2. The **Reverse Proxy** sends REST calls to the **API Application**, and live audio streams to the **Realtime Gateway**.
3. The backend saves data to **PostgreSQL**, media to **Object Storage**, and puts long jobs into **Redis**.
4. **Celery workers** take jobs from Redis:
   - the Media Worker transcribes and diarizes;
   - the AI Worker runs the LangGraph meeting intelligence and indexes RAG data;
   - the Integration Worker executes approved actions and manages Attendee bots.
5. AI runs on **local inference** or on **company AI APIs**, chosen per capability by the data policy ([ADR-0002](../adr/0002-hybrid-ai-provider-architecture.md)). The Realtime Gateway also calls local speech and LLM inference for voice answers.
6. **LiveKit** hosts native meetings. Browsers connect to it directly over WebRTC, and Egress writes recordings to Object Storage. **Attendee** records external meetings and sends signed webhooks back.

## Containers

| Container | Technology | Responsibility |
| --- | --- | --- |
| Web Application | React, Vite, TypeScript | Meeting workspace, player and transcript, approvals, tasks, assistant chat and voice |
| Chrome Extension (P2) | TypeScript | Browser tab and microphone capture |
| Reverse Proxy | Nginx, Caddy, or Traefik (open) | TLS, routing, WebSocket upgrade, protected media delivery |
| API Application | Python, FastAPI | Authentication, authorization, meetings, transcripts, findings, approvals, native task management, documents, provider webhooks |
| Realtime Gateway | Python, FastAPI WebSockets | Live recording ingest with reconnect, voice assistant with barge-in |
| Meeting Agent (P1) | Python, LiveKit Agents (candidate) | AI participant in native meetings with audience checks |
| Media Worker | Python, Celery, FFmpeg | Media preparation, STT, diarization, timestamp alignment |
| AI Worker | Python, Celery, LangGraph | Meeting Intelligence graph, document and transcript indexing for RAG |
| Integration Worker | Python, Celery, LangGraph, HTTPX | Action Approval graph and execution, Attendee bot lifecycle and recording import |
| Scheduler | Celery beat | Recovery, reconciliation, retention, and cleanup sweeps |
| Database | PostgreSQL + pgvector | Application data, tasks, vectors, LangGraph checkpoints |
| Message Broker | Redis | Celery jobs, cache, signals. Not a source of truth. |
| Object Storage | S3-compatible (product open) | Original media, documents, recordings |
| Local AI Inference | vLLM, TEI, faster-whisper, pyannote (candidates) | Optional local models. Separate instances for batch and real-time load, so long jobs cannot slow down voice answers. |

A dashed border means not yet decided. An orange border means a later priority (P1 or P2).
