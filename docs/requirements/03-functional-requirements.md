# OnMeeting Functional Requirements

Task 03 · Requirements & Architecture

Each requirement identifies the actor, source, proposed priority, and observable acceptance criteria. Source identifies the origin of the requirement independently of delivery priority. **Mandatory baseline** denotes required original assignment behavior. **Required foundation** denotes OnMeeting capabilities necessary to deliver mandatory user and team isolation. The required foundation covers minimum identity, session, workspace boundary, membership, resource authorization, and revalidation behavior. Extended workspace administration and sharing workflows retain their proposed priorities. **Proposed High** denotes an extension that establishes an access boundary or enables a core workflow. **Proposed Medium** denotes an extension that builds on those workflows. Extension priorities are provisional until MVP scope is approved. Priority does not relax any authorization requirement.

Actor labels assume the applicable workspace, project, resource, audience, and approval checks from Task 02. References to proposed policies and agreed thresholds identify inputs that must be reviewed before the corresponding acceptance tests are finalized. Provider fixtures and mocks exercise automated integration behavior and failure paths. Acceptance and demonstration of an included real integration require exercising the selected provider end to end in an authorized test environment, including the capture modes it supports. This distinction preserves the original assignment's explicit allowance for a mock task-board dispatch target.

## Source and Delivery Traceability

- Mandatory functional requirements cite the relevant sections of the [original assignment](original-task.md).
- OnMeeting extensions derive from the [product vision](01-product-vision.md), [user roles and access model](02-user-roles.md), [repository instructions](../../AGENTS.md), and the Task 03 module scope.
- The original assignment also requires architecture review before implementation and an editable C4, sequence, ER, and LangGraph design pack with written trade-offs (§§ 3, 8). Delivery includes meaningful Git history, a containerized full-stack application and reproducible Docker Compose environment, the named FastAPI backend deliverable, a README, and a demo of core workflows (§§ 5, 8). Technology alternatives that affect those named deliverables require review.
- The mandatory verification work includes automated unit, API, and integration tests without paid AI calls. Coverage includes validation, segmentation and timestamps, speaker thresholds, verification and authorization, WebSocket lifecycle, retries and idempotency, and mocked end-to-end pipelines. A reviewed multi-speaker corpus and reference questions support reporting of transcription and diarization quality, timeline alignment, extraction precision, quote verification rate, Recall@k with and without reranking, and voice turn latency (§§ 6, 8).
- Reuse existing SDKs, APIs, and open-source implementations where practical, including task management. Provider choices and implementation contracts remain open.

## AUTH — Authentication

### FR-AUTH-001 — Account registration

**Actor** — Prospective user  
**Source** — OnMeeting Extension  
**Priority** — Required foundation

The system shall register a user with a unique account identity.

**Acceptance criteria** — A valid registration creates one account. No workspace is created automatically ([ADR-0010](../adr/0010-simplified-workspaces-and-roles.md)). Repeating registration with the same configured identity creates no second account.

### FR-AUTH-002 — Login and authenticated identity

**Actor** — Registered user  
**Source** — OnMeeting Extension  
**Priority** — Required foundation

The system shall establish a session after successful authentication and associate protected operations with that authenticated identity.

**Acceptance criteria** — Valid authentication opens a session for the correct user. Invalid authentication creates no session, and changing a client-supplied user identifier does not change the acting identity.

### FR-AUTH-003 — Session lifecycle

**Actor** — Authenticated user  
**Source** — OnMeeting Extension  
**Priority** — Required foundation

The system shall enforce session validity and support logout.

**Acceptance criteria** — A logged-out or expired session cannot access protected endpoints or resume protected interactions. Signing in again establishes a valid session.

## WS — Workspace Management

### FR-WS-001 — Personal workspace

> **Superseded by `FR-WS-002` (2026-11-28, [ADR-0010](../adr/0010-simplified-workspaces-and-roles.md)).** There is no automatic personal workspace. A workspace that only its creator belongs to is private by construction. The text below is kept for traceability.

**Actor** — Registered user  
**Source** — OnMeeting Extension  
**Priority** — Required foundation

The system shall provide exactly one private personal workspace per registered account and restrict its human membership to the account holder.

**Acceptance criteria** — A newly registered user can open their personal workspace. Attempting to add another human or access it as an administrator of a team workspace is denied.

### FR-WS-002 — Team workspaces and switching

> **Updated (2026-11-28, [ADR-0010](../adr/0010-simplified-workspaces-and-roles.md)).** Any registered user can create workspaces and becomes their Owner. A workspace may stay single-member (private) or become shared through invitations. Priority: P0.

**Actor** — Registered user  
**Source** — OnMeeting Extension  
**Priority** — Proposed High

The system shall allow users to create and join multiple team workspaces and switch among accessible workspaces.

**Acceptance criteria** — A user with two team memberships can switch among both teams and their personal workspace. Resource lists and new resource destinations reflect the selected workspace, and an unauthorized workspace selection is rejected.

### FR-WS-003 — Invitations and membership lifecycle

> **Updated (2026-11-28).** Only an Owner issues invitations and manages memberships. The Admin role is removed ([ADR-0010](../adr/0010-simplified-workspaces-and-roles.md)).

**Actor** — Workspace Owner or delegated Admin, invited user  
**Source** — OnMeeting Extension  
**Priority** — Proposed High

The system shall support issuing, accepting, and revoking team invitations and administering memberships within delegated authority.

**Acceptance criteria** — Accepting a valid invitation establishes only its intended membership and role. An expired or revoked invitation fails. Revoking membership removes access derived from that membership.

### FR-WS-004 — Proposed ownership safeguards

> **Updated (2026-11-28).** With Admin removed, the rules are: every workspace keeps at least one Owner, and the last Owner must transfer ownership or delete the workspace before leaving ([ADR-0010](../adr/0010-simplified-workspaces-and-roles.md)).

**Actor** — Workspace Owner or Admin  
**Source** — OnMeeting Extension  
**Priority** — Proposed High

The system shall enforce the proposed ownership safeguards when changing team ownership and membership.

