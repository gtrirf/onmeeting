# OnMeeting Target Users and User Roles

Task 02 · Requirements & Architecture

The account and workspace requirements below establish the scope for access. The role defaults, resource grants, and authorization behavior are proposed for review.

> **Scope update (2026-11-27).** Task management, task reporting, AI representation of absent members, analytics, and the Chrome extension were removed. Native LiveKit meetings and shared voice answers moved to Phase B. The Project Manager role stays as an approver role. See [ADR-0007](../adr/0007-phase-a-scope-refocus.md). Affected rows below keep their text with a status note.

## 1. Target Users

User groups describe needs and can overlap. Workspace permissions depend on membership and resource access.

| User group | Primary needs and use cases |
| --- | --- |
| Individual users | Record or upload meetings in a private workspace, search their own notes and transcripts, and review their own action items. (Personal task tracking removed 2026-11-27.) |
| Developers | Find technical decisions and commitments, revisit the supporting discussion or specification, and update assigned engineering tasks. |
| Project managers | Review progress and blockers for assigned projects, verify action item ownership, and coordinate follow-up with cited reports. |
| Team leaders | Review progress across authorized team projects, identify unresolved work, and review proposed actions where delegated. |
| Business owners | Review authorized business commitments, risks, and delivery progress. Manage workspace governance when assigned the applicable role. |
| Remote employees | Catch up asynchronously through approved recordings, transcripts, and citations. Use text or voice to check current assignments and progress. |
| External meeting participants | Join invited client, partner, or interview meetings and view specific follow-up materials when separately authorized. |

## 2. Account and Workspace Structure

Workspace is the common conceptual entity with two types, Personal Workspace and Team Workspace. These types describe access boundaries at the product level. Each registered user has one account and receives one private personal workspace. A user can create or join multiple team workspaces. Team roles belong to workspace memberships, so a user may be an owner in one workspace and a member in another. Personal resources and resources in each team workspace have separate access boundaries. Workspace ownership or administration never grants access to another user's personal workspace.

In the proposed model, a Guest holds a team workspace membership with access limited to explicitly shared resources and authorized meetings. An External Meeting Participant receives a meeting-specific grant to join an authorized meeting. The grant confers no workspace membership, workspace role, or access to meeting artifacts.

```mermaid
flowchart LR
    Workspace["Workspace"] -->|"Type"| Personal["Personal Workspace"]
    Workspace -->|"Type"| Team["Team Workspace"]
    Account["Registered user account"] -->|"Has exactly one private workspace"| Personal
    Account -->|"Can hold memberships in multiple teams"| Membership["Workspace membership"]
    Membership -->|"Applies to one"| Team
    Membership -->|"Carries a role within that workspace"| Role["Workspace role, including Guest"]
    Membership -.->|"May have assigned project scope"| Project["Project"]
    Team -->|"Contains"| Project
    Personal -->|"Contains"| Private["Private personal resources"]
    Team -->|"Contains"| Shared["Team resources"]
    External["External meeting participant"] -->|"Receives a meeting-specific grant"| Grant["Meeting access grant"]
    Grant -->|"Applies to one"| Meeting["Authorized meeting"]
    Shared -->|"Includes"| Meeting
```

## 3. User Roles

| Proposed role | Responsibilities and privileges | Restrictions |
| --- | --- | --- |
| Workspace Owner | Govern the team workspace, appoint administrators, manage membership, and control ownership transfer and workspace lifecycle. | Content operations still require resource authorization. Sensitive actions follow the approval policy. Other users' personal workspaces are outside this role's scope. |
| Workspace Admin | Maintain team settings and manage non-owner memberships and routine access administration within delegated powers. | Owner-level operations and appointment of other admins are reserved to the owner in this proposal. Content access remains resource-scoped. |
| Project Manager | Coordinate assigned projects and their shared materials, and review and approve meeting recaps and other side-effect actions within the project scope. Task management duties were removed on 2026-11-27 (ADR-0007). | Project Manager privileges apply only to assigned projects unless an additional explicit permission is granted. Project assignments do not confer workspace administration. |
| Member | Participate in authorized meetings and contribute to shared resources according to assigned permissions. | Workspace governance, membership administration, and approval powers require separate authorization. |
| Guest | Hold a limited team workspace membership, participate in authorized meetings, and view explicitly shared team resources within the scope and duration of the applicable grants. | No default workspace browsing, administration, or approval privileges. Meeting participation alone grants no access to recordings, transcripts, documents, or prior meetings. |

