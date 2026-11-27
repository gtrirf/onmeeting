# C4 Level 2 — Containers

Phase 2 draft for review

This diagram opens the OnMeeting box from the [system context](01-c4-system-context.md). A "container" here means a separately running part, such as an app, a process, or a database, not specifically a Docker container. All OnMeeting backend parts come from **one repository and one Python codebase** (modular monolith) and start through Docker Compose ([ADR-0001](../adr/0001-modular-monolith-architecture.md), [ADR-0005](../adr/0005-core-technology-stack.md)).

Scope is Phase A ([ADR-0007](../adr/0007-phase-a-scope-refocus.md)). The Chrome extension was removed. The meeting agent and LiveKit are Phase B.

The source model is [`structurizr/workspace.dsl`](structurizr/workspace.dsl) (view `Containers`). The Mermaid version below shows the same model for reading on GitHub.

```mermaid
flowchart TB
    users["<b>Owner · Admin · Project Manager · Member · Guest</b>"]

    subgraph OnMeeting["OnMeeting — system boundary"]
        direction TB

        web["<b>Web Application</b><br/>React + Vite + TypeScript"]

        proxy["<b>Reverse Proxy</b><br/>TLS, routing, WebSocket upgrade<br/>Product open"]

        subgraph Backend["Backend — FastAPI"]
            direction LR
            api["<b>API Application</b><br/>REST, auth, meetings, outputs,<br/>approvals, documents, webhooks"]
            rt["<b>Realtime Gateway</b><br/>Live recording and<br/>text assistant WebSockets"]
            agent["<b>Meeting Agent</b><br/>AI participant in LiveKit rooms<br/>Phase B"]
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
            aw["<b>AI Worker</b><br/>LangGraph, output files, RAG"]
            iw["<b>Integration Worker</b><br/>Recap email, Attendee · HTTPX"]
            sch["<b>Scheduler</b><br/>Celery beat sweeps"]
        end

        Local["<b>Local AI Inference</b> · optional<br/>LLM · STT · TTS · Embeddings · Rerank · Diarization<br/>vLLM, TEI, faster-whisper, pyannote (candidates)"]
    end

    subgraph External["External Systems"]
        direction LR
        livekit["<b>LiveKit</b> · Phase B<br/>Native meetings + Egress"]
        attendee["<b>Attendee</b><br/>External meeting bots"]
        aiapi["<b>Company AI APIs</b><br/>Hosted AI · policy permitting"]
        email["<b>Email Service</b><br/>Approved recaps · provider open"]
    end

    platforms["<b>Google Meet · Zoom · MS Teams</b>"]

    users -->|"HTTPS"| web
    web -->|"HTTPS · WebSocket"| proxy
    proxy -->|"REST · WebSocket"| Backend
    Backend -->|"Read/write · enqueue jobs"| Data
    Data -->|"Jobs, records, media"| Workers
    Workers -->|"Inference"| Local
    OnMeeting <-->|"Attendee REST + webhooks · AI APIs · email · LiveKit in Phase B"| External
    attendee -->|"Bot joins and records"| platforms

    classDef app fill:#2563eb,stroke:#1e40af,color:#ffffff
    classDef infra fill:#1e293b,stroke:#475569,color:#ffffff
    classDef ai fill:#0f766e,stroke:#115e59,color:#ffffff
    classDef external fill:#64748b,stroke:#475569,color:#ffffff
    classDef later fill:#2563eb,stroke:#f59e0b,color:#ffffff,stroke-width:3px
    classDef open fill:#1e293b,stroke:#94a3b8,color:#ffffff,stroke-dasharray:5 5
    class web,api,rt,mw,aw,iw,sch app
    class agent,livekit later
    class db,broker infra
    class s3,proxy open
    class Local ai
    class attendee,aiapi,platforms,email external
    class users app
```

## How to Read the Flow

1. Users work in the **Web Application**: send a bot to a meeting, record from the microphone, upload a file, review, approve, and ask questions.
2. The **Reverse Proxy** sends REST calls to the **API Application**, and live audio streams to the **Realtime Gateway**.
3. The backend saves data to **PostgreSQL**, media to **Object Storage**, and puts long jobs into **Redis**.
4. **Celery workers** take jobs from Redis:
   - the Media Worker transcribes and diarizes;
   - the AI Worker runs the LangGraph meeting intelligence, writes the JSON transcript and MP3 summary audio, and indexes RAG data;
   - the Integration Worker manages Attendee bots, imports their recordings, and sends approved recap emails.
5. AI runs on **local inference** or on **company AI APIs**, chosen per capability by the data policy ([ADR-0002](../adr/0002-hybrid-ai-provider-architecture.md)). The Realtime Gateway uses streaming STT for live microphone captions and the LLM for text answers. Voice answers are deferred.
6. **Attendee** records external meetings and sends signed webhooks back. **LiveKit** native meetings arrive in Phase B.

## Containers

| Container | Technology | Responsibility |
| --- | --- | --- |
| Web Application | React, Vite, TypeScript | Meeting workspace, player and transcript, outputs and downloads, approvals, cited text assistant |
| Reverse Proxy | Nginx, Caddy, or Traefik (open) | TLS, routing, WebSocket upgrade, protected media delivery |
| API Application | Python, FastAPI | Authentication, authorization, meetings and bot capture requests, transcripts, findings, outputs, approvals, documents, provider webhooks |
| Realtime Gateway | Python, FastAPI WebSockets | Live recording ingest with reconnect, cited text assistant. Voice is deferred. |
| Meeting Agent (Phase B) | Python, LiveKit Agents (candidate) | AI participant in native meetings with audience checks |
| Media Worker | Python, Celery, FFmpeg | Media preparation, STT, diarization, timestamp alignment |
| AI Worker | Python, Celery, LangGraph | Meeting Intelligence graph, JSON transcript and MP3 summary audio, indexing for RAG |
| Integration Worker | Python, Celery, LangGraph, HTTPX | Action Approval graph and recap email sending, Attendee bot lifecycle and recording import |
| Scheduler | Celery beat | Recovery, reconciliation, retention, and cleanup sweeps |
| Database | PostgreSQL + pgvector | Application data, vectors, LangGraph checkpoints |
| Message Broker | Redis | Celery jobs, cache, signals. Not a source of truth. |
| Object Storage | S3-compatible (product open) | Original media, documents, recordings, output files |
| Local AI Inference | vLLM, TEI, faster-whisper, pyannote (candidates) | Optional local models. Separate instances for batch and real-time load, so long jobs cannot slow down voice answers. |

A dashed border means not yet decided. An orange border means Phase B.
