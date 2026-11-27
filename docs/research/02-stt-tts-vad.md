# Speech-to-Text, Text-to-Speech, and Voice Activity Detection

> **Scope update (2026-11-27).** Scope was refocused ([ADR-0007](../adr/0007-phase-a-scope-refocus.md)). Live voice Q&A with barge-in is deferred (DEC-016). TTS is now also used in **batch** mode for the MP3 summary audio ([ADR-0008](../adr/0008-meeting-output-files.md), DEC-015). Streaming STT for live microphone partial transcripts remains in scope. Findings below are kept as research history.

Technical Research Task 02 · Documentation review and benchmark proposal

Official sources were accessed on **2026-11-26**. Model names, languages, quotas, prices, and data controls apply to the cited endpoint or artifact and can change. No models were installed, provider requests made, or experiments run. Language entries indicate documented coverage or an available model token. Usability, intelligibility, and latency in OnMeeting remain unmeasured.

## 1. Speech-to-Text Fundamentals

Automatic speech recognition (ASR) estimates a text sequence from a waveform. A typical front end decodes and validates the audio, converts it to a supported sample rate and channel layout, and divides it into short overlapping analysis windows. The short-time Fourier transform estimates frequency content in each window. Stacking magnitudes or powers over time gives a spectrogram. A Mel filter bank groups nearby frequencies on a perceptually motivated scale, giving relatively finer resolution at lower frequencies. Applying a logarithm compresses the energy range. Whisper uses log-Mel features and an encoder-decoder Transformer. Some other ASR architectures learn features directly from waveform samples. [Whisper research paper](https://proceedings.mlr.press/v202/radford23a.html).

A tokenizer converts text to model units such as subwords, which can represent parts of an Uzbek word, a name, or punctuation. The speech decoder predicts tokens from acoustic features and context. Greedy decoding selects one next token, while beam search compares several candidates and can increase compute and delay. Context and keywords can help with names, but can also introduce terms that were never spoken. A token boundary need not be a word or audio boundary. [Whisper paper](https://proceedings.mlr.press/v202/radford23a.html), [Whisper tokenizer](https://github.com/openai/whisper/blob/main/whisper/tokenizer.py).

| Concept | OnMeeting implication |
| --- | --- |
| Batch recognition | Work from a completed file or bounded intervals. The job can use future context and retry a failed interval. Streaming HTTP output for an uploaded file still requires completed audio input. |
| Native streaming | Feed arriving audio into a persistent provider session. It can emit hypotheses while speech continues. Check the selected model's semantics since a realtime transport can also wait for committed turns. |
| Simulated streaming | Repeatedly decode a rolling buffer with an offline recognizer, then stabilize prefixes across successive hypotheses. This repeats inference and needs an explicit overlap and commit policy. A generator yielding segments from a file is not a live audio session. |
| Partial and final results | Partials may be revised. Associate updates with recording and segment or turn identifiers. Replace the interim text when finalized. Final status does not imply correctness or verified evidence. |
| Word and segment timestamps | Segment start and end describe a span of speech. Word timestamps locate individual words and may come from model tokens or a separate alignment step. Preserve the actual granularity and map either output to original playback time. |
| Language detection and code-switching | An utterance or file language label differs from detection within a multilingual sentence. A hint can improve decoding but can also bias recognition. Test automatic detection, explicit hints, between-turn switches, and within-turn switches separately. |

[Streaming Whisper research](https://arxiv.org/abs/2307.14743), [WhisperX alignment research](https://www.isca-archive.org/interspeech_2023/bain23_interspeech.pdf), [OpenAI transcription workflows](https://developers.openai.com/api/docs/guides/transcription).

**Error metrics.** WER is `(substitutions + deletions + insertions) / reference word count` after word-level edit alignment. CER uses character edit alignment and the reference character count. For example, three errors across 20 reference words give 15% WER. Insertions can make a rate exceed 100%. Prespecify Unicode normalization, apostrophe variants, casing, punctuation, numerals, and the treatment of Uzbek Latin and Cyrillic scripts. Preserve original text separately. Report words emitted during silence separately when the reference has no words. [Whisper evaluation methodology](https://proceedings.mlr.press/v202/radford23a.html).

**Long recordings.** Decode incrementally where possible, choose bounded chunks with boundaries near speech pauses, and add limited context overlap. Map each chunk back to source offsets before joining results. Reconcile duplicated words in the overlap using timing and track context, preserving real repetition and concurrent speakers. Preserve the original recording and explicitly record gaps and missing intervals. A model's internal window, the upload cap, and the meeting duration are different limits. [WhisperX research](https://www.isca-archive.org/interspeech_2023/bain23_interspeech.pdf), [Audio fundamentals](01-audio-fundamentals.md).

## 2. STT Technology Comparison

| Capability | faster-whisper | OpenAI speech-to-text | Deepgram speech recognition |
| --- | --- | --- | --- |
| Recommended comparison | Local multilingual Whisper via CTranslate2. Start with a CPU INT8 model and compare a larger pinned checkpoint if hardware permits. | File or committed-turn `gpt-transcribe`. Native continuous live deltas with `gpt-live-transcribe` in a Realtime transcription session. | Nova-3 general for prerecorded and native WebSocket recognition. Flux is a separate streaming conversation candidate with turn signals and its own language and feature matrix. |
| Batch and streaming | File and batched inference are documented. Add an external rolling-buffer wrapper for simulated streaming. Budget repeated decoding and partial revision. | File transcription supports final or streamed text from completed input. `gpt-transcribe` in Realtime starts after commit. `gpt-live-transcribe` streams as audio arrives and uses client-side turn completion rather than server or semantic VAD in the documented transcription-session setup. | Nova-3 accepts prerecorded files and continuous audio over WebSocket. Interim results may change. `is_final` finalizes a span, while `speech_final` signals endpointing. |
| English, Russian, Uzbek | The multilingual Whisper tokenizer lists `en`, `ru`, and `uz`. Select a compatible multilingual checkpoint. English-only weights are unsuitable for Russian or Uzbek. | The file guide lists English and Russian under its published language criteria. Uzbek is absent from that list and from the reviewed live guide. Confirm exact-model support before promising it. Newer models accept multiple language hints, which are not a guarantee of Uzbek quality. | Nova-3 lists English, Russian, and Uzbek (`uz`, `uz-UZ`) for explicit single-language selection. The November 16 changelog identifies expanded language coverage for batch and streaming. |
| Mixed language | Detect or provide language hints, then test code-switching and short turns. An available language token does not establish accuracy or stable per-word language detection. | Newer transcription guides support multiple language hints and code-switching. Verify the exact combinations and test unsupported or low-confidence combinations. | Nova-3 `language=multi` lists English and Russian, but Uzbek is absent from the published multilingual list. Test the mixed-language path separately. Do not treat explicit Uzbek support as trilingual code-switching support. |
| Timestamps and speakers | Segment timing and optional word timestamps. Integrated Silero VAD is available. Diarization and enrollment need a separate component or authorized track attribution. | Live model lacks word timestamps and speaker labels. Legacy `whisper-1` exposes word and segment granularities, and legacy file-only `gpt-4o-transcribe-diarize` returns speaker-labeled segments. The recommended models do not establish those legacy output guarantees. Validate independent alignment or diarization if required. | Nova provides word timing. Speaker diarization is documented for applicable batch and streaming modes, with model version and response fields varying by mode. Treat speaker numbers as labels, with separate enrollment needed for identity. |
| Formats and limits | PyAV decodes supported file codecs and containers, and the API can work from decoded arrays. Verify all capture fixtures. There is no hosted upload quota for local inference. Model context, RAM and VRAM, time, and worker policy impose limits. | File guide lists FLAC, MP3, MP4, MPEG, MPGA, M4A, OGG, WAV, and WebM with a 25 MB upload cap for the file endpoint. The documented live example sends 24 kHz mono PCM16. Validate exact endpoint quotas and rollover. The Realtime conversation guide documents a 60-minute session maximum for that workflow, which is not the meeting recording limit. | Prerecorded guide documents 2 GB maximum and a 10-minute processing timeout for Nova requests. Processing timeout differs from recorded duration. Verify actual container and encoding compatibility. For raw streams, declare encoding and sample rate. Configure documented keepalive, test disconnect and reconnection, and confirm account concurrency and session limits. |
| Deployment, license, compute | MIT project, with separate checkpoint and dependency terms to verify. Python, PyAV, model weights, and CTranslate2 are needed. CPU INT8 and NVIDIA GPU inference are documented. GPU compatibility depends on CTranslate2, CUDA and cuDNN versions. No per-minute project license fee. Account for runtime, hardware, storage, and operations. | Managed proprietary API under applicable service terms, with no application-host GPU requirement for inference. Requires compatible audio, credentials, billing tier, network, and a correct session adapter. | Managed proprietary API under applicable service terms, with no application-host GPU requirement for inference. Requires credentials, network and region choice, and an adapter for stream lifecycle and event handling. |

**Lifecycle risk.** The OpenAI transcription guide lists February 26, 2027 as the shutdown date for `whisper-1`, `gpt-4o-transcribe`, `gpt-4o-mini-transcribe`, and `gpt-4o-transcribe-diarize`. Do not rely on those endpoints for the long-term timestamp or speaker-label solution. Cloud diarization can be assessed as a capability but does not replace OnMeeting’s optional voice enrollment and speaker verification flow. [OpenAI transcription overview and deprecations](https://developers.openai.com/api/docs/guides/transcription), [file guide](https://developers.openai.com/api/docs/guides/speech-to-text), [Realtime transcription guide](https://developers.openai.com/api/docs/guides/realtime-transcription), [Realtime conversation lifecycle](https://developers.openai.com/api/docs/guides/realtime-conversations).

**STT capability sources.** [faster-whisper official repository](https://github.com/SYSTRAN/faster-whisper), [Whisper tokenizer](https://github.com/openai/whisper/blob/main/whisper/tokenizer.py), [Deepgram models and languages](https://developers.deepgram.com/docs/models-languages-overview), [November 16 language expansion](https://developers.deepgram.com/changelog/2026/11/16), [prerecorded limits](https://developers.deepgram.com/docs/pre-recorded-audio), [streaming features](https://developers.deepgram.com/docs/stt-streaming-feature-overview), [endpointing](https://developers.deepgram.com/docs/endpointing), [audio keepalive](https://developers.deepgram.com/docs/audio-keep-alive).

Deepgram's common formats list includes MP3, MP4, WAV, M4A, Ogg, and WebM, plus FLAC and PCM. Test each OnMeeting fixture against the selected endpoint because a recognized container does not establish that every codec it carries is accepted. For a baseline Nova stream, signed 16-bit little-endian PCM with a declared rate is a candidate. Containerized streams use their format metadata. [Deepgram supported formats](https://developers.deepgram.com/docs/supported-audio-formats), [stream encoding options](https://developers.deepgram.com/docs/encoding/).

### Pricing and data controls

| Option | Public price snapshot and assumptions | Data handling to validate |
| --- | --- | --- |
| faster-whisper | No metered STT API charge for local inference. Measure machine time, power or instance cost, storage, and engineering effort. | With local weights and inference, raw audio can remain on the authorized host. Confirm telemetry, logs, backups, and host access. Local inference does not settle retention. |
| OpenAI | The model cards list `gpt-transcribe` at USD 0.0045 per minute and `gpt-live-transcribe` at USD 0.017 per minute. At 60 billable minutes these imply USD 0.27 and USD 1.02 respectively, before retries or downstream services. | OpenAI lists no training by default for the reviewed API endpoints. Its endpoint table lists no abuse-monitoring or application-state retention for `/v1/audio/transcriptions` and up to 30 days abuse-monitoring retention for `/v1/realtime` and `/v1/audio/speech` by default. Confirm the actual endpoint, regional processing, exceptions, and eligibility or approval for retention controls. |
| Deepgram | Public pay-as-you-go Nova-3 promotional table lists USD 0.0048 per minute monolingual and USD 0.0058 multilingual, plus USD 0.0020 per minute for speaker diarization as an add-on. Pricing page distinguishes prerecorded rates from streaming, and counts processed duration across channels. Verify the mode and plan quote before budgeting. | Deepgram documents `mip_opt_out=true` for supported requests and zero content retention with opt-out after the result returns. Request metadata and usage logs can remain. Verify scope for the selected API, plan, region, and contract. |

[OpenAI GPT-Transcribe model card](https://developers.openai.com/api/docs/models/gpt-transcribe), [GPT-Live-Transcribe model card](https://developers.openai.com/api/docs/models/gpt-live-transcribe), [OpenAI data controls](https://developers.openai.com/api/docs/guides/your-data), [Deepgram pricing](https://deepgram.com/pricing), [Deepgram data handling](https://developers.deepgram.com/trust-security/your-data).

## 3. Voice Activity Detection

A voice activity detector estimates whether short frames contain speech. It can use learned acoustic features or a statistical classifier. Decisions are usually smoothed across frames. A detector with probability output can use separate onset and release thresholds to reduce rapid state changes. Pre-roll buffers include audio just before speech is detected. Padding keeps acoustic context at boundaries. A minimum speech duration rejects brief transients, while a trailing silence window helps decide an endpoint. A short window can cut off pauses and trailing words. A long window can delay the assistant's response. VAD answers whether there is speech. Turn detection estimates whether the speaker has finished, often using silence, transcript context or prosody. Noise reduction changes the waveform and should be tested independently.

| Aspect | Silero VAD | WebRTC VAD |
| --- | --- | --- |
| Model and output | Stateful neural detector producing speech scores. Integration can use TorchScript or ONNX. The official utility provides offline interval and streaming helpers. | Native C detector with binary speech decision and aggressiveness modes 0–3. Higher aggressiveness can miss more speech. It requires application logic for turn assembly. |
| Input and frames | Use decoded mono waveform samples, typically a normalized float tensor. Official wrapper uses 512 samples at 16 kHz or 256 at 8 kHz, both 32 ms, plus internal state and context. Verify exact variant and version. | Mono signed 16-bit PCM at 8, 16, 32 or 48 kHz, in exact 10, 20 or 30 ms frames. A 20 ms frame at 16 kHz has 320 samples and 640 payload bytes. Encoded audio needs decoding first. |
| Local cost and integration | CPU inference is supported. Adds runtime and model assets. Maintain state independently per track, and reset at deliberate discontinuities. MIT project license. | CPU native implementation without neural weights or a GPU. Smaller dependency surface at runtime but needs a maintained binding or build. Upstream BSD-style license and applicable notices should be checked. |
| Comparison hypothesis | Scores and adjustable segmentation may help tune difficult speech and noise. Measure false triggers and misses on the same corpus. | Simple low-overhead baseline for framing and endpoint experiments. Measure whether stricter modes miss quiet utterances or brief interruptions. |

False positives can admit noise, music, or playback echo and trigger unwanted interruption. False negatives can omit quiet words or truncate a speaker. Preserve original audio independent of these decisions. Store interval metadata and source offsets if a model consumes a compacted stream. For example, if source intervals 10–12 s and 20–23 s are concatenated, derivative offset 2.5 s represents source time 20.5 s. Adding 10 s throughout would misplace the citation by eight seconds. In live transcription, validate whether a provider clock advances over silence omitted by the adapter. [Silero official project](https://github.com/snakers4/silero-vad), [Silero frame utilities](https://github.com/snakers4/silero-vad/blob/master/src/silero_vad/utils_vad.py), [WebRTC C API](https://webrtc.googlesource.com/src/+/refs/heads/main/common_audio/vad/include/webrtc_vad.h), [WebRTC frame validation](https://webrtc.googlesource.com/src/+/refs/heads/main/common_audio/vad/webrtc_vad.c).

## 4. Text-to-Speech

Text normalization converts symbols, dates, times, acronyms, and numbers into a form intended to be read aloud. For example, the pronunciation of 03/04 depends on the intended locale and date interpretation. Grapheme-to-phoneme conversion maps written text to pronunciation units. Names, Uzbek apostrophes, Cyrillic text, abbreviations, and code-switches need native-speaker review. An acoustic model predicts speech representations from normalized text and voice or style conditioning. A vocoder produces waveform samples from acoustic features. Some architectures learn these stages jointly. [VITS research](https://proceedings.mlr.press/v139/kim21f.html), [StyleTTS 2 research](https://arxiv.org/abs/2306.07691).

Batch synthesis produces complete audio for later playback. HTTP output streaming delivers bytes before the full response finishes, often from a single complete text input. Bidirectional text streaming accepts incremental text while returning audio, when the specific model and endpoint support it. Clause-by-clause local generation is also possible but can break prosody. Measure time to first playable audio from synthesis request or first accepted text, plus user-perceived voice turn latency from end of speech to first audible sample. A small buffer absorbs jitter. A large buffer adds latency and makes more queued audio available to play by mistake after interruption.

| Candidate | Language coverage and quality questions | Synthesis and deployment | Price and license |
| --- | --- | --- | --- |
| Kokoro-82M | Official voice inventory includes US and UK English. It does not list Russian or Uzbek. Check naturalness, names and clause seams with reviewers. | Local model with official Python pipeline yielding audio pieces from split text, with 24 kHz output in its example. Measure CPU cold and warm start and optional acceleration. Wrap local output if incremental playback is needed. | Apache-2.0 weights per model card. Audit phonemizer, voice assets and dependencies separately. No metered local synthesis fee. [Model card](https://huggingface.co/hexgrad/Kokoro-82M), [voice inventory](https://huggingface.co/hexgrad/Kokoro-82M/blob/main/VOICES.md), [official inference library](https://github.com/hexgrad/kokoro). |
| Piper | Official voice catalog includes English and Russian. Uzbek is absent from the reviewed catalog. Quality is voice-specific. | Local ONNX voices, CPU as a starting candidate, with optional CUDA path documented. Can emit audio chunks through its Python interface or raw output. Packages and voice assets add deployment work. Measure runtime and prosody on the reference host. | Current OHF-Voice engine is GPL-3.0. Verify each voice model card and dependency. No metered local synthesis fee. [Engine](https://github.com/OHF-Voice/piper1-gpl), [voices](https://github.com/OHF-Voice/piper1-gpl/blob/main/docs/VOICES.md), [Python API](https://github.com/OHF-Voice/piper1-gpl/blob/main/docs/API_PYTHON.md). |
| ElevenLabs | Eleven v4 Turbo and v3 families list English, Russian, and Uzbek. Flash v2.5 lists English and Russian but not Uzbek. Use native listeners before making Uzbek quality claims. | Hosted TTS. v4 Turbo is a documented realtime candidate. Check model support for HTTP output streaming and incremental text via WebSocket independently. A published model latency figure is not OnMeeting end-to-end latency. Needs credentials, network and buffering. | Proprietary API. Billing depends on plan and model, usually credits per submitted character or quoted USD per 1,000 characters. Published guidance gives one credit per character for v4 and v3, and discounted rates for supported Turbo, Flash and v3 Conversational variants. Confirm the exact variant. Default retention and eligible enterprise zero-retention mode differ. [Models](https://elevenlabs.io/docs/overview/models), [TTS capability](https://elevenlabs.io/docs/overview/capabilities/text-to-speech), [pricing](https://elevenlabs.io/pricing), [retention](https://elevenlabs.io/docs/eleven-api/resources/zero-retention-mode). |
| OpenAI TTS | Legacy Speech API guide lists English and Russian, with voices optimized for English. Uzbek is not listed there. Do not infer identical coverage for the Realtime replacement. Evaluate pronunciation, instruction adherence and language fidelity. | Legacy `gpt-4o-mini-tts` has streamed audio output from text using HTTP, plus complete file output. OpenAI directs migration to `gpt-realtime-2.1-mini` via Realtime, a different workflow. Test controlled narration of approved text, cancellation and voice language coverage before using it as a TTS substitute. | Proprietary API. The legacy model card lists USD 0.60 per million input text tokens and USD 12 per million output audio tokens. For `gpt-realtime-2.1-mini`, the pricing page lists USD 0.60 and USD 2.40 per million text input and output tokens, and USD 10 and USD 20 per million audio input and output tokens, excluding cached rates. Budget actual modality usage. See endpoint-specific retention. [Speech guide](https://developers.openai.com/api/docs/guides/text-to-speech), [legacy model card](https://developers.openai.com/api/docs/models/gpt-4o-mini-tts), [Realtime pricing](https://developers.openai.com/api/docs/pricing), [data controls](https://developers.openai.com/api/docs/guides/your-data). |

The OpenAI Speech guide schedules shutdown of `tts-1`, `tts-1-hd`, and `gpt-4o-mini-tts` for **January 6, 2027**. The Realtime replacement is not accepted by the Speech endpoint. No plan discounts, promotions, budget, or quality ranking are assumed. For a simple usage example, 10,000 eligible characters at one credit per character use 10,000 credits, before retries. A per-token speech flow cannot be converted accurately to character or minute pricing without measuring its usage. [OpenAI Speech migration note](https://developers.openai.com/api/docs/guides/text-to-speech), [ElevenLabs pricing](https://elevenlabs.io/pricing).

## 5. OnMeeting Integration Design

### Live meeting transcription and uploaded media

Run recording and transcription as separate branches. In live microphone capture, enforce consent and permissions, preserve received audio and its source offsets, and send a compatible derivative to a live STT adapter. Merge partial events by session and span. On reconnect, reconcile received audio and transcript events, then disclose any interval never captured. Finalize and, if needed, align with a batch pass before exposing timestamps as evidence. The live provider can fail without stopping valid capture. For uploaded audio/video, preserve the original, probe streams, derive model-specific audio, and submit bounded chunks near pauses. Merge word or segment timings, perform diarization or authorized track attribution, and publish aligned speaker-labeled text. Use the same ingestion and evidence mapping for authorized LiveKit, bot, extension, upload, and microphone media. VAD metadata can guide the speech branch. It cannot delete original material or erase timeline gaps.

```mermaid
flowchart TD
    Live["Authorized live microphone or meeting audio"] --> Capture["Preserve received audio and source offsets"]
    Capture --> Interim["Native streaming STT or evaluated rolling-window adapter"]
    Interim --> UI["Show replaceable partial transcript"]
    Upload["Authorized completed upload or capture"] --> Original["Preserve original and available tracks"]
    Capture --> Original
    Original --> Probe["Probe, select tracks, and derive compatible audio"]
    Probe --> Chunks["Use VAD intervals and bounded chunks"]
    Chunks --> Batch["Batch STT and speaker attribution"]
    Batch --> Align["Map local timestamps and reconcile overlap"]
    Align --> Final["Publish aligned transcript and evidence links"]
```

### Standalone assistant and native meeting participation

Evaluate a cascaded pipeline first. Endpoint the user’s turn, convert it to text, resolve permissions and retrieve evidence or current authorized tasks, then generate a grounded answer and synthesize approved text. Keep citations in the associated UI and preserve text access if speech fails. Distinguish input audio intended for the assistant from meeting capture. An attendee speaking in a room is not inferred to have authorized recording or requested a tool action. In-room speech requires an authorized requester and current known audience. Apply the intersection of their source permissions **before retrieval and external model disclosure**, then recheck before audio publication and on audience changes. Stop shared delivery if the audience becomes unknown or unauthorized. Sensitive mutations still require human approval. The assistant must speak as itself.

```mermaid
flowchart LR
    User["Standalone microphone or authorized native room input"] --> Turn["VAD and turn detection on conversational branch"]
    Turn --> STT["Streaming STT and final user turn"]
    STT --> ACL{"Requester and intended listeners authorized?"}
    ACL -->|No or unknown| Safe["Withhold restricted output"]
    ACL -->|Yes| Evidence["Backend scopes RAG and current task tools"]
    Evidence --> Text["Grounded text with citations"]
    Text --> TTS["Synthesize approved content"]
    TTS --> Gate{"Audience still authorized?"}
    Gate -->|No| Safe
    Gate -->|Yes| Play["Deliver text and permitted audio"]
```

### LiveKit Agents assessment

LiveKit Agents provides an AgentSession abstraction for voice pipelines, turn detection, provider integration, and interruption. Assess it for the native-room extension and reusable orchestration behind the standalone voice experience. The P0 standalone flow must retain its required WebSocket input path and work without starting a meeting. A room-based client transport alone does not satisfy that requirement. Test support for the selected STT and TTS models, custom endpoint logic, and pre-publication audience checks. Agent dispatch, recording and egress, and tool authorization are separate responsibilities. Using Agents or a hosted inference integration would also need review of deployment, region, billing, and additional data recipients. A thin application-managed loop remains an alternative if the framework cannot enforce the required boundaries. [AgentSession](https://docs.livekit.io/agents/logic/sessions/), [LiveKit turn and interruption handling](https://docs.livekit.io/agents/logic/turns/), [LiveKit Inference](https://docs.livekit.io/agents/models/inference/).

### Barge-in and failure behavior

Keep input active during output. Distinguish intended speech from echoes, background sounds, and backchannels through measured detection policies. On a qualified interruption, stop local or room playback promptly, flush queued audio, request cancellation of in-flight generation or TTS where the provider allows it, and discard delayed chunks from the old response. Keep the next turn separate and record only the delivered prefix in conversation context when possible. Canceling generation alone leaves already buffered audio to play. If cancellation is unavailable, stop publication anyway and measure residual billed work. Preserve original capture through interruptions. On provider failure retain authorized text and job state, apply bounded retry or an approved fallback, and avoid a duplicate or unauthorized effect.

```mermaid
flowchart TD
    Playing["Assistant audio playing"] --> Interrupt{"Qualified speech interruption or authorization loss?"}
    Interrupt -->|No| Playing
    Interrupt -->|Yes| Stop["Stop playback and clear queued audio"]
    Stop --> Cancel["Cancel old generation or synthesis when supported"]
    Stop --> Discard["Discard late chunks from old response"]
    Cancel --> Next["Start next authorized turn or withhold output"]
    Discard --> Next
```

## 6. Reproducible Evaluation Plan

1. **Freeze the corpus and settings.** Use consented or synthetic Uzbek, English and Russian speech with human-reviewed text, word or segment anchors, speaker labels and speech intervals. Include monolingual and mixed utterances, quiet speech, silence, keyboard noise, room echo, far-field microphones, and overlapping speakers. Include at least one multi-hour fixture for the proposed three-hour stress run and preserve source track metadata. Separate tuning and test clips, including across speakers where feasible.
2. **Make comparisons reproducible.** Specify dataset revisions, normalizer rules, model and voice versions, decoding settings, sample format, transport, VAD mode or threshold, padding and silence rules, chunk length and overlap, hardware, runtime versions, network conditions and provider region. Compare providers on the same source audio and document adapter conversions. Record run counts, repeated trials, cold and warm starts, failures, and sample counts by language and condition.
3. **Score by component and end to end.** Use the boundaries below. Keep proposed Task 04 targets separate from observed measurements. Include failure rates beside percentiles of completed samples.
4. **Inject failures.** Use mocks to simulate provider timeout, throttling, disconnect, duplicate events, lost authorization, and late audio following cancellation. Use a real-provider acceptance run only after authorization, with an agreed budget and data policy. Test model and adapter replacement separately from quality comparisons.

| Area | Measurement |
| --- | --- |
| ASR accuracy | Report WER and CER overall and per language, noise condition, and switch pattern. Report false words on silence separately, protect names and numbers in the reference scoring, and audit committed text alongside unstable interim text. |
| Live and file latency | Measure phrase end to first matching visible partial, speech end or commit to final visible text with both clocks reported, and file job start to completed result. Report p50 and p95 and distinguish queue, provider, network, and client rendering time. |
| Timestamp accuracy | Compute signed and absolute errors against reviewed source anchors. Report p50, p95 and maxima by timestamp granularity, including around chunk seams, after gaps, and late in the recording. Report missing anchors separately. |
| VAD | On a common reference grid, calculate precision as detected reference speech divided by detections and recall as detected reference speech divided by reference speech. Report missed onsets, premature endpoints, false triggers, and delay from human-annotated speech end to endpoint signal. Compare recordings and turn policies independently. |
| TTS and voice | Measure request to first decodable and first audible audio, end of user speech to first audible answer, and interrupt onset to last old audible sample. Blind native-speaker raters to candidate identity, score intelligibility and naturalness with a defined scale, and log pronunciation errors, clipping, gaps, and repeated text. |
| Resource use | Record peak CPU, GPU, RAM and VRAM, queue depth, scratch space, actual audio minutes and channels sent, API requests, token or character counts, and retries. Compute real-time factor as processing wall time divided by source duration, reporting which stages are included. |
| Security and resilience | Verify original checksums and source timing through reconnect, no replay of stale output after interruption, no restricted text sent to the speech provider, and no speech leak when room membership changes. |

Task 04's proposed p95 limits of 2 s for partials, 3 s to first voice response, 500 ms for barge-in, and 1 s absolute timestamp error provide comparison points. WER, CER, VAD thresholds, speaker matching, and reference hardware remain open. No benchmark results or budget approval are implied. [Non-functional requirements](../requirements/04-non-functional-requirements.md).

## 7. Candidate Shortlist and Open Decisions

| Path | Candidates to test | Trade-off and fallback |
| --- | --- | --- |
| Local batch and private audio | faster-whisper multilingual CPU INT8 and a larger pinned GPU model if available, with Silero as a segmentation candidate | Local processing can reduce external disclosure but competes for compute. Use WebRTC VAD as a lightweight baseline, and limit concurrency before expanding workers. Timestamp and diarization acceptance require independent checks. |
| Cloud meeting STT | Deepgram Nova-3 explicit Uzbek and English/Russian modes, compared with OpenAI GPT-Transcribe batch and GPT-Live-Transcribe streaming | Deepgram offers documented timing and diarization options. OpenAI's live deltas require a separate timestamp path. Compare both on code-switching and align against source media. No automatic failover may send private media to a different provider without approval. |
| Local voice output | Kokoro for English and Piper voices for English and Russian | Local voices avoid hosted inference charges. Current reviewed inventories do not establish an Uzbek voice. If a language lacks a validated voice, show a clear limitation and preserve text rather than silently switching languages. |
| Cloud voice output | ElevenLabs v4 Turbo as an Uzbek-listed candidate, and OpenAI's Realtime migration path as a separate controlled voice proof of concept | Compare buffering and real interruption behavior. Check exact endpoint, budget, pronunciation, and retention. Preserve text and citations on failure. Text fallback is graceful degradation and does not satisfy mandatory voice acceptance by itself. |
| Orchestration | LiveKit Agents for the P1 native meeting slice, plus a small WebSocket voice loop for the P0 baseline | Validate reusable components early and keep authorization in OnMeeting. If timing or audience enforcement is inadequate, defer native participation while retaining standalone voice Q&A. |

| Existing decision | Open question |
| --- | --- |
| DEC-005 | Which recordings, turns, voice data, and derived text may leave the deployment, and under what consent, retention and regional terms? |
| DEC-006 | Which capture formats, provider signals, native tracks, and reconnect behavior are available and verified? |
| DEC-009 | How are intended room listeners established and revalidated, speech policies chosen, and interrupted or saved turns handled after access changes? |
| DEC-010 | Which model versions, languages, timestamp paths, VAD settings, TTS voices and scoring rubrics meet the agreed criteria? |
| DEC-011 | What developer and deployment hardware, worker limits, network, concurrency, and API budget can be used within the internship schedule? |
| DEC-013 | Which credentials, representative test data, and real-provider environments may be used for acceptance? |

Traceability includes `FR-CAP-001`, `FR-CAP-006`, `FR-CAP-007`, `FR-MED-002`, `FR-STT-001` through `FR-STT-003`, `FR-SPK-001`, `FR-TRN-001`, `FR-AST-001`, `FR-AST-002`, `FR-REP-001`, `FR-REP-003`, `NFR-REL-001`, `NFR-DUR-001`, `NFR-PRIV-003`, `NFR-PRIV-005`, `NFR-AIQ-001`, `NFR-AIQ-002`, `NFR-AIQ-004`, `NFR-AIQ-009`, `NFR-TEST-001`, and `NFR-TEST-002`. [Functional requirements](../requirements/03-functional-requirements.md), [Non-functional requirements](../requirements/04-non-functional-requirements.md), [Decision register](../requirements/06-mvp-and-stretch-goals.md).

## 8. Technical Defense Questions

| Question | Concise answer |
| --- | --- |
| What does ASR estimate? | A text token sequence conditioned on the captured waveform or its acoustic features. |
| How does a spectrogram differ from a Mel spectrogram? | A spectrogram uses frequency bins over time. Mel filtering groups energy into perceptually spaced bands. |
| Why is a model token different from a word? | Tokenizers can split words into subwords, attach punctuation, or emit control tokens. |
| Is a streamed response to an uploaded file realtime input? | The file is already available. Native streaming accepts incoming audio while recording continues. |
| How can an offline recognizer emit partials? | Decode overlapping rolling windows and stabilize hypotheses across successive passes. This adds repeated inference. |
| Why can final transcripts still be wrong? | Finalization commits a hypothesis for a span. It does not check the hypothesis against ground truth. |
| When do word timestamps matter? | Precise highlighting and excerpt alignment use them. Segment timestamps may suffice for sentence navigation if measured accurately. |
| How should a chunk timestamp be reconstructed? | Apply the preserved source offset and discontinuity mapping before reconciling neighboring chunks. |
| Does language detection solve code-switching? | A single language label cannot describe multiple languages within a turn. Evaluate those switches explicitly. |
| What do WER and CER measure? | Edit errors relative to the reference word or character count under a declared normalization policy. |
| What does VAD do? | It estimates whether a frame contains speech. Noise suppression changes the signal itself. |
| Why keep pre-roll? | Onset detection arrives after some speech starts. Pre-roll restores initial syllables to the speech input. |
| Why leave original recording independent of VAD? | Frame errors or trimmed silence otherwise remove evidence or break source timing. |
| How do Silero and WebRTC VAD differ? | Silero provides neural speech scores with model-specific frames. WebRTC consumes strict PCM frame sizes and emits a binary decision. |
| What is a vocoder? | The synthesis stage that produces waveform samples from acoustic features or conditioned representations. |
| Is time to first byte the same as time to first audio? | Decoding, buffering, transport and playback scheduling can delay the first audible sample. |
| What must happen on barge-in? | Stop playback, clear queued audio, cancel old generation where possible, drop late chunks, and listen for the new turn. |
| Why recheck native meeting listeners before playback? | A participant may join or lose permission while a response is being generated. |
| Is Uzbek listed in a model sufficient for product support? | A listing supports feasibility research. Native-speaker evaluation and representative voice or transcript tests establish usability. |
| How should a provider outage affect the recording? | Keep authorized capture and original media available, expose degraded speech processing, and retry through approved paths. |
