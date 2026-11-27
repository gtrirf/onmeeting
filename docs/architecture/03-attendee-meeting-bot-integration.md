# Attendee Meeting Bot Integration

Architecture direction · Phase 2 input

This document defines integration requirements for [ADR-0006](../adr/0006-attendee-meeting-bot-provider.md). Since 2026-11-27, Attendee capture is the **Phase A core flow** ([ADR-0007](../adr/0007-phase-a-scope-refocus.md)), and bot disclosure is required by `FR-CAP-008`. Attendee is the developer-approved primary external meeting bot provider, and **practical integration validation is pending**.

Facts about Attendee come from its [repository](https://github.com/attendee-labs/attendee) and [documentation](https://docs.attendee.dev/), accessed on 2026-11-27. OnMeeting state names, table names, and flows are **proposals**. A documented Attendee capability is not assumed to behave identically on every meeting platform or in every deployment mode. Section 12 lists what must be validated.

## 1. Boundaries

| Responsibility | Owner |
| --- | --- |
| Joining external meetings, platform interaction, raw recording | Attendee (self-hosted, independent deployment) |
| Authorization, consent, capture request records, state mapping, import, media processing, AI | OnMeeting |
| Native meetings | LiveKit ([ADR-0003](../adr/0003-livekit-plane-and-recall-integrations.md)) |

Proposed OnMeeting components:

- `MeetingBotProvider` port with an `AttendeeAdapter` built on HTTPX, plus a `MockMeetingBotProvider` for tests (`NFR-TEST-001`). Recall.ai and Vexa adapters are possible later behind the same port.
- A webhook endpoint in the API integrations module that verifies and stores events in an inbox.
- Bot lifecycle and media-import jobs in `worker-integrations`.
- Recovery sweeps in `scheduler`.

See [System architecture direction](01-system-architecture-direction.md).

## 2. Bot Creation and Meeting Admission

1. An authorized user submits a meeting URL, destination workspace, and optional join time (`FR-CAP-004`).
2. OnMeeting checks capture permission for the destination workspace (`FR-ACL-006`) and applies the approved consent policy (`FR-CAP-006`, DEC-005). Missing required consent blocks the request.
3. OnMeeting persists a `capture_request` with status `requested` **before** calling Attendee.
4. `worker-integrations` calls `POST /api/v1/bots` (header `Authorization: Token <key>`) with:
   - `meeting_url`;
   - `bot_name`: a disclosed name, for example "OnMeeting Notetaker" (exact text is a policy decision);
   - `deduplication_key`, derived from the capture request ID (Section 9);
   - `metadata`, containing only the capture request ID and no personal data;
   - `recording_settings` (Section 3);
   - optional `join_at`;
   - `automatic_leave_settings` bounding waiting and maximum duration;
   - optional `bot_chat_message` announcing recording, where policy requires it.
5. The returned bot ID is stored on the capture request.

Admission depends on the platform:

- A bot may sit in **Waiting Room** until a host admits it. Bounded waiting comes from `automatic_leave_settings`.
- **Zoom:** a developer-owned Zoom app with the Meeting SDK enabled is required. Without Zoom approval, bots can only join meetings hosted by the owning account.
- **Google Meet and Teams:** anonymous joins may be blocked by meeting or organization settings. Attendee documents `google_meet_settings` and `teams_settings` login options. Signed-in bot accounts are credentials that need secure storage and policy approval.

## 3. Audio and Video Recording

- `recording_settings.format` supports `mp4` (default), `mp3`, and `none`. `view` supports `speaker_view`, `gallery_view`, and `speaker_view_no_sidebar`.
- Proposed default: `mp4` where synchronized video playback is wanted (`FR-TRN-001`), and `mp3` for audio-only capture to reduce storage. Both formats are within the supported ingestion set (`FR-MED-001`).
- The recording is a mixed composite. OnMeeting's own diarization assigns speakers ([Speaker diarization](../research/03-speaker-diarization.md)). Attendee's `participant_events.speech_start_stop` events may later assist attribution. They are unvalidated and never treated as ground truth.
- Real-time audio WebSockets and output endpoints (speech, audio, video, chat) exist in Attendee's API but are **outside the baseline scope**.

## 3a. Participant Names for Speaker Labels (verified 2026-11-27)

Added for `FR-SPK-004` ([ADR-0007](../adr/0007-phase-a-scope-refocus.md)). What the Attendee documentation shows:

| Source | What it provides | Status |
| --- | --- | --- |
| `GET /api/v1/bots/{id}/participants` | `id`, `name`, `uuid`, `user_uuid`, `is_host` per participant ([Participant model](https://docs.attendee.dev/api-reference/models/Participant/index.md)) | Documented. Field descriptions are not given. |
| `participant_events` (webhook trigger and endpoint) | Join and leave, speech start and stop, screenshare start and stop | Documented |
| `websocket_settings.per_participant_audio` | Separate real-time audio per participant, tagged with `participant_uuid` ([realtime audio doc](https://github.com/attendee-labs/attendee/blob/main/docs/realtime_audio.md)) | Documented. Platform coverage is not documented. Not used in the Phase A baseline. |
| `recording_settings.format` | `mp4`, `mp3`, or `none`. No per-participant recording option is documented. | The saved recording is mixed. |
| Attendee transcript (`TranscriptUtterance`) | `speaker_name`, `speaker_uuid`, `speaker_is_host`, `timestamp_ms`, `duration_ms` | Only when Attendee-side transcription is enabled (`transcription_settings.enabled`, default true). This sends audio to the chosen transcription provider, so it is **off by default** in OnMeeting. |

**Proposed use.**
- OnMeeting diarizes the mixed recording itself.
- It then aligns diarized turns with Attendee speech start and stop events to suggest participant names as **unverified** labels.
- Names are display names chosen on the meeting platform, not verified identities.
- How well the alignment works is unverified and must be measured. If alignment fails, generic labels stay.

## 4. Bot Lifecycle and Recording States

Attendee documents 16 bot states. The proposed mapping to OnMeeting capture states:

| Attendee state | OnMeeting capture state | User-facing meaning |
| --- | --- | --- |
| Ready | `bot_created` | Bot created |
| Scheduled, Staged | `scheduled` | Bot will join at the scheduled time |
| Joining | `joining` | Joining the meeting |
| Waiting Room | `waiting_admission` | Waiting for the host to admit the bot |
| Joined - Not Recording | `joined_not_recording` | In the meeting, not recording yet |
| Joined - Recording | `recording` | Recording |
| Joined - Recording Paused | `recording_paused` | Recording paused |
| Joined - Recording Permission Denied | `recording_denied` | Host permission needed. Actionable failure. |
| Joining Breakout Room, Leaving Breakout Room | `breakout_transition` | Moving between rooms. Recording continuity unverified. |
| Leaving | `leaving` | Leaving the meeting |
| Post Processing | `provider_processing` | Preparing the recording |
| Ended | `ready_for_import`, then `importing` and `imported` | Recording available, then imported |
| Fatal Error | `failed` | Failure with reason where available |
| Data Deleted | `provider_data_deleted` | Provider copy removed, which is expected after import |

Rules:

- **Report only confirmed states.** Never infer recording from joining (`EC-REC-008`).
- **Fetch before acting.** Webhook order is not documented, so before acting on a terminal state, fetch the authoritative bot record with `GET /api/v1/bots/{id}`.
- **Stale signals change nothing.** Transitions are monotonic per capture request, except explicit pause and resume.
- **Partial recordings are unverified.** Whether a partial recording exists after **Fatal Error** must be checked per platform.

```mermaid
stateDiagram-v2
    [*] --> requested
    requested --> bot_created: bot created in Attendee
    requested --> creation_unknown: timeout during creation
    creation_unknown --> bot_created: reconciliation finds bot
    creation_unknown --> requested: confirmed absent, retry same key
    bot_created --> scheduled
    bot_created --> joining
    scheduled --> joining
    joining --> waiting_admission
    waiting_admission --> joined_not_recording
    joining --> joined_not_recording
    joined_not_recording --> recording
    joined_not_recording --> recording_denied
    recording --> recording_paused
    recording_paused --> recording
    recording --> leaving
    leaving --> provider_processing
    provider_processing --> ready_for_import: Ended confirmed by GET
    ready_for_import --> importing
    importing --> imported: checksum verified, pipeline queued
    importing --> ready_for_import: retryable import failure
    joining --> failed
    waiting_admission --> failed: admission timeout or denial
    recording_denied --> failed: not resolved in time
    recording --> failed: Fatal Error
    imported --> [*]
    failed --> [*]
```

## 5. Webhook Authentication and Event Deduplication

- **Configuration.** Use bot-level `webhooks` with the `bot.state_change` trigger, plus participant triggers only if adopted later. Attendee allows at most two webhooks per bot or project. URLs must use `https://`.
- **Authentication.** Verify `X-Webhook-Signature`: HMAC-SHA256 with the project webhook secret, base64-encoded. Attendee's examples sign JSON re-serialized with sorted keys. The exact canonical form must be validated against real deliveries before acceptance (`NFR-SEC-005`). Reject unsigned or invalid requests without processing them.
- **Binding.** Accept an event only if its `bot_id` maps to an existing capture request, and its `bot_metadata` capture request ID matches. Unknown bots are logged and dropped (`FR-ACL-006`).
- **Deduplication.** Store each delivery in a webhook inbox with a **unique constraint on `idempotency_key`**. A duplicate returns 2xx without reprocessing.
- **Fast acknowledgement.** Attendee retries a non-2xx response or one slower than 10 seconds up to 3 times with exponential backoff. The endpoint therefore stores the event and acknowledges quickly, and processing happens asynchronously.
- **Missed events.** Because retries are limited, `scheduler` polls `GET /api/v1/bots/{id}` for non-terminal capture requests. Webhooks are an optimization, not the only source of state.

## 6. Recording Retrieval and Protected Object Storage

**Proposed default: pull model.**

1. After `Ended` is confirmed, `worker-integrations` calls `GET /api/v1/bots/{id}/recording`. It returns a **short-lived S3 URL** and `start_timestamp_ms`. The expiry is undocumented.
2. HTTPX streams the file to OnMeeting object storage under a workspace-scoped key, with size limits and a SHA-256 checksum (`NFR-PERF-004`, `NFR-COST-002`).
3. Register it as the **original media** (`NFR-DUR-001`), and store `start_timestamp_ms` as the capture start anchor.
4. On a retry, request a fresh URL rather than reusing an expired one.

Rules:

- The Attendee URL and storage location are never returned to clients or written to logs. Playback uses OnMeeting's authorized media delivery (`NFR-SEC-004`).
- After a verified import, call `POST /api/v1/bots/{id}/delete_data`, which is allowed in `ended` or `fatal_error` only, according to the approved retention policy (`NFR-PRIV-004`, DEC-005). Attendee keeps bot metadata, such as ID, meeting URL, and creation time, for audit.
- **Alternative:** `external_media_storage_settings` can upload directly to a bucket "controlled by you", but it requires giving Attendee storage credentials. Support for OnMeeting's S3-compatible store is unverified, and the object storage product is still open ([ADR-0005](../adr/0005-core-technology-stack.md)).

## 7. Integration With the Media Pipeline

The import creates a recording with source `external_bot`, linked to the capture request, workspace, and consent record. It then enqueues the standard media job (`FR-CAP-007`, `FR-MED-001`–`FR-MED-004`). From there, the same validation, normalization, segmentation, STT, diarization, alignment, and intelligence steps apply as for uploads. AI processing uses the configured local or cloud providers ([ADR-0002](../adr/0002-hybrid-ai-provider-architecture.md)). Imports are idempotent per bot ID and checksum, so a repeated import never creates a second recording or duplicate transcript chunks (`NFR-CONS-001`).

## 8. Recording Consent and Workspace Authorization

- Capture requires recording permission in the destination workspace. The requester's access is rechecked when the import starts (`FR-ACL-005`).
- Consent follows the approved policy (DEC-005). Supporting mechanisms are a disclosed bot name, an optional `bot_chat_message`, and the platform's own recording indicators and host permission.
- `recording_denied` is shown as an actionable failure. OnMeeting never attempts to bypass platform recording controls.
- On withdrawal during a meeting, OnMeeting can call `pause_recording` or `leave`, according to policy. Late-join handling follows the approved policy (`FR-CAP-006`, `NFR-PRIV-001`).
- Signed-in bot accounts and Zoom app credentials are configured in Attendee, not exposed to OnMeeting users, and rotated as secrets.

## 9. Retry, Failure Recovery, and Duplicate Bot Prevention

- **Two layers of duplicate prevention.**
  1. OnMeeting: one active capture request per destination workspace, normalized meeting URL, and scheduled window. The exact rule is open.
  2. Attendee: `deduplication_key` equal to a stable value derived from the capture request ID. While a bot with that key is non-terminal, Attendee rejects creating another.
- **Ambiguous creation.** If `POST /bots` times out, mark the request `creation_unknown`. Retry with the **same** `deduplication_key`. A rejection then indicates an existing bot. Locate it through the bot list and `metadata` before retrying further. Rejection status codes and list filtering need validation.
- **Bounded retries.** HTTPX timeouts and retry profiles apply per call. Creation, polling, recording URL retrieval, and download are each retried within limits. Terminal provider errors (4xx validation) are not retried (`NFR-REL-002`).
- **Attendee restart.** In Celery mode, bots are killed on restart. Sweeps detect the resulting `failed` or stalled states and surface them. OnMeeting never silently re-sends a bot into a meeting without a new authorized request.
- **Import failure.** The original provider copy is not deleted until the import is verified.

## 10. Resource Requirements and Bot Isolation

- Per-bot CPU and memory requirements are **not documented** in the official sources reviewed. They must be measured per platform and recording format before setting concurrency limits (DEC-011).
- **Development (Compose, Celery mode).** Run one bot per worker container, because bots in one worker "share audio devices, so audio from separate meetings can bleed together." Cap concurrent bots explicitly.
- **Production.** Attendee recommends Kubernetes with `LAUNCH_BOT_METHOD="kubernetes"`, so that each bot runs in its own isolated pod.
- Deploy Attendee on hosts or resource pools separate from OnMeeting's `realtime` gateway and real-time inference, so bot load cannot degrade voice latency ([ADR-0002](../adr/0002-hybrid-ai-provider-architecture.md)).

## 11. Self-Hosted Development vs. Production

| Aspect | Development (three-week delivery) | Production |
| --- | --- | --- |
| Deployment | Attendee `dev.docker-compose.yaml` as a separate Compose project, started from repository scripts | Kubernetes with pod-per-bot. Official guidance is part of a paid self-hosting plan. |
| Bot durability | Bots killed when workers restart | Isolated pods. Restart behavior still to validate. |
| Webhooks | `https://` required. Needs a tunnel or locally trusted TLS, or recorded fixture replay for tests. | Public TLS endpoint behind the OnMeeting proxy |
| Storage | AWS details per README. S3-compatible support unverified. | Approved bucket with retention policy |
| Zoom | Unapproved app joins only the owning account's meetings | Zoom-approved app required for external meetings |
| License | Evaluation use | ELv2 legal review required before production or commercial use |
| Exposure | Attendee admin UI and API on an internal network only | Same. API key and webhook secret as managed secrets. |

## 12. Validation Tasks (Pending)

| Task | Linked decision |
| --- | --- |
| Run Attendee locally and complete Zoom, Google Meet, and Teams joins on test meetings. Record admission behavior, waiting room, recording permission, and the state sequence per platform. | DEC-006 |
| Verify webhook signature canonicalization, retries, duplicate deliveries, and event ordering against real deliveries | DEC-006 |
| Confirm `deduplication_key` rejection response, list filtering by metadata, and behavior after terminal states | DEC-006 |
| Confirm recording URL expiry, `start_timestamp_ms` semantics, mp4 and mp3 output, and partial recordings after failures | DEC-006, DEC-011 |
| Verify recording without Attendee-side transcription (no Deepgram key), or document the requirement | DEC-005, DEC-010 |
| Test S3-compatible storage configuration and `delete_data` | DEC-005, DEC-012 |
| Measure CPU, memory, and disk per bot and the safe concurrency limit | DEC-011 |
| Legal review of Elastic License 2.0 for OnMeeting's intended use | DEC-013 |
| Real-provider acceptance run with authorized test meetings, separate from mocked regression | DEC-013, `NFR-TEST-002` |

## 13. Traceability

`FR-CAP-004`, `FR-CAP-006`, `FR-CAP-007`, `FR-ACL-005`, `FR-ACL-006`, `FR-MED-001`, `FR-TRN-001`, `NFR-SEC-004`, `NFR-SEC-005`, `NFR-INT-001`, `NFR-PRIV-001`, `NFR-PRIV-004`, `NFR-REL-002`, `NFR-CONS-001`, `NFR-DUR-001`, `NFR-PERF-004`, `NFR-COST-002`, `NFR-TEST-001`, `NFR-TEST-002`, `UF-005`, `EC-REC-008`. [Functional requirements](../requirements/03-functional-requirements.md), [User flows and edge cases](../requirements/05-user-flows-and-edge-cases.md), [MVP decision register](../requirements/06-mvp-and-stretch-goals.md).
