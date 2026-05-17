import { ArrowRight, CalendarDays, MapPin } from "lucide-react";
import { Link } from "react-router-dom";

import ProgressBar from "./ProgressBar";

export default function ProjectCard({ project }) {
  return (
    <Link to={`/projects/${project.id}`} className="panel block transition hover:-translate-y-0.5 hover:shadow-soft">
      <div className="flex items-start justify-between gap-4">
        <div>
          <h3 className="text-lg font-bold text-slate-950 dark:text-white">{project.name}</h3>
          <p className="mt-1 flex items-center gap-2 text-sm text-slate-500 dark:text-slate-400">
            <MapPin size={15} />
            {project.location}
          </p>
        </div>
        <ArrowRight size={18} className="text-slate-400" />
      </div>
      <p className="mt-4 line-clamp-2 text-sm text-slate-600 dark:text-slate-300">{project.description}</p>
      <div className="mt-5">
        <div className="mb-2 flex items-center justify-between text-sm">
          <span className="font-medium text-slate-600 dark:text-slate-300">Completion</span>
          <span className="font-bold text-teal-700 dark:text-teal-300">{project.latest_completion}%</span>
        </div>
        <ProgressBar value={project.latest_completion} />
      </div>
      <div className="mt-4 flex items-center justify-between text-xs text-slate-500 dark:text-slate-400">
        <span>{project.image_count} aerial images</span>
        <span className="inline-flex items-center gap-1">
          <CalendarDays size={14} />
          {new Date(project.updated_at).toLocaleDateString()}
        </span>
      </div>
    </Link>
  );
}
