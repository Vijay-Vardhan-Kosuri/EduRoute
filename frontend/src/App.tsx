import React from "react";
import { BrowserRouter, Navigate, Route, Routes } from "react-router-dom";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { AuthProvider, ProtectedRoute } from "./permissions/rbac";
import { AppShell } from "./layouts/AppShell";
import { LoginPage } from "./modules/auth/LoginPage";
import { DashboardPage } from "./modules/dashboard/DashboardPage";
import { LiveTrackingPage } from "./modules/tracking/LiveTrackingPage";
import { StudentsPage } from "./modules/students/StudentsPage";
import { VehiclesPage } from "./modules/vehicles/VehiclesPage";
import { RoutesPage } from "./modules/routes/RoutesPage";
import { StopsPage } from "./modules/stops/StopsPage";
import { DriversPage } from "./modules/drivers/DriversPage";
import { TripsPage } from "./modules/trips/TripsPage";
import { AttendancePage } from "./modules/attendance/AttendancePage";
import { FinancePage } from "./modules/finance/FinancePage";
import { MaintenancePage } from "./modules/maintenance/MaintenancePage";
import { IncidentsPage } from "./modules/incidents/IncidentsPage";
import { NotificationsPage } from "./modules/notifications/NotificationsPage";
import { ReportsPage } from "./modules/reports/ReportsPage";
import { SupportPage } from "./modules/support/SupportPage";
import { AdminPage } from "./modules/admin/AdminPage";

const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      staleTime: 15000,
      retry: 1,
      refetchOnWindowFocus: false,
    },
  },
});

export const App: React.FC = () => (
  <QueryClientProvider client={queryClient}>
    <AuthProvider>
      <BrowserRouter>
        <Routes>
          <Route path="/login" element={<LoginPage />} />
          <Route
            element={
              <ProtectedRoute>
                <AppShell />
              </ProtectedRoute>
            }
          >
            <Route index element={<DashboardPage />} />
            <Route
              path="tracking"
              element={
                <ProtectedRoute permission="tracking.view">
                  <LiveTrackingPage />
                </ProtectedRoute>
              }
            />
            <Route
              path="trips"
              element={
                <ProtectedRoute permission="trips.view">
                  <TripsPage />
                </ProtectedRoute>
              }
            />
            <Route
              path="attendance"
              element={
                <ProtectedRoute permission="attendance.view">
                  <AttendancePage />
                </ProtectedRoute>
              }
            />
            <Route
              path="routes"
              element={
                <ProtectedRoute permission="routes.view">
                  <RoutesPage />
                </ProtectedRoute>
              }
            />
            <Route
              path="stops"
              element={
                <ProtectedRoute permission="stops.view">
                  <StopsPage />
                </ProtectedRoute>
              }
            />
            <Route
              path="vehicles"
              element={
                <ProtectedRoute permission="vehicles.view">
                  <VehiclesPage />
                </ProtectedRoute>
              }
            />
            <Route
              path="drivers"
              element={
                <ProtectedRoute permission="staff.view">
                  <DriversPage />
                </ProtectedRoute>
              }
            />
            <Route
              path="students"
              element={
                <ProtectedRoute permission="students.view">
                  <StudentsPage />
                </ProtectedRoute>
              }
            />
            <Route
              path="finance"
              element={
                <ProtectedRoute permission="finance.view">
                  <FinancePage />
                </ProtectedRoute>
              }
            />
            <Route
              path="maintenance"
              element={
                <ProtectedRoute permission="maintenance.view">
                  <MaintenancePage />
                </ProtectedRoute>
              }
            />
            <Route
              path="incidents"
              element={
                <ProtectedRoute permission="incidents.view">
                  <IncidentsPage />
                </ProtectedRoute>
              }
            />
            <Route path="notifications" element={<NotificationsPage />} />
            <Route
              path="reports"
              element={
                <ProtectedRoute permission="reports.view">
                  <ReportsPage />
                </ProtectedRoute>
              }
            />
            <Route path="support" element={<SupportPage />} />
            <Route
              path="admin"
              element={
                <ProtectedRoute permission="rbac.view">
                  <AdminPage />
                </ProtectedRoute>
              }
            />
          </Route>
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </BrowserRouter>
    </AuthProvider>
  </QueryClientProvider>
);

export default App;
