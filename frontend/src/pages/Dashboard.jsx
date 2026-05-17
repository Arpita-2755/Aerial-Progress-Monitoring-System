import { Activity, Building2, Clock, Image, TrendingUp } from "lucide-react";
import { useEffect, useMemo, useState } from "react";
import { Area, AreaChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";

import { api } from "../api/client";
import ProjectCard from "../components/ProjectCard";
import StatCard from "../components/StatCard";

export default function Dashboard() {
  const [projects, setProjects] = useState([]);
  const [analytics, setAnalytics] = useState({});

  useEffect(() => {
    api.get("/api/projects").then(async (response) => {
      const rows = response.data.projects;
      setProjects(rows);
      const pairs = await Promise.all(rows.map((project) => api.get(`/api/projects/${project.id}/analytics`).then((item) => [project.id, item.data])));
      setAnalytics(Object.fromEntries(pairs));
    });
  }, []);

  const totals = useMemo(() => {
    const imageCount = projects.reduce((sum, project) => sum + project.image_count, 0);
    const avg = projects.length ? projects.reduce((sum, project) => sum + project.latest_completion, 0) / projects.length : 0;
    const trend = projects.flatMap((project) => analytics[project.id]?.trend || []);
    return { imageCount, avg: avg.toFixed(1), trend };
  }, [projects, analytics]);

  return (
    <div className="space-y-6">
      <section className="grid gap-4 md:grid-cols-2 xl:grid-cols-4">
        <StatCard icon={Building2} label="Active projects" value={projects.length} detail="Tracked construction workspaces" />
        <StatCard icon={Image} label="Uploaded images" value={totals.imageCount} detail="Drone timeline records" accent="blue" />
        <StatCard icon={TrendingUp} label="Average completion" value={`${totals.avg}%`} detail="Across active projects" accent="amber" />
        <StatCard icon={Activity} label="Vision pipeline" value="Online" detail="SSIM, masks, contours, reports" accent="rose" />
      </section>

      <section className="grid gap-6 xl:grid-cols-[1.2fr_0.8fr]">
        <div className="panel">
          <div className="mb-4 flex items-center justify-between">
            <div>
              <h2 className="text-lg font-bold text-slate-950 dark:text-white">Portfolio completion trend</h2>
              <p className="text-sm text-slate-500 dark:text-slate-400">Timeline points from uploaded aerial surveys</p>
            </div>
            <Clock className="text-slate-400" size={20} />
          </div>
          <div className="h-72">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={totals.trend}>
                <defs>
                  <linearGradient id="completion" x1="0" x2="0" y1="0" y2="1">
                    <stop offset="5%" stopColor="#0f766e" stopOpacity={0.42} />
                    <stop offset="95%" stopColor="#0f766e" stopOpacity={0.02} />
                  </linearGradient>
                </defs>
                <CartesianGrid strokeDasharray="3 3" stroke="#94a3b8" opacity={0.25} />
                <XAxis dataKey="date" tick={{ fontSize: 12 }} />
                <YAxis domain={[0, 100]} tick={{ fontSize: 12 }} />
                <Tooltip />
                <Area type="monotone" dataKey="completion" stroke="#0f766e" fill="url(#completion)" strokeWidth={2.4} />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </div>
        <div className="panel">
          <h2 className="text-lg font-bold text-slate-950 dark:text-white">Recent projects</h2>
          <div className="mt-4 space-y-3">
            {projects.slice(0, 4).map((project) => (
              <div key={project.id} className="rounded-lg border border-slate-200 p-3 dark:border-slate-800">
                <div className="font-semibold">{project.name}</div>
                <div className="mt-1 text-sm text-slate-500 dark:text-slate-400">{project.latest_completion}% complete</div>
              </div>
            ))}
            {!projects.length && <p className="text-sm text-slate-500">Create a project to start monitoring progress.</p>}
          </div>
        </div>
      </section>

      <section>
        <div className="mb-3 flex items-center justify-between">
          <h2 className="text-lg font-bold text-slate-950 dark:text-white">Project workspaces</h2>
        </div>
        <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-3">
          {projects.map((project) => (
            <ProjectCard key={project.id} project={project} />
          ))}
        </div>
      </section>
    </div>
  );
}
