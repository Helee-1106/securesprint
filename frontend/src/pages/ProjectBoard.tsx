import { useEffect, useState, FormEvent, DragEvent } from "react";
import { useParams } from "react-router-dom";
import { Plus, Sparkles, Loader2 } from "lucide-react";
import { api } from "@/lib/api";
import type { Task, TaskStatus } from "@/types";
import { Button } from "@/components/ui/button";
import { Card, CardBody } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";

const COLUMNS: { key: TaskStatus; label: string }[] = [
  { key: "backlog", label: "Backlog" },
  { key: "todo", label: "To Do" },
  { key: "in_progress", label: "In Progress" },
  { key: "in_review", label: "In Review" },
  { key: "done", label: "Done" },
];

export default function ProjectBoard() {
  const { workspaceId, projectId } = useParams();
  const [tasks, setTasks] = useState<Task[]>([]);
  const [loading, setLoading] = useState(true);
  const [showForm, setShowForm] = useState(false);
  const [title, setTitle] = useState("");
  const [aiOpen, setAiOpen] = useState(false);
  const [aiDesc, setAiDesc] = useState("");
  const [aiBusy, setAiBusy] = useState(false);
  const [dragTaskId, setDragTaskId] = useState<string | null>(null);

  const base = `/workspaces/${workspaceId}/projects/${projectId}`;

  const load = async () => {
    const { data } = await api.get<Task[]>(`${base}/tasks`);
    setTasks(data);
    setLoading(false);
  };

  useEffect(() => {
    load();
  }, [workspaceId, projectId]);

  const onCreate = async (e: FormEvent) => {
    e.preventDefault();
    if (!title.trim()) return;
    await api.post(`${base}/tasks`, { title, priority: "medium", task_type: "feature" });
    setTitle("");
    setShowForm(false);
    load();
  };

  const onDrop = async (e: DragEvent, status: TaskStatus) => {
    e.preventDefault();
    if (!dragTaskId) return;
    const task = tasks.find((t) => t.id === dragTaskId);
    if (!task || task.status === status) return;
    setTasks((prev) => prev.map((t) => (t.id === dragTaskId ? { ...t, status } : t)));
    await api.patch(`${base}/tasks/${dragTaskId}/move`, { status, position: 0 });
    setDragTaskId(null);
  };

  const runAiBreakdown = async () => {
    if (!aiDesc.trim()) return;
    setAiBusy(true);
    try {
      const { data } = await api.post(`/workspaces/${workspaceId}/ai/task-breakdown`, {
        feature_description: aiDesc,
        project_id: projectId,
      });
      for (const sub of data.subtasks) {
        await api.post(`${base}/tasks`, {
          title: sub.title,
          description: sub.description,
          task_type: sub.task_type,
          story_points: sub.estimated_points,
        });
      }
      setAiDesc("");
      setAiOpen(false);
      load();
    } finally {
      setAiBusy(false);
    }
  };

  const priorityTone = (p: string) => p;

  return (
    <div className="px-6 py-8">
      <div className="mb-6 flex items-center justify-between">
        <h1 className="text-2xl font-bold text-slate-900">Kanban Board</h1>
        <div className="flex gap-2">
          <Button variant="secondary" onClick={() => setAiOpen((s) => !s)}>
            <Sparkles className="h-4 w-4 text-brand-600" /> AI: Break down feature
          </Button>
          <Button onClick={() => setShowForm((s) => !s)}>
            <Plus className="h-4 w-4" /> New task
          </Button>
        </div>
      </div>

      {aiOpen && (
        <Card className="mb-6">
          <CardBody className="space-y-3">
            <p className="text-sm text-slate-600">Describe a feature and AI will generate a task breakdown.</p>
            <textarea
              value={aiDesc} onChange={(e) => setAiDesc(e.target.value)} rows={2}
              placeholder="e.g. Add OAuth2 login with GitHub"
              className="w-full rounded-md border border-slate-300 px-3 py-2 text-sm focus:border-brand-500 focus:outline-none focus:ring-1 focus:ring-brand-500"
            />
            <Button onClick={runAiBreakdown} disabled={aiBusy}>
              {aiBusy ? <Loader2 className="h-4 w-4 animate-spin" /> : <Sparkles className="h-4 w-4" />}
              {aiBusy ? "Generating…" : "Generate subtasks"}
            </Button>
          </CardBody>
        </Card>
      )}

      {showForm && (
        <form onSubmit={onCreate} className="mb-6 flex gap-2 rounded-lg border border-slate-200 bg-white p-4">
          <input autoFocus value={title} onChange={(e) => setTitle(e.target.value)} placeholder="Task title"
            className="flex-1 rounded-md border border-slate-300 px-3 py-2 text-sm focus:border-brand-500 focus:outline-none focus:ring-1 focus:ring-brand-500" />
          <Button type="submit">Add</Button>
        </form>
      )}

      {loading ? (
        <div className="text-slate-400">Loading…</div>
      ) : (
        <div className="grid grid-cols-1 gap-4 md:grid-cols-5">
          {COLUMNS.map((col) => (
            <div
              key={col.key}
              onDragOver={(e) => e.preventDefault()}
              onDrop={(e) => onDrop(e, col.key)}
              className="rounded-lg bg-slate-100 p-2"
            >
              <div className="mb-2 flex items-center justify-between px-1">
                <span className="text-xs font-semibold uppercase tracking-wide text-slate-500">{col.label}</span>
                <span className="text-xs text-slate-400">{tasks.filter((t) => t.status === col.key).length}</span>
              </div>
              <div className="space-y-2">
                {tasks
                  .filter((t) => t.status === col.key)
                  .map((t) => (
                    <div
                      key={t.id}
                      draggable
                      onDragStart={() => setDragTaskId(t.id)}
                      className="cursor-grab rounded-md border border-slate-200 bg-white p-3 shadow-sm active:cursor-grabbing"
                    >
                      <div className="mb-1 flex items-center justify-between">
                        <span className="text-xs font-mono text-slate-400">{t.code}</span>
                        {t.ai_generated && <Sparkles className="h-3 w-3 text-brand-500" />}
                      </div>
                      <div className="mb-2 text-sm font-medium text-slate-800">{t.title}</div>
                      <div className="flex flex-wrap items-center gap-1">
                        <Badge tone={priorityTone(t.priority)}>{t.priority}</Badge>
                        {t.task_type === "security" && <Badge tone="critical">security</Badge>}
                        {t.story_points != null && (
                          <span className="ml-auto rounded bg-slate-100 px-1.5 py-0.5 text-xs text-slate-500">
                            {t.story_points} pts
                          </span>
                        )}
                      </div>
                    </div>
                  ))}
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