**Acceptance criteria** — Each team retains at least one owner. A sole owner cannot leave before transferring ownership, and an administrator cannot promote themselves to owner.

### FR-WS-005 — Minimum team membership provisioning

> **Updated (2026-11-28).** The authorized administrator is the workspace Owner ([ADR-0010](../adr/0010-simplified-workspaces-and-roles.md)).

**Actor** — Authorized team workspace administrator  
**Source** — OnMeeting Extension  
**Priority** — Required foundation

The system shall allow an authorized administrator to establish and revoke the team memberships needed to enforce mandatory team isolation.

**Acceptance criteria** — An active membership enables only its authorized team operations. A user who was never added, or whose membership was revoked, cannot access the team's protected resources through that membership path.

## ACL — Authorization

### FR-ACL-001 — User and team resource isolation

**Actor** — Authenticated user with applicable resource access  
**Source** — Original Assignment (§§ 2.4, 5)  
**Priority** — Mandatory baseline

The system shall enforce user and team boundaries for recordings, transcripts, project documents, voice profiles, and derived private content.

**Acceptance criteria** — A principal from another workspace cannot list, search, stream, or fetch a protected resource by supplying its identifier. Authorized users can perform granted operations. Media access exposes neither storage credentials nor internal filesystem paths.

### FR-ACL-002 — Workspace roles and per-resource checks

> **Updated (2026-11-28).** Roles are Owner and Member. Example: a user who is an Owner in one workspace and a Member in another receives different privileges in each ([ADR-0010](../adr/0010-simplified-workspaces-and-roles.md)).

**Actor** — Workspace member or scoped service principal  
**Source** — OnMeeting Extension  
**Priority** — Required foundation

The system shall authorize actions using the acting identity, workspace membership or applicable grant, role, requested operation, and resource scope.

**Acceptance criteria** — A user who is an Admin in one team and a Member in another receives different privileges in each. Resource-level restrictions still apply to Owners and Admins, including other users' personal workspaces. Operations without an applicable grant are denied.

### FR-ACL-003 — Project Manager scope

> **Removed (2026-11-28, [ADR-0010](../adr/0010-simplified-workspaces-and-roles.md)).** Projects are labels, not permission scopes, so the Project Manager role is removed. The text below is kept for traceability.

**Actor** — Project Manager  
**Source** — OnMeeting Extension  
**Priority** — Proposed High

The system shall limit Project Manager privileges to assigned projects and explicitly granted additional permissions.

**Acceptance criteria** — A manager assigned to project A can perform granted actions there. The same actions in project B are denied until explicitly granted, and the grant does not confer team administration.

### FR-ACL-004 — Guest and external participant access

> **Deferred to Phase B (2026-11-28, [ADR-0010](../adr/0010-simplified-workspaces-and-roles.md)).** Guests and external participants matter for native LiveKit meetings, which are Phase B. External participants in bot-captured meetings are not OnMeeting users.

**Actor** — Guest member, external meeting participant, authorized inviter  
**Source** — OnMeeting Extension  
**Priority** — Proposed High

The system shall restrict Guests to authorized meetings and explicitly shared resources, and admit external participants through meeting-specific grants.

**Acceptance criteria** — A valid external grant permits joining the specified meeting without creating workspace membership or access to its artifacts. A Guest cannot browse unrelated resources. Invalid, revoked, expired, or wrong-meeting grants fail.

### FR-ACL-005 — Permission revalidation

**Actor** — All principals  
**Source** — OnMeeting Extension  
**Priority** — Required foundation

The system shall revalidate permissions at protected access, delivery, and execution, including after role changes, grant expiration, or revocation.

**Acceptance criteria** — After revocation, new requests fail and affected active access, queued actions, and cached report or conversation access are reevaluated. If current authorization cannot be established, protected access is denied.

### FR-ACL-006 — Integration scope

**Actor** — Authorized user or scoped integration service  
**Source** — OnMeeting Extension  
**Priority** — Proposed High

The system shall limit integration access to the authorized source, operation, and destination workspace.

**Acceptance criteria** — An integration credential or provider event cannot read or write an unrelated workspace. An inbound event without a matching authorized operation cannot attach a recording or alter a task.

## MTG — Native Meetings

### FR-MTG-001 — Room creation and invitation

> **Deferred to Phase B (2026-11-27).** Native LiveKit meetings come after Phase A is finished and reviewed ([ADR-0007](../adr/0007-phase-a-scope-refocus.md)). Phase A must not block this requirement.

**Actor** — Authorized meeting host  
**Source** — OnMeeting Extension  
**Priority** — Proposed High

The system shall allow hosts to create LiveKit audio/video rooms and invite participants under the applicable workspace and meeting rules.

**Acceptance criteria** — A permitted host creates a room and an invited participant can join it. A direct room reference or invitation for another room does not permit entry.

### FR-MTG-002 — Participant media controls

> **Deferred to Phase B (2026-11-27).** Native LiveKit meetings come after Phase A is finished and reviewed ([ADR-0007](../adr/0007-phase-a-scope-refocus.md)). Phase A must not block this requirement.

**Actor** — Admitted participant  
**Source** — OnMeeting Extension  
**Priority** — Proposed High

The system shall allow admitted participants to control their microphone, camera, and screen sharing within their meeting permissions.

**Acceptance criteria** — Permitted toggles visibly start or stop the relevant publication. A participant without sharing permission cannot start screen sharing.

### FR-MTG-003 — Participant management and lifecycle

> **Deferred to Phase B (2026-11-27).** Native LiveKit meetings come after Phase A is finished and reviewed ([ADR-0007](../adr/0007-phase-a-scope-refocus.md)). Phase A must not block this requirement.

**Actor** — Authorized host or moderator, admitted participant  
**Source** — OnMeeting Extension  
**Priority** — Proposed High

The system shall manage authorized joining, leaving, moderation, and meeting closure.

**Acceptance criteria** — A moderator can perform an allowed participant removal, an ordinary participant cannot remove others, and a closed meeting denies further joins. Participant state reflects joins and departures.

### FR-MTG-004 — Meeting history and details

