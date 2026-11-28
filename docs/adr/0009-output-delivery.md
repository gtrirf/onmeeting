# ADR-0009: Output Delivery — In the Platform and by Approved Email

- **Status** — Accepted (developer decision). The email provider is open.
- **Date** — 2026-11-27
- **Scope** — How users receive transcripts, summaries, and summary audio (`FR-OUT-003`, `FR-OUT-004`)

## Context

The Phase A flow ([ADR-0007](0007-phase-a-scope-refocus.md)) delivers outputs inside OnMeeting or by email. The original assignment requires human approval before external or side-effect actions, naming "sending recap summaries" and task-board dispatch as examples ([original-task.md](../requirements/original-task.md) §2.3). The Tasks module is removed, so the **approved recap email** is the side-effect action that carries verified action items. It supersedes `FR-TSK-003`.

## Decision

1. **In-platform delivery** needs no approval for users who already have access to the meeting:
   - The meeting page shows the speaker-labeled transcript, the summary and findings, and a player for the summary audio.
   - The transcript JSON and summary MP3 can be downloaded through authorized, short-lived links. Storage paths are never exposed (`NFR-SEC-004`).
2. **Email delivery** is an approval-gated action that runs through the Action Approval workflow:
   - durable request;
   - exact payload and recipients bound to a version;
   - permission recheck before sending;
   - execution ledger that prevents a second send ([research 06](../research/06-langgraph-and-ai-workflows.md) § 7).
3. **Email content (proposed).**
   - Summary, verified decisions, and verified action items with owners and deadlines where stated.
   - Links back to the meeting page and to the files.
   - Links require sign-in by default.
   - Attaching files directly would move data outside access control, so attachments are allowed only if an approved policy permits them (DEC-005, DEC-014).
4. **Recipients (proposed).** By default, only workspace members who can access the meeting. Any external recipient must be shown to the approver explicitly and is subject to the approved disclosure policy.
5. **Provider.**
   - Email is sent through an `EmailSender` port.
   - The provider is **SMTP** (decided 2026-11-28, DEC-014). Server, sender, and credentials live only in environment configuration.
   - Automated tests use a mock sender (`NFR-TEST-001`).

## Consequences

- **Positive.** One approval path covers the mandatory side-effect requirement and the new delivery need. No task-board integration is needed.
- **Negative.**
  - Email adds sender configuration, secrets, and deliverability work.
  - Recipient and attachment policy must be decided before real email is sent.
- **Positive.** The approval graph, ledger, and recheck design from research 06 remain unchanged. Only the executor changes from task creation to email sending.

## Related Requirements

`FR-OUT-003`, `FR-OUT-004`, `FR-APR-001`, `FR-APR-002`, `FR-APR-003`, `FR-TSK-003` (superseded), `NFR-SEC-004`, `NFR-CONS-003`, `NFR-PRIV-003`, `NFR-PRIV-006`, `NFR-TEST-001`. Adds DEC-014.
