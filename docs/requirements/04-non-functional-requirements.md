# OnMeeting Non-functional Requirements

Task 04 · Requirements & Architecture

## Classification and scope

Source classification records provenance independently of delivery priority. **Original Assignment** requirements preserve the cited baseline. **Essential Foundation** requirements make the baseline or a delivered OnMeeting workflow safe and operable. **Proposed Product Quality** requirements define targets and practices for review. The delivery labels are **Mandatory baseline**, **Required foundation**, and **Proposed** respectively. When a foundation requirement applies only to an extension, it is a condition of delivering that extension. It does not decide MVP inclusion.

Numeric values in the quality target matrix are proposals for review. They are neither assignment thresholds nor measured results. The assignment’s mandatory behavior remains in force while numerical targets are reviewed.

This specification assumes a three-week internship, one documented reference environment, small representative fixtures, and reuse of existing SDKs and tools. Establish baseline measurements before expanding workload or setting capacity commitments. Keep provider selections open where unresolved.

## Traceability and required deliverables

Read this as the quality specification for the [functional requirements](03-functional-requirements.md) and the access boundaries in [Task 02](02-user-roles.md). The [product vision](01-product-vision.md) distinguishes extensions from the baseline. The [original assignment](original-task.md) and [repository instructions](../../AGENTS.md) govern required delivery.

The original assignment (§§ 3, 5, 6, 8) requires a reviewed architecture design pack before implementation, with editable C4 context, container, and component views, sequence diagrams, an ER diagram, LangGraph design diagrams, and written trade-offs. It also requires meaningful Git history, the containerized full-stack application with the named FastAPI backend deliverable, a reproducible Docker Compose stack, automated tests without paid AI calls, an evaluation corpus and quality and latency report, and a README with a demonstration of the core workflows. These obligations remain mandatory. Named technology deliverables and any proposed departures are reviewed in architecture work.

## PERF — Performance

### NFR-PERF-001 — Standard API latency

The system shall keep standard REST operations within the proposed latency envelope in QT-01.

- **Rationale** — Predictable interaction while background work runs.
- **Related functional requirements** — `FR-MTG-004`, `FR-TSK-005`
- **Source classification** — Proposed Product Quality
- **Proposed delivery priority** — Proposed
- **Acceptance criteria** — QT-01 passes for the declared workload.
- **Verification method** — Instrumented API load test.

### NFR-PERF-002 — Streaming and voice responsiveness

> **Partially deferred (2026-11-27).** QT-02 (live microphone partial transcripts) stays in scope. QT-03 and QT-04 follow the deferred live voice Q&A (DEC-016, [ADR-0007](../adr/0007-phase-a-scope-refocus.md)).

The system shall meet the proposed streaming and voice latency envelopes in QT-02 through QT-04.

- **Rationale** — Delays disrupt live conversations.
- **Related functional requirements** — `FR-STT-001`, `FR-AST-001`, `FR-AST-002`
- **Source classification** — Proposed Product Quality
- **Proposed delivery priority** — Proposed
- **Acceptance criteria** — Report each percentile separately and evaluate QT-02 through QT-04.
- **Verification method** — Timestamped browser and audio loopback tests.

### NFR-PERF-003 — Background processing responsiveness

The system shall return control after accepting a processing job without waiting for speech processing to complete.

- **Rationale** — Large jobs should leave the workspace usable.
- **Related functional requirements** — `FR-CAP-002`, `FR-MED-003`, `FR-STT-002`
- **Source classification** — Original Assignment (§ 2.1)
- **Proposed delivery priority** — Mandatory baseline
- **Acceptance criteria** — With a provider response deliberately delayed, submission returns an accessible job status before the provider completes.
- **Verification method** — API and browser integration test with a delayed provider.

### NFR-PERF-004 — Bounded upload and large-file processing

The system shall process multi-hour media within declared worker memory and provider input limits while keeping upload outcomes observable.

- **Rationale** — Large inputs can exhaust memory or exceed provider caps.
- **Related functional requirements** — `FR-CAP-002`, `FR-MED-001`, `FR-MED-002`
- **Source classification** — Original Assignment (§§ 2.1, 5)
- **Proposed delivery priority** — Mandatory baseline
- **Acceptance criteria** — An accepted multi-hour fixture completes without an out-of-memory exit or an oversized provider request. Record peak worker memory, transferred bytes, and elapsed time. Exercise QT-05 as a proposed fixture minimum.
- **Verification method** — Instrumented upload and worker benchmark with long audio and video fixtures.

### NFR-PERF-005 — Output readiness time

The system shall measure and report the time from the end of a recording to the availability of the transcript file, summary, and summary audio.

- **Rationale** — Users expect outputs soon after a meeting ends. Long media and TTS add delay.
- **Related functional requirements** — `FR-CAP-004`, `FR-OUT-001`, `FR-OUT-002`
- **Source classification** — Proposed Product Quality (added 2026-11-27)
- **Proposed delivery priority** — Phase A, measured. No target is approved.
- **Acceptance criteria** — Report median and maximum readiness time by recording length on the reference environment, separating provider import, speech processing, intelligence, and TTS stages.
- **Verification method** — Timed fixture runs with stage timestamps.

## SCALE — Scalability

### NFR-SCALE-001 — Declared concurrent operating envelope

The system shall sustain the declared combination of active users, recording sessions, native rooms and participants, and queued and running jobs on the documented reference environment.

- **Rationale** — Capacity depends on hardware and provider quotas.
- **Related functional requirements** — `FR-MTG-001`, `FR-CAP-001`, `FR-CAP-003`, `FR-MED-003`
- **Source classification** — Proposed Product Quality
- **Proposed delivery priority** — Proposed
- **Acceptance criteria** — A mixed workload at the benchmarked envelope completes with the declared latency and error measurements. Report the observed saturation point and workload composition.
- **Verification method** — Staged mixed-load benchmark.

