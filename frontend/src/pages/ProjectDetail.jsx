import { ArrowLeftRight, Calendar, Download, Image as ImageIcon, Sparkles } from "lucide-react";
import { useEffect, useMemo, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { CartesianGrid, Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";

import { api, assetUrl } from "../api/client";
import ImageUploader from "../components/ImageUploader";
import ProgressBar from "../components/ProgressBar";

export default function ProjectDetail() {
  const { projectId } = useParams();
  const [project, setProject] = useState(null);
  const [analytics, setAnalytics] = useState(null);
  const [sourceId, setSourceId] = useState("");
  const [targetId, setTargetId] = useState("");
  const [comparison, setComparison] = useState(null);
  const [busy, setBusy] = useState(false);

  const load = () =>
    api.get(`/api/projects/${projectId}`).then((response) => {
      setProject(response.data.project);
      setAnalytics(response.data.analytics);
      const images = response.data.project.images || [];
      if (images.length >= 2) {
        setSourceId(String(images[0].id));
        setTargetId(String(images[images.length - 1].id));
      }
    });

  useEffect(() => {
    load();
  }, [projectId]);

  const images = project?.images || [];
  const selectedImages = useMemo(() => {
    const source = images.find((image) => String(image.id) === String(sourceId));
    const target = images.find((image) => String(image.id) === String(targetId));
    return { source, target };
  }, [images, sourceId, targetId]);

  const compare = async () => {
    setBusy(true);
    const response = await api.post(`/api/projects/${projectId}/compare`, {
      source_image_id: Number(sourceId),
      target_image_id: Number(targetId),
    });
    setComparison(response.data.comparison);
    setBusy(false);
  };

  const report = async () => {
    const response = await api.post(`/api/reports/project/${projectId}`);
    window.open(assetUrl(response.data.report_url), "_blank");
  };

  if (!project) return <div className="text-slate-500">Loading project...</div>;

  return (
    <div className="space-y-6" data-testid="project-detail-page">
      <section className="panel">
        <div className="flex flex-col gap-4 lg:flex-row lg:items-start lg:justify-between">
          <div>
            <p className="text-sm font-semibold uppercase tracking-[0.18em] text-teal-700 dark:text-teal-300">Project workspace</p>
            <h2 className="mt-1 text-2xl font-bold text-slate-950 dark:text-white">{project.name}</h2>
            <p className="mt-2 max-w-3xl text-sm leading-6 text-slate-600 dark:text-slate-300">{project.description}</p>
            <p className="mt-2 flex items-center gap-2 text-sm text-slate-500 dark:text-slate-400">
              <Calendar size={16} />
              {project.location}
            </p>
          </div>
          <button className="btn-secondary" onClick={report}>
            <Download size={17} />
            PDF report
          </button>
        </div>
        <div className="mt-6 max-w-xl">
          <div className="mb-2 flex justify-between text-sm">
            <span>Latest completion</span>
            <span className="font-bold text-teal-700 dark:text-teal-300">{project.latest_completion}%</span>
          </div>
          <ProgressBar value={project.latest_completion} />
        </div>
      </section>

      <section className="grid gap-6 xl:grid-cols-[0.8fr_1.2fr]">
        <ImageUploader projectId={project.id} onUploaded={load} />
        <div className="panel">
          <h3 className="font-bold text-slate-950 dark:text-white">Completion timeline</h3>
          <div className="mt-4 h-64">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={analytics?.trend || []}>
                <CartesianGrid strokeDasharray="3 3" stroke="#94a3b8" opacity={0.25} />
                <XAxis dataKey="date" tick={{ fontSize: 12 }} />
                <YAxis domain={[0, 100]} tick={{ fontSize: 12 }} />
                <Tooltip />
                <Line type="monotone" dataKey="completion" stroke="#0f766e" strokeWidth={2.5} dot={{ r: 4 }} />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </div>
      </section>

      <section className="panel" data-testid="comparison-panel">
        <div className="flex flex-col gap-4 lg:flex-row lg:items-center lg:justify-between">
          <div>
            <h3 className="flex items-center gap-2 font-bold text-slate-950 dark:text-white">
              <ArrowLeftRight size={19} />
              Timeline comparison
            </h3>
            <p className="mt-1 text-sm text-slate-500 dark:text-slate-400">Select two survey dates to detect structural change.</p>
          </div>
          <button className="btn-primary" onClick={compare} disabled={busy || !sourceId || !targetId || sourceId === targetId}>
            <Sparkles size={17} />
            {busy ? "Analyzing..." : "Compare"}
          </button>
        </div>
        <div className="mt-5 grid gap-4 md:grid-cols-2">
          <select className="input" value={sourceId} onChange={(event) => setSourceId(event.target.value)} aria-label="Source image">
            {images.map((image) => (
              <option key={image.id} value={image.id}>
                {image.capture_date} - {image.completion_percent}%
              </option>
            ))}
          </select>
          <select className="input" value={targetId} onChange={(event) => setTargetId(event.target.value)} aria-label="Target image">
            {images.map((image) => (
              <option key={image.id} value={image.id}>
                {image.capture_date} - {image.completion_percent}%
              </option>
            ))}
          </select>
        </div>
        <div className="mt-5 grid gap-4 lg:grid-cols-3">
          {selectedImages.source && <TimelineImage title="Source" image={selectedImages.source} />}
          {selectedImages.target && <TimelineImage title="Target" image={selectedImages.target} />}
          {comparison && (
            <div className="rounded-lg border border-slate-200 bg-slate-50 p-3 dark:border-slate-800 dark:bg-slate-950">
              <img className="h-56 w-full rounded-md object-cover" src={assetUrl(comparison.highlight_url)} alt="Highlighted changed areas" />
              <div className="mt-3 grid grid-cols-3 gap-2 text-center text-xs">
                <Metric label="SSIM" value={comparison.ssim_score} />
                <Metric label="Changed" value={`${comparison.changed_area_percent}%`} />
                <Metric label="Delta" value={`${comparison.completion_delta}%`} />
              </div>
            </div>
          )}
        </div>
      </section>

      <section className="panel">
        <h3 className="flex items-center gap-2 font-bold text-slate-950 dark:text-white">
          <ImageIcon size={19} />
          Uploaded timeline
        </h3>
        <div className="mt-4 grid gap-4 md:grid-cols-2 xl:grid-cols-4">
          {images.map((image) => (
            <TimelineImage key={image.id} image={image} title={image.capture_date} />
          ))}
        </div>
      </section>
    </div>
  );
}

function TimelineImage({ image, title }) {
  return (
    <div className="rounded-lg border border-slate-200 bg-slate-50 p-3 dark:border-slate-800 dark:bg-slate-950">
      <img className="h-44 w-full rounded-md object-cover" src={assetUrl(image.thumbnail_url || image.file_url)} alt={title} />
      <div className="mt-3 flex items-center justify-between gap-3">
        <div>
          <div className="text-sm font-semibold">{title}</div>
          <div className="text-xs text-slate-500 dark:text-slate-400">{image.description || "Aerial survey"}</div>
        </div>
        <div className="text-sm font-bold text-teal-700 dark:text-teal-300">{image.completion_percent}%</div>
      </div>
    </div>
  );
}

function Metric({ label, value }) {
  return (
    <div className="rounded-md bg-white p-2 dark:bg-slate-900">
      <div className="font-bold text-slate-950 dark:text-white">{value}</div>
      <div className="text-slate-500 dark:text-slate-400">{label}</div>
    </div>
  );
}
