# ADR-0007: Refocus Scope on Meeting Bot Capture (Phase A) and Remove the Tasks Module

- **Status** — Accepted (developer decision after mentor review)
- **Date** — 2026-11-27
- **Supersedes** — [ADR-0004](0004-native-tasks-module.md) (native Tasks module) in full
- **Amends** — [ADR-0003](0003-livekit-plane-and-recall-integrations.md): LiveKit moves to Phase B. [ADR-0006](0006-attendee-meeting-bot-provider.md): Attendee capture moves from P2 to the Phase A core flow.

## Context

After a mentor review, the developer narrowed OnMeeting to one platform built around a single core flow. The earlier requirements were written before this change. [original-task.md](../requirements/original-task.md) remains the authority for the mandatory baseline.

## Decision

### Phase A — core flow (delivered first)

1. OnMeeting connects to external meetings on Zoom, Google Meet, and Microsoft Teams through a meeting bot API. **Attendee** comes first, behind the provider adapter from ADR-0006.
2. The bot records the meeting. OnMeeting then:
   - transcribes it;
   - separates speakers;
   - extracts verified meeting intelligence (summary, decisions, action items, risks, open questions);
   - produces two output files: a **transcript file** and a **summary audio file**, generated with text-to-speech ([ADR-0008](0008-meeting-output-files.md)).
3. Outputs are delivered **inside the platform**, or **by email** after human approval ([ADR-0009](0009-output-delivery.md)).

### Mandatory baseline kept alongside Phase A

| Capability | Decision | Origin |
| --- | --- | --- |
| Live browser microphone recording over WebSocket | Keep (P0) | original-task §2.1 |
| Audio and video file upload | Keep (P0) | original-task §2.1 |
| Diarization, speaker rename and merge, transcript correction, synchronized player | Keep (P0) | original-task §2.2, §1 |
| Voice enrollment and matching | Keep (P0). Optional for bot meetings, where meeting platform participant names serve as unverified display labels | original-task §2.2 |
| Action-item and decision extraction with quote verification | Keep (P0) | original-task §2.3, §6 |
| Human approval before side effects | Keep (P0). Approved recap email replaces task-board dispatch. | original-task §2.3 |
| Cross-meeting and document RAG with cited **text** Q&A | Keep (P0) | original-task §2.4 |
| **Live voice Q&A (WebSocket STT and TTS with barge-in)** | **Deferred**, then **removed from the current scope on 2026-11-28** (DEC-016 closed). This is a recorded deviation from original-task §2.4 and §8.6. Reading answers aloud (`FR-AST-007`) keeps the TTS part. | original-task §2.4 |

### Phase B — later, decided separately

- Native LiveKit meetings and the in-room meeting agent are deferred to Phase B.
- Phase A must not block Phase B:
  - The capture source stays an attribute of the recording.
  - Ingestion stays unified.
  - The LiveKit decision in ADR-0003 remains the planned direction.

### Removed

| Item | Affected IDs |
| --- | --- |
| Tasks module and task-board dispatch | `FR-TSK-001`, `FR-TSK-002`, `FR-TSK-004`, `FR-TSK-005`, `FR-TSK-006`, `FR-AST-004`, `FR-ANA-002`, `NFR-AIQ-010`, `UF-014`, `UF-019`, `EC-TSK-001`–`EC-TSK-006`, DEC-007. `FR-TSK-003` is superseded by `FR-OUT-004`. |
| Chrome extension | `FR-CAP-005`, `UF-006` |
| AI representation of absent members | `FR-REP-001`–`FR-REP-003`, `UF-018`, `EC-TSK-007`, `EC-TSK-008` |
| Analytics | `FR-ANA-001`, `FR-ANA-003` |

Requirement IDs are never deleted or renumbered. Removed items keep their text with a status note. The Project Manager role stays as an approver role, with no task duties. (Later removed on 2026-11-28 by [ADR-0010](0010-simplified-workspaces-and-roles.md), which keeps only the Owner and Member roles.)

## Consequences

- **Positive.**
  - One clear demonstrable flow.
  - Fewer modules, with no task data model, task UI, or task reporting.
  - External meeting capture becomes the main demo, backed by upload and live microphone paths.
- **Negative.** Attendee becomes a P0 dependency. Its practical validation (DEC-006) and the Elastic License 2.0 review (DEC-013) are now on the critical path. Upload and live microphone remain fallbacks for the demo.
- **Negative.** Deferring live voice Q&A deviates from the original assignment. Until the mentor approves it in writing, the deliverable §8.6 demo item ("cross-meeting voice Q&A") and the voice latency evaluation (`NFR-AIQ-009`) are not covered.
- **Follow-up.**
  - Requirements, the MVP plan, research notes, architecture documents, and C4 diagrams are updated to this scope.
  - New outputs and delivery requirements use the `FR-OUT` prefix.

## Related Requirements

`FR-CAP-001`, `FR-CAP-002`, `FR-CAP-004`, `FR-CAP-006`, `FR-CAP-007`, `FR-CAP-008`, `FR-SPK-002`, `FR-SPK-004`, `FR-INT-001`, `FR-INT-002`, `FR-APR-001`, `FR-AST-001`, `FR-AST-002`, `FR-OUT-001`–`FR-OUT-004`, `NFR-AIQ-009`. Updates DEC-001, DEC-006, and DEC-007, and adds DEC-014, DEC-015, and DEC-016.