### NFR-SCALE-002 — Worker concurrency and backpressure

The system shall enforce configured worker concurrency, queue and per-job limits, and signal overload without dropping accepted work.

- **Rationale** — Overload must remain recoverable.
- **Related functional requirements** — `FR-MED-002`, `FR-MED-003`, `FR-MED-004`
- **Source classification** — Essential Foundation
- **Proposed delivery priority** — Required foundation
- **Acceptance criteria** — Under load above configured limits, active workers stay within the configured cap and jobs are visibly queued, deferred, or rejected before acceptance. Accepted jobs reach a recoverable or terminal state.
- **Verification method** — Saturation test with constrained workers and quotas.

## REL — Reliability

### NFR-REL-001 — Reload and disconnect recovery

The system shall recover the same recording after supported browser reloads and disconnects, preserving captured audio and identifying unrecoverable loss.

- **Rationale** — A recording should retain recoverable media and accurately represent gaps.
- **Related functional requirements** — `FR-CAP-001`, `FR-CAP-006`, `FR-STT-003`
- **Source classification** — Original Assignment (§§ 2.1, 5)
- **Proposed delivery priority** — Mandatory baseline
- **Acceptance criteria** — Compare recoverable chunks with a source fixture after interruption. Verify correct order and no duplication. Audio never captured is not reconstructed, and missing intervals are disclosed with their known extent.
- **Verification method** — Browser fault injection with offline, reload, and permission-loss cases.

### NFR-REL-002 — Bounded retries and timeouts

The system shall bound retry attempts and waiting time for jobs and integration calls and distinguish retryable from terminal failures.

- **Rationale** — An unavailable integration must not stall the queue indefinitely.
- **Related functional requirements** — `FR-CAP-004`, `FR-MED-004`, `FR-STT-003`, `FR-APR-003`
- **Source classification** — Essential Foundation
- **Proposed delivery priority** — Required foundation
- **Acceptance criteria** — Injected timeouts, transient failures, and permanent failures follow the configured bounds and leave a visible terminal or recoverable state.
- **Verification method** — Fault injection with controllable provider responses.

### NFR-REL-003 — Graceful provider degradation

The system shall keep already authorized artifacts available during isolated provider failures and identify the unavailable capability.

- **Rationale** — A single provider outage should not hide unrelated work.
- **Related functional requirements** — `FR-MED-003`, `FR-STT-003`, `FR-TSK-006`, `FR-AST-004`
- **Source classification** — Essential Foundation
- **Proposed delivery priority** — Required foundation
- **Acceptance criteria** — During speech, AI, or task-provider outages, unaffected artifacts remain accessible. Failed features expose actionable status and do not fabricate results or current task data.
- **Verification method** — Outage simulation with independent provider failures.

## DUR — Data Durability

### NFR-DUR-001 — Original media integrity

The system shall preserve the original uploaded audio or video and finalized original capture independently of derived assets and verify integrity after reprocessing.

- **Rationale** — Original media anchors playback and evidence.
- **Related functional requirements** — `FR-CAP-001`, `FR-CAP-002`, `FR-MED-001`, `FR-MED-004`
- **Source classification** — Original Assignment (§§ 2.1, 5)
- **Proposed delivery priority** — Mandatory baseline
- **Acceptance criteria** — Compare the original’s byte checksum before and after processing and a worker restart. A deliberately corrupted test copy is detected before successful playback or reuse.
- **Verification method** — Media integrity and restart test.

### NFR-DUR-002 — Durable job and approval state

The system shall retain enough state across restarts to resume or safely retry processing and recover pending and decided approvals.

- **Rationale** — Persisted state prevents loss and unintended execution.
- **Related functional requirements** — `FR-MED-003`, `FR-MED-004`, `FR-APR-001`, `FR-APR-002`
- **Source classification** — Original Assignment (§§ 2.1, 5)
- **Proposed delivery priority** — Mandatory baseline
- **Acceptance criteria** — Restart services mid-job and at pending, approved, and rejected states. Recover the recorded outcome, resume or retry safely, and execute no pending or rejected action.
- **Verification method** — Process termination and restart tests.

### NFR-DUR-003 — Backup and restore readiness

The system shall provide a documented backup and recovery procedure for persistent records, authorized relationships, and original media.

- **Rationale** — A documented restore exercise establishes recovery expectations.
- **Related functional requirements** — `FR-MED-001`, `FR-MED-003`, `FR-APR-002`
- **Source classification** — Proposed Product Quality
- **Proposed delivery priority** — Proposed
- **Acceptance criteria** — Restore a representative backup into an isolated environment and confirm sample media checksums, access boundaries, job states, and approval records. Record recovery duration and recovery point without assigning unapproved limits.
- **Verification method** — Isolated restore drill and evidence review.

## SEC — Security

### NFR-SEC-001 — Authenticated sessions and identity

The system shall enforce authenticated identity and current session validity on protected operations.

- **Rationale** — Server-verified identity is necessary for isolation.
- **Related functional requirements** — `FR-AUTH-002`, `FR-AUTH-003`
- **Source classification** — Essential Foundation
- **Proposed delivery priority** — Required foundation
- **Acceptance criteria** — Invalid, expired, logged-out, or altered credentials fail protected API and live-connection tests. Client-provided identity does not change the acting user.
- **Verification method** — API and session security tests.

### NFR-SEC-002 — Workspace and resource isolation

> **Updated (2026-11-28, [ADR-0010](../adr/0010-simplified-workspaces-and-roles.md)).** Personal workspaces and project-scoped permissions no longer exist. Isolation is enforced by workspace membership: a single-member workspace is the user boundary, and a shared workspace is the team boundary.

The system shall enforce resource and workspace boundaries for direct and derived access, including personal workspaces and project-scoped permissions.

