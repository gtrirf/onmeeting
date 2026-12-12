import { useState } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";
import { MeetingMedia } from "../components/AudioPlayer";
import { Markdown } from "../components/Markdown";
import { LivePanel } from "../components/LivePanel";
import { Badge, ErrorNote, Icon, PageHeader, initials } from "../components/ui";
import { api, downloadFile } from "../lib/api";
import { ACTIVE_STATUSES, PLATFORM_NAMES, STATUS, formatDate, formatMs } from "../lib/format";
import { useAction, useApi } from "../lib/hooks";
import { useSession, useWorkspace } from "../lib/session";
import type { Finding, MeetingDetail, Participant, Segment } from "../lib/types";

const LANGUAGES: Record<string, string> = { uz: "O'zbek", ru: "Rus", en: "Ingliz", auto: "Avto" };

export function MeetingPage() {
  const { meetingId } = useParams();
  const workspace = useWorkspace();
  const { user } = useSession();
  const navigate = useNavigate();
  const base = `/api/workspaces/${workspace.id}/meetings/${meetingId}`;
  const meeting = useApi<MeetingDetail>(base, 4_000);
  const m = meeting.data;
  const active = m ? ACTIVE_STATUSES.includes(m.status) : false;
  const transcript = useApi<Segment[]>(m?.status === "completed" ? `${base}/transcript` : null);
  const [highlight, setHighlight] = useState<number | null>(null);
  const [showRecording, setShowRecording] = useState(false);
  const action = useAction();

  if (meeting.error && !m) return <ErrorNote message={meeting.error} />;
  if (!m) return <p className="muted">Yuklanmoqda…</p>;

  const canDelete = m.created_by === user?.id || workspace.role === "owner";
  const subtitle = [
    PLATFORM_NAMES[m.platform] ?? m.platform,
    formatDate(m.started_at ?? m.created_at),
    m.created_by_name,
  ].join(" · ");

  const jumpTo = (startMs: number | null) => {
    if (startMs === null) return;
    setHighlight(startMs);
    document.getElementById(`seg-${startMs}`)?.scrollIntoView({ behavior: "smooth", block: "center" });
  };

  const leave = () => action.run(async () => meeting.setData(await api.post<MeetingDetail>(`${base}/leave`)));
  const retry = () =>
    action.run(async () => {
      await api.post(`${base}/retry`);
      await meeting.reload();
    });
  const remove = () =>
    action.run(async () => {
      if (!window.confirm("Meeting va uning barcha natijalari o'chirilsinmi?")) return;
      await api.delete(base);
      navigate("/meetings");
    });

  return (
    <>
      <PageHeader
        title={m.title}
        subtitle={subtitle}
        action={
          <div className="row" style={{ alignItems: "center" }}>
            <Badge tone={STATUS[m.status].tone}>{STATUS[m.status].label}</Badge>
            {["joining", "waiting_room", "recording"].includes(m.status) && (
              <button type="button" className="btn danger-solid" onClick={leave} disabled={action.busy}>
                {Icon.stop} Botni chiqarish
              </button>
            )}
            {m.status === "failed" && m.ended_at && (
              <button type="button" className="btn secondary" onClick={retry} disabled={action.busy}>
                Qayta ishlash
              </button>
            )}
            {canDelete && !active && (
              <button type="button" className="btn danger" onClick={remove} disabled={action.busy}>
                {Icon.trash} O'chirish
              </button>
            )}
          </div>
        }
      />
      <ErrorNote message={action.error} />

      {active && <LivePanel meeting={m} livePath={`${base}/live`} />}
      {m.status === "failed" && <div className="note error">{m.failure_reason ?? "Noma'lum xato"}</div>}

      {m.status === "completed" && (
        <div className="columns">
          <div className="wide stack">
            {m.has_video && (
              <section className="card">
                <h2>Video yozuv</h2>
                <MeetingMedia path={`${base}/media/recording`} />
              </section>
            )}
            {m.summary && (
              <section className="card">
                <h2>Xulosa</h2>
                {m.summary.has_audio && <MeetingMedia path={`${base}/media/summary`} label="Ovozli xulosa" />}
                <div className="lead"><Markdown text={m.summary.summary} /></div>
                <FindingList title="Qarorlar" items={m.summary.decisions} onJump={jumpTo} />
                <FindingList title="Vazifalar" items={m.summary.action_items} onJump={jumpTo} />
              </section>
            )}

            <section className="card">
              <div className="card-head">
                <h2>Transkript</h2>
                <button
                  type="button" className="btn ghost small"
                  onClick={() => downloadFile(`${base}/transcript.json`, `meeting-${m.id}-transcript.json`)}
                >
                  {Icon.download} JSON
                </button>
              </div>
              {transcript.loading && <p className="muted">Yuklanmoqda…</p>}
              <div className="transcript">
                {(transcript.data ?? []).map((s) => (
                  <div
                    key={`${s.start_ms}-${s.text.slice(0, 8)}`} id={`seg-${s.start_ms}`}
                    className={`utterance${highlight === s.start_ms ? " highlight" : ""}`}
                  >
                    <time>{formatMs(s.start_ms)}</time>
                    <div>
                      <strong>{s.speaker ?? "Speaker"}</strong>
                      <p>{s.text}</p>
                    </div>
                  </div>
                ))}
              </div>
            </section>
          </div>

          <aside className="narrow">
            <div className="card">
              <h3>Ma'lumot</h3>
              <Info label="Boshlandi" value={formatDate(m.started_at)} />
              <Info label="Tugadi" value={formatDate(m.ended_at)} />
              <Info label="Til" value={LANGUAGES[m.summary?.language ?? m.stt_language] ?? m.stt_language} />
              {m.meeting_url && <Info label="Havola" value={m.meeting_url} />}
            </div>
            {m.participants.length > 0 && <Participants items={m.participants} />}
            {m.has_recording && !m.has_video && (
              <div className="card">
                <h3>Asl yozuv</h3>
                {showRecording ? (
                  <MeetingMedia path={`${base}/media/recording`} />
                ) : (
                  <button type="button" className="btn ghost" onClick={() => setShowRecording(true)}>
                    {Icon.play} Yozuvni yuklash
                  </button>
                )}
              </div>
            )}
            <div className="note">
              {m.platform === "offline"
                ? "Mikrofon yozuvida speakerlar ovozidan ajratiladi (Speaker 1, Speaker 2)."
                : "Speaker ismlari meeting platformasidan olinadi va tasdiqlanmagan."}{" "}
              "Tasdiqlangan" belgisi iqtibos transkriptda so'zma-so'z borligini bildiradi.
            </div>
            <Link to="/chat" className="btn secondary">{Icon.chat} Chatda savol berish</Link>
          </aside>
        </div>
      )}
    </>
  );
}

