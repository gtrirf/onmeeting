# OnMeeting MVP and Stretch Goals

Task 06 · Requirements & Problem Discovery

## 1. Product Scope

> **Scope update (2026-11-27).** Refocused after mentor review ([ADR-0007](../adr/0007-phase-a-scope-refocus.md)). This document now reflects Phase A and Phase B. Removed and deferred items keep their IDs with a status note.

OnMeeting is one platform for evidence-verified meeting intelligence. The **Phase A core flow** is:

1. An authorized user sends a meeting bot (Attendee) to a Zoom, Google Meet, or Microsoft Teams meeting.
2. The recording is transcribed and speakers are separated.
3. LangGraph extracts and verifies the summary, decisions, and action items.
4. OnMeeting produces a JSON transcript file and an MP3 summary audio file.
5. The outputs are delivered inside the platform, or by email after human approval.

Live browser microphone recording, file upload, voice enrollment, and cited text Q&A over meetings and documents stay in scope because the original assignment requires them. **Phase B** adds native LiveKit meetings later. Phase A must not block it.

The assistant operates as a scoped service identity. It cannot impersonate anyone or perform sensitive actions without human approval.

Sources include the [original assignment](original-task.md), [product vision](01-product-vision.md), [user roles](02-user-roles.md), [functional requirements](03-functional-requirements.md), [non-functional requirements](04-non-functional-requirements.md), [user flows and edge cases](05-user-flows-and-edge-cases.md), and [repository instructions](../../AGENTS.md).

## 2. Delivery Priorities

| Priority | Delivery rule | Included capabilities |
| --- | --- | --- |
| **P0 — Phase A core and mandatory baseline** | Deliver first. Preserve the original assignment except for recorded, approved deviations. | Authentication and workspace isolation. **Attendee meeting bot capture** with disclosure, lifecycle, signed webhooks, and import. Browser microphone capture over WebSocket with recovery and streaming partials. Upload of all required audio and video formats. Original media preservation, multi-hour processing, and alignment. Diarization, optional enrollment, platform participant labels, editable speaker labels and transcripts, synchronized playback. LangGraph meeting intelligence with quote and semantic verification. Durable human approval and idempotent processing. **JSON transcript file, MP3 summary audio, in-platform delivery, and approved recap email.** Document ingestion, hybrid retrieval with reranking and filters, clickable citations, and cited **text** Q&A. Security and privacy. The design pack, automated tests, evaluation, README and demo, and reproducible containerized deployment. |
| **P1 — Phase A supporting extensions** | After the first P0 vertical slice. | Invitations and ownership safeguards, deadline extraction, document source management, query scope, and private conversation history. (Workspace creation became P0, the project scope was removed, and guests moved to Phase B on 2026-11-28, [ADR-0010](../adr/0010-simplified-workspaces-and-roles.md).) |
| **P2 — Phase B** | Decided after Phase A is finished and reviewed. | Native LiveKit audio and video meetings and recording, and the AI meeting agent in native rooms. |
| **Removed from current scope (2026-11-28)** | Not planned for now (DEC-016 closed). | Live voice Q&A (WebSocket STT and TTS with barge-in) and its voice latency evaluation. Recorded deviation from original-task §2.4, §6, and §8.6. Reading answers aloud (`FR-AST-007`) keeps the TTS part. |
| **Removed (2026-11-27)** | Not delivered. IDs are kept for traceability. | Tasks module and task-board dispatch (superseded by approved recap email), task reporting, Chrome extension, AI representation of absent members, analytics. |
| **P3 — Optional Stretch Goals** | Consider only after required delivery is secure and supported by evidence. | See the source split below. |

| P3 item | Source | Boundary |
| --- | --- | --- |
| Mixed-language transcription optimization | Original Assignment stretch | English/Russian/Uzbek code-switching is an example. Baseline language support is still a research decision. |
| Live meeting coaching | Original Assignment stretch | Includes cues for unanswered questions, speaker imbalance, or conflicts with a spec during a meeting. |
| Calendar or webhook simulation for approved recaps | Original Assignment stretch | Retain approval before distribution. |
| Production calendar integration | Newly proposed extension | Requires provider, consent, and distribution review. |
| Playback noise reduction | Original Assignment stretch | Playback enhancement must preserve the source used for speech processing and evidence. |
| Video OCR and multimodal analysis | Newly proposed extension | Subject to source authorization and evaluation. |
| Cross-meeting conflict detection | Newly proposed extension | Proactive detection extends existing cited Q&A on conflicting evidence. |
| Advanced project analytics | Newly proposed extension | **Removed (2026-11-27)** with analytics. |
| Interactive AI speech in external meetings | Newly proposed extension | Requires confirmed bot-provider support and explicit approval, with the same audience safeguards as native speech. |

Source and priority are independent. Essential security and consistency controls follow each included workflow. Controls shared with the assignment remain P0 for the baseline, even if a trace also applies to P1 or P2. The document assigns some existing OnMeeting requirements to P0 as implementation prerequisites while retaining their recorded origin. Numeric NFR targets remain proposed at every priority. Mandatory measurement does not depend on accepting a proposed threshold.

## 3. Build vs. Integrate Strategy

| Capability | Existing SDK, API, or implementation | Custom adapter | Original OnMeeting engineering |
| --- | --- | --- | --- |
| Native audio/video (Phase B) | LiveKit for rooms and media transport | Admission, scoped room access, and recording integration | Workspace, participant, recording, and audience authorization |
| External meeting bot capture (Phase A core) | Attendee as the self-hosted primary meeting bot service (Recall.ai and Vexa as alternatives) | HTTPX provider adapter, verified and deduplicated webhooks, state mapping | Consent enforcement, workspace binding, safe recovery, and shared ingestion |
| Task management | **Removed (2026-11-27, ADR-0007)** | — | — |
| Output delivery | Email provider (open, DEC-014) and TTS components | `EmailSender` port with mock, TTS adapter with batch profile | JSON transcript export, summary audio, approval-gated recap email, idempotent sending |
| Media and speech | Evaluate audio tooling, streaming/batch STT, diarization, embeddings, and TTS components | Normalize provider inputs, outputs, error signals, and request limits | Long audio orchestration, timeline alignment, recovery, and speaker attribution |
| Evidence and human approval | LangGraph for the assignment’s stateful workflow, with reusable components where practical | Provider and action executors with scoped capabilities | Extraction and semantic verification, durable approval, revalidation, and idempotency |
| Search and Assistant | Evaluate search, embedding, reranking, and model components | Provider adapters and citation resolution | Authorization-aware retrieval, grounding, uncertainty, voice turn control, and audience checks |
| Workspace and local deployment | Reuse suitable identity, storage, migration, and container capabilities | Access interfaces, configuration, and storage boundaries | Membership and resource policy, secure media delivery, and end-to-end security verification |

