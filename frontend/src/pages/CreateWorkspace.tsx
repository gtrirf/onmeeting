import { useState } from "react";
import type { FormEvent } from "react";
import { api } from "../lib/api";
import { useAction } from "../lib/hooks";
import { useSession } from "../lib/session";
import type { Workspace } from "../lib/types";

/** Create a workspace. Shown on first sign-in and from the workspace page. */
export function CreateWorkspaceForm({ onCreated }: { onCreated?: () => void }) {
  const { reloadWorkspaces, selectWorkspace } = useSession();
  const [name, setName] = useState("");
  const { busy, error, run } = useAction();

  const submit = (e: FormEvent) => {
    e.preventDefault();
    void run(async () => {
      const created = await api.post<Workspace>("/api/workspaces", { name });
      await reloadWorkspaces();
      selectWorkspace(created.id);
      setName("");
      onCreated?.();
    });
  };

  return (
    <form className="row" onSubmit={submit}>
      <div className="field grow">
        <label htmlFor="ws-name">Workspace nomi</label>
        <input id="ws-name" className="input" value={name} onChange={(e) => setName(e.target.value)} placeholder="Masalan: Product" required />
      </div>
      <button type="submit" className="btn" disabled={busy}>Yaratish</button>
      {error && <p className="form-error" style={{ flexBasis: "100%" }}>{error}</p>}
    </form>
  );
}

export function FirstWorkspace() {
  return (
    <div className="auth">
      <div className="card" style={{ maxWidth: 480 }}>
        <h1>Workspace yarating</h1>
        <p className="muted">
          Meeting'lar, hujjatlar va savol-javob workspace ichida saqlanadi. Siz uning Owner'i bo'lasiz va keyin
          boshqalarni qo'shishingiz mumkin.
        </p>
        <CreateWorkspaceForm />
      </div>
    </div>
  );
}
