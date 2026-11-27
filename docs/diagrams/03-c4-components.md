# C4 Level 3 — Components

Phase 2 draft for review

These diagrams open five containers from the [container diagram](02-c4-container.md) and show their main internal parts. The other containers (web app, proxy, scheduler, data stores, and the Phase B meeting agent) are simple or off-the-shelf and have no component view. Scope is Phase A ([ADR-0007](../adr/0007-phase-a-scope-refocus.md)). The source model is [`structurizr/workspace.dsl`](structurizr/workspace.dsl). Each section names its Structurizr view key.

Colors: blue-dark is a shared part used by everything above it, green is the step that saves the result, and grey is an outside container or system. In the Structurizr views, a dashed line means optional, such as company AI APIs, and an orange dotted line means Phase B or deferred.

## 1. API Application

View `ApiComponents`. Every request passes **one** authorization layer before reaching a module, and modules reach data only through workspace-scoped repositories.

```mermaid
flowchart TB
    fe["<b>Frontend</b><br/>Web App · Chrome Extension"]
    hooks["<b>Attendee · LiveKit</b><br/>Signed webhooks"]

    subgraph API["FastAPI — API Application"]
        direction TB
        routers["<b>API Routers</b><br/>REST and webhook endpoints"]
        auth["<b>Authentication and Authorization</b><br/>Session, workspace, resource permissions"]
        subgraph Modules["Domain modules"]
            direction LR
            subgraph C1[" "]
                direction TB
                users["Users and Workspaces"] ~~~ meetings["Meetings and Recordings"] ~~~ transcripts["Transcripts and Speakers"] ~~~ documents["Documents"] ~~~ search["Search and Chat History"]
            end
            subgraph C2[" "]
                direction TB
                findings["AI Findings"] ~~~ approvals["Approvals"] ~~~ outputs["Meeting Outputs"] ~~~ webhooks["Integration Webhooks"] ~~~ jobs["Job Management"]
            end
        end
        repos["<b>Data Access — Repositories</b><br/>Workspace-scoped"]
        routers --> auth
        auth --> Modules
        Modules --> repos
    end

    data[("<b>PostgreSQL · Redis · Object Storage</b>")]

    fe --> routers
    hooks --> routers
    repos --> data

    classDef comp fill:#334155,stroke:#64748b,color:#ffffff
    classDef shared fill:#1e3a8a,stroke:#3b82f6,color:#ffffff
    classDef ext fill:#64748b,stroke:#475569,color:#ffffff
    classDef store fill:#1e293b,stroke:#475569,color:#ffffff
    class users,meetings,transcripts,documents,search,findings,approvals,outputs,webhooks,jobs,routers comp
    class auth,repos shared
    class fe,hooks ext
    class data store
    style C1 fill:none,stroke:none
    style C2 fill:none,stroke:none
```

- **Integration Webhooks** verifies signatures and drops duplicate Attendee and LiveKit events before anything changes.
- **Job Management** puts long work into Redis for the workers.
- **Meetings and Recordings** also creates LiveKit rooms and tokens.

## 2. Realtime Gateway

View `RealtimeComponents`. One WebSocket entry point and one authorization step, then two independent flows.