Provider comparisons belong to Technical Research. LiveKit and the assignment’s named FastAPI and LangGraph deliverables are carried forward for architecture review. Later decisions select Attendee as the primary meeting bot provider with validation pending ([ADR-0006](../adr/0006-attendee-meeting-bot-provider.md)), remove task management ([ADR-0007](../adr/0007-phase-a-scope-refocus.md), superseding ADR-0004), and define output files and delivery ([ADR-0008](../adr/0008-meeting-output-files.md), [ADR-0009](../adr/0009-output-delivery.md)). No speech or AI provider is selected here.

## 4. Requirements Traceability

Each row uses the upstream source classification. FR dependencies identify prerequisites for the scoped behavior. NFR dependencies identify functional workloads used to verify the quality requirement, including extension workloads where explicitly marked. Evaluate the P0 portion on the baseline workload even when a linked extension is deferred. A dash indicates work that can start without another catalogued requirement. Verification methods are planned and inherit the measurable criteria in Tasks 03 and 04.

The four additional P0 FRs cover integration authorization for baseline providers, capture consent and status, consistency of edited evidence, and safe approval execution. Combined NFRs such as voice-profile and personal-task privacy apply first to the baseline portion. Bot webhook verification is a P0 condition of the Phase A capture flow. Shared native voice audience controls become a condition of Phase B if spoken answers return there. Real-provider acceptance is a P0 release rule where P0 uses real providers, and applies again to any included P1 or P2 provider. Proposed P0 measurements and quality targets retain their provisional thresholds.

| Catalog | P0 | P1 | P2 (Phase B) | Removed or superseded | Total |
| --- | ---: | ---: | ---: | ---: | ---: |
| FR | 46 | 6 | 6 | 17 | 75 |
| NFR | 42 | 8 | 1 | 2 | 53 |
| **Total** | **88** | **14** | **7** | **19** | **128** |

P3 items are proposals without existing catalog IDs. `FR-AST-001` counts as P0 because its text part is in scope.

### Functional requirements

