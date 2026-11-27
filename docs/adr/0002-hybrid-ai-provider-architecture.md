# ADR-0002: Hybrid, Provider-Agnostic AI Architecture

- **Status** — Accepted (architecture direction from the developer)
- **Date** — 2026-11-27
- **Scope** — How AI capabilities are accessed, selected, isolated, and tested

Specific providers, models, fallback chains, and numeric limits are **not** selected by this ADR. They remain under DEC-010 and DEC-011.

## Context

OnMeeting needs many AI capabilities: LLM generation and structured extraction, embeddings, reranking, batch and streaming speech-to-text, diarization, speaker embeddings, VAD, and text-to-speech. The assignment lists both hosted APIs and local options for each ([original assignment](../requirements/original-task.md) § 4). Privacy rules restrict what may leave the system (`NFR-PRIV-003`). Automated tests must not call paid AI services (`NFR-TEST-001`). No single provider is known to cover every capability, every language in scope, and every privacy requirement.

## Decision

Support a **hybrid AI architecture** that can use both company-provided AI APIs and local inference models, with:

1. **Provider-agnostic interfaces** (ports) per AI capability. Domain code depends on the port, not on a vendor SDK.
2. **Configurable provider selection per capability**, set through environment-based configuration.
3. **Capability-aware fallback policies.** Whether and how a capability may fall back depends on that capability's compatibility and privacy constraints. No global "try the next provider" rule applies.
4. **Independent deployment of local inference** where needed, as separate containers.
5. **Resource isolation between batch processing and real-time voice interaction**, covering queues, worker processes, and inference instances.
6. **Explicit privacy and data disclosure policies** that decide which data classes each provider may receive.
7. **Provider-specific timeout and retry policies.**
8. **No hard dependency on a single AI provider.** Every capability must have a documented replacement path. A capability may still run with one configured provider at a time.
9. **Mock providers** for every port, used by automated tests.

## Consequences

- **Positive.**
  - Providers can be swapped after benchmarking without changing domain logic.
  - Sensitive data can be pinned to local inference.
  - Tests run offline.
- **Positive.** Independent inference containers allow GPU or CPU sizing per workload, and keep long batch jobs from delaying voice turns.
- **Negative.** The adapter layer must normalize different error semantics, usage reporting, timestamps, and streaming behaviors. This is real engineering work and must be tested per adapter.
- **Negative.** Some capabilities cannot fall back transparently. Embeddings and speaker embeddings are tied to a model's vector space, so a fallback can mean a degraded mode or a failure rather than a substitute.
- **Negative.** Local inference adds hardware requirements that are not yet known (DEC-011).
- **Follow-up.** Ports, fallback matrix, disclosure classes, timeout and retry profiles, and the local-only, cloud-only, and hybrid comparison are documented in [Hybrid AI provider architecture](../architecture/02-hybrid-ai-provider-architecture.md).

## Alternatives Considered

| Alternative | Reason not chosen |
| --- | --- |
| Cloud-only | Simplest operations, but voice biometrics and private recordings would always leave the system. Also creates hard provider dependency, cost exposure, and unclear Uzbek coverage. |
| Local-only | Strongest data control, but hardware, quality, and latency are uncertain within three weeks, especially for LLM generation and real-time voice. |
| Single vendor SDK used directly in domain code | Creates lock-in, makes mocks harder, and spreads provider error handling across modules. |

## Related Requirements

`NFR-INT-002`, `NFR-MAINT-001`, `NFR-PRIV-002`, `NFR-PRIV-003`, `NFR-REL-002`, `NFR-REL-003`, `NFR-COST-001`, `NFR-OBS-002`, `NFR-TEST-001`, `NFR-TEST-002`, `NFR-PERF-002`, `NFR-SCALE-002`. Informs DEC-005, DEC-010, DEC-011, and DEC-013.