function Info({ label, value }: { label: string; value: string }) {
  return (
    <div className="info">
      <span>{label}</span>
      <strong>{value}</strong>
    </div>
  );
}

function FindingList({ title, items, onJump }: { title: string; items: Finding[]; onJump: (ms: number | null) => void }) {
  if (items.length === 0) return null;
  return (
    <div className="stack-sm">
      <h3>{title}</h3>
      {items.map((item, i) => (
        <div key={i} className="finding">
          <div className="head">
            <p>
              {item.owner && <strong>{item.owner}: </strong>}
              {item.text}
            </p>
            {item.verified ? <Badge tone="ok">{Icon.check} Tasdiqlangan</Badge> : <Badge tone="warn">Tekshirilmagan</Badge>}
          </div>
          {item.quote && <blockquote>“{item.quote}”</blockquote>}
          {item.start_ms !== null && (
            <button type="button" className="link" onClick={() => onJump(item.start_ms)}>
              {formatMs(item.start_ms)}
              {item.speaker ? ` · ${item.speaker}` : ""} — transkriptda ko'rish
            </button>
          )}
        </div>
      ))}
    </div>
  );
}

function clockTime(iso: string | null): string {
  return iso ? new Date(iso).toLocaleTimeString("uz-UZ", { hour: "2-digit", minute: "2-digit" }) : "—";
}

function Participants({ items }: { items: Participant[] }) {
  return (
    <div className="card">
      <h3>Qatnashchilar ({items.length})</h3>
      <div className="stack-sm">
        {items.map((p) => (
          <div key={`${p.name}-${p.joined_at}`} className="attendee">
            <span className="avatar">{initials(p.name)}</span>
            <div className="attendee-body">
              <strong>
                {p.name}
                {p.is_host && <span className="badge ok small-badge">host</span>}
              </strong>
              <span>
                {clockTime(p.joined_at)} – {clockTime(p.left_at)}
                {p.speaking_ms > 0 ? ` · ${formatMs(p.speaking_ms)} gapirdi` : " · gapirmadi"}
              </span>
            </div>
          </div>
        ))}
      </div>
      <span className="muted small">Ismlar meeting platformasidan olingan.</span>
    </div>
  );
}