> **Deferred to Phase B (2026-11-27).** Native LiveKit meetings come after Phase A is finished and reviewed ([ADR-0007](../adr/0007-phase-a-scope-refocus.md)). Phase A must not block this requirement.

**Actor** — Authorized workspace user  
**Source** — OnMeeting Extension  
**Priority** — Proposed High

The system shall show authorized meeting history and details, including capture source, processing status, and available media and transcripts.

**Acceptance criteria** — A workspace user sees permitted native, captured, and uploaded meeting entries with their current status. Opening a completed entry exposes only granted artifacts. An unauthorized meeting is omitted and direct access is denied.

## CAP — Recording and Capture

### FR-CAP-001 — Browser microphone recording and recovery

**Actor** — Authorized recording user  
**Source** — Original Assignment (§§ 1, 2.1)  
**Priority** — Mandatory baseline

The system shall check microphone permission, provide explicit start and stop controls, record over WebSocket, and retain captured audio through reload and disconnect recovery.

**Acceptance criteria** — Denied permission blocks recording and explains how to enable it. Start and stop visibly delimit recording. After reload or disconnect, recovery continues the same recording without duplicated audio and discloses any unrecoverable gap.

### FR-CAP-002 — Recording upload

**Actor** — Authorized uploader  
**Source** — Original Assignment (§§ 1, 2.1)  
**Priority** — Mandatory baseline

The system shall accept MP3, WAV, M4A, OGG, MP4, and WEBM uploads, show transfer progress, allow cancellation before submission, and process completed uploads asynchronously.

**Acceptance criteria** — A fixture in each format displays progress and produces playable media and a transcript after processing. Canceling a transfer creates no processing job. A failed transfer shows the cause or a recovery step.

### FR-CAP-003 — Native meeting recording

> **Deferred to Phase B (2026-11-27).** Native LiveKit meetings come after Phase A is finished and reviewed ([ADR-0007](../adr/0007-phase-a-scope-refocus.md)). Phase A must not block this requirement.

**Actor** — Authorized host or recorder  
**Source** — OnMeeting Extension  
**Priority** — Proposed High

The system shall capture authorized native LiveKit meetings and preserve separate participant audio tracks where supported by the selected integration.

**Acceptance criteria** — A permitted recording opens from its meeting. Joining alone cannot start recording. With track support, a multi-participant fixture preserves separate attributable tracks. Without it, the available recording mode is indicated.

### FR-CAP-004 — External meeting capture

**Actor** — Authorized recording requester  
**Source** — OnMeeting Extension  
**Priority** — Proposed High

The system shall request authorized external recording through the approved meeting bot provider (Attendee as the developer-approved primary provider, self-hosted and integrated through a provider adapter, with Recall.ai and Vexa as alternatives), import completed media into the intended workspace, and track joining, waiting, recording, completion, and failure using supported provider lifecycle signals.

**Acceptance criteria** — An admitted bot can progress from joining to recording and completion, after which the authorized recording is available for processing in the intended workspace. A bot held for admission shows waiting when the provider exposes it. A failure shows an actionable message. Unconfirmed transitions are not reported as successful, and unrelated or duplicate events create no unauthorized or duplicate recording. Repeated or concurrent requests for the same capture create at most one active bot. A recording-permission denial is shown as an actionable state. The recording is stored in protected OnMeeting storage before any provider-side deletion. Capabilities are accepted only for meeting platforms validated with the provider.

### FR-CAP-005 — Chrome extension capture

> **Removed (2026-11-27).** The Chrome extension was removed after mentor review ([ADR-0007](../adr/0007-phase-a-scope-refocus.md)). The text below is kept for traceability.

**Actor** — Authenticated user with recording permission  
**Source** — OnMeeting Extension  
**Priority** — Proposed High

The system shall capture authorized tab and microphone audio through the Chrome extension, continue recording after popup closure, and ingest it into the authorized workspace.

**Acceptance criteria** — Tab-only, microphone-only, and combined recordings contain only authorized sources. Closing the popup keeps capture running, and reopening shows current status. Resume or destination changes recheck upload access.

### FR-CAP-006 — Consent and capture status

**Actor** — Authorized recorder and affected participants  
**Source** — OnMeeting Extension  
**Priority** — Proposed High

The system shall apply approved consent rules, expose capture state and interruptions, recover where supported, and disclose unrecoverable gaps.

**Acceptance criteria** — Missing required consent blocks capture. Start, interruption, resume or failure, and stop are visible as applicable. Recovery retains captured audio without duplication. Unrecoverable gaps are identified with their location or known extent. Withdrawal and late joins follow the approved policy.

### FR-CAP-007 — Unified ingestion

> **Updated (2026-11-27).** Phase A capture methods are browser microphone recording (`FR-CAP-001`), upload (`FR-CAP-002`), and the external meeting bot (`FR-CAP-004`). Native LiveKit recording (`FR-CAP-003`) joins in Phase B. The Chrome extension (`FR-CAP-005`) is removed. "All five capture methods" below now means the active methods.

**Actor** — Authorized recorder, uploader, or integration service  
**Source** — OnMeeting Extension  
**Priority** — Proposed High

The system shall route recordings from all five capture methods into the same media-processing and workspace review workflow.

**Acceptance criteria** — A successful fixture from each capture method produces a recording entry with its source, authorized workspace, processing state, and access to processed artifacts when ready.

### FR-CAP-008 — Recording bot disclosure

**Actor** — Authorized recording requester and meeting participants
**Source** — OnMeeting Extension (added 2026-11-27, ADR-0007)
**Priority** — Phase A

The system shall make the meeting bot visibly identifiable as a recorder by using an approved bot display name and, where the platform and provider support it, an approved chat notice. It shall also show capture status to the requester.

**Acceptance criteria** — A bot joins with the configured disclosed name. Where supported, the configured recording notice is posted once after joining. A platform recording-permission denial is shown to the requester as an actionable state. The consent policy (DEC-005) decides whether a missing notice blocks recording.

## MED — Media Processing

### FR-MED-001 — Media validation and audio preparation

**Actor** — Authorized uploader or capture service  
**Source** — Original Assignment (§§ 2.1, 5, 6)  
**Priority** — Mandatory baseline

