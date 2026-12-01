import { useState } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";
import { AuthAudio, Badge, ErrorNote, Icon, PageHeader } from "../components/ui";
import { api, downloadFile } from "../lib/api";
import { ACTIVE_STATUSES, PLATFORM_NAMES, STATUS, formatDate, formatMs } from "../lib/format";
import { useAction, useApi } from "../lib/hooks";
import { useSession, useWorkspace } from "../lib/session";
import type { Finding, MeetingDetail, Segment } from "../lib/types";

const LIVE_STEPS: Record<string, string> = {
  joining: "Bot meeting'ga kirmoqda. Bu bir daqiqagacha olishi mumkin.",
  waiting_room: "Bot kutish zalida. Meeting'da uni ichkariga qo'shing.",
  recording: "Bot meeting'da va yozib olmoqda. Meeting tugagach natija avtomatik tayyorlanadi.",
  bot_finishing: "Bot chiqdi. Yozuv tayyorlanmoqda.",
  processing: "Transkript, xulosa va audio tayyorlanmoqda. Odatda bir necha daqiqa.",
};

export function MeetingPage() {
  const { meetingId } = useParams();
  const workspace = useWorkspace();
  const { user } = useSession();
  const navigate = useNavigate();
  const base = `/api/workspaces/${workspace.id}/meetings/${meetingId}`;
  const meeting = useApi<MeetingDetail>(base, 5_000);
  const m = meeting.data;
  const active = m ? ACTIVE_STATUSES.includes(m.status) : false;
  const transcript = useApi<Segment[]>(m?.status === "completed" ? `${base}/transcript` : null);
  const [highlight, setHighlight] = useState<number | null>(null);
  const [showRecording, setShowRecording] = useState(false);
  const action = useAction();

  if (meeting.error && !m) return <ErrorNote message={meeting.error} />;
  if (!m) return <p className="muted">Yuklanmoqda…</p>;

  const canDelete = m.created_by === user?.id || workspace.role === "owner";

  const jumpTo = (startMs: number | null) => {
    if (startMs === null) return;
    setHighlight(startMs);
    document.getElementById(`seg-${startMs}`)?.scrollIntoView({ behavior: "smooth", block: "center" });
  };

  const leave = () => action.run(async () => meeting.setData(await api.post<MeetingDetail>(`${base}/leave`)));
  const retry = () => action.run(async () => {
    await api.post(`${base}/retry`);
    await meeting.reload();
  });
  const remove = () => action.run(async () => {
    if (!window.confirm("Meeting va uning barcha natijalari o'chirilsinmi?")) return;
    await api.delete(base);
    navigate("/meetings");
  });

  return (
    <>
      <PageHeader
        title={m.title}
        subtitle={`${PLATFORM_NAMES[m.platform]} · ${formatDate(m.started_at ?? m.created_at)} · ${m.created_by_name}`}
        action={
          <div className="row">
            <Badge tone={STATUS[m.status].tone}>{STATUS[m.status].label}</Badge>
            {["joining", "waiting_room", "recording"].includes(m.status) && (
              <button type="button" className="btn secondary" onClick={leave} disabled={action.busy}>
                Botni chiqarish
              </button>
            )}
            {m.status === "failed" && m.ended_at && (
              <button type="button" className="btn secondary" onClick={retry} disabled={action.busy}>
                Qayta ishlash
              </button>
            )}
            {canDelete && !active && (
              <button type="button" className="btn danger" onClick={remove} disabled={action.busy}>
                O'chirish
              </button>
            )}
          </div>
        }
      />
      <ErrorNote message={action.error} />

      {active && (
        <div className="note" style={{ display: "flex", gap: 10, alignItems: "center" }}>
          <span className="spinner" aria-hidden="true" />
          {LIVE_STEPS[m.status]}
        </div>
      )}
      {m.status === "failed" && <div className="note error">{m.failure_reason ?? "Noma'lum xato"}</div>}

      {m.status === "completed" && (
        <div className="columns">
          <div className="wide" style={{ display: "flex", flexDirection: "column", gap: 24 }}>
            {m.summary && (
              <section className="card">
                <div className="row" style={{ justifyContent: "space-between", alignItems: "center" }}>
                  <h2>Xulosa</h2>
                </div>
                {m.summary.has_audio && <AuthAudio path={`${base}/audio/summary`} />}
                <p style={{ fontSize: 15, lineHeight: 1.65, whiteSpace: "pre-wrap" }}>{m.summary.summary}</p>
                <FindingList title="Qarorlar" items={m.summary.decisions} onJump={jumpTo} />
                <FindingList title="Vazifalar" items={m.summary.action_items} onJump={jumpTo} />
              </section>
            )}

            <section className="card">
              <div className="row" style={{ justifyContent: "space-between", alignItems: "center" }}>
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
                      <strong>{s.speaker ?? "Spiker"}</strong>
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
              <Info label="Til" value={m.summary?.language ?? m.stt_language} />
              {m.meeting_url && <Info label="Havola" value={m.meeting_url} />}
            </div>
            {m.has_recording && (
              <div className="card">
                <h3>Asl yozuv</h3>
                {showRecording ? (
                  <AuthAudio path={`${base}/audio/recording`} />
                ) : (
                  <button type="button" className="btn ghost" onClick={() => setShowRecording(true)}>
                    Yozuvni yuklash
                  </button>
                )}
              </div>
            )}
            <div className="note">
              Spiker ismlari meeting platformasidan olinadi va tasdiqlanmagan. "Tasdiqlangan" belgisi iqtibos transkriptda
              borligini bildiradi.
            </div>
            <Link to="/chat" className="btn secondary">Chatda savol berish</Link>
          </aside>
        </div>
      )}
    </>
  );
}

function Info({ label, value }: { label: string; value: string }) {
  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 2 }}>
      <span className="muted" style={{ fontSize: 12 }}>{label}</span>
      <span style={{ fontSize: 14, overflowWrap: "anywhere" }}>{value}</span>
    </div>
  );
}

function FindingList({ title, items, onJump }: { title: string; items: Finding[]; onJump: (ms: number | null) => void }) {
  if (items.length === 0) return null;
  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 8 }}>
      <h3>{title}</h3>
      {items.map((item, i) => (
        <div key={i} className="finding">
          <div className="head">
            <p>
              {item.owner && <strong>{item.owner}: </strong>}
              {item.text}
            </p>
            {item.verified ? (
              <Badge tone="ok">{Icon.check} Tasdiqlangan</Badge>
            ) : (
              <Badge tone="warn">Tekshirilmagan</Badge>
            )}
          </div>
          {item.quote && <blockquote>“{item.quote}”</blockquote>}
          {item.start_ms !== null && (
            <button type="button" className="link" onClick={() => onJump(item.start_ms)}>
              {formatMs(item.start_ms)}{item.speaker ? ` · ${item.speaker}` : ""} — transkriptda ko'rish
            </button>
          )}
        </div>
      ))}
    </div>
  );
}
