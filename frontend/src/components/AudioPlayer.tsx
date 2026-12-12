import { useEffect, useRef, useState } from "react";
import { API_URL, api } from "../lib/api";
import { Icon } from "./icons";

const SPEEDS = [1, 1.25, 1.5, 2];

function clock(seconds: number): string {
  if (!Number.isFinite(seconds)) return "0:00";
  const s = Math.floor(seconds);
  const h = Math.floor(s / 3600);
  const mm = Math.floor((s % 3600) / 60);
  const ss = String(s % 60).padStart(2, "0");
  return h ? `${h}:${String(mm).padStart(2, "0")}:${ss}` : `${mm}:${ss}`;
}

/**
 * A custom player for audio or video. The control bar is the same for both;
 * video also shows the picture above it.
 */
export function MediaPlayer({
  src, label, autoPlay = false, video = false,
}: { src: string; label?: string; autoPlay?: boolean; video?: boolean }) {
  const media = useRef<HTMLAudioElement & HTMLVideoElement>(null);
  const [playing, setPlaying] = useState(false);
  const [time, setTime] = useState(0);
  const [duration, setDuration] = useState(0);
  const [speed, setSpeed] = useState(1);
  const [error, setError] = useState(false);
  const probing = useRef(false);

  useEffect(() => {
    const el = media.current;
    if (!el) return;
    setError(false);
    const sync = () => {
      if (probing.current) return;
      setTime(el.currentTime);
      if (Number.isFinite(el.duration)) setDuration(el.duration);
    };
    const onMeta = () => {
      // Browser-recorded WebM files have no duration in their header. Seeking
      // far past the end makes the browser scan the file and learn it.
      if (el.duration === Infinity) {
        probing.current = true;
        el.currentTime = 1e101;
        el.addEventListener(
          "durationchange",
          () => {
            el.currentTime = 0;
            probing.current = false;
            if (Number.isFinite(el.duration)) setDuration(el.duration);
          },
          { once: true },
        );
      } else {
        sync();
      }
    };
    const onPlay = () => setPlaying(true);
    const onPause = () => setPlaying(false);
    const onError = () => setError(true);
    el.addEventListener("timeupdate", sync);
    el.addEventListener("loadedmetadata", onMeta);
    el.addEventListener("durationchange", sync);
    el.addEventListener("play", onPlay);
    el.addEventListener("pause", onPause);
    el.addEventListener("ended", onPause);
    el.addEventListener("error", onError);
    return () => {
      el.removeEventListener("timeupdate", sync);
      el.removeEventListener("loadedmetadata", onMeta);
      el.removeEventListener("durationchange", sync);
      el.removeEventListener("play", onPlay);
      el.removeEventListener("pause", onPause);
      el.removeEventListener("ended", onPause);
      el.removeEventListener("error", onError);
    };
  }, [src]);

  const toggle = () => {
    const el = media.current;
    if (!el) return;
    if (el.paused) void el.play().catch(() => setError(true));
    else el.pause();
  };

  const seek = (value: number) => {
    if (media.current) media.current.currentTime = value;
    setTime(value);
  };

  const cycleSpeed = () => {
    const next = SPEEDS[(SPEEDS.indexOf(speed) + 1) % SPEEDS.length];
    setSpeed(next);
    if (media.current) media.current.playbackRate = next;
  };

  const percent = duration ? Math.min(100, (time / duration) * 100) : 0;

  return (
    <div className={video ? "video-player" : undefined}>
      {video ? (
        <video ref={media} src={src} autoPlay={autoPlay} preload="metadata" playsInline onClick={toggle} />
      ) : (
        <audio ref={media} src={src} autoPlay={autoPlay} preload="metadata" />
      )}
      <div className="player">
        <button type="button" className="player-toggle" onClick={toggle} aria-label={playing ? "Pauza" : "Ijro etish"}>
          {playing ? Icon.pause : Icon.play}
        </button>
        <div className="player-body">
          {label && <span className="player-label">{label}</span>}
          <input
            type="range" className="player-range" min={0} max={duration || 0} step={0.1} value={time}
            disabled={!duration} onChange={(e) => seek(Number(e.target.value))} aria-label="Ijro joyi"
            style={{ background: `linear-gradient(to right, var(--accent) ${percent}%, var(--track) ${percent}%)` }}
          />
          <div className="player-times">
            <span>{clock(time)}</span>
            <span>{error ? "ijro etib bo'lmadi" : duration ? clock(duration) : "--:--"}</span>
          </div>
        </div>
        <button type="button" className="player-speed" onClick={cycleSpeed} aria-label="Tezlik">
          {speed}×
        </button>
        {video && (
          <button
            type="button" className="player-speed" aria-label="To'liq ekran"
            onClick={() => void media.current?.requestFullscreen?.()}
          >
            {Icon.expand}
          </button>
        )}
      </div>
    </div>
  );
}

/** Kept for audio players that already have a URL. */
export const AudioPlayer = MediaPlayer;

interface MediaLink {
  url: string;
  is_video: boolean;
}

/** A meeting's recording or spoken summary, streamed from a signed link so the
 * player can seek without downloading the whole file first. */
export function MeetingMedia({ path, label }: { path: string; label?: string }) {
  const [link, setLink] = useState<MediaLink | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let cancelled = false;
    api
      .get<MediaLink>(path)
      .then((l) => !cancelled && setLink(l))
      .catch((e: Error) => !cancelled && setError(e.message));
    return () => {
      cancelled = true;
    };
  }, [path]);

  if (error) return <span className="form-error">{error}</span>;
  if (!link) return <PlayerLoading />;
  return <MediaPlayer src={`${API_URL}${link.url}`} label={label} video={link.is_video} />;
}

function PlayerLoading() {
  return (
    <div className="player loading">
      <span className="spinner" aria-hidden="true" />
      <span className="muted">Yuklanmoqda…</span>
    </div>
  );
}

/** Audio generated on request (a spoken chat answer): fetched with the token
 * header and played from memory. */
export function ApiAudioPlayer({
  path, method = "GET", label, autoPlay,
}: { path: string; method?: "GET" | "POST"; label?: string; autoPlay?: boolean }) {
  const [url, setUrl] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let objectUrl: string | null = null;
    let cancelled = false;
    api
      .blobUrl(path, method)
      .then((u) => {
        objectUrl = u;
        if (!cancelled) setUrl(u);
      })
      .catch((e: Error) => !cancelled && setError(e.message));
    return () => {
      cancelled = true;
      if (objectUrl) URL.revokeObjectURL(objectUrl);
    };
  }, [path, method]);

  if (error) return <span className="form-error">{error}</span>;
  if (!url) return <PlayerLoading />;
  return <MediaPlayer src={url} label={label} autoPlay={autoPlay} />;
}