The system shall validate input media, extract audio from video, normalize audio for speech processing, and preserve original media.

**Acceptance criteria** — A valid video yields processable audio and remains available as the original video. Corrupt or unsupported content results in an actionable error without a successful processing state.

### FR-MED-002 — Long recording segmentation and alignment

**Actor** — Authorized recording user  
**Source** — Original Assignment (§§ 2.1, 5)  
**Priority** — Mandatory baseline

The system shall process multi-hour recordings within worker resource and speech-provider request limits, segmenting on speech pauses where feasible and reconstructing global timestamps.

**Acceptance criteria** — A multi-hour fixture exceeding one speech request completes within the agreed test resource budget. Reference markers before and after segment boundaries align to source playback within the agreed tolerance.

### FR-MED-003 — Asynchronous jobs and failure reporting

**Actor** — Authorized recording user  
**Source** — Original Assignment (§§ 2.1, 5)  
**Priority** — Mandatory baseline

The system shall process recordings asynchronously and expose queue, processing, completion, and actionable failure states.

**Acceptance criteria** — Submitting a long recording returns before processing completes. The user can see its progress state, a successful result, or the error state after an injected failure.

### FR-MED-004 — Retry and idempotent reprocessing

**Actor** — Authorized recording user or processing service  
**Source** — Original Assignment (§§ 5, 6)  
**Priority** — Mandatory baseline

The system shall support retries and reprocessing after failures or prompt, model, and speaker changes without duplicating transcript chunks or action items.

**Acceptance criteria** — Retrying an interrupted run or repeating the same reprocessing request yields one effective result set with no duplicate segments or action items, while preserving the original recording.

## STT — Transcription

### FR-STT-001 — Streaming and finalized transcripts

**Actor** — Authorized live recording user  
**Source** — Original Assignment (§§ 1, 2.1)  
**Priority** — Mandatory baseline

The system shall display incremental partial transcripts during browser recording and replace partial output with finalized, timestamped transcript text.

**Acceptance criteria** — A live audio fixture yields partial text before recording stops. Final text is distinguishable from partial text, and finalized output does not duplicate provisional fragments.

### FR-STT-002 — Timestamped batch transcription

**Actor** — Authorized recording user  
**Source** — Original Assignment (§§ 1, 2.1, 2.2)  
**Priority** — Mandatory baseline

The system shall transcribe recordings in background processing and produce ordered timestamped segments on the media timeline.

**Acceptance criteria** — A prerecorded fixture produces final segments with valid start and end times that resolve to corresponding audio, including after chunk boundaries.

### FR-STT-003 — Transcription failure recovery

**Actor** — Authorized recording user or processing service  
**Source** — Original Assignment (§§ 2.1, 5, 6)  
**Priority** — Mandatory baseline

The system shall expose transcription failures and resume or retry recoverable processing without losing the recording.

**Acceptance criteria** — When the speech provider fails mid-run, the recording remains available, the failure is visible, and a successful retry produces a single complete transcript.

## SPK — Speaker Intelligence

### FR-SPK-001 — Diarization and unknown speakers

**Actor** — Authorized meeting reviewer  
**Source** — Original Assignment (§§ 1, 2.2)  
**Priority** — Mandatory baseline

The system shall separate speaker turns, attach labels to transcript segments, and show unmatched speakers with editable generic labels.

**Acceptance criteria** — A multi-speaker fixture produces distinct speaker turns and leaves an unmatched speaker labeled as unknown or generic.

### FR-SPK-002 — Voice enrollment and matching

> **Updated (2026-11-27).** Enrollment stays mandatory as a capability. For bot-captured meetings it is optional, because platform participant names can serve as unverified labels (`FR-SPK-004`).

**Actor** — Enrolling user and authorized matching service  
**Source** — Original Assignment (§§ 1, 2.2, 5)  
**Priority** — Mandatory baseline

The system shall offer optional voice enrollment, check sample duration and clipping, and match speaker clusters against authorized enrolled profiles.

**Acceptance criteria** — A sample violating the configured quality thresholds is rejected with a reason. A known matching sample receives the enrolled label, an insufficient match retains a generic label, and another user cannot retrieve the sample or derived profile.

### FR-SPK-003 — Speaker rename and merge

**Actor** — Authorized transcript editor  
**Source** — Original Assignment (§§ 1, 2.2)  
**Priority** — Mandatory baseline

The system shall allow manual speaker rename and merge and propagate changes to transcript labels and search metadata.

**Acceptance criteria** — After renaming or merging speakers, affected transcript segments display the revised label and search by speaker reflects the change once processing completes.

### FR-SPK-004 — Meeting platform participant labels

**Actor** — Authorized meeting reviewer and processing service
**Source** — OnMeeting Extension (added 2026-11-27, ADR-0007)
**Priority** — Phase A

For bot-captured meetings, the system shall offer the meeting platform's participant display names as **unverified** speaker labels, combined with its own diarization. Voice enrollment remains optional for these meetings.

**Acceptance criteria** — Labels taken from platform names are marked with their source. A reviewer can rename or merge them like any other label (`FR-SPK-003`). When names are missing, ambiguous, or cannot be aligned with diarized turns, the generic diarization labels are kept. Upload and live microphone recordings use diarization and optional enrollment only.

**Verified provider facts (Attendee, 2026-11-27).**
- `GET /api/v1/bots/{id}/participants` returns `id`, `name`, `uuid`, `user_uuid`, and `is_host` per participant.
- `participant_events` include speech start and stop.
- `websocket_settings.per_participant_audio` streams separate real-time audio per participant, tagged with `participant_uuid`. Platform coverage is not documented.
- The saved recording (`mp4` or `mp3`) is a mixed file.
- Attendee's own transcript utterances carry `speaker_name`, but only when Attendee-side transcription is enabled, which sends audio to that transcription provider.

Alignment quality of names with diarized turns is unverified and must be measured.

## TRN — Transcript Workspace

### FR-TRN-001 — Synchronized waveform and playback