| Requirement ID | Source classification | Delivery priority | Capability or module | Dependencies or verification workload | Planned verification |
| --- | --- | --- | --- | --- | --- |
| `FR-AUTH-001` | OnMeeting Extension | P0 | AUTH — Account registration | — | Registration and duplicate-account API test |
| `FR-AUTH-002` | OnMeeting Extension | P0 | AUTH — Login and authenticated identity | `FR-AUTH-001` | Valid and invalid login plus identity-spoofing test |
| `FR-AUTH-003` | OnMeeting Extension | P0 | AUTH — Session lifecycle | `FR-AUTH-002` | Logout, expiry, and reconnect test |
| `FR-WS-001` | OnMeeting Extension | Superseded by `FR-WS-002` | WS — Personal workspace | `FR-AUTH-001` | Private provisioning and cross-user denial test |
| `FR-WS-002` | OnMeeting Extension | P0 | WS — Workspace creation and switching | `FR-AUTH-002` | Multi-workspace switching test |
| `FR-WS-003` | OnMeeting Extension | P1 | WS — Invitations and membership lifecycle | `FR-WS-005`, `FR-ACL-002` | Invitation acceptance, expiry, and revocation test |
| `FR-WS-004` | OnMeeting Extension | P1 | WS — Proposed ownership safeguards | `FR-WS-005` | Sole-owner departure and self-promotion denial test |
| `FR-WS-005` | OnMeeting Extension | P0 | WS — Minimum team membership provisioning | `FR-AUTH-002` | Provision and revoke scoped team membership in an API test |
| `FR-ACL-001` | Original Assignment | P0 | ACL — User and team resource isolation | `FR-AUTH-002`, `FR-WS-001`, `FR-WS-005`, `FR-ACL-002` | Cross-workspace negative API, media, and citation tests |
| `FR-ACL-002` | OnMeeting Extension | P0 | ACL — Workspace roles and per-resource checks | `FR-AUTH-002` | Role and resource permission matrix tests |
| `FR-ACL-003` | OnMeeting Extension | Removed | ACL — Project Manager scope | `FR-ACL-002` | Assigned and unassigned project tests |
| `FR-ACL-004` | OnMeeting Extension | P2 (Phase B) | ACL — Guest and external participant access | `FR-ACL-002` | Guest sharing and meeting-only invitation tests |
| `FR-ACL-005` | OnMeeting Extension | P0 | ACL — Permission revalidation | `FR-AUTH-003`, `FR-ACL-002` | Revocation during delivery and execution tests |
| `FR-ACL-006` | OnMeeting Extension | P0 | ACL — Integration scope | `FR-ACL-002`, `FR-ACL-005` | Mismatched integration event and destination tests |
| `FR-MTG-001` | OnMeeting Extension | P2 (Phase B) | MTG — Room creation and invitation | `FR-ACL-002`, `FR-ACL-004` | Authorized room creation and admission walkthrough |
| `FR-MTG-002` | OnMeeting Extension | P2 (Phase B) | MTG — Participant media controls | `FR-MTG-001` | Live media and screen-sharing control walkthrough |
| `FR-MTG-003` | OnMeeting Extension | P2 (Phase B) | MTG — Participant management and lifecycle | `FR-MTG-001`, `FR-ACL-005` | Moderation and room closure walkthrough |
| `FR-MTG-004` | OnMeeting Extension | P2 (Phase B) | MTG — Meeting history and details | `FR-ACL-001`, `FR-MED-003` | History and protected artifact navigation test |
| `FR-CAP-001` | Original Assignment | P0 | CAP — Browser microphone recording and recovery | `FR-ACL-001`, `FR-CAP-006` | Browser permission and reconnect fault injection |
| `FR-CAP-002` | Original Assignment | P0 | CAP — Recording upload | `FR-ACL-001` | Supported upload formats, cancellation, and failure tests |
| `FR-CAP-003` | OnMeeting Extension | P2 (Phase B) | CAP — Native meeting recording | `FR-MTG-001`, `FR-MTG-003`, `FR-CAP-006` | Authorized LiveKit recording with supported track modes |
| `FR-CAP-004` | OnMeeting Extension | P0 | CAP — External meeting capture | `FR-ACL-006`, `FR-CAP-006` | Signed Attendee webhook fixtures and an actual per-platform Attendee lifecycle walkthrough |
| `FR-CAP-005` | OnMeeting Extension | Removed | CAP — Chrome extension capture | `FR-ACL-006`, `FR-CAP-006` | Chrome permission, dual-source, and popup closure test |
| `FR-CAP-006` | OnMeeting Extension | P0 | CAP — Consent and capture status | `FR-ACL-002` | Configured consent and interruption scenario tests |
| `FR-CAP-007` | OnMeeting Extension | P0 | CAP — Unified ingestion | `FR-CAP-001`, `FR-CAP-002`, `FR-CAP-003`, `FR-CAP-004`, `FR-MED-003` | Cross-source ingestion contract and integration tests |
| `FR-CAP-008` | OnMeeting Extension | P0 | CAP — Recording bot disclosure | `FR-CAP-004`, `FR-CAP-006` | Bot name and notice check on each validated platform |
| `FR-MED-001` | Original Assignment | P0 | MED — Media validation and audio preparation | `FR-CAP-001`, `FR-CAP-002` | Valid and corrupt fixtures plus original-media integrity check |
| `FR-MED-002` | Original Assignment | P0 | MED — Long recording segmentation and alignment | `FR-MED-001` | Multi-hour benchmark and segment boundary checks |
| `FR-MED-003` | Original Assignment | P0 | MED — Asynchronous jobs and failure reporting | `FR-MED-001` | Delayed provider job status test |
| `FR-MED-004` | Original Assignment | P0 | MED — Retry and idempotent reprocessing | `FR-MED-003` | Concurrent retries and crash-reprocessing test |
| `FR-STT-001` | Original Assignment | P0 | STT — Streaming and finalized transcripts | `FR-CAP-001` | Stream speech fixture and inspect partial-to-final lifecycle |
| `FR-STT-002` | Original Assignment | P0 | STT — Timestamped batch transcription | `FR-MED-002`, `FR-MED-003` | Batch speech fixture with known timestamps |
| `FR-STT-003` | Original Assignment | P0 | STT — Transcription failure recovery | `FR-STT-001`, `FR-STT-002`, `FR-MED-004` | Provider failure and retry test |
| `FR-SPK-001` | Original Assignment | P0 | SPK — Diarization and unknown speakers | `FR-STT-002` | Reviewed multi-speaker and unknown-speaker fixture |
| `FR-SPK-002` | Original Assignment | P0 | SPK — Voice enrollment and matching | `FR-SPK-001`, `FR-ACL-001` | Enrollment quality and authorized matching fixture |
| `FR-SPK-003` | Original Assignment | P0 | SPK — Speaker rename and merge | `FR-SPK-001`, `FR-ACL-002` | Rename and merge propagation test |
| `FR-SPK-004` | OnMeeting Extension | P0 | SPK — Meeting platform participant labels | `FR-CAP-004`, `FR-SPK-001`, `FR-SPK-003` | Name, duplicate-name, and rename fixtures with label source checks |
| `FR-TRN-001` | Original Assignment | P0 | TRN — Synchronized waveform and playback | `FR-STT-002`, `FR-SPK-001` | Seek and playback highlight alignment test |
| `FR-TRN-002` | Original Assignment | P0 | TRN — Transcript correction | `FR-TRN-001`, `FR-ACL-002` | Authorized correction and read-only denial test |
| `FR-TRN-003` | OnMeeting Extension | P0 | TRN — Transcript revision and downstream consistency | `FR-TRN-002`, `FR-SPK-003` | Edit index and evidence propagation test with approved-recap check |
| `FR-INT-001` | Original Assignment | P0 | INT — Structured meeting findings | `FR-STT-002`, `FR-SPK-001` | Labeled meeting extraction evaluation |
| `FR-INT-002` | Original Assignment | P0 | INT — Verify evidence before confirmation | `FR-INT-001`, `FR-ACL-001` | Fabricated quote and genuine-but-insufficient evidence tests |
| `FR-INT-003` | OnMeeting Extension | P1 | INT — Deadline extraction | `FR-INT-002` | Explicit and tentative deadline fixture |
| `FR-TSK-001` | OnMeeting Extension | Removed | TSK — Personal and team task boundaries | `FR-ACL-001`, `FR-ACL-002` | Authorized task create, edit, archive or delete tests |
| `FR-TSK-002` | OnMeeting Extension | Removed | TSK — Task details and collaboration | `FR-TSK-001` | Task field, comment, and history tests |
| `FR-TSK-003` | Original Assignment | Superseded by `FR-OUT-004` | TSK — Approved action item dispatch | `FR-INT-002`, `FR-APR-003` | Pending and rejected denial plus approved mock dispatch test |
| `FR-TSK-004` | OnMeeting Extension | Removed | TSK — Task integration and conversion | `FR-TSK-001`, `FR-TSK-003` | Linked conversion and task update test against selected integration |
| `FR-TSK-005` | OnMeeting Extension | Removed | TSK — Project organization and task views | `FR-TSK-001` | Project creation and combined task filters test |
| `FR-TSK-006` | OnMeeting Extension | Removed | TSK — Unavailable or stale task data | `FR-TSK-001`, `FR-ACL-006` | Stale and unavailable task provider simulation |
| `FR-DOC-001` | Original Assignment | P0 | DOC — Document upload and indexing | `FR-ACL-001` | Supported document formats and index retrieval tests |
| `FR-DOC-002` | OnMeeting Extension | P1 | DOC — Document ingestion status and source management | `FR-DOC-001` | Asynchronous status, deletion, and reprocessing tests |
| `FR-RAG-001` | Original Assignment | P0 | RAG — Hybrid retrieval and reranking | `FR-STT-002`, `FR-DOC-001`, `FR-RAG-003` | Hybrid retrieval and reranking benchmark |
| `FR-RAG-002` | Original Assignment | P0 | RAG — Metadata filtering | `FR-RAG-001`, `FR-SPK-003` | Individual and combined filter fixture tests |
| `FR-RAG-003` | Original Assignment | P0 | RAG — Authorization-aware retrieval | `FR-ACL-001`, `FR-ACL-005` | High-ranking inaccessible source and revoked grant tests |
| `FR-RAG-004` | Original Assignment | P0 | RAG — Clickable citations | `FR-RAG-001`, `FR-TRN-001` | Authorized clip and document link navigation tests |
| `FR-AST-001` | Original Assignment | P0 text / Removed voice | AST — Cross-meeting text and live voice Q&A | `FR-RAG-004`, `FR-AST-006` | Standalone text and voice Q&A walkthrough |
| `FR-AST-002` | Original Assignment | Removed (DEC-016 closed) | AST — Voice interruption | `FR-AST-001` | Audio-loopback interruption test |
| `FR-AST-003` | OnMeeting Extension | P1 | AST — Meeting and workspace query scope | `FR-AST-001`, `FR-ACL-002` | Meeting and workspace scope isolation tests |
| `FR-AST-004` | OnMeeting Extension | Removed | AST — Current task queries and backend tool authorization | `FR-TSK-006`, `FR-ACL-006` | Current-task, private-task, and tool-authorization tests |
| `FR-AST-005` | OnMeeting Extension | P1 | AST — Private conversation history | `FR-AST-001`, `FR-ACL-005` | Private history access and revocation tests |
| `FR-AST-006` | Original Assignment | P0 | AST — Evidence grounding and uncertainty | `FR-RAG-004` | Unsupported and conflicting question evaluation |
| `FR-AST-007` | Original Assignment (§ 2.4, TTS part) with extension | P0 | AST — Read answers aloud | `FR-AST-001`, `FR-OUT-002` | Listen control on every answer, exact-text playback, TTS failure test |
| `FR-REP-001` | OnMeeting Extension | Removed | REP — Native meeting voice participation | `FR-MTG-001`, `FR-AST-001`, `FR-REP-003` | Authorized native-room voice demonstration |
| `FR-REP-002` | OnMeeting Extension | Removed | REP — Evidence-based absent teammate reporting | `FR-AST-004`, `FR-INT-002` | Freshness and evidence attribution evaluation |
| `FR-REP-003` | OnMeeting Extension | Removed | REP — Shared voice audience authorization | `FR-ACL-005`, `FR-RAG-003` | Mixed audience and audience-change playback tests |
| `FR-APR-001` | Original Assignment | P0 | APR — Review and disposition | `FR-INT-002`, `FR-ACL-002` | Approve and reject external-action fixture |
| `FR-APR-002` | Original Assignment | P0 | APR — Durable approval state | `FR-APR-001` | Restart recovery test for each decision state |
| `FR-APR-003` | OnMeeting Extension | P0 | APR — Corrections, authorization, and duplicate execution prevention | `FR-APR-002`, `FR-ACL-005` | Changed proposal, revocation, retries, and uncertain execution tests |
| `FR-OUT-001` | OnMeeting Extension | P0 | OUT — Transcript file (JSON) | `FR-STT-002`, `FR-SPK-001`, `FR-TRN-003` | Schema validation and revision traceability test |
| `FR-OUT-002` | OnMeeting Extension | P0 | OUT — Summary audio file (MP3) | `FR-INT-002` | Stored-text match, labeling, and TTS failure tests |
| `FR-OUT-003` | OnMeeting Extension | P0 | OUT — In-platform output access | `FR-ACL-001`, `FR-OUT-001`, `FR-OUT-002` | Authorized view, play, download, and denied-access tests |
| `FR-OUT-004` | Original Assignment (§ 2.3) with extension | P0 | OUT — Approved recap email delivery | `FR-INT-002`, `FR-APR-003` | Pending and rejected denial plus single approved send to a mock email sender |
| `FR-ANA-001` | OnMeeting Extension | Removed | ANA — Meeting and speaker statistics | `FR-MTG-004`, `FR-SPK-001` | Known-duration and speaker participation fixture |
| `FR-ANA-002` | OnMeeting Extension | Removed | ANA — Task progress and overdue work | `FR-TSK-006` | Current task progress and overdue dataset tests |
| `FR-ANA-003` | OnMeeting Extension | Removed | ANA — Permission-aware team reports | `FR-AST-004`, `FR-TSK-006` | Recipient and cross-project report authorization tests |

