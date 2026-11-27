# Audio Fundamentals for OnMeeting

> **Scope update (2026-11-27).** Scope was refocused ([ADR-0007](../adr/0007-phase-a-scope-refocus.md)). The Chrome extension is removed and native LiveKit capture moves to Phase B. Browser microphone, upload, and the Attendee meeting bot remain the active capture sources. Findings below are kept as research history.

Technical Research Task 01 · Research and candidate design

OnMeeting needs to preserve what was recorded, provide models with compatible audio, and map each transcript segment and citation back to the media the user plays. Capture quality, processing format, and playback format are separate design choices. This document uses **16 kHz, signed 16-bit mono PCM** as an example processing format pending model compatibility and quality evaluation.

## 1. From Sound to Digital Samples

Sound is a continuous variation in air pressure. A microphone converts it into an analog electrical signal. An analog-to-digital converter samples that signal at regular intervals and quantizes each amplitude to one of a finite number of values. Linear PCM stores the resulting amplitude codes at uniform time intervals. Sampling controls time resolution. Quantization controls amplitude resolution and introduces rounding error. Microphone position, room noise, analog gain, and upstream processing can affect the recording before any server conversion occurs.

```mermaid
flowchart LR
    Sound["Sound pressure"] --> Mic["Microphone and analog signal"]
    Mic --> Filter["Anti-alias low-pass filter"]
    Filter --> Sample["Sample at regular time intervals"]
    Sample --> Quantize["Quantize each amplitude"]
    Quantize --> PCM["Digital PCM samples"]
```

### Sample rate and the Nyquist–Shannon principle