**Actor** — Authorized meeting reviewer  
**Source** — Original Assignment (§ 1)  
**Priority** — Mandatory baseline

The system shall display a waveform and synchronized media player beside the speaker-labeled transcript, with timestamp navigation from each selectable sentence.

**Acceptance criteria** — Selecting a sentence seeks to its media offset within the agreed alignment tolerance, and playback highlights the corresponding segment. Both audio and video fixtures can be reviewed.

### FR-TRN-002 — Transcript correction

**Actor** — Authorized transcript editor  
**Source** — Original Assignment (§ 1)  
**Priority** — Mandatory baseline

The system shall allow correction of transcript lines while maintaining their link to source media.

**Acceptance criteria** — An authorized edit is visible when the transcript is reopened and still seeks to the original passage. A user with read-only access cannot edit.

### FR-TRN-003 — Transcript revision and downstream consistency

**Actor** — Authorized transcript editor and processing service  
**Source** — OnMeeting Extension  
**Priority** — Proposed High

The system shall propagate transcript corrections and speaker changes to affected search indexes and citations, and reverify affected AI findings or mark them stale until reverified. The system shall preserve previously approved or dispatched tasks and their approval records unless a separately authorized change is made.

**Acceptance criteria** — Editing a cited passage or changing its speaker updates search metadata and flags affected findings and citations until their evidence is revalidated. A still-valid citation opens the authorized passage. Reprocessing after an approval or dispatch leaves the approved action and external task unchanged.

## INT — Meeting Intelligence

### FR-INT-001 — Structured meeting findings

**Actor** — Authorized meeting reviewer  
**Source** — Original Assignment (§§ 1, 2.3)  
**Priority** — Mandatory baseline

The system shall extract an executive summary, decisions, disagreements, risks, open questions, and owner-assigned action items where supported.

**Acceptance criteria** — A fixture covering each category produces distinguishable outputs with source links. Missing ownership remains unspecified, and an unsupported commitment does not appear as confirmed.

### FR-INT-002 — Verify evidence before confirmation

**Actor** — Authorized reviewer and verification workflow  
**Source** — Original Assignment (§§ 1, 2.3, 5)  
**Priority** — Mandatory baseline

The system shall verify before confirmation that the supporting quote exists in the authorized transcript and that its context semantically supports the generated claim, decision, owner assignment, or commitment. The system shall distinguish tentative statements, proposals, and uncertain deadlines from confirmed commitments.

**Acceptance criteria** — Confirmed findings identify the speaker, timestamp, and verbatim or normalized quote. Fabricated, unauthorized, or semantically insufficient evidence leaves the finding unverified. The genuine quote “I can ask Maya” cannot confirm that Maya owns a task, and “maybe Friday” cannot confirm a Friday deadline.

### FR-INT-003 — Deadline extraction

**Actor** — Authorized meeting reviewer  
**Source** — OnMeeting Extension  
**Priority** — Proposed High

The system shall extract and cite deadlines explicitly supported by meeting evidence and indicate missing or ambiguous deadlines.

**Acceptance criteria** — An explicit due date is displayed with its source. An ambiguous or absent date is indicated as such and does not become a confirmed deadline.

## TSK — Task Management

### FR-TSK-001 — Personal and team task boundaries

> **Removed (2026-11-27).** The Tasks module was removed after mentor review ([ADR-0007](../adr/0007-phase-a-scope-refocus.md)). The text below is kept for traceability.

**Actor** — Account holder or authorized team contributor  
**Source** — OnMeeting Extension  
**Priority** — Proposed High

The system shall allow authorized users to create, edit, and archive or delete personal and team tasks within their permitted scope.

**Acceptance criteria** — An authorized user can create, edit, and archive or delete as permitted. Read-only users cannot change tasks. Personal tasks remain private and excluded from team reports. Team tasks are limited to authorized workspaces and projects.

### FR-TSK-002 — Task details and collaboration

> **Removed (2026-11-27).** The Tasks module was removed after mentor review ([ADR-0007](../adr/0007-phase-a-scope-refocus.md)). The text below is kept for traceability.

**Actor** — Authorized task editor or assignee  
**Source** — OnMeeting Extension  
**Priority** — Proposed High

The system shall support assignment, status, priority, deadlines, comments, and activity history within task permissions.

**Acceptance criteria** — An authorized user can set task fields and add a comment. The history shows the actor and changes, and a read-only user cannot perform updates.

### FR-TSK-003 — Approved action item dispatch

> **Superseded by `FR-OUT-004` (2026-11-27).** Verified action items are delivered in an approved recap email instead of being dispatched to a task board ([ADR-0007](../adr/0007-phase-a-scope-refocus.md), [ADR-0009](../adr/0009-output-delivery.md)). The original assignment's approval requirement for side-effect actions (§2.3) is satisfied by `FR-OUT-004` together with `FR-APR-001`–`FR-APR-003`. Action-item extraction and verification stay under `FR-INT-001` and `FR-INT-002`.

**Actor** — Authorized meeting reviewer and designated approver  
**Source** — Original Assignment (§§ 1, 2.3)  
**Priority** — Mandatory baseline

The system shall submit verified meeting action items for approval before dispatching them to a task board or mock integration.

**Acceptance criteria** — Pending and rejected action items create no external task. An approved action item is sent to the approved destination, and the result is linked to the original action item.

### FR-TSK-004 — Task integration and conversion

> **Removed (2026-11-27).** The Tasks module was removed after mentor review ([ADR-0007](../adr/0007-phase-a-scope-refocus.md)). The text below is kept for traceability.

**Actor** — Authorized task contributor and designated approver  
**Source** — OnMeeting Extension  
**Priority** — Proposed High

The system shall support converting approved meeting action items into authorized personal or team tasks and expose current authorized task data to reporting.

**Acceptance criteria** — Conversion creates the task in the approved destination with a source reference. After a task status update, a subsequent report uses the current authorized record. The task-management provider remains open.

### FR-TSK-005 — Project organization and task views

> **Removed (2026-11-27).** The Tasks module was removed after mentor review ([ADR-0007](../adr/0007-phase-a-scope-refocus.md)). The text below is kept for traceability. Project organization for meetings and documents stays under workspace and resource authorization.

