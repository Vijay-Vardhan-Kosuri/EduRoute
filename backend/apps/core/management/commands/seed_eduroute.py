"""Idempotent management command to seed realistic EduRoute demo data."""

from datetime import date, time, timedelta
from decimal import Decimal

from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from apps.accounts.models import User
from apps.allocations.models import StudentAllocation
from apps.attendance.models import AttendanceRecord
from apps.authorization.services import AuthorizationService
from apps.finance.models import FeeStructure, Invoice, Payment, Receipt
from apps.incidents.models import Incident
from apps.maintenance.models import MaintenanceRecord
from apps.notifications.models import Notification
from apps.parents.models import ParentProfile, StudentGuardian
from apps.routes.models import Route, RouteStop
from apps.schools.models import AcademicYear, School
from apps.staff.models import AttendantProfile, DriverProfile
from apps.stops.models import BusStop
from apps.students.models import Student, StudentMedicalNote
from apps.support.models import SupportTicket
from apps.tracking.models import GPSDevice, GPSLocation
from apps.trips.models import Trip
from apps.vehicles.models import FuelRecord, Vehicle

DEMO_PASSWORD = "EduRoute@2026!"


class Command(BaseCommand):
    help = "Seed EduRoute with realistic schools, RBAC roles, demo accounts, fleet, routes, trips, and finance data."

    def add_arguments(self, parser):
        parser.add_argument(
            "--if-empty",
            action="store_true",
            help="Skip seeding if schools already exist.",
        )

    @transaction.atomic
    def handle(self, *args, **options):
        if options["if_empty"] and School.objects.exists():
            self.stdout.write(self.style.NOTICE("Database already seeded. Skipping."))
            return

        stats = AuthorizationService.seed_default_rbac()
        self.stdout.write(
            f"RBAC seeded: {stats['roles']} roles, {stats['permissions']} permissions, {stats['mappings']} mappings."
        )

        # 1. Schools
        school1, _ = School.objects.get_or_create(
            code="OIS-01",
            defaults={
                "name": "Oakridge International School",
                "address": "42 Maplewood Avenue, North Campus",
                "city": "Bengaluru",
                "state": "Karnataka",
                "postal_code": "560066",
                "phone": "+91 80 4123 5600",
                "email": "transport@oakridge.edu.example",
                "principal_name": "Dr. Meera Nair",
                "latitude": Decimal("12.971599"),
                "longitude": Decimal("77.594563"),
            },
        )
        school2, _ = School.objects.get_or_create(
            code="GPA-02",
            defaults={
                "name": "Greenwood Public Academy",
                "address": "18 Lakeview Road, East Wing",
                "city": "Bengaluru",
                "state": "Karnataka",
                "postal_code": "560037",
                "phone": "+91 80 4987 2200",
                "email": "admin@greenwood.edu.example",
                "principal_name": "Mr. Rajesh Kulkarni",
                "latitude": Decimal("12.956924"),
                "longitude": Decimal("77.701127"),
            },
        )

        year, _ = AcademicYear.objects.get_or_create(
            school=school1,
            name="2026-2027",
            defaults={
                "start_date": date(2026, 6, 1),
                "end_date": date(2027, 4, 15),
                "is_current": True,
            },
        )

        # 2. Helper to create user + role
        def make_user(
            email, first, last, role_code, school=school1, phone="+91 98450 00001", is_super=False
        ):
            user, created = User.objects.get_or_create(
                email=email,
                defaults={
                    "first_name": first,
                    "last_name": last,
                    "school": school,
                    "phone": phone,
                    "is_staff": is_super,
                    "is_superuser": is_super,
                    "is_email_verified": True,
                },
            )
            if created:
                user.set_password(DEMO_PASSWORD)
                user.save()
            AuthorizationService.assign_role(user, role_code, school=school)
            return user

        super_admin = make_user(
            "superadmin@eduroute.local", "Arjun", "Rao", "super_admin", school=None, is_super=True
        )
        make_user("admin@oakridge.local", "Priya", "Menon", "school_admin", school=school1)
        make_user("admin@greenwood.local", "Suresh", "Iyer", "school_admin", school=school2)
        make_user("manager@oakridge.local", "Vikram", "Desai", "transport_manager", school=school1)
        make_user(
            "coordinator@oakridge.local",
            "Kavita",
            "Sharma",
            "transport_coordinator",
            school=school1,
        )
        accountant = make_user(
            "accountant@oakridge.local", "Deepak", "Verma", "accountant", school=school1
        )
        driver1_user = make_user(
            "driver1@oakridge.local",
            "Ramesh",
            "Gowda",
            "driver",
            school=school1,
            phone="+91 98450 11101",
        )
        driver2_user = make_user(
            "driver2@oakridge.local",
            "Mahesh",
            "Patil",
            "driver",
            school=school1,
            phone="+91 98450 11102",
        )
        att1_user = make_user(
            "attendant1@oakridge.local",
            "Sunita",
            "Devi",
            "bus_attendant",
            school=school1,
            phone="+91 98450 22201",
        )
        att2_user = make_user(
            "attendant2@oakridge.local",
            "Lakshmi",
            "Bai",
            "bus_attendant",
            school=school1,
            phone="+91 98450 22202",
        )
        make_user("teacher@oakridge.local", "Anjali", "Kapur", "teacher", school=school1)
        parent1_user = make_user(
            "parent1@oakridge.local",
            "Neha",
            "Gupta",
            "parent",
            school=school1,
            phone="+91 98450 33301",
        )
        parent2_user = make_user(
            "parent2@oakridge.local",
            "Sanjay",
            "Reddy",
            "parent",
            school=school1,
            phone="+91 98450 33302",
        )
        student1_user = make_user(
            "student1@oakridge.local", "Aarav", "Gupta", "student", school=school1
        )

        # 3. Drivers & Attendants
        d1, _ = DriverProfile.objects.get_or_create(
            user=driver1_user,
            defaults={
                "school": school1,
                "employee_id": "DRV-001",
                "license_number": "KA01-2020-0088123",
                "license_expiry": date.today() + timedelta(days=420),
                "experience_years": 9,
                "rating": Decimal("4.85"),
            },
        )
        d2, _ = DriverProfile.objects.get_or_create(
            user=driver2_user,
            defaults={
                "school": school1,
                "employee_id": "DRV-002",
                "license_number": "KA01-2018-0044512",
                "license_expiry": date.today() + timedelta(days=25),  # Expiring soon alert
                "experience_years": 12,
                "rating": Decimal("4.72"),
            },
        )
        a1, _ = AttendantProfile.objects.get_or_create(
            user=att1_user,
            defaults={"school": school1, "employee_id": "ATT-001", "first_aid_certified": True},
        )
        a2, _ = AttendantProfile.objects.get_or_create(
            user=att2_user,
            defaults={"school": school1, "employee_id": "ATT-002", "first_aid_certified": True},
        )

        # 4. Vehicles
        v1, _ = Vehicle.objects.get_or_create(
            registration_number="KA-01-F-4510",
            defaults={
                "school": school1,
                "fleet_code": "BUS-01",
                "manufacturer": "Tata",
                "model": "Starbus Ultra 36",
                "year": 2024,
                "seating_capacity": 36,
                "fuel_type": Vehicle.FuelType.DIESEL,
                "gps_device_id": "SIM-GPS-001",
                "insurance_expiry": date.today() + timedelta(days=210),
                "fitness_certificate_expiry": date.today() + timedelta(days=180),
                "pollution_certificate_expiry": date.today() + timedelta(days=90),
                "status": Vehicle.Status.ON_TRIP,
            },
        )
        v2, _ = Vehicle.objects.get_or_create(
            registration_number="KA-01-F-4512",
            defaults={
                "school": school1,
                "fleet_code": "BUS-02",
                "manufacturer": "Ashok Leyland",
                "model": "Sunshine 40",
                "year": 2023,
                "seating_capacity": 40,
                "fuel_type": Vehicle.FuelType.CNG,
                "gps_device_id": "SIM-GPS-002",
                "insurance_expiry": date.today() + timedelta(days=145),
                "status": Vehicle.Status.AVAILABLE,
            },
        )
        v3, _ = Vehicle.objects.get_or_create(
            registration_number="KA-01-F-4518",
            defaults={
                "school": school1,
                "fleet_code": "BUS-03",
                "manufacturer": "Eicher",
                "model": "Skyline Pro 32",
                "year": 2022,
                "seating_capacity": 32,
                "fuel_type": Vehicle.FuelType.ELECTRIC,
                "gps_device_id": "SIM-GPS-003",
                "insurance_expiry": date.today() + timedelta(days=18),  # Expiring soon
                "status": Vehicle.Status.UNDER_MAINTENANCE,
            },
        )
        Vehicle.objects.get_or_create(
            registration_number="KA-03-E-9901",
            defaults={
                "school": school2,
                "fleet_code": "GPA-BUS-01",
                "manufacturer": "Tata",
                "model": "Cityride 28",
                "year": 2024,
                "seating_capacity": 28,
                "status": Vehicle.Status.AVAILABLE,
            },
        )

        for v in (v1, v2, v3):
            GPSDevice.objects.get_or_create(
                device_id=v.gps_device_id,
                defaults={
                    "school": school1,
                    "vehicle": v,
                    "provider": "simulated",
                    "is_simulated": True,
                },
            )

        FuelRecord.objects.get_or_create(
            vehicle=v1,
            filled_date=date.today() - timedelta(days=2),
            defaults={
                "liters": Decimal("62.50"),
                "cost_total": Decimal("5875.00"),
                "odometer_km": Decimal("18420.00"),
                "vendor": "HP Fuel Station",
            },
        )

        # 5. Bus Stops
        stops_data = [
            (
                "STP-N1",
                "Indiranagar Metro",
                "North",
                "12.9784",
                "77.6408",
                time(7, 10),
                time(15, 45),
            ),
            ("STP-N2", "Domlur Flyover", "North", "12.9610", "77.6387", time(7, 22), time(15, 32)),
            ("STP-N3", "Koramangala BDA", "South", "12.9352", "77.6245", time(7, 35), time(15, 20)),
            (
                "STP-E1",
                "Whitefield Main Gate",
                "East",
                "12.9698",
                "77.7499",
                time(7, 5),
                time(15, 50),
            ),
            (
                "STP-E2",
                "Marathahalli Bridge",
                "East",
                "12.9591",
                "77.6974",
                time(7, 20),
                time(15, 35),
            ),
            (
                "STP-SCH",
                "Oakridge Main Gate",
                "Campus",
                "12.9716",
                "77.5946",
                time(7, 55),
                time(15, 0),
            ),
        ]
        stops = {}
        for code, name, zone, lat, lng, pick, drop in stops_data:
            s, _ = BusStop.objects.get_or_create(
                school=school1,
                code=code,
                defaults={
                    "name": name,
                    "zone": zone,
                    "latitude": Decimal(lat),
                    "longitude": Decimal(lng),
                    "default_pickup_time": pick,
                    "default_dropoff_time": drop,
                },
            )
            stops[code] = s

        # 6. Routes
        r1, _ = Route.objects.get_or_create(
            school=school1,
            code="RT-NORTH",
            defaults={
                "name": "North Express Corridor",
                "description": "Indiranagar to Oakridge Main Campus via Domlur and Koramangala",
                "start_point": "Indiranagar Metro",
                "end_point": "Oakridge Main Gate",
                "assigned_vehicle": v1,
                "assigned_driver": d1,
                "assigned_attendant": a1,
            },
        )
        r2, _ = Route.objects.get_or_create(
            school=school1,
            code="RT-EAST",
            defaults={
                "name": "East Whitefield Shuttle",
                "description": "Whitefield to Oakridge Main Campus via Marathahalli",
                "start_point": "Whitefield Main Gate",
                "end_point": "Oakridge Main Gate",
                "assigned_vehicle": v2,
                "assigned_driver": d2,
                "assigned_attendant": a2,
            },
        )
        for idx, code in enumerate(["STP-N1", "STP-N2", "STP-N3", "STP-SCH"], start=1):
            RouteStop.objects.get_or_create(
                route=r1,
                bus_stop=stops[code],
                defaults={
                    "sequence_order": idx,
                    "pickup_time": stops[code].default_pickup_time,
                    "dropoff_time": stops[code].default_dropoff_time,
                },
            )
        for idx, code in enumerate(["STP-E1", "STP-E2", "STP-SCH"], start=1):
            RouteStop.objects.get_or_create(
                route=r2,
                bus_stop=stops[code],
                defaults={
                    "sequence_order": idx,
                    "pickup_time": stops[code].default_pickup_time,
                    "dropoff_time": stops[code].default_dropoff_time,
                },
            )
        r1.recalculate_distance()
        r2.recalculate_distance()

        # 7. Parents & Students
        p1, _ = ParentProfile.objects.get_or_create(
            user=parent1_user, defaults={"school": school1, "address": "14, 12th Main, Indiranagar"}
        )
        p2, _ = ParentProfile.objects.get_or_create(
            user=parent2_user,
            defaults={"school": school1, "address": "88, Palm Meadows, Whitefield"},
        )

        students_spec = [
            (
                "OIS-2026-001",
                "Aarav",
                "Gupta",
                "Grade 6",
                "A",
                student1_user,
                p1,
                r1,
                stops["STP-N1"],
            ),
            ("OIS-2026-002", "Diya", "Gupta", "Grade 3", "B", None, p1, r1, stops["STP-N1"]),
            ("OIS-2026-003", "Rohan", "Reddy", "Grade 8", "A", None, p2, r2, stops["STP-E1"]),
            ("OIS-2026-004", "Meera", "Reddy", "Grade 5", "C", None, p2, r2, stops["STP-E2"]),
            ("OIS-2026-005", "Kabir", "Joshi", "Grade 7", "A", None, None, r1, stops["STP-N2"]),
            ("OIS-2026-006", "Ananya", "Pillai", "Grade 4", "B", None, None, r1, stops["STP-N3"]),
        ]
        student_objs = []
        for adm, fn, ln, cls, sec, s_user, parent_obj, route_obj, stop_obj in students_spec:
            st, _ = Student.objects.get_or_create(
                school=school1,
                admission_number=adm,
                defaults={
                    "user": s_user,
                    "academic_year": year,
                    "first_name": fn,
                    "last_name": ln,
                    "class_name": cls,
                    "section": sec,
                    "transport_status": Student.TransportStatus.ENROLLED,
                },
            )
            student_objs.append(st)
            if parent_obj:
                StudentGuardian.objects.get_or_create(
                    student=st,
                    parent=parent_obj,
                    defaults={"relationship": "parent", "is_primary": True},
                )
            StudentAllocation.objects.get_or_create(
                student=st,
                route=route_obj,
                is_active=True,
                defaults={
                    "school": school1,
                    "pickup_stop": stop_obj,
                    "dropoff_stop": stop_obj,
                    "effective_from": date(2026, 6, 1),
                    "assigned_by": super_admin,
                },
            )
        StudentMedicalNote.objects.get_or_create(
            student=student_objs[0],
            defaults={
                "blood_group": "O+",
                "allergies": "Peanuts",
                "safety_instructions": "Carry EpiPen in backpack.",
            },
        )

        # 8. Trips & GPS Locations
        now = timezone.now()
        t1, _ = Trip.objects.get_or_create(
            trip_code="TRP-RT-NORTH-AM",
            defaults={
                "school": school1,
                "route": r1,
                "vehicle": v1,
                "driver": d1,
                "attendant": a1,
                "service_date": date.today(),
                "direction": Trip.Direction.MORNING_PICKUP,
                "status": Trip.Status.IN_PROGRESS,
                "scheduled_start": now - timedelta(minutes=25),
                "actual_start": now - timedelta(minutes=22),
                "current_stop": stops["STP-N2"],
            },
        )
        t2, _ = Trip.objects.get_or_create(
            trip_code="TRP-RT-EAST-PM",
            defaults={
                "school": school1,
                "route": r2,
                "vehicle": v2,
                "driver": d2,
                "attendant": a2,
                "service_date": date.today(),
                "direction": Trip.Direction.AFTERNOON_DROPOFF,
                "status": Trip.Status.SCHEDULED,
                "scheduled_start": now + timedelta(hours=5),
            },
        )

        if not GPSLocation.objects.filter(vehicle=v1).exists():
            GPSLocation.objects.create(
                vehicle=v1,
                trip=t1,
                latitude=Decimal("12.968200"),
                longitude=Decimal("77.632100"),
                speed_kmh=Decimal("32.4"),
                heading=Decimal("245.0"),
                source="simulated",
                is_simulated=True,
                recorded_at=now - timedelta(seconds=18),
            )
        if not GPSLocation.objects.filter(vehicle=v2).exists():
            GPSLocation.objects.create(
                vehicle=v2,
                trip=None,
                latitude=Decimal("12.961200"),
                longitude=Decimal("77.711500"),
                speed_kmh=Decimal("0.0"),
                heading=Decimal("0.0"),
                source="simulated",
                is_simulated=True,
                recorded_at=now - timedelta(minutes=9),  # Intentionally stale
            )

        # 9. Attendance
        for st in student_objs[:2]:
            AttendanceRecord.objects.get_or_create(
                trip=t1,
                student=st,
                defaults={
                    "school": school1,
                    "route": r1,
                    "bus_stop": stops["STP-N1"],
                    "status": AttendanceRecord.Status.BOARDED,
                    "boarded_at": now - timedelta(minutes=15),
                    "recorded_by": att1_user,
                },
            )

        # 10. Finance
        fee_north, _ = FeeStructure.objects.get_or_create(
            school=school1,
            name="North Corridor Monthly Fee",
            defaults={
                "route": r1,
                "frequency": FeeStructure.Frequency.MONTHLY,
                "amount": Decimal("2800.00"),
                "late_fee_amount": Decimal("150.00"),
            },
        )
        inv1, _ = Invoice.objects.get_or_create(
            invoice_number="INV-202612-DEMO01",
            defaults={
                "school": school1,
                "student": student_objs[0],
                "fee_structure": fee_north,
                "period_label": "December 2026",
                "base_amount": Decimal("2800.00"),
                "discount_amount": Decimal("200.00"),
                "total_amount": Decimal("2600.00"),
                "paid_amount": Decimal("2600.00"),
                "due_date": date.today() + timedelta(days=5),
                "status": Invoice.Status.PAID,
            },
        )
        pay1, _ = Payment.objects.get_or_create(
            transaction_reference="TXN-DEMO-0001",
            defaults={
                "school": school1,
                "invoice": inv1,
                "amount": Decimal("2600.00"),
                "payment_method": Payment.Method.UPI,
                "is_test_payment": True,
                "recorded_by": accountant,
            },
        )
        Receipt.objects.get_or_create(
            payment=pay1, defaults={"receipt_number": "RCPT-202612-DEMO01", "issued_by": accountant}
        )

        Invoice.objects.get_or_create(
            invoice_number="INV-202612-DEMO02",
            defaults={
                "school": school1,
                "student": student_objs[2],
                "fee_structure": fee_north,
                "period_label": "December 2026",
                "base_amount": Decimal("2800.00"),
                "total_amount": Decimal("2800.00"),
                "paid_amount": Decimal("0.00"),
                "due_date": date.today() + timedelta(days=10),
                "status": Invoice.Status.PENDING,
            },
        )

        # 11. Maintenance, Incident, Notification, Support Ticket
        MaintenanceRecord.objects.get_or_create(
            vehicle=v3,
            title="Brake Pad Replacement & Annual Safety Check",
            defaults={
                "school": school1,
                "maintenance_type": MaintenanceRecord.MaintenanceType.REPAIR,
                "scheduled_date": date.today(),
                "vendor": "Eicher Fleet Service Center",
                "cost": Decimal("14500.00"),
                "status": MaintenanceRecord.Status.IN_PROGRESS,
            },
        )
        Incident.objects.get_or_create(
            incident_code="INC-202612-DEMO1",
            defaults={
                "school": school1,
                "incident_type": Incident.IncidentType.DELAY,
                "severity": Incident.Severity.MEDIUM,
                "status": Incident.Status.ACKNOWLEDGED,
                "title": "Minor traffic congestion near Domlur Flyover",
                "description": "Route RT-NORTH is running approximately 8 minutes behind schedule due to roadwork.",
                "vehicle": v1,
                "route": r1,
                "trip": t1,
                "reported_by": driver1_user,
            },
        )
        Notification.objects.get_or_create(
            recipient=parent1_user,
            event_type="attendance.boarded",
            title="Student Boarded: Aarav",
            defaults={
                "school": school1,
                "message": "Aarav Gupta boarded BUS-01 on route RT-NORTH at Indiranagar Metro.",
                "channel": Notification.Channel.IN_APP,
                "status": Notification.Status.DELIVERED,
            },
        )
        SupportTicket.objects.get_or_create(
            ticket_number="TKT-202612-DEMO1",
            defaults={
                "school": school1,
                "subject": "Request to shift morning pickup stop",
                "description": "We are relocating two blocks east starting January 2027 and would like to update Diya's stop.",
                "category": SupportTicket.Category.ROUTE,
                "priority": SupportTicket.Priority.MEDIUM,
                "created_by": parent1_user,
            },
        )

        self.stdout.write(self.style.SUCCESS("EduRoute demo data seeded successfully!"))
        self.stdout.write(f"Demo account password for all seeded accounts: {DEMO_PASSWORD}")
