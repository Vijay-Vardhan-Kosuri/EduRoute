export interface User {
  id: string;
  email: string;
  first_name: string;
  last_name: string;
  full_name: string;
  phone: string;
  school: string | null;
  school_name: string | null;
  roles: string[];
  permissions?: string[];
  is_active: boolean;
  is_email_verified: boolean;
  last_login: string | null;
  created_at: string;
}

export interface PaginatedResponse<T> {
  count: number;
  total_pages: number;
  current_page: number;
  page_size: number;
  next: string | null;
  previous: string | null;
  results: T[];
}

export interface School {
  id: string;
  code: string;
  name: string;
  address: string;
  city: string;
  state: string;
  phone: string;
  email: string;
  principal_name: string;
  is_active: boolean;
}

export interface Student {
  id: string;
  school: string;
  school_name?: string;
  admission_number: string;
  first_name: string;
  last_name: string;
  full_name: string;
  class_name: string;
  section: string;
  gender?: string;
  pickup_address: string;
  dropoff_address: string;
  emergency_contact_name: string;
  emergency_contact_phone: string;
  transport_eligible: boolean;
  transport_status: "enrolled" | "not_enrolled" | "pending" | "suspended";
  active_allocation?: {
    id: string;
    route_id: string;
    route_name: string;
    route_code: string;
    pickup_stop_name: string | null;
    dropoff_stop_name: string | null;
    seat_number: string;
  } | null;
  guardians?: Array<{
    id: string;
    name: string;
    email: string;
    phone: string;
    relationship: string;
    is_primary: boolean;
  }>;
  created_at: string;
}

export interface Vehicle {
  id: string;
  school: string;
  registration_number: string;
  fleet_code: string;
  manufacturer: string;
  model: string;
  year: number;
  category: string;
  fuel_type: string;
  seating_capacity: number;
  odometer_km: string;
  gps_device_id: string;
  has_gps: boolean;
  insurance_expiry: string | null;
  fitness_certificate_expiry: string | null;
  pollution_certificate_expiry: string | null;
  status:
    | "available"
    | "assigned"
    | "on_trip"
    | "under_maintenance"
    | "out_of_service";
  is_operational: boolean;
  has_expiring_documents: boolean;
}

export interface BusStop {
  id: string;
  school: string;
  code: string;
  name: string;
  landmark: string;
  zone: string;
  latitude: string;
  longitude: string;
  default_pickup_time: string | null;
  default_dropoff_time: string | null;
  is_active: boolean;
  student_count: number;
}

export interface RouteStop {
  id: string;
  route: string;
  bus_stop: string;
  stop_name: string;
  stop_code: string;
  latitude: string;
  longitude: string;
  sequence_order: number;
  pickup_time: string | null;
  dropoff_time: string | null;
}

export interface TransportRoute {
  id: string;
  school: string;
  code: string;
  name: string;
  description: string;
  start_point: string;
  end_point: string;
  distance_km: string;
  estimated_duration_minutes: number;
  assigned_vehicle: string | null;
  vehicle_code: string | null;
  assigned_driver: string | null;
  driver_name: string | null;
  assigned_attendant: string | null;
  attendant_name: string | null;
  seat_capacity: number;
  occupied_seats: number;
  available_seats: number;
  is_active: boolean;
  stops: RouteStop[];
}

export interface Driver {
  id: string;
  school: string;
  user: string;
  full_name: string;
  email: string;
  phone: string;
  employee_id: string;
  license_number: string;
  license_category: string;
  license_expiry: string;
  is_license_valid: boolean;
  can_take_trip: boolean;
  experience_years: number;
  employment_status: string;
  is_available: boolean;
  rating: string;
}

export interface Attendant {
  id: string;
  full_name: string;
  email: string;
  phone: string;
  employee_id: string;
  first_aid_certified: boolean;
  employment_status: string;
  is_available: boolean;
}

export interface Trip {
  id: string;
  trip_code: string;
  route: string;
  route_code: string;
  route_name: string;
  vehicle: string;
  vehicle_code: string;
  driver: string;
  driver_name: string;
  attendant_name: string | null;
  service_date: string;
  direction: string;
  status:
    | "scheduled"
    | "ready"
    | "in_progress"
    | "delayed"
    | "paused"
    | "completed"
    | "cancelled";
  scheduled_start: string;
  actual_start: string | null;
  actual_end: string | null;
  delay_minutes: number;
  delay_reason: string;
}

