import { Shield, Trash2, Users } from "lucide-react";
import { useEffect, useState } from "react";

import { api } from "../api/client";

export default function Admin() {
  const [users, setUsers] = useState([]);
  const [projects, setProjects] = useState([]);
  const [uploads, setUploads] = useState([]);

  const load = () => {
    api.get("/api/admin/users").then((response) => setUsers(response.data.users));
    api.get("/api/admin/projects").then((response) => setProjects(response.data.projects));
    api.get("/api/admin/uploads").then((response) => setUploads(response.data.uploads));
  };

  useEffect(() => {
    load();
  }, []);

  const removeProject = async (projectId) => {
    await api.delete(`/api/admin/projects/${projectId}`);
    load();
  };

  return (
    <div className="space-y-6" data-testid="admin-page">
      <section className="grid gap-4 md:grid-cols-3">
        <AdminStat icon={Users} label="Users" value={users.length} />
        <AdminStat icon={Shield} label="Projects" value={projects.length} />
        <AdminStat icon={Shield} label="Uploads" value={uploads.length} />
      </section>
      <section className="grid gap-6 xl:grid-cols-2">
        <div className="panel">
          <h2 className="text-lg font-bold text-slate-950 dark:text-white">Registered users</h2>
          <div className="mt-4 overflow-x-auto">
            <table className="w-full text-left text-sm">
              <thead className="text-slate-500 dark:text-slate-400">
                <tr>
                  <th className="py-2">Name</th>
                  <th>Email</th>
                  <th>Role</th>
                  <th>Projects</th>
                </tr>
              </thead>
              <tbody>
                {users.map((user) => (
                  <tr key={user.id} className="border-t border-slate-200 dark:border-slate-800">
                    <td className="py-3 font-medium">{user.name}</td>
                    <td>{user.email}</td>
                    <td>{user.is_admin ? "Admin" : "Engineer"}</td>
                    <td>{user.project_count}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
        <div className="panel">
          <h2 className="text-lg font-bold text-slate-950 dark:text-white">Project control</h2>
          <div className="mt-4 space-y-3">
            {projects.map((project) => (
              <div key={project.id} className="flex items-center justify-between gap-3 rounded-lg border border-slate-200 p-3 dark:border-slate-800">
                <div>
                  <div className="font-semibold">{project.name}</div>
                  <div className="text-sm text-slate-500 dark:text-slate-400">{project.owner.email}</div>
                </div>
                <button className="inline-flex h-9 w-9 items-center justify-center rounded-md text-rose-600 hover:bg-rose-50 dark:hover:bg-rose-500/10" onClick={() => removeProject(project.id)} aria-label="Delete project">
                  <Trash2 size={17} />
                </button>
              </div>
            ))}
          </div>
        </div>
      </section>
      <section className="panel">
        <h2 className="text-lg font-bold text-slate-950 dark:text-white">Upload registry</h2>
        <div className="mt-4 grid gap-3 md:grid-cols-2 xl:grid-cols-3">
          {uploads.slice(0, 12).map((upload) => (
            <div key={upload.id} className="rounded-lg border border-slate-200 p-3 text-sm dark:border-slate-800">
              <div className="font-semibold">{upload.file_name}</div>
              <div className="text-slate-500 dark:text-slate-400">{upload.project_name}</div>
              <div className="mt-1 text-teal-700 dark:text-teal-300">{upload.completion_percent}% complete</div>
            </div>
          ))}
        </div>
      </section>
    </div>
  );
}

function AdminStat({ icon: Icon, label, value }) {
  return (
    <div className="panel flex items-center justify-between">
      <div>
        <div className="text-sm text-slate-500 dark:text-slate-400">{label}</div>
        <div className="mt-1 text-3xl font-bold">{value}</div>
      </div>
      <div className="flex h-11 w-11 items-center justify-center rounded-lg bg-teal-50 text-teal-700 dark:bg-teal-500/12 dark:text-teal-200">
        <Icon size={21} />
      </div>
    </div>
  );
}
