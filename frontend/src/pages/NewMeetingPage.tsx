import { useRef, useState } from "react";
import type { FormEvent, ReactNode } from "react";
import { Link, useNavigate } from "react-router-dom";
import { Recorder } from "../components/Recorder";
import type { Recording } from "../components/Recorder";
import { Badge, Icon, PageHeader } from "../components/ui";
import { api } from "../lib/api";
import { ACTIVE_STATUSES, PLATFORM_NAMES, STATUS, formatDate } from "../lib/format";
import { useAction, useApi } from "../lib/hooks";
import { useWorkspace } from "../lib/session";
import type { Meeting } from "../lib/types";

type Mode = "link" | "mic" | "file";

const PLATFORMS: { id: string; name: string; example: string; tips: string[] }[] = [
  {
    id: "google_meet",
    name: "Google Meet",
    example: "https://meet.google.com/abc-defg-hij",
    tips: [
      "Bot mehmon sifatida kiradi; meeting egasi uni \"Admit\" tugmasi bilan qo'shadi.",
      "Meeting faqat tashkilot a'zolari uchun yopiq bo'lsa, bot kira olmaydi: kirishni tashqi mehmonlarga oching.",
    ],
  },
  {
    id: "teams",
    name: "Microsoft Teams",
    example: "https://teams.microsoft.com/l/meetup-join/…",
    tips: [
      "Taklifnomadagi to'liq \"Join\" havolasini qo'ying (teams.microsoft.com yoki teams.live.com).",
      "Bot anonim mehmon sifatida lobby'ga tushadi; organizator uni qo'shadi.",
      "Tashkilot anonim qo'shilishni taqiqlagan bo'lsa, bot kira olmaydi.",
    ],
  },
  {
    id: "zoom",
    name: "Zoom",
    example: "https://us02web.zoom.us/j/123456789?pwd=…",
    tips: [
      "Havolada parol (pwd=…) bo'lsin, aks holda bot kira olmaydi.",
      "Kutish xonasi yoqilgan bo'lsa, host botni qo'shadi; yozishga ruxsat so'ralsa, ruxsat bering.",
      "Zoom ulanishi Attendee'da Zoom ilova kalitlari sozlangan bo'lishini talab qiladi.",
    ],
  },
];

function detectPlatform(url: string): string | null {
  const u = url.toLowerCase();
  if (u.includes("meet.google.com")) return "google_meet";
  if (u.includes("teams.microsoft.com") || u.includes("teams.live.com")) return "teams";
  if (u.includes("zoom.us")) return "zoom";
  return null;
}