### Proposed Workspace Governance Rules

- Every team workspace must have at least one owner.
- The last owner must transfer ownership before leaving the workspace.
- Administrators cannot promote themselves to owners.
- Personal workspaces cannot have additional human members.

## 4. Authorization Model

Use role-based access control (RBAC) to determine which operations a membership can perform. Apply resource-level authorization to determine where those operations are allowed. For each request, the backend checks the authenticated principal, active workspace membership or applicable meeting grant, resource workspace, project assignment, resource visibility, operation, and any approval requirement. Unspecified access is denied. A specific share grants only its defined operations and does not cross a workspace boundary.

### Proposed Permission Matrix

The matrix describes team workspace defaults. Every content operation remains subject to the resource check. Personal workspace resources are accessible to their account holder, with the voice profile protections below.

| Resource or action | Workspace Owner | Workspace Admin | Project Manager | Member | Guest |
| --- | --- | --- | --- | --- | --- |
| Workspace management | Manage settings, ownership transfer, and lifecycle | Manage delegated settings | — | — | — |
| Membership management | Invite, revoke, and assign roles | Manage non-owner memberships within delegated powers | — | — | — |
| Meetings and participants | Host or manage with meeting permission | Host or manage with meeting permission | Host or manage authorized project meetings | Join or host with permission | Join only an authorized meeting |
| Audio and video recordings | View or manage with media permission | View or manage with media permission | View or manage authorized project media | View or contribute with media permission | View only if separately shared |
| Transcripts | View or correct with transcript permission | View or correct with transcript permission | View or correct authorized project transcripts | View or correct with transcript permission | View only if separately shared |
| Personal tasks | **Removed (2026-11-27, [ADR-0007](../adr/0007-phase-a-scope-refocus.md)).** | — | — | — | — |
| Team tasks | **Removed (2026-11-27, [ADR-0007](../adr/0007-phase-a-scope-refocus.md)).** | — | — | — | — |
| Projects | Create or administer within workspace authority | Create or administer within delegated authority | Manage assigned projects | Access assigned or shared projects | — |
| Project documents | View or manage with document permission | View or manage with document permission | View or manage documents in assigned projects with resource access | View or contribute with document permission | View only if separately shared |
| Voice profiles | Own enrollment only | Own enrollment only | Own enrollment only | Own enrollment only | Own enrollment only if registered |
| AI conversations | Own history, subject to current source access | Own history, subject to current source access | Own history, subject to current source access | Own history, subject to current source access | Authorized meeting voice interaction only by default |
| AI-generated reports | **Removed (2026-11-27, [ADR-0007](../adr/0007-phase-a-scope-refocus.md)).** Team and task reports were removed with analytics and the Tasks module. | — | — | — | — |
| Meeting output files (transcript JSON, summary MP3) | View or download with meeting access | View or download with meeting access | View or download in assigned projects | View or download with meeting access | Only if separately shared |
| Recap emails | Propose and approve when designated | Propose and approve when designated | Propose and approve for assigned projects | Propose with action permission | — |
| Human approval workflows | Propose with action permission and review when designated | Propose with action permission and review when designated | Propose in assigned projects and review when designated | Propose with action permission and review when designated | — |

Voice profile samples and derived voice data are private. The user controls enrollment, and authorized matching services use voice data only within the permitted scope. Workspace roles do not grant access to another person's samples or derived data.