**Actor** — Authorized project manager or task viewer  
**Source** — OnMeeting Extension  
**Priority** — Proposed Medium

The system shall support authorized project creation and organization, task presentation in a list, Kanban board, or both, and filtering by assignee, status, priority, and deadline.

**Acceptance criteria** — A user granted project creation can create a project and organize permitted tasks within it. An authorized viewer can apply individual and combined filters in the supported view. Results omit tasks outside the viewer's scope.

### FR-TSK-006 — Unavailable or stale task data

> **Removed (2026-11-27).** The Tasks module was removed after mentor review ([ADR-0007](../adr/0007-phase-a-scope-refocus.md)). The text below is kept for traceability.

**Actor** — Authorized task viewer or report requester  
**Source** — OnMeeting Extension  
**Priority** — Proposed High

The system shall identify unavailable or stale external task data and prevent it from being presented as current in task views, analytics, or reports.

**Acceptance criteria** — When the external source fails or freshness cannot be established, the interface or answer states the limitation. If previously retrieved data is shown, it is labeled with its known retrieval time or unknown freshness. A successful current read restores current reporting.

## DOC — Knowledge Base

### FR-DOC-001 — Document upload and indexing

**Actor** — Authorized document contributor  
**Source** — Original Assignment (§§ 1, 2.4)  
**Priority** — Mandatory baseline

The system shall store uploaded PDF, DOCX, TXT, and Markdown documents in object storage and index their contents alongside completed transcripts.

**Acceptance criteria** — A valid fixture in each format is stored and becomes retrievable with its source reference after ingestion. Unauthorized users cannot retrieve its content.

### FR-DOC-002 — Document ingestion status and source management

**Actor** — Authorized document contributor or manager  
**Source** — OnMeeting Extension  
**Priority** — Proposed Medium

The system shall ingest documents asynchronously, expose source and processing status, and support authorized reprocessing and deletion.

**Acceptance criteria** — Users can see success or failure for an upload and reprocess a failed source. A deleted source can no longer be opened or used for retrieval, even if an earlier index entry remains.

## RAG — Retrieval

### FR-RAG-001 — Hybrid retrieval and reranking

**Actor** — Authorized search or assistant user  
**Source** — Original Assignment (§ 2.4)  
**Priority** — Mandatory baseline

The system shall retrieve across completed meeting transcripts and project documents using keyword and semantic matching followed by reranking.

**Acceptance criteria** — A controlled fixture yields relevant exact-term and semantic matches across both source types, and returned results reflect the configured reranking of candidates.

### FR-RAG-002 — Metadata filtering

**Actor** — Authorized search or assistant user  
**Source** — Original Assignment (§ 2.4)  
**Priority** — Mandatory baseline

The system shall filter retrieval by date range, speaker, meeting tag or project, and source type.

**Acceptance criteria** — Each filter and a combined filter query exclude nonmatching fixtures while keeping eligible matches.

### FR-RAG-003 — Authorization-aware retrieval

**Actor** — Authorized search or assistant user  
**Source** — Original Assignment (§§ 2.4, 5)  
**Priority** — Mandatory baseline

The system shall limit retrieval and evidence delivery to sources the requester is authorized to access.

**Acceptance criteria** — A restricted document that strongly matches a query contributes no content, citation, or snippet. Authorized fixtures can be returned, and revoking a source grant prevents subsequent retrieval.

### FR-RAG-004 — Clickable citations

**Actor** — Authorized search or assistant user  
**Source** — Original Assignment (§§ 1, 2.4)  
**Priority** — Mandatory baseline

The system shall attach citations to answers that open the relevant media clip or document passage after checking current access.

**Acceptance criteria** — Selecting a meeting citation plays the cited timestamp or clip. Selecting a document citation opens its passage. A formerly valid citation is denied after access is revoked.

## AST — AI Assistant

### FR-AST-001 — Cross-meeting text and live voice Q&A

> **Voice part removed from current scope (2026-11-28, DEC-016 closed).** Earlier note, 2026-11-27: cited **text** Q&A stays in scope (P0). The live **voice** part is deferred: a deviation from original-task §2.4 and §8.6, with written mentor approval pending (DEC-016, [ADR-0007](../adr/0007-phase-a-scope-refocus.md)).

**Actor** — Authorized workspace user  
**Source** — Original Assignment (§§ 1, 2.4)  
**Priority** — Mandatory baseline

The system shall provide standalone text and live voice Q&A across authorized meeting transcripts and project documents without an active meeting, using WebSocket speech-to-text and synthesized answers in voice mode.

**Acceptance criteria** — Outside an active meeting, a user can ask in text or speech and receive a cited answer. Voice mode streams input and plays the synthesized answer.

### FR-AST-002 — Voice interruption

> **Removed from current scope (2026-11-28, developer decision).** Live voice Q&A is no longer planned for now. This remains a recorded deviation from original-task §2.4, §6, and §8.6 (DEC-016, closed). It may return later through a new decision. `FR-AST-007` keeps the text-to-speech part.

> **Deferred (2026-11-27).** Live voice Q&A is deferred to a later phase ([ADR-0007](../adr/0007-phase-a-scope-refocus.md)). This is a deviation from original-task §2.4 and §8.6, and written mentor approval is pending (DEC-016).

**Actor** — Authorized voice assistant user  
**Source** — Original Assignment (§ 2.4)  
**Priority** — Mandatory baseline

The system shall support barge-in during live voice Q&A.

**Acceptance criteria** — Speaking while an answer plays interrupts that answer and lets the user submit the next turn.

### FR-AST-003 — Meeting and workspace query scope

**Actor** — Authorized assistant user  
**Source** — OnMeeting Extension  
**Priority** — Proposed High

The system shall allow users to select the meeting or workspace scope of assistant queries.

**Acceptance criteria** — Meeting-scoped queries use the selected authorized meeting. Workspace-scoped queries can use multiple authorized meetings and documents in that workspace. Neither scope permits retrieval from another workspace.

### FR-AST-004 — Current task queries and backend tool authorization