### Non-functional requirements

| Requirement ID | Source classification | Delivery priority | Capability or module | Dependencies or verification workload | Planned verification |
| --- | --- | --- | --- | --- | --- |
| `NFR-PERF-001` | Proposed Product Quality | P1 | PERF — Standard API latency | `FR-MTG-004` | Instrumented API load test. |
| `NFR-PERF-002` | Proposed Product Quality | P0 | PERF — Streaming and voice responsiveness | `FR-STT-001`, `FR-AST-001`, `FR-AST-002` | Timestamped browser and audio loopback tests. |
| `NFR-PERF-003` | Original Assignment | P0 | PERF — Background processing responsiveness | `FR-CAP-002`, `FR-MED-003`, `FR-STT-002` | API and browser integration test with a delayed provider. |
| `NFR-PERF-004` | Original Assignment | P0 | PERF — Bounded upload and large-file processing | `FR-CAP-002`, `FR-MED-001`, `FR-MED-002` | Instrumented upload and worker benchmark with long audio and video fixtures. |
| `NFR-PERF-005` | Proposed Product Quality | P0 (measured) | PERF — Output readiness time | `FR-CAP-004`, `FR-OUT-001`, `FR-OUT-002` | Timed fixture runs with stage timestamps. |
| `NFR-SCALE-001` | Proposed Product Quality | P1 | SCALE — Declared concurrent operating envelope | `FR-MTG-001`, `FR-CAP-001`, `FR-CAP-003`, `FR-MED-003` | Staged mixed-load benchmark. |
| `NFR-SCALE-002` | Essential Foundation | P0 | SCALE — Worker concurrency and backpressure | `FR-MED-002`, `FR-MED-003`, `FR-MED-004` | Saturation test with constrained workers and quotas. |
| `NFR-REL-001` | Original Assignment | P0 | REL — Reload and disconnect recovery | `FR-CAP-001`, `FR-CAP-006`, `FR-STT-003` | Browser fault injection with offline, reload, and permission-loss cases. |
| `NFR-REL-002` | Essential Foundation | P0 | REL — Bounded retries and timeouts | `FR-CAP-004` (extension workload), `FR-MED-004`, `FR-STT-003`, `FR-APR-003` | Fault injection with controllable provider responses. |
| `NFR-REL-003` | Essential Foundation | P0 | REL — Graceful provider degradation | `FR-MED-003`, `FR-STT-003` | Outage simulation with independent provider failures. |
| `NFR-DUR-001` | Original Assignment | P0 | DUR — Original media integrity | `FR-CAP-001`, `FR-CAP-002`, `FR-MED-001`, `FR-MED-004` | Media integrity and restart test. |
| `NFR-DUR-002` | Original Assignment | P0 | DUR — Durable job and approval state | `FR-MED-003`, `FR-MED-004`, `FR-APR-001`, `FR-APR-002` | Process termination and restart tests. |
| `NFR-DUR-003` | Proposed Product Quality | P1 | DUR — Backup and restore readiness | `FR-MED-001`, `FR-MED-003`, `FR-APR-002` | Isolated restore drill and evidence review. |
| `NFR-SEC-001` | Essential Foundation | P0 | SEC — Authenticated sessions and identity | `FR-AUTH-002`, `FR-AUTH-003` | API and session security tests. |
| `NFR-SEC-002` | Original Assignment | P0 | SEC — Workspace and resource isolation | `FR-WS-001`, `FR-ACL-001`, `FR-ACL-002`, `FR-RAG-003` | Multi-tenant negative and positive authorization tests. |
| `NFR-SEC-003` | Essential Foundation | P0 | SEC — Privileged access and revalidation | `FR-ACL-002`, `FR-ACL-004` (extension workload), `FR-ACL-005`, `FR-APR-003` | Role, session, and approval change tests. |
| `NFR-SEC-004` | Original Assignment | P0 | SEC — Media and credential protection | `FR-ACL-001`, `FR-ACL-006`, `FR-TRN-001` | Media access tests and output inspection. |
| `NFR-SEC-005` | Essential Foundation | P0 | SEC — Webhook authenticity and scope | `FR-ACL-006`, `FR-CAP-004` | Integration security tests with provider fixtures. |
| `NFR-SEC-006` | Essential Foundation | P0 | SEC — AI tool authorization and injection resistance | `FR-ACL-005`, `FR-RAG-003`, `FR-APR-003` | Adversarial fixtures and inspection of tool and provider calls. |
| `NFR-PRIV-001` | Essential Foundation | P0 | PRIV — Consent enforcement | `FR-CAP-001`, `FR-CAP-003` (extension workload), `FR-CAP-004` (extension workload), `FR-CAP-006` | Policy-driven integration and UI tests. |
| `NFR-PRIV-002` | Essential Foundation | P0 | PRIV — Voice profiles and private personal tasks | `FR-WS-001`, `FR-SPK-002` | Negative authorization and report fixture tests. |
| `NFR-PRIV-003` | Essential Foundation | P0 | PRIV — External AI disclosure boundaries | `FR-ACL-006`, `FR-RAG-003` | Provider boundary tests with a recording mock. |
| `NFR-PRIV-004` | Essential Foundation | P0 | PRIV — Retention and deletion enforcement | `FR-DOC-002` (extension workload), `FR-TRN-003`, `FR-AST-005` (extension workload) | Lifecycle tests and storage and index inspection. |
| `NFR-PRIV-005` | Essential Foundation | P2 (Phase B) | PRIV — Shared voice audience privacy | — | Multi-participant test with simulated audience changes. |
| `NFR-PRIV-006` | Essential Foundation | P0 | PRIV — Recap email disclosure boundaries | `FR-OUT-004`, `FR-APR-001`, `FR-APR-003` | Mock email sender inspection and policy fixture tests. |
| `NFR-AIQ-001` | Original Assignment | P0 | AIQ — Representative evaluation set | `FR-STT-002`, `FR-SPK-001`, `FR-INT-001`, `FR-RAG-001`, `FR-AST-001` | Corpus and reproducibility review. |
| `NFR-AIQ-002` | Original Assignment | P0 | AIQ — Speech and diarization measurement | `FR-STT-001`, `FR-STT-002`, `FR-SPK-001` | Run scoring over versioned reference fixtures. |
| `NFR-AIQ-003` | Proposed Product Quality | P0 | AIQ — Speaker matching and unknown rejection | `FR-SPK-002` | Held-out matching benchmark and threshold sweep. |
| `NFR-AIQ-004` | Original Assignment | P0 | AIQ — Global timestamp alignment | `FR-MED-002`, `FR-STT-002`, `FR-TRN-001` | Long recording alignment benchmark. |
| `NFR-AIQ-005` | Original Assignment | P0 | AIQ — Extraction precision and recall | `FR-INT-001`, `FR-INT-002`, `FR-INT-003` (extension workload) | Human-labeled extraction benchmark. |
| `NFR-AIQ-006` | Original Assignment | P0 | AIQ — Quote and semantic evidence verification | `FR-INT-001`, `FR-INT-002` | Verification workflow tests and human evidence audit. |
| `NFR-AIQ-007` | Original Assignment | P0 | AIQ — Retrieval quality with and without reranking | `FR-RAG-001`, `FR-RAG-002`, `FR-RAG-003` | Repeatable retrieval benchmark. |
| `NFR-AIQ-008` | Original Assignment | P0 | AIQ — Answer grounding, citations, and uncertainty | `FR-RAG-004`, `FR-AST-001`, `FR-AST-006` | Human rubric review plus citation navigation tests. |
| `NFR-AIQ-009` | Original Assignment | Removed (DEC-016 closed) | AIQ — Voice latency evaluation | `FR-AST-001`, `FR-AST-002` | Instrumented audio loopback benchmark. |
| `NFR-AIQ-010` | Essential Foundation | Removed | AIQ — Task report freshness | `FR-TSK-006`, `FR-AST-004`, `FR-REP-002`, `FR-ANA-002` (extension workload) | Task-provider fixtures with updates and outage cases. |
| `NFR-AIQ-011` | Proposed Product Quality | P0 (measured) | AIQ — Summary audio fidelity | `FR-OUT-002`, `FR-INT-002` | Automated round-trip check and human-reviewed sample. |
| `NFR-CONS-001` | Original Assignment | P0 | CONS — Idempotent media and transcript processing | `FR-MED-004`, `FR-STT-003` | Concurrency and restart tests. |
| `NFR-CONS-002` | Essential Foundation | P0 | CONS — Revision and freshness consistency | `FR-SPK-003`, `FR-TRN-003` | Edit-to-search and output-file revision integration tests. |
| `NFR-CONS-003` | Essential Foundation | P0 | CONS — Approval and external execution consistency | `FR-OUT-004`, `FR-APR-001`, `FR-APR-002`, `FR-APR-003` | Concurrent and crash-recovery tests with a recording integration stub. |
| `NFR-OBS-001` | Essential Foundation | P0 | OBS — Operational logs, correlation, and job status | `FR-CAP-004` (extension workload), `FR-MED-003`, `FR-STT-003`, `FR-APR-002` | Log inspection and injected job failure test. |
| `NFR-OBS-002` | Proposed Product Quality | P1 | OBS — Performance, provider usage, and AI workflow traces | `FR-MED-003`, `FR-AST-001`, `FR-APR-003` | Telemetry inspection under success and failure workloads. |
| `NFR-MAINT-001` | Proposed Product Quality | P1 | MAINT — Modular integrations and replaceable providers | `FR-CAP-004` (extension workload), `FR-AST-001` | Architecture review and provider substitution test. |
| `NFR-MAINT-002` | Proposed Product Quality | P1 | MAINT — Configuration, documentation, and code quality | — | Clean checkout and configuration review. |
| `NFR-PORT-001` | Original Assignment | P0 | PORT — Reproducible Docker Compose environment | `FR-MED-003`, `FR-DOC-001`, `FR-AST-001` | Clean-host startup and demo walkthrough. |
| `NFR-PORT-002` | Essential Foundation | P0 | PORT — Environment settings, migrations, and prerequisites | `FR-MED-003`, `FR-ACL-006`, `FR-APR-002` | Configuration, migration, and startup tests. |
| `NFR-TEST-001` | Original Assignment | P0 | TEST — Automated tests without paid AI calls | `FR-MED-001`, `FR-MED-002`, `FR-SPK-002`, `FR-INT-002`, `FR-ACL-001`, `FR-STT-001`, `FR-MED-004` | Suite execution with blocked external calls and coverage review. |
| `NFR-TEST-002` | Proposed Product Quality | P0 | TEST — Real-provider acceptance separation | `FR-MTG-001` (extension workload), `FR-CAP-003` (extension workload), `FR-CAP-004` (extension workload) | Provider acceptance walkthrough and test evidence review. |
| `NFR-UX-001` | Essential Foundation | P0 | UX — Recording and failure feedback | `FR-CAP-001`, `FR-CAP-002`, `FR-CAP-006`, `FR-MED-003` | Browser scenario testing. |
| `NFR-UX-002` | Proposed Product Quality | P0 | UX — Accessible and responsive workspace controls | `FR-TRN-001`, `FR-TRN-002`, `FR-AST-001`, `FR-AST-002` | Manual keyboard and responsive browser check with accessibility inspection. |
| `NFR-INT-001` | Proposed Product Quality | P0 | INT — Capture integration boundaries | `FR-ACL-006`, `FR-MTG-001`, `FR-CAP-003`, `FR-CAP-004`, `FR-CAP-007` | Contract tests plus documented real integration checks. |
| `NFR-INT-002` | Proposed Product Quality | P1 | INT — Task and AI provider boundaries | `FR-AST-001` | Contract and provider substitution tests. |
| `NFR-COST-001` | Proposed Product Quality | P1 | COST — Bounded AI requests and usage | `FR-INT-002`, `FR-RAG-001`, `FR-AST-001` | Budget exhaustion and usage reconciliation tests. |
| `NFR-COST-002` | Proposed Product Quality | P0 | COST — Controlled media resource usage | `FR-CAP-002`, `FR-MED-002`, `FR-MED-003`, `FR-MED-004` | Resource-constrained worker and cleanup tests. |

