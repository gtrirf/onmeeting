import { useState } from "react";
import type { FormEvent } from "react";
import { Link, useNavigate } from "react-router-dom";
import { Badge, PageHeader } from "../components/ui";
import { api } from "../lib/api";
import { ACTIVE_STATUSES, PLATFORM_NAMES, STATUS, formatDate } from "../lib/format";
import { useAction, useApi } from "../lib/hooks";
import { useWorkspace } from "../lib/session";
import type { Meeting } from "../lib/types";

export function NewMeetingPage() {
  const workspace = useWorkspace();
  const navigate = useNavigate();
  const [url, setUrl] = useState("");
  const [title, setTitle] = useState("");
  const [language, setLanguage] = useState("auto");
  const { busy, error, run } = useAction();
  const meetings = useApi<Meeting[]>(`/api/workspaces/${workspace.id}/meetings`, 10_000);
  const active = (meetings.data ?? []).filter((m) => ACTIVE_STATUSES.includes(m.status));

  const submit = (e: FormEvent) => {
    e.preventDefault();
    void run(async () => {
      const meeting = await api.post<Meeting>(`/api/workspaces/${workspace.id}/meetings`, {
        meeting_url: url.trim(),
        title: title.trim() || null,
        stt_language: language,
      });
      navigate(`/meetings/${meeting.id}`);
    });
  };

  return (
    <>
      <PageHeader
        title="Yangi meeting"
        subtitle="Meeting havolasini qo'ying: bot kirib yozib oladi, keyin transkript va xulosa tayyorlanadi."
      />

      <div className="columns">
        <form className="card wide" onSubmit={submit}>
          <h2>Botni meeting'ga yuborish</h2>
          <div className="field">
            <label htmlFor="url">Meeting havolasi</label>
            <input
              id="url" type="url" className="input" required value={url} onChange={(e) => setUrl(e.target.value)}
              placeholder="https://meet.google.com/abc-defg-hij"
            />
            <span className="muted">Google Meet, Zoom yoki Microsoft Teams</span>
          </div>
          <div className="row">
            <div className="field grow">
              <label htmlFor="title">Nomi (ixtiyoriy)</label>
              <input id="title" className="input" value={title} onChange={(e) => setTitle(e.target.value)} placeholder="Haftalik sinxron" />
            </div>
            <div className="field" style={{ flex: "0 1 200px" }}>
              <label htmlFor="lang">Meeting tili</label>
              <select id="lang" className="select" value={language} onChange={(e) => setLanguage(e.target.value)}>
                <option value="auto">Avto aniqlash</option>
                <option value="uz">O'zbek</option>
                <option value="ru">Rus</option>
                <option value="en">Ingliz</option>
              </select>
            </div>
          </div>
          {error && <p className="form-error" role="alert">{error}</p>}
          <div>
            <button type="submit" className="btn" disabled={busy}>
              {busy ? "Yuborilmoqda…" : "Botni yuborish"}
            </button>
          </div>
        </form>

        <aside className="narrow">
          <div className="card">
            <h3>Hozir ishlayotgan botlar</h3>
            {active.length === 0 && <p className="muted">Faol bot yo'q.</p>}
            {active.map((m) => (
              <Link key={m.id} to={`/meetings/${m.id}`} className="list-row" style={{ minHeight: 0 }}>
                <div className="title">
                  <strong>{m.title}</strong>
                  <span>{PLATFORM_NAMES[m.platform]} · {formatDate(m.created_at)}</span>
                </div>
                <Badge tone={STATUS[m.status].tone}>{STATUS[m.status].label}</Badge>
              </Link>
            ))}
          </div>
          <div className="note">
            Bot meeting'ga "OnMeeting yozuvchi" nomi bilan kiradi. Kutish zali bo'lsa, uni ichkariga qo'shing.
            Meeting tugagach yoki bot chiqarilgach, natija avtomatik tayyorlanadi.
          </div>
        </aside>
      </div>
    </>
  );
}