- **Rationale** — An authorized role in one workspace grants no access to another user’s private resources.
- **Related functional requirements** — `FR-WS-001`, `FR-ACL-001`, `FR-ACL-002`, `FR-ACL-003`, `FR-RAG-003`
- **Source classification** — Original Assignment (§§ 2.4, 5, 6)
- **Proposed delivery priority** — Mandatory baseline
- **Acceptance criteria** — Denied tests cover media, search, citations, reports, artifacts, and caches. Evaluate QT-10 on this defined suite.
- **Verification method** — Multi-tenant negative and positive authorization tests.

### NFR-SEC-003 — Privileged access and revalidation

The system shall revalidate roles, resource grants, and approvals at access, delivery, and execution, including for scoped external participants.

- **Rationale** — Revocation and role changes must constrain queued and active work.
- **Related functional requirements** — `FR-ACL-002`, `FR-ACL-004`, `FR-ACL-005`, `FR-APR-003`
- **Source classification** — Essential Foundation
- **Proposed delivery priority** — Required foundation
- **Acceptance criteria** — Revoked roles, expired grants, and invalidated approvals deny affected access and prevent queued side effects at the next applicable decision point.
- **Verification method** — Role, session, and approval change tests.

### NFR-SEC-004 — Media and credential protection

The system shall deliver protected media through authorized access and keep credentials and internal storage paths out of client responses and diagnostic output.

- **Rationale** — Raw credentials bypass application authorization.
- **Related functional requirements** — `FR-ACL-001`, `FR-ACL-006`, `FR-TRN-001`
- **Source classification** — Original Assignment (§ 5)
- **Proposed delivery priority** — Mandatory baseline
- **Acceptance criteria** — An expired or unauthorized media request fails. Authorized playback works without disclosing credentials or internal paths. Secret scan finds no seeded credential in captured outputs.
- **Verification method** — Media access tests and output inspection.

### NFR-SEC-005 — Webhook authenticity and scope

The system shall verify incoming provider events using the approved provider mechanism and scope processing to authenticated, authorized requests.

- **Rationale** — Forged or replayed events can attach media to the wrong workspace.
- **Related functional requirements** — `FR-ACL-006`, `FR-CAP-004`
- **Source classification** — Essential Foundation
- **Proposed delivery priority** — Required foundation
- **Acceptance criteria** — Forged, unmatched, and replayed events cannot create unauthorized or duplicate artifacts. A verified matching event updates only its intended capture. For the primary meeting bot provider (Attendee), this covers `X-Webhook-Signature` verification and deduplication by delivery `idempotency_key`.
- **Verification method** — Integration security tests with provider fixtures.

### NFR-SEC-006 — AI tool authorization and injection resistance

The system shall enforce backend authorization before private retrieval, model disclosure, and tool execution, treating user and retrieved text as untrusted data.

- **Rationale** — Model behavior cannot substitute for permission checks.
- **Related functional requirements** — `FR-ACL-005`, `FR-RAG-003`, `FR-AST-004`, `FR-APR-003`
- **Source classification** — Essential Foundation
- **Proposed delivery priority** — Required foundation
- **Acceptance criteria** — Direct and indirect injection fixtures trigger no unauthorized tool call, private disclosure, or side effect. A permitted control operation still works.
- **Verification method** — Adversarial fixtures and inspection of tool and provider calls.

## PRIV — Privacy

### NFR-PRIV-001 — Consent enforcement

The system shall apply the approved recording consent rules consistently across capture methods.

- **Rationale** — Recording requires meaningful enforcement of the policy ultimately selected.
- **Related functional requirements** — `FR-CAP-001`, `FR-CAP-003`, `FR-CAP-004`, `FR-CAP-005`, `FR-CAP-006`
- **Source classification** — Essential Foundation
- **Proposed delivery priority** — Required foundation
- **Acceptance criteria** — In policy fixtures, denied or missing required consent blocks capture, and withdrawal and late joins trigger the configured behavior. Record the policy version used for tests.
- **Verification method** — Policy-driven integration and UI tests.

### NFR-PRIV-002 — Voice profiles and private personal tasks

> **Partially removed (2026-11-27).** The personal-task part is removed with the Tasks module ([ADR-0007](../adr/0007-phase-a-scope-refocus.md)). The voice profile protection remains in force.

The system shall restrict voice profiles to their authorized use and exclude personal tasks from team outputs and derived aggregates.

- **Rationale** — Biometric data and private tasks must remain private.
- **Related functional requirements** — `FR-WS-001`, `FR-SPK-002`, `FR-TSK-001`, `FR-AST-004`
- **Source classification** — Essential Foundation
- **Proposed delivery priority** — Required foundation
- **Acceptance criteria** — A team admin cannot fetch another user’s voice sample or derived profile. Personal tasks appear in none of the team report details, counts, or citations.
- **Verification method** — Negative authorization and report fixture tests.

### NFR-PRIV-003 — External AI disclosure boundaries

The system shall limit externally processed inputs to authorized content and fields permitted under the approved processing policy.

- **Rationale** — Provider requests can disclose information beyond an intended audience.
- **Related functional requirements** — `FR-ACL-006`, `FR-RAG-003`, `FR-AST-004`, `FR-REP-003`
- **Source classification** — Essential Foundation
- **Proposed delivery priority** — Required foundation
- **Acceptance criteria** — Captured provider payloads contain only approved fields and permitted sources. Forbidden content is blocked before transmission.
- **Verification method** — Provider boundary tests with a recording mock.

### NFR-PRIV-004 — Retention and deletion enforcement

The system shall apply approved retention and deletion rules to sources, derived data, and applicable backup and integration copies.

- **Rationale** — Deleted material can otherwise remain discoverable in indexes and answers.
- **Related functional requirements** — `FR-DOC-002`, `FR-TRN-003`, `FR-AST-005`
- **Source classification** — Essential Foundation
- **Proposed delivery priority** — Required foundation
- **Acceptance criteria** — A deletion or expiry fixture removes access to the source and its cached or indexed content. Verify removal or expiry of copies according to the approved schedule.
- **Verification method** — Lifecycle tests and storage and index inspection.

