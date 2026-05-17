import { Download, FileText } from "lucide-react";
import { useEffect, useState } from "react";

import { api, assetUrl } from "../api/client";

export default function Reports() {
  const [projects, setProjects] = useState([]);
  const [busy, setBusy] = useState(null);
  const [reports, setReports] = useState([]);

  useEffect(() => {
    api.get("/api/projects").then((response) => setProjects(response.data.projects));
  }, []);

  const generate = async (project) => {
    setBusy(project.id);
    const response = await api.post(`/api/reports/project/${project.id}`);
    setReports((items) => [{ project: project.name, ...response.data }, ...items]);
    setBusy(null);
  };

  return (
    <div className="grid gap-6 xl:grid-cols-[1fr_0.8fr]" data-testid="reports-page">
      <section className="panel">
        <h2 className="flex items-center gap-2 text-lg font-bold text-slate-950 dark:text-white">
          <FileText size={20} />
          Progress report generation
        </h2>
        <div className="mt-5 divide-y divide-slate-200 dark:divide-slate-800">
          {projects.map((project) => (
            <div key={project.id} className="flex flex-col gap-3 py-4 sm:flex-row sm:items-center sm:justify-between">
              <div>
                <div className="font-semibold">{project.name}</div>
                <div className="text-sm text-slate-500 dark:text-slate-400">{project.latest_completion}% complete, {project.image_count} images</div>
              </div>
              <button className="btn-primary" onClick={() => generate(project)} disabled={busy === project.id}>
                <Download size={17} />
                {busy === project.id ? "Generating..." : "Generate PDF"}
              </button>
            </div>
          ))}
        </div>
      </section>
      <section className="panel">
        <h2 className="text-lg font-bold text-slate-950 dark:text-white">Generated reports</h2>
        <div className="mt-4 space-y-3">
          {reports.map((report) => (
            <a key={report.filename} href={assetUrl(report.report_url)} target="_blank" rel="noreferrer" className="block rounded-lg border border-slate-200 p-3 transition hover:bg-slate-50 dark:border-slate-800 dark:hover:bg-slate-950">
              <div className="font-semibold">{report.project}</div>
              <div className="text-sm text-teal-700 dark:text-teal-300">{report.filename}</div>
            </a>
          ))}
          {!reports.length && <p className="text-sm text-slate-500 dark:text-slate-400">Generated PDFs will appear here during the session.</p>}
        </div>
      </section>
    </div>
  );
}
