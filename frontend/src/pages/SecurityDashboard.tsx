import { useEffect, useState, FormEvent } from "react";
import { useParams } from "react-router-dom";
import { ShieldAlert, Plus, CheckCircle2 } from "lucide-react";
import { api } from "@/lib/api";
import type { Vulnerability, ChecklistItem } from "@/types";
import { Button } from "@/components/ui/button";
import { Card, CardHeader, CardBody } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";

interface DashboardSummary {
  vulnerability_severity_counts: Record<string, number>;
  open_vulnerabilities: number;
  total_vulnerabilities: number;
  checklist_progress: { completed: number; total: number; percent: number };
  top_risks: { id: string; title: string; risk_score: number }[];
}

export default function SecurityDashboard() {
  const { workspaceId, projectId } = useParams();
  const base = `/workspaces/${workspaceId}/projects/${projectId}/security`;

  const [summary, setSummary] = useState<DashboardSummary | null>(null);
  const [vulns, setVulns] = useState<Vulnerability[]>([]);
  const [checklist, setChecklist] = useState<ChecklistItem[]>([]);
  const [showVulnForm, setShowVulnForm] = useState(false);
  const [title, setTitle] = useState("");
  const [severity, setSeverity] = useState("medium");

  const load = async () => {
    const [s, v, c] = await Promise.all([
      api.get<DashboardSummary>(`${base}/dashboard`),
      api.get<Vulnerability[]>(`${base}/vulnerabilities`),
      api.get<ChecklistItem[]>(`${base}/checklist`),
    ]);
    setSummary(s.data);
    setVulns(v.data);
    setChecklist(c.data);
  };

  useEffect(() => {
    load();
  }, [workspaceId, projectId]);

  const onCreateVuln = async (e: FormEvent) => {
    e.preventDefault();
    if (!title.trim()) return;
    await api.post(`${base}/vulnerabilities`, { title, severity });
    setTitle("");
    setShowVulnForm(false);
    load();
  };

  const completeItem = async (id: string) => {
    await api.patch(`${base}/checklist/${id}/complete`);
    load();
  };

  return (
    <div className="px-6 py-8">
      <h1 className="mb-6 flex items-center gap-2 text-2xl font-bold text-slate-900">
        <ShieldAlert className="h-6 w-6 text-brand-600" /> Security Dashboard
      </h1>

      <div className="mb-6 grid grid-cols-2 gap-4 md:grid-cols-4">
        <Card>
          <CardBody>
            <div className="text-xs text-slate-500">Open Vulnerabilities</div>
            <div className="text-2xl font-bold text-slate-900">{summary?.open_vulnerabilities ?? "–"}</div>
          </CardBody>
        </Card>
        <Card>
          <CardBody>
            <div className="text-xs text-slate-500">Total Vulnerabilities</div>
            <div className="text-2xl font-bold text-slate-900">{summary?.total_vulnerabilities ?? "–"}</div>
          </CardBody>
        </Card>
        <Card>
          <CardBody>
            <div className="text-xs text-slate-500">OWASP Checklist</div>
            <div className="text-2xl font-bold text-slate-900">{summary?.checklist_progress.percent ?? 0}%</div>
          </CardBody>
        </Card>
        <Card>
          <CardBody>
            <div className="text-xs text-slate-500">Critical Severity</div>
            <div className="text-2xl font-bold text-red-600">{summary?.vulnerability_severity_counts.critical ?? 0}</div>
          </CardBody>
        </Card>
      </div>

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
        <Card>
          <CardHeader className="flex items-center justify-between">
            <span className="font-semibold text-slate-800">Vulnerabilities</span>
            <Button size="sm" onClick={() => setShowVulnForm((s) => !s)}>
              <Plus className="h-3.5 w-3.5" /> Report
            </Button>
          </CardHeader>
          <CardBody className="space-y-3">
            {showVulnForm && (
              <form onSubmit={onCreateVuln} className="flex gap-2">
                <input value={title} onChange={(e) => setTitle(e.target.value)} placeholder="Vulnerability title"
                  className="flex-1 rounded-md border border-slate-300 px-2 py-1.5 text-sm focus:border-brand-500 focus:outline-none focus:ring-1 focus:ring-brand-500" />
                <select value={severity} onChange={(e) => setSeverity(e.target.value)}
                  className="rounded-md border border-slate-300 px-2 py-1.5 text-sm">
                  <option value="low">Low</option>
                  <option value="medium">Medium</option>
                  <option value="high">High</option>
                  <option value="critical">Critical</option>
                </select>
                <Button size="sm" type="submit">Add</Button>
              </form>
            )}
            {vulns.length === 0 && <div className="text-sm text-slate-400">No vulnerabilities reported.</div>}
            {vulns.map((v) => (
              <div key={v.id} className="flex items-center justify-between rounded-md border border-slate-100 px-3 py-2">
                <div>
                  <div className="text-sm font-medium text-slate-800">{v.title}</div>
                  {v.cve_id && <div className="text-xs text-slate-400">{v.cve_id}</div>}
                </div>
                <div className="flex items-center gap-2">
                  <Badge tone={v.severity}>{v.severity}</Badge>
                  <Badge tone={v.status}>{v.status}</Badge>
                </div>
              </div>
            ))}
          </CardBody>
        </Card>

        <Card>
          <CardHeader className="font-semibold text-slate-800">OWASP Checklist</CardHeader>
          <CardBody className="space-y-2">
            {checklist.length === 0 && <div className="text-sm text-slate-400">No checklist items yet.</div>}
            {checklist.map((c) => (
              <div key={c.id} className="flex items-center justify-between rounded-md border border-slate-100 px-3 py-2">
                <div>
                  <div className="text-sm font-medium text-slate-800">{c.title}</div>
                  <div className="text-xs text-slate-400">{c.category}</div>
                </div>
                {c.is_completed ? (
                  <CheckCircle2 className="h-5 w-5 text-emerald-500" />
                ) : (
                  <Button size="sm" variant="secondary" onClick={() => completeItem(c.id)}>Mark done</Button>
                )}
              </div>
            ))}
          </CardBody>
        </Card>
      </div>
    </div>
  );
}