### NFR-PRIV-005 — Shared voice audience privacy

> **Deferred to Phase B (2026-11-27).** Native LiveKit meetings come after Phase A is finished and reviewed ([ADR-0007](../adr/0007-phase-a-scope-refocus.md)). Phase A must not block this requirement.

The system shall authorize shared voice content for all intended listeners before retrieval and playback and reassess access on audience change.

- **Rationale** — Spoken responses can disclose data beyond the requester’s permissions.
- **Related functional requirements** — `FR-REP-001`, `FR-REP-003`
- **Source classification** — Essential Foundation
- **Proposed delivery priority** — Required foundation
- **Acceptance criteria** — Restricted evidence is absent from the model request and shared audio when a listener lacks access. Unknown or newly unauthorized audiences cause output to be withheld or stopped.
- **Verification method** — Multi-participant test with simulated audience changes.

### NFR-PRIV-006 — Recap email disclosure boundaries

The system shall limit recap email content and recipients to what the approved disclosure policy allows, and keep protected outputs behind authorized links by default.

- **Rationale** — Email leaves OnMeeting's access control.
- **Related functional requirements** — `FR-OUT-004`, `FR-APR-001`, `FR-APR-003`
- **Source classification** — Essential Foundation (added 2026-11-27)
- **Proposed delivery priority** — Phase A
- **Acceptance criteria** — The approver sees every recipient, including external addresses. Attachments are sent only if the policy allows them. Default emails contain sign-in links rather than files. Seeded secrets and storage paths never appear in emails.
- **Verification method** — Mock email sender inspection and policy fixture tests.

## AIQ — AI Quality and Evaluation

### NFR-AIQ-001 — Representative evaluation set

The system shall support repeatable evaluation using a reviewed multi-speaker corpus, reference transcripts and speaker timelines, labeled findings, and reference questions with relevant passages.

- **Rationale** — Quality measurements need comparable reference evidence.
- **Related functional requirements** — `FR-STT-002`, `FR-SPK-001`, `FR-INT-001`, `FR-RAG-001`, `FR-AST-001`
- **Source classification** — Original Assignment (§ 6)
- **Proposed delivery priority** — Mandatory baseline
- **Acceptance criteria** — Version the corpus and questions and record sample counts, speaker overlap, audio conditions, languages represented, and labeling rules. Separate tuning and reporting examples.
- **Verification method** — Corpus and reproducibility review.

### NFR-AIQ-002 — Speech and diarization measurement

The system shall measure word error rate and diarization error rate against reviewed references.

- **Rationale** — Speech errors affect navigation, attribution, and extraction.
- **Related functional requirements** — `FR-STT-001`, `FR-STT-002`, `FR-SPK-001`
- **Source classification** — Original Assignment (§ 6)
- **Proposed delivery priority** — Mandatory baseline
- **Acceptance criteria** — Report WER as substitutions, deletions, and insertions divided by reference words. Report DER as missed, false alarm, and confused speaker time divided by reference speaker time. Declare text normalization, overlap scoring, and diarization collar.
- **Verification method** — Run scoring over versioned reference fixtures.

### NFR-AIQ-003 — Speaker matching and unknown rejection

The system shall measure enrolled-speaker identification and unknown-speaker rejection at candidate thresholds.

- **Rationale** — False matches can attribute statements to the wrong person.
- **Related functional requirements** — `FR-SPK-002`
- **Source classification** — Proposed Product Quality
- **Proposed delivery priority** — Proposed
- **Acceptance criteria** — Report correct identification, enrolled-speaker misses, and false acceptance of unknown speakers on held-out enrolled and unknown samples. Record test conditions and thresholds used.
- **Verification method** — Held-out matching benchmark and threshold sweep.

### NFR-AIQ-004 — Global timestamp alignment

The system shall measure timestamp drift against manually labeled source anchors, including segment boundaries and late recording intervals.

- **Rationale** — Accurate alignment makes citations and playback usable.
- **Related functional requirements** — `FR-MED-002`, `FR-STT-002`, `FR-TRN-001`
- **Source classification** — Original Assignment (§§ 2.1, 5, 6)
- **Proposed delivery priority** — Mandatory baseline
- **Acceptance criteria** — Compute absolute error on declared anchors and report median, p95, and largest observed errors. Evaluate the proposed QT-06 threshold separately.
- **Verification method** — Long recording alignment benchmark.

### NFR-AIQ-005 — Extraction precision and recall

The system shall measure decision and action-item extraction against reviewed annotations and report precision and recall.

- **Rationale** — Both false commitments and missing commitments affect follow-up.
- **Related functional requirements** — `FR-INT-001`, `FR-INT-002`, `FR-INT-003`
- **Source classification** — Original Assignment (§§ 2.3, 6)
- **Proposed delivery priority** — Mandatory baseline
- **Acceptance criteria** — Report true positives, false positives, false negatives, precision and recall by category using a documented matching rubric. Evaluate QT-07 as a proposed precision threshold.
- **Verification method** — Human-labeled extraction benchmark.

### NFR-AIQ-006 — Quote and semantic evidence verification

The system shall verify quote existence and semantic support before confirming decisions or action items and measure verification coverage.

- **Rationale** — A real quote can still be used to justify an unsupported claim.
- **Related functional requirements** — `FR-INT-001`, `FR-INT-002`
- **Source classification** — Original Assignment (§§ 2.3, 5, 6)
- **Proposed delivery priority** — Mandatory baseline
- **Acceptance criteria** — Test exact and normalized quotes, absent quotes, wrong speakers, genuine but insufficient quotes, and tentative wording. Report gate coverage and human-reviewed semantic errors separately. Evaluate QT-08.
- **Verification method** — Verification workflow tests and human evidence audit.

