import { UploadCloud } from "lucide-react";
import { useState } from "react";

import { api } from "../api/client";

export default function ImageUploader({ projectId, onUploaded }) {
  const [files, setFiles] = useState([]);
  const [captureDate, setCaptureDate] = useState(new Date().toISOString().slice(0, 10));
  const [description, setDescription] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");

  const upload = async (event) => {
    event.preventDefault();
    if (!files.length || !projectId) return;
    setBusy(true);
    setError("");
    const form = new FormData();
    files.forEach((file) => form.append("files", file));
    form.append("capture_date", captureDate);
    form.append("description", description);
    try {
      const response = await api.post(`/api/projects/${projectId}/upload`, form);
      setFiles([]);
      setDescription("");
      onUploaded?.(response.data);
    } catch (err) {
      setError(err.response?.data?.error || "Upload failed");
    } finally {
      setBusy(false);
    }
  };

  return (
    <form onSubmit={upload} className="panel">
      <div className="flex items-center gap-3">
        <div className="flex h-11 w-11 items-center justify-center rounded-lg bg-teal-50 text-teal-700 dark:bg-teal-500/12 dark:text-teal-200">
          <UploadCloud size={21} />
        </div>
        <div>
          <h3 className="font-bold text-slate-950 dark:text-white">Upload aerial survey</h3>
          <p className="text-sm text-slate-500 dark:text-slate-400">JPG, PNG, or ZIP folder</p>
        </div>
      </div>
      <div className="mt-5 grid gap-4 md:grid-cols-2">
        <label className="block">
          <span className="mb-1 block text-sm font-medium text-slate-600 dark:text-slate-300">Survey date</span>
          <input className="input" type="date" value={captureDate} onChange={(event) => setCaptureDate(event.target.value)} />
        </label>
        <label className="block">
          <span className="mb-1 block text-sm font-medium text-slate-600 dark:text-slate-300">Description</span>
          <input className="input" value={description} onChange={(event) => setDescription(event.target.value)} placeholder="Drone pass, stage, or note" />
        </label>
      </div>
      <label className="mt-4 flex cursor-pointer flex-col items-center justify-center rounded-lg border border-dashed border-slate-300 bg-slate-50 px-4 py-7 text-center transition hover:border-teal-400 dark:border-slate-700 dark:bg-slate-950">
        <UploadCloud size={28} className="text-teal-600" />
        <span className="mt-2 text-sm font-semibold text-slate-700 dark:text-slate-200">
          {files.length ? `${files.length} file(s) selected` : "Choose images or a ZIP archive"}
        </span>
        <input
          className="hidden"
          type="file"
          accept=".jpg,.jpeg,.png,.zip"
          multiple
          onChange={(event) => setFiles(Array.from(event.target.files || []))}
        />
      </label>
      {error && <p className="mt-3 text-sm text-rose-600">{error}</p>}
      <button className="btn-primary mt-4 w-full" disabled={busy || !files.length}>
        <UploadCloud size={17} />
        {busy ? "Processing..." : "Upload and analyze"}
      </button>
    </form>
  );
}
