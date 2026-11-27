# C4 Level 1 — System Context

Phase 2 draft for review

This diagram shows **who uses OnMeeting** and **which outside systems it depends on**. OnMeeting is one box here. Its internals appear in the [container diagram](02-c4-container.md). Decisions come from [ADR-0001](../adr/0001-modular-monolith-architecture.md) through [ADR-0009](../adr/0009-output-delivery.md). Scope is Phase A ([ADR-0007](../adr/0007-phase-a-scope-refocus.md)). Elements with an orange dotted line are Phase B.

The source model is [`structurizr/workspace.dsl`](structurizr/workspace.dsl) (view `SystemContext`). The Mermaid version below shows the same model for reading on GitHub.

```mermaid
flowchart TB
    owner["<b>Owner</b><br/>Workspace governance"]
    admin["<b>Admin</b><br/>Members and settings"]
    pm["<b>Project Manager</b><br/>Projects and recap approvals"]
    member["<b>Member</b><br/>Meetings and review"]
    guest["<b>Guest</b><br/>Invited, limited access"]

    onmeeting["<b>OnMeeting</b><br/>[Software System]<br/>Meeting bot capture · Transcript with speakers<br/>Evidence-verified summary<br/>Transcript file · Summary audio · Approved recap email<br/>Cited Q&amp;A"]

    livekit["<b>LiveKit</b> · Phase B<br/>Native video meetings<br/>Self-hosted"]
    attendee["<b>Attendee</b><br/>External meeting bot<br/>Self-hosted · Elastic License 2.0"]
    ai["<b>Company AI APIs</b><br/>Hosted LLM, STT, TTS, embeddings<br/>Optional, policy permitting"]
    email["<b>Email Service</b><br/>Approved recap emails<br/>Provider open"]

    platforms["<b>Google Meet · Zoom · MS Teams</b><br/>External meeting platforms"]

    owner --> onmeeting
    admin --> onmeeting
    pm --> onmeeting
    member --> onmeeting
    guest --> onmeeting

    onmeeting -.->|"Phase B"| livekit
    onmeeting <-->|"REST API · HTTPX<br/>signed webhooks"| attendee
    onmeeting -.->|"AI requests"| ai
    onmeeting -->|"Sends approved recaps"| email
    attendee -->|"Bot joins and records"| platforms

    classDef person fill:#2563eb,stroke:#1e40af,color:#ffffff
    classDef system fill:#1d4ed8,stroke:#1e3a8a,color:#ffffff
    classDef external fill:#64748b,stroke:#475569,color:#ffffff
    classDef optional fill:#64748b,stroke:#cbd5e1,color:#ffffff,stroke-dasharray:5 5
    classDef later fill:#64748b,stroke:#f59e0b,color:#ffffff,stroke-width:3px,stroke-dasharray:2 3
    class owner,admin,pm,member,guest person
    class onmeeting system
    class attendee,platforms,email external
    class livekit later
    class ai optional
```

## Elements

| Element | Role | Decision |
| --- | --- | --- |
| Owner, Admin, Project Manager, Member, Guest | Workspace roles from [User roles](../requirements/02-user-roles.md) § 3. The Project Manager approves recaps for assigned projects. | — |
| OnMeeting | The system we build. It has no task management, which was removed on 2026-11-27. | [ADR-0001](../adr/0001-modular-monolith-architecture.md), [ADR-0007](../adr/0007-phase-a-scope-refocus.md) |
| LiveKit | Phase B: native audio and video meetings and their recording | [ADR-0003](../adr/0003-livekit-plane-and-recall-integrations.md), [ADR-0007](../adr/0007-phase-a-scope-refocus.md) |
| Attendee | Bots that join and record external meetings. Practical validation pending. | [ADR-0006](../adr/0006-attendee-meeting-bot-provider.md) |
| Google Meet, Zoom, MS Teams | Platforms where external meetings happen. Behavior differs by platform. | [ADR-0006](../adr/0006-attendee-meeting-bot-provider.md) |
| Company AI APIs | Hosted AI, used per capability when the data policy allows. Local AI runs inside OnMeeting. | [ADR-0002](../adr/0002-hybrid-ai-provider-architecture.md) |
| Email Service | Approved recap delivery. Provider not selected (DEC-014). A mock is used in tests. | [ADR-0009](../adr/0009-output-delivery.md) |

A dashed border or arrow means optional or not yet decided. An orange dotted border means Phase B.
