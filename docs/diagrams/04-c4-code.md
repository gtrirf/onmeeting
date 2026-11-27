# C4 Level 4 — Code

**What it shows:** the main classes inside three components.

**Why it is needed:** C4 treats this level as optional, and it is usually drawn from code. OnMeeting has no code yet, so these are **design sketches** for the three places where a wrong design would break a promise of the system:

| Diagram | Promise it protects |
| --- | --- |
| 1. Recap approval | No email is sent without approval, and none is sent twice |
| 2. Verified findings | Nothing becomes "confirmed" without a real quote in the transcript |
| 3. Meeting bot port | Attendee can be replaced, and one request sends only one bot |

Class names are proposals and may change in implementation.

## 1. Recap Approval

```mermaid
classDiagram
    direction TB
    class ApprovalRequest {
        +version
        +payload_hash
        +status
    }
    class ApprovalDecision {
        +approver
        +decision
    }
    class ExecutionLedger {
        +claim_once()
    }
    class EmailSender {
        <<interface>>
        +send(email, key)
    }
    class RealEmailSender
    class MockEmailSender

    ApprovalRequest "1" --> "0..1" ApprovalDecision : one per version
    ApprovalRequest --> ExecutionLedger : after approval
    ExecutionLedger --> EmailSender : sends once
    EmailSender <|.. RealEmailSender
    EmailSender <|.. MockEmailSender
```

- **Edit means new version.** Editing the email creates a new version, which needs a new approval.
- **`claim_once`.** It lets only one send happen, even after a double click or a restart.

## 2. Verified Findings

```mermaid
classDiagram
    direction TB
    class Finding {
        +claim
        +status
    }
    class Evidence {
        +quote
        +speaker
        +start_ms
    }
    class EvidenceVerifier {
        +verify(finding)
    }
    class QuoteMatcher {
        +quote_exists()
    }
    class MeaningJudge {
        <<interface>>
        +supports_claim()
    }

    Finding "1" --> "1..*" Evidence
    EvidenceVerifier --> Finding : sets status
    EvidenceVerifier --> QuoteMatcher : step 1
    EvidenceVerifier --> MeaningJudge : step 2
```

- **Two checks before "verified".** The quote must exist in the transcript, and its meaning must support the claim. "I can ask Maya" does not make Maya the owner.
- **Speaker and time** always come from the transcript, never from the AI model.

## 3. Meeting Bot Port

```mermaid
classDiagram
    direction TB
    class BotService {
        +request_capture()
    }
    class CaptureRequest {
        +meeting_url
        +deduplication_key
        +state
    }
    class MeetingBotProvider {
        <<interface>>
        +create_bot()
        +get_recording()
    }
    class AttendeeAdapter
    class MockBotProvider

    BotService --> CaptureRequest : creates
    BotService --> MeetingBotProvider : uses
    MeetingBotProvider <|.. AttendeeAdapter
    MeetingBotProvider <|.. MockBotProvider
```

- **Replaceable provider.** The rest of the code only knows `MeetingBotProvider`. Tests use the mock, and Recall.ai or Vexa could replace Attendee later ([ADR-0006](../adr/0006-attendee-meeting-bot-provider.md)).
- **One bot per request.** The `deduplication_key` stops a second bot for the same request.
