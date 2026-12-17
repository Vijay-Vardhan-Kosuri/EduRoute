import React from "react";
import { useQuery } from "@tanstack/react-query";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Legend,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import {
  AlertTriangle,
  Bus,
  ClipboardCheck,
  CreditCard,
  Route as RouteIcon,
  Users,
  Wrench,
} from "lucide-react";
import { Link } from "react-router-dom";
import { dashboardApi } from "../../api/endpoints";
import {
  Card,
  EmptyState,
  LoadingState,
  PageHeader,
  StatCard,
  StatusBadge,
} from "../../components/ui";
import { useAuth } from "../../permissions/rbac";

export const DashboardPage: React.FC = () => {
  const { user } = useAuth();
  const { data, isLoading } = useQuery({
    queryKey: ["dashboard-analytics"],
    queryFn: async () => (await dashboardApi.getAnalytics()).data,
    refetchInterval: 60000,
  });

  if (isLoading) return <LoadingState label="Loading dashboard metrics..." />;
  if (!data) return <EmptyState title="No dashboard data available" />;

  // Parent-specific dashboard
  if (data.role === "parent") {
    return (
      <div>
        <PageHeader
          title={`Welcome, ${user?.first_name}`}
          subtitle="Track your children's school bus assignments, attendance, and transport fees."
        />
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4 mb-6">
          <StatCard
            label="Linked Children"
            value={data.children_count || 0}
            tone="brand"
          />
          <StatCard
            label="Unread Alerts"
            value={data.unread_notifications || 0}
            tone={data.unread_notifications ? "amber" : "default"}
          />
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
          {(data.children || []).map((child) => (
            <Card
              key={child.id}
              title={child.name}
              subtitle={`${child.class_name} · ${child.admission_number}`}
            >
              <dl className="grid grid-cols-2 gap-3 text-xs">
                <div>
                  <dt className="text-muted">Assigned Route</dt>
                  <dd className="font-medium text-ink mt-0.5">
                    {child.route_code || "Not assigned"}
                  </dd>
                </div>
                <div>
                  <dt className="text-muted">Bus Code</dt>
                  <dd className="font-medium text-ink mt-0.5">
                    {child.vehicle_code || "—"}
                  </dd>
                </div>
                <div>
                  <dt className="text-muted">Pickup Stop</dt>
                  <dd className="font-medium text-ink mt-0.5">
                    {child.pickup_stop || "—"}
                  </dd>
                </div>
                <div>
                  <dt className="text-muted">Latest Attendance</dt>
                  <dd className="mt-0.5">
                    {child.last_attendance ? (
                      <StatusBadge status={child.last_attendance} />
                    ) : (
                      "No record"
                    )}
                  </dd>
                </div>
                <div>
                  <dt className="text-muted">Pending Fees</dt>
                  <dd className="font-medium text-ink mt-0.5">
                    ₹{child.pending_fee_balance.toLocaleString()}
                  </dd>
                </div>
              </dl>
              <div className="mt-4 pt-3 border-t border-border flex gap-3 text-xs">
                <Link
                  to="/tracking"
                  className="text-brand-600 font-medium hover:underline"
                >
                  Track bus live
                </Link>
                <Link
                  to="/finance"
                  className="text-brand-600 font-medium hover:underline"
                >
                  View invoices
                </Link>
              </div>
            </Card>
          ))}
        </div>
      </div>
    );
  }

  const s = data.summary || {};

  return (
    <div>
      <PageHeader
        title="Transport Operations Dashboard"
        subtitle={`Live overview for ${user?.school_name || "all EduRoute schools"} · Role: ${data.role.replace(/_/g, " ")}`}
      />

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4 mb-6">
        <StatCard
          label="Enrolled Students"
          value={s.enrolled_students ?? 0}
          hint={`${s.total_students ?? 0} total registered`}
          tone="brand"
          icon={<Users className="w-4 h-4" />}
        />
        <StatCard
          label="Active Trips"
          value={s.active_trips ?? 0}
          hint={`${s.delayed_trips ?? 0} delayed`}
          tone={(s.delayed_trips ?? 0) > 0 ? "amber" : "brand"}
          icon={<Bus className="w-4 h-4" />}
        />
        <StatCard
          label="Active Routes"
          value={s.active_routes ?? 0}
          hint={`${s.available_vehicles ?? 0} buses available`}
          icon={<RouteIcon className="w-4 h-4" />}
        />
        <StatCard
          label="Pending Fees"
          value={`₹${(s.pending_fees ?? 0).toLocaleString()}`}
          hint={`₹${(s.total_collected_fees ?? 0).toLocaleString()} collected`}
          tone="amber"
          icon={<CreditCard className="w-4 h-4" />}
        />
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 mb-6">
        <StatCard
          label="Boarded Today"
          value={s.students_boarded_today ?? 0}
          hint={`${s.students_dropped_today ?? 0} dropped off`}
          icon={<ClipboardCheck className="w-4 h-4" />}
        />
        <StatCard
          label="Open Incidents"
          value={s.open_incidents ?? 0}
          tone={(s.open_incidents ?? 0) > 0 ? "danger" : "default"}
          icon={<AlertTriangle className="w-4 h-4" />}
        />
        <StatCard
          label="Maintenance Alerts"
          value={s.maintenance_alerts ?? 0}
          hint={`${s.maintenance_vehicles ?? 0} vehicles under service`}
          tone={(s.maintenance_alerts ?? 0) > 0 ? "amber" : "default"}
          icon={<Wrench className="w-4 h-4" />}
        />
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <Card
          title="7-Day Attendance Trend"
          subtitle="Actual recorded boarding & drop-off counts"
        >
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={data.attendance_trend || []}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e2dfd7" />
                <XAxis dataKey="date" tick={{ fontSize: 11 }} />
                <YAxis allowDecimals={false} tick={{ fontSize: 11 }} />
                <Tooltip />
                <Legend wrapperStyle={{ fontSize: 12 }} />
                <Bar
                  dataKey="boarded"
                  name="Boarded"
                  fill="#2d6a4f"
                  radius={[2, 2, 0, 0]}
                />
                <Bar
                  dataKey="dropped_off"
                  name="Dropped Off"
                  fill="#52b788"
                  radius={[2, 2, 0, 0]}
                />
                <Bar
                  dataKey="absent"
                  name="Absent"
                  fill="#c87d28"
                  radius={[2, 2, 0, 0]}
                />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </Card>

        <Card
          title="Route Seat Utilization"
          subtitle="Occupied vs. assigned bus capacity"
        >
          <div className="space-y-3">
            {(data.route_utilization || []).length === 0 ? (
              <EmptyState title="No routes configured yet" />
            ) : (
              (data.route_utilization || []).map((r) => (
                <div key={r.route_code}>
                  <div className="flex justify-between text-xs mb-1">
                    <span className="font-medium text-ink">
                      {r.route_code} — {r.route_name}
                    </span>
                    <span className="text-muted tabular-nums">
                      {r.occupied}/{r.capacity} seats ({r.utilization_pct}%)
                    </span>
                  </div>
                  <div className="w-full h-2 bg-canvas rounded overflow-hidden border border-border">
                    <div
                      className="h-full bg-brand-500"
                      style={{ width: `${Math.min(100, r.utilization_pct)}%` }}
                    />
                  </div>
                </div>
              ))
            )}
          </div>
        </Card>
      </div>
    </div>
  );
};