Meeting join, recording, replay, transcript access, and export are distinct operations. Governing a workspace or hosting a meeting does not itself grant each of those operations. AI conversations are private by default. A shared report requires authorization for the report and its underlying information, including when a recipient reopens it after their permissions change.

## 5. AI Assistant Authorization

The AI Assistant acts as a scoped service principal. Any meeting presence is tied to that service identity. Its operations are limited by the requesting user's delegated permissions, resource-level authorization, audience authorization for shared outputs, and applicable human approval policies. Human workspace roles are assigned through human memberships only.

- **Act within delegated permissions.** The assistant has no unrestricted administrative privilege. Backend services enforce the requesting user's current permissions for every retrieval and tool call, regardless of model instructions. Authorize access before fetching private content, check source access before passing any content to a model, and apply the same rules to citations, conversation history, and report access.
- **Use current task data.** **Removed (2026-11-27, [ADR-0007](../adr/0007-phase-a-scope-refocus.md)).** Authorized users can request current task and team progress reports in text or voice outside meetings. Fetch authorized records from the task-management system at report time. If current data is unavailable, indicate that limitation. Exclude private personal tasks from team reports, including their totals, summaries, and citations.
- **Authorize the meeting audience.** **Deferred to Phase B (2026-11-27, [ADR-0007](../adr/0007-phase-a-scope-refocus.md)).** For a shared spoken response, determine the intended listeners and use only sources that both the requester and every intended listener may access. Apply this check before retrieval and confirm audience access before playback. If the audience cannot be verified or changes mid-response, withhold or stop the response and reassess access. Limit any follow-up to an authorized audience.
- **Report on absent teammates with evidence.** **Removed (2026-11-27, [ADR-0007](../adr/0007-phase-a-scope-refocus.md)).** Attribute claims to authorized task records, meeting quotes, or document passages. Mark uncertainty where evidence is incomplete. The assistant speaks as itself and must never impersonate a teammate or make commitments on their behalf.
- **Require explicit human approval.** Sensitive mutations and external actions require an authorized reviewer to approve the specific action, target, and recipients. Persist the pending decision across restarts. Before execution, recheck the initiator's and approver's current permissions and verify that the approved action still matches the request.

## 6. Integration Access Boundaries

OnMeeting remains responsible for authorization when a third party processes data or performs actions on its behalf. Integration credentials carry only the access necessary for the authorized operation. Provider-specific authentication and identity mapping are open design decisions.

| Integration | High-level authorization boundary |
| --- | --- |
| Native LiveKit meetings (Phase B) | Verify meeting admission before granting room access. Constrain room privileges to permitted participation, moderation, or recording. Treat the assistant as a scoped participant and apply the audience rules before it speaks. |
| External meeting bots (Attendee primary, self-hosted) | Check authority to request capture, the target meeting, authorized destination workspace, and applicable recording consent. Verify incoming events and associate recordings with the authorized capture request before importing them. Keep the Attendee API key, webhook secret, Zoom app credentials, and any signed-in bot accounts server-side, and limit Attendee administration to operators. |
| Chrome extension | **Removed (2026-11-27, [ADR-0007](../adr/0007-phase-a-scope-refocus.md)).** Authenticate the user, check capture permission and the destination workspace, and limit capture to the user-authorized browser source. Recheck upload access when capture resumes or the destination changes. |
| Integrated task-management systems | **Removed (2026-11-27, [ADR-0007](../adr/0007-phase-a-scope-refocus.md)).** Map authorized operations to the correct workspace, project, and task. Enforce OnMeeting and applicable provider permissions before data retrieval, and require approval for sensitive writes. Broad connector credentials cannot enlarge the user's access. |
| Email delivery | Send only approved recaps to the approved recipients. Keep sender credentials server-side, and prefer sign-in links over attachments ([ADR-0009](../adr/0009-output-delivery.md)). |
| Object storage | Authorize playback, upload, or download against the specific object and operation. Use restricted access with a defined lifetime, and keep storage credentials and internal paths private. |
| RAG retrieval | Constrain candidate retrieval by workspace and authorized resource scope before accessing private content. Recheck source access before sending excerpts to the model or opening citations. Apply revocation to derived material and cached results as well as source files. |