### NFR-AIQ-007 — Retrieval quality with and without reranking

The system shall measure Recall@k on a fixed question set before and after reranking with equivalent authorized candidates and filters.

- **Rationale** — Measurement shows whether reranking improves retrieval.
- **Related functional requirements** — `FR-RAG-001`, `FR-RAG-002`, `FR-RAG-003`
- **Source classification** — Original Assignment (§§ 2.4, 6)
- **Proposed delivery priority** — Mandatory baseline
- **Acceptance criteria** — Report macro Recall@k for declared k values, including 10, under both variants, candidate depth, and sample count. Evaluate QT-09 on the proposed final configuration.
- **Verification method** — Repeatable retrieval benchmark.

### NFR-AIQ-008 — Answer grounding, citations, and uncertainty

The system shall measure answer support and citation accuracy and verify uncertainty handling on unsupported questions.

- **Rationale** — Fluent answers can misrepresent weak evidence.
- **Related functional requirements** — `FR-RAG-004`, `FR-AST-001`, `FR-AST-006`
- **Source classification** — Original Assignment (§§ 1, 2.4)
- **Proposed delivery priority** — Mandatory baseline
- **Acceptance criteria** — Report supported factual claims divided by factual claims reviewed and correct citations divided by citations reviewed. Unsupported and conflicting controls must identify uncertainty without presenting the unsupported claim as fact.
- **Verification method** — Human rubric review plus citation navigation tests.

### NFR-AIQ-009 — Voice latency evaluation

> **Removed from current scope (2026-11-28, developer decision).** Live voice Q&A is no longer planned for now. This remains a recorded deviation from original-task §2.4, §6, and §8.6 (DEC-016, closed). It may return later through a new decision. `FR-AST-007` keeps the text-to-speech part.

> **Deferred (2026-11-27).** Live voice Q&A is deferred to a later phase ([ADR-0007](../adr/0007-phase-a-scope-refocus.md)). This is a deviation from original-task §2.4 and §8.6, and written mentor approval is pending (DEC-016). Until approval, the voice latency part of the original §6 evaluation is not covered.

The system shall measure and report voice turn latency on representative answerable questions.

- **Rationale** — Real-time usability depends on end-to-end latency.
- **Related functional requirements** — `FR-AST-001`, `FR-AST-002`
- **Source classification** — Original Assignment (§ 6)
- **Proposed delivery priority** — Mandatory baseline
- **Acceptance criteria** — Report sample count, percentiles, failures, and environment for the QT-03 boundary. Measure interruptions separately under QT-04.
- **Verification method** — Instrumented audio loopback benchmark.

### NFR-AIQ-010 — Task report freshness

> **Removed (2026-11-27).** The Tasks module was removed after mentor review ([ADR-0007](../adr/0007-phase-a-scope-refocus.md)). The text below is kept for traceability.

The system shall verify freshness and permission scope of task data shown as current.

- **Rationale** — Indexed or cached task status can mislead users.
- **Related functional requirements** — `FR-TSK-006`, `FR-AST-004`, `FR-REP-002`, `FR-ANA-002`
- **Source classification** — Essential Foundation
- **Proposed delivery priority** — Required foundation
- **Acceptance criteria** — A report reflects a known provider update once available through its authorized read path. If freshness cannot be established, the report discloses that or omits the data. Record source read and update times where available.
- **Verification method** — Task-provider fixtures with updates and outage cases.

### NFR-AIQ-011 — Summary audio fidelity

The system shall verify that summary audio speaks the stored summary text and report intelligibility on a reviewed sample.

- **Rationale** — The audio must not say something different from the reviewed text.
- **Related functional requirements** — `FR-OUT-002`, `FR-INT-002`
- **Source classification** — Proposed Product Quality (added 2026-11-27)
- **Proposed delivery priority** — Phase A, measured. No target is approved.
- **Acceptance criteria** — For a sample of summaries in the supported languages, transcribe the generated audio and report the word error rate against the stored text, plus a human intelligibility rating. Report languages where quality is insufficient.
- **Verification method** — Automated round-trip check on fixtures and a human-reviewed sample.

## CONS — Data Consistency

### NFR-CONS-001 — Idempotent media and transcript processing

The system shall ensure retries and reprocessing do not duplicate effective transcript chunks or action items.

- **Rationale** — Processing can be retried after partial failure.
- **Related functional requirements** — `FR-MED-004`, `FR-STT-003`
- **Source classification** — Original Assignment (§§ 5, 6)
- **Proposed delivery priority** — Mandatory baseline
- **Acceptance criteria** — Sequential, concurrent, and crash-recovery replays leave a single effective set for the tested processing input, while preserving the original recording.
- **Verification method** — Concurrency and restart tests.

### NFR-CONS-002 — Revision and freshness consistency

> **Partially removed (2026-11-27).** Task freshness is removed with the Tasks module ([ADR-0007](../adr/0007-phase-a-scope-refocus.md)). Consistency of search metadata, citations, finding status, and output files with source revisions remains in force.

The system shall keep search metadata, citations, finding status, and task freshness consistent with source revisions.

- **Rationale** — Stale derived content can mislead reviewers.
- **Related functional requirements** — `FR-SPK-003`, `FR-TRN-003`, `FR-TSK-006`, `FR-AST-004`
- **Source classification** — Essential Foundation
- **Proposed delivery priority** — Required foundation
- **Acceptance criteria** — After editing or renaming a speaker, affected search metadata updates and findings become stale or are reverified. Prior approved actions remain unchanged. Stale task records are not labeled current.
- **Verification method** — Edit-to-search and task freshness integration tests.

### NFR-CONS-003 — Approval and external execution consistency

The system shall bind execution to the approved action version and prevent duplicate external effects under supported retry and recovery paths.

