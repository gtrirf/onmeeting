import { Link } from "react-router-dom";
import { Badge, ErrorNote, PageHeader } from "../components/ui";
import { PLATFORM_NAMES, STATUS, formatDate } from "../lib/format";
import { useApi } from "../lib/hooks";
import { useWorkspace } from "../lib/session";
import type { Meeting } from "../lib/types";

export function MeetingsPage() {
  const workspace = useWorkspace();
  const { data, error, loading } = useApi<Meeting[]>(`/api/workspaces/${workspace.id}/meetings`, 10_000);
  const meetings = data ?? [];

  return (
    <>
      <PageHeader
        title="Meeting'lar"
        subtitle={`${workspace.name} workspace'idagi barcha yozilgan meeting'lar.`}
        action={<Link to="/" className="btn">Yangi meeting</Link>}
      />
      <ErrorNote message={error} />
      <section className="card">
        {loading && !data && <p className="muted">Yuklanmoqda…</p>}
        {!loading && meetings.length === 0 && (
          <div className="empty">Hali meeting yo'q. Birinchi meeting'ga botni yuboring.</div>
        )}
        <div>
          {meetings.map((m) => (
            <Link key={m.id} to={`/meetings/${m.id}`} className="list-row">
              <div className="title">
                <strong>{m.title}</strong>
                <span>
                  {PLATFORM_NAMES[m.platform]} · {formatDate(m.started_at ?? m.created_at)} · {m.created_by_name}
                </span>
              </div>
              <Badge tone={STATUS[m.status].tone}>{STATUS[m.status].label}</Badge>
            </Link>
          ))}
        </div>
      </section>
    </>
  );
}
