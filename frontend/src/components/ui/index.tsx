import React from "react";

export const Button: React.FC<
  React.ButtonHTMLAttributes<HTMLButtonElement> & {
    variant?: "primary" | "secondary" | "danger" | "ghost";
    size?: "sm" | "md";
  }
> = ({ variant = "primary", size = "md", className = "", ...props }) => {
  const base =
    "inline-flex items-center justify-center gap-2 font-medium rounded border transition-colors disabled:opacity-50 disabled:cursor-not-allowed";
  const sizes = {
    sm: "px-2.5 py-1.5 text-xs",
    md: "px-3.5 py-2 text-sm",
  };
  const variants = {
    primary: "bg-brand-500 text-white border-brand-600 hover:bg-brand-600",
    secondary: "bg-surface text-ink border-border hover:bg-canvas",
    danger: "bg-red-600 text-white border-red-700 hover:bg-red-700",
    ghost: "bg-transparent text-ink border-transparent hover:bg-canvas",
  };
  return (
    <button
      className={`${base} ${sizes[size]} ${variants[variant]} ${className}`}
      {...props}
    />
  );
};

export const PageHeader: React.FC<{
  title: string;
  subtitle?: string;
  actions?: React.ReactNode;
}> = ({ title, subtitle, actions }) => (
  <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3 mb-6">
    <div>
      <h1 className="text-xl font-semibold text-ink tracking-tight">{title}</h1>
      {subtitle && <p className="text-sm text-muted mt-0.5">{subtitle}</p>}
    </div>
    {actions && (
      <div className="flex items-center gap-2 flex-wrap">{actions}</div>
    )}
  </div>
);

export const Card: React.FC<{
  title?: string;
  subtitle?: string;
  actions?: React.ReactNode;
  className?: string;
  children: React.ReactNode;
}> = ({ title, subtitle, actions, className = "", children }) => (
  <div className={`bg-surface border border-border rounded ${className}`}>
    {(title || actions) && (
      <div className="flex items-center justify-between px-4 py-3 border-b border-border">
        <div>
          {title && <h2 className="text-sm font-semibold text-ink">{title}</h2>}
          {subtitle && <p className="text-xs text-muted mt-0.5">{subtitle}</p>}
        </div>
        {actions}
      </div>
    )}
    <div className="p-4">{children}</div>
  </div>
);

export const StatCard: React.FC<{
  label: string;
  value: string | number;
  hint?: string;
  tone?: "default" | "brand" | "amber" | "danger";
  icon?: React.ReactNode;
}> = ({ label, value, hint, tone = "default", icon }) => {
  const accent = {
    default: "border-l-border",
    brand: "border-l-brand-500",
    amber: "border-l-amber-500",
    danger: "border-l-red-600",
  };
  return (
    <div
      className={`bg-surface border border-border border-l-4 ${accent[tone]} rounded p-4`}
    >
      <div className="flex items-center justify-between">
        <span className="text-xs font-medium uppercase tracking-wide text-muted">
          {label}
        </span>
        {icon && <span className="text-muted">{icon}</span>}
      </div>
      <div className="text-2xl font-semibold text-ink mt-1.5 tabular-nums">
        {value}
      </div>
      {hint && <div className="text-xs text-muted mt-1">{hint}</div>}
    </div>
  );
};

const STATUS_STYLES: Record<string, string> = {
  available: "bg-brand-50 text-brand-700 border-brand-200",
  enrolled: "bg-brand-50 text-brand-700 border-brand-200",
  completed: "bg-brand-50 text-brand-700 border-brand-200",
  paid: "bg-brand-50 text-brand-700 border-brand-200",
  boarded: "bg-brand-50 text-brand-700 border-brand-200",
  dropped_off: "bg-emerald-50 text-emerald-700 border-emerald-200",
  live: "bg-brand-50 text-brand-700 border-brand-200",
  resolved: "bg-brand-50 text-brand-700 border-brand-200",
  active: "bg-brand-50 text-brand-700 border-brand-200",
  in_progress: "bg-amber-50 text-amber-700 border-amber-100",
  on_trip: "bg-amber-50 text-amber-700 border-amber-100",
  assigned: "bg-stone-100 text-stone-700 border-stone-200",
  scheduled: "bg-stone-100 text-stone-700 border-stone-200",
  pending: "bg-amber-50 text-amber-700 border-amber-100",
  partial: "bg-amber-50 text-amber-700 border-amber-100",
  stale: "bg-amber-50 text-amber-700 border-amber-100",
  delayed: "bg-orange-50 text-orange-700 border-orange-200",
  under_maintenance: "bg-orange-50 text-orange-700 border-orange-200",
  overdue: "bg-red-50 text-red-700 border-red-200",
  critical: "bg-red-50 text-red-700 border-red-200",
  high: "bg-red-50 text-red-700 border-red-200",
  absent: "bg-red-50 text-red-700 border-red-200",
  not_boarded: "bg-red-50 text-red-700 border-red-200",
  unavailable: "bg-stone-100 text-stone-600 border-stone-200",
  out_of_service: "bg-red-50 text-red-700 border-red-200",
  cancelled: "bg-stone-100 text-stone-600 border-stone-200",
  low: "bg-stone-100 text-stone-700 border-stone-200",
  medium: "bg-amber-50 text-amber-700 border-amber-100",
  open: "bg-amber-50 text-amber-700 border-amber-100",
  acknowledged: "bg-stone-100 text-stone-700 border-stone-200",
};

export const StatusBadge: React.FC<{ status: string; label?: string }> = ({
  status,
  label,
}) => {
  const key = status?.toLowerCase() || "";
  const style =
    STATUS_STYLES[key] || "bg-stone-100 text-stone-700 border-stone-200";
  return (
    <span
      className={`inline-flex items-center px-2 py-0.5 text-xs font-medium rounded border ${style}`}
    >
      {label || status.replace(/_/g, " ")}
    </span>
  );
};

export const EmptyState: React.FC<{ title: string; description?: string }> = ({
  title,
  description,
}) => (
  <div className="py-10 text-center">
    <p className="text-sm font-medium text-ink">{title}</p>
    {description && <p className="text-xs text-muted mt-1">{description}</p>}
  </div>
);

export const LoadingState: React.FC<{ label?: string }> = ({
  label = "Loading data...",
}) => <div className="py-10 text-center text-sm text-muted">{label}</div>;

export const Modal: React.FC<{
  open: boolean;
  title: string;
  onClose: () => void;
  children: React.ReactNode;
}> = ({ open, title, onClose, children }) => {
  if (!open) return null;
  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/40 p-4">
      <div className="bg-surface border border-border rounded w-full max-w-lg max-h-[90vh] overflow-y-auto">
        <div className="flex items-center justify-between px-4 py-3 border-b border-border">
          <h3 className="text-sm font-semibold text-ink">{title}</h3>
          <button
            onClick={onClose}
            className="text-muted hover:text-ink text-sm px-1"
          >
            Close
          </button>
        </div>
        <div className="p-4">{children}</div>
      </div>
    </div>
  );
};
