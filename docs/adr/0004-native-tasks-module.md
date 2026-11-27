# ADR-0004: Native Tasks Module Instead of Plane

- **Status** — **Superseded by [ADR-0007](0007-phase-a-scope-refocus.md) (2026-11-27).** The Tasks module is removed. Task-board dispatch is replaced by approved recap email ([ADR-0009](0009-output-delivery.md)). This record is kept for history.
- **Date** — 2026-11-27
- **Supersedes** — The Plane decision in [ADR-0003](0003-livekit-plane-and-recall-integrations.md), item 2. The LiveKit decision in ADR-0003 remains in force. The Recall.ai decision was later superseded by [ADR-0006](0006-attendee-meeting-bot-provider.md).
- **Scope** — Personal and team task management, project organization, and approved action item dispatch

Third-party facts below come from official repositories accessed on 2026-11-27. Module design details marked **proposed** need Phase 2 review.

## Context

ADR-0003 chose Plane as an independently deployed task-management system integrated through its API. The developer then required task management to run **inside the OnMeeting repository and application**. Reviewing that requirement surfaced these constraints:

- Plane is licensed under AGPL-3.0. Copying or modifying its code inside OnMeeting would risk bringing OnMeeting under AGPL obligations. Running it unmodified as a separate stack keeps it outside the repository's code.
- Plane brings its own database, Redis, object storage, workers, and web containers, with a documented minimum of 2 CPU cores and 4 GB RAM.
- Integration would require extra machinery:
  - permission mapping between a Plane API key and OnMeeting users;
  - a 60 requests per minute per key rate limit;
  - webhook verification and reconciliation after webhooks are disabled;
  - freshness labeling;
  - reconciliation of ambiguous writes without a documented idempotency key.
- OnMeeting requires private personal tasks that never appear in team outputs (`FR-TSK-001`, `NFR-PRIV-002`). It also requires current task data for AI reports (`FR-AST-004`, `NFR-AIQ-010`). Both are simpler when tasks live in OnMeeting's own database and authorization model.

The requirements already permit this choice:

- `FR-TSK-003` allows dispatch to "a task board or mock integration".
- `FR-TSK-004` states that "the task-management provider remains open".
- The original assignment allows a mock task board ([original assignment](../requirements/original-task.md) § 2.3).

### Alternatives reviewed

| Option | Finding | Outcome |
| --- | --- | --- |
| Plane, separate stack | AGPL-3.0, separate deployment and data stores. [Repository](https://github.com/makeplane/plane) | Rejected. It does not run inside the OnMeeting codebase. |
| Vikunja | "Most of this repository is licensed under AGPL‑3.0‑or‑later". Go and Vue stack. [Repository](https://github.com/go-vikunja/vikunja) | Rejected for the same license and stack reasons |
| Planka | "fair-code distributed under the Fair Use License" and a commercial license. [Repository](https://github.com/plankanban/planka) | Rejected. It is not a permissive license. |
| Focalboard | "This repository is currently not maintained." [Repository](https://github.com/mattermost-community/focalboard) | Rejected. It is unmaintained. |
| Kanboard | MIT, but "This application is in maintenance mode". PHP stack. [Repository](https://github.com/kanboard/kanboard) | Rejected. It is a separate PHP application in maintenance mode. |
| Native module | Task CRUD is commodity functionality. Permissively licensed UI libraries exist for the hard interface parts. | **Chosen** |

No reviewed option was an embeddable task-management *SDK* for a Python and FastAPI backend. The available projects are complete applications.

## Decision

1. Implement **Tasks** as a native module of the OnMeeting modular monolith ([ADR-0001](0001-modular-monolith-architecture.md)), stored in OnMeeting's PostgreSQL database and protected by the shared authorization module.
2. **Scope is limited to the requirements:**
   - personal and team tasks (`FR-TSK-001`);
   - assignment, status, priority, deadlines, comments, and activity history (`FR-TSK-002`);
   - projects with list and Kanban views and filters (`FR-TSK-005`);
   - conversion of approved action items into tasks with a source reference (`FR-TSK-003`, `FR-TSK-004`).
   Plane-style cycles, modules, and advanced views are out of scope unless separately approved.
3. **Reuse at the library level**, not the product level. Candidate frontend libraries are `dnd-kit` (MIT, verified) for drag-and-drop boards, plus TanStack Table and shadcn/ui, which are already listed in the assignment's stack options. Their licenses must be confirmed at dependency selection.
4. Creating a task from a meeting action item **still goes through the human approval workflow**. Execution uses the approval and execution ledger, with the internal Tasks module as the destination ([LangGraph and AI workflows research](../research/06-langgraph-and-ai-workflows.md) § 7).
5. **Proposed:** external task tools such as Plane or Jira may later be added as optional *export adapters* behind the integrations module. The native module remains the source of truth.

## Consequences

- **Positive.**
  - No separate task stack or license exposure from embedding an AGPL application.
  - No rate limits or webhook synchronization.
  - One permission model for tasks, retrieval, and AI tools.
- **Positive.** Task reports read current records from the same database (`NFR-AIQ-010`). Approved dispatch can link the task, approval, and ledger records in one local transaction, which simplifies duplicate prevention (`NFR-CONS-003`, QT-11).
- **Positive.** Personal-task privacy is enforced by the same authorization queries used everywhere else (`NFR-PRIV-002`).
- **Negative.** OnMeeting owns task UI, data model, and migrations, which adds development time within the three-week plan. It also lacks the richer features of mature task products.
- **Negative.** The product vision's preference for reusing an existing task-management solution ([product vision](../requirements/01-product-vision.md) § 7) is satisfied only at the library level. This ADR records the reason for that deviation.
- **Changed requirement interpretation.** `FR-TSK-006` (stale or unavailable external task data) mostly applies to future export adapters. For the native module, it covers database or service unavailability.

## Follow-up

- Task data model, status set, deadline and overdue rules, and time zones belong to the ER design and DEC-007.
- Update the MVP plan and product vision wording about the task provider when the requirements documents are next revised.
- The Phase 2 C4 container view shows no external task system.

## Related Requirements

`FR-TSK-001`, `FR-TSK-002`, `FR-TSK-003`, `FR-TSK-004`, `FR-TSK-005`, `FR-TSK-006`, `FR-AST-004`, `FR-ANA-002`, `NFR-PRIV-002`, `NFR-AIQ-010`, `NFR-CONS-003`, `NFR-INT-002`. This ADR resolves the provider selection part of DEC-007. Status, deadline, time zone, and analytics semantics remain open.
