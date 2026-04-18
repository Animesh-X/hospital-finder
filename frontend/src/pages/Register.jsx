import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import toast from "react-hot-toast";

import { loginUser, registerUser } from "../api/auth";
import { useAuth } from "../context/AuthContext";

export default function Register() {
  const [form, setForm] = useState({
    name: "",
    email: "",
    password: "",
    role: "PATIENT"
  });
  const [loading, setLoading] = useState(false);
  const navigate = useNavigate();
  const { setAuthData } = useAuth();

  async function handleSubmit(event) {
    event.preventDefault();
    try {
      setLoading(true);
      await registerUser(form);
      const loginResponse = await loginUser({ email: form.email, password: form.password });
      setAuthData(loginResponse.data);
      toast.success("Account created successfully");
      navigate(form.role === "ADMIN" ? "/admin" : "/");
    } catch (error) {
      toast.error(error.response?.data?.message || "Unable to register");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="mx-auto flex min-h-[calc(100vh-72px)] max-w-md items-center px-4 py-12">
      <form onSubmit={handleSubmit} className="w-full rounded-[2rem] border border-ink/10 bg-white/85 p-8 shadow-sm">
        <p className="text-sm font-semibold uppercase tracking-[0.2em] text-brand">Create Account</p>
        <h1 className="mt-3 text-3xl font-semibold text-ink">Register as patient or admin</h1>

        <div className="mt-6 grid gap-4">
          <input
            className="rounded-2xl border border-ink/10 px-4 py-3 outline-none"
            placeholder="Full name"
            value={form.name}
            onChange={(event) => setForm((current) => ({ ...current, name: event.target.value }))}
          />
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
          <select
            className="rounded-2xl border border-ink/10 px-4 py-3 outline-none"
            value={form.role}
            onChange={(event) => setForm((current) => ({ ...current, role: event.target.value }))}
          >
            <option value="PATIENT">Citizen / Patient</option>
            <option value="ADMIN">Hospital / Admin</option>
          </select>
        </div>

        <button type="submit" className="mt-6 w-full rounded-full bg-brand px-5 py-3 font-semibold text-white">
          {loading ? "Creating account..." : "Register"}
        </button>

        <p className="mt-4 text-sm text-ink/70">
          Already have an account?{" "}
          <Link to="/login" className="font-semibold text-brand">
            Login here
          </Link>
        </p>
      </form>
    </div>
  );
}