- **Rationale** — An approval must correspond to exactly the proposed side effect.
- **Related functional requirements** — `FR-TSK-003`, `FR-APR-001`, `FR-APR-002`, `FR-APR-003`
- **Source classification** — Essential Foundation
- **Proposed delivery priority** — Required foundation
- **Acceptance criteria** — Edited, rejected, or revoked actions cannot execute under stale approvals. Evaluate QT-11, including ambiguous completion. When safe confirmation is unavailable, preserve pending reconciliation and avoid an unsafe repeat.
- **Verification method** — Concurrent and crash-recovery tests with a recording integration stub.

## OBS — Observability

### NFR-OBS-001 — Operational logs, correlation, and job status

The system shall make job transitions and failures traceable through structured logs and correlation identifiers without unnecessary sensitive content.

- **Rationale** — Operators need to diagnose failures without exposing source data.
- **Related functional requirements** — `FR-CAP-004`, `FR-MED-003`, `FR-STT-003`, `FR-APR-002`
- **Source classification** — Essential Foundation
- **Proposed delivery priority** — Required foundation
- **Acceptance criteria** — Trace a capture through ingestion, worker processing, and failure handling using its correlation identifier. User-visible status matches job state. Seeded secrets, private transcript text, and voice samples are absent from default logs.
- **Verification method** — Log inspection and injected job failure test.

### NFR-OBS-002 — Performance, provider usage, and AI workflow traces

The system shall record metrics for request and provider latency, queue depth, error counts, usage, and AI workflow transitions with privacy-preserving trace metadata.

- **Rationale** — Metrics support benchmarking and identify expensive or failing stages.
- **Related functional requirements** — `FR-MED-003`, `FR-AST-001`, `FR-AST-004`, `FR-APR-003`
- **Source classification** — Proposed Product Quality
- **Proposed delivery priority** — Proposed
- **Acceptance criteria** — A scripted run emits counters, timings, and linked stage trace events, including provider failure and approval pause. Verify redaction against seeded test inputs.
- **Verification method** — Telemetry inspection under success and failure workloads.

## MAINT — Maintainability

### NFR-MAINT-001 — Modular integrations and replaceable providers

The system shall support separately testable capture, processing, and provider integrations through documented service boundaries.

- **Rationale** — A modular design keeps provider changes manageable during the internship.
- **Related functional requirements** — `FR-CAP-004`, `FR-CAP-005`, `FR-TSK-004`, `FR-AST-001`
- **Source classification** — Proposed Product Quality
- **Proposed delivery priority** — Proposed
- **Acceptance criteria** — Review documented responsibilities and demonstrate an integration test replacing a provider with a mock without changing the calling workflow.
- **Verification method** — Architecture review and provider substitution test.

### NFR-MAINT-002 — Configuration, documentation, and code quality

The system shall keep runtime settings documented and externalized and support documented build, lint, and test checks.

- **Rationale** — Consistent configuration and checks reduce setup and maintenance effort.
- **Related functional requirements** — Applies across modules
- **Source classification** — Proposed Product Quality
- **Proposed delivery priority** — Proposed
- **Acceptance criteria** — Run the documented checks on a clean checkout. Changing a supported setting requires no source edit, and invalid required settings produce a clear diagnostic.
- **Verification method** — Clean checkout and configuration review.

## PORT — Portability and Reproducibility

### NFR-PORT-001 — Reproducible Docker Compose environment

The system shall start the documented containerized local stack through Docker Compose with reproducible setup and core workflows.

- **Rationale** — Reviewers need a repeatable local demonstration.
- **Related functional requirements** — `FR-MED-003`, `FR-DOC-001`, `FR-AST-001`
- **Source classification** — Original Assignment (§§ 5, 8)
- **Proposed delivery priority** — Mandatory baseline
- **Acceptance criteria** — On a clean supported host, follow the README to start the required services and exercise core capture, long processing, speaker labeling, verified action items, and cited voice Q&A flows.
- **Verification method** — Clean-host startup and demo walkthrough.

### NFR-PORT-002 — Environment settings, migrations, and prerequisites

The system shall support environment-based configuration, repeatable database migrations, and documented prerequisites for real integrations.

- **Rationale** — A clean setup and upgrade must preserve usable state.
- **Related functional requirements** — `FR-MED-003`, `FR-ACL-006`, `FR-APR-002`
- **Source classification** — Essential Foundation
- **Proposed delivery priority** — Required foundation
- **Acceptance criteria** — Initialize an empty database, migrate a fixture from the supported prior version, and confirm sample jobs and approvals remain readable. Missing optional integration settings disable only dependent features and are documented.
- **Verification method** — Configuration, migration, and startup tests.

## TEST — Testability

### NFR-TEST-001 — Automated tests without paid AI calls

The system shall support unit, API, integration, end-to-end, security, and AI evaluation regression tests without paid AI calls.

- **Rationale** — Repeatable checks are necessary for reliable delivery.
- **Related functional requirements** — `FR-MED-001`, `FR-MED-002`, `FR-SPK-002`, `FR-INT-002`, `FR-ACL-001`, `FR-STT-001`, `FR-MED-004`
- **Source classification** — Original Assignment (§§ 6, 8)
- **Proposed delivery priority** — Mandatory baseline
- **Acceptance criteria** — Run documented test suites with provider network access disabled. Verify coverage of validation, timestamps, speaker thresholds, verification, authorization, WebSocket recovery, retry and idempotency, and mocked end-to-end processing.
- **Verification method** — Suite execution with blocked external calls and coverage review.

### NFR-TEST-002 — Real-provider acceptance separation

The system shall support distinct mocked regression tests and real-provider acceptance runs for included integrations.

