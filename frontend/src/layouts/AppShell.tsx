import React, { useState } from "react";
import {
  Link,
  NavLink,
  Outlet,
  useLocation,
  useNavigate,
} from "react-router-dom";
import {
  AlertTriangle,
  BarChart3,
  Bell,
  Bus,
  ClipboardCheck,
  CreditCard,
  LayoutDashboard,
  LifeBuoy,
  LogOut,
  MapPin,
  Menu,
  Navigation,
  Route as RouteIcon,
  ShieldCheck,
  Users,
  UserCheck,
  Wrench,
  X,
} from "lucide-react";
import { useQuery } from "@tanstack/react-query";
import { notificationsApi } from "../api/endpoints";
import { useAuth } from "../permissions/rbac";

interface NavItem {
  to: string;
  label: string;
  icon: React.ComponentType<{ className?: string }>;
  permission?: string;
}

const NAV_ITEMS: NavItem[] = [
  { to: "/", label: "Dashboard", icon: LayoutDashboard },
  {
    to: "/tracking",
    label: "Live GPS Tracking",
    icon: Navigation,
    permission: "tracking.view",
  },
  {
    to: "/trips",
    label: "Trips & Dispatch",
    icon: Bus,
    permission: "trips.view",
  },
  {
    to: "/attendance",
    label: "Attendance",
    icon: ClipboardCheck,
    permission: "attendance.view",
  },
  {
    to: "/routes",
    label: "Routes",
    icon: RouteIcon,
    permission: "routes.view",
  },
  { to: "/stops", label: "Bus Stops", icon: MapPin, permission: "stops.view" },
  {
    to: "/vehicles",
    label: "Fleet & Vehicles",
    icon: Bus,
    permission: "vehicles.view",
  },
  {
    to: "/drivers",
    label: "Drivers & Staff",
    icon: UserCheck,
    permission: "staff.view",
  },
  {
    to: "/students",
    label: "Students",
    icon: Users,
    permission: "students.view",
  },
  {
    to: "/finance",
    label: "Transport Fees",
    icon: CreditCard,
    permission: "finance.view",
  },
  {
    to: "/maintenance",
    label: "Maintenance",
    icon: Wrench,
    permission: "maintenance.view",
  },
  {
    to: "/incidents",
    label: "Incidents & Alerts",
    icon: AlertTriangle,
    permission: "incidents.view",
  },
  {
    to: "/reports",
    label: "Reports",
    icon: BarChart3,
    permission: "reports.view",
  },
  {
    to: "/support",
    label: "Support Tickets",
    icon: LifeBuoy,
    permission: "support.view",
  },
  {
    to: "/admin",
    label: "System Admin",
    icon: ShieldCheck,
    permission: "rbac.view",
  },
];

