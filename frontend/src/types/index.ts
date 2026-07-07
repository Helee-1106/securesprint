export interface User {
  id: string;
  email: string;
  full_name: string;
  is_active: boolean;
  global_role: string;
}

export interface Workspace {
  id: string;
  name: string;
  slug: string;
  description: string;
  created_at: string;
}

export interface Project {
  id: string;
  workspace_id: string;
  name: string;
  key: string;
  description: string;
  status: string;
  start_date: string | null;
  target_date: string | null;
  created_at: string;
}

export interface Sprint {
  id: string;
  project_id: string;
  name: string;
  goal: string;
  status: string;
  start_date: string | null;
  end_date: string | null;
  created_at: string;
}

export type TaskStatus = "backlog" | "todo" | "in_progress" | "in_review" | "done";
export type TaskPriority = "low" | "medium" | "high" | "critical";

export interface Task {
  id: string;
  project_id: string;
  sprint_id: string | null;
  code: string;
  title: string;
  description: string;
  status: TaskStatus;
  priority: TaskPriority;
  task_type: string;
  story_points: number | null;
  assignee_id: string | null;
  reporter_id: string | null;
  position: number;
  ai_generated: boolean;
  created_at: string;
  updated_at: string;
}

export interface Vulnerability {
  id: string;
  project_id: string;
  title: string;
  description: string;
  cve_id: string | null;
  severity: "low" | "medium" | "high" | "critical";
  cvss_score: number | null;
  status: string;
  affected_component: string;
  remediation: string;
  created_at: string;
  resolved_at: string | null;
}

export interface ChecklistItem {
  id: string;
  project_id: string;
  category: string;
  title: string;
  description: string;
  is_completed: boolean;
  created_at: string;
}

export interface AuditLogEntry {
  id: string;
  workspace_id: string | null;
  actor_id: string | null;
  action: string;
  entity_type: string;
  entity_id: string | null;
  ip_address: string | null;
  created_at: string;
}