- **Rationale** — Mocks validate contracts and failure handling without proving provider behavior.
- **Related functional requirements** — `FR-MTG-001`, `FR-CAP-003`, `FR-CAP-004`, `FR-CAP-005`, `FR-TSK-004`
- **Source classification** — Proposed Product Quality
- **Proposed delivery priority** — Proposed
- **Acceptance criteria** — Each included real integration has a documented authorized test environment, supported capability checklist, and recorded end-to-end result. Mock outcomes are labeled separately.
- **Verification method** — Provider acceptance walkthrough and test evidence review.

## UX — Usability and Accessibility

### NFR-UX-001 — Recording and failure feedback

The system shall make recording state, interruptions, progress, and actionable failures visible during the relevant workflow.

- **Rationale** — Users need to know whether capture and processing are still active.
- **Related functional requirements** — `FR-CAP-001`, `FR-CAP-002`, `FR-CAP-006`, `FR-MED-003`
- **Source classification** — Essential Foundation
- **Proposed delivery priority** — Required foundation
- **Acceptance criteria** — Representative success, cancel, permission-denied, disconnect, and failure scripts expose the correct state and a recovery action where applicable.
- **Verification method** — Browser scenario testing.

### NFR-UX-002 — Accessible and responsive workspace controls

The system shall keep media navigation, recording and voice controls, and primary transcript actions operable using a keyboard on supported viewport sizes.

- **Rationale** — Core workflows need accessible controls with understandable feedback.
- **Related functional requirements** — `FR-TRN-001`, `FR-TRN-002`, `FR-AST-001`, `FR-AST-002`
- **Source classification** — Proposed Product Quality
- **Proposed delivery priority** — Proposed
- **Acceptance criteria** — At agreed small and desktop viewports, keyboard users can start and stop applicable media or voice actions, seek from a transcript line, and observe visible focus and labeled control states. Verify synchronization under QT-06.
- **Verification method** — Manual keyboard and responsive browser check with accessibility inspection.

## INT — Interoperability

### NFR-INT-001 — Capture integration boundaries

The system shall validate media ownership, supported events, and destination workspace at integration boundaries for LiveKit, the meeting bot provider (Attendee as primary), and the Chrome extension.

- **Rationale** — Capture sources expose different capabilities and may fail independently.
- **Related functional requirements** — `FR-ACL-006`, `FR-MTG-001`, `FR-CAP-003`, `FR-CAP-004`, `FR-CAP-005`, `FR-CAP-007`
- **Source classification** — Proposed Product Quality
- **Proposed delivery priority** — Proposed
- **Acceptance criteria** — Supported fixtures from all three integrations enter the shared workflow. Unsupported operations are identified and unauthorized events cannot attach media. Meeting bot capabilities are accepted per validated platform and deployment mode.
- **Verification method** — Contract tests plus documented real integration checks.

### NFR-INT-002 — Task and AI provider boundaries

> **Partially removed (2026-11-27).** Task providers are removed ([ADR-0007](../adr/0007-phase-a-scope-refocus.md)). The AI provider boundary remains in force and also applies to the email provider ([ADR-0009](../adr/0009-output-delivery.md)).

The system shall isolate task and AI providers behind documented inputs, outputs, error semantics, and authorization boundaries.

- **Rationale** — Provider selection and replacement should not widen access or change workflow guarantees.
- **Related functional requirements** — `FR-TSK-004`, `FR-TSK-006`, `FR-AST-001`, `FR-AST-004`
- **Source classification** — Proposed Product Quality
- **Proposed delivery priority** — Proposed
- **Acceptance criteria** — A mock task provider and a mock AI provider can each run through their integration tests. Validation covers permission rejection, timeout, unsupported capabilities, and task freshness.
- **Verification method** — Contract and provider substitution tests.

## COST — Cost and Resource Efficiency

### NFR-COST-001 — Bounded AI requests and usage

The system shall enforce configurable request, token, workflow step, and timeout budgets and record usage per workflow and provider.

- **Rationale** — Bounded workflows avoid uncontrolled usage.
- **Related functional requirements** — `FR-INT-002`, `FR-RAG-001`, `FR-AST-001`, `FR-AST-004`
- **Source classification** — Proposed Product Quality
- **Proposed delivery priority** — Proposed
- **Acceptance criteria** — Under a deliberately small test budget, workflows stop or return a clear limited result at the configured boundary. Usage records match the mocked provider calls and reported tokens.
- **Verification method** — Budget exhaustion and usage reconciliation tests.

### NFR-COST-002 — Controlled media resource usage

The system shall apply configurable media size, processing time, concurrency, and temporary storage limits and clean up temporary artifacts.

- **Rationale** — Long recordings must fit the available infrastructure.
- **Related functional requirements** — `FR-CAP-002`, `FR-MED-002`, `FR-MED-003`, `FR-MED-004`
- **Source classification** — Proposed Product Quality
- **Proposed delivery priority** — Proposed
- **Acceptance criteria** — Oversized or over-budget jobs exit with an actionable status. Successful, canceled, and failed fixture runs release temporary artifacts according to configured cleanup rules. Record peak memory and scratch storage during QT-05.
- **Verification method** — Resource-constrained worker and cleanup tests.

## Consolidated quality target matrix

All thresholds below are **proposed**. For latency, report elapsed wall-clock time and p95 over completed samples, alongside sample count, timeouts, failures, and exclusions. Record the environment, provider versions, connection conditions, and offered load. Missing output is a failure or a separately reported timeout. Declare those rules before measurement.

