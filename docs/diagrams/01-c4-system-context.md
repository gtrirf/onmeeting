# C4 Level 1 — System Context

**What it shows:** who uses OnMeeting and which outside systems it talks to. OnMeeting is a single box here.

```mermaid
flowchart TB
    owner["<b>Owner</b><br/>Manages the workspace,<br/>approves recap emails"]
    member["<b>Member</b><br/>Records, uploads, reviews"]

    onmeeting["<b>OnMeeting</b><br/>Transcript with speakers · Verified summary<br/>Transcript file · Summary audio · Recap email"]

    attendee["<b>Attendee</b><br/>Meeting bot"]
    ai["<b>Company AI APIs</b><br/>Optional"]
    email["<b>Email Service</b>"]
    platforms["<b>Zoom · Google Meet · Teams</b>"]

    owner --> onmeeting
    member --> onmeeting
    onmeeting -->|"Send bot, get recording"| attendee
    onmeeting -.->|"AI requests"| ai
    onmeeting -->|"Approved recaps"| email
    attendee -->|"Joins and records"| platforms

    classDef person fill:#2563eb,stroke:#1e40af,color:#fff
    classDef system fill:#1d4ed8,stroke:#1e3a8a,color:#fff
    classDef ext fill:#64748b,stroke:#475569,color:#fff
    classDef opt fill:#64748b,stroke:#cbd5e1,color:#fff,stroke-dasharray:5 5
    class owner,member person
    class onmeeting system
    class attendee,email,platforms ext
    class ai opt
```

| Box | Meaning |
| --- | --- |
| Owner, Member | The two workspace roles ([ADR-0010](../adr/0010-simplified-workspaces-and-roles.md)) |
| OnMeeting | The system we build |
| Attendee | Self-hosted bot that joins external meetings and records them ([ADR-0006](../adr/0006-attendee-meeting-bot-provider.md)) |
| Company AI APIs | Hosted AI, used only where the data policy allows. Local AI runs inside OnMeeting ([ADR-0002](../adr/0002-hybrid-ai-provider-architecture.md)) |
| Email Service | Sends recaps after human approval. Provider not chosen yet ([ADR-0009](../adr/0009-output-delivery.md)) |

Not drawn: LiveKit native meetings, which come in Phase B ([ADR-0007](../adr/0007-phase-a-scope-refocus.md)).