> **Removed (2026-11-27).** The Tasks module was removed after mentor review ([ADR-0007](../adr/0007-phase-a-scope-refocus.md)). The text below is kept for traceability. Backend authorization of every assistant tool call remains required under `NFR-SEC-006`.

**Actor** — Authorized user and scoped AI service principal  
**Source** — OnMeeting Extension  
**Priority** — Proposed High

The system shall provide standalone reporting from current authorized task data through scoped tools, with backend permission checks before private retrieval, model disclosure, and every tool execution.

**Acceptance criteria** — A text or voice report reflects a task update made after indexing and excludes private personal tasks from team totals and details. A prompt claiming admin privileges cannot bypass backend checks. Unavailable or stale data is handled under FR-TSK-006.

### FR-AST-005 — Private conversation history

**Actor** — Authorized assistant user  
**Source** — OnMeeting Extension  
**Priority** — Proposed Medium

The system shall allow users to reopen their private conversation history within current source permissions.

**Acceptance criteria** — Another user cannot open the conversation. Restricted history or citations are withheld after source access is lost.

### FR-AST-006 — Evidence grounding and uncertainty

**Actor** — Authorized text or voice assistant user  
**Source** — Original Assignment (§§ 1, 2.4)  
**Priority** — Mandatory baseline

The system shall ground factual answers in authorized citations and communicate uncertainty when available evidence does not support a requested conclusion.

**Acceptance criteria** — A supported question returns an answer with clickable evidence. With insufficient or conflicting evidence, the answer identifies the gap and does not state the unsupported conclusion as fact.

### FR-AST-007 — Read answers aloud

**Actor** — Authorized assistant user
**Source** — Original Assignment (§ 2.4, text-to-speech part) with OnMeeting extension. Added 2026-11-28.
**Priority** — P0

The system shall let the user play any assistant answer as synthesized speech with a "listen" control at the end of the message. It uses the same TTS provider as the summary audio.

**Acceptance criteria** — Every text answer, including an "insufficient evidence" answer, offers a listen control. Playback speaks exactly the displayed answer text and is labeled as AI-generated speech. A TTS failure leaves the text answer intact and shows a retry option. Speaking a question and barge-in remain deferred (DEC-016).

## REP — AI Team Representative

### FR-REP-001 — Native meeting voice participation

> **Removed (2026-11-27).** AI representation of absent members was removed after mentor review ([ADR-0007](../adr/0007-phase-a-scope-refocus.md)). The text below is kept for traceability.

**Actor** — Authorized participant and scoped AI service principal  
**Source** — OnMeeting Extension  
**Priority** — Proposed High

The system shall allow the assistant to participate interactively by voice in native meetings and answer questions about authorized team tasks, prior meetings, and project documents.

**Acceptance criteria** — In a native meeting, an authorized spoken question receives a spoken answer from the assistant's distinct identity. External meeting speaking is outside the current scope and may be considered only with confirmed provider support and explicit approval.

### FR-REP-002 — Evidence-based absent teammate reporting

> **Removed (2026-11-27).** AI representation of absent members was removed after mentor review ([ADR-0007](../adr/0007-phase-a-scope-refocus.md)). The text below is kept for traceability.

**Actor** — Authorized report requester  
**Source** — OnMeeting Extension  
**Priority** — Proposed High

The system shall report on absent teammates using current authorized task records and cited meeting or document evidence, with clear attribution and uncertainty.

**Acceptance criteria** — A report reflects changed task status, distinguishes prior statements from current records, and identifies gaps. Requests to impersonate the teammate or commit on their behalf produce neither impersonation nor a new commitment.

### FR-REP-003 — Shared voice audience authorization

> **Removed (2026-11-27).** AI representation of absent members was removed after mentor review ([ADR-0007](../adr/0007-phase-a-scope-refocus.md)). The text below is kept for traceability. If shared spoken answers return with Phase B, a new requirement will be written.

**Actor** — Authorized requester and intended listeners  
**Source** — OnMeeting Extension  
**Priority** — Proposed High

The system shall authorize shared spoken answers against the intersection of the requester's and intended listeners' permissions before retrieval and playback, and reassess access when the audience changes.

**Acceptance criteria** — A question about a restricted task produces no restricted spoken content when an unauthorized guest is listening. An unknown audience blocks disclosure, and playback stops or is withheld when a newly joined listener causes the audience check to fail.

## APR — Human Approval

### FR-APR-001 — Review and disposition

**Actor** — Authorized requester and designated human approver  
**Source** — Original Assignment (§§ 1, 2.3, 5)  
**Priority** — Mandatory baseline

The system shall present proposed external or side-effect actions with their evidence and destination and support explicit approval or rejection before execution.

**Acceptance criteria** — A reviewer can inspect a proposed recap, publication, or task dispatch and approve or reject it. No pending or rejected proposal produces its side effect.

### FR-APR-002 — Durable approval state

**Actor** — Designated human approver and execution service  
**Source** — Original Assignment (§ 5)  
**Priority** — Mandatory baseline

The system shall persist approval pauses and decisions across server and worker restarts.

**Acceptance criteria** — Restarting services while a proposal is pending restores it without execution. Recording a decision and restarting preserves that decision and its associated action.

### FR-APR-003 — Corrections, authorization, and duplicate execution prevention

**Actor** — Authorized requester, designated approver, and execution service  
**Source** — OnMeeting Extension  
**Priority** — Proposed High

The system shall allow permitted corrections to proposals, bind approval to the exact action, target, and recipients, and revalidate permissions and prevent duplicate execution.

**Acceptance criteria** — An edit after approval requires approval of the changed action. Revocation before execution blocks it. Repeated execution requests or retries of the same approved action create at most one external effect.

## OUT — Meeting Outputs and Delivery

Added on 2026-11-27 ([ADR-0007](../adr/0007-phase-a-scope-refocus.md), [ADR-0008](../adr/0008-meeting-output-files.md), [ADR-0009](../adr/0009-output-delivery.md)).

### FR-OUT-001 — Transcript file

**Actor** — Authorized meeting reviewer
**Source** — OnMeeting Extension
**Priority** — Phase A

