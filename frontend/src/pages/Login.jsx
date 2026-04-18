import { useState } from "react";
import { Link, useLocation, useNavigate } from "react-router-dom";
import toast from "react-hot-toast";

import { loginUser } from "../api/auth";
import { useAuth } from "../context/AuthContext";

export default function Login() {
  const [form, setForm] = useState({ email: "", password: "" });
  const [loading, setLoading] = useState(false);
  const { setAuthData } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();

  async function handleSubmit(event) {
    event.preventDefault();
    try {
      setLoading(true);
      const response = await loginUser(form);
      setAuthData(response.data);
      toast.success("Logged in successfully");
      navigate(location.state?.from?.pathname || "/");
    } catch (error) {
      toast.error(error.response?.data?.message || "Unable to login");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="mx-auto flex min-h-[calc(100vh-72px)] max-w-md items-center px-4 py-12">
      <form onSubmit={handleSubmit} className="w-full rounded-[2rem] border border-ink/10 bg-white/85 p-8 shadow-sm">
        <p className="text-sm font-semibold uppercase tracking-[0.2em] text-brand">Welcome Back</p>
        <h1 className="mt-3 text-3xl font-semibold text-ink">Login to continue</h1>

        <div className="mt-6 grid gap-4">
          <input
            type="email"
            className="rounded-2xl border border-ink/10 px-4 py-3 outline-none"
            placeholder="Email"
            value={form.email}
            onChange={(event) => setForm((current) => ({ ...current, email: event.target.value }))}
          />
          <input
            type="password"
            className="rounded-2xl border border-ink/10 px-4 py-3 outline-none"
            placeholder="Password"
            value={form.password}
            onChange={(event) => setForm((current) => ({ ...current, password: event.target.value }))}
          />
        </div>

        <button type="submit" className="mt-6 w-full rounded-full bg-brand px-5 py-3 font-semibold text-white">
          {loading ? "Logging in..." : "Login"}
        </button>

        <p className="mt-4 text-sm text-ink/70">
          Need an account?{" "}
          <Link to="/register" className="font-semibold text-brand">
            Register here
          </Link>
        </p>
      </form>
    </div>
  );
}
