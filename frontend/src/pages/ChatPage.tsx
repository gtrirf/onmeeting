import { useEffect, useRef, useState } from "react";
import type { FormEvent } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";
import { ApiAudioPlayer } from "../components/AudioPlayer";
import { Markdown } from "../components/Markdown";
import { ErrorNote, Icon, PageHeader, Spinner } from "../components/ui";
import { api } from "../lib/api";
import { formatDate, formatMs } from "../lib/format";
import { useAction, useApi } from "../lib/hooks";
import { useWorkspace } from "../lib/session";
import type { Chat, ChatMessage, Citation } from "../lib/types";

const EXAMPLES = [
  "Oxirgi meeting'da qanday qarorlar qabul qilindi?",
  "Kim qanday vazifani oldi?",
  "Hujjatlarda launch sanasi haqida nima yozilgan?",
];

/** Older answers were stored with [1]-style markers; hide them. */
function clean(text: string): string {
  return text.replace(/\s*\[\d+(?:\s*,\s*\d+)*\]/g, "").replace(/[ \t]+([.,;:!?])/g, "$1");
}

export function ChatPage() {
  const workspace = useWorkspace();
  const navigate = useNavigate();
  const { chatId } = useParams();
  const base = `/api/workspaces/${workspace.id}/chats`;
  const chats = useApi<Chat[]>(base);
  const messages = useApi<ChatMessage[]>(chatId ? `${base}/${chatId}/messages` : null);
  const [question, setQuestion] = useState("");
  const [pendingQuestion, setPendingQuestion] = useState<string | null>(null);
  const [speaking, setSpeaking] = useState<number | null>(null);
  const action = useAction();
  const bottom = useRef<HTMLDivElement>(null);
  const list = chatId ? messages.data ?? [] : [];

  useEffect(() => {
    bottom.current?.scrollIntoView({ behavior: "smooth" });
  }, [list.length, pendingQuestion]);

  const ask = (text: string) => {
    const q = text.trim();
    if (!q || action.busy) return;
    setQuestion("");
    setPendingQuestion(q);
    void action.run(async () => {
      try {
        if (chatId) {
          await api.post<ChatMessage>(`${base}/${chatId}/messages`, { question: q });
          await messages.reload();
        } else {
          const started = await api.post<{ chat: Chat }>(base, { question: q });
          navigate(`/chat/${started.chat.id}`);
        }
        await chats.reload();
      } catch (error) {
        setQuestion(q); // keep the question so it can be sent again
        throw error;
      } finally {
        setPendingQuestion(null);
      }
    });
  };

  const submit = (e: FormEvent) => {
    e.preventDefault();
    ask(question);
  };

  const remove = (chat: Chat) => action.run(async () => {
    if (!window.confirm(`"${chat.title}" chati o'chirilsinmi?`)) return;
    await api.delete(`${base}/${chat.id}`);
    await chats.reload();
    if (String(chat.id) === chatId) navigate("/chat");
  });

  const current = chats.data?.find((c) => String(c.id) === chatId);

  return (
    <>
      <PageHeader
        title="Chat"
        subtitle="Meeting va hujjatlaringiz bo'yicha savol bering. Javob manbalari bilan beriladi."
        action={
          <button type="button" className="btn" onClick={() => navigate("/chat")}>
            + Yangi chat
          </button>
        }
      />

      <div className="columns">
        <aside className="narrow chat-list" style={{ flex: "0 1 280px" }}>
          <div className="card" style={{ padding: 12, gap: 4 }}>
            <h3 style={{ padding: "4px 8px" }}>Chatlar</h3>
            {chats.data?.length === 0 && <p className="muted" style={{ padding: "4px 8px" }}>Hali chat yo'q.</p>}
            {(chats.data ?? []).map((c) => (
              <div key={c.id} className={`chat-item${String(c.id) === chatId ? " active" : ""}`}>
                <Link to={`/chat/${c.id}`}>
                  <strong>{c.title}</strong>
                  <span>{formatDate(c.updated_at)}</span>
                </Link>
                <button type="button" className="btn ghost icon" aria-label="Chatni o'chirish" onClick={() => remove(c)}>
                  {Icon.trash}
                </button>
              </div>
            ))}
          </div>
        </aside>

        <section className="card wide chat" aria-label={current?.title ?? "Yangi chat"}>
          {!chatId && !pendingQuestion && (
            <div className="empty" style={{ display: "flex", flexDirection: "column", gap: 12, alignItems: "center" }}>
              <strong style={{ color: "var(--text)", fontSize: 16 }}>Yangi chat</strong>
              <span>Savol yozing yoki namunalardan birini tanlang.</span>
              <div style={{ display: "flex", flexWrap: "wrap", gap: 8, justifyContent: "center" }}>
                {EXAMPLES.map((e) => (
                  <button key={e} type="button" className="btn ghost small" style={{ whiteSpace: "normal" }} onClick={() => ask(e)}>
                    {e}
                  </button>
                ))}
              </div>
            </div>
          )}
          {list.map((m) =>
            m.role === "user" ? (
              <div key={m.id} className="bubble-user">{m.content}</div>
            ) : (
              <div key={m.id} className="answer">
                <Markdown text={clean(m.content)} />
                {speaking === m.id ? (
                  <ApiAudioPlayer path={`${base}/${chatId}/messages/${m.id}/speech`} method="POST" label="Javob" autoPlay />
                ) : (
                  <button type="button" className="pill-btn" onClick={() => setSpeaking(m.id)}>
                    {Icon.speaker} Eshitish
                  </button>
                )}
                {m.citations.length > 0 && (
                  <div style={{ display: "flex", flexDirection: "column", gap: 8 }}>
                    <span className="muted" style={{ fontSize: 12, fontWeight: 600 }}>Manbalar</span>
                    {m.citations.map((c) => <Source key={c.n} citation={c} />)}
                  </div>
                )}
              </div>
            ),
          )}
          {pendingQuestion && (
            <>
              <div className="bubble-user">{pendingQuestion}</div>
              <div className="muted" style={{ display: "flex", gap: 8, alignItems: "center" }}>
                <Spinner /> Manbalar qidirilmoqda…
              </div>
            </>
          )}
          <ErrorNote message={action.error ?? messages.error} />
          <div ref={bottom} />

          <form className="composer" onSubmit={submit}>
            <label htmlFor="q" className="sr-only">Savol</label>
            <input
              id="q" className="input" value={question} onChange={(e) => setQuestion(e.target.value)}
              placeholder="Savol yozing…" maxLength={2000} autoComplete="off"
            />
            <button type="submit" className="btn" disabled={action.busy || !question.trim()}>Yuborish</button>
          </form>
        </section>
      </div>
    </>
  );
}

function Source({ citation: c }: { citation: Citation }) {
  const where =
    c.kind === "meeting"
      ? [c.start_ms != null ? formatMs(c.start_ms) : "", c.speaker ?? ""].filter(Boolean).join(", ")
      : c.page ? `${c.page}-bet` : "";
  const body = (
    <>
      <strong>{c.title}{where ? ` · ${where}` : ""}</strong>
      <span>“{c.quote.length > 220 ? `${c.quote.slice(0, 220)}…` : c.quote}”</span>
    </>
  );
  return (
    <Link to={c.kind === "meeting" && c.meeting_id ? `/meetings/${c.meeting_id}` : "/documents"} className="source">
      {body}
    </Link>
  );
}
