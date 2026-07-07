import { useEffect, useState, FormEvent } from "react";
import { Link, useParams } from "react-router-dom";
import { Plus, FolderKanban } from "lucide-react";
import { api } from "@/lib/api";
import type { Project } from "@/types";
import { Button } from "@/components/ui/button";
import { Card, CardBody } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";

export default function WorkspaceProjects() {
  const { workspaceId } = useParams();
  const [projects, setProjects] = useState<Project[]>([]);
  const [showForm, setShowForm] = useState(false);
  const [name, setName] = useState("");
  const [key, setKey] = useState("");
  const [loading, setLoading] = useState(true);

  const load = async () => {
    const { data } = await api.get<Project[]>(`/workspaces/${workspaceId}/projects`);
    setProjects(data);
    setLoading(false);
  };

  useEffect(() => {
    load();
  }, [workspaceId]);

  const onCreate = async (e: FormEvent) => {
    e.preventDefault();
    if (!name.trim() || !key.trim()) return;
    await api.post(`/workspaces/${workspaceId}/projects`, { name, key });
    setName("");
    setKey("");
    setShowForm(false);
    load();
  };

  return (
    <div className="mx-auto max-w-4xl px-6 py-10">
      <div className="mb-6 flex items-center justify-between">
        <h1 className="text-2xl font-bold text-slate-900">Projects</h1>
        <Button onClick={() => setShowForm((s) => !s)}>
          <Plus className="h-4 w-4" /> New project
        </Button>
      </div>

      {showForm && (
        <form onSubmit={onCreate} className="mb-6 flex gap-2 rounded-lg border border-slate-200 bg-white p-4">
          <input value={name} onChange={(e) => setName(e.target.value)} placeholder="Project name"
            className="flex-1 rounded-md border border-slate-300 px-3 py-2 text-sm focus:border-brand-500 focus:outline-none focus:ring-1 focus:ring-brand-500" />
          <input value={key} onChange={(e) => setKey(e.target.value.toUpperCase())} placeholder="KEY (e.g. SEC)" maxLength={10}
            className="w-32 rounded-md border border-slate-300 px-3 py-2 text-sm uppercase focus:border-brand-500 focus:outline-none focus:ring-1 focus:ring-brand-500" />
          <Button type="submit">Create</Button>
        </form>
      )}

      {loading ? (
        <div className="text-slate-400">Loading…</div>
      ) : projects.length === 0 ? (
        <div className="rounded-lg border border-dashed border-slate-300 p-10 text-center text-slate-400">
          No projects yet in this workspace.
        </div>
      ) : (
        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
          {projects.map((p) => (
            <Link key={p.id} to={`/workspaces/${workspaceId}/projects/${p.id}/board`}>
              <Card className="transition-shadow hover:shadow-md">
                <CardBody className="flex items-start justify-between gap-3">
                  <div className="flex items-start gap-3">
                    <FolderKanban className="mt-0.5 h-5 w-5 text-brand-600" />
                    <div>
                      <div className="font-semibold text-slate-900">{p.name}</div>
                      <div className="text-xs text-slate-400">{p.key}</div>
                    </div>
                  </div>
                  <Badge tone={p.status === "active" ? "todo" : "backlog"}>{p.status}</Badge>
                </CardBody>
              </Card>
            </Link>
          ))}
        </div>
      )}
    </div>
  );
}
