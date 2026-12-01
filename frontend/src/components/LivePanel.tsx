import { useEffect, useState } from "react";
import { useApi } from "../lib/hooks";
import type { Meeting, MeetingStatus } from "../lib/types";
import { Icon } from "./icons";
import { initials } from "./ui";

interface Live {
  status: MeetingStatus;
  step: string | null;
  participants: { name: string; speaking: boolean }[];
}

/** Processing steps, in the Meeting Intelligence graph's order. */
const GRAPH_STEPS = [
  { id: "fetch_recording", label: "Yozuvni olish" },
  { id: "transcribe", label: "Nutqni matnga aylantirish" },
  { id: "index_transcript", label: "Qidiruvga qo'shish" },
  { id: "propose_findings", label: "Xulosa va vazifalar" },
  { id: "verify_findings", label: "Iqtiboslarni tekshirish" },
  { id: "save_findings", label: "Saqlash" },
  { id: "speak_summary", label: "Ovozli xulosa" },
  { id: "finish", label: "Tayyor" },
];

const BOT_STEPS: { status: MeetingStatus; label: string }[] = [
  { status: "joining", label: "Bot kirmoqda" },
  { status: "waiting_room", label: "Kutish zali" },
  { status: "recording", label: "Yozib olinmoqda" },
  { status: "bot_finishing", label: "Yozuv tayyorlanmoqda" },
  { status: "processing", label: "Qayta ishlanmoqda" },
];

const HEADLINES: Record<string, { title: string; text: string }> = {
  joining: {
    title: "Bot meeting'ga kirmoqda",
    text: "Bu odatda 30–60 soniya oladi. Meeting oynasida \"OnMeeting yozuvchi\" paydo bo'ladi.",
  },
  waiting_room: {
    title: "Bot kutish zalida",
    text: "Meeting'da botni ichkariga qo'shing (Admit / Впустить). Qo'shilmasa, bot biroz kutib chiqib ketadi.",
  },
  recording: {
    title: "Meeting yozib olinmoqda",
    text: "Meeting tugagach yoki botni chiqarganingizda natija avtomatik tayyorlanadi.",
  },
  bot_finishing: {
    title: "Bot chiqdi, yozuv tayyorlanmoqda",
    text: "Attendee yozuvni saqlayapti. Bir necha soniyadan keyin qayta ishlash boshlanadi.",
  },
  processing: {
    title: "Natija tayyorlanmoqda",
    text: "Transkript, xulosa va ovozli xulosa tayyorlanmoqda. Sahifani yopsangiz ham jarayon davom etadi.",
  },
};

function useElapsed(since: string | null): string {
  const [now, setNow] = useState(Date.now());
  useEffect(() => {
    const timer = window.setInterval(() => setNow(Date.now()), 1000);
    return () => window.clearInterval(timer);
  }, []);
  if (!since) return "00:00";
  const s = Math.max(0, Math.floor((now - new Date(since).getTime()) / 1000));
  const h = Math.floor(s / 3600);
  const mm = String(Math.floor((s % 3600) / 60)).padStart(2, "0");
  const ss = String(s % 60).padStart(2, "0");
  return h ? `${h}:${mm}:${ss}` : `${mm}:${ss}`;
}

export function LivePanel({ meeting, livePath }: { meeting: Meeting; livePath: string }) {
  const live = useApi<Live>(livePath, 3_000);
  const status = meeting.status;
  const headline = HEADLINES[status];
  const elapsed = useElapsed(meeting.started_at ?? meeting.created_at);
  const step = live.data?.step ?? null;
  const participants = live.data?.participants ?? [];
  const isBot = meeting.platform !== "offline";

  return (
    <section className="live-panel" aria-live="polite">
      {isBot && (
        <ol className="stepper">
          {BOT_STEPS.map((s, i) => {
            const current = BOT_STEPS.findIndex((x) => x.status === status);
            const state = i < current ? "done" : i === current ? "active" : "todo";
            return (
              <li key={s.status} className={state}>
                <span className="dot">{state === "done" ? Icon.check : i + 1}</span>
                {s.label}
              </li>
            );
          })}
        </ol>
      )}

      <div className="live-hero">
        <LiveVisual status={status} participants={participants} />
        <div className="live-text">
          <h2>{headline?.title}</h2>
          <p>{headline?.text}</p>
          {status === "recording" && <div className="live-clock">{elapsed}</div>}
        </div>
      </div>

      {status === "recording" && participants.length > 0 && (
        <div className="participants">
          <span className="muted">Ishtirokchilar ({participants.length})</span>
          <div className="participant-grid">
            {participants.map((p, i) => (
              <div key={`${p.name}-${i}`} className={`participant${p.speaking ? " speaking" : ""}`}>
                <span className="avatar">{initials(p.name)}</span>
                <span className="name">{p.name}</span>
                {p.speaking ? <Bars /> : <span className="muted small">jim</span>}
              </div>
            ))}
          </div>
        </div>
      )}

      {status === "processing" && (
        <ol className="graph-steps">
          {GRAPH_STEPS.map((s, i) => {
            const current = GRAPH_STEPS.findIndex((x) => x.id === step);
            const state = current < 0 ? (i === 0 ? "active" : "todo") : i < current ? "done" : i === current ? "active" : "todo";
            return (
              <li key={s.id} className={state}>
                <span className="dot">{state === "done" ? Icon.check : state === "active" ? <span className="spinner" /> : null}</span>
                {s.label}
              </li>
            );
          })}
        </ol>
      )}
    </section>
  );
}

function Bars() {
  return (
    <span className="eq" aria-label="gapirmoqda">
      <i /><i /><i /><i />
    </span>
  );
}

/** A large animated visual for the current state. Not a real waveform: the bot's
 * audio is not streamed to OnMeeting; speaking indicators come from the platform. */
function LiveVisual({ status, participants }: { status: MeetingStatus; participants: Live["participants"] }) {
  const anyoneSpeaking = participants.some((p) => p.speaking);
  if (status === "recording") {
    return (
      <div className={`orb recording${anyoneSpeaking ? " active" : ""}`}>
        <div className="wave">
          {Array.from({ length: 24 }, (_, i) => (
            <i key={i} style={{ animationDelay: `${(i % 8) * 0.09}s` }} />
          ))}
        </div>
      </div>
    );
  }
  return (
    <div className={`orb ${status}`}>
      <span className="ring" />
      <span className="ring delay" />
      <span className="core">{status === "processing" ? Icon.file : Icon.link}</span>
    </div>
  );
}
