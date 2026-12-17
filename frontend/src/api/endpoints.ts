import { apiClient } from "./client";
import type {
  AttendanceRecord,
  AuditLog,
  BusStop,
  DashboardData,
  Driver,
  Incident,
  Invoice,
  LiveVehicleTracking,
  MaintenanceRecord,
  NotificationItem,
  PaginatedResponse,
  Payment,
  Role,
  School,
  Student,
  SupportTicket,
  TransportRoute,
  Trip,
  User,
  Vehicle,
} from "../types";

export const authApi = {
  login: (email: string, password: string) =>
    apiClient.post<{ access: string; refresh: string; user: User }>(
      "/auth/login/",
      {
        email,
        password,
      },
    ),
  logout: (refresh: string | null) =>
    apiClient.post("/auth/logout/", { refresh }),
  me: () => apiClient.get<User>("/auth/me/"),
  changePassword: (current_password: string, new_password: string) =>
    apiClient.post("/auth/change-password/", {
      current_password,
      new_password,
    }),
};

export const dashboardApi = {
  getAnalytics: () => apiClient.get<DashboardData>("/reports/dashboard/"),
  getRouteUtilization: () =>
    apiClient.get<{ count: number; results: Array<Record<string, unknown>> }>(
      "/reports/route-utilization/",
    ),
  getFinanceSummary: () =>
    apiClient.get<{
      summary: Record<string, number>;
      by_status: Array<Record<string, unknown>>;
    }>("/reports/finance-summary/"),
};

export const studentsApi = {
  list: (params?: Record<string, string>) =>
    apiClient.get<PaginatedResponse<Student>>("/students/", { params }),
  create: (data: Partial<Student>) =>
    apiClient.post<Student>("/students/", data),
  update: (id: string, data: Partial<Student>) =>
    apiClient.patch<Student>(`/students/${id}/`, data),
  remove: (id: string) => apiClient.delete(`/students/${id}/`),
};

export const vehiclesApi = {
  list: (params?: Record<string, string>) =>
    apiClient.get<PaginatedResponse<Vehicle>>("/vehicles/", { params }),
  create: (data: Partial<Vehicle>) =>
    apiClient.post<Vehicle>("/vehicles/", data),
  setStatus: (id: string, status: Vehicle["status"]) =>
    apiClient.post<Vehicle>(`/vehicles/${id}/set-status/`, { status }),
};

export const stopsApi = {
  list: (params?: Record<string, string>) =>
    apiClient.get<PaginatedResponse<BusStop>>("/stops/", { params }),
  create: (data: Partial<BusStop>) => apiClient.post<BusStop>("/stops/", data),
};

export const routesApi = {
  list: (params?: Record<string, string>) =>
    apiClient.get<PaginatedResponse<TransportRoute>>("/routes/", { params }),
  create: (data: Partial<TransportRoute>) =>
    apiClient.post<TransportRoute>("/routes/", data),
  recalculate: (id: string) => apiClient.post(`/routes/${id}/recalculate/`),
};

export const staffApi = {
  listDrivers: (params?: Record<string, string>) =>
    apiClient.get<PaginatedResponse<Driver>>("/staff/drivers/", { params }),
  expiringLicenses: (days = 30) =>
    apiClient.get<Driver[]>("/staff/drivers/expiring-licenses/", {
      params: { days },
    }),
};

export const allocationsApi = {
  list: (params?: Record<string, string>) =>
    apiClient.get<PaginatedResponse<Record<string, unknown>>>("/allocations/", {
      params,
    }),
  create: (data: {
    student: string;
    route: string;
    pickup_stop?: string;
    effective_from: string;
    seat_number?: string;
  }) => apiClient.post("/allocations/", data),
};

