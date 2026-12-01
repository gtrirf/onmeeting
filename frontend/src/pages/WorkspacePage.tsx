import { useState } from "react";
import type { FormEvent } from "react";
import { Badge, ErrorNote, PageHeader, initials } from "../components/ui";
import { api } from "../lib/api";
import { formatDate } from "../lib/format";
import { useAction, useApi } from "../lib/hooks";
import { useSession, useWorkspace } from "../lib/session";
import type { Member } from "../lib/types";
import { CreateWorkspaceForm } from "./CreateWorkspace";

export function WorkspacePage() {
  const workspace = useWorkspace();
  const { workspaces, selectWorkspace, reloadWorkspaces } = useSession();
  const base = `/api/workspaces/${workspace.id}/members`;
  const members = useApi<Member[]>(base);
  const [email, setEmail] = useState("");
  const [showCreate, setShowCreate] = useState(false);
  const action = useAction();
  const isOwner = workspace.role === "owner";

  const invite = (e: FormEvent) => {
    e.preventDefault();
    void action.run(async () => {
      await api.post(base, { email });
      setEmail("");
      await Promise.all([members.reload(), reloadWorkspaces()]);
    });
  };

  const remove = (m: Member) => action.run(async () => {
    if (!window.confirm(`${m.name} workspace'dan chiqarilsinmi?`)) return;
    await api.delete(`${base}/${m.user_id}`);
    await Promise.all([members.reload(), reloadWorkspaces()]);
  });

  return (
    <>
      <PageHeader
        title="Workspace va a'zolar"
        subtitle="Har bir workspace alohida. Unga qo'shilmagan odam ichidagi hech narsani ko'rmaydi."
        action={<button type="button" className="btn" onClick={() => setShowCreate((v) => !v)}>Yangi workspace</button>}
      />

      {showCreate && (
        <section className="card">
          <h2>Yangi workspace</h2>
          <CreateWorkspaceForm onCreated={() => setShowCreate(false)} />
        </section>
      )}

      <section className="card">
        <h2>Mening workspace'larim</h2>
        {workspaces.map((w) => (
          <div
            key={w.id} className="list-row"
            style={{ border: `1px solid ${w.id === workspace.id ? "var(--accent)" : "var(--border)"}`, borderRadius: 10, padding: "8px 14px", background: w.id === workspace.id ? "var(--accent-tint)" : "#fff" }}
          >
            <div className="title"><strong>{w.name}</strong></div>
            <span className="muted">{w.member_count === 1 ? "Faqat siz" : `${w.member_count} a'zo`}</span>
            <Badge tone={w.role === "owner" ? "ok" : "neutral"}>{w.role === "owner" ? "Owner" : "Member"}</Badge>
            {w.id === workspace.id ? (
              <span style={{ fontSize: 12, fontWeight: 600, color: "var(--accent-strong)" }}>Hozir ochiq</span>
            ) : (
              <button type="button" className="btn ghost small" onClick={() => selectWorkspace(w.id)}>Ochish</button>
            )}
          </div>
        ))}
      </section>

      <ErrorNote message={action.error ?? members.error} />

      <div className="columns">
        <section className="card wide">
          <h2>{workspace.name}: a'zolar</h2>
          <div>
            {(members.data ?? []).map((m) => (
              <div key={m.user_id} className="list-row">
                <span className="avatar" aria-hidden="true">{initials(m.name)}</span>
                <div className="title">
                  <strong>{m.name}</strong>
                  <span>{m.email} · {formatDate(m.joined_at)}</span>
                </div>
                <Badge tone={m.role === "owner" ? "ok" : "neutral"}>{m.role === "owner" ? "Owner" : "Member"}</Badge>
                {isOwner && m.role !== "owner" && (
                  <button type="button" className="btn danger small" onClick={() => remove(m)}>Chiqarish</button>
                )}
              </div>
            ))}
          </div>
        </section>

        <aside className="narrow">
          {isOwner ? (
            <form className="card" onSubmit={invite}>
              <h3>A'zo qo'shish</h3>
              <div className="field">
                <label htmlFor="inv">Email</label>
                <input id="inv" type="email" className="input" required value={email} onChange={(e) => setEmail(e.target.value)} placeholder="ism@kompaniya.uz" />
                <span className="muted">Odam avval OnMeeting'da ro'yxatdan o'tgan bo'lishi kerak.</span>
              </div>
              <button type="submit" className="btn" disabled={action.busy}>Qo'shish</button>
            </form>
          ) : (
            <div className="note">A'zolarni faqat workspace Owner'i qo'sha oladi.</div>
          )}
          <div className="card" style={{ fontSize: 13, lineHeight: 1.5, color: "var(--text-2)" }}>
            <h3 style={{ color: "var(--text)" }}>Rollar</h3>
            <span><strong>Owner:</strong> a'zolarni boshqaradi, istalgan meeting va hujjatni o'chira oladi.</span>
            <span><strong>Member:</strong> meeting yozadi, hujjat yuklaydi, savol beradi.</span>
          </div>
        </aside>
      </div>
    </>
  );
}
