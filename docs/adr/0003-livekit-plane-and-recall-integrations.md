# ADR-0003: LiveKit and Plane as Independent Services, Recall.ai via External API

- **Status** — Accepted (architecture direction from the developer). Partially superseded: the Plane decision (item 2) is replaced by [ADR-0004](0004-native-tasks-module.md), and the Recall.ai decision (item 3) is replaced by [ADR-0006](0006-attendee-meeting-bot-provider.md), which makes Attendee the primary meeting bot provider. The Recall.ai facts below are kept as a historical comparison, and Recall.ai remains an alternative provider. The LiveKit decision remains in force.
- **Date** — 2026-11-27
- **Scope** — Native meetings, task management, and external meeting capture integrations
- **Amended (2026-11-27)** — [ADR-0007](0007-phase-a-scope-refocus.md) moves native LiveKit meetings to **Phase B**. The LiveKit direction stays the plan for Phase B, but it is not part of the Phase A delivery.

Provider facts below come from official documentation accessed on 2026-11-27. They were not verified by running the products. Items marked **proposed** need Phase 2 review.

## Context

The product vision and MVP plan favor reusing existing products for native media, task management, and external meeting capture. They leave the providers open: the task solution under DEC-007, and capture feasibility under DEC-006 ([product vision](../requirements/01-product-vision.md) § 7, [MVP plan](../requirements/06-mvp-and-stretch-goals.md) § 3). OnMeeting remains responsible for authorization, consent, and approval regardless of which provider performs the work ([user roles](../requirements/02-user-roles.md) § 6).

## Decision

1. **LiveKit** is the native audio and video meeting service. It is deployed **independently** of the OnMeeting application, as its own server and its own Egress service for recording.
2. **Plane** is the task-management system. It is deployed **independently**, as its own stack. OnMeeting integrates through Plane's REST API and webhooks and never reads or writes Plane's database directly.
3. **Recall.ai** is the external meeting bot provider. It is used as an **external SaaS API**, not self-hosted.
4. Each integration sits behind an OnMeeting adapter module with mock implementations for tests (`NFR-INT-001`, `NFR-INT-002`, `NFR-TEST-001`).

## Documented Provider Facts Relevant to the Design

