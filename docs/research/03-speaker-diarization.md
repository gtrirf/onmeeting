# Speaker Diarization and Speaker Embeddings

> **Scope update (2026-11-27).** Scope was refocused ([ADR-0007](../adr/0007-phase-a-scope-refocus.md)). For bot meetings, meeting platform participant names can serve as unverified labels next to diarization (`FR-SPK-004`). Attendee documents participant names, speech start and stop events, and a real-time per-participant audio WebSocket, while the saved recording is mixed. Details are in [Attendee integration](../architecture/03-attendee-meeting-bot-integration.md) § 3a. Enrollment stays available and optional for bot meetings.

Technical Research Task 03 · Documentation review and evaluation proposal

Official sources and model cards were accessed on **2026-11-26**. Provider documentation describes capabilities and limits for specific models, modes, and plans. No models were installed, paid APIs called, or benchmarks run for this task.

## 1. Assignment Scope

Section 7 of the original assignment identifies PyAnnote Audio, SpeechBrain, Deepgram, and related speech tooling as research references. Section 8 requires the architecture pack, containerized app, paid-call-free automated tests, evaluation dataset and report, and a demonstration including speaker labeling. Section 9 leaves mixed-language optimization, meeting coaching, playback enhancement, and calendar or webhook simulation as stretch goals. The mandatory behavior remains speaker diarization, optional enrollment with duration and clipping checks, matching enrolled teammates, editable unknown labels, speaker rename and merge, synchronized timestamps, and consistent search metadata. Enrollment is optional for the user. The system must provide the enrollment capability. Provider selection and the proposed benchmark design do not change the assignment scope. [Original assignment](../requirements/original-task.md), [MVP and stretch goals](../requirements/06-mvp-and-stretch-goals.md).

## 2. Fundamentals

| Concept | Meaning and role |
| --- | --- |
| Speaker recognition | Umbrella term for using voice characteristics to verify or identify a person. In OnMeeting it can suggest meeting labels within a permitted scope. |
| Speaker diarization | Estimates which anonymous speaker was active at each point in a recording. A speaker can have several disjoint turns and two speakers can overlap. Local labels such as Speaker 2 do not imply identity across recordings. |
| Speaker verification | One-to-one comparison against a claimed identity. It evaluates whether a probe and a reference sound like the same speaker. |
| Speaker identification | One-to-many search among candidate profiles. Closed-set identification assumes the speaker is in the candidate set. Open-set identification can reject all candidates. OnMeeting needs the open-set case for unenrolled guests. |
| Voice activity detection | Marks speech or non-speech. It can find an interval with speech even when several speakers talk continuously. |
| Speaker segmentation and change detection | Segmentation estimates intervals of speaker activity. Change detection estimates where speaker identity changes, including switches without a pause. Overlap detection marks simultaneous speech, which can require multiple labels for a single time interval. |
| Speaker embedding and clustering | A pretrained encoder maps an utterance to a fixed-length vector. Cluster similar embeddings across intervals to reuse an anonymous label. Speaker-count assumptions and clustering thresholds influence whether speakers are merged or split. Matching the cluster to an enrolled person is a separate, authorized step. |