```mermaid
flowchart TB
    fe["<b>Frontend</b><br/>Web App · Chrome Extension"]

    subgraph RT["FastAPI WebSockets — Realtime Gateway"]
        direction TB
        ws["<b>WebSocket Handler</b>"]
        session["<b>Session and Authorization</b><br/>User, workspace, consent, listener audience"]
        subgraph Rec["Live Recording"]
            direction TB
            chunk["Audio Chunk Handler"] --> buffer["Recording Buffer<br/>Durable chunks, acknowledgements"]
            buffer --> recovery["Recovery Manager<br/>Reconnect, gap detection"]
            recovery --> finalizer["Recording Finalizer<br/>Starts media processing"]
            buffer --> captions["Live Captions<br/>Streaming STT partials"]
        end
        subgraph Voice["Assistant — Text (voice deferred)"]
            direction TB
            input["Question Input<br/>Text; speech input deferred"] --> orchestrator["Assistant Orchestrator<br/>LangGraph"]
            orchestrator --> tools["Retrieval Tools<br/>Authorized hybrid search"]
            orchestrator --> tts["TTS Streaming<br/>Deferred"]
            tts --> barge["Barge-in Controller<br/>Deferred"]
        end
        gateway["<b>AI Provider Gateway</b><br/>Local or company AI per data policy"]
        ws --> session
        session --> Rec
        session --> Voice
        Rec --> gateway
        Voice --> gateway
    end

    data[("<b>PostgreSQL · Redis · Object Storage</b>")]
    ai["<b>Local AI Inference · Company AI APIs</b>"]

    fe --> ws
    gateway --> ai
    RT --> data

    classDef comp fill:#334155,stroke:#64748b,color:#ffffff
    classDef shared fill:#1e3a8a,stroke:#3b82f6,color:#ffffff
    classDef persist fill:#14532d,stroke:#22c55e,color:#ffffff
    classDef ext fill:#64748b,stroke:#475569,color:#ffffff
    classDef store fill:#1e293b,stroke:#475569,color:#ffffff
    classDef later fill:#334155,stroke:#f59e0b,color:#ffffff,stroke-width:2px,stroke-dasharray:2 3
    class ws,chunk,buffer,recovery,captions,input,orchestrator,tools comp
    class tts,barge later
    class session,gateway shared
    class finalizer persist
    class fe,ai ext
    class data store
```

- The recording buffer acknowledges only chunks it has stored, so a reconnect resends just the missing ones.
- The assistant answers text questions with citations. Voice output and barge-in are deferred, with written mentor approval pending (DEC-016).

## 3. Media Worker

View `MediaWorkerComponents`. A straight pipeline from an uploaded or captured recording to a timestamped, speaker-labeled transcript.

```mermaid
flowchart TB
    redis[("<b>Redis</b><br/>Media job")]

    subgraph MW["Celery — Media Worker"]
        direction TB
        job["Job Handler"] --> validate["Media Validation<br/>Format, size, duration"]
        validate --> ffmpeg["FFmpeg Processor<br/>Extract and normalize audio"]
        ffmpeg --> segment["Audio Segmentation<br/>Split on speech pauses"]
        segment --> stt["STT Adapter"]
        stt --> diar["Diarization and Speaker Matching"]
        diar --> align["Timestamp Alignment<br/>Global timeline"]
        align --> savetx["Transcript Persistence<br/>Saves revision, starts AI jobs"]
        gateway["<b>AI Provider Gateway</b>"]
        stt --> gateway
        diar --> gateway
    end

    data[("<b>PostgreSQL · Redis · Object Storage</b>")]
    ai["<b>Local AI Inference · Company AI APIs</b>"]

    redis --> job
    savetx --> data
    gateway --> ai

    classDef comp fill:#334155,stroke:#64748b,color:#ffffff
    classDef shared fill:#1e3a8a,stroke:#3b82f6,color:#ffffff
    classDef persist fill:#14532d,stroke:#22c55e,color:#ffffff
    classDef ext fill:#64748b,stroke:#475569,color:#ffffff
    classDef store fill:#1e293b,stroke:#475569,color:#ffffff
    class job,validate,ffmpeg,segment,stt,diar,align comp
    class gateway shared
    class savetx persist
    class ai ext
    class redis,data store
```

- Long recordings are processed in bounded segments, so memory stays flat and timestamps are rebuilt globally.
- The original file is never modified. Reprocessing creates a new transcript revision.

## 4. AI Worker

View `AiWorkerComponents`. Three jobs: meeting intelligence, output files, and RAG indexing.

