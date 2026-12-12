import { createContext, useCallback, useContext, useEffect, useMemo, useState } from "react";
import type { ReactNode } from "react";
import { api, setUnauthorizedHandler, tokenStore } from "./api";
import type { User, Workspace } from "./types";

const WORKSPACE_KEY = "onmeeting.workspace";

interface Session {
  user: User | null;
  loading: boolean;
  workspaces: Workspace[];
  workspace: Workspace | null;
  signIn: (token: string, user: User) => void;
  signOut: () => void;
  selectWorkspace: (id: number) => void;
  reloadWorkspaces: () => Promise<Workspace[]>;
}

const SessionContext = createContext<Session | null>(null);

function storedWorkspaceId(): number | null {
  try {
    const value = localStorage.getItem(WORKSPACE_KEY);
    return value ? Number(value) : null;
  } catch {
    return null;
  }
}

export function SessionProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);
  const [workspaces, setWorkspaces] = useState<Workspace[]>([]);
  const [workspaceId, setWorkspaceId] = useState<number | null>(storedWorkspaceId);

  const signOut = useCallback(() => {
    tokenStore.clear();
    setUser(null);
    setWorkspaces([]);
  }, []);

  const reloadWorkspaces = useCallback(async () => {
    const list = await api.get<Workspace[]>("/api/workspaces");
    setWorkspaces(list);
    return list;
  }, []);

  useEffect(() => {
    setUnauthorizedHandler(signOut);
    if (!tokenStore.get()) {
      setLoading(false);
      return;
    }
    api
      .get<User>("/api/auth/me")
      .then(async (me) => {
        setUser(me);
        await reloadWorkspaces();
      })
      .catch(signOut)
      .finally(() => setLoading(false));
  }, [reloadWorkspaces, signOut]);

  const selectWorkspace = useCallback((id: number) => {
    setWorkspaceId(id);
    try {
      localStorage.setItem(WORKSPACE_KEY, String(id));
    } catch {
      /* per-browser convenience only */
    }
  }, []);

  const signIn = useCallback(
    (token: string, signedIn: User) => {
      tokenStore.set(token);
      setUser(signedIn);
      void reloadWorkspaces();
    },
    [reloadWorkspaces],
  );

  const workspace = workspaces.find((w) => w.id === workspaceId) ?? workspaces[0] ?? null;

  const value = useMemo(
    () => ({ user, loading, workspaces, workspace, signIn, signOut, selectWorkspace, reloadWorkspaces }),
    [user, loading, workspaces, workspace, signIn, signOut, selectWorkspace, reloadWorkspaces],
  );
  return <SessionContext.Provider value={value}>{children}</SessionContext.Provider>;
}

export function useSession(): Session {
  const session = useContext(SessionContext);
  if (!session) throw new Error("useSession outside SessionProvider");
  return session;
}

/** The selected workspace; only used inside pages rendered when one exists. */
export function useWorkspace(): Workspace {
  const { workspace } = useSession();
  if (!workspace) throw new Error("No workspace selected");
  return workspace;
}
