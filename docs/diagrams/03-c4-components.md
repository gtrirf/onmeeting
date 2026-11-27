# C4 Level 3 — Components

**What it shows:** the main parts inside the four containers that hold the important logic. Each diagram reads from top to bottom. The Web App, data stores, and Local AI have no component view because their insides are not our design.

## 1. API

Every request passes the same login and permission check before reaching any module.

```mermaid
flowchart TB
    web["Web App"] --> routers["<b>API Routers</b>"]
    hooks["Attendee webhooks"] --> routers
    routers --> auth["<b>Auth and Permissions</b><br/>user · workspace · role"]
    auth --> modules["<b>Modules</b><br/>Workspaces · Meetings · Transcripts<br/>Findings · Outputs · Approvals<br/>Documents and Search · Webhooks · Jobs"]
    modules --> repos["<b>Repositories</b><br/>always filtered by workspace"]
    repos --> data[("PostgreSQL · Redis · Object Storage")]

    classDef ours fill:#2563eb,stroke:#1e40af,color:#fff
    classDef key fill:#1e3a8a,stroke:#3b82f6,color:#fff
    classDef ext fill:#64748b,stroke:#475569,color:#fff
    class routers,modules ours
    class auth,repos key
    class web,hooks,data ext
```

## 2. Realtime Gateway

Two independent flows behind one entry point.

```mermaid
flowchart TB
    web["Web App"] --> ws["<b>WebSocket Handler</b>"]
    ws --> session["<b>Session and Permissions</b>"]
    session --> chunk["Audio Chunks"]
    chunk --> buffer["Save and Acknowledge"]
    buffer --> recover["Reconnect Recovery"]
    recover --> finish["Finish Recording<br/>start processing"]
    session --> question["Text Question"]
    question --> answer["Assistant<br/>LangGraph"]
    answer --> search["Search with Citations"]

    classDef ours fill:#2563eb,stroke:#1e40af,color:#fff
    classDef key fill:#1e3a8a,stroke:#3b82f6,color:#fff
    classDef ext fill:#64748b,stroke:#475569,color:#fff
    class chunk,buffer,recover,finish,question,answer,search ours
    class ws,session key
    class web ext
```

Voice answers and barge-in are deferred (DEC-016).

## 3. Media Worker

One straight pipeline, from a recording to a transcript with speakers.

```mermaid
flowchart TB
    job["Media Job"] --> check["Validate File"]
    check --> ffmpeg["Prepare Audio<br/>FFmpeg"]
    ffmpeg --> split["Split on Pauses"]
    split --> stt["Speech to Text"]
    stt --> speakers["Speakers<br/>diarization, names, enrollment"]
    speakers --> align["Fix Timestamps"]
    align --> save["Save Transcript"]

    classDef ours fill:#2563eb,stroke:#1e40af,color:#fff
    classDef done fill:#14532d,stroke:#22c55e,color:#fff
    class job,check,ffmpeg,split,stt,speakers,align ours
    class save done
```

## 4. AI Worker and Integration Worker

The AI Worker makes the results. The Integration Worker is the only place where something leaves OnMeeting.

```mermaid
flowchart TB
    ai["<b>AI Worker</b>"] --> extract["Extract Findings<br/>LangGraph"]
    extract --> verify["Verify Quotes"]
    verify --> findings["Save Findings"]
    ai --> files["JSON Transcript<br/>+ MP3 Summary"]
    ai --> index["Index for Search"]

    int["<b>Integration Worker</b>"] --> bot["Send Attendee Bot"]
    bot --> imp["Import Recording"]
    int --> approve["Wait for Approval<br/>LangGraph"]
    approve --> send["Send Recap Email<br/>exactly once"]

    classDef ours fill:#2563eb,stroke:#1e40af,color:#fff
    classDef key fill:#1e3a8a,stroke:#3b82f6,color:#fff
    classDef done fill:#14532d,stroke:#22c55e,color:#fff
    class extract,verify,bot,approve ours
    class ai,int key
    class findings,files,index,imp,send done
```

Colors: dark blue marks the entry or shared step, and green marks a step that saves or delivers a result.
