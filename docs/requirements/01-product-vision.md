# OnMeeting Product Vision

> **Scope update (2026-11-27).** After a mentor review, the scope was refocused on one platform with a single core flow (Phase A), with native LiveKit meetings as a later Phase B. The Tasks module, Chrome extension, AI representation of absent members, and analytics were removed. Live voice Q&A is deferred pending written mentor approval. See [ADR-0007](../adr/0007-phase-a-scope-refocus.md). The original assignment remains the authority for the mandatory baseline.

## 1. Product Identity

- **Product** — OnMeeting
- **Project ID** — AI-APP-02
- **Product type** — Full-stack AI web application for meeting intelligence
- **Primary users** — Meeting participants and reviewers who need a reliable record of what was said and decided, and who need to share an approved recap
- **Development phase** — Architecture & Design (Phase 2 of the original assignment)

## 2. Product Vision

OnMeeting turns meetings into a verified record. It joins external meetings with a recording bot, or accepts a live browser recording or an uploaded file. It then produces a speaker-labeled transcript, an evidence-verified summary with decisions and action items, and a spoken audio version of the summary. Users review the results in the platform and can send an approved recap by email. They can also ask cited questions across their meetings and project documents.

## 3. Problem Statement

Decisions, risks, and commitments often remain buried in long recordings or scattered notes. Tracing a commitment back to the speaker and exact moment takes time, and people who missed a meeting need a quick, trustworthy catch-up. Teams need to verify owners, deadlines, and other details before an AI-generated recap is shared.

## 4. Proposed Solution — Phase A Core Flow

1. **Join and record.** An authorized user sends the OnMeeting bot to a Zoom, Google Meet, or Microsoft Teams meeting. The bot is provided by Attendee, the developer-approved primary provider, through a provider adapter ([ADR-0006](../adr/0006-attendee-meeting-bot-provider.md)). Live browser recording and file upload use the same pipeline.
2. **Transcribe and separate speakers.** Speech-to-text, diarization, and speaker labels. For bot meetings, meeting platform participant names can be used as unverified labels. Optional voice enrollment can identify enrolled teammates.
3. **Summarize with evidence.** LangGraph extracts the summary, decisions, action items, risks, and open questions. Decisions and action items become confirmed only after quote and meaning verification.
4. **Produce outputs.** A JSON transcript file and an MP3 summary audio file made with text-to-speech ([ADR-0008](../adr/0008-meeting-output-files.md)).
5. **Deliver.** Results appear inside the platform. A recap email is sent only after an authorized human approves it ([ADR-0009](../adr/0009-output-delivery.md)).

## 5. Core Product Pillars

- **Meeting capture and ingestion.**
  - Record external meetings through a self-hosted meeting bot service: Attendee as primary, with Recall.ai and Vexa as alternatives.
  - Record directly from the browser microphone, and upload audio or video files.
  - Native LiveKit meetings are Phase B.
- **Speaker-aware review.** Diarization, optional voice enrollment, meeting platform participant names for bot meetings, manual speaker and transcript corrections, and timestamp-synchronized playback.
- **Evidence-verified meeting intelligence.** Summaries, decisions, disagreements, risks, open questions, and owner-assigned action items, each linked to the speaker, timestamp, and supporting quote.
- **Meeting outputs and delivery.** A transcript file, summary audio, in-platform viewing and download, and approved recap email.
- **Cross-meeting and document retrieval.** RAG over transcripts and project documents with cited text answers. Live voice Q&A is deferred.
- **Human approval.** Authorized reviewers inspect the evidence, content, and recipients before a recap is sent or any other side-effect action runs.

## 6. Product Principles

- **Traceability.** Make source evidence easy to inspect, distinguish proposed findings from verified outcomes, and communicate uncertainty when evidence is incomplete.
- **Privacy and access control.** Enforce workspace and user access boundaries across recordings, transcripts, documents, output files, emails, and voice profiles. Verify authorization for every AI tool call and protect storage credentials and private content.
- **Human control.** Let users correct the record and require explicit approval for sensitive actions. Attribute statements to their actual sources.
- **Reliable processing.** Preserve recordings through supported recovery flows, surface processing failures, and keep retries and reprocessing consistent without duplicate outputs.

