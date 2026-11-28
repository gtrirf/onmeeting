# OnMeeting Hybrid AI Provider Architecture

Architecture direction · Phase 2 input

This document elaborates [ADR-0002](../adr/0002-hybrid-ai-provider-architecture.md). Port names, data classes, fallback rules, and policy fields are **proposals**. No provider, model, or numeric limit is selected here. Selection follows benchmarking under DEC-010 and DEC-011. Candidate names come from the [original assignment](../requirements/original-task.md) § 4 and earlier research ([STT, TTS and VAD](../research/02-stt-tts-vad.md), [Speaker diarization](../research/03-speaker-diarization.md), [RAG and retrieval](../research/05-rag-and-retrieval.md), [LangGraph and AI workflows](../research/06-langgraph-and-ai-workflows.md)).

## 1. Capability Ports

Domain code calls a **port**, which is a small interface for one capability. A registry binds each port to a configured **adapter**, which can be a company-provided API, a local inference server, or a mock.

| Port | Used by | Batch or real-time | Example candidates (not selected) |
| --- | --- | --- | --- |
| `ChatModel`, covering generation, structured output, and classification | Meeting intelligence, verification judge, assistant | Both | Company API providers, or local vLLM through its OpenAI-compatible server |
| `EmbeddingModel` | Indexing, query encoding | Both | Local Sentence-Transformers or Text Embeddings Inference, or a company API |
| `Reranker` | Retrieval | Real-time and batch evaluation | Local BGE-Reranker or FlashRank, or a company API |
| `BatchTranscriber` | Media processing | Batch | Local faster-whisper, or a company API |
| `StreamingTranscriber` | Live captions, voice Q&A | Real-time | Company streaming API, or local streaming setup |
| `Diarizer` | Media processing | Batch | Local pyannote, or a company API |
| `SpeakerEmbedder` | Enrollment and matching | Batch | Local WeSpeaker, SpeechBrain, or pyannote embedding |
| `SpeechSynthesizer` | Summary audio and reading assistant answers aloud (Phase A, company-provided API, DEC-015). Live voice answers and the meeting agent are deferred or Phase B. | Batch (summary audio), real-time later | Local Kokoro or Piper, or a company API (DEC-015) |
| `VoiceActivityDetector` | Segmentation, endpointing | Both | Local Silero or WebRTC VAD |

Each port defines the following:

- **Normalized input and output.** Timestamps are on the shared media timeline, with source text and locators preserved.
- **A capability descriptor.** It covers supported languages, maximum input duration or size, context length, streaming support, structured-output support, and word timestamps, as declared or measured.
- **A shared error taxonomy:** `retryable`, `rate_limited`, `timeout`, `terminal`, `content_refused`, `capability_unsupported`, and `policy_denied`.
- **Usage reporting.** Tokens, audio seconds, and characters are reported where the provider supplies them (`NFR-COST-001`, `NFR-OBS-002`).
- **Provenance.** Each result records the provider, model, and version, so outputs stay reproducible and reprocessing remains idempotent. Transcript revisions, index generations, and finding sets each record the model that produced them (`NFR-CONS-001`).

## 2. Per-Capability Configuration

Selection is environment-based configuration, validated at startup (`NFR-PORT-002`). The shape below is illustrative, and the values are placeholders.

```yaml
ai:
  chat.extraction:
    primary: { adapter: local-vllm, model: "<to be benchmarked>" }
    fallback: [ { adapter: company-api-a, model: "<to be benchmarked>" } ]
    data_classes_allowed: [C2]
    policy: { timeout_profile: llm-batch, retry_profile: standard, budget: extraction-run }
  embedding.index:
    primary: { adapter: local-tei, model: "<to be benchmarked>" }
    fallback: none            # vector-space bound; see section 3
  stt.streaming:
    primary: { adapter: company-api-b }
    fallback: [ { adapter: local-streaming } ]
    data_classes_allowed: [C3]
    policy: { timeout_profile: realtime-stream, retry_profile: realtime }
  speaker.embedding:
    primary: { adapter: local-speaker }
    fallback: none
    data_classes_allowed: [C4]   # local-only by policy proposal
```

A sub-capability key such as `chat.extraction`, `chat.assistant`, or `chat.classify` allows different models for different jobs. One example is a small fast model for intent routing and a stronger model for extraction.

## 3. Capability-Aware Fallback Policies

A fallback is allowed only when the substitute produces **compatible output** and the data's **disclosure policy** permits the substitute provider.

