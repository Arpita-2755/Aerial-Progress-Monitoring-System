import { BarChart3, CalendarClock, TrendingUp } from "lucide-react";
import { useEffect, useMemo, useState } from "react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

import { api } from "../api/client";
import StatCard from "../components/StatCard";

export default function Analytics() {
  const [projects, setProjects] = useState([]);
  const [analytics, setAnalytics] = useState({});

  useEffect(() => {
    api.get("/api/projects").then(async (response) => {
      const rows = response.data.projects;
      setProjects(rows);
      const loaded = await Promise.all(rows.map((project) => api.get(`/api/projects/${project.id}/analytics`).then((item) => [project.id, item.data])));
      setAnalytics(Object.fromEntries(loaded));
    });
  }, []);

  const chartData = useMemo(
    () =>
      projects.map((project) => ({
        name: project.name.length > 18 ? `${project.name.slice(0, 18)}...` : project.name,
        completion: project.latest_completion,
        images: project.image_count,
      })),
    [projects],
  );

  const trend = useMemo(() => projects.flatMap((project) => analytics[project.id]?.trend?.map((point) => ({ ...point, project: project.name })) || []), [projects, analytics]);
  const avgCompletion = projects.length ? (projects.reduce((sum, project) => sum + project.latest_completion, 0) / projects.length).toFixed(1) : "0.0";

  return (
    <div className="space-y-6" data-testid="analytics-page">
      <section className="grid gap-4 md:grid-cols-3">
        <StatCard icon={BarChart3} label="Portfolio average" value={`${avgCompletion}%`} detail="Mean completion across projects" />
        <StatCard icon={TrendingUp} label="Best progress" value={`${Math.max(0, ...projects.map((project) => project.latest_completion)).toFixed(1)}%`} detail="Highest tracked project" accent="blue" />
        <StatCard icon={CalendarClock} label="Forecast horizon" value="8 weeks" detail="Linear trend projection" accent="amber" />
      </section>

      <section className="grid gap-6 xl:grid-cols-2">
        <div className="panel">
          <h2 className="text-lg font-bold text-slate-950 dark:text-white">Completion by project</h2>
          <div className="mt-4 h-80">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={chartData}>
                <CartesianGrid strokeDasharray="3 3" stroke="#94a3b8" opacity={0.25} />
                <XAxis dataKey="name" tick={{ fontSize: 12 }} />
                <YAxis domain={[0, 100]} tick={{ fontSize: 12 }} />
                <Tooltip />
                <Bar dataKey="completion" fill="#0f766e" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
        <div className="panel">
          <h2 className="text-lg font-bold text-slate-950 dark:text-white">Timeline chart</h2>
          <div className="mt-4 h-80">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={trend}>
                <CartesianGrid strokeDasharray="3 3" stroke="#94a3b8" opacity={0.25} />
                <XAxis dataKey="date" tick={{ fontSize: 12 }} />
                <YAxis domain={[0, 100]} tick={{ fontSize: 12 }} />
                <Tooltip />
                <Line type="monotone" dataKey="completion" stroke="#0ea5e9" strokeWidth={2.4} />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </div>
      </section>

      <section className="panel">
        <h2 className="text-lg font-bold text-slate-950 dark:text-white">Forecast summary</h2>
        <div className="mt-4 grid gap-4 md:grid-cols-2 xl:grid-cols-3">
          {projects.map((project) => {
            const forecast = analytics[project.id]?.forecast || [];
            const final = forecast[forecast.length - 1]?.completion ?? project.latest_completion;
            return (
              <div key={project.id} className="rounded-lg border border-slate-200 p-4 dark:border-slate-800">
                <div className="font-semibold">{project.name}</div>
                <div className="mt-2 text-2xl font-bold text-teal-700 dark:text-teal-300">{final}%</div>
                <div className="text-sm text-slate-500 dark:text-slate-400">Projected completion after 8 weeks</div>
              </div>
            );
          })}
        </div>
      </section>
    </div>
  );
}
