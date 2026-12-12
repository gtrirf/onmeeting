import { NavLink, Outlet } from "react-router-dom";
import { useSession } from "../lib/session";
import { Icon, initials } from "./ui";

const NAV = [
  { to: "/", label: "Yangi meeting", icon: Icon.plus, end: true },
  { to: "/meetings", label: "Meeting'lar", icon: Icon.list },
  { to: "/chat", label: "Chat", icon: Icon.chat },
  { to: "/documents", label: "Hujjatlar", icon: Icon.file },
  { to: "/workspace", label: "Workspace va a'zolar", icon: Icon.users },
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
              {item.icon}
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
            <button type="button" className="btn ghost icon" onClick={signOut} aria-label="Chiqish" title="Chiqish">
              {Icon.logout}
            </button>
          </div>
        )}
      </aside>
      <main className="main">
        <Outlet />
      </main>
    </div>
  );
}
