import { useEffect, useState, FormEvent } from "react";
import { Link } from "react-router-dom";
import { Plus, Building2 } from "lucide-react";
import { api } from "@/lib/api";
import type { Workspace } from "@/types";
import { Button } from "@/components/ui/button";
import { Card, CardBody } from "@/components/ui/card";

export default function Dashboard() {
  const [workspaces, setWorkspaces] = useState<Workspace[]>([]);
  const [showForm, setShowForm] = useState(false);
  const [name, setName] = useState("");
  const [loading, setLoading] = useState(true);

  const load = async () => {
    const { data } = await api.get<Workspace[]>("/workspaces");
    setWorkspaces(data);
    setLoading(false);
  };

  useEffect(() => {
    load();
  }, []);

  const onCreate = async (e: FormEvent) => {
    e.preventDefault();
    if (!name.trim()) return;
    await api.post("/workspaces", { name });
    setName("");
    setShowForm(false);
    load();
  };

  return (
    <div className="mx-auto max-w-4xl px-6 py-10">
      <div className="mb-6 flex items-center justify-between">
        <h1 className="text-2xl font-bold text-slate-900">Your workspaces</h1>
        <Button onClick={() => setShowForm((s) => !s)}>
          <Plus className="h-4 w-4" /> New workspace
        </Button>
      </div>

      {showForm && (
        <form onSubmit={onCreate} className="mb-6 flex gap-2 rounded-lg border border-slate-200 bg-white p-4">
          <input
            autoFocus value={name} onChange={(e) => setName(e.target.value)}
            placeholder="Workspace name (e.g. Platform Security Team)"
            className="flex-1 rounded-md border border-slate-300 px-3 py-2 text-sm focus:border-brand-500 focus:outline-none focus:ring-1 focus:ring-brand-500"
          />
          <Button type="submit">Create</Button>
        </form>
      )}

      {loading ? (
        <div className="text-slate-400">Loading…</div>
      ) : workspaces.length === 0 ? (
        <div className="rounded-lg border border-dashed border-slate-300 p-10 text-center text-slate-400">
          No workspaces yet. Create one to get started.
        </div>
      ) : (
        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
          {workspaces.map((ws) => (
            <Link key={ws.id} to={`/workspaces/${ws.id}/projects`}>
              <Card className="transition-shadow hover:shadow-md">
                <CardBody className="flex items-start gap-3">
                  <Building2 className="mt-0.5 h-5 w-5 text-brand-600" />
                  <div>
                    <div className="font-semibold text-slate-900">{ws.name}</div>
                    <div className="text-sm text-slate-500 line-clamp-2">{ws.description || "No description"}</div>
                  </div>
                </CardBody>
              </Card>
            </Link>
          ))}
        </div>
      )}
    </div>
  );
}