```mermaid
flowchart TB
    redis[("<b>Redis</b><br/>AI job")]

    subgraph AW["Celery — AI Worker"]
        direction TB
        job["<b>AI Job Handler</b>"]
        subgraph MI["Meeting Intelligence"]
            direction TB
            migraph["LangGraph Orchestrator<br/>PostgreSQL checkpoints"] --> extract["Outcome Extraction"]
            extract --> verify["Evidence Verification<br/>Quote, speaker, timestamp, meaning"]
            verify --> findings["Finding Persistence<br/>Findings and approval proposals"]
        end
        subgraph OUT["Meeting Outputs"]
            direction TB
            export["Transcript Export<br/>JSON per revision"] --> audio["Summary Audio<br/>TTS to MP3"]
        end
        subgraph RAG["RAG Indexing"]
            direction TB
            parser["Source Parser<br/>Documents and transcripts"] --> chunking["Chunking Service"]
            chunking --> embed["Embedding Adapter"]
            embed --> index["Search Index Manager<br/>pgvector"]
        end
        gateway["<b>AI Provider Gateway</b>"]
        job --> MI
        job --> OUT
        job --> RAG
        MI --> gateway
        OUT --> gateway
        RAG --> gateway
    end

    data[("<b>PostgreSQL · Object Storage</b>")]
    ai["<b>Local AI Inference · Company AI APIs</b>"]

    redis --> job
    AW --> data
    gateway --> ai

    classDef comp fill:#334155,stroke:#64748b,color:#ffffff
    classDef shared fill:#1e3a8a,stroke:#3b82f6,color:#ffffff
    classDef persist fill:#14532d,stroke:#22c55e,color:#ffffff
    classDef ext fill:#64748b,stroke:#475569,color:#ffffff
    classDef store fill:#1e293b,stroke:#475569,color:#ffffff
    class job,migraph,extract,verify,parser,chunking,embed comp
    class gateway shared
    class findings,index,export,audio persist
    class ai ext
    class redis,data store
```

- A finding becomes **verified** only after evidence verification passes. Failed findings stay visible as unverified.
- Verified action items go into the recap email proposal. Nothing is sent from here.
- Summary audio is synthesized from the stored summary text, which is kept next to the MP3 ([ADR-0008](../adr/0008-meeting-output-files.md)).

## 5. Integration Worker

View `IntegrationWorkerComponents`. The only place where external side effects happen: the approved recap email and Attendee meeting bots.

```mermaid
flowchart TB
    redis[("<b>Redis</b><br/>Integration job")]

    subgraph IW["Celery — Integration Worker"]
        direction TB
        job["<b>Integration Job Handler</b>"]
        subgraph APR["Action Approval"]
            direction TB
            aprgraph["Approval Graph<br/>LangGraph pause and resume"] --> recheck["Permission and Payload Recheck"]
            recheck --> ledger["Execution Ledger<br/>One execution per approval"]
            ledger --> executor["Recap Email Sender<br/>Send once"]
        end
        subgraph BOT["Meeting Bots"]
            direction TB
            adapter["Attendee Adapter<br/>HTTPX, deduplication key"] --> state["Bot State Tracker<br/>Map and reconcile states"]
            state --> importer["Recording Importer<br/>Download, checksum, store"]
        end
        job --> APR
        job --> BOT
    end

    data[("<b>PostgreSQL · Redis · Object Storage</b>")]
    outside["<b>Attendee · Email Service</b>"]

    redis --> job
    IW --> data
    IW --> outside

    classDef comp fill:#334155,stroke:#64748b,color:#ffffff
    classDef persist fill:#14532d,stroke:#22c55e,color:#ffffff
    classDef ext fill:#64748b,stroke:#475569,color:#ffffff
    classDef store fill:#1e293b,stroke:#475569,color:#ffffff
    class job,aprgraph,recheck,adapter,state comp
    class executor,importer persist
    class outside ext
    class redis,data store
```

- A recap is sent only if the approver still has rights and the email is exactly the approved version. The ledger prevents a second send.
- An imported recording enters the same Media Worker pipeline as uploads.
