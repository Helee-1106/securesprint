import { useEffect, useState } from "react";
import { useParams } from "react-router-dom";
import { ScrollText } from "lucide-react";
import { api } from "@/lib/api";
import type { AuditLogEntry } from "@/types";
import { Card, CardBody } from "@/components/ui/card";

export default function AuditLogPage() {
  const { workspaceId } = useParams();
  const [logs, setLogs] = useState<AuditLogEntry[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api.get<AuditLogEntry[]>(`/workspaces/${workspaceId}/audit-logs`).then((r) => {
      setLogs(r.data);
      setLoading(false);
    });
  }, [workspaceId]);

  return (
    <div className="px-6 py-8">
      <h1 className="mb-6 flex items-center gap-2 text-2xl font-bold text-slate-900">
        <ScrollText className="h-6 w-6 text-brand-600" /> Audit Log
      </h1>
      <Card>
        <CardBody className="divide-y divide-slate-100">
          {loading && <div className="py-4 text-sm text-slate-400">Loading…</div>}
          {!loading && logs.length === 0 && (
            <div className="py-4 text-sm text-slate-400">No activity recorded yet.</div>
          )}
          {logs.map((l) => (
            <div key={l.id} className="flex items-center justify-between py-2 text-sm">
              <div>
                <span className="font-mono text-slate-700">{l.action}</span>
                <span className="ml-2 text-slate-400">{l.entity_type}{l.entity_id ? ` #${l.entity_id.slice(0, 8)}` : ""}</span>
              </div>
              <div className="text-xs text-slate-400">{new Date(l.created_at).toLocaleString()}</div>
            </div>
          ))}
        </CardBody>
      </Card>
    </div>
  );
}
