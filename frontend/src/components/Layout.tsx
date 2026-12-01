import { NavLink, Outlet } from "react-router-dom";
import { useSession } from "../lib/session";
import { initials } from "./ui";

const NAV = [
  { to: "/", label: "Yangi meeting", end: true },
  { to: "/meetings", label: "Meeting'lar" },
  { to: "/chat", label: "Chat" },
  { to: "/documents", label: "Hujjatlar" },
  { to: "/workspace", label: "Workspace va a'zolar" },
];

export function Layout() {
  const { user, workspace, workspaces, selectWorkspace, signOut } = useSession();

  return (
    <div className="app">
      <aside className="sidebar">
        <NavLink to="/" className="brand">
          <span className="brand-mark" aria-hidden="true">O</span>
          <strong>OnMeeting</strong>
        </NavLink>

        {workspace && (
          <div className="ws-select">
            <label htmlFor="ws">Workspace</label>
            <select id="ws" value={workspace.id} onChange={(e) => selectWorkspace(Number(e.target.value))}>
              {workspaces.map((w) => (
                <option key={w.id} value={w.id}>{w.name}</option>
              ))}
            </select>
          </div>
        )}

        <nav className="nav" aria-label="Asosiy menyu">
          {NAV.map((item) => (
            <NavLink key={item.to} to={item.to} end={item.end}>
              {item.label}
            </NavLink>
          ))}
        </nav>

        {user && (
          <div className="user-box">
            <span className="avatar" aria-hidden="true">{initials(user.name)}</span>
            <div className="who">
              <div>{user.name}</div>
              <div>{workspace?.role === "owner" ? "Owner" : "Member"}</div>
            </div>
            <button type="button" className="btn ghost small" onClick={signOut}>Chiqish</button>
          </div>
        )}
      </aside>
      <main className="main">
        <Outlet />
      </main>
    </div>
  );
}