export const AppShell: React.FC = () => {
  const { user, logout, hasPermission } = useAuth();
  const [mobileOpen, setMobileOpen] = useState(false);
  const navigate = useNavigate();
  const location = useLocation();

  const { data: unreadData } = useQuery({
    queryKey: ["notifications-unread"],
    queryFn: async () => (await notificationsApi.unreadCount()).data,
    refetchInterval: 30000,
    enabled: Boolean(user),
  });

  const visibleNav = NAV_ITEMS.filter(
    (item) => !item.permission || hasPermission(item.permission),
  );
  const currentTitle =
    NAV_ITEMS.find((i) =>
      i.to === "/"
        ? location.pathname === "/"
        : location.pathname.startsWith(i.to),
    )?.label || "EduRoute";

  const handleLogout = async () => {
    await logout();
    navigate("/login");
  };

  const sidebarContent = (
    <div className="flex flex-col h-full bg-sidebar text-stone-200">
      <div className="flex items-center justify-between px-4 py-4 border-b border-white/10">
        <Link to="/" className="flex items-center gap-2.5">
          <div className="w-8 h-8 rounded bg-brand-500 flex items-center justify-center text-white font-bold text-sm">
            ER
          </div>
          <div>
            <div className="font-semibold text-white text-sm leading-tight">
              EduRoute
            </div>
            <div className="text-[11px] text-stone-400">
              Transport Operations
            </div>
          </div>
        </Link>
        <button
          onClick={() => setMobileOpen(false)}
          className="lg:hidden text-stone-400 hover:text-white"
          aria-label="Close navigation"
        >
          <X className="w-5 h-5" />
        </button>
      </div>

      <nav className="flex-1 overflow-y-auto py-3 px-2 space-y-0.5">
        {visibleNav.map((item) => {
          const Icon = item.icon;
          return (
            <NavLink
              key={item.to}
              to={item.to}
              end={item.to === "/"}
              onClick={() => setMobileOpen(false)}
              className={({ isActive }) =>
                `flex items-center gap-2.5 px-3 py-2 rounded text-sm transition-colors ${
                  isActive
                    ? "bg-brand-600 text-white font-medium"
                    : "text-stone-300 hover:bg-sidebar-hover hover:text-white"
                }`
              }
            >
              <Icon className="w-4 h-4 shrink-0" />
              <span className="truncate">{item.label}</span>
            </NavLink>
          );
        })}
      </nav>

      <div className="p-3 border-t border-white/10">
        <div className="px-2 mb-2">
          <div className="text-xs font-medium text-white truncate">
            {user?.full_name}
          </div>
          <div className="text-[11px] text-stone-400 truncate capitalize">
            {(user?.roles?.[0] || "user").replace(/_/g, " ")}
          </div>
        </div>
        <button
          onClick={handleLogout}
          className="w-full flex items-center gap-2 px-3 py-2 rounded text-xs text-stone-300 hover:bg-sidebar-hover hover:text-white"
        >
          <LogOut className="w-4 h-4" />
          Sign out
        </button>
      </div>
    </div>
  );

  return (
    <div className="min-h-screen flex bg-canvas">
      {/* Desktop fixed sidebar */}
      <aside className="hidden lg:block lg:w-60 lg:fixed lg:inset-y-0 z-30">
        {sidebarContent}
      </aside>

      {/* Mobile drawer */}
      {mobileOpen && (
        <div className="fixed inset-0 z-50 lg:hidden flex">
          <div
            className="fixed inset-0 bg-black/40"
            onClick={() => setMobileOpen(false)}
          />
          <div className="relative w-64 max-w-full">{sidebarContent}</div>
        </div>
      )}

      {/* Main area */}
      <div className="flex-1 flex flex-col lg:pl-60 min-w-0">
        <header className="sticky top-0 z-20 h-14 bg-surface border-b border-border flex items-center justify-between px-4 lg:px-6">
          <div className="flex items-center gap-3">
            <button
              onClick={() => setMobileOpen(true)}
              className="lg:hidden p-1.5 rounded border border-border text-ink"
              aria-label="Open navigation"
            >
              <Menu className="w-4 h-4" />
            </button>
            <div className="flex items-center gap-2 text-sm">
              <span className="text-muted hidden sm:inline">EduRoute</span>
              <span className="text-muted hidden sm:inline">/</span>
              <span className="font-medium text-ink">{currentTitle}</span>
            </div>
          </div>

          <div className="flex items-center gap-3">
            {user?.school_name && (
              <span className="hidden md:inline text-xs text-muted px-2.5 py-1 bg-canvas border border-border rounded">
                {user.school_name}
              </span>
            )}
            <Link
              to="/notifications"
              className="relative p-2 rounded border border-border hover:bg-canvas text-ink"
              aria-label="Notifications"
            >
              <Bell className="w-4 h-4" />
              {(unreadData?.unread_count || 0) > 0 && (
                <span className="absolute -top-1 -right-1 min-w-[16px] h-4 px-1 rounded-full bg-amber-500 text-white text-[10px] font-semibold flex items-center justify-center">
                  {unreadData?.unread_count}
                </span>
              )}
            </Link>
          </div>
        </header>

        <main className="flex-1 p-4 lg:p-6 max-w-[1440px] w-full mx-auto">
          <Outlet />
        </main>
      </div>
    </div>
  );
};
