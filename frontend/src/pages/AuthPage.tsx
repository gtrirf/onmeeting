import { useState } from "react";
import type { FormEvent } from "react";
import { api } from "../lib/api";
import { useAction } from "../lib/hooks";
import { useSession } from "../lib/session";
import type { User } from "../lib/types";

export function AuthPage() {
  const { signIn } = useSession();
  const [mode, setMode] = useState<"login" | "register">("login");
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const { busy, error, run, setError } = useAction();

  const submit = (e: FormEvent) => {
    e.preventDefault();
    void run(async () => {
      const body = mode === "login" ? { email, password } : { email, password, name };
      const result = await api.post<{ access_token: string; user: User }>(`/api/auth/${mode}`, body);
      signIn(result.access_token, result.user);
    });
  };

  const switchMode = () => {
    setMode(mode === "login" ? "register" : "login");
    setError(null);
  };

  return (
    <div className="auth">
      <form className="card" onSubmit={submit}>
        <div className="brand" style={{ padding: 0 }}>
          <span className="brand-mark" aria-hidden="true">O</span>
          <strong>OnMeeting</strong>
        </div>
        <h1>{mode === "login" ? "Kirish" : "Ro'yxatdan o'tish"}</h1>
        {mode === "register" && (
          <div className="field">
            <label htmlFor="name">Ism</label>
            <input id="name" className="input" value={name} onChange={(e) => setName(e.target.value)} required />
          </div>
        )}
        <div className="field">
          <label htmlFor="email">Email</label>
          <input id="email" type="email" className="input" value={email} onChange={(e) => setEmail(e.target.value)} required autoComplete="email" />
        </div>
        <div className="field">
          <label htmlFor="password">Parol</label>
          <input
            id="password" type="password" className="input" value={password} minLength={mode === "register" ? 8 : undefined}
            onChange={(e) => setPassword(e.target.value)} required
            autoComplete={mode === "login" ? "current-password" : "new-password"}
          />
          {mode === "register" && <span className="muted">Kamida 8 belgi</span>}
        </div>
        {error && <p className="form-error" role="alert">{error}</p>}
        <button type="submit" className="btn" disabled={busy}>
          {mode === "login" ? "Kirish" : "Ro'yxatdan o'tish"}
        </button>
        <button type="button" className="btn ghost" onClick={switchMode}>
          {mode === "login" ? "Akkaunt yo'qmi? Ro'yxatdan o'ting" : "Akkaunt bormi? Kiring"}
        </button>
      </form>
    </div>
  );
}
