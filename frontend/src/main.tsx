import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import { BrowserRouter, Navigate, Route, Routes } from "react-router-dom";
import { Layout } from "./components/Layout";
import { SessionProvider, useSession } from "./lib/session";
import { AuthPage } from "./pages/AuthPage";
import { ChatPage } from "./pages/ChatPage";
import { FirstWorkspace } from "./pages/CreateWorkspace";
import { DocumentsPage } from "./pages/DocumentsPage";
import { MeetingPage } from "./pages/MeetingPage";
import { MeetingsPage } from "./pages/MeetingsPage";
import { NewMeetingPage } from "./pages/NewMeetingPage";
import { WorkspacePage } from "./pages/WorkspacePage";
import "./styles.css";

function App() {
  const { user, loading, workspace } = useSession();
  if (loading) return null;
  if (!user) return <AuthPage />;
  if (!workspace) return <FirstWorkspace />;

  return (
    // Remount pages when the workspace changes, so no state leaks between workspaces.
    <Routes key={workspace.id}>
      <Route element={<Layout />}>
        <Route index element={<NewMeetingPage />} />
        <Route path="meetings" element={<MeetingsPage />} />
        <Route path="meetings/:meetingId" element={<MeetingPage />} />
        <Route path="chat" element={<ChatPage />} />
        <Route path="chat/:chatId" element={<ChatPage />} />
        <Route path="documents" element={<DocumentsPage />} />
        <Route path="workspace" element={<WorkspacePage />} />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Route>
    </Routes>
  );
}

createRoot(document.getElementById("root")!).render(
  <StrictMode>
    <BrowserRouter>
      <SessionProvider>
        <App />
      </SessionProvider>
    </BrowserRouter>
  </StrictMode>,
);
