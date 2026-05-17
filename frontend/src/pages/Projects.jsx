import { Plus } from "lucide-react";
import { useEffect, useState } from "react";

import { api } from "../api/client";
import ProjectCard from "../components/ProjectCard";

export default function Projects() {
  const [projects, setProjects] = useState([]);
  const [form, setForm] = useState({ name: "", location: "", description: "" });
  const [error, setError] = useState("");

  const load = () => api.get("/api/projects").then((response) => setProjects(response.data.projects));

  useEffect(() => {
    load();
  }, []);

  const create = async (event) => {
    event.preventDefault();
    setError("");
    try {
      await api.post("/api/projects", form);
      setForm({ name: "", location: "", description: "" });
      load();
    } catch (err) {
      setError(err.response?.data?.error || "Could not create project");
    }
  };

  return (
    <div className="grid gap-6 xl:grid-cols-[0.8fr_1.2fr]" data-testid="projects-page">
      <form onSubmit={create} className="panel">
        <h2 className="text-lg font-bold text-slate-950 dark:text-white">Create construction project</h2>
        <p className="mt-1 text-sm text-slate-500 dark:text-slate-400">Set up a workspace for aerial survey timelines.</p>
        <div className="mt-5 space-y-4">
          <input className="input" placeholder="Project name" value={form.name} onChange={(event) => setForm({ ...form, name: event.target.value })} />
          <input className="input" placeholder="Location" value={form.location} onChange={(event) => setForm({ ...form, location: event.target.value })} />
          <textarea className="input min-h-28" placeholder="Description" value={form.description} onChange={(event) => setForm({ ...form, description: event.target.value })} />
        </div>
        {error && <p className="mt-3 text-sm text-rose-600">{error}</p>}
        <button className="btn-primary mt-5 w-full">
          <Plus size={17} />
          Create project
        </button>
      </form>
      <section>
        <h2 className="mb-4 text-lg font-bold text-slate-950 dark:text-white">All projects</h2>
        <div className="grid gap-4 md:grid-cols-2">
          {projects.map((project) => (
            <ProjectCard key={project.id} project={project} />
          ))}
        </div>
      </section>
    </div>
  );
}
