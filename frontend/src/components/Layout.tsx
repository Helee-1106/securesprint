import { NavLink, Outlet, useParams } from "react-router-dom";
import { ShieldCheck, KanbanSquare, LayoutDashboard, ScrollText, LogOut } from "lucide-react";
import { useAuth } from "@/context/AuthContext";

export function Layout() {
  const { user, logout } = useAuth();
  const { workspaceId, projectId } = useParams();

  const navItem = (to: string, icon: React.ReactNode, label: string) => (
    <NavLink
      to={to}
      className={({ isActive }) =>
        `flex items-center gap-2 rounded-md px-3 py-2 text-sm font-medium transition-colors ${
          isActive ? "bg-brand-50 text-brand-700" : "text-slate-600 hover:bg-slate-100"
        }`
      }
    >
      {icon}
      {label}
    </NavLink>
  );

  return (
    <div className="flex h-screen bg-slate-50">
      <aside className="flex w-60 flex-col border-r border-slate-200 bg-white">
        <div className="flex items-center gap-2 border-b border-slate-100 px-4 py-4">
          <ShieldCheck className="h-6 w-6 text-brand-600" />
          <span className="text-lg font-bold tracking-tight text-slate-900">SecureSprint</span>
        </div>
        <nav className="flex-1 space-y-1 px-3 py-4">
          {navItem("/", <LayoutDashboard className="h-4 w-4" />, "Workspaces")}
          {workspaceId && projectId && (
            <>
              {navItem(`/workspaces/${workspaceId}/projects/${projectId}/board`, <KanbanSquare className="h-4 w-4" />, "Kanban Board")}
              {navItem(`/workspaces/${workspaceId}/projects/${projectId}/security`, <ShieldCheck className="h-4 w-4" />, "Security")}
            </>
          )}
          {workspaceId && navItem(`/workspaces/${workspaceId}/audit`, <ScrollText className="h-4 w-4" />, "Audit Log")}
        </nav>
        <div className="border-t border-slate-100 px-4 py-3">
          <div className="mb-2 truncate text-xs text-slate-500">{user?.email}</div>
          <button onClick={logout} className="flex items-center gap-2 text-sm text-slate-500 hover:text-red-600">
            <LogOut className="h-4 w-4" /> Sign out
          </button>
        </div>
      </aside>
      <main className="flex-1 overflow-y-auto">
        <Outlet />
      </main>
    </div>
  );
}
