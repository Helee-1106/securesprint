import { Routes, Route, Navigate } from "react-router-dom";
import Login from "@/pages/Login";
import Register from "@/pages/Register";
import Dashboard from "@/pages/Dashboard";
import WorkspaceProjects from "@/pages/WorkspaceProjects";
import ProjectBoard from "@/pages/ProjectBoard";
import SecurityDashboard from "@/pages/SecurityDashboard";
import AuditLogPage from "@/pages/AuditLogPage";
import { Layout } from "@/components/Layout";
import { ProtectedRoute } from "@/components/ProtectedRoute";

export default function App() {
  return (
    <Routes>
      <Route path="/login" element={<Login />} />
      <Route path="/register" element={<Register />} />
      <Route
        element={
          <ProtectedRoute>
            <Layout />
          </ProtectedRoute>
        }
      >
        <Route path="/" element={<Dashboard />} />
        <Route path="/workspaces/:workspaceId/projects" element={<WorkspaceProjects />} />
        <Route path="/workspaces/:workspaceId/projects/:projectId/board" element={<ProjectBoard />} />
        <Route path="/workspaces/:workspaceId/projects/:projectId/security" element={<SecurityDashboard />} />
        <Route path="/workspaces/:workspaceId/audit" element={<AuditLogPage />} />
      </Route>
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
}
