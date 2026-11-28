# ADR-0010: Simplified Workspaces and Roles — Owner and Member

- **Status** — Accepted (developer decision)
- **Date** — 2026-11-28
- **Scope** — Workspace model, roles, and project scoping

## Context

After the Phase A refocus ([ADR-0007](0007-phase-a-scope-refocus.md)), meetings reach OnMeeting through three sources: the Attendee bot, the browser microphone, and file upload. The earlier access model was designed for task management, native meetings, and project-scoped work. It had:

- one automatic personal workspace per user, plus team workspaces;
- five roles: Owner, Admin, Project Manager, Member, Guest;
- project-scoped permissions.

Most of that complexity no longer has a purpose. The original assignment still requires user and team access boundaries ([original-task.md](../requirements/original-task.md) §5), and project or tag filters in retrieval (§2.4).

## Decision

1. **Workspaces are created by users.** No workspace is created automatically at registration.
   - A user can create any number of workspaces and becomes the **Owner** of each.
   - A workspace with only its creator is private by construction.
   - The Owner can invite people into a workspace to make it shared.
   - This one mechanism covers both the user boundary and the team boundary.
2. **Two roles per workspace membership:**
   - **Owner** manages the workspace and its members, and can approve recap emails.
   - **Member** records, uploads, sends bots, reviews, asks questions, and proposes recaps.
   - A user can be an Owner in one workspace and a Member in another.
3. **Project is a label, not a permission scope.** Meetings and documents can carry a project or tag label for filtering and search. Access is decided only by workspace membership and role.
4. **Approval.** Only a workspace **Owner** approves recap emails, in every workspace (decided 2026-11-28, DEC-008). In a single-member workspace, the creator is the Owner.
5. **Removed or deferred roles.**
   - **Admin** is removed: the Owner covers it.
   - **Project Manager** is removed: there is no project scope.
   - **Guest** is deferred to Phase B. Native LiveKit meetings will need invited participants; a new decision will define it then.

## Consequences

- **Positive.**
  - The permission matrix shrinks to two roles.
  - Data model, API checks, and tests are simpler.
  - No special "personal workspace" rules are needed.
- **Positive.** User and team isolation are both still enforced by workspace membership (`FR-ACL-001`, `NFR-SEC-002`).
- **Negative.**
  - No delegated administration below the Owner, and no per-project access restrictions.
  - Restricting part of a team's material requires a separate workspace.
- **Changed requirements.**
  - `FR-WS-001` (personal workspace) is superseded by `FR-WS-002`.
  - `FR-ACL-003` (Project Manager scope) is removed.
  - `FR-ACL-004` (guest and external access) is deferred to Phase B.
  - `FR-AUTH-001`, `FR-WS-003`, `FR-WS-004`, `FR-WS-005`, and `FR-ACL-002` are updated for Owner and Member.

## Related Requirements

`FR-AUTH-001`, `FR-WS-001`–`FR-WS-005`, `FR-ACL-001`–`FR-ACL-004`, `FR-OUT-004`, `NFR-SEC-002`, `NFR-SEC-003`, `UF-001`–`UF-003`, `UF-020`, `EC-AUTH-005`. Updates DEC-003, DEC-004, and DEC-008.