## 5. Three-Week Delivery Strategy

The timeline is provisional and assumes one reference environment, reuse of existing components, test credentials where available, and prompt review of research and architecture. The schedule begins with Technical Research and architecture approval. Application implementation starts only after the requirements and design are approved. If approval or access takes longer, replan the schedule and protect mandatory delivery.

| Week | Vertical slices and dependencies | Milestone and review |
| --- | --- | --- |
| **1 · Architecture, foundation, and Attendee proof of concept** | Finish the design pack (sequence, ER, LangGraph). Run Attendee locally and validate bot join, admission, states, webhooks, and recording import on the target platforms (DEC-006). Compare speech and TTS options on small consented or synthetic samples. After approval, deliver a slice from authenticated upload through asynchronous processing to a transcript and a cited finding. | Approved architecture pack, an Attendee validation report, and a reproducible upload-to-evidence walkthrough. |
| **2 · Phase A core flow** | Bot capture to import. Aligned multi-hour processing, diarization, platform participant labels, and enrollment. Synchronized playback and edits. LangGraph verification and durable approval. JSON transcript, MP3 summary audio, in-platform delivery, and approved recap email through a mock sender. Browser microphone recording and recovery. Document ingestion with hybrid retrieval and cited text Q&A. | End-to-end Phase A flow demonstrated with controlled fixtures and one real Attendee meeting, including restart and permission scenarios. |
| **3 · Completion, evaluation, and defense** | Close P0 gaps first. Run the labeled evaluation, failure and isolation tests, the Compose startup check, and the documentation walkthrough. Rehearse the demo and the technical defense. | P0 acceptance evidence, reviewed evaluation report, reproducible setup, and a practiced technical defense. |