## 7. Engineering Strategy

- Reuse existing SDKs, APIs, and open-source solutions for established capabilities such as meeting bots and media transport, where they fit product and access-control requirements.
- Focus engineering effort on speech processing, speaker attribution, timeline alignment, evidence verification, retrieval quality, and reliable delivery.
- Establish an AI-ready foundation for reliable ingestion, source references, authorization, and durable workflow state. Integrate AI capabilities incrementally and evaluate each capability against representative inputs.
- Favor a modular, maintainable architecture with services justified by operational needs.
- Preserve the original assignment's mandatory features and deliverables. Record any approved deviation explicitly.

## 8. Expected Product Value

- Participants can revisit a decision or commitment by opening the relevant passage directly.
- Reviewers can check owners, risks, and open questions before an approved recap is emailed.
- People who missed a meeting can read the transcript or listen to the summary audio.
- Teams can retrieve context across meetings and project documents with citations.

## 9. Scope Boundaries

### Mandatory Original Assignment

- Browser live recording over WebSocket with incremental transcripts, reload and disconnect recovery, and full recording preservation. Asynchronous ingestion of MP3, WAV, M4A, OGG, MP4, and WEBM with visible job states and errors, reliable multi-hour processing, and accurate global timestamps.
- Speaker diarization, optional quality-checked voice enrollment and matching, editable labels for unknown speakers, speaker merge and rename, transcript correction, and a synchronized waveform and media player. Speaker changes must also update search metadata.
- Structured meeting intelligence with transcript verification before decisions and action items become confirmed, durable human approval for external or side-effect actions, and idempotent reprocessing.
- Indexing of transcripts and PDF, DOCX, TXT, and Markdown documents backed by object storage. Hybrid semantic and keyword search with reranking and metadata filters for date, speaker, meeting tag or project, and source type. Cited text and live voice Q&A with WebSocket speech-to-text, text-to-speech, and support for interrupting spoken responses.
  - **Deviation:** live voice Q&A is removed from the current scope (DEC-016 closed, 2026-11-28). Answers can still be played aloud (`FR-AST-007`).
- User and team isolation, protected recordings and voice profiles, safe media delivery, and a reproducible Docker Compose stack. The assignment names a FastAPI backend in its application deliverable and LangGraph design diagrams in its architecture deliverable.
- Editable C4 context, container, and component views, sequence diagrams, a database ER diagram, LangGraph design diagrams, and written rationale before implementation. Final deliverables include meaningful Git history, the containerized application, automated tests that run without paid AI calls, a README and demo, and an evaluation dataset and report covering speech and timeline quality, extraction precision and quote verification, retrieval Recall@k with and without reranking, and voice latency.
  - **Deviation:** voice latency evaluation depends on the deferred voice Q&A.

### Phase A Product Extensions

- External meeting capture through the Attendee meeting bot.
- JSON transcript file and MP3 summary audio.
- In-platform output delivery and approved recap email.

### Phase B (Later, Decided Separately)

Native LiveKit audio and video meetings and an AI meeting agent in native rooms. Phase A must not block them.

### Removed (2026-11-27, ADR-0007)

- Personal and team task management and task-board dispatch, which is superseded by the approved recap email.
- Permission-aware AI task reporting.
- The Chrome extension.
- AI representation of absent team members.
- Meeting and speaker analytics.

### Open Decisions and Optional Scope

- Attendee is the developer-approved primary meeting bot provider, with practical integration validation pending ([ADR-0006](../adr/0006-attendee-meeting-bot-provider.md)).
- Still open:
  - AI models and providers;
  - the email provider;
  - the TTS voice and languages;
  - retention and consent rules;
  - quantitative acceptance thresholds.
- Live meeting coaching, playback noise reduction, calendar or webhook simulation, and mixed-language support remain optional stretch goals from the original assignment.

[Original assignment](original-task.md) and [repository instructions](../../AGENTS.md).
