# WebSocket Streaming and Recording Recovery

> **Scope update (2026-11-27).** Scope was refocused ([ADR-0007](../adr/0007-phase-a-scope-refocus.md)). Live browser recording over WebSocket remains P0. The standalone voice assistant WebSocket path is deferred (DEC-016), and native LiveKit meetings move to Phase B. Findings below are kept as research history.

Technical Research Task 04 · Protocol and recovery candidates

Official sources were accessed on **2026-11-26**. This document distinguishes transport behavior specified by standards from proposed application behavior. Example messages and limits illustrate design choices. No browser, deployment, or provider tests were executed.

Section 7 of the original assignment references WebSocket, MediaRecorder, FastAPI, and deployment resources. Section 8 requires the architecture pack, containerized deployment, automated tests without paid AI calls, evaluation evidence, and a demo covering live capture and cross-meeting voice Q&A. Section 9 lists optional coaching, playback enhancement, calendar or webhook simulation, and mixed-language support. This proposal preserves the mandatory live WebSocket recording, recovery, and standalone voice paths. The diagrams support research and do not replace the required architecture pack. [Original assignment](../requirements/original-task.md), [MVP and stretch goals](../requirements/06-mvp-and-stretch-goals.md).

## 1. Real-Time Communication Fundamentals

| Transport | Documented behavior | OnMeeting use |
| --- | --- | --- |
| HTTP request-response | A client initiates a request and receives a response. The body can stream, and the connection may be reused. The request/response model remains client-initiated. | Candidate for session creation, status lookup, uploads, and control requests. Use separate upload and job lifecycles for long files. |
| Server-Sent Events (SSE) | A persistent HTTP response sends UTF-8 events from server to client. EventSource can reconnect and send the last event ID when available. Replay depends on server behavior. | Useful for one-way status notifications. Browser audio uplink requires a separate mechanism. |
| WebSocket | Long-lived full-duplex message transport carrying text and binary data. The conventional RFC 6455 handshake starts with HTTP/1.1 Upgrade and returns 101 if accepted. | Mandatory browser recording with incremental transcription and standalone voice. Binary audio and response events can share a connection. Durable delivery and playback cancellation need application semantics. |
| WebRTC | Real-time media and data between negotiated endpoints. Media uses RTP-based transport, encryption, and media-specific feedback and adaptation. Establishment can involve ICE and a TURN relay. | LiveKit provides the native meeting transport. Preserve meeting media and egress as separate concerns. The standalone assistant remains usable over WebSocket without joining a room. |

