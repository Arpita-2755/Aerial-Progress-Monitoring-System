export default function StatCard({ icon: Icon, label, value, detail, accent = "teal" }) {
  const colors = {
    teal: "bg-teal-50 text-teal-700 dark:bg-teal-500/12 dark:text-teal-200",
    blue: "bg-sky-50 text-sky-700 dark:bg-sky-500/12 dark:text-sky-200",
    amber: "bg-amber-50 text-amber-700 dark:bg-amber-500/12 dark:text-amber-200",
    rose: "bg-rose-50 text-rose-700 dark:bg-rose-500/12 dark:text-rose-200",
  };

  return (
    <div className="panel">
      <div className="flex items-center justify-between gap-4">
        <div>
          <p className="text-sm text-slate-500 dark:text-slate-400">{label}</p>
          <p className="mt-2 text-3xl font-bold text-slate-950 dark:text-white">{value}</p>
        </div>
        {Icon && (
          <div className={`flex h-12 w-12 items-center justify-center rounded-lg ${colors[accent]}`}>
            <Icon size={23} />
          </div>
        )}
      </div>
      {detail && <p className="mt-3 text-sm text-slate-500 dark:text-slate-400">{detail}</p>}
    </div>
  );
}
