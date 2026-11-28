# ADR-0008: Meeting Output Files — JSON Transcript and MP3 Summary Audio

- **Status** — Accepted (developer decision). Detailed schema and provider choices are proposals.
- **Date** — 2026-11-27
- **Scope** — The two files OnMeeting produces for every processed meeting (`FR-OUT-001`, `FR-OUT-002`)

## Context

The Phase A flow ([ADR-0007](0007-phase-a-scope-refocus.md)) ends with two outputs:

- a **transcript file**, which is the speech-to-text result with speakers and timestamps;
- an **audio file of the meeting summary**, produced by text-to-speech.

Both must be reproducible from a specific transcript revision and finding set, and both must respect workspace access ([research 06](../research/06-langgraph-and-ai-workflows.md) § 3.6).

## Decision

1. **Transcript file: JSON.** One file per transcript revision. Proposed content:
   - meeting metadata: meeting ID, title, start time, capture source;
   - `transcript_revision_id`;
   - a speaker list: label, display name, and **label source** (`diarization`, `enrollment`, `meeting_platform_name`, or `manual`);
   - ordered segments: `start_ms`, `end_ms`, speaker reference, text.
   The exact schema is defined in Phase 2 design (ER and API).
2. **Summary audio file: MP3.**
   - It is synthesized from the stored **summary text** of the active finding set: the executive summary plus verified decisions and action items.
   - The text used is stored next to the audio, so a user can always read what was spoken.
   - TTS goes through the AI provider gateway, using a batch TTS profile with local or company TTS per data policy ([ADR-0002](0002-hybrid-ai-provider-architecture.md)). FFmpeg encodes the MP3.
3. **Regeneration.**
   - A new transcript revision creates a new JSON file.
   - A new or edited summary creates a new MP3.
   - Earlier files are superseded, not overwritten, so delivered links stay traceable (`NFR-CONS-001`).
4. **Labeling.**
   - The MP3 and its player are labeled as AI-generated speech.
   - Unverified findings are never read out as confirmed (`FR-INT-002`).

## Consequences

- **Positive.** JSON keeps all speaker and timing data, can be validated, and can be converted to other formats later. MP3 plays everywhere and suits email links.
- **Negative.** JSON is not comfortable for people to read as a file. The platform shows the readable transcript. A TXT or DOCX export can be added later without changing this decision.
- **Open.**
  - TTS provider: the company's own self-hosted AI server, reached through an internal endpoint with an API key (decided 2026-11-28, DEC-015). The key stays in environment configuration only. Required languages: Uzbek, Russian, and English, all supported by the company server (confirmed 2026-11-28). Still open: voice choice and measured quality per language.
  - The same TTS also reads assistant answers aloud (`FR-AST-007`).
  - Maximum summary length for audio.

## Related Requirements

`FR-OUT-001`, `FR-OUT-002`, `FR-STT-002`, `FR-SPK-001`, `FR-SPK-004`, `FR-INT-001`, `FR-INT-002`, `NFR-CONS-001`, `NFR-PRIV-003`, `NFR-AIQ-011`. Adds DEC-015.