[HTTP Semantics](https://www.rfc-editor.org/rfc/rfc9110.html), [WHATWG server-sent events](https://html.spec.whatwg.org/multipage/server-sent-events.html), [RFC 6455](https://www.rfc-editor.org/rfc/rfc6455.html), [W3C WebRTC](https://www.w3.org/TR/webrtc/), [LiveKit documentation](https://docs.livekit.io/).

For the HTTP/1.1 handshake, the browser sends Upgrade headers, a WebSocket key, version and Origin, and any requested subprotocols. The server accepts only after validation, replies with the calculated accept value, and can select a supported subprotocol. This handshake establishes the transport. The accept value is not proof of the user's identity. During the open state, either peer can send messages. An orderly shutdown uses Close control frames. A broken network, process termination, or idle proxy can end a connection without that exchange. Protocol Ping/Pong can detect liveness. Browser JavaScript's WebSocket interface does not expose these control frames, so application-level heartbeat messages can additionally test application responsiveness. Idle detection is eventually consistent with timeouts and polling. [RFC 6455 sections 4–7](https://www.rfc-editor.org/rfc/rfc6455.html), [WHATWG WebSockets](https://websockets.spec.whatwg.org/).

TCP provides ordered reliable bytes **within one surviving connection**. Loss can delay later bytes while earlier data is retransmitted. RFC 6455 frames may fragment one WebSocket message, and TCP segments need not match either boundary. Text messages use UTF-8 and are convenient for control. Binary messages carry media without base64 expansion. Receiving an application message is different from durably committing it. After reconnect, the client may not know which messages crossed the previous durability boundary. Sequence identifiers, durable acknowledgements, and idempotent replay are proposed application behavior. [RFC 9293](https://www.rfc-editor.org/rfc/rfc9293.html), [RFC 6455 section 5](https://www.rfc-editor.org/rfc/rfc6455.html#section-5).

## 2. Browser Audio Capture

| API or representation | Role and format | Trade-offs and compatibility checks |
| --- | --- | --- |
| MediaDevices.getUserMedia | Requests permission and obtains a microphone MediaStreamTrack. Capture constraints can request device and audio settings. | Check secure context, permission, device availability and actual settings. Browser and device processing can alter the signal, so a requested rate or constraint is not a proof of delivered quality. |
| MediaRecorder | Encodes a MediaStream into recorder Blob output, with selected or browser-negotiated MIME type and codecs. | Encoded audio can reduce storage and uplink. Browser-specific MIME support, encoder delay and blob behavior need testing. Use isTypeSupported and inspect actual output. Resource use depends on codec and device. |
| Web Audio API and AudioContext | Route audio through a processing graph with a context sample rate and audio clock. | May resample device input to the graph rate. Context suspension and permission or user-gesture requirements need testing. Inspect actual rate and channel layout. |
| AudioWorklet | Runs custom audio processing in the rendering context and can forward sample blocks for batching. | Greater control over low-latency PCM and sample counts, with more implementation work. Keep rendering callbacks bounded, avoid network I/O there, and measure copying and transfer costs. Inspect delivered block length. |
| PCM conversion | Convert graph float samples to a negotiated format, such as signed 16-bit little-endian. | Defines sample count and framing precisely. Resample with anti-alias filtering where needed, apply informed downmixing, clamp out-of-range values and quantize. Uncompressed audio raises bandwidth. Neither 16 kHz nor mono is universal. |

[W3C Media Capture and Streams](https://www.w3.org/TR/mediacapture-streams/), [W3C MediaStream Recording](https://www.w3.org/TR/mediastream-recording/), [W3C Web Audio](https://www.w3.org/TR/webaudio/), [Audio fundamentals](01-audio-fundamentals.md).

MediaRecorder `timeslice` requests delivery intervals. Event scheduling, browser behavior and resource contention can delay events or produce oversized blobs. Count samples in the PCM branch or parse actual media timestamps in the encoded branch. Avoid reconstructing duration as blob count multiplied by timeslice. The recording specification allows individual blobs from one recording to be unplayable alone. Its guarantee concerns the combination of blobs from a completed recording. That rule does not establish arbitrary concatenation across different recorder instances or incomplete epochs. [MDN dataavailable timing notes](https://developer.mozilla.org/en-US/docs/Web/API/MediaRecorder/dataavailable_event), [W3C MediaStream Recording](https://www.w3.org/TR/mediastream-recording/).

**Candidate capture paths.** Evaluate MediaRecorder for retained encoded media and a parallel AudioWorklet derivative for low-latency model audio when the provider cannot consume the browser's encoded stream. Derive both from the authorized capture source, measure clock alignment, and avoid storing redundant speech copies beyond policy. If one encoded path can support both durability and the selected STT stream, compare the simpler route. PCM-only capture is a useful controlled prototype but changes bandwidth and storage needs. Verify background tab, device switch, reload, and termination behavior for each supported browser. Native rooms and other capture methods still feed shared ingestion, with their own capture and media formats.

## 3. Candidate Recording Protocol and States

| Unit | Meaning |
| --- | --- |
| WebSocket message | Application-visible text or binary payload. May be fragmented over several RFC 6455 frames. |
| Transport frame | RFC 6455 framing unit. Control frames can be interleaved with fragments. Underlying TCP segmentation is independent. |
| Media chunk | Application-defined unit with sequence, stream, epoch and timing metadata. Could carry packed PCM or one encoded fragment with container dependencies. |
| Model processing segment | Bounded model input with its own context window and overlap. Can combine or split multiple uploaded chunks after timeline mapping. |

Candidates for session setup include an authenticated HTTP creation request followed by an authenticated WebSocket attach, or authorized creation on the socket. Server-side admission binds the recording to the current workspace and writer permission and verifies consent. Negotiate a versioned encoding and stream identity. Assign recording epochs to each continuous capture context and maintain a distinct writer generation for connection ownership. A reconnect that resumes the same capture source can continue the same epoch. A page reload that creates a new recorder or clock starts a new epoch under the same recording session. An old queued chunk can still be replayed using its original epoch and a current authorized writer.

The binary envelope should associate metadata and payload unambiguously. An illustrative envelope holds recording, stream and epoch IDs, generation, sequence, negotiated format reference, source offset and duration where available, payload length, and optional integrity digest. Prefer one framed message with a defined header or other explicitly correlated design. Server-side verification uses actual byte counts and derived integrity checks. A JSON message followed by arbitrary binary data must not create ambiguous pairing. Keep all fields and serialization open for architecture review.

```json
{"type":"recording.attached","recording":"rec-a","stream":"mic","epoch":"e2","writerGeneration":4,"format":"pcm-s16le-16000-mono"}
{"type":"audio.chunk.metadata.example","recording":"rec-a","stream":"mic","epoch":"e2","writerGeneration":4,"seq":25,"sampleOffset":8000,"sampleCount":320,"payloadBytes":640}
{"type":"audio.durable","recording":"rec-a","stream":"mic","epoch":"e2","durableThrough":24,"durableRanges":[[26,27]],"missingRanges":[[25,25]]}
{"type":"transcript.partial","recording":"rec-a","span":"s7","revision":2,"text":"review the"}
{"type":"transcript.final","recording":"rec-a","span":"s7","revision":3,"text":"Review the recording."}
{"type":"recording.status","recording":"rec-a","state":"recovering"}
{"type":"recording.resume","recording":"rec-a","priorEpoch":"e2"}
{"type":"recording.stop","recording":"rec-a","operation":"stop-a","stream":"mic","epoch":"e2","lastSeq":40}
{"type":"recording.error","recording":"rec-a","code":"chunk_conflict","epoch":"e2","seq":25}
```

The JSON block shows separate illustrative events and a metadata rendering of a binary chunk. It does not prescribe a wire schema. Sequence numbers are scoped to recording, stream, and epoch. For PCM, sample offset counts per-channel sample frames. For encoded media, carry available timestamp and time-base information, preserve initialization context, and validate against decoded or container timing. Provider transcripts should carry finality, span identity, revision and time mapping as available. A partial-revision event can be ephemeral. Durable audio and authoritative transcript versions are separate outcomes.

| Conceptual session state | Meaning and possible next state |
| --- | --- |
| Created | Authorized session exists. Attach and negotiate the permitted stream. |
| Recording | Accept validated chunks under the active writer generation. A disconnect may transition delivery to recovery while local capture continues. |
| Recovering | Reauthorize, reconcile durable ranges, replay permitted pending chunks and map any restart to an epoch. Resume recording, stop, or surface a failure. |
| Finalizing | Seal declared stream endpoints, reconcile missing ranges and confirmed gaps, and assemble the media with an idempotent finalization operation. Repeat calls return the same outcome or the current status. |
| Finalized | Stable original media or an authorized recovered recording with explicit gaps is available. Downstream processing can proceed independently. |
| Failed or stopped by policy | Preserve already accepted evidence subject to authorization and retention. Expose the outcome and possible authorized recovery. |

```mermaid
sequenceDiagram
    participant B as Browser
    participant G as WebSocket gateway
    participant D as Durable media and manifest
    participant W as Speech worker
    B->>G: Attach using current recording authorization
    G-->>B: Writer generation, epoch, and durable ranges
    B->>B: Stage captured audio in bounded local spool
    B->>G: Send binary chunk with stream and sequence
    G->>D: Commit payload and recoverable manifest reference
    D-->>G: Commit confirmed
    G-->>B: Durable acknowledgement
    G->>W: Schedule speech processing independently
    W-->>B: Partial and finalized transcript events via gateway
    Note over B,G: Network interruption may lose an acknowledgement
    B->>G: Reauthorize and resume
    G-->>B: Current durable ranges and active writer generation
    B->>G: Replay unresolved chunks using original epoch identifiers
    B->>G: Stop with declared stream endpoints
    G->>D: Reconcile and finalize idempotently
    G-->>B: Finalized status or explicit pending gaps
```

## 4. Recovery, Durability, and Idempotency

Use **at-least-once transmission attempts for retained audio**, with idempotent acceptance at the receiver. Retain a local chunk until a server acknowledgement covers it or an authorized discard policy applies. The candidate chunk identity is recording plus stream plus epoch plus sequence. Same identity and same verified content can return the existing acknowledgement. Same identity and different content is a conflict. Preserve the committed data, flag the conflict and investigate the source instead of overwriting. A cumulative acknowledgement can cover only a contiguous committed prefix. Selective ranges can identify out-of-order committed chunks and expose holes. Duplicate and delayed acknowledgements must not regress local state or refer to a different scope.

**Candidate durable boundary.** Confirm media bytes are stored according to the selected recoverability contract and that durable metadata can locate and verify the committed object. A gateway receive, a memory queue enqueue, and a provider STT acknowledgement do not meet the boundary. If metadata and media live in a database and object store, their writes do not share a transaction by default. One candidate writes immutable media first, then commits a reference and integrity data under the active writer generation. The system acknowledges only after both succeed. A crash before the metadata commit can leave an orphan object. A restart reconciler checks incomplete writes and dangling references, safely claims verified committed content or discards unreferenced data under policy, and reports missing or corrupt media. Restart discovery should not infer durability from an unverified object key. Gateways and workers recheck scope before replay, scheduling, finalization or cleanup. Idempotency applies separately to chunk acceptance, media finalization, and derivative processing. [ASGI lifecycle](https://asgi.readthedocs.io/en/latest/specs/www.html), [OnMeeting audio and source offsets](01-audio-fundamentals.md).

| Scenario | Candidate behavior |
| --- | --- |
| Network loss while page is active | Continue local capture while consent and buffer limits permit. Persist pending chunks and replay after reauthorization, using original identities. Report any interval not captured or lost from the spool. |
| Reload | Restore pending manifests and chunks that were persisted successfully. Get a new writer generation and, if capture restarts, a new epoch. Recheck device and recording permissions. |
| Browser termination or OS suspension | Recover durable server chunks and committed local chunks only. Unflushed encoded data, pending browser transactions, and uncaptured intervals can be lost. Never imply seamless capture after termination. |
| Server or worker restart | Rebuild committed ranges from durable state, reconcile partial work and retry idempotently. Independent speech work can resume while original media stays preserved. |
| Lost or repeated acknowledgement | Ask the server for durable state, replay as needed, and apply acknowledgements idempotently without retiring any unacknowledged data. |
| Missing sequence | Request an available chunk again. If it cannot be recovered, record an explicit known gap and its reason. Keep absent content out of evidence. |
| Conflicting duplicate | Reject conflicting bytes, retain both the committed status and a diagnostic without raw media, and avoid finalizing unexplained discontinuities as complete. |
| Interrupted finalization | Reload the finalized or pending outcome by stable operation identity. Reconcile stream endpoints and prevent duplicate original assets or downstream jobs. |

**Encoded epochs.** Retain each recorder instance's format, initialization data, available fragments, local clock and source mapping. Preserve each recoverable original epoch before any remuxing. An incomplete epoch may be undecodable. Test its recoverability without fabricating content. Do not concatenate independently encoded WAV, MP4 or WebM recordings as bytes. Depending on codec, container and continuity, create an authorized playback derivative through validated demux, remux or decode and re-encode. Preserve gaps and map derivative offsets to original intervals. Wall-clock timestamps may assist recovery across reload, but can jump and need cross-checking. [W3C MediaStream Recording](https://www.w3.org/TR/mediastream-recording/), [Audio fundamentals](01-audio-fundamentals.md).

### Temporary browser storage

| Option | Candidate role | Limits |
| --- | --- | --- |
| IndexedDB | Store sequence metadata and Blob or binary payloads in transactions. Query the recording's pending set after reload. | Transaction completion is the browser boundary for the selected durability mode, with device and browser caveats. Quota, clearing, private mode, eviction and last pending writes can limit recovery. |
| Origin Private File System (OPFS) | Store binary spool files efficiently, with a small separately tracked manifest. Consider worker-based access where supported. | Browser and origin quota still apply. OPFS and IndexedDB do not share a transaction. Reconcile incomplete file writes and orphan references. |
| Memory | Small hot buffer and pre-roll with bounded memory. | Lost on reload or browser/process termination. Insufficient as the sole reload-recovery mechanism. |

Use storage estimates as hints, handle quota errors, and evaluate whether persistent storage can be granted on supported platforms. Persistence does not protect against user clearing, profile deletion, browser policy, or device loss. Expire buffered audio per policy. Remove acknowledged data only when safe. Bind local metadata to the user and workspace, prevent reuse after account changes, and ensure the server independently authorizes replay. Same-origin storage is not protection against same-origin script compromise, so minimize retained audio and review script and credential access. [IndexedDB specification](https://www.w3.org/TR/IndexedDB/), [MDN storage quotas and eviction](https://developer.mozilla.org/en-US/docs/Web/API/Storage_API/Storage_quotas_and_eviction_criteria), [MDN OPFS](https://developer.mozilla.org/en-US/docs/Web/API/File_System_API/Origin_private_file_system).

## 5. Backpressure and Resource Control

A backlog grows whenever the producer's rate exceeds the rate of the next consumer. Capture, socket send, durable storage, provider ingestion, and playback are separate stages. Browser `WebSocket.bufferedAmount` counts bytes queued by `send()` that have not been transmitted. It says nothing about server receipt or durable commit, and it does not provide an inbound backpressure mechanism. Use both local queue bytes and outstanding durable acknowledgements to control upload. Server-side queues need independent byte, message, duration, and concurrency bounds.

- Consider high and low watermarks to pause socket submission and resume with hysteresis. Hold only bounded in-flight audio per authorized writer. Durable acknowledgement latency affects the throughput achievable by that window.
- Preserve captured audio in an allowed local spool when sending slows. If spool capacity is exhausted, expose degraded status and pause or stop capture with explicit gap reporting. Do not let a slow STT provider cause loss in the recording branch. Defer speech processing or reduce provisional updates where permitted.
- On the server, separate high-priority control and revocation handling from heavy processing. Bound per-connection and global queues, reject over-limit payloads, and use timeouts for storage, provider I/O, idle connections, and finalization. Keep client playback queues bounded and discard stale responses.
- Use transport Ping/Pong and, where useful, an application heartbeat. Configure idle and proxy timeout behavior coherently. Reconnect with bounded exponential backoff and jitter, reset only after a healthy connection, and renew credentials as needed. A heartbeat confirms liveness, not chunk durability. Clean up connection-local state, queues and provider sessions on disconnect without deleting the durable recording.

[MDN bufferedAmount](https://developer.mozilla.org/en-US/docs/Web/API/WebSocket/bufferedAmount), [WHATWG WebSockets](https://websockets.spec.whatwg.org/), [Uvicorn settings](https://uvicorn.dev/settings/), [Nginx WebSocket proxying](https://nginx.org/en/docs/http/websocket.html).

### Checked payload examples

Assume signed 16-bit little-endian mono PCM with no protocol, TLS, indexing, or container overhead. Use decimal kbit/s and MB.

| Example | Calculation | Result |
| --- | --- | --- |
| 16 kHz PCM uplink | 16,000 × 16 bits | 256 kbit/s or 32,000 B/s |
| 24 kHz PCM uplink | 24,000 × 16 bits | 384 kbit/s or 48,000 B/s |
| 20 ms at 16 kHz | 16,000 × 0.020 × 2 B | 320 sample frames and 640 B |
| 100 ms at 24 kHz | 24,000 × 0.100 × 2 B | 2,400 sample frames and 4,800 B |
| 30 s offline at 16 kHz | 32,000 × 30 | 960,000 B or 0.96 MB |
| Five minutes offline at 24 kHz | 48,000 × 300 | 14,400,000 B or 14.4 MB |
| Illustrative 8-chunk in-flight window, 100 ms at 24 kHz | 8 × 4,800 | 38,400 B and 0.8 s of media |
| Illustrative slow link at 16 kHz, with 160 kbit/s net payload throughput | 32,000 − 160,000 ÷ 8 | 12,000 B/s backlog, or 360,000 B in 30 s |

With an additional 30-second backlog of 960,000 B and a recovered link providing 48,000 B/s of net payload capacity against a continuing 32,000 B/s producer, the net drain is 16,000 B/s and ideal catch-up takes 60 s. Real overhead, durable acknowledgement delays and competing traffic make this an optimistic bound. None of the rates, windows or buffers above are approved limits.

## 6. FastAPI and Deployment Candidates

FastAPI exposes WebSocket endpoints through Starlette and ASGI. An asynchronous handler can accept or reject the connection, await incoming text or bytes, and send responses while I/O yields. ASGI models connection, receive, send, close and disconnect events. FastAPI demonstrates handling `WebSocketDisconnect`; a send can also fail when actual connection loss races with the disconnect event. Cleanup should be idempotent. Keep one clearly owned receive loop and serialize outbound messages or route them through a bounded sender. Do not maintain proof of recording ownership or durable receipts solely in connection objects. [FastAPI WebSockets](https://fastapi.tiangolo.com/advanced/websockets/), [Starlette WebSockets](https://starlette.dev/websockets/), [ASGI HTTP and WebSocket specification](https://asgi.readthedocs.io/en/latest/specs/www.html).

| Concern | Proposed separation |
| --- | --- |
| Gateway event loop | Authenticate and validate messages, coordinate bounded staging, track connection-level state, and await nonblocking I/O. Move synchronous calls off the loop. |
| Background workers | Run potentially long encoders, long-audio transcription, alignment and AI jobs with explicit concurrency and retry bounds. Durable job orchestration needs a recoverable queue or equivalent mechanism. A background task attached to a process alone does not survive its exit. |
| Multiple server processes | Each process has independent memory and its own live sockets. A reconnect may land on any process. Store authoritative recording progress, ownership and evidence outside process memory. Sticky routing is an optimization at most. |
| Shared coordination | Redis is a candidate for transient notifications, rate counters and coordination. Recover durable ranges and job state from durable authorities. Do not rely on lossy notification delivery for commits or revocations. Revalidate claims at the write boundary. |
| Reverse proxy | Forward WebSocket Upgrade and Connection headers on the HTTP/1.1 upstream path as documented by Nginx. Align idle timeouts, heartbeat behavior, limits, forwarded trust, and TLS termination with the chosen deployment. |
| Scaling | More gateways increase connection capacity only while CPU, memory, storage, network and provider quotas allow. Slow consumers and pending buffered bytes amplify memory needs. Uvicorn WebSocket options and Ping/Pong behavior can depend on its selected protocol implementation. |

[FastAPI server workers](https://fastapi.tiangolo.com/deployment/server-workers/), [Uvicorn deployment](https://uvicorn.dev/deployment/), [Uvicorn settings](https://uvicorn.dev/settings/), [Nginx WebSocket proxying](https://nginx.org/en/docs/http/websocket.html). Worker, broker, storage and deployment choices remain provisional.

## 7. Standalone Voice Assistant and LiveKit Agents

Keep conversational input and meeting capture as distinct data flows with separate retention. The P0 standalone assistant opens an authorized WebSocket without joining a room. Stream compatible microphone audio, apply VAD and conversational turn detection, emit partial STT and commit a final user turn. Resolve role, resource and current access before retrieval or guarded tools. Answer from authorized meeting and document evidence, or current tasks when the extension is enabled. Deliver cited text and incremental TTS with a response ID. Buffer enough for smooth playback without allowing unbounded latency. Consent or authorization to converse does not authorize recording a meeting.

On barge-in, stop local playback and clear its old response queue promptly. Signal cancellation to the gateway and active synthesis or generation providers where supported. Tag every output with session and response identity and reject delayed audio for superseded responses at both ends. If cancellation cannot interrupt a remote operation, prevent further publication and measure wasted work. After reconnect, reauthenticate and revalidate access. Restore authorized conversation state where permitted, start a new output generation, and do not replay stale TTS. Offer text with citations when microphone, speech provider or audio delivery fails. Text alone does not meet mandatory voice acceptance.

```mermaid
flowchart TD
    Mic["Authorized standalone microphone over WebSocket"] --> Turn["VAD and conversational turn detection"]
    Turn --> STT["Partial then final user transcript"]
    STT --> Policy{"Current user and delivery scope authorized?"}
    Policy -->|No| Stop["Deny disclosure or provide safe status"]
    Policy -->|Yes| Tools["Scoped evidence retrieval and current task tools if enabled"]
    Tools --> Answer["Cited answer and identified TTS response"]
    Answer --> Playback["Client buffers and plays current response only"]
    Playback -->|Barge-in| Interrupt["Stop playback, cancel upstream, and discard stale output"]
    Interrupt --> Turn
    Playback -->|Disconnect| Recover["Reauthorize session, reject old audio, and allow text fallback"]
```

LiveKit Agents is a candidate for reusable STT, turn detection, TTS, interruption and native-room participation. It does not replace the mandatory standalone WebSocket path. Test its chosen plugin behavior, cancellation, and separation of egress from conversation independently. For native shared speech, establish the intended audience, authorize the intersection of requester and listener access **before retrieval and provider disclosure**, and recheck before and during output. When listeners change or are unknown, stop or withhold affected speech. No speaker label confers access. Sensitive external actions require human approval. [LiveKit AgentSession](https://docs.livekit.io/agents/logic/sessions/), [LiveKit turns and interruption](https://docs.livekit.io/agents/logic/turns/), [STT, TTS and VAD](02-stt-tts-vad.md), [Speaker diarization](03-speaker-diarization.md).

## 8. Security and Privacy Boundaries

| Boundary | Candidate control |
| --- | --- |
| Transport and handshake | Use WSS and trusted TLS termination. Validate Origin against an explicit browser allowlist. Ordinary HTTP CORS configuration does not authorize WebSocket upgrades, and non-browser clients can supply Origin values. Authenticate independently. |
| Browser credentials | Browser WebSocket constructors cannot set arbitrary headers. Evaluate secure cookie sessions with explicit Origin checks or short-lived scoped attach tickets. Avoid credentials in logged URLs. Keep service credentials exclusively in approved backend paths. |
| Workspace and uploads | At creation, attach, resume, chunk acceptance and finalization, authorize the actor and recording and verify that destination workspace and stream belong together. Do not trust client-supplied identifiers, consent assertions or storage paths. |
| Expiry, revocation and writers | Revalidate session and resource permissions on protected operations and close or restrict stale connections. Assign a server-controlled writer generation and fence stale writers at the durable metadata boundary. A new connection does not automatically terminate every old path. A stale writer must fail even if its socket remains open. |
| Message and workload limits | Validate event type, version, fields, binary lengths, timing ranges and cumulative limits. Reject unexpected format changes, overlarge messages, conflicting chunks and unauthorized upload attempts. Bound per-user and per-recording rates, connection count, buffers and decompression or decoding work. |
| Audio and logs | Protect local pending chunks and server spool data, expire or delete them under policy, and avoid audio, private transcripts or credentials in operational logs. Reauthorize replay after account changes. Review which providers may receive audio and how they retain it. |
| Shared output | Prevent unauthorized input disclosure and recheck listener permissions before and during native shared playback. Cancel stale responses on audience change. Keep private tasks and recordings outside shared results. |

[RFC 6455 Origin and security considerations](https://www.rfc-editor.org/rfc/rfc6455.html), [WHATWG browser WebSockets](https://websockets.spec.whatwg.org/), [User roles and authorization model](../requirements/02-user-roles.md).

## 9. Evaluation and Failure Testing

Freeze browser versions, hardware, proxy settings, format, frame and chunk sizes, storage mode, consented or synthetic fixtures, network conditions, concurrency, clock boundaries and failure schedule. Collect monotonic timestamps at capture and playback. Correlate client and server events through IDs and avoid subtracting unrelated machine clocks. Report p50 and p95 over successful samples, missing events, failures and trial counts separately. Treat Task 04 thresholds as proposals.

| Scenario | Proposed measurement or invariant |
| --- | --- |
| Partial transcript, QT-02 | Phrase end entering capture to first visible matching partial. Proposed p95 ≤ 2 s. Count absent or incorrect partials and record transport and provider portions where available. |
| Voice turn, QT-03 | End of spoken question to first audible response including endpointing, RAG, synthesis and playback. Proposed p95 ≤ 3 s. |
| Barge-in, QT-04 | Interrupt onset to last audible sample from the old response. Proposed p95 ≤ 500 ms. Inject late TTS after cancellation and check stale output exclusion. |
| Delivery and acknowledgements | Count captured, locally retained, sent, committed and missing bytes and sequences. Drop and duplicate acknowledgements, replay chunks, inject conflicts and deliver holes. Compare durable ranges and inspect the final received content. |
| Reconnect, reload, termination | Cut network while capture runs, reload, and terminate before and after local persistence. Verify available chunks, distinct restart epochs, gaps, and resumed authorization. |
| Integrity and multi-hour processing, QT-05 and QT-06 | Compare chunk and epoch checksums, duration and audio anchors with fixtures. Use the proposed ≥ 3-hour fixture and report memory, scratch use, alignment and duplicate downstream outputs. Proposed p95 absolute alignment error is ≤ 1 s. |
| Server or worker crash | Crash before object write, after object but before metadata, after commit before acknowledgement, and during finalize and STT processing. Verify durable recovery and single effective finalization. |
| Bandwidth, slow providers, and quota | Throttle bandwidth below production rate. Delay or fail STT and TTS. Exhaust browser quota and server queues. Observe bounded buffers, degradation feedback, and whether any discontinuity is disclosed. |
| Permissions and concurrent connections | Revoke permission mid-recording and mid-answer, reconnect another tab, and race stale and current writes. Verify fenced acceptance and no newer shared audio delivered to invalid audiences. |

Automated tests use deterministic fake capture data, provider mocks, storage fault injection and replay fixtures without paid calls. Browser acceptance separately checks real permissions, MIME output, background behavior, storage eviction and reload or termination across supported browsers. Validate actual provider codecs, latency, failure and cancellation semantics in an authorized environment under agreed data and budget rules. No observed results are claimed. [Non-functional requirements and target matrix](../requirements/04-non-functional-requirements.md).

## 10. Traceability and Open Decisions

| Area | Existing references |
| --- | --- |
| Capture, formats and recovery | `FR-CAP-001`, `FR-CAP-003`, `FR-CAP-005`, `FR-CAP-006`, `FR-CAP-007`, `FR-MED-002`, `FR-MED-004`, `NFR-REL-001`, `NFR-DUR-001`, `NFR-DUR-002`, `NFR-CONS-001`, `UF-004`, `UF-006`, `UF-007`, `UF-009` |
| Live speech and assistant | `FR-STT-001`, `FR-STT-003`, `FR-AST-001`, `FR-AST-002`, `FR-AST-004`, `FR-REP-001`, `FR-REP-003`, `NFR-PERF-002`, `NFR-AIQ-009`, `NFR-PRIV-005`, `UF-017`, `UF-018` |
| Protection and acceptance | `FR-ACL-001`, `FR-ACL-005`, `NFR-SEC-001`, `NFR-SEC-003`, `NFR-SCALE-002`, `NFR-TEST-001`, `NFR-TEST-002`, `UF-020` |

| Decision | Validation before selection |
| --- | --- |
| DEC-004 | Compare attach credential and writer-ownership models. Test cross-origin requests, role expiry, account switch and stale writer races. |
| DEC-005 | Approve consent, replay, retention and deletion rules for local audio and provider copies. Test shared voice disclosure boundaries. |
| DEC-006 | Test MediaRecorder, AudioWorklet, encoded epoch recovery and IndexedDB or OPFS in supported browser and device combinations. Verify LiveKit and extension capture separately. |
| DEC-009 | Decide interruption conditions, output fencing, reconnect context, and shared audience identity and revalidation. |
| DEC-011 | Benchmark gateway and worker capacities, exact durability boundary, storage reconciliation, chunk and acknowledgement windows, queue bounds, timeout and retry policy. |
| DEC-013 | Agree on real browser, deployment and provider acceptance setup, authorized fixtures and test credentials. |

[Functional requirements](../requirements/03-functional-requirements.md), [User flows](../requirements/05-user-flows-and-edge-cases.md), [Decision register](../requirements/06-mvp-and-stretch-goals.md).

## 11. Technical Defense Questions

| Question | Concise answer |
| --- | --- |
| Why use WebSocket for standalone voice? | It supports continuous binary audio uplink and assistant events over the mandatory bidirectional path without requiring a room. |
| Why use LiveKit and WebRTC for native meetings? | WebRTC addresses interactive media delivery and LiveKit provides room and track infrastructure. |
| Is SSE bidirectional? | EventSource delivers server events over a response. Audio uplink needs a separate channel. |
| What does the WebSocket handshake authenticate? | It establishes the protocol upgrade. Application authentication remains separate. |
| Are WebSocket frames and application chunks equivalent? | A message can be fragmented over frames, and media chunks are an application-defined unit. |
| Does TCP prove server persistence? | It orders delivered bytes on a connection. Durable application state requires a separate acknowledgement. |
| Why not use timeslice as the audio clock? | Dispatch intervals can drift. Use sample counts or decoded source timestamps. |
| Can captured blobs always be played independently? | Some depend on headers and earlier fragments from their recording context. |
| Why start an epoch after reload? | A fresh encoder or clock changes the interpretation of media offsets and container initialization. |
| What happens if an acknowledgement is lost? | Reconcile durable ranges and replay unresolved chunks under their original identities. |
| How is a conflicting duplicate handled? | Reject replacement, retain committed bytes and report the conflict. |
| Why is object storage plus a manifest not automatically atomic? | They usually commit separately, leaving crash windows that need reconciliation. |
| Can IndexedDB guarantee recovery from termination? | Only data committed and retained under the browser's storage behavior can be recovered. |
| What is bufferedAmount measuring? | Browser send-queue bytes awaiting transmission, not server backlog or commits. |
| Why combine high and low watermarks? | Hysteresis avoids repeatedly pausing and resuming near one limit. |
| How can a server prevent a stale tab from writing? | Revalidate authorization and fence old writer generations at the commit boundary. |
| Why can an async handler still stall? | Blocking decoding, inference or synchronous I/O on its event loop delays unrelated sockets. |
| Does HTTP CORS protect a WebSocket upgrade by itself? | Validate WebSocket Origin and authenticate the principal independently. |
| Is canceling TTS enough for barge-in? | Stop client playback, discard buffered and late output, and cancel upstream where supported. |
| What can recovery never restore? | Audio that was never captured, or prior captured bytes lost from all recoverable storage. |
