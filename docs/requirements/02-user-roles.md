# OnMeeting Target Users and User Roles

Task 02 · Requirements & Architecture

> **Updated 2026-11-28 ([ADR-0010](../adr/0010-simplified-workspaces-and-roles.md)).**
> - Workspaces are now created by users; there is no automatic personal workspace.
> - Two roles remain: Owner and Member. Admin and Project Manager are removed, and Guest is deferred to Phase B.
> - Projects are labels, not permission scopes.
>
> Earlier task, reporting, and absent-member items were removed on 2026-11-27 ([ADR-0007](../adr/0007-phase-a-scope-refocus.md)). The previous five-role model remains in the Git history.

## 1. Target Users

| User group | Primary needs |
| --- | --- |
| Individual users | Record, upload, or send a bot to their meetings in their own workspace, and get a transcript, summary, and summary audio. |
| Teams | Share meetings, transcripts, and documents in a common workspace, and send approved recaps to colleagues. |
| People who missed a meeting | Catch up through the transcript, the summary audio, and cited answers. |

## 2. Workspaces

- A registered user has one account. **No workspace is created automatically.**
- A user can **create any number of workspaces** and becomes the **Owner** of each.
- A workspace that nobody else has joined is **private by construction**.
- The Owner can **invite people** into a workspace to make it shared.
- One user can belong to several workspaces, with a different role in each.
- Every meeting, recording, transcript, document, output file, and recap belongs to exactly one workspace. Access is decided by membership in that workspace.
- Meetings and documents can carry a **project or tag label** for filtering and search. The label grants no access.

```mermaid
flowchart TB
    User["Registered user"] -->|"Creates or is invited to"| Workspace["Workspace"]
    Workspace -->|"Membership with a role"| Role["Owner or Member"]
    Workspace -->|"Contains"| Content["Meetings, transcripts, documents, outputs"]
    Content -.->|"Optional label"| Tag["Project or tag"]
```

## 3. Roles

| Role | Can do | Cannot do |
| --- | --- | --- |
| **Owner** | Everything a Member can. Also: rename and delete the workspace, invite and remove members, change roles, and approve recap emails. | — |
| **Member** | Send the meeting bot, record from the microphone, upload files and documents, review and correct transcripts and speakers, download outputs, ask cited questions, propose recap emails. | Manage members or the workspace. Approve recaps in a shared workspace, unless the approval policy (DEC-008) allows it. |

Governance rules:
- Every workspace keeps at least one Owner.
- The last Owner must transfer ownership or delete the workspace before leaving.

Voice profiles are personal: only their owner can manage them, and roles grant no access to another person's samples or derived data.

## 4. Authorization Model

For each request, the backend checks:
- the authenticated user;
- an active membership in the resource's workspace;
- the role;
- the requested operation;
- any required approval.

Anything not explicitly allowed is denied. Access never crosses a workspace boundary.

| Resource or action | Owner | Member |
| --- | --- | --- |
| Workspace settings and deletion | Yes | — |
| Members and roles | Yes | — |
| Meetings, recordings, bot capture, upload | Yes | Yes |
| Transcripts and speaker labels | View and correct | View and correct |
| Documents | Upload and manage | Upload and manage |
| Output files (JSON transcript, MP3 summary) | View and download | View and download |
| Recap email | Propose and approve | Propose |
| Cited text Q&A | Yes | Yes |
| Own voice profile | Own only | Own only |

## 5. AI Assistant Authorization

The assistant is a scoped service identity with no privileges of its own.
- It acts only within the requesting user's current permissions, checked by the backend for every retrieval and tool call.
- Source access is checked before any content is sent to a model.
- The assistant never impersonates anyone.
- Meeting platform participant names are unverified labels, not identities.

## 6. Integration Access Boundaries

| Integration | Boundary |
| --- | --- |
| External meeting bot (Attendee) | Check the requester's membership in the destination workspace and recording consent before sending a bot. Verify incoming events and bind them to the original capture request. Keep the Attendee API key, webhook secret, and Zoom credentials server-side. |
| Email delivery | Send only approved recaps to the approved recipients. Prefer sign-in links over attachments ([ADR-0009](../adr/0009-output-delivery.md)). |
| Object storage | Authorize each playback, upload, or download. Use short-lived access and keep credentials and paths private. |
| RAG retrieval | Filter by workspace before retrieving anything. Recheck access before sending excerpts to a model or opening a citation. |
| Native LiveKit meetings (Phase B) | Defined in Phase B, including how invited participants (Guest) are admitted. |

## 7. Security and Edge Cases

| Case | Handling |
| --- | --- |
| Cross-workspace access | Validate the workspace for every reference, query, job, cache entry, and delivery. |
| Removed member | Deny new operations at once. Recheck pending jobs and approvals that depend on the membership. |
| Role change | Use the current role at the point of use. Recheck queued approvals. |
| Voice profile privacy | Protect samples and derived data. Withdrawal disables future matching. |
| Recording consent | Check consent before capture. Handle withdrawal and late joiners by the approved policy (DEC-005). |
| Prompt injection | Treat transcripts and documents as data. Backend checks decide every tool call. |

## 8. Open Decisions

| Decision | Question |
| --- | --- |
| DEC-003 | Account verification and recovery, session and invitation expiry, ownership transfer, and workspace deletion. |
| DEC-005 | Consent, retention, and deletion across capture sources and voice enrollment. |
| DEC-008 | Who approves recap emails: the requester in a single-member workspace, an Owner in a shared one, and whether requester and approver must differ. |

[Original assignment](original-task.md), [product vision](01-product-vision.md), [repository instructions](../../AGENTS.md).
