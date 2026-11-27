# C4 Level 2 — Containers

**What it shows:** the separately running parts inside OnMeeting and how a meeting flows through them, from top to bottom. A "container" is a running app, process, or database. All backend parts come from one Python codebase (modular monolith, [ADR-0001](../adr/0001-modular-monolith-architecture.md)) and start with Docker Compose.

```mermaid
flowchart TB
    user["<b>Owner / Member</b>"]

    subgraph OnMeeting["OnMeeting"]
        web["<b>Web App</b><br/>React + TypeScript"]
        api["<b>API</b><br/>FastAPI"]
        rt["<b>Realtime Gateway</b><br/>Live mic + chat WebSockets"]
        db[("<b>PostgreSQL</b><br/>+ pgvector")]
        redis[("<b>Redis</b><br/>Job queue")]
        s3[("<b>Object Storage</b><br/>Media and files")]
        mw["<b>Media Worker</b><br/>STT, speakers"]
        aw["<b>AI Worker</b><br/>Summary, files, RAG"]
        iw["<b>Integration Worker</b><br/>Bots, recap email"]
        local["<b>Local AI</b><br/>LLM, STT, TTS"]
    end

    attendee["<b>Attendee</b><br/>Meeting bot"]
    email["<b>Email Service</b>"]
    cloud["<b>Company AI APIs</b>"]

    user --> web
    web --> api & rt
    api --> db & redis & s3
    redis --> mw & aw & iw
    mw --> local
    aw --> local
    aw -.-> cloud
    iw --> attendee
    iw --> email

    classDef app fill:#2563eb,stroke:#1e40af,color:#fff
    classDef data fill:#1e293b,stroke:#475569,color:#fff
    classDef ai fill:#0f766e,stroke:#115e59,color:#fff
    classDef ext fill:#64748b,stroke:#475569,color:#fff
    classDef opt fill:#64748b,stroke:#cbd5e1,color:#fff,stroke-dasharray:5 5
    class user,web,api,rt,mw,aw,iw app
    class db,redis,s3 data
    class local ai
    class attendee,email ext
    class cloud opt
```

## How a Meeting Flows

1. The user sends a bot, records from the microphone, or uploads a file in the **Web App**.
2. The **API** saves the request in **PostgreSQL**, stores media in **Object Storage**, and puts a job in **Redis**.
3. The **Integration Worker** sends the **Attendee** bot and imports its recording.
4. The **Media Worker** transcribes the audio and separates speakers.
5. The **AI Worker** writes the verified summary, the JSON transcript, and the MP3 summary audio, and indexes text for search.
6. After approval, the **Integration Worker** sends the recap email.

## Containers

| Container | Technology | Job |
| --- | --- | --- |
| Web App | React, Vite, TypeScript | All screens |
| API | Python, FastAPI | Login, workspaces, meetings, outputs, approvals, webhooks |
| Realtime Gateway | FastAPI WebSockets | Live microphone recording, text chat |
| PostgreSQL | PostgreSQL + pgvector | All records, search vectors, LangGraph checkpoints |
| Redis | Redis | Job queue for Celery |
| Object Storage | S3-compatible (product open) | Recordings, documents, output files |
| Media Worker | Celery, FFmpeg | Audio preparation, STT, speakers, timestamps |
| AI Worker | Celery, LangGraph | Summary and verification, JSON and MP3 files, RAG indexing |
| Integration Worker | Celery, HTTPX | Attendee bots, approval and recap email |
| Local AI | vLLM, faster-whisper, pyannote, TTS (candidates) | Optional local models |

Not drawn, to keep the picture simple:
- the reverse proxy in front of the API;
- the Celery scheduler for recovery sweeps;
- LiveKit and the meeting agent, which come in Phase B.