Sample rate measures samples per second **per channel**. At 48 kHz, each channel contains 48,000 sample values per second. For ideal reconstruction of a baseband signal limited to bandwidth $B$, use a sample rate greater than $2B$ in practice. Half the sample rate is the Nyquist frequency. Real filters need a transition band, so keep the intended passband below that limit. A 16 kHz waveform has an 8 kHz Nyquist frequency. Without adequate filtering, a 10 kHz tone sampled at 16 kHz can appear at 6 kHz. This folding is aliasing and cannot be reliably undone from the sampled waveform. Upsampling cannot restore frequencies removed upstream. [Shannon, *Communication in the Presence of Noise*, § II](https://fab.cba.mit.edu/classes/S62.12/docs/Shannon_noise.pdf), [FFmpeg resampler documentation](https://ffmpeg.org/ffmpeg-resampler.html).

### Bit depth, sample formats, and bytes

Signed $N$-bit two’s-complement PCM has $2^N$ possible codes, from $-2^{N-1}$ to $2^{N-1}-1$. Signed 16-bit PCM has 65,536 codes from −32,768 to +32,767. Dividing by 32,768 is one way to convert these codes to floating-point values from −1 to just below +1. Integer PCM is one possible representation. Decoders and audio APIs may use floating-point buffers, different signedness, or wider storage words. For example, conventional 8-bit PCM in WAVE is unsigned. Use the stored bytes per sample in size calculations when valid bits and storage width differ. [Microsoft waveform audio data types](https://learn.microsoft.com/en-us/windows/win32/multimedia/devices-and-data-types), [RTP L16 specification](https://datatracker.ietf.org/doc/html/rfc3551#section-4.5.11).

| Signed 16-bit value | Hexadecimal word | Little-endian bytes | Big-endian bytes |
| ---: | --- | --- | --- |
| 0 | `0000` | `00 00` | `00 00` |
| 1 | `0001` | `01 00` | `00 01` |
| −2 | `FFFE` | `FE FF` | `FF FE` |
| −32,768 | `8000` | `00 80` | `80 00` |
| +32,767 | `7FFF` | `FF 7F` | `7F FF` |

A sample frame contains one sample value from each channel at a common instant. Packed stereo commonly interleaves values as `L0 R0 L1 R1`. Planar audio keeps one buffer per channel. Raw PCM bytes have no self-describing header. Sender and receiver must agree on rate, sample representation, byte order, channel order, and packing. FFmpeg’s `s16le` denotes signed 16-bit little-endian raw PCM. RTP L16 uses big-endian bytes, so the two require different decoding conventions. [FFmpeg formats documentation](https://ffmpeg.org/ffmpeg-formats.html), [RTP L16 specification](https://datatracker.ietf.org/doc/html/rfc3551#section-4.5.11).

## 2. Channels, Tracks, Codecs, and Containers

**Mono** has one channel, **stereo** has two, and **multichannel** audio can contain additional positions or sources. A media container may hold several independent audio tracks, each with its own channels and timestamps. Stereo inside one mixed track can contain many speakers. Separate participant tracks can preserve attribution and overlapping speech if the capture system exposes stable track ownership and timing. Audio played into a participant’s microphone or shared by that participant can still contain other voices. Keep track ownership distinct from speaker identity inferred from speech.

A **codec** describes how media is encoded and decoded. A **container** organizes encoded streams, timestamps, and metadata. WAV commonly wraps uncompressed PCM. MP4 can carry AAC audio and video. WebM can carry Opus audio and video, and Ogg can wrap Opus. A filename or MIME declaration is a hint. Probe the actual streams and validate decoding before accepting their processing results. Remuxing changes the container without re-encoding the selected streams when the destination supports them. Transcoding decodes and re-encodes, which can add generation loss with lossy codecs. [FFmpeg stream selection and streamcopy](https://ffmpeg.org/ffmpeg.html), [Ogg Opus mapping](https://www.rfc-editor.org/rfc/rfc7845.html).

| Representation | What decoding produces | OnMeeting trade-off |
| --- | --- | --- |
| Uncompressed linear PCM | The stored sample values | Straightforward for model inputs and fixtures. Storage and transmission grow linearly with sample rate, width, channels, and duration. |
| Lossless compression such as FLAC | The same PCM samples that were encoded | Can reduce storage while preserving those samples. Savings depend on content, and receiving tools must support the codec. |
| Lossy compression such as Opus, AAC, or MP3 | An approximation of the encoded source signal | Saves bandwidth and storage. Low bitrates and repeated transcoding can degrade speech cues, especially speech in noise or overlapping speech. |

Decoding a lossy original to PCM preserves the decoder output. It cannot undo information loss from the original encoding. OnMeeting should retain the material it actually received, including its container and track layout where available. [Opus specification](https://www.rfc-editor.org/rfc/rfc6716.html), [FLAC specification](https://www.rfc-editor.org/rfc/rfc9639.html).

## 3. Bitrate and Size Calculations

For packed PCM, multiply sample rate by stored bits per sample and channel count to obtain bits per second. Divide by eight to obtain bytes per second, then multiply by duration. These are payload sizes. Exclude file headers, padding, transport overhead, and metadata. Here kbit/s and MB use decimal units, while MiB uses 1,048,576 bytes. Three hours is 10,800 seconds.

| Case | Calculation | Result |
| --- | --- | --- |
| Candidate speech PCM | 16,000 × 16 × 1 | 256,000 bit/s or 32,000 B/s |
| Three hours of candidate PCM | 32,000 × 10,800 | 345,600,000 B = 345.6 MB ≈ 329.59 MiB |
| Three hours of 48 kHz 16-bit stereo PCM | 48,000 × 16 × 2 ÷ 8 × 10,800 | 2,073,600,000 B = 2,073.6 MB ≈ 1,977.54 MiB |
| 20 ms of candidate PCM | 16,000 × 0.020 × 2 | 320 sample frames = 640 B |
| 30 s of candidate PCM | 32,000 × 30 | 960,000 B = 0.96 MB |
| Three-hour compressed audio at an assumed 64 kbit/s average | 64,000 ÷ 8 × 10,800 | Approximately 86.4 MB before overhead |
| Three-hour video and audio at assumed averages of 2 Mbit/s and 128 kbit/s | 2,128,000 ÷ 8 × 10,800 | Approximately 2,872.8 MB before overhead |

These are arithmetic examples. A variable-bitrate encoding and its container will vary in size. Decoded memory usage can be much larger than upload size. For example, a 48 kHz float32 mono decode uses the same payload bytes per second as 48 kHz signed 16-bit stereo. Intermediate buffers, copies, and parallel jobs add to peak memory.

## 4. Streaming, Processing, and Conversion

| Unit | Role | OnMeeting implication |
| --- | --- | --- |
| PCM sample frame | One simultaneous sample from each channel | Count sample frames per channel when converting a PCM index to elapsed time. |
| Codec frame or transport message | A small unit used for encoding or delivery | Packet duration and sender batching can vary. Track order, timestamps, and discontinuities. Preserve recoverable audio and handle duplicate delivery after reconnect. |
| Recorder blob | An event-driven piece of encoded recorder output | Blob timing can vary. Individual pieces may depend on container headers or previous fragments and may be unplayable alone. Avoid using blob count as a clock. |
| Processing chunk | A bounded unit for batch decoding, transcription, or diarization | Choose boundaries using model limits and speech pauses where feasible. A chunk can span many transport messages. Context and overlap improve boundary recognition but increase work and require result reconciliation. |

The 20 ms and 30 s examples illustrate different units. Neither is an approved capture interval or processing chunk length. For live partials, short buffers can improve responsiveness but increase message overhead. Longer buffers reduce overhead and can add delay. [W3C MediaStream Recording](https://www.w3.org/TR/mediastream-recording/), [Opus framing](https://www.rfc-editor.org/rfc/rfc6716.html).

- **Resampling** changes the number of sample frames per second while preserving duration, subject to rounding, filtering, and alignment. Downsampling requires anti-alias filtering. Changing the rate label on unchanged bytes changes playback speed and pitch instead.
- **Downmixing** combines channels. An illustrative stereo mix is `0.5 × L + 0.5 × R`. It can reduce bandwidth and simplify model input, but may cancel opposite-phase signals, mask an individual voice, or discard spatial and turn-taking cues. Keep independently available tracks and compare per-track processing with a mix, especially for overlapping speakers.
- **Clipping** occurs when peaks exceed the allowed signal range and saturate. It can occur in the microphone chain, during gain or mixing, or when converting to integer samples. Leave headroom and measure peaks. Lowering the gain of pre-clipped audio cannot recover clipped detail.
- **Normalization** can mean format standardization or level adjustment. Peak normalization scales by the largest sample magnitude. Loudness normalization targets perceived program level and should account for true peaks. Segment-by-segment gain changes or aggressive processing can amplify background noise and alter speaker cues. Evaluate any level adjustment against unchanged decoded input.

[FFmpeg resampler documentation](https://ffmpeg.org/ffmpeg-resampler.html), [FFmpeg audio filters, including pan and loudnorm](https://ffmpeg.org/ffmpeg-filters.html).

## 5. Timeline Reconstruction and Evidence

Treat the playable source timeline as the coordinate system for transcripts, speaker turns, waveform, and quoted evidence. Preserve submitted media timestamps and stream start offsets. Container presentation timestamps (PTS) are in each stream’s time base. For example, PTS 240,000 in a 1/48,000-second time base is five seconds in that stream’s timestamp coordinate. If the chosen playable timeline origin is PTS 48,000 in the same time base, its playback offset is four seconds. Choose and record a common origin before aligning multiple tracks. Codec delay, trimming, padding, delayed track starts, gaps, and a change of clock after reconnect may require different mappings for different intervals. [FFmpeg timestamp and stream documentation](https://ffmpeg.org/ffmpeg.html), [FFprobe packet and frame inspection](https://ffmpeg.org/ffprobe.html).

For a contiguous, rate-correct processing chunk, `global time = mapped source time of chunk sample zero + local time`. Use integer sample-frame indices or rational time bases where available, converting at system boundaries to avoid accumulated rounding. For example, if a 16 kHz chunk starts at source time 58.000 s, a word at local sample-frame index 38,400 occurs at 58.000 + 38,400 ÷ 16,000 = **60.400 s**. If a previous chunk reports that same word at 60.400 s globally, reconcile the two observations in the overlapping interval. Compare timing, text, and track or speaker context before choosing a boundary or deduplicating. Keep genuine repeated words and simultaneous speaker turns. The addition formula applies only within a mapped contiguous interval. If silence is removed or gaps are padded, retain the mapping and represent gaps explicitly.

```mermaid
flowchart LR
    Source["Source timestamps and track offsets"] --> Map["Map captured intervals to playback time"]
    Map --> A["Chunk A with source start"]
    Map --> B["Chunk B with overlapping context"]
    A --> Local["Model timestamps relative to each chunk"]
    B --> Local
    Local --> Global["Convert to source playback offsets"]
    Global --> Merge["Reconcile overlap and preserve genuine simultaneous speech"]
    Merge --> Seek["Validate transcript seeks and evidence citations"]
```

Track alignment and diarization solve different problems. A track can join late or drift relative to others. A speaker label can be local to a chunk. Review both before assigning identities or stitching speaker turns. Use manually labeled anchors at the start, across segment boundaries, after interruptions, and near the end of long recordings. Compare absolute errors and disclose failed or missing alignment. The three-hour fixture and p95 alignment tolerance in Task 04 remain proposed evaluation targets.

## 6. Application to the Five Capture Methods

| Capture method | Original media to preserve | Processing and validation focus |
| --- | --- | --- |
| Browser microphone · `FR-CAP-001` | Audio actually captured and recoverable under the browser capture protocol, including documented gaps. Preserve the finalized original recording. | Check microphone permission, observe actual format, distinguish partial from final text, and reconnect to the same recording with deduplication. A disconnect can leave recoverable buffered audio or an interval never captured. |
| File upload · `FR-CAP-002` | Original uploaded MP3, WAV, M4A, OGG, MP4, or WEBM bytes. | Validate and probe the selected streams. Extract audio from video for speech while preserving the video timeline and original. Treat absent or unsupported audio as an actionable processing outcome. |
| Native LiveKit recording · `FR-CAP-003` | Authorized recording output and separate participant tracks where supported by the selected setup. | Verify track availability, track identity and starts, and any capture gaps. Preserve a composite if supplied and use per-track speech processing or an evaluated mix as appropriate. LiveKit documents track egress. Actual formats and capabilities require a proof of concept. |
| External meeting bot · `FR-CAP-004` | Media delivered for the authorized capture request, with available timing and track metadata. | Verify provider authenticity and request association, then inspect the actual output. With Attendee, the primary provider, the documented output is a mixed MP4 or MP3 recording with a `start_timestamp_ms`. Individual tracks and finer timing detail are unvalidated. Never infer recording success or participant tracks from an unsupported status. |
| Chrome extension · `FR-CAP-005` | Authorized tab and microphone capture, with separate sources where supported and appropriate. | Retain source identity, align tab and mic timing, and test continuity when the popup closes. When both capture the same voice through speaker bleed, assess echo and duplicated speech before mixing. Chrome documents tab capture. Microphone permission and actual extension lifecycle need independent validation. |

[W3C MediaStream Recording](https://www.w3.org/TR/mediastream-recording/), [Chrome tabCapture documentation](https://developer.chrome.com/docs/extensions/reference/api/tabCapture), [LiveKit track egress](https://docs.livekit.io/transport/media/ingress-egress/egress/track/).

## 7. Conceptual Pipeline and Large-Media Constraints

```mermaid
flowchart TD
    Capture["Authorized capture or upload"] --> Ingest["Shared ingestion and media validation"]
    Ingest --> Original["Preserve original bytes, tracks, and available source timing"]
    Original --> Play["Authorized playback or linked playback derivative"]
    Ingest --> Observe["Probe actual format, streams, and timing"]
    Observe --> Derive["Select, decode, and convert audio for each speech model"]
    Derive --> Chunk["Stream or process bounded chunks with source offsets"]
    Chunk --> Speech["Transcribe and attribute speakers"]
    Speech --> Align["Align to source timeline and reconcile overlaps"]
    Align --> Review["Review synchronized transcript and evidence"]
    Play --> Review
```

This is a research proposal. Validate authorization and applicable consent before capture, preserve accepted originals independently of converted assets, and keep enough source provenance to verify or reproduce a derivative. An authorized playback derivative may be appropriate for browser compatibility. Its timeline still needs a tested mapping. Model inputs can differ by task. Streaming STT, batch transcription, diarization, and speaker matching may each accept different sample rates, codecs, channel layouts, or buffers. Compare 16 kHz signed 16-bit mono against supported alternatives on reviewed fixtures and preserve per-track or higher-resolution media when available.

For multi-hour recordings, compare limits at every boundary. Upload size, decoded duration, number of tracks, model request limits, worker memory, scratch space, wall time, and parallelism can be independent. Stream or spool incrementally where the format and selected tools allow. Some containers require seekable data or end-of-file metadata, so plan for bounded scratch storage and finalized uploads before batch inspection. Avoid allocating an entire decoded meeting in memory. Use asynchronous job status, bounded concurrency and retries, and idempotent reprocessing. Clean up temporary assets according to a reviewed policy. Measure the complete path with long audio and video fixtures, including damaged input and interrupted work. Restrict access to originals and derived audio, since both can contain private speech.

## 8. FFprobe and FFmpeg Examples

**FFprobe** inspects container and stream metadata, packets, or decoded frames. Metadata is useful for routing but can be absent or inaccurate. A successful probe does not establish that a long file decodes end to end. **FFmpeg** can demux, decode, explicitly select streams, filter and resample, encode, or remux. Prefer explicit stream mapping so multi-track inputs are handled deliberately. The examples below operate on local authorized fixtures and use distinct output names. They are illustrative and were not executed in this workspace. [FFprobe options and JSON output](https://ffmpeg.org/ffprobe.html), [FFmpeg stream selection and options](https://ffmpeg.org/ffmpeg.html).

```bash
# Inspect all streams, including time bases, starts, codecs, and layouts.
ffprobe -v error -show_format -show_streams -of json input.mp4

# Inspect packet timestamps for the first audio stream in a bounded interval.
ffprobe -v error -select_streams a:0 -read_intervals "%+5" -show_packets -of json input.mp4

# Create a WAV derivative using the candidate processing format.
ffmpeg -nostdin -n -i input.mp4 -map 0:a:0 -vn -ac 1 -ar 16000 -c:a pcm_s16le speech.wav

# Produce headerless PCM only when the receiver already knows its format.
ffmpeg -nostdin -n -i input.mp4 -map 0:a:0 -vn -ac 1 -ar 16000 -c:a pcm_s16le -f s16le speech.pcm
```

`0:a:0` selects the first audio stream from the first input. It does not select a particular channel or identify a participant. If the input has no such stream, route that error explicitly. For separate tracks, inspect and map each selected stream deliberately. A new WAV or raw stream alone does not preserve the playback offset of each original interval. Retain the mapping alongside job data before using derived timestamps as citations. Probe intervals can involve seeking and need not begin at an exact requested position. [FFprobe interval options](https://ffmpeg.org/ffprobe.html), [FFmpeg stream specifiers](https://ffmpeg.org/ffmpeg.html).

## 9. Traceability and Research Decisions

| Topic | Relevant requirement IDs | Evidence to collect |
| --- | --- | --- |
| Five capture paths and common ingestion | `FR-CAP-001` to `FR-CAP-007`, `NFR-REL-001`, `NFR-INT-001` | Format and lifecycle matrix, captured-versus-missing audio accounting, provider validation distinct from mocked tests |
| Media preparation, original integrity, and long jobs | `FR-MED-001` to `FR-MED-004`, `NFR-PERF-004`, `NFR-DUR-001`, `NFR-COST-002` | Original checksums, peak memory and scratch space, per-request bounds, retries |
| Speech streaming and speaker processing | `FR-STT-001` to `FR-STT-003`, `FR-SPK-001` to `FR-SPK-003`, `NFR-AIQ-002`, `NFR-AIQ-003` | Partial latency, speech and diarization scores, unknown-speaker rejection, per-track versus mixed results |
| Alignment, review, and evidence | `FR-TRN-001`, `FR-TRN-003`, `FR-INT-002`, `NFR-AIQ-004` | Reference seek points, overlap and discontinuity tests, source-linked evidence |
| Privacy and consent | `FR-ACL-001`, `FR-CAP-006`, `NFR-PRIV-001`, `NFR-PRIV-003`, `NFR-PRIV-004` | Approved recording rules, access checks, authorized external processing and retention rules |

[Functional requirements](../requirements/03-functional-requirements.md), [Non-functional requirements](../requirements/04-non-functional-requirements.md), [User flows and edge cases](../requirements/05-user-flows-and-edge-cases.md), [MVP scope and decision register](../requirements/06-mvp-and-stretch-goals.md).

Open decisions include model-specific accepted formats and rate choices, browser and provider formats, availability of participant tracks, mix and gain policies, overlap and chunk length, live buffering and reconnect behavior, cross-track clock alignment, and resource limits. Consent, retention, external AI processing rules, and the approved evaluation tolerances still require review. Validate these choices on a consented or synthetic corpus before finalizing the audio pipeline. No benchmark result is claimed here.

## 10. Technical Defense Questions

| Question | Concise answer |
| --- | --- |
| What changes when audio is digitized? | Sampling discretizes time, and quantization maps amplitudes to finite codes. PCM stores the resulting values. |
| Why filter a 48 kHz signal before converting to 16 kHz? | Energy above the new usable band can fold below 8 kHz without anti-alias filtering. |
| How many codes does signed 16-bit PCM have? | 65,536, with values from −32,768 through +32,767. |
| What does byte order change? | It changes how the bytes of a multi-byte sample value are arranged. Both ends must interpret the same order. |
| Is stereo equivalent to two participant tracks? | Stereo has two channels within a stream. Participant tracks are independently scoped streams that may each contain multiple channels. |
| What is the difference between Opus and WebM? | Opus encodes audio. WebM can carry encoded audio, video, and timing metadata. |
| Does transcoding lossy audio to lossless restore detail? | It preserves the decoded approximation. Previously discarded information is unavailable. |
| How large is three hours of the candidate PCM? | 345.6 MB of payload, approximately 329.59 MiB. |
| Why distinguish a streaming frame from a processing chunk? | Transport uses small units for timely delivery. Batch chunks bound model work and include context across multiple transport units. |
| What is lost when tracks are mixed to mono? | Independent source cues and spatial information can be lost. Overlapping voices may mask one another or partially cancel. |
| Can normalization fix clipping? | It can reduce or raise levels, but cannot restore the signal shape lost during clipping. |
| How do local model timestamps become playback timestamps? | Map the derivative’s chunk origin to the source timeline, then convert each local timestamp through that mapping. Handle discontinuities and overlap explicitly. |
| What if the browser never captured part of a meeting? | Preserve available material, show the gap, and avoid producing transcript or evidence for nonexistent audio. |
| What can FFprobe verify? | It can report detected stream and timing information. A complete decode or targeted validation is needed to test readability and alignment. |
| Why keep both originals and derivatives? | Originals preserve submitted quality, timestamps, and tracks for playback and reprocessing. Derivatives serve specific compatibility and inference needs. |
| Is 16 kHz mono PCM universal across the pipeline? | It is a candidate for models that accept it. Retain original data and evaluate formats independently for each model and capture path. |
