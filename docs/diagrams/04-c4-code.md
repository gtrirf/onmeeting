# C4 Level 4 — Code

Phase 2 draft for review

The code level zooms into single components and shows their main classes. C4 treats this level as optional, and it is normally generated from code, but OnMeeting has no code yet. These diagrams are **design sketches** for the three components where a wrong design would break a mandatory guarantee. Class and method names are proposals and may change during implementation.

Structurizr DSL has no code-level view, so these diagrams exist only here, in Mermaid.

| Diagram | Component (from [Level 3](03-c4-components.md)) | Guarantee it protects |
| --- | --- | --- |
| 1. Approval and execution | Integration Worker: Approval Graph, Recheck, Ledger, Executor | No action runs without approval, and none runs twice |
| 2. Evidence-verified findings | AI Worker: Outcome Extraction, Evidence Verification, Finding Persistence | Nothing becomes confirmed without transcript evidence |
| 3. Meeting bot port | Integration Worker: Attendee Adapter, Bot State Tracker, Recording Importer | Attendee is replaceable, and one capture means one bot |

## 1. Approval and Execution

```mermaid
classDiagram
    direction TB

    class ApprovalService {
        +propose(action, evidence) ApprovalRequest
        +edit(request_id, new_payload) ApprovalRequest
        +decide(request_id, version, approver, decision)
    }
    class ApprovalRequest {
        +id
        +workspace_id
        +action_type
        +payload
        +payload_hash
        +version
        +status ApprovalStatus
        +graph_thread_id
    }
    class ApprovalDecision {
        +request_id
        +version
        +approver_id
        +decision
        +reason
    }
    class ExecutionLedger {
        +claim(request_id, version) ActionExecution
        +record_outcome(execution, outcome)
    }
    class ActionExecution {
        +idempotency_key
        +status ExecutionStatus
        +provider_ref
    }
    class ActionExecutor {
        <<interface>>
        +execute(payload, idempotency_key) Outcome
    }
    class TaskActionExecutor
    class EmailActionExecutor
    class MockActionExecutor
    class ApprovalStatus {
        <<enumeration>>
        pending
        approved
        rejected
        expired
        blocked
    }
    class ExecutionStatus {
        <<enumeration>>
        executing
        succeeded
        failed_retryable
        failed_terminal
        outcome_unknown
    }

    ApprovalService --> ApprovalRequest : creates new version
    ApprovalRequest "1" *-- "0..1" ApprovalDecision : one per version
    ApprovalRequest --> ApprovalStatus
    ApprovalService --> ExecutionLedger : after recheck
    ExecutionLedger --> ActionExecution : claims once
    ActionExecution --> ExecutionStatus
    ExecutionLedger --> ActionExecutor : calls
    ActionExecutor <|.. TaskActionExecutor
    ActionExecutor <|.. EmailActionExecutor
    ActionExecutor <|.. MockActionExecutor
```

- **An edit creates a new version** with a new `payload_hash`. An old approval never covers a changed action.
- **`claim` is a compare-and-set** from `approved` to `executing`, and the `idempotency_key` is unique. A second click or a retried job finds the action already claimed.
- **`outcome_unknown`** means a timeout after the request may have been accepted. The system reconciles before any retry.

## 2. Evidence-Verified Findings

```mermaid
classDiagram
    direction TB

    class EvidenceVerifier {
        +verify(finding, revision) VerificationResult
    }
    class QuoteMatcher {
        +find(quote, segment_ids, revision) bool
    }
    class SemanticJudge {
        <<interface>>
        +judge(claim, context) SemanticLabel
    }
    class LlmJudge
    class MockJudge
    class FindingSet {
        +id
        +meeting_id
        +transcript_revision_id
        +workflow_version
        +model_id
        +active
    }
    class Finding {
        +category FindingCategory
        +claim
        +owner
        +deadline
        +status FindingStatus
    }
    class Evidence {
        +segment_ids
        +quote
        +speaker_id
        +start_ms
        +end_ms
    }
    class VerificationResult {
        +quote_found
        +semantic_label
        +reason
    }
    class FindingStatus {
        <<enumeration>>
        proposed
        verified
        unverified
        stale
    }

    EvidenceVerifier --> QuoteMatcher : exact check
    EvidenceVerifier --> SemanticJudge : meaning check
    SemanticJudge <|.. LlmJudge
    SemanticJudge <|.. MockJudge
    EvidenceVerifier --> VerificationResult : returns
    FindingSet "1" *-- "many" Finding
    Finding "1" *-- "1..*" Evidence
    Finding --> FindingStatus
```

- **Speaker and timestamps** in `Evidence` are copied from the transcript segments, never from model output.
- **Status rules.** A finding is `verified` only when both checks pass. "I can ask Maya" does not make Maya the owner. A transcript edit marks affected findings `stale`.
- **Reprocessing** creates a new `FindingSet` and switches `active`, instead of adding duplicate findings.

## 3. Meeting Bot Port

```mermaid
classDiagram
    direction TB

    class BotService {
        +request_capture(user, workspace, meeting_url) CaptureRequest
        +apply_event(event)
        +reconcile(capture)
    }
    class MeetingBotProvider {
        <<interface>>
        +create_bot(request) BotRef
        +get_bot(bot_id) BotStatus
        +get_recording(bot_id) RecordingRef
        +delete_data(bot_id)
        +verify_webhook(headers, body) WebhookEvent
    }
    class AttendeeAdapter {
        -http httpx.AsyncClient
        -api_key
        -webhook_secret
    }
    class MockMeetingBotProvider {
        -scripted_states
    }
    class RecallAdapter {
        <<alternative>>
    }
    class CaptureRequest {
        +id
        +workspace_id
        +meeting_url
        +deduplication_key
        +bot_id
        +state CaptureState
    }
    class CaptureState {
        <<enumeration>>
        requested
        creation_unknown
        joining
        waiting_admission
        recording
        recording_denied
        ready_for_import
        imported
        failed
    }
    class RecordingImporter {
        +import_recording(capture) MediaAsset
    }

    BotService --> MeetingBotProvider : uses
    BotService --> CaptureRequest : updates
    CaptureRequest --> CaptureState
    MeetingBotProvider <|.. AttendeeAdapter
    MeetingBotProvider <|.. MockMeetingBotProvider
    MeetingBotProvider <|.. RecallAdapter
    BotService --> RecordingImporter : when ready
    RecordingImporter --> MeetingBotProvider : get_recording
```

- **Provider-agnostic port.** Domain code depends only on `MeetingBotProvider`. Tests use the mock, and Recall.ai or Vexa can replace Attendee ([ADR-0006](../adr/0006-attendee-meeting-bot-provider.md)).
- **One capture, one bot.** The `deduplication_key` comes from the capture request ID. A timed-out creation becomes `creation_unknown` and is reconciled before any new bot.
- **Simplified states.** `CaptureState` shows only the main states. The full mapping from Attendee's 16 states is in [Attendee integration](../architecture/03-attendee-meeting-bot-integration.md) § 4.
