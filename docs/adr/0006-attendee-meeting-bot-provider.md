# ADR-0006: Attendee as the Primary External Meeting Bot Provider

- **Status** — Accepted. Attendee is the developer-approved primary provider. **Practical integration validation is pending.**
- **Date** — 2026-11-27
- **Supersedes** — The Recall.ai decision in [ADR-0003](0003-livekit-plane-and-recall-integrations.md), item 3. Recall.ai becomes an alternative provider. The LiveKit decision in ADR-0003 is unchanged.
- **Scope** — External meeting participation and recording (`FR-CAP-004`). Native meetings remain on LiveKit.
- **Amended (2026-11-27)** — [ADR-0007](0007-phase-a-scope-refocus.md) makes Attendee capture the **Phase A core flow**, moving it from P2 to P0. LiveKit native meetings move to Phase B. Practical validation (DEC-006) and the license review are now on the critical path.

Provider facts come from official repositories and documentation accessed on 2026-11-27. Nothing was installed or run. Capabilities documented by a provider may differ by meeting platform, platform account settings, and deployment mode. Each capability counts as validated only after the checks listed in [Attendee meeting bot integration](../architecture/03-attendee-meeting-bot-integration.md) § 12.

## Context

OnMeeting must capture meetings held on external platforms (Zoom, Google Meet, Microsoft Teams, and others) through a meeting bot, then process the recordings in its own pipeline ([product vision](../requirements/01-product-vision.md) § 5, `FR-CAP-004`, `FR-CAP-007`). ADR-0003 selected Recall.ai, a hosted SaaS. The developer has selected **Attendee**, a self-hostable meeting bot API, as the primary provider. The decision keeps the hybrid local and cloud AI direction ([ADR-0002](0002-hybrid-ai-provider-architecture.md)): meeting media stays inside infrastructure that OnMeeting operates unless a disclosure policy allows otherwise.

## Decision

1. **Attendee** is the primary external meeting bot provider. It runs as an **independently deployed, self-hosted service**, with its own application, PostgreSQL, Redis, and bot runtime. It shares no database with OnMeeting.
2. OnMeeting integrates through a **provider adapter** behind a `MeetingBotProvider` port. The adapter uses Attendee's **REST API with HTTPX** and receives Attendee **webhooks** through the OnMeeting API.
3. **LiveKit** remains responsible for native audio and video meetings. Attendee handles only external meeting participation and recording.
4. OnMeeting's own media pipeline performs transcription, diarization, and intelligence on imported recordings, using local or cloud AI per [ADR-0002](0002-hybrid-ai-provider-architecture.md). Attendee-side transcription is **not used by default**. If it is enabled, it counts as a disclosure to that transcription provider and needs policy approval.
5. **Recall.ai** and **Vexa** remain documented alternative providers behind the same port.
6. AI speech or media output into external meetings remains out of scope without separate approval, even though Attendee documents output endpoints (`FR-REP-001`, [MVP plan](../requirements/06-mvp-and-stretch-goals.md) § 2).

## Provider Comparison