| Provider | Facts from official documentation | Design implication |
| --- | --- | --- |
| LiveKit server | Production configs use a YAML file. Redis is "recommended for production deploys." The server embeds a TURN server. The sample config uses ports 7880 and 7881 and an RTC range of 50000–60000. In Docker, "host networking should be used for optimal performance." [Deployment](https://docs.livekit.io/home/self-hosting/deployment/) | Run as a separate Compose service with its own config. Network settings differ from the application containers. |
| LiveKit Egress | For self-hosting, "egress must be deployed separately." Outputs include MP4 files and HLS segments. S3-compatible storage, including MinIO, is supported, and a custom endpoint "must start with `https://`." [Egress](https://docs.livekit.io/home/egress/overview/), [Outputs](https://docs.livekit.io/home/egress/outputs/) | Recording uploads land in object storage. The local MinIO needs a TLS endpoint, or recordings need a different handoff path. This is an open item. |
| LiveKit Agents | Open-source (Apache 2.0) framework that adds programs to rooms "as full realtime participants." Plugins cover STT, LLM, and TTS. Self-hosting is supported. [Agents](https://docs.livekit.io/agents/) | Candidate runtime for the P1 AI meeting participant (`FR-REP-001`). Its plugins must route through OnMeeting's provider ports and authorization (ADR-0002). |
| Plane | The repository is licensed under AGPL-3.0. Docker Compose self-hosting runs its own database, Redis, MinIO, API, workers, web, and proxy containers. The minimum is 2 CPU cores and 4 GB RAM, with 8 GB recommended for production. A Commercial Edition with a free plan also exists. [Repository](https://github.com/makeplane/plane), [Docker Compose](https://developers.plane.so/self-hosting/methods/docker-compose) | Keep Plane as a separate stack with its own data stores. Its footprint adds to local hardware requirements. Edition and license review are open. |
| Plane API | Authentication by `X-API-Key` or OAuth bearer token. Paths are workspace- and project-scoped, such as `/api/v1/workspaces/{workspace_slug}/projects/{project_id}/work-items/`. The rate limit is 60 requests per minute per API key, and throttled requests return 429. Pagination is cursor-based. [API introduction](https://developers.plane.so/api-reference/introduction) | Task reports must batch reads, respect rate-limit headers, and label freshness (`FR-TSK-006`, `NFR-AIQ-010`). |
| Plane work item creation | Accepts `external_id` and `external_source` "for sync and import correlation." Lookup by external ID was not found in the reviewed page. [Create work item](https://developers.plane.so/api-reference/issue/add-issue) | Write the OnMeeting approval and action identifiers into these fields to support reconciliation of ambiguous outcomes. No idempotency-key mechanism was documented. Lookup support must be verified. |
| Plane webhooks | `X-Plane-Signature` is an "HMAC-SHA256 hex digest of the raw request body." Retries use exponential backoff. A webhook is disabled after 5 failed attempts, and 4xx responses are not retried. [Webhooks](https://developers.plane.so/dev-tools/intro-webhooks) | Verify signatures (`NFR-SEC-005`). Because webhooks can be disabled, run periodic reconciliation reads rather than relying only on webhooks. |
| Recall.ai | The Meeting Bot API supports platforms including Zoom, Google Meet, Microsoft Teams, and Webex. Media and transcripts are available in real time or after the meeting. [Getting started](https://docs.recall.ai/docs/getting-started), [Bot overview](https://docs.recall.ai/docs/bot-overview) | Imported recordings flow into the unified ingestion pipeline (`FR-CAP-004`, `FR-CAP-007`). |
| Recall.ai regions | Regions are "completely separate deployments" with their own credentials, and "all API resources are region-local." [Regions](https://docs.recall.ai/docs/regions) | Region choice is a privacy and data-residency decision. Configure one region per deployment. |
| Recall.ai verification | Webhooks and real-time endpoints are verified with a workspace verification secret and `webhook-*` headers. Signatures are HMAC-SHA256 over the message ID, timestamp, and body. Legacy accounts use Svix headers. [Authentication](https://docs.recall.ai/docs/authenticating-requests-from-recallai) | Verify every inbound event, and reject replays and unmatched bots (`NFR-SEC-005`). |
| Recall.ai retention | Retention is configurable per recording: timed, forever, or zero data retention. Default behavior depends on account creation date. Delete endpoints exist, and download URLs expire. [Storage and playback](https://docs.recall.ai/docs/storage-and-playback) | **Proposed:** set timed retention, copy media to OnMeeting object storage promptly, then delete provider media per policy (`NFR-PRIV-004`, DEC-005). |

## Consequences

- **Positive.**
  - Commodity capabilities are reused (ADR-0001 engineering strategy).
  - Each external service can be upgraded or replaced behind its adapter.
- **Negative.**
  - LiveKit and Plane add containers, ports, and hardware load to the local stack.
  - Recall.ai is a paid external dependency that needs credentials and consent rules before real use (DEC-005, DEC-013).
- **Negative.** Plane's permission model differs from OnMeeting's. A service API key could see more than the requesting user, so OnMeeting must enforce user scope before every Plane read and write (`FR-ACL-006`, `FR-AST-004`).
- **Follow-up.** Choose between a Plane identity mapping through a service key and per-user OAuth. Settle the Plane edition and license review, the LiveKit Egress-to-MinIO TLS path, and the Recall.ai region and retention values. AI speech in external meetings remains out of scope without separate approval (`FR-REP-001`).

## Related Requirements

`FR-MTG-001`, `FR-CAP-003`, `FR-CAP-004`, `FR-CAP-006`, `FR-CAP-007`, `FR-TSK-003`, `FR-TSK-004`, `FR-TSK-006`, `FR-REP-001`, `FR-ACL-006`, `NFR-INT-001`, `NFR-INT-002`, `NFR-SEC-005`, `NFR-PRIV-004`, `NFR-TEST-002`. This decision resolves the provider choice part of DEC-007 and the meeting bot provider choice under DEC-006. Feasibility probes and real-provider acceptance remain under DEC-006, DEC-007, and DEC-013.