Reduce scope in this order when constrained:
1. Defer P3 experiments.
2. Narrow P1 supporting extensions.
3. Keep the P0 core flow and the mandatory baseline.

If Attendee validation fails on a platform, record the limitation and demonstrate the same pipeline with upload and live microphone capture, then evaluate Recall.ai or Vexa behind the same adapter port. If a P0 dependency cannot be met, report the gap and obtain a revised plan from the developer.

Use local fixtures and provider mocks for repeatable tests: a mock meeting bot provider, mock AI providers, and a mock email sender. Real-provider acceptance runs stay separate (`NFR-TEST-002`).

## 6. Definition of Done

| Area | Completion evidence |
| --- | --- |
| Individual requirement | Traceability row and approved acceptance criteria are exercised, with a recorded result on the intended environment. Negative and recovery paths are checked where applicable. |
| Functional module | In-scope requirements pass as part of at least one end-to-end flow, with applicable authorization boundaries, failure cases, and NFRs verified. |
| Mandatory assignment | All P0 baseline behavior and essential prerequisites are accepted. Approved deviations (DEC-016) are recorded with the mentor's written approval. Editable C4 context, container, component, and code views in Mermaid, sequences, ER and LangGraph diagrams and trade-off rationale are reviewed. Delivery includes meaningful Git history, the named FastAPI backend deliverable, Compose stack, automated tests, evaluation corpus and report, README, and a core-flow demo. |
| Third-party integration | Mocked tests exercise the contract, error, and retry behavior without paid calls. Separately, actual-provider acceptance verifies claimed capabilities, permissions, and representative failures in an authorized test environment. Document provider limitations and deferred capabilities explicitly. |
| AI evaluation | Run the versioned multi-speaker corpus and reference questions. Report WER, DER, speaker matching and unknown rejection where applicable, alignment, extraction precision and recall, evidence pass and audit measures, retrieval with and without reranking, grounding and citations, and uncertainty. Report summary audio fidelity and output readiness time. Voice latency follows DEC-016. Publish actual results and denominators separately from proposed targets. |
| Security and permissions | Demonstrate isolation, scoped roles and resource access, secure media, revoked access, authorized retrieval and tool calls, human approval, and zero leakage or duplicate emails in the defined suites. |
| Deployment | A clean supported environment starts the documented services through Docker Compose with environment-based configuration and applicable migrations. Test prerequisites and the baseline path from the README. |
| Documentation and demo | Another reviewer can reproduce the demo, see sources for claims, and distinguish measured outcomes, mocks, actual provider runs, known limits, and deferred scope. Rehearse the technical defense against the architecture pack. |

