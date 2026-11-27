# C4 Level 1 — System Context

Phase 2 draft for review

This diagram shows **who uses OnMeeting** and **which outside systems it depends on**. OnMeeting is one box here. Its internals appear in the [container diagram](02-c4-container.md). Decisions come from [ADR-0001](../adr/0001-modular-monolith-architecture.md) through [ADR-0006](../adr/0006-attendee-meeting-bot-provider.md).

The source model is [`structurizr/workspace.dsl`](structurizr/workspace.dsl) (view `SystemContext`). The Mermaid version below shows the same model for reading on GitHub.

```mermaid
flowchart TB
    owner["<b>Owner</b><br/>Workspace governance"]
    admin["<b>Admin</b><br/>Members and settings"]
    pm["<b>Project Manager</b><br/>Projects, tasks, reports"]
    member["<b>Member</b><br/>Meetings, review, tasks"]
    guest["<b>Guest</b><br/>Invited, limited access"]

    onmeeting["<b>OnMeeting</b><br/>[Software System]<br/>Meeting capture and transcripts<br/>Evidence-verified meeting intelligence<br/>Task management · Cited AI assistant"]

    livekit["<b>LiveKit</b><br/>Native video meetings<br/>Self-hosted"]
    attendee["<b>Attendee</b><br/>External meeting bot<br/>Self-hosted · Elastic License 2.0"]
    ai["<b>Company AI APIs</b><br/>Hosted LLM, STT, TTS, embeddings<br/>Optional, policy permitting"]
    email["<b>Email Service</b><br/>Invitations, approved recaps<br/>Provider open"]

    platforms["<b>Google Meet · Zoom · MS Teams</b><br/>External meeting platforms"]

    owner --> onmeeting
    admin --> onmeeting
    pm --> onmeeting
    member --> onmeeting
    guest --> onmeeting

    onmeeting -->|"Rooms, tokens, recordings"| livekit
    onmeeting <-->|"REST API · HTTPX<br/>signed webhooks"| attendee
    onmeeting -.->|"AI requests"| ai
    onmeeting -.->|"Sends email"| email
    attendee -->|"Bot joins and records"| platforms

    classDef person fill:#2563eb,stroke:#1e40af,color:#ffffff
    classDef system fill:#1d4ed8,stroke:#1e3a8a,color:#ffffff
    classDef external fill:#64748b,stroke:#475569,color:#ffffff
    classDef optional fill:#64748b,stroke:#cbd5e1,color:#ffffff,stroke-dasharray:5 5
    class owner,admin,pm,member,guest person
    class onmeeting system
    class livekit,attendee,platforms external
    class ai,email optional
```

## Elements

| Element | Role | Decision |
| --- | --- | --- |
| Owner, Admin, Project Manager, Member, Guest | Workspace roles from [User roles](../requirements/02-user-roles.md) § 3. Approval rights depend on role and policy. | — |
| OnMeeting | The system we build. Task management is part of it, not an external tool. | [ADR-0001](../adr/0001-modular-monolith-architecture.md), [ADR-0004](../adr/0004-native-tasks-module.md) |
| LiveKit | Native audio and video meetings and their recording | [ADR-0003](../adr/0003-livekit-plane-and-recall-integrations.md) |
| Attendee | Bots that join and record external meetings. Practical validation pending. | [ADR-0006](../adr/0006-attendee-meeting-bot-provider.md) |
| Google Meet, Zoom, MS Teams | Platforms where external meetings happen. Behavior differs by platform. | [ADR-0006](../adr/0006-attendee-meeting-bot-provider.md) |
| Company AI APIs | Hosted AI, used per capability when the data policy allows. Local AI runs inside OnMeeting. | [ADR-0002](../adr/0002-hybrid-ai-provider-architecture.md) |
| Email Service | Invitations and approved recap delivery. Provider not selected. A mock is used in the baseline. | Open |

A dashed border or arrow means optional or not yet decided.
