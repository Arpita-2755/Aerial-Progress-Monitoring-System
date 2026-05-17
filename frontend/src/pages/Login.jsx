import { Building2, LogIn } from "lucide-react";
import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";

import { useAuth } from "../context/AuthContext";

export default function Login() {
  const { login } = useAuth();
  const navigate = useNavigate();
  const [email, setEmail] = useState("demo@construct.ai");
  const [password, setPassword] = useState("password123");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  const submit = async (event) => {
    event.preventDefault();
    setBusy(true);
    setError("");
    try {
      await login(email, password);
      navigate("/");
    } catch (err) {
      setError(err.response?.data?.error || "Login failed");
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="app-shell flex min-h-screen items-center justify-center px-4 py-10">
      <div className="grid w-full max-w-5xl overflow-hidden rounded-lg border border-slate-200 bg-white shadow-soft dark:border-slate-800 dark:bg-slate-900 md:grid-cols-[1.05fr_0.95fr]">
        <div className="relative min-h-[520px] bg-slate-950 p-8 text-white">
          <div className="absolute inset-0 opacity-60" style={{ background: "linear-gradient(135deg, #0f766e 0%, #0f172a 54%, #111827 100%)" }} />
          <div className="relative z-10 flex h-full flex-col justify-between">
            <div className="flex items-center gap-3">
              <div className="flex h-12 w-12 items-center justify-center rounded-lg bg-white/12">
                <Building2 size={25} />
              </div>
              <div>
                <div className="text-sm font-bold uppercase tracking-[0.22em] text-teal-100">APMS</div>
                <div className="text-sm text-slate-300">Drone intelligence for construction sites</div>
              </div>
            </div>
            <div>
              <h1 className="max-w-md text-4xl font-bold leading-tight">Aerial Progress Monitoring System</h1>
              <p className="mt-4 max-w-md text-base leading-7 text-slate-200">
                Compare drone surveys, detect structural changes, estimate completion, and produce progress-ready reports.
              </p>
            </div>
            <div className="grid grid-cols-3 gap-3 text-sm">
              {["SSIM", "OpenCV", "Flask + React"].map((item) => (
                <div key={item} className="rounded-md border border-white/15 bg-white/10 px-3 py-2 text-center">
                  {item}
                </div>
              ))}
            </div>
          </div>
        </div>
        <form onSubmit={submit} className="p-8 sm:p-10">
          <h2 className="text-2xl font-bold text-slate-950 dark:text-white">Sign in</h2>
          <p className="mt-2 text-sm text-slate-500 dark:text-slate-400">Use the seeded demo account or your own registered profile.</p>
          <div className="mt-7 space-y-4">
            <label className="block">
              <span className="mb-1 block text-sm font-medium">Email</span>
              <input className="input" value={email} onChange={(event) => setEmail(event.target.value)} type="email" />
            </label>
            <label className="block">
              <span className="mb-1 block text-sm font-medium">Password</span>
              <input className="input" value={password} onChange={(event) => setPassword(event.target.value)} type="password" />
            </label>
          </div>
          {error && <p className="mt-4 text-sm text-rose-600">{error}</p>}
          <button className="btn-primary mt-6 w-full" disabled={busy}>
            <LogIn size={17} />
            {busy ? "Signing in..." : "Sign in"}
          </button>
          <p className="mt-5 text-center text-sm text-slate-500 dark:text-slate-400">
            Need an account? <Link className="font-semibold text-teal-700 dark:text-teal-300" to="/register">Create one</Link>
          </p>
          <div className="mt-6 rounded-lg bg-slate-50 p-4 text-sm text-slate-600 dark:bg-slate-950 dark:text-slate-300">
            Admin login: admin@construct.ai / admin123
          </div>
        </form>
      </div>
    </div>
  );
}