## 7. Risks and Mitigations

| Risk | Mitigation and fallback |
| --- | --- |
| Three-week duration or delayed approvals | Timebox proofs of concept and review early. Prioritize the first AI slice and P0 checks. Defer P3, then P2 and unfinished P1 slices, with explicit reporting. |
| API cost or provider availability | Record usage and compare provider and local options within the available hardware. Use mocks for regression, bounded requests, and a limited authorized acceptance run. Confirm any spending before use. |
| Hardware and long-recording load | Benchmark on the reference environment. Limit worker concurrency and process bounded segments, preserve originals, and test retries and timestamp reconstruction using the proposed long fixture. Defer higher-capacity targets pending evidence. |
| Speech and speaker quality | Test representative accents, noise, and overlaps with reviewed annotations. Preserve unknown labels, editable attribution, and uncertainty. Avoid presenting a provisional matching threshold as approved. |
| Real-time voice latency | Deferred with live voice Q&A (DEC-016). Live microphone partial transcripts (QT-02) are still measured. |
| Scope deviation from the original assignment | Removing live voice Q&A from the current scope deviates from original-task §2.4, §6, and §8.6. Explain it in the defense: the TTS part remains (`FR-AST-007`), and voice input can be added later. |
| Email delivery | Use a mock sender for tests. Decide the provider, sender domain, recipient policy, and attachment policy (DEC-014) before real sending. |
| Summary audio quality | Measure TTS intelligibility in the supported languages (`NFR-AIQ-011`). Uzbek quality is unverified (DEC-015). Keep the text summary as the primary output. |
| Integration complexity | Probe permissions, lifecycle signals, track support, and reconciliation with small fixtures and provider exercises. Use thin adapters. |
| Self-hosted meeting bot operation | Attendee's development mode kills bots on restart and can mix audio between bots in one worker, production needs Kubernetes, Zoom needs an approved app for external meetings, and its Elastic License 2.0 needs legal review. Run one bot per worker, validate per platform, and keep Recall.ai or Vexa available behind the same adapter port. Attendee is now a P0 dependency, so validate it in week 1 and keep upload and live microphone as demo fallbacks. |
| Cross-service authorization | Test workspace and resource scope before retrieval, model disclosure, dispatch, and media delivery. Recheck after revocation and audience changes. An extension stays deferred if exposed data cannot be bounded. |
| Consent and privacy | Exercise policy scenarios with consented or synthetic inputs, restrict voice profiles and provider payloads, and confirm recording and retention policy before processing real participant data. |
| Technical defense | Rehearse a timed walkthrough with the diagram pack, traceability and measured results. Prepare a reproducible controlled fallback with clear labels for mock and provider-dependent stages. |

## 8. Final Demonstration Plan

| Scenario | Priority | Demonstration evidence |
| --- | --- | --- |
| Browser meeting capture and uploaded media | P0 | Show microphone permission, partial transcript, reconnect or documented capture gap, and asynchronous audio/video upload. Show the long recording job result and its measured alignment. |
| Transcription, speaker identification, and playback | P0 | Use an opted-in sample and an unknown speaker. Show editable speaker labels and transcript, waveform playback, and a click-to-timestamp check. |
| External meeting via Attendee | P0 | Send the bot to a test meeting on a validated platform, show disclosure, the admission and recording states, signed webhook handling, and import into the pipeline. |
| Verified outcomes and outputs | P0 | Compare supported and unsupported genuine quotes. Show the summary, decisions, and action items with evidence. Download the JSON transcript and play the MP3 summary audio. |
| Approved recap email | P0 | Propose a recap, show the durable pending state across a restart, approve the exact content and recipients, and show exactly one email in the mock sender. |
| Standalone cited text Q&A | P0 | Ask a cross-meeting and document question in text. Open the citation and show an uncertainty response where evidence is insufficient. |
| Permission enforcement | P0 | Contrast permitted and denied users, and show revoked access and a blocked email. |
| Live voice Q&A | Removed from current scope | Not part of the demo. Answers can be played aloud instead (`FR-AST-007`). |
| Native LiveKit meeting | P2 (Phase B) | Not part of the Phase A demo. |
| Evaluation results | P0 | Present actual corpus size, measured scores and latencies, security and retry test outcomes, and known limitations. Compare with proposed targets as applicable. |

Include an extension in the delivery demo only after implementation and validation. If a live dependency is unavailable during the demo, identify the substituted artifact or recording and link its prior validation evidence.

## 9. Open Decision Register

The future task names are proposed planning labels. Blocking status applies to the affected slice when it is scheduled. P0 research can proceed while extension decisions are open.