| Target | Proposed value | Measurement boundary and representative workload | Verification and assumptions |
| --- | --- | --- | --- |
| QT-01 · Standard REST latency | p95 ≤ 500 ms | From receipt at the API boundary to response completion. Exercise authenticated workspace, meeting-history, and task or document metadata reads and representative standard writes with seeded records and concurrent sessions. Exclude asynchronous job runtime and operations requiring external providers. | Load-test the declared local reference environment. Report workload mix and warm-up separately. Capacity and dataset size remain open. |
| QT-02 · Partial transcription | p95 ≤ 2 s | From the end of a labeled spoken phrase entering capture to the first visible matching partial transcript. Use live browser streaming replay with short and long phrases, pauses, and multiple speakers under declared network conditions. | Correlate browser audio and UI events. Report provider and network timing where available and count phrases with no matching partial. |
| QT-03 · Voice response start | p95 ≤ 3 s | From end of the spoken question to first audible answer audio, including endpoint detection, speech recognition, retrieval, generation, synthesis, and playback. Use answerable cross-meeting and document questions over authorized sources. | Instrument question and playback audio in the reference setup. Declare provider and warm-up conditions and report failures. Task-tool and native-meeting voice paths can be measured separately. |
| QT-04 · Barge-in | p95 ≤ 500 ms | From the onset of interrupting speech at capture to the last audible sample from the interrupted response. Interrupt at different points during active playback. | Use a timestamped audio loopback fixture and report failed interrupts and background noise conditions. |
| QT-05 · Multi-hour fixture | At least 3 hours | Duration of an accepted long recording from the media timeline. Exercise upload, audio preparation, segmentation, speech processing, and playback. Include an audio or video fixture that exceeds a single provider request limit. | Record elapsed time, peak memory, scratch space, provider request sizes, and completion. Three hours is a proposed fixture minimum, with supported limits subject to benchmarking. |
| QT-06 · Timestamp alignment | p95 absolute error ≤ 1 s | Absolute difference between reconstructed global timestamps and reviewed media anchors at the beginning, near segment boundaries, and late in long recordings. | Score fixed anchors on the shared media timeline, including QT-05. Publish anchor count and distribution. |
| QT-07 · Extraction precision | ≥ 90% | True positives divided by all predicted items under a documented matching rubric. Score decisions and action items separately on labeled multi-speaker meetings containing commitments, proposals, and distractors. | Audit held-out outputs against references and report denominators and recall as well. An empty prediction set has undefined precision. |
| QT-08 · Evidence verification coverage | 100% of confirmed decisions and action items pass the defined verification process | Confirmed items with recorded quote-existence and semantic-verification passes divided by all confirmed decisions and action items. Include valid, fabricated, unauthorized, ambiguous, and genuine but misleading evidence. | Inspect persisted states and audit sampled semantic correctness separately. Include known valid positives so an empty confirmed set cannot satisfy the test. The verification gate itself remains mandatory under the assignment. |
| QT-09 · Retrieval quality | Recall@10 ≥ 85% | Mean per-question fraction of labeled relevant authorized passages found in the top 10. Use cross-meeting and document questions with speaker, date, project, and source filters. | Score the proposed final retrieval configuration and report the same measure with and without reranking over equivalent candidates. Questions with no relevant passages are evaluated separately. |
| QT-10 · Cross-workspace leakage | Zero in the defined security tests | Count unauthorized disclosures across seeded personal and team workspaces in API responses, media, indexes, citations, caches, AI inputs and outputs, and reports. Exercise wrong-workspace IDs and revoked permissions. | Run positive and negative security controls. Zero is a test-suite acceptance target. The underlying isolation requirement remains mandatory. |
| QT-11 · Duplicate external effects | Zero in the defined retry and idempotency tests | Count effects beyond one per approved action under concurrent submissions, retry, restart, and timeout after provider acceptance. | Compare the action ledger and recording integration stub. Include an ambiguous response case that remains pending reconciliation if safe confirmation is unavailable. Report real-provider behavior separately when applicable. |

## Evaluation methodology

1. **Freeze inputs and scoring.** Version the multi-speaker corpus and reference questions. Include long recordings, different speakers and audio conditions, overlaps, unknown speakers, and project documents. Use consented or synthetic evaluation material. Define ground-truth timestamps, task and decision labels, evidence spans, and relevant retrieved passages before scoring.
2. **Separate tuning and evaluation.** Reserve held-out recordings and questions. Record corpus composition, acceptance scenarios, metric denominators, normalization, and reviewer rules. Compare configurations on the same references and record disagreements in human judgment.
3. **Declare the run envelope.** Document application and model configuration, hardware, concurrency, provider conditions, dataset size, and timeout rules. Use the same workload for comparative performance runs, log resource consumption, and include failed and incomplete samples in the run report.
4. **Exercise success and failure paths.** Run unit, API, security, and automated end-to-end tests using local fixtures and mock providers without paid calls. Run real-provider checks independently in authorized environments for selected integrations and document supported capabilities and deviations.
5. **Report evidence and limits.** Publish counts, errors, percentiles, configuration details, and target comparisons. Keep quantitative results separate from the original assignment obligations and from any targets still awaiting approval.

## Unresolved decisions

| Area | Decisions for review |
| --- | --- |
| Capacity and availability | Reference hardware, representative dataset and load, concurrent users and rooms, capture and worker limits, queue depth, availability targets, and overload policy. |
| Speech and AI quality | WER and DER targets, diarization collar and overlap rules, supported language mix, speaker matching thresholds and unknown-speaker rejection, scoring rubrics, and dataset size. |
| Storage and recovery | Backup scope, cadence, rotation, retention, RPO, RTO, integrity-check cadence, and restore ownership. |
| Privacy and authorization | Consent and withdrawal policy, recording and voice-profile retention, deletion timelines for derived and backup copies, external AI processing policy, and permission propagation bounds. |
| Integration capabilities | AI provider selection, per-platform Attendee validation and bot resource limits (task management is native per ADR-0004, Attendee is the primary bot provider per ADR-0006), track support, provider-specific limits, verification mechanisms, task-source freshness, and external side-effect reconciliation. |
| Test and delivery envelope | Provisional target approval, test environment, browser and viewport support, real-provider credentials and test scope, and MVP sequencing within the three-week project. |
| Resource spending | Request and token budgets, per-job memory and disk bounds, usage monitoring granularity, and any approved API budget. |