export interface LiveVehicleTracking {
  vehicle_id: string;
  fleet_code: string;
  registration_number: string;
  status: string;
  has_gps: boolean;
  tracking_status: "live" | "stale" | "unavailable";
  active_trip: {
    id: string;
    trip_code: string;
    route_code: string;
    route_name: string;
    driver_name: string;
    status: string;
    delay_minutes: number;
  } | null;
  location: {
    latitude: string;
    longitude: string;
    speed_kmh: string;
    heading: string;
    source: string;
    is_simulated: boolean;
    is_stale: boolean;
    recorded_at: string;
  } | null;
}

export interface AttendanceRecord {
  id: string;
  trip: string;
  trip_code: string;
  student: string;
  student_name: string;
  admission_number: string;
  class_name: string;
  route_code: string;
  stop_name: string | null;
  status:
    | "boarded"
    | "dropped_off"
    | "absent"
    | "not_boarded"
    | "not_dropped_off"
    | "excused";
  boarded_at: string | null;
  dropped_off_at: string | null;
  recorded_at: string;
  notes: string;
}

export interface Invoice {
  id: string;
  invoice_number: string;
  student: string;
  student_name: string;
  admission_number: string;
  period_label: string;
  base_amount: string;
  discount_amount: string;
  late_fee_amount: string;
  total_amount: string;
  paid_amount: string;
  balance_due: string;
  due_date: string;
  status: "pending" | "partial" | "paid" | "overdue" | "cancelled";
  payments: Payment[];
}

export interface Payment {
  id: string;
  invoice: string;
  invoice_number: string;
  student_name: string;
  transaction_reference: string;
  amount: string;
  payment_method: string;
  status: string;
  is_test_payment: boolean;
  paid_at: string;
  receipt?: { receipt_number: string; issued_at: string } | null;
}

export interface MaintenanceRecord {
  id: string;
  vehicle: string;
  vehicle_code: string;
  vehicle_reg: string;
  maintenance_type: string;
  title: string;
  description: string;
  scheduled_date: string;
  completed_date: string | null;
  vendor: string;
  cost: string;
  status: "scheduled" | "in_progress" | "completed" | "cancelled";
}

export interface Incident {
  id: string;
  incident_code: string;
  incident_type: string;
  severity: "low" | "medium" | "high" | "critical";
  status: "reported" | "acknowledged" | "in_progress" | "resolved" | "closed";
  title: string;
  description: string;
  vehicle_code: string | null;
  route_code: string | null;
  reported_by_name: string | null;
  responder_name: string | null;
  occurred_at: string;
  parents_notified: boolean;
}

export interface NotificationItem {
  id: string;
  event_type: string;
  channel: string;
  title: string;
  message: string;
  status: string;
  is_read: boolean;
  created_at: string;
}

export interface SupportTicket {
  id: string;
  ticket_number: string;
  subject: string;
  description: string;
  category: string;
  priority: string;
  status: string;
  created_by_name: string;
  created_at: string;
}

export interface AuditLog {
  id: string;
  actor_email: string | null;
  actor_name: string | null;
  action: string;
  resource_type: string;
  resource_id: string;
  ip_address: string | null;
  status_code: number | null;
  created_at: string;
}

export interface Role {
  id: string;
  code: string;
  name: string;
  description: string;
  hierarchy_level: number;
  permission_count: number;
  permissions: string[];
}

export interface DashboardData {
  role: string;
  summary?: Record<string, number>;
  route_utilization?: Array<{
    route_code: string;
    route_name: string;
    occupied: number;
    capacity: number;
    utilization_pct: number;
  }>;
  vehicle_status_breakdown?: Array<{ status: string; count: number }>;
  attendance_trend?: Array<{
    date: string;
    boarded: number;
    dropped_off: number;
    absent: number;
  }>;
  children_count?: number;
  children?: Array<{
    id: string;
    name: string;
    admission_number: string;
    class_name: string;
    route_code: string | null;
    route_name: string | null;
    vehicle_code: string | null;
    pickup_stop: string | null;
    last_attendance: string | null;
    last_attendance_at: string | null;
    pending_fee_balance: number;
  }>;
  unread_notifications?: number;
}