Regular diarization can retain overlapping speaker activity. Exclusive diarization assigns at most one speaker at a time and can simplify STT attribution when a word or segment spans multiple turns. Treat this as a view of the analysis. Retain regular overlap information and avoid taking an exclusive label as proof of who uttered a particular word. Diarization and source separation are also distinct. The latter attempts to recover individual waveforms from a mix. [PyAnnote Community-1 model card](https://huggingface.co/pyannote/speaker-diarization-community-1), [DIHARD III](https://arxiv.org/abs/2012.01477).

**ECAPA-TDNN.** A time-delay neural network builds each frame representation from nearby frames. ECAPA adds multi-scale residual blocks, squeeze-and-excitation channel attention, feature aggregation across layers, and attentive statistics pooling. Pooling converts variable-length frame features to fixed-size statistics such as weighted means and standard deviations. A projection yields the speaker vector. Learned cues can be affected by device, compression, background, language, and who else is speaking. A pretrained speaker encoder therefore needs validation on meeting speech even when its training objective is speaker recognition. [ECAPA-TDNN paper](https://www.isca-archive.org/interspeech_2020/desplanques20_interspeech.pdf).

## 3. Diarization Technology Comparison

| Candidate | Deployment and timing | Overlap and count | Input, resources, and long recordings | Access, costs, and privacy |
| --- | --- | --- | --- | --- |
| **PyAnnote Audio Community-1** | Local batch pipeline on pyannote.audio 4.x. Offline execution after authorized download is documented. Running it over rolling windows is an application experiment, with no native streaming guarantee. | Regular and exclusive outputs. Accepts exact or minimum and maximum speaker-count hints. An incorrect hint can merge or split clusters. | Uses 16 kHz mono and can resample and downmix file input. PyTorch CPU path and optional GPU placement. Profile RAM, VRAM and clustering as duration grows. For long sessions compare whole-file processing with bounded windows and global reconciliation. | Gated download with account conditions and token. Model marked CC BY 4.0, toolkit MIT. No per-hour local inference fee. Account for host resources, terms, provenance and telemetry. |
| **PyAnnote Audio 3.1** | Legacy local batch compatibility baseline. Pipeline and segmentation artifact access should be checked separately. | Overlap-capable regular diarization and documented speaker-count constraints. Do not assume the Community-1 exclusive output contract. | Uses 16 kHz mono, with CPU and optional GPU placement in its model card. Keep environment and model versions pinned to avoid mixing 3.x and later interfaces. | Pipeline card marked MIT and gated. Local inference retains audio within the deployment if telemetry, logs, and access paths are controlled. |
| **pyannoteAI batch and Live-1** | Commercial hosted Community-1 and batch Precision family, including current Precision-3. API examples also document Precision-2. Live-1 is a separate native WebSocket diarizer. Enterprise on-premises offerings require confirmation for the selected model. | Batch API documents exact and bounded speaker counts and an exclusive option subject to model support. Live-1 can report simultaneously active speakers. Provider guidance describes up to eight speakers for Live-1. Confirm negotiated limits and never assume label continuity across sessions. | Batch jobs accept supported media via URL or uploaded assets. Live-1 expects float32 PCM at 16 kHz mono and documents 100 ms chunks. No local inference GPU for SaaS. Check batch and stream limits, queue behavior, retries, and network before a multi-hour run. | Proprietary service, key, usage plan and applicable data terms. See pricing and retention below. Sending a recording URL or voiceprint is a disclosure and requires policy review. |
| **WeSpeaker** | Local toolkit with a documented offline diarization recipe and separate embedding runtimes. No native realtime diarization contract was established from the reviewed recipe. | VoxConverse recipe combines segmentation or activity detection, embeddings and clustering. Counting depends on recipe and clustering settings. Validate overlap behavior for the chosen stages. A single-label clustering projection cannot recover simultaneous turns by itself. | Official examples use 16 kHz WAV or model-specific features. PyTorch and ONNX paths are documented. Benchmark CPU execution and available GPU acceleration separately. Processing and clustering many windows requires bounded resources and more adapter work than a packaged pipeline. | Apache-2.0 toolkit. Check each weight's terms. The upstream pretrained list describes VoxCeleb weights under CC BY 4.0. Local inference has no metered license charge. |
| **Deepgram diarization** | Hosted Nova STT with optional diarization. Batch supports v1 and v2. Native streaming currently supports v1. The version alias resolves independently by mode, so pin versions for comparison. Review commercial self-hosting separately if applicable. | Documented transcript output labels words with a speaker number. Batch can also return speaker confidence. Reviewed output does not establish simultaneous-speaker interval output, exclusive diarization in the PyAnnote sense, fixed speaker-count controls, or cross-request identity. | Uses the selected STT endpoint's formats and quotas. Prerecorded guide lists a 2 GB upload limit and a 10-minute Nova processing timeout, which is not a recording-duration cap. Raw streams require matching encoding and sample rate. Chunk long inputs where needed and reconcile labels. No SaaS inference GPU on the application host. | Proprietary managed API with credentials, plan and billing. Opt-out and retention behavior must be verified for the endpoint and account. Low adapter burden for word attribution, with less control over clustering and overlap. |

[PyAnnote Audio repository](https://github.com/pyannote/pyannote-audio), [Community-1 card](https://huggingface.co/pyannote/speaker-diarization-community-1), [3.1 card](https://huggingface.co/pyannote/speaker-diarization-3.1), [Precision-3](https://www.pyannote.ai/precision-3), [batch diarization API](https://docs.pyannote.ai/api-reference/diarize), [Live-1 tutorial](https://docs.pyannote.ai/tutorials/streaming-real-time), [Live-1 audio and overlap](https://www.pyannote.ai/blog/websocket-streaming-quickstart), [Live-1 speaker count](https://www.pyannote.ai/blog/speaker-intelligence-deliver-insights-to-voice-ai-pipeline), [WeSpeaker source](https://github.com/wenet-e2e/wespeaker), [VoxConverse recipe](https://github.com/wenet-e2e/wespeaker/blob/master/docs/voxconverse_diar.md), [Deepgram diarization](https://developers.deepgram.com/docs/diarization/), [Deepgram prerecorded limits](https://developers.deepgram.com/docs/pre-recorded-audio).

### Compute, cost, and disclosure assumptions

Local pipeline requirements depend on decoded duration, concurrent jobs, window density, hardware, and checkpoint. No CPU, RAM, or VRAM minimum is established for OnMeeting. Measure CPU-only inference, then GPU time and peak VRAM on the actual deployment candidate. Include decoding, embedding extraction, clustering and alignment in resource measurements. A model card’s published benchmark cannot establish our throughput.

- **pyannoteAI.** Developer public usage prices list EUR 0.035 per audio hour for hosted Community-1, EUR 0.112 for Precision-3 and EUR 0.198 for Live-1, with EUR 19 monthly plan and included credit as listed. Confirm actual plan terms and successful stream minimums. Its published security page distinguishes processing copies deleted on completion, Media API files retained for 48 hours, job outputs retained for 24 hours, and unstored stream audio and outputs. Contract, region, metadata, voiceprint handling, and actual input method require separate review. [Pricing](https://www.pyannote.ai/pricing), [data security and retention](https://www.pyannote.ai/data-security).
- **Deepgram.** Public pay-as-you-go diarization add-on lists USD 0.002 per processed minute on top of STT. Sixty minutes would add USD 0.12 before STT and any retries, assuming 60 billed minutes and one channel. Verify endpoint billing and quotas. Deepgram documents opt-out for eligible endpoints and retention of usage metadata even where content is not retained. [Pricing](https://deepgram.com/pricing), [rate limits](https://developers.deepgram.com/reference/api-rate-limits), [data handling](https://developers.deepgram.com/trust-security/your-data).

## 4. Speaker Embeddings, Scoring, and Model Comparison

| Candidate | Extraction and dimensions | Integration implications |
| --- | --- | --- |
| SpeechBrain `spkrec-ecapa-voxceleb` | 16 kHz mono for tensor inputs, 80 Mel-filterbank features and a 192-dimensional projection in the published checkpoint. File helpers can handle audio normalization as documented. | Apache-2.0 model card. Local PyTorch path. Useful independent baseline for enrollment and matching. Profile CPU and available GPU. |
| WeSpeaker VoxCeleb ResNet34 and ResNet34-LM | Pretrained checkpoint and ONNX variants. ResNet34 uses a 256-dimensional embedding in the documented configuration. Pin and inspect the exact export and feature preprocessing before using it. | Apache-2.0 code and checkpoint-specific terms. Consider ONNX for a local runtime comparison. Additional WeSpeaker architectures should be evaluated independently. |
| PyAnnote WeSpeaker ResNet34-LM wrapper | Official `pyannote/wespeaker-voxceleb-resnet34-LM` card exposes whole-file, excerpt and sliding-window inference. Its wrapper uses a 256-dimensional projection with a 16 kHz mono path. | CC BY 4.0 weight card. Useful when evaluating a consolidated PyAnnote runtime. Treat wrapper, frontend, and ONNX export as separate configurations until parity is demonstrated. |
| PyAnnote `pyannote/embedding` | Older standalone SincNet and x-vector-style embedding model. Published discussion reports 512-dimensional output for that artifact. Verify shape for the pinned version. | Gated MIT-marked card. A legacy comparison if useful. Its vectors do not share the WeSpeaker embedding space. |

[SpeechBrain model card](https://huggingface.co/speechbrain/spkrec-ecapa-voxceleb), [SpeechBrain model configuration](https://huggingface.co/speechbrain/spkrec-ecapa-voxceleb/blob/main/hyperparams.yaml), [WeSpeaker pretrained models](https://github.com/wenet-e2e/wespeaker/blob/master/docs/pretrained.md), [WeSpeaker ResNet source](https://github.com/wenet-e2e/wespeaker/blob/master/wespeaker/models/resnet.py), [PyAnnote wrapper card](https://huggingface.co/pyannote/wespeaker-voxceleb-resnet34-LM), [wrapper dimensions and frontend](https://github.com/pyannote/pyannote-audio/blob/main/src/pyannote/audio/models/embedding/wespeaker/__init__.py), [legacy PyAnnote model](https://huggingface.co/pyannote/embedding), [PyAnnote maintainer discussion](https://github.com/pyannote/pyannote-audio/discussions/1512).

**Illustrative scoring.** Cosine similarity is $s=(a\cdot b)/(\|a\|_2\|b\|_2)$ for nonzero vectors. Cosine distance can be defined as $1-s$. With $a=(3,4)$ and $b=(0,5)$ the dot product is 20 and both norms are 5. Similarity is **0.8** and distance is **0.2**. This is a geometric score. It does not mean an 80% probability of matching. L2 normalization makes the dot product equal to cosine similarity. Reject nonfinite or zero vectors. Two models with the same dimension can still learn different coordinate spaces. Compare only vectors produced with compatible weights, frontend, normalization, and calibration versions.

For enrollment, one candidate method is to L2-normalize quality-accepted vectors, average them, then L2-normalize the centroid. Multiple clips can capture between-session variation. Compare this candidate with one template or separate templates, and see whether one poor clip biases the representation. Score a usable probe against authorized profiles only. A proposed open-set rule requires sufficient clip quality, a best score above a calibrated threshold and adequate separation from the runner-up. For scores 0.81 and 0.80, the gap is 0.01. This illustrates why a high top score can still be ambiguous. A low score, close competitor, unstable result, or insufficient speech should preserve an editable anonymous label. Use development trials to choose score and margin criteria against false-attribution risk and expected candidate pool sizes. Freeze criteria before held-out evaluation. No universal threshold or margin is proposed.

## 5. Privacy-Aware Enrollment and Matching

1. **Enroll deliberately.** Authenticate the account holder through the regular account flow. Explain optional enrollment, purpose, allowed workspace scope, retention and withdrawal. Obtain explicit consent before collecting a sample. Recording consent and voice enrollment consent are separate.
2. **Validate a sample.** Measure recorded duration and usable speech duration. Check clipping, signal level, background, gaps and signs of multiple speakers or overlap. VAD alone does not detect all contamination. Prompt for a new take when a sample is too short, noisy or ambiguous under the reviewed policy. No fixed minimum is selected here.
3. **Extract and version.** Select clean speech, compute model-specific embeddings, and evaluate profile aggregation. Associate the profile with consent and profile revision, encoder and preprocessing version, and permitted matching scope. Prefer local extraction during evaluation if feasible. Restrict raw sample retention according to approved policy and restrict access to both samples and vectors.
4. **Match within scope.** Authorize the matching job before reading profiles. Use only eligible profiles for the meeting's workspace and permitted participants under the reviewed access policy. Keep the output anonymous when evidence is insufficient. Preserve the distinction between model suggestion and human correction.
5. **Revoke and delete.** Disable future matching immediately at the next authorization decision and invalidate active matching caches or indexes. Recheck in-flight jobs before committing labels. Remove raw samples and derived copies according to the approved deletion policy, including provider copies and backups where applicable. Historical display and evidence behavior after withdrawal remains a policy decision. A model upgrade requires separately validated profiles, with re-embedding limited to retained consented source audio or fresh enrollment.

```mermaid
flowchart TD
    Start["Authenticated account holder opts in"] --> Consent{"Explicit enrollment consent?"}
    Consent -->|No| NoProfile["Keep anonymous labels available"]
    Consent -->|Yes| Check{"Enough clean single-speaker speech?"}
    Check -->|No| Retry["Offer re-recording or skip"]
    Check -->|Yes| Embed["Extract and aggregate versioned embeddings"]
    Embed --> Protect["Protect samples and templates within authorized scope"]
    Protect --> Match{"Authorized candidate and reliable open-set match?"}
    Match -->|Yes| Label["Suggest attributed label with provenance"]
    Match -->|No| NoProfile
    Protect --> Revoke["On withdrawal disable matching and apply deletion policy"]
```

## 6. OnMeeting Integration

| Capture source | Proposed speaker path |
| --- | --- |
| Uploaded mixed audio or video | Preserve original and inspect available streams. Apply overlap-capable batch diarization to a mixed derivative, then align speaker turns with STT. Preserve video playback offsets and legitimate separate tracks. |
| Browser microphone | Preserve capture and recoverable gaps. Show streaming STT without requiring realtime diarization. Reconcile final anonymous labels on completed media. A room microphone may contain several speakers. |
| Chrome Extension | Treat authorized tab and microphone audio as separate sources where available. Map their clocks, detect duplicate speech from playback bleed, and apply diarization to mixed sources. Extension channel identity is not a speaker identity. |
| External meeting bot | Verify the authorized job and inspect actual output. A composite needs diarization. Track attribution can assist only when independently available and supported by authenticated metadata. Do not infer stems, overlap events, or live diarization from a capture request. Attendee's participant speech start and stop events may assist attribution only after validation. |
| Native LiveKit | If authorized participant tracks and publication ownership are available, retain that metadata and process aligned tracks separately as feasible. Shared microphones, relayed media, and leakage can introduce other voices on a track. Use mixed-audio diarization or review where track ownership is insufficient. |

[Audio fundamentals](01-audio-fundamentals.md), [STT, TTS and VAD research](02-stt-tts-vad.md), [LiveKit track egress](https://docs.livekit.io/transport/media/ingress-egress/egress/track/).

**Multi-hour workflow.** Preserve originals and a mapping between media time bases, derivative sample indices, and global playback. If a whole-file pass exceeds validated capacity, process bounded overlapping windows near suitable pauses and record each window's source origin. A label such as Speaker 1 has window-local meaning until reconciled. Compare clean overlap regions and version-compatible cluster centroids. Use track constraints or confident turn evidence where available and retain unresolved clusters when evidence is weak. Avoid blindly merging similar voices or duplicating turns at seams. Overlap and reconnect gaps must remain on the global timeline. Check anchor seeks throughout the recording.

**STT attribution.** Map both STT and diarization intervals to source time before joining. Compare each word or segment's temporal overlap with candidate speaker intervals. Prefer word timing where supported, retain contested or unsupported attribution when overlap makes the result unclear, and keep regular diarization available alongside any exclusive UI view. A duplicated word from adjacent processing windows is different from two people talking at the same time.

**Corrections and evidence.** A permitted editor can rename and merge speaker labels without replacing original media or voice enrollment. Make transcript labels, captions, and RAG speaker metadata consistent with the reviewed revision. Reverify affected AI findings and citations or mark them stale pending review. Keep prior approval records and external effects intact. An actual task change requires a separate authorized and, where applicable, human-approved action. [User roles and authorization](../requirements/02-user-roles.md), [Functional requirements](../requirements/03-functional-requirements.md).

```mermaid
flowchart LR
    In["Authorized recording or upload"] --> Src["Preserve original and source offsets"]
    Src --> Tracks{"Usable independent tracks?"}
    Tracks -->|Yes| Track["Use authorized track provenance and inspect leakage"]
    Tracks -->|No or mixed| Dia["Diarize overlapping processing windows"]
    Track --> Time["Reconcile local labels and map to playback timeline"]
    Dia --> Time
    Src --> STT["Transcribe and map intervals"]
    STT --> Join["Attribute words or segments and preserve ambiguity"]
    Time --> Join
    Join --> Edit["Authorized review, rename, or merge"]
    Edit --> Reverify["Update search metadata and reverify or mark findings stale"]
    Reverify --> Keep["Preserve prior approvals and external effects"]
```

## 7. Evaluation Methodology

### Corpus and test protocol

Use consented or synthetic recordings with manually reviewed time-aligned speech intervals and speaker identities. Sample Uzbek, Russian, and English and report them separately. Include enrolled and unknown speakers, same-language competing speakers, overlap, silence and noise, short turns, different microphones, compressed recordings, and different enrollment quality. Compare a mixed recording with its aligned independent tracks when available. Include a multi-hour fixture with speaker returns across distant chunks, late joins, and source timeline checks. Three hours is a proposed Task 04 stress fixture, subject to review.

Keep enrollment clips separate from probes. Calibrate thresholds and score margins on development recordings, using speakers distinct from final evaluation wherever feasible. On the test split, collect separate enrollment and probe sessions for known speakers and retain unknown speakers with no enrollment. Prevent duplicate clips, alternate encodings of the same clip, and synthetic voices derived from held-out reference samples from contaminating splits. Freeze the manifests, scorer versions, track selection, input format, model revision, and all thresholds before reporting results. Report counts per condition and compare systems against the same source intervals.

### Measures and scoring conventions

| Measure | Proposed definition and procedure |
| --- | --- |
| Diarization Error Rate (DER) | Divide missed reference speaker time, false-alarm speaker time, and speaker-confusion time by total reference speaker time. Use optimal permutation of anonymous speaker labels per recording. When overlap is included, simultaneous reference speakers each contribute time. Report components, durations, and both corpus aggregate and recording-level distribution. |
| Jaccard Error Rate (JER) | Use the selected scoring tool's speaker mapping to match reference and predicted activity. For each reference speaker compute 1 minus intersection duration divided by union duration, treating an unmatched reference speaker as full error. Macro-average across reference speakers as defined by the scorer. Report alongside DER because extra predicted speakers and very long speaker turns can affect the metrics differently. |
| False Acceptance Rate (FAR) | In verification trials, divide different-speaker trials accepted by all different-speaker trials at a specified threshold. Report uncertainty and trial counts. |
| False Rejection Rate (FRR) | Divide same-speaker trials rejected by all same-speaker trials. Report separately for short, noisy and cross-device probes. |
| Equal Error Rate (EER) | Sweep a threshold over same- and different-speaker comparison scores. Estimate the point where FAR and FRR meet, documenting interpolation or closest-point convention. Treat EER as a comparison statistic. Choose the operating point based on the permitted false-attribution risk. |
| Open-set identification | Report rank-1 correct identification of enrolled probes at a stated unknown false identification rate. Count unknown probes accepted under any identity, known misses, and known wrong-name assignments separately. Also report rejection and ambiguity counts, and test multiple candidate-pool sizes. Pairwise FAR alone does not predict one-to-many behavior. |
| Speaker-attribution accuracy | Align recognized words to reviewed reference words using documented text and timing rules. Measure correct speaker assignments among aligned words and report alignment coverage, ambiguous words, and errors on overlap separately. Report anonymous assignment with per-recording permutation and named attribution with actual identity labels as distinct measures. Include unmatched words or coverage so the result cannot conceal ASR failures. |
| Real-time factor (RTF) | Processing wall time divided by input duration. Report separately for model-only and full pipeline, including decode, clustering, attribution and I/O, at declared concurrency. For streams also measure elapsed time from source event to emitted event and report session failures. RTF below 1 does not prove low live latency. |
| CPU, GPU, RAM, VRAM and usage | Record reference hardware, operating environment, device and precision, wall time, CPU utilization and core-seconds, GPU utilization, peak host RAM and peak VRAM, worker count, temporary bytes, and paid CPU/GPU or provider usage units when applicable. Repeat cold and warm runs. Report failures and retries separately. |

Proposed primary DER run uses overlap-inclusive scoring and zero collar. An optional sensitivity run may exclude overlap and use a declared boundary collar such as 250 ms, reported separately. A collar is a scored-region exclusion around reference boundaries. Pin the tool and record whether the setting is expressed as half-width and how it removes reference transitions. Declare annotated scoring regions, frame step where applicable, missing-output treatment, and the scorer's DER and JER configuration. Do not report overlap-preserving and exclusive outputs as equivalent. Test wrong labels, label swaps across chunks, and authorized speaker edits with fixtures. Use automated mocked tests without paid calls, then validate any selected cloud route independently in an approved environment. [DIHARD III evaluation conventions](https://arxiv.org/abs/2012.01477), [dscore reference scoring tool](https://github.com/nryant/dscore), [ECAPA-TDNN verification paper](https://www.isca-archive.org/interspeech_2020/desplanques20_interspeech.pdf).

## 8. Security and Privacy

| Scenario | Required boundary or proposed treatment |
| --- | --- |
| Workspace-scoped profile access | Enforce the meeting workspace and purpose before lookup or matching. Administrative roles do not imply direct access to another user's voice sample or embedding. Enforce permissions in backend jobs, imports, retries, and AI tools. |
| Raw samples and embeddings | Treat both as sensitive personal data. Restrict access, protect data at rest and in transit, and limit purpose and retention. Exclude raw content and vectors from ordinary logs, RAG, and LLM inputs. |
| Revoked consent or profile | Deny fresh matching on the revoked revision, invalidate caches, and recheck queued results before publication. Apply approved deletion and history rules to copied profiles and source samples. |
| Unauthorized matching attempt | Deny before loading a candidate set or generating an enrolled match. Avoid disclosing profile existence, competing scores, or identities to unauthorized users. |
| Incorrect attribution | Use editable anonymous or uncertain labels, maintain provenance, and permit authorized corrections. Reverify any affected conclusions and protect prior human approvals and external actions. |
| Replay and synthetic voices | Speech embeddings can match replayed or synthesized speech and do not prove liveness or presence. Use ordinary account authentication and explicit permissions. Speaker recognition is never a login, access grant, or approval mechanism. |
| External disclosure | Minimize approved input, use limited media access for a chosen job, and review retention, regions, provider terms, and model improvement settings before sending audio. Keep cloud voiceprints outside the default comparison unless separately approved. |
| Profile and model changes | Pin weights, frontend, normalization and profile revision together. Review thresholds after a model or enrollment update, invalidate incompatible comparisons, and use a separately validated migration or re-enrollment. |

Preserve the existing human approval and shared voice boundaries when an attributed transcript is used by the assistant. A speaker label carries no workspace, audience, or tool permission. [User roles and access boundaries](../requirements/02-user-roles.md).

## 9. Candidate Shortlist and Open Decisions

| Area | Candidates to evaluate | Rationale and fallback |
| --- | --- | --- |
| Batch diarization | Local PyAnnote Community-1 first, with WeSpeaker's VoxConverse recipe as a local comparative path | Community-1 exposes both regular and exclusive output. Evaluate actual CPU and GPU feasibility and model access. WeSpeaker provides more explicit control over extracted embeddings and clustering at higher integration cost. |
| Managed diarization | Benchmark Deepgram Nova batch v2 if already evaluating its STT, or pyannoteAI Precision-3 when overlap-preserving diarization is needed | Deepgram can simplify transcript word attribution. Validate overlap requirements independently. Managed processing requires approval for data and spend. Use Live-1 or Deepgram streaming v1 only if a reviewed slice requires live labels. Baseline live STT and final diarization can proceed separately. |
| Embedding extraction | SpeechBrain ECAPA as the independent baseline, compared with WeSpeaker ResNet34-LM and its PyAnnote wrapper | Compare accuracy, false assignment and runtime on the same clips. Reuse one validated compatible path if it fits the internship schedule. Do not compare stored profiles across encoders. |
| Enrollment and matching | Local versioned templates, quality checks, calibrated open-set scores and ambiguous-match rejection | This limits disclosure and can preserve editable anonymous labels when a sample is unsuitable. Fallback to anonymous review during an outage does not remove the mandatory enrollment and matching capability. |
| Native attribution and long recordings | Verified LiveKit publication metadata where available, with aligned per-track processing or mixed-audio diarization. Test whole-file baseline and bounded overlapping windows. | Track provenance can reduce mixed-audio ambiguity. It cannot identify everyone speaking into a shared source. Use incremental decoding and bounded jobs when hardware or provider limits are reached, then verify cross-chunk reconciliation and anchors. |

Hardware on the developer machine and deployment host, API credits or budget, model access, and actual provider acceptance conditions are unresolved. The three-week strategy favors one validated batch diarization path, one compatible embedding and enrollment path, and small comparative trials using the same corpus. Avoid spending the integration window on realtime labels or cross-provider voiceprints unless their need and feasibility are established.

| Decision | Research question |
| --- | --- |
| DEC-005 | Approve enrollment consent, permitted scope, retention and deletion of samples and vectors, and external provider disclosure. |
| DEC-006 | Confirm supported Attendee bot output and LiveKit track modes, ownership metadata, replay and reconnect behavior, and capture timing. |
| DEC-009 | Determine how edited labels, verified findings and citations behave after revisions, and how historical attribution is handled after access changes. |
| DEC-010 | Choose diarization and embedding artifact versions, recognition thresholds and margins, evaluation corpus, collar and overlap rules, and handling of uncertainty. |
| DEC-011 | Benchmark developer and deployment compute, chunk sizes, queue limits, timeline error, cloud API costs and worker capacity. |
| DEC-013 | Establish authorized evaluation fixtures, accounts and credentials, and actual-provider acceptance procedures without paid calls in automated tests. |

| Requirement area | Existing references |
| --- | --- |
| Capture, clock and media | `FR-CAP-001`, `FR-CAP-002`, `FR-CAP-003`, `FR-CAP-004`, `FR-CAP-005`, `FR-CAP-006`, `FR-MED-002`, `FR-MED-004`, `NFR-DUR-001`, `NFR-AIQ-004` |
| Speaker resolution and review | `FR-SPK-001`, `FR-SPK-002`, `FR-SPK-003`, `FR-STT-002`, `FR-TRN-001`, `FR-TRN-003`, `FR-RAG-002`, `NFR-AIQ-002`, `NFR-AIQ-003`, `NFR-CONS-002` |
| Evidence, access and privacy | `FR-INT-002`, `FR-APR-003`, `FR-ACL-001`, `FR-ACL-005`, `FR-REP-003`, `NFR-SEC-002`, `NFR-PRIV-002`, `NFR-PRIV-003`, `NFR-PRIV-004` |
| Evaluation and delivery | `NFR-AIQ-001`, `NFR-PERF-004`, `NFR-COST-002`, `NFR-TEST-001`, `NFR-TEST-002` |

[Functional requirements](../requirements/03-functional-requirements.md), [Non-functional requirements](../requirements/04-non-functional-requirements.md), [User flows and edge cases](../requirements/05-user-flows-and-edge-cases.md), [Decision register](../requirements/06-mvp-and-stretch-goals.md).

## 10. Technical Defense Questions

| Question | Concise answer |
| --- | --- |
| What does diarization output? | Time intervals with anonymous speaker labels, potentially including concurrent labels. |
| How does verification differ from identification? | Verification tests a claimed identity. Identification compares a probe with multiple candidates. |
| Why is open-set identification needed? | A recording may contain unenrolled guests, so the system must be able to reject every known profile. |
| Can VAD detect a speaker change? | It detects speech activity. A speaker can change while speech remains continuous. |
| How does ECAPA produce a fixed-size vector? | It aggregates frame features and uses attentive statistics pooling before an embedding projection. |
| Does an embedding preserve a speaker’s identity exactly? | It approximates voice characteristics and can vary with recording conditions and speech content. |
| Does cosine 0.8 mean 80% confidence? | It is geometric similarity between two vectors. A probability requires separate calibration. |
| Can two 256-dimensional models share profiles? | Equal size does not make their coordinate spaces or score distributions compatible. |
| Why consider the runner-up score? | A close competitor can make a high top score ambiguous. |
| Why keep regular output after using exclusive diarization? | An exclusive view simplifies joining text while the regular output preserves overlapping activity. |
| Does one participant track guarantee one real speaker? | Track metadata identifies the publisher. Shared microphones, playback, and leakage may contain other voices. |
| Are labels stable across chunks? | Anonymous labels are local until the system reconciles them using clean overlap, compatible embeddings, or track evidence. |
| How are timestamps aligned across tracks? | Map each stream and derivative interval to a common origin using source timing, including gaps and late starts. |
| What does DER penalize? | Missed speech, false speech and speaker confusion per unit of reference speaker time. |
| What does JER add? | It averages per-speaker overlap error, reducing dominance by the longest speakers. |
| Is EER the product threshold? | It summarizes a verification trade-off. The operating point depends on false attribution risk and held-out evaluation. |
| Can speaker matching authenticate users? | No. Replay and synthetic speech can defeat similarity alone, and labels never grant privileges. |
| Does changing a speaker label revoke an approved task dispatch? | Update the derived record and reverify affected findings. Preserve the existing approval and external effect. |
| Why separate calibration from evaluation? | Selecting a threshold on the final test set biases the result. |
| Does low RTF imply realtime speaker events? | Low RTF measures throughput. Live behavior also depends on algorithmic look-ahead, buffering, event delivery and network latency. |
