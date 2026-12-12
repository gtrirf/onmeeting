import { useEffect, useRef, useState } from "react";
import { AudioPlayer } from "./AudioPlayer";
import { Icon } from "./icons";

type Phase = "idle" | "recording" | "paused" | "done";

const MIME_TYPES = ["audio/webm;codecs=opus", "audio/webm", "audio/ogg;codecs=opus", "audio/mp4"];

function clock(ms: number): string {
  const s = Math.floor(ms / 1000);
  const h = Math.floor(s / 3600);
  const mm = String(Math.floor((s % 3600) / 60)).padStart(2, "0");
  const ss = String(s % 60).padStart(2, "0");
  return h ? `${h}:${mm}:${ss}` : `${mm}:${ss}`;
}

export interface Recording {
  blob: Blob;
  extension: string;
  startedAt: Date;
}

/**
 * Records the microphone with MediaRecorder and draws the voice's frequency
 * spectrum live from a Web Audio AnalyserNode.
 */
export function Recorder({ onReady }: { onReady: (recording: Recording | null) => void }) {
  const [phase, setPhase] = useState<Phase>("idle");
  const [elapsed, setElapsed] = useState(0);
  const [error, setError] = useState<string | null>(null);
  const [preview, setPreview] = useState<string | null>(null);
  const canvas = useRef<HTMLCanvasElement>(null);
  const recorder = useRef<MediaRecorder | null>(null);
  const stream = useRef<MediaStream | null>(null);
  const audioCtx = useRef<AudioContext | null>(null);
  const analyser = useRef<AnalyserNode | null>(null);
  const frame = useRef<number>(0);
  const chunks = useRef<Blob[]>([]);
  const startedAt = useRef<Date>(new Date());
  const clockBase = useRef({ total: 0, since: 0 });

  // Stop everything when leaving the page.
  useEffect(() => () => release(), []);

  // Warn before closing the tab mid-recording.
  useEffect(() => {
    if (phase !== "recording" && phase !== "paused") return;
    const warn = (e: BeforeUnloadEvent) => e.preventDefault();
    window.addEventListener("beforeunload", warn);
    return () => window.removeEventListener("beforeunload", warn);
  }, [phase]);

  useEffect(() => {
    if (phase !== "recording") return;
    const timer = window.setInterval(() => {
      const { total, since } = clockBase.current;
      setElapsed(total + (Date.now() - since));
    }, 250);
    return () => window.clearInterval(timer);
  }, [phase]);

  function release() {
    cancelAnimationFrame(frame.current);
    stream.current?.getTracks().forEach((t) => t.stop());
    void audioCtx.current?.close().catch(() => {});
    stream.current = null;
    audioCtx.current = null;
  }

  function draw() {
    const el = canvas.current;
    const node = analyser.current;
    if (!node) return;
    if (!el) {
      // The canvas mounts on the next render; keep the loop alive until then.
      frame.current = requestAnimationFrame(draw);
      return;
    }
    const ctx = el.getContext("2d");
    if (!ctx) return;
    const dpr = window.devicePixelRatio || 1;
    const width = el.clientWidth;
    const height = el.clientHeight;
    if (el.width !== width * dpr) {
      el.width = width * dpr;
      el.height = height * dpr;
    }
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    const bins = new Uint8Array(node.frequencyBinCount);
    node.getByteFrequencyData(bins);
    ctx.clearRect(0, 0, width, height);

    // Speech lives in the lower bins; spread them mirrored from the centre.
    const bars = Math.min(48, Math.floor(width / 9));
    const used = Math.floor(bins.length * 0.55);
    const gap = 3;
    const barWidth = (width - gap * (bars - 1)) / bars;
    const accent = getComputedStyle(el).getPropertyValue("--accent").trim() || "#0f766e";
    for (let i = 0; i < bars; i++) {
      const distance = Math.abs(i - (bars - 1) / 2) / (bars / 2);
      const bin = Math.floor(distance * used);
      const value = bins[bin] / 255;
      const barHeight = Math.max(4, value * height * 0.92);
      const x = i * (barWidth + gap);
      const y = (height - barHeight) / 2;
      ctx.globalAlpha = 0.35 + value * 0.65;
      ctx.fillStyle = accent;
      ctx.beginPath();
      ctx.roundRect(x, y, barWidth, barHeight, barWidth / 2);
      ctx.fill();
    }
    ctx.globalAlpha = 1;
    frame.current = requestAnimationFrame(draw);
  }

  async function start() {
    setError(null);
    if (!navigator.mediaDevices?.getUserMedia || typeof MediaRecorder === "undefined") {
      setError("Bu brauzer mikrofon yozishni qo'llamaydi");
      return;
    }
    try {
      const media = await navigator.mediaDevices.getUserMedia({
        audio: { echoCancellation: true, noiseSuppression: true },
      });
      stream.current = media;
      const ctx = new AudioContext();
      const node = ctx.createAnalyser();
      node.fftSize = 512;
      node.smoothingTimeConstant = 0.75;
      ctx.createMediaStreamSource(media).connect(node);
      audioCtx.current = ctx;
      analyser.current = node;

      const mimeType = MIME_TYPES.find((t) => MediaRecorder.isTypeSupported(t)) ?? "";
      const rec = new MediaRecorder(media, mimeType ? { mimeType } : undefined);
      chunks.current = [];
      rec.ondataavailable = (e) => e.data.size && chunks.current.push(e.data);
      rec.onstop = () => {
        const type = rec.mimeType || "audio/webm";
        const blob = new Blob(chunks.current, { type });
        const extension = type.includes("ogg") ? ".ogg" : type.includes("mp4") ? ".m4a" : ".webm";
        setPreview(URL.createObjectURL(blob));
        onReady({ blob, extension, startedAt: startedAt.current });
        release();
      };
      rec.start(1000);
      recorder.current = rec;
      startedAt.current = new Date();
      clockBase.current = { total: 0, since: Date.now() };
      setElapsed(0);
      setPhase("recording");
      frame.current = requestAnimationFrame(draw);
    } catch {
      setError("Mikrofonga ruxsat berilmadi. Brauzer sozlamalarida ruxsat bering.");
      release();
    }
  }

  function pause() {
    recorder.current?.pause();
    void audioCtx.current?.suspend();
    clockBase.current.total += Date.now() - clockBase.current.since;
    setPhase("paused");
  }

  function resume() {
    recorder.current?.resume();
    void audioCtx.current?.resume();
    clockBase.current.since = Date.now();
    setPhase("recording");
  }

  function stop() {
    if (phase === "recording") clockBase.current.total += Date.now() - clockBase.current.since;
    setElapsed(clockBase.current.total);
    recorder.current?.stop();
    setPhase("done");
  }

  function discard() {
    if (preview) URL.revokeObjectURL(preview);
    setPreview(null);
    setElapsed(0);
    setPhase("idle");
    onReady(null);
  }

  return (
    <div className="recorder">
      <div className={`recorder-stage ${phase}`}>
        {phase === "idle" && (
          <div className="recorder-idle">
            <button type="button" className="mic-button" onClick={start} aria-label="Yozishni boshlash">
              {Icon.mic}
            </button>
            <strong>Yozishni boshlash</strong>
            <span className="muted">Meeting xonasida mikrofonni yoqing. Ovoz to'lqini real vaqtda ko'rinadi.</span>
          </div>
        )}
        {(phase === "recording" || phase === "paused") && (
          <>
            <div className="recorder-top">
              <span className={`rec-dot${phase === "paused" ? " paused" : ""}`} />
              <span className="rec-label">{phase === "paused" ? "Pauza" : "Yozilmoqda"}</span>
              <span className="rec-clock">{clock(elapsed)}</span>
            </div>
            <canvas ref={canvas} className="spectrum" aria-label="Ovoz chastotalari" role="img" />
            <div className="recorder-controls">
              {phase === "recording" ? (
                <button type="button" className="btn ghost" onClick={pause}>{Icon.pause} Pauza</button>
              ) : (
                <button type="button" className="btn ghost" onClick={resume}>{Icon.play} Davom etish</button>
              )}
              <button type="button" className="btn danger-solid" onClick={stop}>{Icon.stop} Tugatish</button>
            </div>
          </>
        )}
        {phase === "done" && (
          <div className="recorder-done">
            <div className="recorder-top">
              <span className="badge ok">{Icon.check} Yozildi</span>
              <span className="rec-clock">{clock(elapsed)}</span>
            </div>
            {preview && <AudioPlayer src={preview} label="Yozuvni tinglab ko'ring" />}
            <button type="button" className="btn ghost small" onClick={discard}>Qaytadan yozish</button>
          </div>
        )}
      </div>
      {error && <p className="form-error" role="alert">{error}</p>}
    </div>
  );
}