| Capability | Fallback allowed? | Conditions and consequences |
| --- | --- | --- |
| Chat, batch extraction and verification | Yes | Record the substitute model in the finding set. The same verification gates apply. Results are a new run identity, not mixed with the primary run. |
| Chat, assistant answer | Yes, within the turn deadline | Fallback consumes the remaining voice latency budget. If the budget is exhausted, return an explicit limited response. |
| Intent classification | Yes, or rules | A deterministic rule-based router may serve as a degraded path for obvious intents. |
| Embeddings | **No transparent fallback** | Vectors from different models are not comparable. Fall back to clearly labeled lexical-only retrieval over the same authorized scope, or fail. A model change requires a new index generation ([RAG research](../research/05-rag-and-retrieval.md) § 11). |
| Reranker | Degrade | Return fused results with a degradation label. This does not satisfy reranking acceptance. |
| Batch STT | Yes, per job | The whole revision uses one provider and model. Never mix providers inside one transcript revision. |
| Streaming STT | Yes, at a session or turn boundary | Switch providers only between turns. Partial transcripts already shown remain marked partial. |
| Diarization | Yes, per job | Speaker labels change, so the result is a new revision, and speaker mapping must be re-run. |
| Speaker embeddings | **No** | Enrollment profiles are bound to the embedding model. A change requires re-enrollment or re-embedding under consent rules (`FR-SPK-002`). |
| TTS | Yes | A voice change between turns is acceptable. Do not switch mid-utterance. |
| VAD | Yes | Record the configuration used for segmentation. |

General rules:

- Fallback never widens data disclosure. If the substitute is not allowed to receive the data class, the request fails with `policy_denied`.
- Fallback triggers only on retryable, timeout, rate-limit, or availability errors, not on `content_refused` or validation failures.
- A per-provider **circuit breaker** stops sending traffic to a failing provider for a cool-down period and exposes the degraded capability to the UI (`NFR-REL-003`).

## 4. Privacy and Data Disclosure Policy

Proposed data classes:

| Class | Examples | Default proposal |
| --- | --- | --- |
| C0 | Non-sensitive operational metadata (counts, durations) | Any configured provider or telemetry |
| C1 | Workspace metadata (titles, project names) | Approved providers |
| C2 | Transcript text, document text, task content | Approved providers under the processing policy, limited to authorized fields |
| C3 | Raw meeting audio and video | Local or approved speech providers only |
| C4 | Voice enrollment samples and speaker embeddings (biometric) | **Local only** |
| C5 | Credentials, tokens, storage paths | Never sent to any AI provider |

Policy mechanics:

- Each adapter declares the classes it may receive. The gateway enforces the declaration before every call. Domain code cannot bypass it (`NFR-PRIV-003`).
- **Provider approval** requires review of the provider's data terms, covering retention, training use, and region, before the provider is enabled for C2 or C3. This review belongs to DEC-005.
- **Minimization.** Send only the authorized excerpts needed for the task, such as retrieved passages rather than whole meetings.
- **Disclosure log.** Each external call records the provider, capability, data class, resource IDs, and correlation ID, but not content. This supports audits and deletion requests (`NFR-PRIV-004`).
- **Workspace mode (open).** Whether a workspace can choose a "local-only" mode that forbids external AI for C2 and C3 is an open product decision.
- External meeting capture uses the self-hosted Attendee service ([ADR-0006](../adr/0006-attendee-meeting-bot-provider.md)), so raw meeting media stays in infrastructure OnMeeting operates. Attendee-side transcription is off by default. Enabling it sends C3 audio to that transcription provider and needs policy approval. If Recall.ai is used as the alternative, its processing is an external C3 disclosure governed by consent and retention settings.

## 5. Timeout and Retry Policies

Policies are named profiles attached per provider and capability. Values are set after benchmarks (DEC-011). The fields are:

| Field | Meaning |
| --- | --- |
| `connect_timeout` | Time to establish a connection |
| `total_timeout` | Hard cap per attempt for request and response calls |
| `first_result_timeout` | Streaming: time to first token, partial, or audio frame |
| `idle_timeout` | Streaming: maximum gap between chunks |
| `max_attempts`, `backoff`, `jitter` | Bounded retry with exponential backoff |
| `retry_on` | Error classes considered safe to retry |
| `respect_retry_after` | Honor provider rate-limit headers |
| `deadline_budget` | End-to-end budget shared across retries and fallbacks, such as one voice turn |
| `circuit_breaker` | Failure threshold and cool-down period |

Rules:

- Batch profiles favor completion and may retry longer.
- Real-time profiles favor the deadline. They use few retries, fast fallback, and then an explicit limited response.
- Retries of AI calls are side-effect-free. Side-effect **actions** such as approved task creation or recap delivery follow the approval and idempotency rules, not these profiles ([LangGraph research](../research/06-langgraph-and-ai-workflows.md) § 3.6).
- Long audio is split into bounded segments, so per-request timeouts stay meaningful (`NFR-PERF-004`).

## 6. Resource Isolation Between Batch and Real-Time

- Run separate inference deployments for batch speech and real-time speech, and where local LLMs are used, consider separate instances or priority scheduling for assistant traffic.
- Keep separate client pools and concurrency limits per profile inside the gateway, so batch requests cannot exhaust connections needed by the voice path.
- Use separate worker processes and queues (see [System architecture direction](01-system-architecture-direction.md) § 5).
- Record metrics per capability, profile, and provider: latency percentiles, errors, saturation, and usage. These show contention early (`NFR-OBS-002`).

## 7. Local-Only, Cloud-Only, and Hybrid Deployment

| Criterion | Local-only | Cloud-only | Hybrid |
| --- | --- | --- | --- |
| Data control | Strongest. No AI data leaves the deployment. | Weakest. All AI inputs go to providers. | Configurable per data class. Biometrics can stay local. |
| Quality | Limited by models runnable on available hardware. Uzbek and multilingual quality unverified. | Access to large hosted models. Uzbek coverage still unverified. | Choose per capability after benchmarks |
| Real-time latency | Depends on GPU availability. CPU-only voice may miss QT-03. | Network round trips, but fast hosted inference | Can put latency-critical steps wherever they measure best |
| Cost | Hardware and operations. No per-call fees. | Per-call fees. Exposure grows with usage. | Mixed. Budgets per capability. |
| Hardware needs | High (GPU likely for LLM and fast STT) | Minimal | Moderate. Only for capabilities run locally. |
| Operational complexity | Model serving, updates, GPU drivers | API keys, quotas, provider outages | Highest configuration surface, mitigated by ports and profiles |
| Provider dependency | None external | High | Low, since each capability has a replacement path |
| Offline tests and demos | Natural | Need mocks or recordings | Mocks for tests. A local path can support offline demos. |
| Three-week feasibility | Risky for full quality | Fastest to integrate | Feasible if defaults start simple and expand after benchmarks |

**Proposed approach for review.** Use hybrid with local-first defaults for C4 (speaker embeddings), VAD, and possibly embeddings and reranking, which are smaller models. Benchmark batch STT and diarization locally against a company API. For LLM generation and streaming speech, choose per measured quality and latency. Every capability keeps a mock and at least one documented alternative. Final bindings belong to DEC-010.

## 8. Mock Providers and Testing

- Every port ships a **deterministic mock adapter**. Examples are a scripted chat model with fixed structured outputs and tool calls, fixed-vector embeddings, fixture transcripts with known timestamps and speakers, and silent or tone audio for TTS.
- Mocks can simulate failures: timeouts, rate limits, malformed output, refusals, and partial streams. This lets fallback, circuit-breaker, and budget logic be tested (`NFR-REL-002`, `NFR-COST-001`).
- **Contract tests** run the same assertions against mocks in CI and against real adapters only in separate acceptance runs (`NFR-TEST-002`).
- Test configuration binds every capability to mocks and disables outbound network access, so tests cannot accidentally call a paid provider (`NFR-TEST-001`).

## 9. Traceability and Open Decisions

| Area | References |
| --- | --- |
| Provider boundaries and replaceability | `NFR-INT-002`, `NFR-MAINT-001`, `NFR-PORT-002` |
| Privacy | `NFR-PRIV-002`, `NFR-PRIV-003`, `NFR-PRIV-004`, `NFR-SEC-004`, `FR-SPK-002` |
| Reliability, cost, and observability | `NFR-REL-002`, `NFR-REL-003`, `NFR-COST-001`, `NFR-OBS-002`, `NFR-CONS-001` |
| Latency and isolation | `NFR-PERF-002`, `NFR-PERF-004`, `NFR-SCALE-002`, `NFR-AIQ-009` |
| Testing | `NFR-TEST-001`, `NFR-TEST-002` |

Open decisions:

- **DEC-005:** provider data-term approval, workspace local-only mode, and disclosure log retention.
- **DEC-010:** per-capability provider and model bindings, supported languages, and fallback chains.
- **DEC-011:** hardware and GPU availability, timeout, retry, and budget values, and inference instance counts.
- **DEC-013:** real-provider credentials and acceptance environment.
