import { useRef, useState } from "react";
import type { DragEvent } from "react";
import { Badge, ErrorNote, Icon, PageHeader } from "../components/ui";
import { api, downloadFile } from "../lib/api";
import { formatDate, formatSize } from "../lib/format";
import type { Tone } from "../lib/format";
import { useAction, useApi } from "../lib/hooks";
import { useSession, useWorkspace } from "../lib/session";
import type { DocumentItem } from "../lib/types";

const ACCEPT = ".pdf,.docx,.txt,.md";
const STATUS: Record<DocumentItem["status"], { label: string; tone: Tone }> = {
  queued: { label: "Navbatda", tone: "neutral" },
  processing: { label: "Qayta ishlanmoqda", tone: "info" },
  ready: { label: "Tayyor", tone: "ok" },
  failed: { label: "Xato", tone: "error" },
};

function fileKind(name: string): string {
  return (name.split(".").pop() ?? "").toUpperCase();
}

export function DocumentsPage() {
  const workspace = useWorkspace();
  const { user } = useSession();
  const base = `/api/workspaces/${workspace.id}/documents`;
  const [query, setQuery] = useState("");
  const [over, setOver] = useState(false);
  const input = useRef<HTMLInputElement>(null);
  const docs = useApi<DocumentItem[]>(base, 4_000); // statuses change while indexing
  const action = useAction();

  const upload = (files: FileList | null) => {
    if (!files || files.length === 0) return;
    const form = new FormData();
    Array.from(files).forEach((f) => form.append("files", f));
    void action.run(async () => {
      await api.post(base, form);
      await docs.reload();
    });
    if (input.current) input.current.value = "";
  };

  const onDrop = (e: DragEvent) => {
    e.preventDefault();
    setOver(false);
    upload(e.dataTransfer.files);
  };

  const retry = (d: DocumentItem) => action.run(async () => {
    await api.post(`${base}/${d.id}/retry`);
    await docs.reload();
  });
  const remove = (d: DocumentItem) => action.run(async () => {
    if (!window.confirm(`"${d.filename}" o'chirilsinmi?`)) return;
    await api.delete(`${base}/${d.id}`);
    await docs.reload();
  });

  const visible = (docs.data ?? []).filter((d) => d.filename.toLowerCase().includes(query.toLowerCase()));

  return (
    <>
      <PageHeader
        title="Hujjatlar"
        subtitle={`${workspace.name} workspace hujjatlari. Savol-javob ularni meeting'lar bilan birga qidiradi.`}
        action={
          <button type="button" className="btn" onClick={() => input.current?.click()} disabled={action.busy}>
            {Icon.upload} Hujjat yuklash
          </button>
        }
      />
      <input ref={input} type="file" accept={ACCEPT} multiple hidden onChange={(e) => upload(e.target.files)} />

      <section
        aria-label="Fayl tashlash joyi" className={`dropzone${over ? " over" : ""}`}
        onDragOver={(e) => { e.preventDefault(); setOver(true); }}
        onDragLeave={() => setOver(false)} onDrop={onDrop}
      >
        <div style={{ flex: "1 1 260px", display: "flex", flexDirection: "column", gap: 4 }}>
          <strong style={{ fontSize: 15 }}>{action.busy ? "Yuklanmoqda…" : "Faylni shu yerga tashlang yoki tanlang"}</strong>
          <span className="muted">PDF, DOCX, TXT, Markdown · 25 MB gacha · bir nechta faylni birdan yuklash mumkin</span>
        </div>
        <button type="button" className="btn secondary" onClick={() => input.current?.click()} disabled={action.busy}>
          Fayl tanlash
        </button>
      </section>
      <ErrorNote message={action.error ?? docs.error} />

      <div className="columns">
        <section className="card wide">
          <div className="field">
            <label htmlFor="dq">Nomi bo'yicha qidirish</label>
            <input id="dq" type="search" className="input" value={query} onChange={(e) => setQuery(e.target.value)} placeholder="Masalan: launch" />
          </div>
          {!docs.loading && visible.length === 0 && <div className="empty">Hujjat yo'q.</div>}
          <div>
            {visible.map((d) => {
              const kind = fileKind(d.filename);
              const canDelete = d.uploaded_by === user?.id || workspace.role === "owner";
              return (
                <div key={d.id} className="list-row">
                  <span className={`file-icon ${kind.toLowerCase()}`} aria-hidden="true">{kind}</span>
                  <div className="title">
                    <strong>{d.filename}</strong>
                    <span>{formatSize(d.size_bytes)} · {d.uploaded_by_name} · {formatDate(d.created_at)}</span>
                    {d.error && <span style={{ color: "var(--error-fg)" }}>{d.error}</span>}
                  </div>
                  <Badge tone={STATUS[d.status].tone}>{STATUS[d.status].label}</Badge>
                  <div style={{ display: "flex", gap: 6 }}>
                    {d.status === "failed" && (
                      <button type="button" className="btn secondary small" onClick={() => retry(d)}>Qayta</button>
                    )}
                    <button type="button" className="btn ghost icon" aria-label="Yuklab olish" onClick={() => downloadFile(`${base}/${d.id}/file`, d.filename)}>
                      {Icon.download}
                    </button>
                    {canDelete && (
                      <button type="button" className="btn danger icon" aria-label="O'chirish" onClick={() => remove(d)}>
                        {Icon.trash}
                      </button>
                    )}
                  </div>
                </div>
              );
            })}
          </div>
        </section>

        <aside className="narrow">
          <div className="card" style={{ fontSize: 13, lineHeight: 1.5, color: "var(--text-2)" }}>
            <h3 style={{ color: "var(--text)" }}>Holatlar</h3>
            {Object.entries(STATUS).map(([key, s]) => (
              <div key={key} style={{ display: "flex", gap: 10, alignItems: "flex-start" }}>
                <Badge tone={s.tone}>{s.label}</Badge>
                <span>
                  {{
                    queued: "Fayl saqlandi, qayta ishlash kutilmoqda.",
                    processing: "Matn ajratilmoqda va qidiruvga qo'shilmoqda.",
                    ready: "Savol-javobda manba sifatida ishlatiladi.",
                    failed: "Sababi ko'rsatiladi. \"Qayta\" bilan qayta ishlash mumkin.",
                  }[key]}
                </span>
              </div>
            ))}
          </div>
          <div className="card" style={{ fontSize: 13, lineHeight: 1.5, color: "var(--text-2)" }}>
            <h3 style={{ color: "var(--text)" }}>Kim nima qila oladi</h3>
            <span>Workspace'ning barcha a'zolari hujjatlarni ko'radi va yuklaydi.</span>
            <span>Hujjatni yuklagan odam yoki Owner o'chira oladi.</span>
            <span>O'chirilgan hujjat darhol qidiruv va javoblardan chiqariladi.</span>
          </div>
        </aside>
      </div>
    </>
  );
}