export function NewMeetingPage() {
  const workspace = useWorkspace();
  const [mode, setMode] = useState<Mode>("link");
  const meetings = useApi<Meeting[]>(`/api/workspaces/${workspace.id}/meetings`, 10_000);
  const active = (meetings.data ?? []).filter((m) => ACTIVE_STATUSES.includes(m.status));

  return (
    <>
      <PageHeader
        title="Yangi meeting"
        subtitle="Onlayn meeting'ga bot yuboring yoki xonadagi meeting'ni mikrofon bilan yozib oling."
      />

      <div className="tabs" role="tablist">
        <Tab id="link" mode={mode} setMode={setMode} icon={Icon.link} label="Havola orqali bot" />
        <Tab id="mic" mode={mode} setMode={setMode} icon={Icon.mic} label="Mikrofon bilan yozish" />
        <Tab id="file" mode={mode} setMode={setMode} icon={Icon.upload} label="Audio yoki video yuklash" />
      </div>

      <div className="columns">
        <div className="wide stack">
          {mode === "link" && <BotForm workspaceId={workspace.id} />}
          {mode === "mic" && <OfflineForm workspaceId={workspace.id} source="mic" />}
          {mode === "file" && <OfflineForm workspaceId={workspace.id} source="file" />}
        </div>

        <aside className="narrow">
          <div className="card">
            <h3>Hozir ishlayotganlar</h3>
            {active.length === 0 && <p className="muted">Faol meeting yo'q.</p>}
            {active.map((m) => (
              <Link key={m.id} to={`/meetings/${m.id}`} className="list-row compact">
                <div className="title">
                  <strong>{m.title}</strong>
                  <span>{PLATFORM_NAMES[m.platform] ?? m.platform} · {formatDate(m.created_at)}</span>
                </div>
                <Badge tone={STATUS[m.status].tone}>{STATUS[m.status].label}</Badge>
              </Link>
            ))}
          </div>
        </aside>
      </div>
    </>
  );
}

function Tab({ id, mode, setMode, icon, label }: {
  id: Mode; mode: Mode; setMode: (m: Mode) => void; icon: ReactNode; label: string;
}) {
  return (
    <button type="button" role="tab" aria-selected={mode === id} className={`tab${mode === id ? " active" : ""}`} onClick={() => setMode(id)}>
      {icon} {label}
    </button>
  );
}

function LanguageSelect({ value, onChange }: { value: string; onChange: (v: string) => void }) {
  return (
    <div className="field" style={{ flex: "0 1 200px" }}>
      <label htmlFor="lang">Meeting tili</label>
      <select id="lang" className="select" value={value} onChange={(e) => onChange(e.target.value)}>
        <option value="auto">Avto aniqlash</option>
        <option value="uz">O'zbek</option>
        <option value="ru">Rus</option>
        <option value="en">Ingliz</option>
      </select>
    </div>
  );
}

function BotForm({ workspaceId }: { workspaceId: number }) {
  const navigate = useNavigate();
  const [url, setUrl] = useState("");
  const [title, setTitle] = useState("");
  const [language, setLanguage] = useState("auto");
  const { busy, error, run } = useAction();
  const detected = detectPlatform(url);

  const submit = (e: FormEvent) => {
    e.preventDefault();
    void run(async () => {
      const meeting = await api.post<Meeting>(`/api/workspaces/${workspaceId}/meetings`, {
        meeting_url: url.trim(),
        title: title.trim() || null,
        stt_language: language,
      });
      navigate(`/meetings/${meeting.id}`);
    });
  };

  return (
    <>
      <form className="card hero-form" onSubmit={submit}>
        <div className="field">
          <label htmlFor="url">Meeting havolasi</label>
          <input
            id="url" type="url" className="input large" required value={url} onChange={(e) => setUrl(e.target.value)}
            placeholder="https://meet.google.com/abc-defg-hij"
          />
          <span className="muted">
            {detected ? `Platforma: ${PLATFORMS.find((p) => p.id === detected)?.name}` : "Google Meet, Microsoft Teams yoki Zoom"}
          </span>
        </div>
        <div className="row">
          <div className="field grow">
            <label htmlFor="title">Nomi (ixtiyoriy)</label>
            <input id="title" className="input" value={title} onChange={(e) => setTitle(e.target.value)} placeholder="Haftalik sinxron" />
          </div>
          <LanguageSelect value={language} onChange={setLanguage} />
        </div>
        {error && <p className="form-error" role="alert">{error}</p>}
        <div>
          <button type="submit" className="btn large" disabled={busy}>
            {busy ? "Yuborilmoqda…" : "Botni yuborish"}
          </button>
        </div>
      </form>

      <div className="platforms">
        {PLATFORMS.map((p) => (
          <div key={p.id} className={`card platform${detected === p.id ? " selected" : ""}`}>
            <div className="platform-head">
              <span className={`platform-mark ${p.id}`}>{p.name[0]}</span>
              <h3>{p.name}</h3>
            </div>
            <code>{p.example}</code>
            <ul>
              {p.tips.map((tip) => <li key={tip}>{tip}</li>)}
            </ul>
          </div>
        ))}
      </div>
    </>
  );
}

function OfflineForm({ workspaceId, source }: { workspaceId: number; source: "mic" | "file" }) {
  const navigate = useNavigate();
  const [title, setTitle] = useState("");
  const [language, setLanguage] = useState("auto");
  const [recording, setRecording] = useState<Recording | null>(null);
  const [file, setFile] = useState<File | null>(null);
  const input = useRef<HTMLInputElement>(null);
  const { busy, error, run } = useAction();
  const ready = source === "mic" ? recording !== null : file !== null;

  const submit = (e: FormEvent) => {
    e.preventDefault();
    void run(async () => {
      const form = new FormData();
      if (source === "mic" && recording) {
        form.append("file", recording.blob, `recording${recording.extension}`);
        form.append("started_at", recording.startedAt.toISOString());
      } else if (file) {
        form.append("file", file, file.name);
      }
      form.append("title", title.trim());
      form.append("stt_language", language);
      const meeting = await api.post<Meeting>(`/api/workspaces/${workspaceId}/meetings/recordings`, form);
      navigate(`/meetings/${meeting.id}`);
    });
  };

  return (
    <form className="card hero-form" onSubmit={submit}>
      {source === "mic" ? (
        <Recorder onReady={setRecording} />
      ) : (
        <div className="dropzone" onClick={() => input.current?.click()}>
          <span className="drop-icon">{Icon.upload}</span>
          <div className="grow-text">
            <strong>{file ? file.name : "Audio yoki video faylni tanlang"}</strong>
            <span className="muted">Audio: MP3, WAV, M4A, OGG, FLAC · Video: MP4, MOV, MKV, WEBM · 2 GB gacha</span>
          </div>
          <input
            ref={input} type="file" hidden accept=".mp3,.wav,.m4a,.mp4,.m4v,.mov,.mkv,.webm,.ogg,.flac,audio/*,video/*"
            onChange={(e) => setFile(e.target.files?.[0] ?? null)}
          />
          <button type="button" className="btn secondary">Fayl tanlash</button>
        </div>
      )}
      <div className="row">
        <div className="field grow">
          <label htmlFor="otitle">Nomi (ixtiyoriy)</label>
          <input id="otitle" className="input" value={title} onChange={(e) => setTitle(e.target.value)} placeholder="Xonadagi rejalashtirish" />
        </div>
        <LanguageSelect value={language} onChange={setLanguage} />
      </div>
      {error && <p className="form-error" role="alert">{error}</p>}
      <div>
        <button type="submit" className="btn large" disabled={!ready || busy}>
          {busy ? "Yuklanmoqda…" : "Saqlash va qayta ishlash"}
        </button>
      </div>
    </form>
  );
}