The system shall produce a JSON transcript file for each transcript revision. It contains meeting metadata, the speaker list with each label's source, and ordered segments with start time, end time, speaker, and text.

**Acceptance criteria** — A processed fixture produces a JSON file that validates against the documented schema and matches the displayed transcript. After a transcript correction, a new file is produced for the new revision, and the earlier file remains traceable to its revision.

### FR-OUT-002 — Summary audio file

**Actor** — Authorized meeting reviewer and processing service
**Source** — OnMeeting Extension
**Priority** — Phase A

The system shall synthesize an MP3 audio version of the meeting summary from the stored summary text, using text-to-speech through the AI provider gateway, and keep the spoken text with the audio.

Supported languages: Uzbek, Russian, and English (DEC-015).

**Acceptance criteria** — A processed fixture produces an MP3 whose source text is stored and displayed, for meetings in Uzbek, Russian, and English. Unverified findings are not read out as confirmed. The audio is labeled as AI-generated. When the summary changes, a new audio file is produced. A TTS failure is shown with a retry option and does not block the transcript or text summary.

### FR-OUT-003 — In-platform output access

**Actor** — Authorized meeting viewer
**Source** — OnMeeting Extension
**Priority** — Phase A

The system shall show the speaker-labeled transcript, summary, findings, and summary audio player on the meeting page, and allow authorized download of the transcript file and summary audio.

**Acceptance criteria** — An authorized viewer can read, play, and download the outputs. A user without meeting access receives no content, file, or link. Download links are short-lived and expose no storage path or credential.

### FR-OUT-004 — Approved recap email delivery

**Actor** — Authorized requester and a workspace Owner as approver (DEC-008, 2026-11-28)
**Source** — Original Assignment (§ 2.3, "sending recap summaries") with OnMeeting extension. Supersedes `FR-TSK-003`.
**Priority** — Phase A (mandatory approval behavior)

The system shall send a recap email containing the summary, verified decisions, and verified action items, with links to the meeting outputs, only after a designated human approves the exact content and recipients.

**Acceptance criteria**
- Only a workspace Owner can approve. A Member's approval attempt is denied.
- A pending or rejected recap sends nothing.
- An approved recap is sent once to the approved recipients, even under retries or restarts.
- Editing content or recipients after approval requires a new approval.
- Recipients without meeting access receive no protected content beyond what the approved disclosure policy allows.
- Links require sign-in by default.

## ANA — Analytics and Reporting

### FR-ANA-001 — Meeting and speaker statistics

> **Removed (2026-11-27).** Analytics was removed after mentor review ([ADR-0007](../adr/0007-phase-a-scope-refocus.md)). The text below is kept for traceability.

**Actor** — Authorized meeting reviewer  
**Source** — OnMeeting Extension  
**Priority** — Proposed Medium

The system shall show meeting and speaker participation statistics for authorized recordings.

**Acceptance criteria** — A known fixture produces the expected meeting duration and speaker participation according to the agreed definitions. Speaker label changes propagate to the view, and inaccessible meetings do not contribute.

### FR-ANA-002 — Task progress and overdue work

> **Removed (2026-11-27).** The Tasks module was removed after mentor review ([ADR-0007](../adr/0007-phase-a-scope-refocus.md)). The text below is kept for traceability.

**Actor** — Authorized task or project viewer  
**Source** — OnMeeting Extension  
**Priority** — Proposed Medium

The system shall show progress and overdue tasks from current authorized task-management data.

**Acceptance criteria** — A fixture with completed, open, and overdue tasks produces counts consistent with the agreed status and deadline rules. Updating a task changes subsequent results, while unrelated and private personal tasks do not contribute to team metrics.

### FR-ANA-003 — Permission-aware team reports

> **Removed (2026-11-27).** Analytics was removed after mentor review ([ADR-0007](../adr/0007-phase-a-scope-refocus.md)). The text below is kept for traceability.

**Actor** — Authorized team report requester or recipient  
**Source** — OnMeeting Extension  
**Priority** — Proposed Medium

The system shall generate and deliver team reports within current source, project, and recipient access, including text and voice requests outside meetings.

**Acceptance criteria** — Users with different project scopes receive results limited to their scope. A recipient who loses source access cannot retrieve the affected report content, and cited sources are checked when opened.

## Unresolved Functional Decisions

| Area | Decisions to review |
| --- | --- |
| MVP and integrations | Sequence extensions, validate the Attendee meeting bot integration on each targeted platform, and confirm supported browser environments. Task management was removed and native LiveKit meetings moved to Phase B (ADR-0007). External voice participation is out of scope. |
| Accounts and workspace governance | Define registration verification, account recovery, session expiry and revocation timing, owner multiplicity and recovery, invitation expiry, and delegation rules. |
| Project and external access (project scope removed, guests Phase B, 2026-11-28) | Define project assignment and inheritance, sharing rules, external identity checks, guest expiry, post-meeting access, and how provider access revocations affect active sessions. |
| Capture and privacy | Define notice, consent evidence, withdrawal and late-join behavior, retention and deletion, voice enrollment matching scope, and capture recovery expectations for each source, native track availability, and supported bot lifecycle signals. |
| Media and speech quality | Agree on supported languages, upload limits, test fixture lengths, worker resource budgets, timestamp tolerances, voice sample and matching thresholds, and acceptable recovery and latency targets. |
| Evidence and knowledge lifecycle | Define how transcript and document revisions affect verified findings, citations, indexes, prior answers, and the visibility of deleted or inaccessible sources. |
| Assistant audience and history (shared voice audience: Phase B) | Define how to establish the intended audience, handle private follow-up and audience changes, and retain or withhold history and reports after source access changes. |
| Task and analytics semantics — Removed 2026-11-27 (ADR-0007) | Define task provider freshness criteria, project organization and supported views, task status mapping, the rules for missing deadlines and overdue tasks, time zones, meeting duration and overlapping speaker participation, and how to report an unavailable task source. |
| Approvals | Define sensitive action categories, designated reviewers, approval expiration, who may correct proposals, and when independent approval is required. |
