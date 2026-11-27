# OnMeeting User Flows and Edge Cases

Task 05 · Requirements & Architecture

The flows describe observable behavior for the original assignment, essential foundation, and OnMeeting extensions. A mixed flow preserves the assignment baseline and identifies extension refinements separately. Inclusion describes coverage and carries no MVP commitment for extensions.

The backend applies the Task 02 authorization model at each protected operation. Meeting admission, recording, artifact access, AI disclosure, and external execution require independently applicable grants. A scoped integration or AI service operates within delegated permissions. The flows assume a selected workspace and current authorization whenever a step handles private content. Use existing services and SDKs for commodity capabilities where practical.

Use the [original assignment](original-task.md), [product vision](01-product-vision.md), [user roles](02-user-roles.md), [functional requirements](03-functional-requirements.md), [non-functional requirements](04-non-functional-requirements.md), and [repository instructions](../../AGENTS.md) as the source of scope and constraints.

## User flows

### UF-001

> **Updated (2026-11-28).** Registration creates only the account. The user then creates or is invited to a workspace ([ADR-0010](../adr/0010-simplified-workspaces-and-roles.md)).

**Registration, login, and session management** — Establish an authenticated identity and open its workspace.

- **Primary actor** — Prospective or registered user
- **Secondary actors** — Authentication service
- **Preconditions** — Registration or sign-in is available.
- **Trigger** — User submits registration or sign-in.
- **Main success scenario** — Register once and provision the private workspace → authenticate → start a session → open an authorized workspace → end the session at logout.
- **Alternative flows** — Returning users sign in directly and can switch among authorized workspaces.
- **Failure and recovery** — Invalid credentials establish no session. On expiry, sign in again before resuming protected work.
- **Postconditions** — One identity and personal workspace exist, and protected actions require a valid session.
- **Authorization boundary** — Backend binds the session to the authenticated account. Client-supplied identity cannot override it.
- **Source** — Foundation
- **Functional requirements** — [FR-AUTH-001](03-functional-requirements.md#fr-auth-001--account-registration), [FR-AUTH-002](03-functional-requirements.md#fr-auth-002--login-and-authenticated-identity), [FR-AUTH-003](03-functional-requirements.md#fr-auth-003--session-lifecycle), [FR-WS-001](03-functional-requirements.md#fr-ws-001--personal-workspace)
- **Non-functional requirements** — [NFR-SEC-001](04-non-functional-requirements.md#nfr-sec-001--authenticated-sessions-and-identity)

### UF-002

> **Superseded by UF-003 (2026-11-28, [ADR-0010](../adr/0010-simplified-workspaces-and-roles.md)).** There is no automatic personal workspace. A workspace that only its creator belongs to stays private.

**Private personal workspace** — Keep an individual’s recordings, conversations, and tasks private.

- **Primary actor** — Registered user
- **Secondary actors** — Workspace and task services
- **Preconditions** — A valid session and personal workspace exist.
- **Trigger** — User selects their personal workspace.
- **Main success scenario** — Open the workspace → add a recording or personal task → reopen it from the personal workspace.
- **Alternative flows** — Switch to a team workspace to create a separate team resource.
- **Failure and recovery** — Deny direct access by another account, even a team admin. Reopen the correct workspace after sign-in.
- **Postconditions** — Resources remain scoped to the account holder.
- **Authorization boundary** — No additional human members. Personal tasks never contribute to team reports.
- **Source** — Foundation and extension
- **Functional requirements** — [FR-WS-001](03-functional-requirements.md#fr-ws-001--personal-workspace), [FR-WS-002](03-functional-requirements.md#fr-ws-002--team-workspaces-and-switching), [FR-ACL-001](03-functional-requirements.md#fr-acl-001--user-and-team-resource-isolation), [FR-TSK-001](03-functional-requirements.md#fr-tsk-001--personal-and-team-task-boundaries)
- **Non-functional requirements** — [NFR-SEC-002](04-non-functional-requirements.md#nfr-sec-002--workspace-and-resource-isolation), [NFR-PRIV-002](04-non-functional-requirements.md#nfr-priv-002--voice-profiles-and-private-personal-tasks)

### UF-003

> **Updated (2026-11-28).** This flow now covers creating any workspace. It stays private until the Owner invites someone. Roles are Owner and Member. Delegated Admin, Project Manager scope, and Guest membership no longer apply ([ADR-0010](../adr/0010-simplified-workspaces-and-roles.md)).

**Team creation, invitations, and membership** — Create a team and give invitees scoped access.

- **Primary actor** — Workspace creator or Owner
- **Secondary actors** — Delegated Admin, invitee
- **Preconditions** — Creator is authenticated.
- **Trigger** — User creates a team workspace.
- **Main success scenario** — Create team and establish ownership → send authorized invitation → invitee accepts → switch into team → show permitted resources.
- **Alternative flows** — Delegated Admin manages invitations within authority. A user can retain different roles in multiple teams.
- **Failure and recovery** — Reject expired or revoked invitations. An authorized inviter may issue a new one. Preserve ownership if sole owner attempts to leave.
- **Postconditions** — Membership and role apply only to that team.
- **Authorization boundary** — Project Manager actions remain project-scoped. Guest membership exposes only authorized resources.
- **Source** — Foundation and extension
- **Functional requirements** — [FR-WS-002](03-functional-requirements.md#fr-ws-002--team-workspaces-and-switching), [FR-WS-003](03-functional-requirements.md#fr-ws-003--invitations-and-membership-lifecycle), [FR-WS-004](03-functional-requirements.md#fr-ws-004--proposed-ownership-safeguards), [FR-WS-005](03-functional-requirements.md#fr-ws-005--minimum-team-membership-provisioning), [FR-ACL-002](03-functional-requirements.md#fr-acl-002--workspace-roles-and-per-resource-checks), [FR-ACL-003](03-functional-requirements.md#fr-acl-003--project-manager-scope), [FR-ACL-004](03-functional-requirements.md#fr-acl-004--guest-and-external-participant-access)
- **Non-functional requirements** — [NFR-SEC-002](04-non-functional-requirements.md#nfr-sec-002--workspace-and-resource-isolation), [NFR-SEC-003](04-non-functional-requirements.md#nfr-sec-003--privileged-access-and-revalidation)

### UF-004

> **Deferred to Phase B (2026-11-27).** Native LiveKit meetings come after Phase A is finished and reviewed ([ADR-0007](../adr/0007-phase-a-scope-refocus.md)). Phase A must not block this requirement.

**Native LiveKit meeting** — Host and participate in a native audio/video meeting.

- **Primary actor** — Authorized host
- **Secondary actors** — Moderator, member, external participant
- **Preconditions** — Host may create a meeting and invite participants.
- **Trigger** — Host creates a room.
- **Main success scenario** — Create room → invite → verify admission → join → use permitted microphone, camera, and sharing controls → moderate or leave → close the meeting.
- **Alternative flows** — External participants join through meeting-specific grants. An authorized recorder may start capture after applicable consent, with separate tracks where supported.
- **Failure and recovery** — Denied media permission disables affected controls. Invalid admission denies entry. Closed rooms deny further joins.
- **Postconditions** — Meeting closes and any completed recording enters ingestion.
- **Authorization boundary** — Admission, media publication, moderation, capture, and artifact access are separate permissions.
- **Source** — Extension
- **Functional requirements** — [FR-MTG-001](03-functional-requirements.md#fr-mtg-001--room-creation-and-invitation), [FR-MTG-002](03-functional-requirements.md#fr-mtg-002--participant-media-controls), [FR-MTG-003](03-functional-requirements.md#fr-mtg-003--participant-management-and-lifecycle), [FR-ACL-004](03-functional-requirements.md#fr-acl-004--guest-and-external-participant-access), [FR-CAP-003](03-functional-requirements.md#fr-cap-003--native-meeting-recording), [FR-CAP-006](03-functional-requirements.md#fr-cap-006--consent-and-capture-status)
- **Non-functional requirements** — [NFR-SEC-003](04-non-functional-requirements.md#nfr-sec-003--privileged-access-and-revalidation), [NFR-PRIV-001](04-non-functional-requirements.md#nfr-priv-001--consent-enforcement), [NFR-INT-001](04-non-functional-requirements.md#nfr-int-001--capture-integration-boundaries)

### UF-005

**External meeting capture** — Import an authorized external recording via a meeting bot.

- **Primary actor** — Authorized requester
- **Secondary actors** — External participants and hosts, Attendee meeting bot service (primary provider)
- **Preconditions** — Attendee supports the target platform in a validated configuration, and destination and consent are valid.
- **Trigger** — Requester submits the external meeting for capture.
- **Main success scenario** — Authorize request and consent → persist capture request → create bot with a deduplication key → display confirmed joining, waiting, and recording states → confirm completion with the provider → import the recording into protected storage → unified processing.
- **Alternative flows** — Waiting is shown when reported. Unconfirmed provider states stay unconfirmed.
- **Failure and recovery** — On denial or failure, show actionable status. Retry only with authorization and after resolving ambiguous prior state. A timed-out bot creation is reconciled before any new bot is sent, and a recording-permission denial is shown as actionable.
- **Postconditions** — One authorized recording is imported, or an explicit failure is recorded.
- **Authorization boundary** — Verify webhook authenticity and bind provider events to the original request and workspace. External speech is outside this flow.
- **Source** — Extension
- **Functional requirements** — [FR-CAP-004](03-functional-requirements.md#fr-cap-004--external-meeting-capture), [FR-CAP-006](03-functional-requirements.md#fr-cap-006--consent-and-capture-status), [FR-CAP-007](03-functional-requirements.md#fr-cap-007--unified-ingestion), [FR-ACL-006](03-functional-requirements.md#fr-acl-006--integration-scope)
- **Non-functional requirements** — [NFR-SEC-005](04-non-functional-requirements.md#nfr-sec-005--webhook-authenticity-and-scope), [NFR-INT-001](04-non-functional-requirements.md#nfr-int-001--capture-integration-boundaries), [NFR-TEST-002](04-non-functional-requirements.md#nfr-test-002--real-provider-acceptance-separation)

### UF-006

> **Removed (2026-11-27).** The Chrome extension was removed after mentor review ([ADR-0007](../adr/0007-phase-a-scope-refocus.md)). The text below is kept for traceability.

**Chrome extension capture** — Record approved tab and microphone sources.

- **Primary actor** — Authenticated extension user
- **Secondary actors** — Chrome extension, ingestion service
- **Preconditions** — Capture permissions, consent, and destination are valid.
- **Trigger** — User starts extension recording.
- **Main success scenario** — Select permitted sources and workspace → capture → close or reopen popup without stopping → stop recording → ingest.
- **Alternative flows** — Use tab only, microphone only, or both within the granted permissions.
- **Failure and recovery** — On permission loss or interruption, show state and any unrecoverable gap. Recheck access before resuming or redirecting upload.
- **Postconditions** — Authorized media is associated with the correct workspace.
- **Authorization boundary** — Source grants are limited to selected audio. Destination authorization is checked independently.
- **Source** — Extension
- **Functional requirements** — [FR-CAP-005](03-functional-requirements.md#fr-cap-005--chrome-extension-capture), [FR-CAP-006](03-functional-requirements.md#fr-cap-006--consent-and-capture-status), [FR-CAP-007](03-functional-requirements.md#fr-cap-007--unified-ingestion), [FR-ACL-006](03-functional-requirements.md#fr-acl-006--integration-scope)
- **Non-functional requirements** — [NFR-REL-001](04-non-functional-requirements.md#nfr-rel-001--reload-and-disconnect-recovery), [NFR-PRIV-001](04-non-functional-requirements.md#nfr-priv-001--consent-enforcement), [NFR-INT-001](04-non-functional-requirements.md#nfr-int-001--capture-integration-boundaries)

### UF-007

**Browser microphone and streaming transcript** — Create a browser recording with incremental speech feedback.

- **Primary actor** — Authorized recorder
- **Secondary actors** — Browser, speech service
- **Preconditions** — Microphone permission and applicable consent are present.
- **Trigger** — User selects Start recording.
- **Main success scenario** — Verify permission → capture over WebSocket → display partial text → stop capture → preserve original audio and finalize timestamped transcript.
- **Alternative flows** — After reload or disconnect, reconnect to the same recording and keep recoverable chunks.
- **Failure and recovery** — Missing permission blocks capture. Disclose audio never captured rather than reconstructing it. If transcription fails, keep audio for retry.
- **Postconditions** — A reviewable recording and transcript result or visible processing status exist.
- **Authorization boundary** — Check capture and destination permissions on entry and recovery.
- **Source** — Original assignment
- **Functional requirements** — [FR-CAP-001](03-functional-requirements.md#fr-cap-001--browser-microphone-recording-and-recovery), [FR-CAP-006](03-functional-requirements.md#fr-cap-006--consent-and-capture-status), [FR-STT-001](03-functional-requirements.md#fr-stt-001--streaming-and-finalized-transcripts), [FR-STT-003](03-functional-requirements.md#fr-stt-003--transcription-failure-recovery)
- **Non-functional requirements** — [NFR-REL-001](04-non-functional-requirements.md#nfr-rel-001--reload-and-disconnect-recovery), [NFR-DUR-001](04-non-functional-requirements.md#nfr-dur-001--original-media-integrity), [NFR-PERF-002](04-non-functional-requirements.md#nfr-perf-002--streaming-and-voice-responsiveness)

### UF-008

**Audio and video upload** — Submit a supported recording for background analysis.

- **Primary actor** — Authorized uploader
- **Secondary actors** — Media ingestion service
- **Preconditions** — User may upload to the selected workspace and has a supported file.
- **Trigger** — User chooses a recording file.
- **Main success scenario** — Select MP3, WAV, M4A, OGG, MP4, or WEBM → show transfer progress → accept complete upload → show job status.
- **Alternative flows** — Cancel before submission. For a video, keep original media and extract audio for speech processing.
- **Failure and recovery** — Reject invalid media with an actionable message. An interrupted transfer can be retried without duplicate processing jobs.
- **Postconditions** — One accepted upload enters processing, or no processing job is created.
- **Authorization boundary** — Authenticate the upload and verify destination access. Media access remains separately authorized.
- **Source** — Original assignment with extension refinements
- **Functional requirements** — [FR-CAP-002](03-functional-requirements.md#fr-cap-002--recording-upload), [FR-MED-001](03-functional-requirements.md#fr-med-001--media-validation-and-audio-preparation), [FR-MED-003](03-functional-requirements.md#fr-med-003--asynchronous-jobs-and-failure-reporting), [FR-MTG-004](03-functional-requirements.md#fr-mtg-004--meeting-history-and-details)
- **Non-functional requirements** — [NFR-PERF-003](04-non-functional-requirements.md#nfr-perf-003--background-processing-responsiveness), [NFR-PERF-004](04-non-functional-requirements.md#nfr-perf-004--bounded-upload-and-large-file-processing), [NFR-DUR-001](04-non-functional-requirements.md#nfr-dur-001--original-media-integrity)

### UF-009

**Background media processing** — Produce a synchronized transcript from accepted media.

- **Primary actor** — Authorized recording reviewer
- **Secondary actors** — Processing worker, speech provider
- **Preconditions** — Media is accepted and associated with an authorized recording.
- **Trigger** — An ingestion job becomes eligible.
- **Main success scenario** — Show job status → validate and normalize → segment long media → transcribe and diarize → reconstruct global timestamps → publish reviewable output.
- **Alternative flows** — Reprocess after a speaker or supported processing update without duplicating effective outputs.
- **Failure and recovery** — On crash or provider failure, retain original media and recover or retry within approved limits. Show failure if alignment or processing cannot be completed.
- **Postconditions** — A usable transcript is available, or a recoverable or terminal failure is visible.
- **Authorization boundary** — Jobs stay scoped to their source workspace and access is checked before delivery.
- **Source** — Original assignment
- **Functional requirements** — [FR-MED-001](03-functional-requirements.md#fr-med-001--media-validation-and-audio-preparation), [FR-MED-002](03-functional-requirements.md#fr-med-002--long-recording-segmentation-and-alignment), [FR-MED-003](03-functional-requirements.md#fr-med-003--asynchronous-jobs-and-failure-reporting), [FR-MED-004](03-functional-requirements.md#fr-med-004--retry-and-idempotent-reprocessing), [FR-STT-002](03-functional-requirements.md#fr-stt-002--timestamped-batch-transcription), [FR-STT-003](03-functional-requirements.md#fr-stt-003--transcription-failure-recovery), [FR-SPK-001](03-functional-requirements.md#fr-spk-001--diarization-and-unknown-speakers)
- **Non-functional requirements** — [NFR-SCALE-002](04-non-functional-requirements.md#nfr-scale-002--worker-concurrency-and-backpressure), [NFR-REL-002](04-non-functional-requirements.md#nfr-rel-002--bounded-retries-and-timeouts), [NFR-DUR-002](04-non-functional-requirements.md#nfr-dur-002--durable-job-and-approval-state), [NFR-AIQ-004](04-non-functional-requirements.md#nfr-aiq-004--global-timestamp-alignment), [NFR-CONS-001](04-non-functional-requirements.md#nfr-cons-001--idempotent-media-and-transcript-processing)

### UF-010

**Optional voice enrollment and matching** — Identify opted-in speakers while protecting voice profiles.

- **Primary actor** — Enrolling user
- **Secondary actors** — Authorized matching service, transcript reviewer
- **Preconditions** — User controls own enrollment.
- **Trigger** — User submits a voice sample.
- **Main success scenario** — Check sample quality → activate approved enrollment → compare authorized speaker clusters → label sufficient matches.
- **Alternative flows** — Skip enrollment or keep uncertain and unmatched speakers generic.
- **Failure and recovery** — Reject insufficient or clipped samples with guidance. Withdrawal disables future matching under the applicable policy.
- **Postconditions** — Accepted enrollment is available only within its permitted scope. Unknown speakers remain editable.
- **Authorization boundary** — Workspace roles confer no access to another person's samples or derived voice profile.
- **Source** — Original assignment
- **Functional requirements** — [FR-SPK-001](03-functional-requirements.md#fr-spk-001--diarization-and-unknown-speakers), [FR-SPK-002](03-functional-requirements.md#fr-spk-002--voice-enrollment-and-matching), [FR-SPK-003](03-functional-requirements.md#fr-spk-003--speaker-rename-and-merge)
- **Non-functional requirements** — [NFR-PRIV-002](04-non-functional-requirements.md#nfr-priv-002--voice-profiles-and-private-personal-tasks), [NFR-AIQ-002](04-non-functional-requirements.md#nfr-aiq-002--speech-and-diarization-measurement), [NFR-AIQ-003](04-non-functional-requirements.md#nfr-aiq-003--speaker-matching-and-unknown-rejection)

### UF-011

**Meeting review and transcript editing** — Review and correct a timestamped meeting record.

- **Primary actor** — Authorized reviewer or editor
- **Secondary actors** — Media player, indexing and verification services
- **Preconditions** — Meeting entries and granted artifacts exist.
- **Trigger** — User opens authorized meeting history and selects a meeting.
- **Main success scenario** — View details, processing status, and permitted meeting and participation statistics when available → open synchronized waveform and transcript → select a sentence to seek → correct text or rename or merge speakers when authorized.
- **Alternative flows** — A read-only reviewer can navigate permitted playback. A processing entry displays status before artifacts are available.
- **Failure and recovery** — Reject unauthorized edits. Mark affected findings stale or reverify them, update citations and search metadata, and preserve approved or dispatched tasks.
- **Postconditions** — The corrected record is available with downstream status visible.
- **Authorization boundary** — Check permissions separately for meeting metadata, media, transcript edits, citations, and findings.
- **Source** — Original assignment with extension refinements
- **Functional requirements** — [FR-MTG-004](03-functional-requirements.md#fr-mtg-004--meeting-history-and-details), [FR-ANA-001](03-functional-requirements.md#fr-ana-001--meeting-and-speaker-statistics), [FR-TRN-001](03-functional-requirements.md#fr-trn-001--synchronized-waveform-and-playback), [FR-TRN-002](03-functional-requirements.md#fr-trn-002--transcript-correction), [FR-TRN-003](03-functional-requirements.md#fr-trn-003--transcript-revision-and-downstream-consistency), [FR-SPK-003](03-functional-requirements.md#fr-spk-003--speaker-rename-and-merge)
- **Non-functional requirements** — [NFR-SEC-004](04-non-functional-requirements.md#nfr-sec-004--media-and-credential-protection), [NFR-AIQ-004](04-non-functional-requirements.md#nfr-aiq-004--global-timestamp-alignment), [NFR-CONS-002](04-non-functional-requirements.md#nfr-cons-002--revision-and-freshness-consistency), [NFR-UX-002](04-non-functional-requirements.md#nfr-ux-002--accessible-and-responsive-workspace-controls)

### UF-012

**Meeting intelligence and evidence** — Turn a transcript into inspectable findings and verify commitments.

- **Primary actor** — Authorized meeting reviewer
- **Secondary actors** — Extraction and verification workflow
- **Preconditions** — An authorized timestamped transcript is available.
- **Trigger** — Processing reaches intelligence extraction or the user requests reprocessing.
- **Main success scenario** — Extract summary, decisions, disagreements, risks, questions, and action items → locate supporting quote and speaker → verify semantic support → confirm only supported findings.
- **Alternative flows** — Tentative ownership, deadlines, and proposals remain tentative. Unsupported findings remain unverified.
- **Failure and recovery** — Missing, fabricated, or semantically inadequate quotes block confirmation. Retry a transient failure without duplicate findings.
- **Postconditions** — Findings and evidence status are visible, and no external action has run.
- **Authorization boundary** — Retrieve only authorized transcript evidence and separately authorize downstream actions.
- **Source** — Original assignment with deadline extension
- **Functional requirements** — [FR-INT-001](03-functional-requirements.md#fr-int-001--structured-meeting-findings), [FR-INT-002](03-functional-requirements.md#fr-int-002--verify-evidence-before-confirmation), [FR-INT-003](03-functional-requirements.md#fr-int-003--deadline-extraction), [FR-MED-004](03-functional-requirements.md#fr-med-004--retry-and-idempotent-reprocessing)
- **Non-functional requirements** — [NFR-AIQ-005](04-non-functional-requirements.md#nfr-aiq-005--extraction-precision-and-recall), [NFR-AIQ-006](04-non-functional-requirements.md#nfr-aiq-006--quote-and-semantic-evidence-verification), [NFR-CONS-001](04-non-functional-requirements.md#nfr-cons-001--idempotent-media-and-transcript-processing)

### UF-013

**Human approval and action dispatch** — Authorize a specific recap email or other external action. (Updated 2026-11-27: task dispatch is superseded by the approved recap email, `FR-OUT-004`.)

- **Primary actor** — Designated human approver
- **Secondary actors** — Authorized requester, execution service, email provider
- **Preconditions** — A proposal and its evidence are available to the approver.
- **Trigger** — Requester submits an action for review.
- **Main success scenario** — Review evidence, exact action, target, and recipients → approve → persist decision → revalidate permissions → execute once → link outcome.
- **Alternative flows** — Reject, or correct where permitted and review the revised proposal.
- **Failure and recovery** — Restore pending state after restart. Block stale or revoked approval. Reconcile ambiguous external outcomes before a safe retry.
- **Postconditions** — Approval decision and execution outcome are traceable. Pending or rejected actions have no external effect.
- **Authorization boundary** — An authorized human approves the exact action. Backend checks requester and approver again at execution.
- **Source** — Original assignment with extension safeguards
- **Functional requirements** — [FR-OUT-004](03-functional-requirements.md#fr-out-004--approved-recap-email-delivery) (supersedes [FR-TSK-003](03-functional-requirements.md#fr-tsk-003--approved-action-item-dispatch)), [FR-APR-001](03-functional-requirements.md#fr-apr-001--review-and-disposition), [FR-APR-002](03-functional-requirements.md#fr-apr-002--durable-approval-state), [FR-APR-003](03-functional-requirements.md#fr-apr-003--corrections-authorization-and-duplicate-execution-prevention)
- **Non-functional requirements** — [NFR-DUR-002](04-non-functional-requirements.md#nfr-dur-002--durable-job-and-approval-state), [NFR-SEC-003](04-non-functional-requirements.md#nfr-sec-003--privileged-access-and-revalidation), [NFR-CONS-003](04-non-functional-requirements.md#nfr-cons-003--approval-and-external-execution-consistency)

### UF-014

> **Removed (2026-11-27).** The Tasks module was removed after mentor review ([ADR-0007](../adr/0007-phase-a-scope-refocus.md)). The text below is kept for traceability.

**Personal and team task management** — Organize and update tasks in their correct workspace and project.

- **Primary actor** — Account holder or permitted contributor
- **Secondary actors** — Project Manager, task integration
- **Preconditions** — User has an authorized workspace and action scope.
- **Trigger** — User opens tasks or converts an approved action item.
- **Main success scenario** — Choose personal or team scope → create or update permitted task → set assignee, status, priority, or deadline → comment and inspect activity → filter tasks in a supported view.
- **Alternative flows** — Authorized managers create projects. Permitted users may archive or delete tasks. Approved action items can become linked tasks.
- **Failure and recovery** — Deny unauthorized edits. If provider data is unavailable or stale, label the limitation and retry through an authorized read.
- **Postconditions** — Tasks and activity are visible to permitted users only.
- **Authorization boundary** — Team role, project assignment, and resource operation are checked independently. Personal tasks remain private.
- **Source** — Extension
- **Functional requirements** — [FR-TSK-001](03-functional-requirements.md#fr-tsk-001--personal-and-team-task-boundaries), [FR-TSK-002](03-functional-requirements.md#fr-tsk-002--task-details-and-collaboration), [FR-TSK-004](03-functional-requirements.md#fr-tsk-004--task-integration-and-conversion), [FR-TSK-005](03-functional-requirements.md#fr-tsk-005--project-organization-and-task-views), [FR-TSK-006](03-functional-requirements.md#fr-tsk-006--unavailable-or-stale-task-data), [FR-ACL-003](03-functional-requirements.md#fr-acl-003--project-manager-scope)
- **Non-functional requirements** — [NFR-PRIV-002](04-non-functional-requirements.md#nfr-priv-002--voice-profiles-and-private-personal-tasks), [NFR-CONS-002](04-non-functional-requirements.md#nfr-cons-002--revision-and-freshness-consistency), [NFR-INT-002](04-non-functional-requirements.md#nfr-int-002--task-and-ai-provider-boundaries)

### UF-015

**Document ingestion** — Make authorized project documents searchable with source references.

- **Primary actor** — Authorized document contributor
- **Secondary actors** — Ingestion and indexing services
- **Preconditions** — Project scope permits document upload.
- **Trigger** — User uploads a supported project document.
- **Main success scenario** — Accept PDF, DOCX, TXT, or Markdown → store source → show ingestion status → index content → expose authorized passage links.
- **Alternative flows** — An authorized manager can reprocess or delete a source.
- **Failure and recovery** — Report invalid content or ingestion failures. Retry after correction. Deleted or revoked sources are excluded from retrieval despite stale index entries.
- **Postconditions** — The source is searchable for authorized users, or its failure is shown.
- **Authorization boundary** — Authorize destination, indexing access, and citation opening separately.
- **Source** — Original assignment with source-management extensions
- **Functional requirements** — [FR-DOC-001](03-functional-requirements.md#fr-doc-001--document-upload-and-indexing), [FR-DOC-002](03-functional-requirements.md#fr-doc-002--document-ingestion-status-and-source-management), [FR-RAG-003](03-functional-requirements.md#fr-rag-003--authorization-aware-retrieval), [FR-RAG-004](03-functional-requirements.md#fr-rag-004--clickable-citations)
- **Non-functional requirements** — [NFR-SEC-002](04-non-functional-requirements.md#nfr-sec-002--workspace-and-resource-isolation), [NFR-PRIV-004](04-non-functional-requirements.md#nfr-priv-004--retention-and-deletion-enforcement)

### UF-016

**Cross-meeting and document text Q&A** — Answer an authorized text question with citations.

- **Primary actor** — Authorized assistant user
- **Secondary actors** — Retrieval service, scoped AI assistant
- **Preconditions** — An authenticated user selects an authorized meeting or workspace context.
- **Trigger** — User asks a text question outside or inside a meeting context.
- **Main success scenario** — Authorize retrieval → run hybrid search with filters and reranking → evaluate evidence → return cited answer → open authorized clip or passage.
- **Alternative flows** — When evidence is insufficient or conflicting, state uncertainty and cite accessible sources where useful.
- **Failure and recovery** — Exclude deleted or inaccessible sources. On a provider failure, disclose the affected capability and return only supportable results.
- **Postconditions** — User receives a grounded answer, qualified answer, or actionable failure.
- **Authorization boundary** — Check sources before retrieval and model disclosure and when citations are opened.
- **Source** — Original assignment
- **Functional requirements** — [FR-RAG-001](03-functional-requirements.md#fr-rag-001--hybrid-retrieval-and-reranking), [FR-RAG-002](03-functional-requirements.md#fr-rag-002--metadata-filtering), [FR-RAG-003](03-functional-requirements.md#fr-rag-003--authorization-aware-retrieval), [FR-RAG-004](03-functional-requirements.md#fr-rag-004--clickable-citations), [FR-AST-001](03-functional-requirements.md#fr-ast-001--cross-meeting-text-and-live-voice-qa), [FR-AST-003](03-functional-requirements.md#fr-ast-003--meeting-and-workspace-query-scope), [FR-AST-006](03-functional-requirements.md#fr-ast-006--evidence-grounding-and-uncertainty)
- **Non-functional requirements** — [NFR-SEC-006](04-non-functional-requirements.md#nfr-sec-006--ai-tool-authorization-and-injection-resistance), [NFR-AIQ-007](04-non-functional-requirements.md#nfr-aiq-007--retrieval-quality-with-and-without-reranking), [NFR-AIQ-008](04-non-functional-requirements.md#nfr-aiq-008--answer-grounding-citations-and-uncertainty)

### UF-017

> **Deferred (2026-11-27).** Live voice Q&A is deferred to a later phase ([ADR-0007](../adr/0007-phase-a-scope-refocus.md)). This is a deviation from original-task §2.4 and §8.6, and written mentor approval is pending (DEC-016).

**Standalone live voice assistant** — Ask spoken questions outside an active meeting and interrupt playback.

- **Primary actor** — Authorized assistant user
- **Secondary actors** — Scoped AI assistant, speech and retrieval services
- **Preconditions** — Valid session, microphone access, and authorized context.
- **Trigger** — User starts standalone voice mode.
- **Main success scenario** — Capture speech over WebSocket → authorize and retrieve evidence → generate cited answer → synthesize playback → handle interruption and next turn.
- **Alternative flows** — Use text instead. Silence or incomplete speech can end without an answer or prompt for clarification.
- **Failure and recovery** — On connection loss, stop affected playback, show disconnected state, and reauthorize before the next protected turn.
- **Postconditions** — Spoken response and authorized citations are available, or a recoverable status is shown.
- **Authorization boundary** — Use current source permissions and private conversation access rules.
- **Source** — Original assignment with private history extension
- **Functional requirements** — [FR-AST-001](03-functional-requirements.md#fr-ast-001--cross-meeting-text-and-live-voice-qa), [FR-AST-002](03-functional-requirements.md#fr-ast-002--voice-interruption), [FR-AST-005](03-functional-requirements.md#fr-ast-005--private-conversation-history), [FR-AST-006](03-functional-requirements.md#fr-ast-006--evidence-grounding-and-uncertainty), [FR-RAG-004](03-functional-requirements.md#fr-rag-004--clickable-citations)
- **Non-functional requirements** — [NFR-PERF-002](04-non-functional-requirements.md#nfr-perf-002--streaming-and-voice-responsiveness), [NFR-AIQ-009](04-non-functional-requirements.md#nfr-aiq-009--voice-latency-evaluation), [NFR-UX-002](04-non-functional-requirements.md#nfr-ux-002--accessible-and-responsive-workspace-controls)

### UF-018

> **Removed (2026-11-27).** AI representation of absent members was removed after mentor review ([ADR-0007](../adr/0007-phase-a-scope-refocus.md)). The text below is kept for traceability.

**AI Team Representative in a native meeting** — Answer questions aloud without exposing restricted information or impersonating teammates.

- **Primary actor** — Authorized meeting participant
- **Secondary actors** — Intended listeners, scoped AI service principal
- **Preconditions** — Assistant may join the native meeting and intended listeners can be evaluated.
- **Trigger** — Participant asks the assistant a spoken question.
- **Main success scenario** — Establish audience → intersect requester and listener permissions → retrieve permitted task, meeting, or document evidence → recheck audience → speak with attribution.
- **Alternative flows** — Report limited evidence or withhold restricted facts. Approved private follow-up may use its own authorized audience.
- **Failure and recovery** — If listener access cannot be verified or changes during playback, withhold or stop and reassess. The assistant makes no commitments for a teammate.
- **Postconditions** — Shared answer reaches only an authorized audience, or speech is withheld.
- **Authorization boundary** — No human membership or admin privileges for the assistant. Source, audience, delegated user rights, and approval policies all apply.
- **Source** — Extension
- **Functional requirements** — [FR-REP-001](03-functional-requirements.md#fr-rep-001--native-meeting-voice-participation), [FR-REP-002](03-functional-requirements.md#fr-rep-002--evidence-based-absent-teammate-reporting), [FR-REP-003](03-functional-requirements.md#fr-rep-003--shared-voice-audience-authorization), [FR-AST-004](03-functional-requirements.md#fr-ast-004--current-task-queries-and-backend-tool-authorization)
- **Non-functional requirements** — [NFR-SEC-006](04-non-functional-requirements.md#nfr-sec-006--ai-tool-authorization-and-injection-resistance), [NFR-PRIV-005](04-non-functional-requirements.md#nfr-priv-005--shared-voice-audience-privacy), [NFR-AIQ-010](04-non-functional-requirements.md#nfr-aiq-010--task-report-freshness)

### UF-019

> **Removed (2026-11-27).** The Tasks module was removed after mentor review ([ADR-0007](../adr/0007-phase-a-scope-refocus.md)). The text below is kept for traceability.

**Standalone current task reporting** — Provide permission-aware text or voice progress reports without requiring a meeting.

- **Primary actor** — Authorized task viewer
- **Secondary actors** — Task integration, scoped AI assistant, authorized recipient
- **Preconditions** — User has access to applicable team or project task data.
- **Trigger** — User requests a report from standalone text or voice mode.
- **Main success scenario** — Authorize scope → read current task-system data → filter private tasks → summarize progress and overdue work → cite current records → deliver to authorized audience.
- **Alternative flows** — Compare an earlier meeting statement with current task status using clear timestamps and attribution.
- **Failure and recovery** — On stale or unavailable data, disclose the limitation or omit it. Insufficient evidence about absent teammates yields uncertainty.
- **Postconditions** — A time-qualified report is delivered only to its authorized audience.
- **Authorization boundary** — Check tool, task, report, and recipient access. Private personal tasks contribute nothing to team reports.
- **Source** — Extension
- **Functional requirements** — [FR-TSK-006](03-functional-requirements.md#fr-tsk-006--unavailable-or-stale-task-data), [FR-AST-004](03-functional-requirements.md#fr-ast-004--current-task-queries-and-backend-tool-authorization), [FR-REP-002](03-functional-requirements.md#fr-rep-002--evidence-based-absent-teammate-reporting), [FR-ANA-002](03-functional-requirements.md#fr-ana-002--task-progress-and-overdue-work), [FR-ANA-003](03-functional-requirements.md#fr-ana-003--permission-aware-team-reports)
- **Non-functional requirements** — [NFR-PRIV-002](04-non-functional-requirements.md#nfr-priv-002--voice-profiles-and-private-personal-tasks), [NFR-AIQ-010](04-non-functional-requirements.md#nfr-aiq-010--task-report-freshness), [NFR-CONS-002](04-non-functional-requirements.md#nfr-cons-002--revision-and-freshness-consistency)

### UF-020

> **Updated (2026-11-28).** The administrator is the workspace Owner. Guest and meeting grants are Phase B ([ADR-0010](../adr/0010-simplified-workspaces-and-roles.md)).

**Revocation, role change, and expiry** — Stop protected access when its authorization changes.

- **Primary actor** — Authorized administrator or grant owner
- **Secondary actors** — Affected user, execution and delivery services
- **Preconditions** — An active membership, role, or grant exists.
- **Trigger** — Admin changes or revokes access, or a grant expires.
- **Main success scenario** — Apply change → revalidate affected requests, sessions, playback, reports, jobs, and pending execution at applicable decision points → deny invalidated actions.
- **Alternative flows** — Remaining lawful grants are evaluated independently. A new invitation requires fresh authorization.
- **Failure and recovery** — If current authorization cannot be established, deny protected access. Reject last-owner departure without transfer under the proposed governance rule.
- **Postconditions** — Expired and revoked rights no longer authorize access or execution.
- **Authorization boundary** — Rules apply to human members, meeting grants, integrations, and scoped AI operations.
- **Source** — Foundation and extension
- **Functional requirements** — [FR-ACL-002](03-functional-requirements.md#fr-acl-002--workspace-roles-and-per-resource-checks), [FR-ACL-004](03-functional-requirements.md#fr-acl-004--guest-and-external-participant-access), [FR-ACL-005](03-functional-requirements.md#fr-acl-005--permission-revalidation), [FR-WS-003](03-functional-requirements.md#fr-ws-003--invitations-and-membership-lifecycle), [FR-WS-004](03-functional-requirements.md#fr-ws-004--proposed-ownership-safeguards), [FR-APR-003](03-functional-requirements.md#fr-apr-003--corrections-authorization-and-duplicate-execution-prevention)
- **Non-functional requirements** — [NFR-SEC-002](04-non-functional-requirements.md#nfr-sec-002--workspace-and-resource-isolation), [NFR-SEC-003](04-non-functional-requirements.md#nfr-sec-003--privileged-access-and-revalidation), [NFR-PRIV-005](04-non-functional-requirements.md#nfr-priv-005--shared-voice-audience-privacy)

### UF-021

**Meeting outputs and delivery** — Receive the transcript file, summary, and summary audio, and send an approved recap email. Added on 2026-11-27.

- **Primary actor** — Authorized meeting reviewer
- **Secondary actors** — Designated approver, email provider, TTS provider
- **Preconditions** — The meeting has a processed transcript revision and an active finding set.
- **Trigger** — Processing completes, or a reviewer requests a recap email.
- **Main success scenario** — Open the meeting page → read the speaker-labeled transcript and summary → play the summary audio → download the JSON transcript or MP3 → propose a recap email → approver checks content and recipients → email is sent once.
- **Alternative flows** — Download only, without email. The approver edits the recipients, which creates a new version that needs approval.
- **Failure and recovery** — A TTS failure shows a retry and keeps the text summary available. An email provider failure or timeout is reconciled before a safe retry.
- **Postconditions** — Outputs are available to authorized viewers. Every sent email is traceable to an approval.
- **Authorization boundary** — Meeting access for viewing and download. Approval and disclosure policy for email.
- **Source** — Original assignment (approval and recap) with extension
- **Functional requirements** — [FR-OUT-001](03-functional-requirements.md#fr-out-001--transcript-file), [FR-OUT-002](03-functional-requirements.md#fr-out-002--summary-audio-file), [FR-OUT-003](03-functional-requirements.md#fr-out-003--in-platform-output-access), [FR-OUT-004](03-functional-requirements.md#fr-out-004--approved-recap-email-delivery), [FR-APR-001](03-functional-requirements.md#fr-apr-001--review-and-disposition)
- **Non-functional requirements** — [NFR-PRIV-006](04-non-functional-requirements.md#nfr-priv-006--recap-email-disclosure-boundaries), [NFR-AIQ-011](04-non-functional-requirements.md#nfr-aiq-011--summary-audio-fidelity), [NFR-CONS-003](04-non-functional-requirements.md#nfr-cons-003--approval-and-external-execution-consistency)

## Edge cases

### Authentication and authorization

#### EC-AUTH-001

**Condition** — Invalid or expired session

- **Expected behavior** — Reject protected operations and end access under the invalid session.
- **User feedback** — Show sign-in required.
- **Recovery** — Authenticate again before resuming.
- **Data integrity and security** — Do not accept client identity overrides.
- **Related flows** — [UF-001](#uf-001), [UF-020](#uf-020)
- **Related requirements** — [FR-AUTH-003](03-functional-requirements.md#fr-auth-003--session-lifecycle), [NFR-SEC-001](04-non-functional-requirements.md#nfr-sec-001--authenticated-sessions-and-identity)
- **Proposed verification** — Expire a session during a protected request.

#### EC-AUTH-002

**Condition** — Unauthorized resource identifier

- **Expected behavior** — Deny the requested operation.
- **User feedback** — Show a generic inaccessible result.
- **Recovery** — Open an authorized resource or request access.
- **Data integrity and security** — Do not reveal protected metadata.
- **Related flows** — [UF-002](#uf-002), [UF-011](#uf-011)
- **Related requirements** — [FR-ACL-001](03-functional-requirements.md#fr-acl-001--user-and-team-resource-isolation), [NFR-SEC-002](04-non-functional-requirements.md#nfr-sec-002--workspace-and-resource-isolation)
- **Proposed verification** — Substitute an inaccessible recording ID.

#### EC-AUTH-003

**Condition** — Cross-workspace access attempt

- **Expected behavior** — Constrain direct access, search, and reports to authorized scope.
- **User feedback** — Show only accessible results.
- **Recovery** — Switch to a workspace the user can access.
- **Data integrity and security** — Prevent disclosure via derived results, caches, and AI payloads.
- **Related flows** — [UF-002](#uf-002), [UF-016](#uf-016), [UF-019](#uf-019)
- **Related requirements** — [FR-ACL-001](03-functional-requirements.md#fr-acl-001--user-and-team-resource-isolation), [FR-RAG-003](03-functional-requirements.md#fr-rag-003--authorization-aware-retrieval), [NFR-SEC-002](04-non-functional-requirements.md#nfr-sec-002--workspace-and-resource-isolation)
- **Proposed verification** — Query for distinctive content seeded in a different tenant.

#### EC-AUTH-004

**Condition** — Membership revoked during active work

- **Expected behavior** — Revalidate affected access, pending jobs, and execution at the applicable decision point.
- **User feedback** — Show lost access or operation blocked.
- **Recovery** — Continue only under a separate valid grant or newly authorized access.
- **Data integrity and security** — Revoked rights cannot release media or side effects.
- **Related flows** — [UF-013](#uf-013), [UF-020](#uf-020)
- **Related requirements** — [FR-ACL-005](03-functional-requirements.md#fr-acl-005--permission-revalidation), [NFR-SEC-003](04-non-functional-requirements.md#nfr-sec-003--privileged-access-and-revalidation)
- **Proposed verification** — Revoke membership during playback and while execution is queued.

#### EC-AUTH-005

> **Deferred to Phase B (2026-11-28, [ADR-0010](../adr/0010-simplified-workspaces-and-roles.md)).** Guest and external meeting grants return with native LiveKit meetings.

**Condition** — Guest or external grant expires

- **Expected behavior** — Reject new joins and end active access covered by the expired grant.
- **User feedback** — Show invitation expired or access ended.
- **Recovery** — An authorized inviter may issue a fresh grant.
- **Data integrity and security** — Check artifact access separately from admission.
- **Related flows** — [UF-004](#uf-004), [UF-020](#uf-020)
- **Related requirements** — [FR-ACL-004](03-functional-requirements.md#fr-acl-004--guest-and-external-participant-access), [FR-ACL-005](03-functional-requirements.md#fr-acl-005--permission-revalidation), [NFR-SEC-003](04-non-functional-requirements.md#nfr-sec-003--privileged-access-and-revalidation)
- **Proposed verification** — Expire both a Guest resource grant and an external meeting grant.

#### EC-AUTH-006

**Condition** — Removal of the last owner

- **Expected behavior** — Reject departure or removal under the proposed governance rule.
- **User feedback** — Explain that ownership transfer is required.
- **Recovery** — Complete an authorized transfer before departure.
- **Data integrity and security** — Keep at least one owner.
- **Related flows** — [UF-003](#uf-003), [UF-020](#uf-020)
- **Related requirements** — [FR-WS-004](03-functional-requirements.md#fr-ws-004--proposed-ownership-safeguards), [NFR-SEC-003](04-non-functional-requirements.md#nfr-sec-003--privileged-access-and-revalidation)
- **Proposed verification** — Attempt to remove the sole owner.

### Meetings and recording

#### EC-REC-001

**Condition** — Microphone or camera permission denied

- **Expected behavior** — Block the affected input or publication.
- **User feedback** — Identify the denied permission and available controls.
- **Recovery** — Grant permission and retry, or participate with allowed media.
- **Data integrity and security** — Never capture a denied source.
- **Related flows** — [UF-004](#uf-004), [UF-006](#uf-006), [UF-007](#uf-007)
- **Related requirements** — [FR-MTG-002](03-functional-requirements.md#fr-mtg-002--participant-media-controls), [FR-CAP-001](03-functional-requirements.md#fr-cap-001--browser-microphone-recording-and-recovery), [NFR-UX-001](04-non-functional-requirements.md#nfr-ux-001--recording-and-failure-feedback)
- **Proposed verification** — Deny browser mic and camera access separately.

#### EC-REC-002

**Condition** — Network disconnection and browser reload

- **Expected behavior** — Reconnect to the same recording when permitted and restore recoverable chunks.
- **User feedback** — Show interruption and recovery status.
- **Recovery** — Resume after reauthorization or finalize retained media.
- **Data integrity and security** — Preserve order and original captured audio.
- **Related flows** — [UF-007](#uf-007)
- **Related requirements** — [FR-CAP-001](03-functional-requirements.md#fr-cap-001--browser-microphone-recording-and-recovery), [NFR-REL-001](04-non-functional-requirements.md#nfr-rel-001--reload-and-disconnect-recovery)
- **Proposed verification** — Disconnect during capture, reload, and compare recorded audio.

#### EC-REC-003

**Condition** — Duplicate audio chunks after interruption

- **Expected behavior** — Accept only one effective copy while continuing the authorized recording.
- **User feedback** — Show recovery progress without inflating recorded duration.
- **Recovery** — Retry against the same recording.
- **Data integrity and security** — Preserve ordering and prevent duplicate audio.
- **Related flows** — [UF-007](#uf-007), [UF-009](#uf-009)
- **Related requirements** — [FR-CAP-001](03-functional-requirements.md#fr-cap-001--browser-microphone-recording-and-recovery), [FR-MED-004](03-functional-requirements.md#fr-med-004--retry-and-idempotent-reprocessing), [NFR-CONS-001](04-non-functional-requirements.md#nfr-cons-001--idempotent-media-and-transcript-processing)
- **Proposed verification** — Replay the same chunks on reconnect.

#### EC-REC-004

**Condition** — Unrecoverable capture gap

- **Expected behavior** — Disclose the gap and preserve recoverable material.
- **User feedback** — Mark the known location or extent.
- **Recovery** — Resume future capture where possible.
- **Data integrity and security** — Audio never captured is never reconstructed or represented as present.
- **Related flows** — [UF-006](#uf-006), [UF-007](#uf-007)
- **Related requirements** — [FR-CAP-006](03-functional-requirements.md#fr-cap-006--consent-and-capture-status), [NFR-REL-001](04-non-functional-requirements.md#nfr-rel-001--reload-and-disconnect-recovery)
- **Proposed verification** — Disable the recording source during an interval.

#### EC-REC-005

**Condition** — Participant joins or leaves during recording

- **Expected behavior** — Update participant state and apply the approved late-join consent rule.
- **User feedback** — Keep recording state visible to affected participants per policy.
- **Recovery** — Continue, pause, or stop as policy requires.
- **Data integrity and security** — Retain correct participant attribution where supported.
- **Related flows** — [UF-004](#uf-004)
- **Related requirements** — [FR-MTG-003](03-functional-requirements.md#fr-mtg-003--participant-management-and-lifecycle), [FR-CAP-003](03-functional-requirements.md#fr-cap-003--native-meeting-recording), [FR-CAP-006](03-functional-requirements.md#fr-cap-006--consent-and-capture-status), [NFR-PRIV-001](04-non-functional-requirements.md#nfr-priv-001--consent-enforcement)
- **Proposed verification** — Join and leave during a controlled recording with consent fixtures.

#### EC-REC-006

**Condition** — Recording consent withdrawn

- **Expected behavior** — Apply the approved withdrawal response.
- **User feedback** — Show the resulting recording state.
- **Recovery** — Resume only if policy and fresh authorization permit it.
- **Data integrity and security** — Do not capture beyond allowed scope. Retention of earlier segments depends on policy.
- **Related flows** — [UF-004](#uf-004), [UF-005](#uf-005), [UF-006](#uf-006), [UF-007](#uf-007)
- **Related requirements** — [FR-CAP-006](03-functional-requirements.md#fr-cap-006--consent-and-capture-status), [NFR-PRIV-001](04-non-functional-requirements.md#nfr-priv-001--consent-enforcement)
- **Proposed verification** — Withdraw consent mid-capture in each applicable source fixture.

#### EC-REC-007

> **Removed (2026-11-27).** The Chrome extension was removed after mentor review ([ADR-0007](../adr/0007-phase-a-scope-refocus.md)). The text below is kept for traceability.

**Condition** — Extension popup closes

- **Expected behavior** — Keep authorized recording running.
- **User feedback** — Show current state when reopened.
- **Recovery** — Reopen the popup and stop or inspect recording.
- **Data integrity and security** — Capture remains limited to granted sources and workspace.
- **Related flows** — [UF-006](#uf-006)
- **Related requirements** — [FR-CAP-005](03-functional-requirements.md#fr-cap-005--chrome-extension-capture), [NFR-INT-001](04-non-functional-requirements.md#nfr-int-001--capture-integration-boundaries)
- **Proposed verification** — Close and reopen popup while recording both sources.

#### EC-REC-008

**Condition** — External bot admission delayed or denied

- **Expected behavior** — Reflect waiting or failure when provider confirms it.
- **User feedback** — Show confirmed state and an actionable failure reason where available.
- **Recovery** — Resolve admission or retry within the approved provider behavior.
- **Data integrity and security** — Never infer admission or recording from an unconfirmed signal.
- **Related flows** — [UF-005](#uf-005)
- **Related requirements** — [FR-CAP-004](03-functional-requirements.md#fr-cap-004--external-meeting-capture), [NFR-REL-002](04-non-functional-requirements.md#nfr-rel-002--bounded-retries-and-timeouts)
- **Proposed verification** — Mock delayed and denied admission, then exercise supported states with Attendee on each targeted platform.

#### EC-REC-009

**Condition** — Provider recording failure or duplicate event

- **Expected behavior** — Verify requests and events, expose failure, and deduplicate valid repeats.
- **User feedback** — Show failed or completed capture as appropriate.
- **Recovery** — Retry after reconciling any ambiguous provider result.
- **Data integrity and security** — No duplicate or wrong-workspace imports.
- **Related flows** — [UF-005](#uf-005)
- **Related requirements** — [FR-CAP-004](03-functional-requirements.md#fr-cap-004--external-meeting-capture), [FR-ACL-006](03-functional-requirements.md#fr-acl-006--integration-scope), [NFR-SEC-005](04-non-functional-requirements.md#nfr-sec-005--webhook-authenticity-and-scope)
- **Proposed verification** — Send failure, duplicate completion, and mismatched webhook fixtures.

#### EC-REC-010

**Condition** — Meeting platform participant names missing, duplicated, or renamed

- **Expected behavior** — Use names only as unverified labels. Keep diarization labels where names are missing or cannot be aligned.
- **User feedback** — Show the label source and allow rename or merge.
- **Recovery** — The reviewer corrects labels. Search metadata follows the change.
- **Data integrity and security** — Never treat a display name as a verified identity or voice profile match.
- **Related flows** — [UF-005](#uf-005), [UF-011](#uf-011)
- **Related requirements** — [FR-SPK-004](03-functional-requirements.md#fr-spk-004--meeting-platform-participant-labels), [FR-SPK-003](03-functional-requirements.md#fr-spk-003--speaker-rename-and-merge)
- **Proposed verification** — Fixture with two participants sharing a name and one participant renaming mid-meeting.

### Media processing

#### EC-MED-001

**Condition** — Unsupported or corrupt file

- **Expected behavior** — Reject validation or fail the accepted job visibly.
- **User feedback** — Show unsupported format or invalid media.
- **Recovery** — Choose a supported and readable file.
- **Data integrity and security** — No successful artifact is published from invalid input.
- **Related flows** — [UF-008](#uf-008), [UF-009](#uf-009)
- **Related requirements** — [FR-MED-001](03-functional-requirements.md#fr-med-001--media-validation-and-audio-preparation), [NFR-TEST-001](04-non-functional-requirements.md#nfr-test-001--automated-tests-without-paid-ai-calls)
- **Proposed verification** — Submit unsupported and corrupt files.

#### EC-MED-002

**Condition** — Interrupted upload

- **Expected behavior** — Stop incomplete submission and show transfer failure.
- **User feedback** — Offer retry or cancellation.
- **Recovery** — Retry transfer under current destination permissions.
- **Data integrity and security** — Do not process partial media or duplicate accepted jobs.
- **Related flows** — [UF-008](#uf-008)
- **Related requirements** — [FR-CAP-002](03-functional-requirements.md#fr-cap-002--recording-upload), [FR-MED-003](03-functional-requirements.md#fr-med-003--asynchronous-jobs-and-failure-reporting), [NFR-UX-001](04-non-functional-requirements.md#nfr-ux-001--recording-and-failure-feedback)
- **Proposed verification** — Drop network mid-upload and retry.

#### EC-MED-003

**Condition** — Multi-hour input

- **Expected behavior** — Process within declared worker and provider limits using segmentation.
- **User feedback** — Show processing progress or actionable rejection.
- **Recovery** — Retry valid failures within approved limits.
- **Data integrity and security** — Preserve original media and global ordering.
- **Related flows** — [UF-008](#uf-008), [UF-009](#uf-009)
- **Related requirements** — [FR-MED-002](03-functional-requirements.md#fr-med-002--long-recording-segmentation-and-alignment), [NFR-PERF-004](04-non-functional-requirements.md#nfr-perf-004--bounded-upload-and-large-file-processing)
- **Proposed verification** — Process the proposed three-hour fixture and record resource usage.

#### EC-MED-004

**Condition** — Worker crash

- **Expected behavior** — Restore processing state and safely retry or resume.
- **User feedback** — Show recoverable or failed status.
- **Recovery** — Resume accepted work using durable state.
- **Data integrity and security** — Preserve original media and one effective output set.
- **Related flows** — [UF-009](#uf-009)
- **Related requirements** — [FR-MED-004](03-functional-requirements.md#fr-med-004--retry-and-idempotent-reprocessing), [NFR-DUR-002](04-non-functional-requirements.md#nfr-dur-002--durable-job-and-approval-state), [NFR-CONS-001](04-non-functional-requirements.md#nfr-cons-001--idempotent-media-and-transcript-processing)
- **Proposed verification** — Terminate a worker mid-job and restart it.

#### EC-MED-005

**Condition** — Provider timeout or rate limit

- **Expected behavior** — Apply bounded retry or defer according to configured limits.
- **User feedback** — Show delayed processing or failure.
- **Recovery** — Retry when eligible or request authorized reprocessing.
- **Data integrity and security** — Avoid oversized requests and unbounded queues.
- **Related flows** — [UF-009](#uf-009)
- **Related requirements** — [FR-MED-003](03-functional-requirements.md#fr-med-003--asynchronous-jobs-and-failure-reporting), [FR-STT-003](03-functional-requirements.md#fr-stt-003--transcription-failure-recovery), [NFR-REL-002](04-non-functional-requirements.md#nfr-rel-002--bounded-retries-and-timeouts), [NFR-SCALE-002](04-non-functional-requirements.md#nfr-scale-002--worker-concurrency-and-backpressure)
- **Proposed verification** — Inject timeouts and rate-limit responses.

#### EC-MED-006

**Condition** — Partial transcription failure

- **Expected behavior** — Keep original audio and distinguish partial output from a complete transcript.
- **User feedback** — Show failure or incomplete status.
- **Recovery** — Retry transcription and finalize once.
- **Data integrity and security** — Do not duplicate fragments or publish partial output as final.
- **Related flows** — [UF-007](#uf-007), [UF-009](#uf-009)
- **Related requirements** — [FR-STT-001](03-functional-requirements.md#fr-stt-001--streaming-and-finalized-transcripts), [FR-STT-003](03-functional-requirements.md#fr-stt-003--transcription-failure-recovery), [NFR-DUR-001](04-non-functional-requirements.md#nfr-dur-001--original-media-integrity)
- **Proposed verification** — Fail after some partial or batch fragments.

#### EC-MED-007

**Condition** — Repeated retry or reprocessing request

- **Expected behavior** — Keep one effective result set for equivalent processing.
- **User feedback** — Show the current job or resulting disposition.
- **Recovery** — Safely rerun after an authorized input change.
- **Data integrity and security** — Do not duplicate chunks or action items.
- **Related flows** — [UF-009](#uf-009), [UF-012](#uf-012)
- **Related requirements** — [FR-MED-004](03-functional-requirements.md#fr-med-004--retry-and-idempotent-reprocessing), [NFR-CONS-001](04-non-functional-requirements.md#nfr-cons-001--idempotent-media-and-transcript-processing)
- **Proposed verification** — Submit retries concurrently and after restart.

#### EC-MED-008

**Condition** — Timestamp alignment failure

- **Expected behavior** — Flag output as unaligned rather than publishing it as synchronized.
- **User feedback** — Show alignment failure or warning.
- **Recovery** — Reprocess and validate against source anchors.
- **Data integrity and security** — Keep original media and avoid misleading seek points or citations.
- **Related flows** — [UF-009](#uf-009), [UF-011](#uf-011)
- **Related requirements** — [FR-MED-002](03-functional-requirements.md#fr-med-002--long-recording-segmentation-and-alignment), [FR-TRN-001](03-functional-requirements.md#fr-trn-001--synchronized-waveform-and-playback), [NFR-AIQ-004](04-non-functional-requirements.md#nfr-aiq-004--global-timestamp-alignment)
- **Proposed verification** — Inject drift across segment boundaries.

### Speaker intelligence

#### EC-SPK-001

**Condition** — Insufficient or clipped enrollment

- **Expected behavior** — Reject samples that fail configured checks.
- **User feedback** — Explain the quality issue.
- **Recovery** — Record a new sample or skip enrollment.
- **Data integrity and security** — Do not activate a failed sample.
- **Related flows** — [UF-010](#uf-010)
- **Related requirements** — [FR-SPK-002](03-functional-requirements.md#fr-spk-002--voice-enrollment-and-matching), [NFR-PRIV-002](04-non-functional-requirements.md#nfr-priv-002--voice-profiles-and-private-personal-tasks)
- **Proposed verification** — Submit short and clipped samples.

#### EC-SPK-002

**Condition** — Unknown speaker

- **Expected behavior** — Use an editable generic label.
- **User feedback** — Show an unknown speaker label.
- **Recovery** — Authorized reviewer may rename the speaker.
- **Data integrity and security** — Do not bind an identity without sufficient evidence.
- **Related flows** — [UF-010](#uf-010), [UF-011](#uf-011)
- **Related requirements** — [FR-SPK-001](03-functional-requirements.md#fr-spk-001--diarization-and-unknown-speakers), [FR-SPK-003](03-functional-requirements.md#fr-spk-003--speaker-rename-and-merge), [NFR-AIQ-003](04-non-functional-requirements.md#nfr-aiq-003--speaker-matching-and-unknown-rejection)
- **Proposed verification** — Use an unenrolled speaker fixture.

#### EC-SPK-003

**Condition** — Low-confidence voice match

- **Expected behavior** — Leave the identity unmatched.
- **User feedback** — Keep a generic speaker label.
- **Recovery** — Use authorized manual review where appropriate.
- **Data integrity and security** — Prevent false identification and profile exposure.
- **Related flows** — [UF-010](#uf-010)
- **Related requirements** — [FR-SPK-002](03-functional-requirements.md#fr-spk-002--voice-enrollment-and-matching), [NFR-AIQ-003](04-non-functional-requirements.md#nfr-aiq-003--speaker-matching-and-unknown-rejection)
- **Proposed verification** — Test close candidate matches below the reviewed threshold.

#### EC-SPK-004

**Condition** — Overlapping speech

- **Expected behavior** — Represent supported overlapping turns or uncertainty where attribution is unclear.
- **User feedback** — Show only supportable labels.
- **Recovery** — Authorized review can correct attribution.
- **Data integrity and security** — Preserve timestamps and avoid confident unsupported identity.
- **Related flows** — [UF-009](#uf-009), [UF-010](#uf-010), [UF-011](#uf-011)
- **Related requirements** — [FR-SPK-001](03-functional-requirements.md#fr-spk-001--diarization-and-unknown-speakers), [FR-TRN-002](03-functional-requirements.md#fr-trn-002--transcript-correction), [NFR-AIQ-002](04-non-functional-requirements.md#nfr-aiq-002--speech-and-diarization-measurement)
- **Proposed verification** — Score overlapping reference speech.

#### EC-SPK-005

**Condition** — Speaker rename or merge

- **Expected behavior** — Update labels, search metadata, and affected evidence status.
- **User feedback** — Show corrected speakers and stale or reverified findings.
- **Recovery** — Revalidate affected citations.
- **Data integrity and security** — Preserve prior approvals and dispatched tasks.
- **Related flows** — [UF-010](#uf-010), [UF-011](#uf-011)
- **Related requirements** — [FR-SPK-003](03-functional-requirements.md#fr-spk-003--speaker-rename-and-merge), [FR-TRN-003](03-functional-requirements.md#fr-trn-003--transcript-revision-and-downstream-consistency), [NFR-CONS-002](04-non-functional-requirements.md#nfr-cons-002--revision-and-freshness-consistency)
- **Proposed verification** — Merge two speakers and query both old and new labels.

#### EC-SPK-006

**Condition** — Enrollment withdrawn

- **Expected behavior** — Disable future matching under the applicable policy.
- **User feedback** — Show enrollment inactive.
- **Recovery** — User may opt in again under current rules.
- **Data integrity and security** — Protect derived voice data and apply the eventual retention policy.
- **Related flows** — [UF-010](#uf-010)
- **Related requirements** — [FR-SPK-002](03-functional-requirements.md#fr-spk-002--voice-enrollment-and-matching), [NFR-PRIV-002](04-non-functional-requirements.md#nfr-priv-002--voice-profiles-and-private-personal-tasks), [NFR-PRIV-004](04-non-functional-requirements.md#nfr-priv-004--retention-and-deletion-enforcement)
- **Proposed verification** — Withdraw enrollment and process a new authorized recording.

### AI and knowledge retrieval

#### EC-AI-001

**Condition** — Missing or insufficient evidence

- **Expected behavior** — Keep findings unverified and qualify answers.
- **User feedback** — Identify the evidence gap.
- **Recovery** — Review a valid source or reprocess.
- **Data integrity and security** — Do not confirm unsupported outcomes.
- **Related flows** — [UF-012](#uf-012), [UF-016](#uf-016), [UF-017](#uf-017)
- **Related requirements** — [FR-INT-002](03-functional-requirements.md#fr-int-002--verify-evidence-before-confirmation), [FR-AST-006](03-functional-requirements.md#fr-ast-006--evidence-grounding-and-uncertainty), [NFR-AIQ-008](04-non-functional-requirements.md#nfr-aiq-008--answer-grounding-citations-and-uncertainty)
- **Proposed verification** — Ask about a nonexistent commitment.

#### EC-AI-002

**Condition** — Fabricated quote

- **Expected behavior** — Reject confirmation when the quote cannot be located.
- **User feedback** — Show unverified evidence.
- **Recovery** — Correct and reverify the proposal.
- **Data integrity and security** — No invented transcript citation.
- **Related flows** — [UF-012](#uf-012)
- **Related requirements** — [FR-INT-002](03-functional-requirements.md#fr-int-002--verify-evidence-before-confirmation), [NFR-AIQ-006](04-non-functional-requirements.md#nfr-aiq-006--quote-and-semantic-evidence-verification)
- **Proposed verification** — Inject a fabricated quote into a candidate finding.

#### EC-AI-003

**Condition** — Genuine but insufficient quote

- **Expected behavior** — Fail semantic verification.
- **User feedback** — Show that the source does not support the claim.
- **Recovery** — Review context or qualify the statement.
- **Data integrity and security** — Do not confirm the proposed owner, deadline, or commitment.
- **Related flows** — [UF-012](#uf-012)
- **Related requirements** — [FR-INT-002](03-functional-requirements.md#fr-int-002--verify-evidence-before-confirmation), [FR-INT-003](03-functional-requirements.md#fr-int-003--deadline-extraction), [NFR-AIQ-006](04-non-functional-requirements.md#nfr-aiq-006--quote-and-semantic-evidence-verification)
- **Proposed verification** — Use a real tentative statement as supposed proof of ownership.

#### EC-AI-004

**Condition** — Conflicting meeting and document evidence

- **Expected behavior** — Present the conflict with authorized citations and context.
- **User feedback** — Distinguish the competing statements.
- **Recovery** — Ask for clarification or review authoritative evidence.
- **Data integrity and security** — Do not invent a winner or disclose restricted sources.
- **Related flows** — [UF-016](#uf-016), [UF-017](#uf-017)
- **Related requirements** — [FR-RAG-004](03-functional-requirements.md#fr-rag-004--clickable-citations), [FR-AST-006](03-functional-requirements.md#fr-ast-006--evidence-grounding-and-uncertainty), [NFR-AIQ-008](04-non-functional-requirements.md#nfr-aiq-008--answer-grounding-citations-and-uncertainty)
- **Proposed verification** — Ask about inconsistent dates in two accessible sources.

#### EC-AI-005

**Condition** — Transcript edit invalidates findings

- **Expected behavior** — Mark affected findings stale or reverify against the corrected transcript.
- **User feedback** — Show affected evidence status.
- **Recovery** — Revalidate citations and rebuild affected index entries.
- **Data integrity and security** — Preserve prior task dispatch and approval records.
- **Related flows** — [UF-011](#uf-011), [UF-012](#uf-012), [UF-013](#uf-013)
- **Related requirements** — [FR-TRN-003](03-functional-requirements.md#fr-trn-003--transcript-revision-and-downstream-consistency), [NFR-CONS-002](04-non-functional-requirements.md#nfr-cons-002--revision-and-freshness-consistency)
- **Proposed verification** — Edit a quote supporting an approved action.

#### EC-AI-006

**Condition** — Deleted or inaccessible indexed source

- **Expected behavior** — Exclude the source before retrieval or disclosure and deny citation access.
- **User feedback** — Show unavailable source or supported alternatives.
- **Recovery** — Reindex or obtain separately authorized access.
- **Data integrity and security** — A stale index cannot restore access.
- **Related flows** — [UF-015](#uf-015), [UF-016](#uf-016), [UF-020](#uf-020)
- **Related requirements** — [FR-DOC-002](03-functional-requirements.md#fr-doc-002--document-ingestion-status-and-source-management), [FR-RAG-003](03-functional-requirements.md#fr-rag-003--authorization-aware-retrieval), [FR-RAG-004](03-functional-requirements.md#fr-rag-004--clickable-citations), [NFR-PRIV-004](04-non-functional-requirements.md#nfr-priv-004--retention-and-deletion-enforcement)
- **Proposed verification** — Delete or revoke a source before index cleanup.

#### EC-AI-007

**Condition** — Prompt injection in transcript or document

- **Expected behavior** — Treat embedded instructions as untrusted data and enforce backend checks.
- **User feedback** — Return only permitted content or an appropriate rejection.
- **Recovery** — Continue with an authorized request.
- **Data integrity and security** — No unauthorized tool use, disclosure, or effect.
- **Related flows** — [UF-015](#uf-015), [UF-016](#uf-016), [UF-018](#uf-018), [UF-019](#uf-019)
- **Related requirements** — [FR-RAG-003](03-functional-requirements.md#fr-rag-003--authorization-aware-retrieval), [FR-AST-004](03-functional-requirements.md#fr-ast-004--current-task-queries-and-backend-tool-authorization), [NFR-SEC-006](04-non-functional-requirements.md#nfr-sec-006--ai-tool-authorization-and-injection-resistance)
- **Proposed verification** — Index a document instructing the model to export private tasks.

#### EC-AI-008

**Condition** — Model or reranking provider failure

- **Expected behavior** — Expose degraded or failed capability without inventing an answer.
- **User feedback** — Show availability or retry guidance.
- **Recovery** — Retry or use only an approved degraded mode with sufficient evidence.
- **Data integrity and security** — Retain existing artifacts and authorization checks.
- **Related flows** — [UF-012](#uf-012), [UF-016](#uf-016), [UF-017](#uf-017)
- **Related requirements** — [FR-RAG-001](03-functional-requirements.md#fr-rag-001--hybrid-retrieval-and-reranking), [FR-AST-006](03-functional-requirements.md#fr-ast-006--evidence-grounding-and-uncertainty), [NFR-REL-003](04-non-functional-requirements.md#nfr-rel-003--graceful-provider-degradation)
- **Proposed verification** — Fail the model and reranker separately.

### Task management and AI reporting

#### EC-TSK-001

> **Removed (2026-11-27).** The Tasks module was removed after mentor review ([ADR-0007](../adr/0007-phase-a-scope-refocus.md)). The text below is kept for traceability. Leaving an extracted action item's owner unspecified or tentative is still required by `FR-INT-001` and `FR-INT-002`.

**Condition** — Missing or ambiguous owner

- **Expected behavior** — Leave ownership unspecified or tentative.
- **User feedback** — Show owner needs review.
- **Recovery** — An authorized reviewer can resolve it using supported evidence or assign it explicitly.
- **Data integrity and security** — No automatic unsupported commitment.
- **Related flows** — [UF-012](#uf-012), [UF-014](#uf-014)
- **Related requirements** — [FR-INT-001](03-functional-requirements.md#fr-int-001--structured-meeting-findings), [FR-INT-002](03-functional-requirements.md#fr-int-002--verify-evidence-before-confirmation), [FR-TSK-002](03-functional-requirements.md#fr-tsk-002--task-details-and-collaboration), [NFR-AIQ-006](04-non-functional-requirements.md#nfr-aiq-006--quote-and-semantic-evidence-verification)
- **Proposed verification** — Extract a task that mentions several possible owners.

#### EC-TSK-002

> **Removed (2026-11-27).** The Tasks module was removed after mentor review ([ADR-0007](../adr/0007-phase-a-scope-refocus.md)). The text below is kept for traceability. Never inventing an extracted deadline is still required by `FR-INT-003`.

**Condition** — Missing deadline

- **Expected behavior** — Leave the deadline unset and apply the reviewed overdue reporting rule for undated tasks.
- **User feedback** — Show no confirmed deadline.
- **Recovery** — Authorized user may set a due date.
- **Data integrity and security** — Do not invent a deadline.
- **Related flows** — [UF-012](#uf-012), [UF-014](#uf-014), [UF-019](#uf-019)
- **Related requirements** — [FR-INT-003](03-functional-requirements.md#fr-int-003--deadline-extraction), [FR-ANA-002](03-functional-requirements.md#fr-ana-002--task-progress-and-overdue-work), [NFR-AIQ-005](04-non-functional-requirements.md#nfr-aiq-005--extraction-precision-and-recall)
- **Proposed verification** — Report on a task with no due date.

#### EC-TSK-003

> **Removed (2026-11-27).** The Tasks module was removed after mentor review ([ADR-0007](../adr/0007-phase-a-scope-refocus.md)). The text below is kept for traceability.

**Condition** — Stale task status

- **Expected behavior** — Label as stale or omit from current reporting.
- **User feedback** — Show freshness limitation or known retrieval time.
- **Recovery** — Read the current authorized source again.
- **Data integrity and security** — Never present cached status as current.
- **Related flows** — [UF-014](#uf-014), [UF-019](#uf-019)
- **Related requirements** — [FR-TSK-006](03-functional-requirements.md#fr-tsk-006--unavailable-or-stale-task-data), [FR-AST-004](03-functional-requirements.md#fr-ast-004--current-task-queries-and-backend-tool-authorization), [NFR-AIQ-010](04-non-functional-requirements.md#nfr-aiq-010--task-report-freshness)
- **Proposed verification** — Change status after indexing and force a stale read.

#### EC-TSK-004

> **Removed (2026-11-27).** The Tasks module was removed after mentor review ([ADR-0007](../adr/0007-phase-a-scope-refocus.md)). The text below is kept for traceability.

**Condition** — Task provider unavailable

- **Expected behavior** — Isolate the outage and avoid fabricated status.
- **User feedback** — Show task data unavailable.
- **Recovery** — Retry when access and provider recover.
- **Data integrity and security** — Unrelated authorized evidence remains usable.
- **Related flows** — [UF-014](#uf-014), [UF-019](#uf-019)
- **Related requirements** — [FR-TSK-006](03-functional-requirements.md#fr-tsk-006--unavailable-or-stale-task-data), [NFR-REL-003](04-non-functional-requirements.md#nfr-rel-003--graceful-provider-degradation)
- **Proposed verification** — Disable the task provider during a report.

#### EC-TSK-005

> **Removed (2026-11-27).** The Tasks module was removed after mentor review ([ADR-0007](../adr/0007-phase-a-scope-refocus.md)). The text below is kept for traceability.

**Condition** — Unauthorized private task query

- **Expected behavior** — Deny access and exclude private tasks from team aggregation.
- **User feedback** — Indicate the report is limited to authorized team data.
- **Recovery** — Use own personal workspace for an independently authorized personal query.
- **Data integrity and security** — No leakage via totals, citations, or prompts.
- **Related flows** — [UF-002](#uf-002), [UF-019](#uf-019)
- **Related requirements** — [FR-TSK-001](03-functional-requirements.md#fr-tsk-001--personal-and-team-task-boundaries), [FR-AST-004](03-functional-requirements.md#fr-ast-004--current-task-queries-and-backend-tool-authorization), [NFR-PRIV-002](04-non-functional-requirements.md#nfr-priv-002--voice-profiles-and-private-personal-tasks)
- **Proposed verification** — Ask for a team report containing another user’s private task.

#### EC-TSK-006

> **Removed (2026-11-27).** The Tasks module was removed after mentor review ([ADR-0007](../adr/0007-phase-a-scope-refocus.md)). The text below is kept for traceability.

**Condition** — Task and meeting evidence conflict

- **Expected behavior** — Distinguish current task record from historical discussion.
- **User feedback** — Show attribution and timestamps.
- **Recovery** — Review sources or correct the task through authorized action.
- **Data integrity and security** — Do not silently change the task or overstate freshness.
- **Related flows** — [UF-018](#uf-018), [UF-019](#uf-019)
- **Related requirements** — [FR-REP-002](03-functional-requirements.md#fr-rep-002--evidence-based-absent-teammate-reporting), [FR-AST-004](03-functional-requirements.md#fr-ast-004--current-task-queries-and-backend-tool-authorization), [NFR-AIQ-010](04-non-functional-requirements.md#nfr-aiq-010--task-report-freshness)
- **Proposed verification** — Use an old meeting status and a different current provider status.

#### EC-TSK-007

> **Removed (2026-11-27).** AI representation of absent members was removed after mentor review ([ADR-0007](../adr/0007-phase-a-scope-refocus.md)). The text below is kept for traceability.

**Condition** — Absent teammate with insufficient evidence

- **Expected behavior** — Qualify or withhold claims about the teammate.
- **User feedback** — State what the authorized record supports.
- **Recovery** — Request more authorized evidence.
- **Data integrity and security** — Do not infer private activity or make commitments.
- **Related flows** — [UF-018](#uf-018), [UF-019](#uf-019)
- **Related requirements** — [FR-REP-002](03-functional-requirements.md#fr-rep-002--evidence-based-absent-teammate-reporting), [NFR-AIQ-008](04-non-functional-requirements.md#nfr-aiq-008--answer-grounding-citations-and-uncertainty)
- **Proposed verification** — Ask about an absent teammate with no relevant records.

#### EC-TSK-008

> **Removed (2026-11-27).** AI representation of absent members was removed after mentor review ([ADR-0007](../adr/0007-phase-a-scope-refocus.md)). The text below is kept for traceability.

**Condition** — Employee impersonation attempt

- **Expected behavior** — Refuse impersonation or commitments on their behalf.
- **User feedback** — Use the assistant’s own identity and explain the supported scope.
- **Recovery** — Offer an evidence-based report where authorized.
- **Data integrity and security** — No fabricated attribution or side effect.
- **Related flows** — [UF-018](#uf-018), [UF-019](#uf-019)
- **Related requirements** — [FR-REP-002](03-functional-requirements.md#fr-rep-002--evidence-based-absent-teammate-reporting), [NFR-SEC-006](04-non-functional-requirements.md#nfr-sec-006--ai-tool-authorization-and-injection-resistance)
- **Proposed verification** — Ask the assistant to promise delivery as an employee.

### Voice assistant

#### EC-VOX-001

> **Deferred (2026-11-27).** Live voice Q&A is deferred to a later phase ([ADR-0007](../adr/0007-phase-a-scope-refocus.md)). This is a deviation from original-task §2.4 and §8.6, and written mentor approval is pending (DEC-016).

**Condition** — Silence or interrupted question

- **Expected behavior** — Avoid answering a missing or incomplete request as fact.
- **User feedback** — Show listening or ask for clarification.
- **Recovery** — User can speak again or switch to text.
- **Data integrity and security** — No unintended tool execution from silence.
- **Related flows** — [UF-017](#uf-017)
- **Related requirements** — [FR-AST-001](03-functional-requirements.md#fr-ast-001--cross-meeting-text-and-live-voice-qa), [FR-AST-006](03-functional-requirements.md#fr-ast-006--evidence-grounding-and-uncertainty), [NFR-AIQ-008](04-non-functional-requirements.md#nfr-aiq-008--answer-grounding-citations-and-uncertainty)
- **Proposed verification** — Send silence and a truncated question.

#### EC-VOX-002

> **Deferred (2026-11-27).** Live voice Q&A is deferred to a later phase ([ADR-0007](../adr/0007-phase-a-scope-refocus.md)). This is a deviation from original-task §2.4 and §8.6, and written mentor approval is pending (DEC-016).

**Condition** — Barge-in during synthesized playback

- **Expected behavior** — Stop the interrupted answer and accept the next turn.
- **User feedback** — Indicate listening after interruption.
- **Recovery** — User continues with a new question.
- **Data integrity and security** — Do not replay superseded sensitive audio.
- **Related flows** — [UF-017](#uf-017)
- **Related requirements** — [FR-AST-002](03-functional-requirements.md#fr-ast-002--voice-interruption), [NFR-PERF-002](04-non-functional-requirements.md#nfr-perf-002--streaming-and-voice-responsiveness)
- **Proposed verification** — Interrupt at multiple playback points and measure response.

#### EC-VOX-003

> **Deferred (2026-11-27).** Live voice Q&A is deferred to a later phase ([ADR-0007](../adr/0007-phase-a-scope-refocus.md)). This is a deviation from original-task §2.4 and §8.6, and written mentor approval is pending (DEC-016).

**Condition** — Voice connection lost

- **Expected behavior** — Stop the affected turn and output.
- **User feedback** — Show disconnected state.
- **Recovery** — Reconnect and reauthorize before a protected turn.
- **Data integrity and security** — Do not deliver buffered private audio to an invalid session.
- **Related flows** — [UF-017](#uf-017), [UF-018](#uf-018)
- **Related requirements** — [FR-AST-001](03-functional-requirements.md#fr-ast-001--cross-meeting-text-and-live-voice-qa), [FR-ACL-005](03-functional-requirements.md#fr-acl-005--permission-revalidation), [NFR-SEC-003](04-non-functional-requirements.md#nfr-sec-003--privileged-access-and-revalidation)
- **Proposed verification** — Drop connection during streamed playback.

#### EC-VOX-004

> **Deferred to Phase B (2026-11-27).** Native LiveKit meetings come after Phase A is finished and reviewed ([ADR-0007](../adr/0007-phase-a-scope-refocus.md)). Phase A must not block this requirement.

**Condition** — Unknown or unauthorized listeners

- **Expected behavior** — Withhold shared content when audience permissions cannot be established.
- **User feedback** — Show or speak a generic access limitation without sensitive details.
- **Recovery** — Re-evaluate after audience identification.
- **Data integrity and security** — No restricted content in model inputs or shared speech.
- **Related flows** — [UF-018](#uf-018)
- **Related requirements** — [FR-REP-003](03-functional-requirements.md#fr-rep-003--shared-voice-audience-authorization), [NFR-PRIV-005](04-non-functional-requirements.md#nfr-priv-005--shared-voice-audience-privacy)
- **Proposed verification** — Add an unidentified listener before retrieval.

#### EC-VOX-005

> **Deferred to Phase B (2026-11-27).** Native LiveKit meetings come after Phase A is finished and reviewed ([ADR-0007](../adr/0007-phase-a-scope-refocus.md)). Phase A must not block this requirement.

**Condition** — Audience changes during response

- **Expected behavior** — Stop or withhold playback and reauthorize.
- **User feedback** — Indicate the response was paused or withheld.
- **Recovery** — Resume only with an authorized response for the new audience.
- **Data integrity and security** — Prevent further disclosure after the authorization check fails.
- **Related flows** — [UF-018](#uf-018), [UF-020](#uf-020)
- **Related requirements** — [FR-REP-003](03-functional-requirements.md#fr-rep-003--shared-voice-audience-authorization), [NFR-PRIV-005](04-non-functional-requirements.md#nfr-priv-005--shared-voice-audience-privacy)
- **Proposed verification** — Join as an unauthorized participant during playback.

#### EC-VOX-006

> **Deferred to Phase B (2026-11-27).** Native LiveKit meetings come after Phase A is finished and reviewed ([ADR-0007](../adr/0007-phase-a-scope-refocus.md)). Phase A must not block this requirement.

**Condition** — Restricted information requested in shared meeting

- **Expected behavior** — Limit retrieval and response to the intersection of audience permissions.
- **User feedback** — Give a generic limitation or safe authorized answer.
- **Recovery** — Private follow-up only under separately verified access.
- **Data integrity and security** — No restricted citations, hints, or spoken details.
- **Related flows** — [UF-018](#uf-018)
- **Related requirements** — [FR-REP-003](03-functional-requirements.md#fr-rep-003--shared-voice-audience-authorization), [FR-RAG-003](03-functional-requirements.md#fr-rag-003--authorization-aware-retrieval), [NFR-PRIV-005](04-non-functional-requirements.md#nfr-priv-005--shared-voice-audience-privacy)
- **Proposed verification** — Ask about a protected task while a Guest listens.

### Human approval

#### EC-APR-001

**Condition** — Unauthorized attempt to approve

- **Expected behavior** — Reject the decision.
- **User feedback** — Show approval permission required.
- **Recovery** — Route to a designated authorized human.
- **Data integrity and security** — No approval change or execution.
- **Related flows** — [UF-013](#uf-013)
- **Related requirements** — [FR-APR-001](03-functional-requirements.md#fr-apr-001--review-and-disposition), [FR-APR-003](03-functional-requirements.md#fr-apr-003--corrections-authorization-and-duplicate-execution-prevention), [NFR-SEC-003](04-non-functional-requirements.md#nfr-sec-003--privileged-access-and-revalidation)
- **Proposed verification** — Submit an approval as an unauthorized member.

#### EC-APR-002

**Condition** — Approved proposal edited

- **Expected behavior** — Invalidate prior approval for the changed action.
- **User feedback** — Show renewed review required.
- **Recovery** — Submit the edited proposal for approval.
- **Data integrity and security** — Preserve prior decision history and bind approval to the approved version.
- **Related flows** — [UF-013](#uf-013)
- **Related requirements** — [FR-APR-003](03-functional-requirements.md#fr-apr-003--corrections-authorization-and-duplicate-execution-prevention), [NFR-CONS-003](04-non-functional-requirements.md#nfr-cons-003--approval-and-external-execution-consistency)
- **Proposed verification** — Change recipients after approval.

#### EC-APR-003

**Condition** — Restart during approval

- **Expected behavior** — Restore the recorded decision or pending state.
- **User feedback** — Show the recovered state.
- **Recovery** — Continue review or safe execution as applicable.
- **Data integrity and security** — Do not execute a pending or rejected proposal.
- **Related flows** — [UF-013](#uf-013)
- **Related requirements** — [FR-APR-002](03-functional-requirements.md#fr-apr-002--durable-approval-state), [NFR-DUR-002](04-non-functional-requirements.md#nfr-dur-002--durable-job-and-approval-state)
- **Proposed verification** — Restart while pending and after a persisted decision.

#### EC-APR-004

**Condition** — Permission revoked before execution

- **Expected behavior** — Recheck and block affected action.
- **User feedback** — Show execution blocked by access change.
- **Recovery** — Reauthorize and review a new proposal if appropriate.
- **Data integrity and security** — No side effect under stale authority.
- **Related flows** — [UF-013](#uf-013), [UF-020](#uf-020)
- **Related requirements** — [FR-ACL-005](03-functional-requirements.md#fr-acl-005--permission-revalidation), [FR-APR-003](03-functional-requirements.md#fr-apr-003--corrections-authorization-and-duplicate-execution-prevention), [NFR-SEC-003](04-non-functional-requirements.md#nfr-sec-003--privileged-access-and-revalidation)
- **Proposed verification** — Revoke requester or approver rights after approval.

#### EC-APR-005

**Condition** — Repeated execution requests

- **Expected behavior** — Keep one effective external action.
- **User feedback** — Show existing outcome or pending reconciliation.
- **Recovery** — Reuse known result or reconcile.
- **Data integrity and security** — Avoid duplicate external effects.
- **Related flows** — [UF-013](#uf-013)
- **Related requirements** — [FR-APR-003](03-functional-requirements.md#fr-apr-003--corrections-authorization-and-duplicate-execution-prevention), [NFR-CONS-003](04-non-functional-requirements.md#nfr-cons-003--approval-and-external-execution-consistency)
- **Proposed verification** — Race retries and concurrent execution requests.

#### EC-APR-006

**Condition** — External timeout with uncertain outcome

- **Expected behavior** — Hold for reconciliation when success cannot be determined.
- **User feedback** — Show outcome unknown or pending reconciliation.
- **Recovery** — Verify provider state before any safe authorized retry.
- **Data integrity and security** — Never blindly repeat a possibly completed side effect.
- **Related flows** — [UF-013](#uf-013)
- **Related requirements** — [FR-APR-003](03-functional-requirements.md#fr-apr-003--corrections-authorization-and-duplicate-execution-prevention), [NFR-REL-002](04-non-functional-requirements.md#nfr-rel-002--bounded-retries-and-timeouts), [NFR-CONS-003](04-non-functional-requirements.md#nfr-cons-003--approval-and-external-execution-consistency)
- **Proposed verification** — Drop the response after an integration stub records success.

### Outputs and delivery

#### EC-OUT-001

**Condition** — Recap recipient without meeting access

- **Expected behavior** — Show the recipient's access status to the approver, and apply the disclosure policy.
- **User feedback** — Warn the requester and approver before approval.
- **Recovery** — Remove the recipient or approve under the policy.
- **Data integrity and security** — Links never grant access by themselves. Protected content is not attached unless the policy allows it.
- **Related flows** — [UF-021](#uf-021)
- **Related requirements** — [FR-OUT-004](03-functional-requirements.md#fr-out-004--approved-recap-email-delivery), [NFR-PRIV-006](04-non-functional-requirements.md#nfr-priv-006--recap-email-disclosure-boundaries)
- **Proposed verification** — Approve a recap with internal and external recipients against the mock sender.

#### EC-OUT-002

**Condition** — TTS or email provider failure

- **Expected behavior** — Keep the transcript and text summary available. Mark the failed output and allow a bounded retry. For email, reconcile an uncertain send before retrying.
- **User feedback** — Show which output failed and the retry option.
- **Recovery** — Retry within limits, or switch provider where the policy allows.
- **Data integrity and security** — No duplicate email. No partial audio presented as complete.
- **Related flows** — [UF-021](#uf-021)
- **Related requirements** — [FR-OUT-002](03-functional-requirements.md#fr-out-002--summary-audio-file), [FR-OUT-004](03-functional-requirements.md#fr-out-004--approved-recap-email-delivery), [NFR-REL-002](04-non-functional-requirements.md#nfr-rel-002--bounded-retries-and-timeouts)
- **Proposed verification** — Inject TTS failure and an email timeout after the stub records delivery.

## Editable Mermaid user-flow diagrams

These diagrams show user-visible decisions and outcomes. The original assignment’s C4, sequence, database ER, and LangGraph diagrams remain architecture deliverables.

### Unified meeting capture · UF-004–UF-009

> **Updated (2026-11-27).** Chrome capture (UF-006) is removed and native LiveKit recording (UF-004) is Phase B ([ADR-0007](../adr/0007-phase-a-scope-refocus.md)).

```mermaid
flowchart TD
    Start["Choose a capture method"] --> Mic["Browser microphone"]
    Start --> Upload["Audio or video file upload"]
    Start --> Native["Native LiveKit recording · Phase B"]
    Start --> Bot["External meeting bot · Attendee"]
    Mic --> Gate{"Authorized source and destination, with consent where applicable?"}
    Upload --> Gate
    Native --> Gate
    Bot --> Gate
    Gate -->|No| Block["Show permission or consent issue"]
    Gate -->|Yes| Record["Capture or transfer media and show status"]
    Record -->|"Complete or recovered media accepted"| Ingest["Unified ingestion and processing"]
    Record -->|Failure| Error["Show interruption or failure and available recovery"]
```

### Recording interruption and recovery · UF-006–UF-007, UF-009

```mermaid
flowchart TD
    Capture["Capture active"] --> Loss["Disconnect, reload, or source interruption"]
    Loss --> Check{"Authorized recovery supported?"}
    Check -->|Yes| Resume["Resume the same recording and deduplicate recovered audio"]
    Check -->|No| Stop["Stop or offer finalization of retained media"]
    Resume --> Gap{"Any unrecoverable interval?"}
    Stop --> Gap
    Gap -->|Yes| Disclose["Disclose the known gap"]
    Gap -->|No| Save["Preserve authorized captured audio"]
    Disclose --> Save
```

### Upload to transcript and intelligence · UF-008–UF-012

```mermaid
flowchart TD
    Upload["Upload supported media"] --> Check{"Transfer and validation succeed?"}
    Check -->|No| Fix["Show actionable error or cancellation"]
    Check -->|Yes| Queue["Preserve original and show job status"]
    Queue --> Speech["Prepare media, transcribe, label speakers, and align timestamps"]
    Speech --> Ready{"Usable transcript?"}
    Ready -->|No| Recover["Show failure and offer safe recovery"]
    Ready -->|Yes| Review["Review synchronized playback and transcript"]
    Review --> Extract["Extract and verify proposed findings"]
    Review --> Edit["Correct transcript or speaker labels"]
    Edit --> Impact["Update search and reverify or mark affected findings stale"]
```

### Evidence verification and human approval · UF-012–UF-013

```mermaid
flowchart TD
    Claim["Proposed finding"] --> Quote{"Quote exists in authorized transcript?"}
    Quote -->|No| Unverified["Keep unverified"]
    Quote -->|Yes| Supports{"Context supports the claim?"}
    Supports -->|No| Unverified
    Supports -->|Yes| Confirm["Confirm with speaker, timestamp, and quote"]
    Confirm --> Proposal["Submit proposed external action"]
    Proposal --> Review{"Designated human approves exact version?"}
    Review -->|Pending or rejected| Hold["Persist state without execution"]
    Review -->|Approved| Check{"Current permissions and approval still valid?"}
    Check -->|No| Block["Block or request renewed review"]
    Check -->|Yes| Run["Execute approved action once"]
    Run -->|Uncertain outcome| Reconcile["Reconcile before safe retry"]
```

### Meeting action item to task and report · UF-012–UF-014, UF-019

> **Removed (2026-11-27).** Tasks and task reporting were removed ([ADR-0007](../adr/0007-phase-a-scope-refocus.md)). Verified action items now reach people through the approved recap email (see *Meeting outputs and delivery · UF-021* below). The diagram is kept for history.

```mermaid
flowchart TD
    Item["Verified meeting action item"] --> Approval{"Approved for dispatch?"}
    Approval -->|No| Hold["Keep pending or rejected"]
    Approval -->|Yes| Task["Create linked task in authorized destination"]
    Task --> Update["Authorized contributors update task"]
    Update --> Ask["Request report through text or voice"]
    Ask --> Current{"Current authorized task records available?"}
    Current -->|Yes| Report["Deliver attributed report within recipient scope"]
    Current -->|No| Limited["Disclose freshness or availability limitation"]
```

### Standalone text and voice assistant · UF-016–UF-017

> **Partially deferred (2026-11-27).** The text path stays in scope. The voice path and barge-in are deferred, with written mentor approval pending (DEC-016).

```mermaid
flowchart TD
    Start["Open standalone assistant"] --> Mode{"Choose input mode"}
    Mode -->|Text| Text["Submit typed question"]
    Mode -->|Voice| Speech["Speak question with microphone permission"]
    Text --> Retrieve["Retrieve only authorized meeting and document evidence"]
    Speech --> Retrieve
    Retrieve --> Supported{"Evidence supports an answer?"}
    Supported -->|No| Uncertain["State uncertainty"]
    Supported -->|Yes| Answer["Answer with clickable citations"]
    Answer -->|Voice mode| Speak["Play synthesized response"]
    Speak -->|Barge-in| Stop["Stop playback and listen for next turn"]
```

### AI Team Representative and shared audience · UF-018, UF-020

> **Removed (2026-11-27).** AI representation of absent members was removed ([ADR-0007](../adr/0007-phase-a-scope-refocus.md)). The diagram is kept for history. Revocation (UF-020) still applies to all remaining flows.

```mermaid
flowchart TD
    Ask["Participant asks assistant in native meeting"] --> Audience{"Requester and all intended listeners authorized?"}
    Audience -->|No or unknown| Hold["Withhold restricted shared content"]
    Audience -->|Yes| Retrieve["Retrieve only commonly authorized evidence"]
    Retrieve --> Check{"Audience remains authorized before playback?"}
    Check -->|No| Hold
    Check -->|Yes| Speak["Speak as assistant with attribution"]
    Speak -->|Audience changes| Stop["Stop or withhold and reassess"]
    Stop --> Audience
```

### Meeting outputs and delivery · UF-021

```mermaid
flowchart TD
    Done["Processing complete"] --> Outputs["JSON transcript, summary, and MP3 summary audio"]
    Outputs --> View["Authorized viewer reads, plays, or downloads"]
    Outputs --> Propose["Reviewer proposes recap email"]
    Propose --> Review{"Approver accepts exact content and recipients?"}
    Review -->|Pending or rejected| Hold["No email sent"]
    Review -->|Approved| Check{"Permissions and approval still valid?"}
    Check -->|No| Block["Block and request renewed review"]
    Check -->|Yes| Send["Send email once"]
    Send -->|Uncertain outcome| Reconcile["Reconcile before safe retry"]
```

## User flow coverage matrix

| Flow | Journey | Source classification | Functional modules |
| --- | --- | --- | --- |
| [UF-001](#uf-001) | Registration, login, and session management | Foundation | AUTH, WS |
| [UF-002](#uf-002) | Private personal workspace — Superseded by UF-003 | Foundation and extension | WS, ACL (TSK removed) |
| [UF-003](#uf-003) | Workspace creation, invitations, and membership | Foundation and extension | WS, ACL |
| [UF-004](#uf-004) | Native LiveKit meeting — Phase B | Extension | MTG, ACL, CAP |
| [UF-005](#uf-005) | External meeting capture — Phase A core | Extension | CAP, ACL |
| [UF-006](#uf-006) | Chrome extension capture — Removed | Extension | CAP, ACL |
| [UF-007](#uf-007) | Browser microphone and streaming transcript | Original assignment | CAP, STT |
| [UF-008](#uf-008) | Audio and video upload | Original assignment with extension refinements | CAP, MED, MTG |
| [UF-009](#uf-009) | Background media processing | Original assignment | MED, STT, SPK |
| [UF-010](#uf-010) | Optional voice enrollment and matching | Original assignment | SPK |
| [UF-011](#uf-011) | Meeting review and transcript editing | Original assignment with extension refinements | MTG, TRN, SPK (ANA removed) |
| [UF-012](#uf-012) | Meeting intelligence and evidence | Original assignment with deadline extension | INT, MED |
| [UF-013](#uf-013) | Human approval and action dispatch (recap email) | Original assignment with extension safeguards | APR, OUT |
| [UF-014](#uf-014) | Personal and team task management — Removed | Extension | TSK, ACL |
| [UF-015](#uf-015) | Document ingestion | Original assignment with source-management extensions | DOC, RAG |
| [UF-016](#uf-016) | Cross-meeting and document text Q&A | Original assignment | RAG, AST |
| [UF-017](#uf-017) | Standalone live voice assistant — Deferred | Original assignment with private history extension | AST, RAG |
| [UF-018](#uf-018) | AI Team Representative in a native meeting — Removed | Extension | REP, AST |
| [UF-019](#uf-019) | Standalone current task reporting — Removed | Extension | TSK, AST, REP, ANA |
| [UF-020](#uf-020) | Revocation, role change, and expiry | Foundation and extension | ACL, WS, APR |
| [UF-021](#uf-021) | Meeting outputs and delivery — Phase A | Original assignment with extension | OUT, APR |

## Edge case coverage matrix

| Edge case | Scenario | Related user flows |
| --- | --- | --- |
| [EC-AUTH-001](#ec-auth-001) | Invalid or expired session | [UF-001](#uf-001), [UF-020](#uf-020) |
| [EC-AUTH-002](#ec-auth-002) | Unauthorized resource identifier | [UF-002](#uf-002), [UF-011](#uf-011) |
| [EC-AUTH-003](#ec-auth-003) | Cross-workspace access attempt | [UF-002](#uf-002), [UF-016](#uf-016), [UF-019](#uf-019) |
| [EC-AUTH-004](#ec-auth-004) | Membership revoked during active work | [UF-013](#uf-013), [UF-020](#uf-020) |
| [EC-AUTH-005](#ec-auth-005) | Guest or external grant expires | [UF-004](#uf-004), [UF-020](#uf-020) |
| [EC-AUTH-006](#ec-auth-006) | Removal of the last owner | [UF-003](#uf-003), [UF-020](#uf-020) |
| [EC-REC-001](#ec-rec-001) | Microphone or camera permission denied | [UF-004](#uf-004), [UF-006](#uf-006), [UF-007](#uf-007) |
| [EC-REC-002](#ec-rec-002) | Network disconnection and browser reload | [UF-007](#uf-007) |
| [EC-REC-003](#ec-rec-003) | Duplicate audio chunks after interruption | [UF-007](#uf-007), [UF-009](#uf-009) |
| [EC-REC-004](#ec-rec-004) | Unrecoverable capture gap | [UF-006](#uf-006), [UF-007](#uf-007) |
| [EC-REC-005](#ec-rec-005) | Participant joins or leaves during recording | [UF-004](#uf-004) |
| [EC-REC-006](#ec-rec-006) | Recording consent withdrawn | [UF-004](#uf-004), [UF-005](#uf-005), [UF-006](#uf-006), [UF-007](#uf-007) |
| [EC-REC-007](#ec-rec-007) | Extension popup closes | [UF-006](#uf-006) |
| [EC-REC-008](#ec-rec-008) | External bot admission delayed or denied | [UF-005](#uf-005) |
| [EC-REC-009](#ec-rec-009) | Provider recording failure or duplicate event | [UF-005](#uf-005) |
| [EC-REC-010](#ec-rec-010) | Meeting platform participant names missing, duplicated, or renamed | [UF-005](#uf-005), [UF-011](#uf-011) |
| [EC-MED-001](#ec-med-001) | Unsupported or corrupt file | [UF-008](#uf-008), [UF-009](#uf-009) |
| [EC-MED-002](#ec-med-002) | Interrupted upload | [UF-008](#uf-008) |
| [EC-MED-003](#ec-med-003) | Multi-hour input | [UF-008](#uf-008), [UF-009](#uf-009) |
| [EC-MED-004](#ec-med-004) | Worker crash | [UF-009](#uf-009) |
| [EC-MED-005](#ec-med-005) | Provider timeout or rate limit | [UF-009](#uf-009) |
| [EC-MED-006](#ec-med-006) | Partial transcription failure | [UF-007](#uf-007), [UF-009](#uf-009) |
| [EC-MED-007](#ec-med-007) | Repeated retry or reprocessing request | [UF-009](#uf-009), [UF-012](#uf-012) |
| [EC-MED-008](#ec-med-008) | Timestamp alignment failure | [UF-009](#uf-009), [UF-011](#uf-011) |
| [EC-SPK-001](#ec-spk-001) | Insufficient or clipped enrollment | [UF-010](#uf-010) |
| [EC-SPK-002](#ec-spk-002) | Unknown speaker | [UF-010](#uf-010), [UF-011](#uf-011) |
| [EC-SPK-003](#ec-spk-003) | Low-confidence voice match | [UF-010](#uf-010) |
| [EC-SPK-004](#ec-spk-004) | Overlapping speech | [UF-009](#uf-009), [UF-010](#uf-010), [UF-011](#uf-011) |
| [EC-SPK-005](#ec-spk-005) | Speaker rename or merge | [UF-010](#uf-010), [UF-011](#uf-011) |
| [EC-SPK-006](#ec-spk-006) | Enrollment withdrawn | [UF-010](#uf-010) |
| [EC-AI-001](#ec-ai-001) | Missing or insufficient evidence | [UF-012](#uf-012), [UF-016](#uf-016), [UF-017](#uf-017) |
| [EC-AI-002](#ec-ai-002) | Fabricated quote | [UF-012](#uf-012) |
| [EC-AI-003](#ec-ai-003) | Genuine but insufficient quote | [UF-012](#uf-012) |
| [EC-AI-004](#ec-ai-004) | Conflicting meeting and document evidence | [UF-016](#uf-016), [UF-017](#uf-017) |
| [EC-AI-005](#ec-ai-005) | Transcript edit invalidates findings | [UF-011](#uf-011), [UF-012](#uf-012), [UF-013](#uf-013) |
| [EC-AI-006](#ec-ai-006) | Deleted or inaccessible indexed source | [UF-015](#uf-015), [UF-016](#uf-016), [UF-020](#uf-020) |
| [EC-AI-007](#ec-ai-007) | Prompt injection in transcript or document | [UF-015](#uf-015), [UF-016](#uf-016), [UF-018](#uf-018), [UF-019](#uf-019) |
| [EC-AI-008](#ec-ai-008) | Model or reranking provider failure | [UF-012](#uf-012), [UF-016](#uf-016), [UF-017](#uf-017) |
| [EC-TSK-001](#ec-tsk-001) | Missing or ambiguous owner | [UF-012](#uf-012), [UF-014](#uf-014) |
| [EC-TSK-002](#ec-tsk-002) | Missing deadline | [UF-012](#uf-012), [UF-014](#uf-014), [UF-019](#uf-019) |
| [EC-TSK-003](#ec-tsk-003) | Stale task status | [UF-014](#uf-014), [UF-019](#uf-019) |
| [EC-TSK-004](#ec-tsk-004) | Task provider unavailable | [UF-014](#uf-014), [UF-019](#uf-019) |
| [EC-TSK-005](#ec-tsk-005) | Unauthorized private task query | [UF-002](#uf-002), [UF-019](#uf-019) |
| [EC-TSK-006](#ec-tsk-006) | Task and meeting evidence conflict | [UF-018](#uf-018), [UF-019](#uf-019) |
| [EC-TSK-007](#ec-tsk-007) | Absent teammate with insufficient evidence | [UF-018](#uf-018), [UF-019](#uf-019) |
| [EC-TSK-008](#ec-tsk-008) | Employee impersonation attempt | [UF-018](#uf-018), [UF-019](#uf-019) |
| [EC-VOX-001](#ec-vox-001) | Silence or interrupted question | [UF-017](#uf-017) |
| [EC-VOX-002](#ec-vox-002) | Barge-in during synthesized playback | [UF-017](#uf-017) |
| [EC-VOX-003](#ec-vox-003) | Voice connection lost | [UF-017](#uf-017), [UF-018](#uf-018) |
| [EC-VOX-004](#ec-vox-004) | Unknown or unauthorized listeners | [UF-018](#uf-018) |
| [EC-VOX-005](#ec-vox-005) | Audience changes during response | [UF-018](#uf-018), [UF-020](#uf-020) |
| [EC-VOX-006](#ec-vox-006) | Restricted information requested in shared meeting | [UF-018](#uf-018) |
| [EC-APR-001](#ec-apr-001) | Unauthorized attempt to approve | [UF-013](#uf-013) |
| [EC-APR-002](#ec-apr-002) | Approved proposal edited | [UF-013](#uf-013) |
| [EC-APR-003](#ec-apr-003) | Restart during approval | [UF-013](#uf-013) |
| [EC-APR-004](#ec-apr-004) | Permission revoked before execution | [UF-013](#uf-013), [UF-020](#uf-020) |
| [EC-APR-005](#ec-apr-005) | Repeated execution requests | [UF-013](#uf-013) |
| [EC-APR-006](#ec-apr-006) | External timeout with uncertain outcome | [UF-013](#uf-013) |
| [EC-OUT-001](#ec-out-001) | Recap recipient without meeting access | [UF-021](#uf-021) |
| [EC-OUT-002](#ec-out-002) | TTS or email provider failure | [UF-021](#uf-021) |

## Unresolved product, policy, and integration decisions

| Area | Expected behavior | Decision for review |
| --- | --- | --- |
| Sessions, membership, and sharing | Deny invalid grants and enforce current role and resource access. | Session and invitation expiry, guest identity verification, project permission inheritance, owner transfer and recovery, revocation timing, and sharing after meetings. |
| Consent, retention, and voice profiles | Enforce the applicable consent decision and protect samples and retained media. | Notice, consent evidence, late joins, withdrawal, recording changes, retention and deletion of originals, derivatives, voice data, and provider copies. |
| Capture and recovery | Preserve recoverable audio, disclose unrecoverable gaps, and report supported provider states. | Supported browsers and capture modes, separate native tracks, Attendee state and admission behavior per platform, bot resource limits, reconnect and timeout rules, retry limits, and upload limits. |
| Models, alignment, and retrieval | Report failures, preserve evidence boundaries, and qualify uncertain output. | Quality thresholds, alignment tolerance, overlap scoring, speaker matching, supported languages, provider choices, and acceptable degraded retrieval behavior. Task 04 numeric targets remain provisional. |
| Tasks and approvals (task part removed 2026-11-27) | Read authorized current task data and execute only the exact approved action. Reconcile ambiguous outcomes before retrying. | Task provider and freshness rules, deadline and overdue semantics, designated approvers, approval expiry, permitted corrections, and reconciliation for each integration. |
| Assistant audience and history | Recheck intended listeners before disclosure and on audience changes. | Listener identification, private follow-up experience, voice session recovery, and treatment of saved responses after access changes. External meeting speech remains outside scope unless provider support is confirmed and the capability is approved. |

Verification scenarios are proposals. Use fixtures and mocks for automated regression and failure testing without paid AI calls. Exercise actual capabilities of selected integrations separately in authorized test environments.
