import { UploadCloud } from "lucide-react";
import { useEffect, useState } from "react";
import { Link } from "react-router-dom";

import { api } from "../api/client";
import ImageUploader from "../components/ImageUploader";

export default function Upload() {
  const [projects, setProjects] = useState([]);
  const [selected, setSelected] = useState("");
  const [uploaded, setUploaded] = useState(null);

  useEffect(() => {
    api.get("/api/projects").then((response) => {
      setProjects(response.data.projects);
      if (response.data.projects[0]) setSelected(String(response.data.projects[0].id));
    });
  }, []);

  return (
    <div className="grid gap-6 xl:grid-cols-[0.75fr_1.25fr]" data-testid="upload-page">
      <section className="panel">
        <UploadCloud className="text-teal-700 dark:text-teal-300" size={28} />
        <h2 className="mt-3 text-lg font-bold text-slate-950 dark:text-white">Upload survey imagery</h2>
        <p className="mt-2 text-sm leading-6 text-slate-600 dark:text-slate-300">
          Select a project and upload JPG, PNG, or ZIP files. Each image is analyzed immediately and added to the timeline.
        </p>
        <label className="mt-5 block">
          <span className="mb-1 block text-sm font-medium">Project</span>
          <select className="input" value={selected} onChange={(event) => setSelected(event.target.value)}>
            {projects.map((project) => (
              <option key={project.id} value={project.id}>
                {project.name}
              </option>
            ))}
          </select>
        </label>
        {!projects.length && (
          <Link to="/projects" className="btn-primary mt-5">
            Create project
          </Link>
        )}
      </section>
      <div>
        {selected && <ImageUploader projectId={selected} onUploaded={setUploaded} />}
        {uploaded && (
          <div className="panel mt-5">
            <h3 className="font-bold text-slate-950 dark:text-white">Upload processed</h3>
            <p className="mt-2 text-sm text-slate-500 dark:text-slate-400">{uploaded.images.length} image(s) analyzed and added to the project timeline.</p>
          </div>
        )}
      </div>
    </div>
  );
}
