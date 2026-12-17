import React, { useState } from "react";
import { useNavigate } from "react-router-dom";
import { useAuth } from "../../permissions/rbac";
import { extractErrorMessage } from "../../api/client";
import { Button } from "../../components/ui";

const DEMO_ACCOUNTS = [
  { role: "Super Admin", email: "superadmin@eduroute.local" },
  { role: "School Admin", email: "admin@oakridge.local" },
  { role: "Transport Manager", email: "manager@oakridge.local" },
  { role: "Driver", email: "driver1@oakridge.local" },
  { role: "Bus Attendant", email: "attendant1@oakridge.local" },
  { role: "Accountant", email: "accountant@oakridge.local" },
  { role: "Parent / Guardian", email: "parent1@oakridge.local" },
];

export const LoginPage: React.FC = () => {
  const { login } = useAuth();
  const navigate = useNavigate();
  const [email, setEmail] = useState("admin@oakridge.local");
  const [password, setPassword] = useState("EduRoute@2026!");
  const [error, setError] = useState("");
  const [submitting, setSubmitting] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError("");
    setSubmitting(true);
    try {
      await login(email, password);
      navigate("/");
    } catch (err) {
      setError(extractErrorMessage(err));
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="min-h-screen bg-canvas flex flex-col justify-center items-center p-4">
      <div className="w-full max-w-4xl grid grid-cols-1 md:grid-cols-5 bg-surface border border-border rounded overflow-hidden">
        <div className="md:col-span-3 p-8">
          <div className="flex items-center gap-2.5 mb-6">
            <div className="w-9 h-9 rounded bg-brand-500 text-white font-bold flex items-center justify-center">
              ER
            </div>
            <div>
              <h1 className="text-lg font-semibold text-ink leading-tight">
                EduRoute
              </h1>
              <p className="text-xs text-muted">
                School Transport Management System
              </p>
            </div>
          </div>

          <h2 className="text-base font-semibold text-ink mb-1">
            Sign in to your account
          </h2>
          <p className="text-xs text-muted mb-6">
            Access is governed by your school role and assigned permissions.
          </p>

          {error && (
            <div className="mb-4 p-3 rounded border border-red-200 bg-red-50 text-xs text-red-700">
              {error}
            </div>
          )}

          <form onSubmit={handleSubmit} className="space-y-4">
            <div>
              <label
                className="block text-xs font-medium text-ink mb-1"
                htmlFor="login-email"
              >
                Email address
              </label>
              <input
                id="login-email"
                type="email"
                required
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                className="w-full px-3 py-2 text-sm border border-border rounded bg-surface"
                placeholder="you@school.edu"
              />
            </div>

            <div>
              <label
                className="block text-xs font-medium text-ink mb-1"
                htmlFor="login-password"
              >
                Password
              </label>
              <input
                id="login-password"
                type="password"
                required
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                className="w-full px-3 py-2 text-sm border border-border rounded bg-surface"
              />
            </div>

            <Button type="submit" disabled={submitting} className="w-full">
              {submitting ? "Signing in..." : "Sign in"}
            </Button>
          </form>
        </div>

        <div className="md:col-span-2 bg-sidebar text-stone-200 p-6 flex flex-col justify-between">
          <div>
            <h3 className="text-xs font-semibold uppercase tracking-wider text-stone-400 mb-3">
              Demo Accounts
            </h3>
            <p className="text-xs text-stone-400 mb-3">
              Shared password for local testing:{" "}
              <code className="text-white">EduRoute@2026!</code>
            </p>
            <div className="space-y-1.5">
              {DEMO_ACCOUNTS.map((acc) => (
                <button
                  key={acc.email}
                  type="button"
                  onClick={() => {
                    setEmail(acc.email);
                    setPassword("EduRoute@2026!");
                  }}
                  className="w-full text-left px-2.5 py-1.5 rounded hover:bg-sidebar-hover border border-white/10 transition-colors"
                >
                  <div className="text-xs font-medium text-white">
                    {acc.role}
                  </div>
                  <div className="text-[11px] text-stone-400">{acc.email}</div>
                </button>
              ))}
            </div>
          </div>
          <div className="text-[11px] text-stone-500 mt-6">
            GPS tracking defaults to simulated telemetry in local development.
          </div>
        </div>
      </div>
    </div>
  );
};
