# OnMeeting — Agent Instructions

## Project Overview

- Project name: OnMeeting
- Project ID: AI-APP-02
- Project type: Full-Stack AI Web Application
- Product: AI-powered Meeting Intelligence Platform

## Product Scope

Scope was refocused on 2026-11-27 after mentor review (docs/adr/0007-phase-a-scope-refocus.md). docs/requirements/original-task.md remains the authority for the mandatory baseline.

Phase A (current, delivered first), one core flow:

1. The platform joins external meetings (Zoom, Google Meet, Microsoft Teams) through a meeting bot API. Attendee (self-hosted) comes first, behind the provider adapter from ADR-0006.
2. The bot records the meeting. OnMeeting transcribes it and separates speakers.
3. LangGraph extracts the summary, decisions, and action items, and verifies them against quotes.
4. OnMeeting produces a JSON transcript file and an MP3 summary audio file (TTS).
5. Outputs are delivered inside the platform, or by email after human approval.

Also in Phase A, because the original assignment requires them:

- Live browser microphone recording.
- Audio and video file upload.
- Speaker diarization and voice enrollment. Enrollment is optional for bot meetings, where platform participant names are unverified labels.
- Timestamp-synchronized transcripts and playback.
- Cross-meeting and document RAG with cited text Q&A.
- Human approval workflows.

Phase B (later, decided separately): native LiveKit meetings and an in-room meeting agent. Phase A must not block Phase B.

Removed from current scope (2026-11-28): live voice Q&A (STT, TTS, barge-in). This is a recorded deviation from original-task §2.4 and §8.6 (DEC-016 closed). Answers can still be played aloud (FR-AST-007).

Workspaces and roles (docs/adr/0010-simplified-workspaces-and-roles.md):

- Users create workspaces. There is no automatic personal workspace.
- A workspace with only its creator is private. Inviting people makes it shared.
- Roles are Owner and Member only. Projects are labels, not permission scopes.

Removed (keep IDs, mark Removed, never renumber):

- Tasks module and task reporting.
- Chrome extension.
- AI representation of absent members.
- Analytics.

## Engineering Strategy

- Reuse existing SDKs, APIs, and open-source solutions.
- Prioritize AI engineering over commodity features.
- Prefer modular and maintainable architecture.
- Avoid unnecessary microservices and overengineering.
- Preserve all mandatory original project requirements.
- Treat unconfirmed technology choices as proposals.

## Current Development Phase

Phase 2: Architecture & Design. Requirements and research are complete. The C4 views and ADRs exist. Sequence, ER, and LangGraph diagrams are next.

Do not implement application code until requirements
and architecture have been reviewed and approved.

## Development Workflow

1. Understand requirements.
2. Research technical alternatives.
3. Explain proposed decisions and trade-offs.
4. Document approved decisions.
5. Design architecture and database.
6. Implement incrementally.
7. Test and evaluate.

## Documentation

Store documentation in:

- docs/requirements/
- docs/research/
- docs/architecture/
- docs/diagrams/
- docs/adr/

Write repository documentation under docs/ in **Uzbek** (Latin script), decided by the developer on 2026-11-28. Keep these in English: `docs/requirements/original-task.md`, `AGENTS.md`, and `CLAUDE.md`. Keep IDs (FR, NFR, DEC, UF, EC), file names, code, commands, and widely used technical terms (for example STT, TTS, webhook, workspace, Owner, Member) unchanged.
Use Mermaid for editable architecture diagrams. Keep diagrams maximally simple and flowing top to bottom.

## Communication Rules

- Communicate with the developer in Uzbek.
- Explain technical concepts clearly.
- Explain why a technology or approach is selected.
- Do not make major architectural decisions independently.
- Do not invent evaluation results or completed functionality.
- Report assumptions, limitations, and unresolved questions.
- Keep changes focused on the assigned task.

## Security Requirements

- Enforce workspace and user access boundaries.
- Never expose secrets or credentials.
- Protect private recordings and voice profiles.
- Verify permissions for every AI tool call.
- Require human approval for sensitive actions.
- Never impersonate anyone.

## Git Rules

- Use meaningful conventional commit messages.
- Do not commit secrets.
- Do not commit or push without developer approval.
- Do not modify unrelated files.
- Commits and pushes are authored only by the developer. Never add Co-Authored-By trailers, Claude-Session lines, or 'Generated with Claude Code' text to commit messages or pull request descriptions. Never change git user.name or user.email.
