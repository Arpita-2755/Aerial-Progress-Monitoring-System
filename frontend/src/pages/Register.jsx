import { UserPlus } from "lucide-react";
import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";

import { useAuth } from "../context/AuthContext";

export default function Register() {
  const { register } = useAuth();
  const navigate = useNavigate();
  const [payload, setPayload] = useState({ name: "", email: "", password: "" });
  const [error, setError] = useState("");

  const submit = async (event) => {
    event.preventDefault();
    setError("");
    try {
      await register(payload);
      navigate("/");
    } catch (err) {
      setError(err.response?.data?.error || "Registration failed");
    }
  };

  return (
    <div className="app-shell flex min-h-screen items-center justify-center px-4 py-10">
      <form onSubmit={submit} className="w-full max-w-md rounded-lg border border-slate-200 bg-white p-8 shadow-soft dark:border-slate-800 dark:bg-slate-900">
        <h1 className="text-2xl font-bold text-slate-950 dark:text-white">Create account</h1>
        <p className="mt-2 text-sm text-slate-500 dark:text-slate-400">Register a project engineer profile.</p>
        <div className="mt-6 space-y-4">
          <input className="input" placeholder="Full name" value={payload.name} onChange={(event) => setPayload({ ...payload, name: event.target.value })} />
          <input className="input" placeholder="Email" type="email" value={payload.email} onChange={(event) => setPayload({ ...payload, email: event.target.value })} />
          <input className="input" placeholder="Password" type="password" value={payload.password} onChange={(event) => setPayload({ ...payload, password: event.target.value })} />
        </div>
        {error && <p className="mt-4 text-sm text-rose-600">{error}</p>}
        <button className="btn-primary mt-6 w-full">
          <UserPlus size={17} />
          Register
        </button>
        <p className="mt-5 text-center text-sm text-slate-500 dark:text-slate-400">
          Already registered? <Link className="font-semibold text-teal-700 dark:text-teal-300" to="/login">Sign in</Link>
        </p>
      </form>
    </div>
  );
}