| Criterion | Attendee (primary) | Recall.ai (alternative, previous choice) | Vexa (alternative) |
| --- | --- | --- | --- |
| Delivery model | Self-hosted Django application, plus a hosted instance at app.attendee.dev | Hosted SaaS with region-specific deployments | Self-hosted Docker Compose stack, plus a hosted service |
| License | **Elastic License 2.0** (source-available, not OSI open source). It restricts offering the software to third parties as a hosted or managed service. [LICENSE](https://github.com/attendee-labs/attendee/blob/main/LICENSE) | Proprietary service | Apache-2.0 per its README. [Repository](https://github.com/Vexa-ai/vexa) |
| Platforms (documented) | Zoom, Google Meet, Microsoft Teams, and Webex marked done in the README roadmap. Zoom has documented setup. [Repository](https://github.com/attendee-labs/attendee), [Docs](https://docs.attendee.dev/) | Zoom, Google Meet, Microsoft Teams, Webex, and GoTo Meeting (beta). [Bot overview](https://docs.recall.ai/docs/bot-overview) | Google Meet, Microsoft Teams, and Zoom listed as production-ready. Jitsi live validation pending. |
| Bot lifecycle | 16 documented states, including waiting room, recording, recording paused, recording permission denied, post processing, ended, fatal error, and data deleted | Lifecycle events documented in provider reference | Not reviewed in detail |
| Duplicate prevention | `deduplication_key` on bot creation. A bot with the same key in a non-terminal state blocks creation. | Not reviewed for this decision | Not reviewed |
| Webhook authenticity | `X-Webhook-Signature`, HMAC-SHA256, base64-encoded, plus a per-delivery `idempotency_key` | HMAC-SHA256 via `webhook-*` headers, or Svix headers on legacy accounts | Not reviewed. Transcripts are polled, and a WebSocket feed is planned. |
| Recording retrieval | `GET /api/v1/bots/{id}/recording` returns a short-lived S3 URL and `start_timestamp_ms`. Optional upload to an external bucket. | Media shortcuts and expiring download URLs, with configurable retention | Not reviewed |
| Data location | Operator's infrastructure. Storage is configured with AWS details in the reviewed README. | Recall.ai region selected per account | Operator's infrastructure |
| Production operation | The README calls the default Celery mode "not suitable for production" and says to use Kubernetes with "each bot ... in its own isolated pod". Official Kubernetes guidance is part of a paid plan. | Managed by the vendor | Ubuntu 24.04 production target. Docker engine v26 or later. |
| Transcription | Provider-side options documented. The README lists a Deepgram key as needed for Zoom transcription. | Provider and platform caption options | Bundled Whisper-based transcription. A capture-only mode exists. |

## Why Attendee Over Recall.ai

- **Data control.** A self-hosted bot service keeps raw meeting audio and video (data class C3 in [ADR-0002](0002-hybrid-ai-provider-architecture.md)) in infrastructure OnMeeting operates. This supports local-only processing modes.
- **Lower vendor dependency.** Capture does not depend on a per-usage external SaaS account, region, or retention defaults. The Recall.ai facts recorded in ADR-0003 are preserved for comparison.
- **Inspectable implementation.** Source availability allows review of bot behavior, state handling, and storage paths.
- **Documented safety mechanisms** relevant to OnMeeting's idempotency requirements: a bot `deduplication_key`, a webhook `idempotency_key`, `delete_data` for provider-side data removal, and pause and resume recording endpoints.
- **Fit with the stack.** Attendee runs as a separate Python/Django service with PostgreSQL and Redis, which are familiar to the team, and uses a plain REST API suited to an HTTPX adapter.

Recall.ai remains stronger on managed scaling and vendor-operated reliability. It is the preferred fallback if self-hosted operation proves infeasible.

## Consequences and Accepted Trade-offs

- **License review required.** ELv2 prohibits providing the software to third parties as a managed service that exposes a substantial set of its features. Whether OnMeeting's external-meeting capture feature falls within that restriction needs legal review before any production or commercial use. This ADR does not conclude either way.
- **Operational burden.**
  - Production-grade bot isolation requires Kubernetes, while the three-week delivery uses Docker Compose.
  - In Compose (Celery mode), bots "are killed on restart", and bots in one worker "share audio devices, so audio from separate meetings can bleed together." Development mode must run one bot per worker.
- **Platform prerequisites.**
  - Zoom bots need a developer-owned Zoom app with the Meeting SDK enabled. Unapproved apps can join only meetings hosted by the owning account.
  - Recording can require host permission ("Joined - Recording Permission Denied").
  - Google Meet and Teams admission behavior depends on meeting and organization settings, and on optional signed-in bot accounts.
- **Storage.** The reviewed README configures storage with AWS details. Support for OnMeeting's chosen S3-compatible store is unverified, and the object storage product is itself still open ([ADR-0005](0005-core-technology-stack.md)).
- **Resource requirements** per bot are not documented in the official sources reviewed and must be measured.
- **Maturity.** The project states it is "rapidly adding features", so API behavior must be pinned to a tested version.

## Related Requirements

`FR-CAP-004`, `FR-CAP-006`, `FR-CAP-007`, `FR-ACL-006`, `FR-MED-001`, `FR-MED-003`, `FR-MED-004`, `NFR-SEC-004`, `NFR-SEC-005`, `NFR-INT-001`, `NFR-PRIV-001`, `NFR-PRIV-003`, `NFR-PRIV-004`, `NFR-REL-002`, `NFR-CONS-001`, `NFR-DUR-001`, `NFR-SCALE-002`, `NFR-TEST-001`, `NFR-TEST-002`. This ADR resolves the meeting bot provider selection under DEC-006. Feasibility validation remains under DEC-006, consent and retention under DEC-005, capacity under DEC-011, and real-provider acceptance under DEC-013.
