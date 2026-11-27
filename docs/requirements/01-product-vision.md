# OnMeeting Product Vision

## 1. Product Identity

- **Product** — OnMeeting
- **Project ID** — AI-APP-02
- **Product type** — Full-stack AI web application for meeting and team intelligence
- **Primary users** — Meeting participants, project leads, and teammates who need to review decisions or follow up on commitments
- **Development phase** — Requirements & Architecture

## 2. Product Vision

OnMeeting gives teams a shared record of what was discussed, what was decided, and who committed to follow-up work. Teams can hold meetings in OnMeeting, capture meetings held elsewhere, or bring existing recordings and project documents into the workspace. They can review the evidence, manage work arising from meetings, and ask questions in text or voice across the sources they have permission to access.

## 3. Problem Statement

Decisions, risks, and commitments often remain buried in long recordings or scattered across notes and task boards. Project documents may explain the context, yet tracing a commitment back to the speaker and exact moment takes time. Teammates who miss a meeting need to catch up, and teams need a way to verify owners, deadlines, and other details before acting on an AI-generated recap.

## 4. Proposed Solution

Bring recordings and related documents into a meeting workspace with a speaker-labeled transcript synchronized to media playback. Let users correct speaker labels and transcript text and jump directly to the passage behind a finding. Extract structured meeting outcomes and verify decisions and action items against spoken evidence before recording them as confirmed. Give users a standalone text and voice assistant for questions across meetings, documents, and authorized task data. Keep sensitive actions pending until an authorized human approves them.

## 5. Core Product Pillars

- **Meeting capture and ingestion.** Host native audio and video meetings using LiveKit. Record external meetings through a self-hosted meeting bot service (Attendee, the developer-approved primary provider, with Recall.ai and Vexa as alternatives), capture browser audio through a Chrome extension, record directly from the microphone, and upload audio or video files for analysis.
- **Speaker-aware review.** Use diarization to distinguish speakers and optional voice enrollment to identify enrolled teammates. Support manual speaker and transcript corrections and timestamp-synchronized playback.
- **Evidence-verified meeting intelligence.** Surface summaries, decisions, disagreements, risks, open questions, and owner-assigned action items. Link decisions and action items to the speaker, timestamp, and supporting transcript quote.
- **Personal and team follow-through.** Manage personal and team tasks, reusing an existing task-management solution where practical. Authorized users can request current task and team progress reports from the standalone assistant in text or by voice without starting or attending a meeting. For each report, the assistant retrieves current data from the task-management system within the requesting user's permissions. Report on absent teammates using authorized evidence, with clear attribution and uncertainty where the record is incomplete.
- **Cross-meeting and document retrieval.** Use retrieval-augmented generation (RAG) to answer questions across meeting transcripts and project documents with citations to playable media or document passages. In native meetings, the AI assistant can participate interactively by voice, answering questions about team tasks, previous meetings, and project documents using sources the requesting user is authorized to access.
- **Human approval.** Allow authorized reviewers to inspect the evidence and proposed action before approving sensitive actions such as publishing notes, sending a recap, or exporting tasks.

## 6. Product Principles

- **Traceability.** Make source evidence easy to inspect, distinguish proposed findings from verified outcomes, and communicate uncertainty when evidence is incomplete.
- **Privacy and access control.** Enforce workspace and user access boundaries across recordings, transcripts, documents, tasks, and voice profiles. Verify authorization for every AI tool call and protect storage credentials and private content.
- **Human control.** Let users correct the record and require explicit approval for sensitive actions. Attribute statements to their actual sources and keep the assistant's identity distinct from the people it reports on.
- **Reliable processing.** Preserve recordings through supported recovery flows, surface processing failures, and keep retries and reprocessing consistent without duplicate outputs.

## 7. Engineering Strategy

- Reuse existing SDKs, APIs, and open-source solutions for established capabilities such as meeting transport and task management where they fit product and access-control requirements.
- Focus engineering effort on speech processing, speaker attribution, timeline alignment, evidence verification, retrieval quality, and real-time voice interaction.
- Establish an AI-ready foundation for reliable ingestion, source references, authorization, and durable workflow state. Integrate AI capabilities incrementally and evaluate each capability against representative inputs.
- Favor a modular, maintainable architecture with services justified by operational needs. Research alternatives and document trade-offs for review before finalizing technology choices or implementing application code.
- Preserve the original assignment's mandatory features and deliverables throughout planning. Track approved extensions separately so their sequencing does not displace baseline requirements.

## 8. Expected Product Value

- Participants can revisit a decision or commitment by opening the relevant passage directly.
- Project leads can review owners, risks, and open questions before distributing a recap or updating a task board.
- Absent teammates can catch up from cited recordings, documents, and authorized task records.
- Teams can retrieve context across meetings and project documents and use text or voice according to their workflow.

## 9. Scope Boundaries

### Mandatory Original Assignment

- Browser live recording over WebSocket with incremental transcripts, reload and disconnect recovery, and full recording preservation. Asynchronous ingestion of MP3, WAV, M4A, OGG, MP4, and WEBM with visible job states and errors, reliable multi-hour processing, and accurate global timestamps.
- Speaker diarization, optional quality-checked voice enrollment and matching, editable labels for unknown speakers, speaker merge and rename, transcript correction, and a synchronized waveform and media player. Speaker changes must also update search metadata.
- Structured meeting intelligence with transcript verification before decisions and action items become confirmed, durable human approval for external or side-effect actions, and idempotent reprocessing.
- Indexing of transcripts and PDF, DOCX, TXT, and Markdown documents backed by object storage. Hybrid semantic and keyword search with reranking and metadata filters for date, speaker, meeting tag or project, and source type. Cited text and live voice Q&A with WebSocket speech-to-text, text-to-speech, and support for interrupting spoken responses.
- User and team isolation, protected recordings and voice profiles, safe media delivery, and a reproducible Docker Compose stack. The assignment names a FastAPI backend in its application deliverable and LangGraph design diagrams in its architecture deliverable. Any proposed departure requires review against the assignment.
- Editable C4 context, container, and component views, sequence diagrams, a database ER diagram, LangGraph design diagrams, and written rationale before implementation. Final deliverables include meaningful Git history, the containerized application, automated tests that run without paid AI calls, a README and demo, and an evaluation dataset and report covering speech and timeline quality, extraction precision and quote verification, retrieval Recall@k with and without reranking, and voice latency.

### Approved Product Extensions

Native LiveKit meetings, interactive AI voice participation in native meetings, third-party meeting bots, Chrome extension capture, personal and team task management, permission-aware AI task reporting, standalone assistant access, and evidence-based reporting about absent team members extend the assignment baseline. Browser live microphone recording, uploaded media analysis, and text and voice Q&A over meetings and documents already belong to that baseline.

### Open Decisions and Optional Scope

Attendee is the developer-approved primary meeting bot provider, with practical integration validation pending ([ADR-0006](../adr/0006-attendee-meeting-bot-provider.md)). Task management is a native OnMeeting module ([ADR-0004](../adr/0004-native-tasks-module.md)). AI models and providers and the remaining architecture choices are pending review. Release sequencing, retention and consent rules, supported languages, and quantitative acceptance thresholds will be defined during requirements and architecture work. Live meeting coaching, playback noise reduction, calendar or webhook simulation, and mixed-language support remain optional stretch goals from the original assignment.

[Original assignment](original-task.md) and [repository instructions](../../AGENTS.md).
