export default function ProgressBar({ value }) {
  const safe = Math.max(0, Math.min(Number(value) || 0, 100));
  return (
    <div className="h-2.5 rounded-full bg-slate-200 dark:bg-slate-800">
      <div
        className="h-2.5 rounded-full bg-gradient-to-r from-teal-500 to-sky-500 transition-all"
        style={{ width: `${safe}%` }}
      />
    </div>
  );
}