| Decision ID | Description | Affected requirements | Responsible future task | Blocks | Expected resolution milestone |
| --- | --- | --- | --- | --- | --- |
| DEC-001 | **Updated 2026-11-27 (ADR-0007).** Phase A first, Phase B (LiveKit) decided after Phase A review. Confirm the three-week schedule and P1 supporting extensions. | FR-CAP-004, FR-MTG-001, FR-OUT-004 | Scope review | Phase B planning | After Phase A review |
| DEC-002 | Confirm interpretation of named FastAPI and LangGraph deliverables where the assignment also lists alternatives. Review C4 scope, module and integration boundaries, persistence, data model, and API choices. | FR-INT-002, FR-APR-002, NFR-PORT-001, NFR-PORT-002 | Architecture options and design pack | Application implementation | Architecture sign-off |
| DEC-003 | Resolve account verification and recovery, session and invitation expiry, ownership multiplicity and transfer or recovery, and workspace deletion. (Admin delegation removed 2026-11-28, ADR-0010.) | FR-AUTH-001, FR-AUTH-003, FR-WS-003, FR-WS-004 | Identity and workspace design | Applicable implementation and session tests | Architecture sign-off |
| DEC-004 | **Narrowed 2026-11-28 (ADR-0010).** Project scope is removed and guests are Phase B. Remaining: membership revocation propagation to jobs, approvals, and cached results. | FR-ACL-003, FR-ACL-004, FR-ACL-005, NFR-SEC-003 | Authorization and integration design | Applicable implementation and security evaluation | Access model review before protected slices |
| DEC-005 | Approve recording and enrollment notice, consent evidence, withdrawal and late-join behavior, retention and deletion of originals and derivatives, provider copies, profile matching scope, and external AI processing boundaries. | FR-CAP-006, FR-SPK-002, NFR-PRIV-001, NFR-PRIV-003, NFR-PRIV-004 | Privacy policy and data lifecycle design | Real-participant processing and policy evaluation | Before real participant capture or disclosure |
| DEC-006 | **P0 blocker since 2026-11-27. Scheduled (2026-11-28): run the Attendee proof of concept after the sequence, ER, and LangGraph diagrams are finished.** Validate browser and viewport support, Attendee bot states, admission, webhook verification, deduplication, storage, and per-bot resources on each platform (Attendee selected as primary in ADR-0006), supported recovery, upload constraints, provider capabilities, and test credentials. External voice requires separate approval. | FR-CAP-001, FR-CAP-003, FR-CAP-004, FR-CAP-005, NFR-TEST-002 | Capture provider feasibility | Applicable implementation and provider acceptance | Week 1 proof of concept before integration work |
| DEC-007 | **Removed 2026-11-27 (ADR-0007)** with the Tasks module and analytics. Original text: Select task integration after reviewing provider identity mapping, project organization, views, statuses, time zones, deadlines and overdue rules, data freshness, and outage semantics. Define meeting duration and overlapping participation measures. | FR-TSK-004, FR-TSK-005, FR-TSK-006, FR-ANA-001, FR-ANA-002 | Task integration and analytics research | Extension implementation and evaluation | Before the task reporting and dashboard slices |
| DEC-008 | **Partly resolved (2026-11-28): only a workspace Owner approves recap emails, in every workspace.** Remaining: other sensitive actions, reviewer authority, expiry, correction and separation-of-duties rules, and reconciliation for uncertain provider outcomes. | FR-APR-001, FR-APR-003, NFR-CONS-003 | Approval workflow design | Implementation and execution acceptance | Approval design sign-off |
| DEC-009 | Define evidence revision behavior, index invalidation, citation persistence, conversation and report treatment after access loss, listener identification, private follow-up, and voice recovery. | FR-TRN-003, FR-DOC-002, FR-RAG-004, FR-AST-005, FR-REP-003 | Knowledge lifecycle and audience design | Applicable implementation and permission evaluation | Before revision, history, and shared speech slices |
| DEC-010 | Compare STT, diarization, embeddings, reranking, models, and TTS. Set supported languages, matching thresholds, quality and uncertainty rubrics, WER and DER conventions, degradation rules, corpus size, and benchmark acceptance thresholds. | FR-STT-002, FR-SPK-002, FR-RAG-001, FR-AST-001, NFR-AIQ-001, NFR-AIQ-003, NFR-PERF-002 | AI and speech research and evaluation design | Provider selection and quantitative evaluation | Reference protocol before scoring and targets after benchmarking |
| DEC-011 | Establish hardware and load envelope, availability, queue and worker limits, timeout and retry policy, upload limits, latency and alignment targets, telemetry granularity, and any approved spend or token budget. | FR-MED-002, FR-MED-004, NFR-SCALE-001, NFR-SCALE-002, NFR-COST-001, NFR-COST-002 | Performance, reliability, and cost benchmarking | Capacity claims and evaluation; safe defaults needed for processing | Reference environment before pipeline benchmarks and review before delivery |
| DEC-012 | Set backup scope and rotation, integrity-check cadence, restore ownership, RPO, RTO, and deletion treatment for backup copies. | NFR-DUR-001, NFR-DUR-003, NFR-PRIV-004 | Storage durability and recovery design | Restore evaluation and applicable deployment decisions | Before backup acceptance |
| DEC-013 | Confirm the real-provider acceptance environment, test-data permissions, credentials, demonstration scope, and support for the required local stack. Includes the Attendee Elastic License 2.0 review. **License part resolved for this project's scope (2026-11-28):** OnMeeting is a non-commercial learning and portfolio project, and Attendee runs self-hosted and unmodified for our own use. ELv2's three limitations (no hosted or managed service for third parties, no license-key circumvention, keep notices) are not triggered. Re-review is needed before any commercial or public hosted offering. Not legal advice. | NFR-PORT-001, NFR-TEST-001, NFR-TEST-002 | Integration verification and deployment planning | Provider acceptance and release evaluation | Before real-provider runs, with setup reviewed by release |
| DEC-014 | **Provider decided (2026-11-28): SMTP.** Server, sender address, and credentials live in environment configuration; tests use a mock SMTP sender. Remaining: sender domain, recipient policy (internal and external) and the attachment policy for recap emails. | FR-OUT-004, NFR-PRIV-006 | Output delivery design (ADR-0009) | Real email sending | Before any real recap is sent |
| DEC-015 | **Provider decided (2026-11-28): the company's own self-hosted AI server, reached through an internal endpoint with an issued API key.** Data stays inside company infrastructure. The endpoint URL and key live only in environment configuration and are never committed. **Required languages (2026-11-28): Uzbek, Russian, and English.** The company server supports all three (confirmed by the developer, 2026-11-28). Remaining: choose the voice, measure quality per language (`NFR-AIQ-011`), and set the maximum summary length. | FR-OUT-002, NFR-AIQ-011 | Speech provider evaluation (ADR-0008) | Summary audio acceptance | After TTS benchmarking |
| DEC-016 | **Closed (2026-11-28): live voice Q&A removed from the current scope by the developer.** Earlier note: postponed, with mentor approval to be sought later. `FR-AST-007` (read answers aloud) restores the TTS part of §2.4. Original text: Obtain written mentor approval for deferring live voice Q&A (deviation from original-task §2.4, §6, §8.6). If not approved, reschedule it as P0. | FR-AST-001, FR-AST-002, NFR-AIQ-009, NFR-PERF-002 | Scope review with mentor | Final deliverable acceptance | Before the Phase A demo plan is frozen |

## 10. Requirements Phase Exit Criteria

- The developer reviews the product vision, roles, functional and non-functional specifications, flows and edge cases, and the priority map. Any changes are recorded before implementation.
- The complete original assignment and essential prerequisites are accepted as P0, except for deviations recorded with mentor approval (DEC-016). Phase B is decided after Phase A review. P3 remains optional.
- Resolve priority ambiguities or assign them to a named future task. In particular, confirm the assignment’s FastAPI and LangGraph interpretation, the mandatory standalone text and voice Q&A versus additional current-task reporting, and the distinction between permitted mock dispatch and P1 task-system integration.
- Verify full ID coverage, dependencies, and acceptance ownership. Identify provisional quality targets, policy decisions, and provider evidence still needed, with a milestone for each.
- Obtain explicit developer approval to close Requirements & Problem Discovery and proceed to Technical Research. Research may resolve provider and feasibility questions before architecture approval. Application implementation remains gated by reviewed and approved requirements and architecture.

Current status is proposed for review. This document records the plan and the evidence required for delivery.