export const tripsApi = {
  list: (params?: Record<string, string>) =>
    apiClient.get<PaginatedResponse<Trip>>("/trips/", { params }),
  create: (data: Record<string, unknown>) =>
    apiClient.post<Trip>("/trips/", data),
  action: (
    id: string,
    action: "start" | "pause" | "resume" | "complete" | "cancel",
    remarks = "",
  ) => apiClient.post<Trip>(`/trips/${id}/${action}/`, { remarks }),
  reportDelay: (id: string, delay_minutes: number, reason: string) =>
    apiClient.post<Trip>(`/trips/${id}/report-delay/`, {
      delay_minutes,
      reason,
    }),
};

export const trackingApi = {
  live: () =>
    apiClient.get<{
      stale_threshold_seconds: number;
      count: number;
      vehicles: LiveVehicleTracking[];
    }>("/tracking/live/"),
  simulateStep: (trip?: string) =>
    apiClient.post("/tracking/simulate-step/", trip ? { trip } : {}),
};

export const attendanceApi = {
  list: (params?: Record<string, string>) =>
    apiClient.get<PaginatedResponse<AttendanceRecord>>("/attendance/", {
      params,
    }),
  mark: (data: {
    trip: string;
    student: string;
    status: AttendanceRecord["status"];
    notes?: string;
  }) => apiClient.post<AttendanceRecord>("/attendance/mark/", data),
};

export const financeApi = {
  listInvoices: (params?: Record<string, string>) =>
    apiClient.get<PaginatedResponse<Invoice>>("/finance/invoices/", { params }),
  createInvoice: (data: Record<string, unknown>) =>
    apiClient.post<Invoice>("/finance/invoices/", data),
  recordPayment: (data: {
    invoice: string;
    amount: string | number;
    payment_method: string;
    notes?: string;
  }) => apiClient.post<Payment>("/finance/payments/", data),
};

export const maintenanceApi = {
  list: (params?: Record<string, string>) =>
    apiClient.get<PaginatedResponse<MaintenanceRecord>>("/maintenance/", {
      params,
    }),
  create: (data: Partial<MaintenanceRecord>) =>
    apiClient.post<MaintenanceRecord>("/maintenance/", data),
  start: (id: string) =>
    apiClient.post<MaintenanceRecord>(`/maintenance/${id}/start/`),
  complete: (id: string) =>
    apiClient.post<MaintenanceRecord>(`/maintenance/${id}/complete/`),
};

export const incidentsApi = {
  list: (params?: Record<string, string>) =>
    apiClient.get<PaginatedResponse<Incident>>("/incidents/", { params }),
  create: (data: Partial<Incident>) =>
    apiClient.post<Incident>("/incidents/", data),
  resolve: (id: string, resolution_notes: string) =>
    apiClient.post<Incident>(`/incidents/${id}/resolve/`, { resolution_notes }),
};

export const notificationsApi = {
  list: () =>
    apiClient.get<PaginatedResponse<NotificationItem>>("/notifications/"),
  unreadCount: () =>
    apiClient.get<{ unread_count: number }>("/notifications/unread-count/"),
  markRead: (id: string) => apiClient.post(`/notifications/${id}/mark-read/`),
  markAllRead: () => apiClient.post("/notifications/mark-all-read/"),
};

export const supportApi = {
  list: () => apiClient.get<PaginatedResponse<SupportTicket>>("/support/"),
  create: (data: Partial<SupportTicket>) =>
    apiClient.post<SupportTicket>("/support/", data),
  resolve: (id: string, resolution_notes: string) =>
    apiClient.post<SupportTicket>(`/support/${id}/resolve/`, {
      resolution_notes,
    }),
};

export const adminApi = {
  listSchools: () => apiClient.get<PaginatedResponse<School>>("/schools/"),
  listUsers: () => apiClient.get<PaginatedResponse<User>>("/auth/users/"),
  listRoles: () => apiClient.get<PaginatedResponse<Role>>("/rbac/roles/"),
  listAuditLogs: () =>
    apiClient.get<PaginatedResponse<AuditLog>>("/audit/logs/"),
};