## 7. Security and Edge Cases

| Case | Required boundary or proposed handling |
| --- | --- |
| Cross-workspace data leakage | Validate workspace scope for every resource reference, query, background job, cache entry, and delivery operation. Check related resources independently when a report combines sources. |
| Revoked memberships | Deny new operations under the revoked membership. Recheck open sessions, pending jobs and approvals, media access, and saved conversations or reports that depend on the membership. |
| Role changes | Evaluate the current role and resource permissions at the point of use. Reassess previously queued actions and active moderation privileges after a role change. |
| Unauthorized meeting links | Verify the recipient or an applicable invitation grant at admission. Deny access if the link is invalid, revoked, expired, or scoped to another meeting. |
| Guest access expiration | Stop access when the relevant grant expires or is revoked. Check downstream artifacts separately and end active access covered by the expired grant. |
| Voice profile privacy | Protect enrollment samples and derived voice data. Limit matching to the authorized scope and ensure withdrawal can disable future matching. Retention and deletion rules require review. |
| Recording consent | Verify applicable consent before capture begins and handle withdrawal and late joiners under the approved consent policy. The policy still needs to define notice, consent evidence, and when capture must pause or stop. |
| Stale permissions | Revalidate long-running operations at release or execution. Bound the lifetime of cached decisions and integration grants. Deny access when current authorization cannot be established. |
| Unauthorized AI tool execution | Enforce operation, resource, and approval checks in backend services. Treat prompts, transcripts, and retrieved documents as data, including when they contain instructions to perform an action. |
| Shared voice responses with restricted information (Phase B) | Use the intersection of listeners' access rights and recheck it before playback and on audience changes. Withhold or stop playback if the shared response could disclose restricted content. |

## 8. Open Decisions

The original assignment requires user and team access isolation, private handling of recordings, transcripts, documents and voice profiles, safe media delivery, and durable human review for actions with external effects. It also requires cited cross-meeting and document Q&A. [Original assignment](original-task.md).

OnMeeting's product vision originally added native meetings with live AI participation, broader capture integrations, personal and team task management, standalone reporting from current task data, and evidence-based reporting about absent teammates. Since 2026-11-27 ([ADR-0007](../adr/0007-phase-a-scope-refocus.md)), only external meeting bot capture and output delivery remain in Phase A, native meetings are Phase B, and the task, reporting, and absent-member items are removed. The account and workspace structure specified for Task 02 and the proposed role defaults and resource checks describe how OnMeeting could enforce those boundaries. [Product vision](01-product-vision.md), [repository instructions](../../AGENTS.md).

| Decision | Questions to resolve |
| --- | --- |
| Workspace governance | Can a workspace have multiple owners? How do ownership transfer, recovery, workspace deletion, and administrator delegation work? |
| Project scope and sharing | Who assigns managers and grants exceptions? Which project permissions extend to linked meetings and documents, and which require explicit access? |
| External participation | Which identity checks, invitation types, guest lifetimes, and post-meeting artifact grants should apply? |
| Consent and retention | How are notices, consent, withdrawal, retention, and deletion handled across capture sources and voice enrollment? |
| Approval authority | Which actions require approval, who may approve them, when does approval expire, and when must requester and approver be different people? |
| AI audience and history | How are listeners identified, how are audience changes reflected in playback, and how should saved answers and reports behave after source access changes? |
| Integration enforcement | How will identities, external roles, and revocations map to OnMeeting permissions, and what maximum revocation delays are acceptable? |
