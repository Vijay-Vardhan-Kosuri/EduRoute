"""Shared GitHub PR automation engine for EduRoute Developer 1 and Developer 2."""
from __future__ import annotations

import argparse
from dataclasses import dataclass
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request


@dataclass(frozen=True)
class PRSpec:
    number: int
    phase: str
    title: str
    branch: str
    commit_message: str


ALL_PRS: list[PRSpec] = [
    # PHASE 01 - PROJECT FOUNDATION (PR 001-008)
    PRSpec(1, "Phase 01", "PR 001 – Initialize EduRoute project structure", "feature/project-foundation", "chore: initialize EduRoute monorepo structure"),
    PRSpec(2, "Phase 01", "PR 002 – Configure Django backend environment", "feature/django-configuration", "chore: configure Django backend and application settings"),
    PRSpec(3, "Phase 01", "PR 003 – Initialize React TypeScript frontend", "feature/react-frontend", "feat: initialize React TypeScript frontend application"),
    PRSpec(4, "Phase 01", "PR 004 – Configure Tailwind styling system", "feature/tailwind-configuration", "chore: configure Tailwind and global design tokens"),
    PRSpec(5, "Phase 01", "PR 005 – Configure MySQL database connectivity", "feature/mysql-configuration", "feat: configure MySQL database connection and environment settings"),
    PRSpec(6, "Phase 01", "PR 006 – Establish shared frontend components", "feature/shared-components", "feat: add reusable buttons forms modals and loading states"),
    PRSpec(7, "Phase 01", "PR 007 – Configure Docker development environment", "feature/docker-environment", "chore: containerize EduRoute frontend backend and database services"),
    PRSpec(8, "Phase 01", "PR 008 – Add application architecture documentation", "docs/application-architecture", "docs: document EduRoute architecture and module responsibilities"),

    # PHASE 02 - AUTHENTICATION AND RBAC (PR 009-018)
    PRSpec(9, "Phase 02", "PR 009 – Implement custom user model", "feature/custom-user-model", "feat: implement custom user model with account status management"),
    PRSpec(10, "Phase 02", "PR 010 – Implement user registration APIs", "feature/user-registration", "feat: add user registration and validation endpoints"),
    PRSpec(11, "Phase 02", "PR 011 – Implement JWT authentication", "feature/jwt-authentication", "feat: implement JWT login refresh and logout workflows"),
    PRSpec(12, "Phase 02", "PR 012 – Implement password recovery", "feature/password-recovery", "feat: add secure password reset and recovery workflow"),
    PRSpec(13, "Phase 02", "PR 013 – Implement configurable role management", "feature/role-management", "feat: introduce configurable role creation and assignment"),
    PRSpec(14, "Phase 02", "PR 014 – Implement granular permission management", "feature/permission-management", "feat: add role permission mapping and authorization services"),
    PRSpec(15, "Phase 02", "PR 015 – Implement backend RBAC enforcement", "feature/backend-rbac", "feat: enforce role and object level permissions across APIs"),
    PRSpec(16, "Phase 02", "PR 016 – Implement protected frontend navigation", "feature/protected-navigation", "feat: add permission aware frontend routes and navigation"),
    PRSpec(17, "Phase 02", "PR 017 – Implement user profile management", "feature/user-profiles", "feat: add user profile editing and account management"),
    PRSpec(18, "Phase 02", "PR 018 – Implement authentication audit logging", "feature/auth-audit-logs", "feat: record authentication events and permission changes"),

    # PHASE 03 - SCHOOL, STUDENT AND PARENT MANAGEMENT (PR 019-028)
    PRSpec(19, "Phase 03", "PR 019 – Implement school registration and management", "feature/school-management", "feat: implement school profiles and administrative management"),
    PRSpec(20, "Phase 03", "PR 020 – Implement school level data isolation", "feature/school-data-isolation", "feat: enforce school scoped access across application records"),
    PRSpec(21, "Phase 03", "PR 021 – Implement academic year management", "feature/academic-years", "feat: add academic year configuration and enrollment association"),
    PRSpec(22, "Phase 03", "PR 022 – Implement student registration", "feature/student-registration", "feat: implement student profiles and admission number validation"),
    PRSpec(23, "Phase 03", "PR 023 – Implement student directory and filtering", "feature/student-directory", "feat: add searchable and filterable student directory"),
    PRSpec(24, "Phase 03", "PR 024 – Implement parent and guardian management", "feature/parent-management", "feat: add parent profiles and emergency contact management"),
    PRSpec(25, "Phase 03", "PR 025 – Implement parent child relationship management", "feature/guardian-relationships", "feat: support multiple guardians and enforce student ownership"),
    PRSpec(26, "Phase 03", "PR 026 – Implement student document management", "feature/student-documents", "feat: add secure student document upload and retrieval"),
    PRSpec(27, "Phase 03", "PR 027 – Implement bulk student import", "feature/student-import", "feat: support validated CSV and Excel student imports"),
    PRSpec(28, "Phase 03", "PR 028 – Build student and parent management interface", "feature/student-parent-ui", "feat: integrate student registration and guardian management screens"),

    # PHASE 04 - VEHICLE, DRIVER AND STAFF MANAGEMENT (PR 029-037)
    PRSpec(29, "Phase 04", "PR 029 – Implement vehicle registration", "feature/vehicle-registration", "feat: add vehicle registration and capacity management"),
    PRSpec(30, "Phase 04", "PR 030 – Implement vehicle compliance documentation", "feature/vehicle-documents", "feat: manage insurance fitness and pollution certificates"),
    PRSpec(31, "Phase 04", "PR 031 – Implement vehicle availability management", "feature/vehicle-availability", "feat: manage vehicle availability and assignment eligibility"),
    PRSpec(32, "Phase 04", "PR 032 – Implement driver registration", "feature/driver-registration", "feat: add driver profiles and employment information"),
    PRSpec(33, "Phase 04", "PR 033 – Implement driver license validation", "feature/driver-license", "feat: validate driver license details and expiry dates"),
    PRSpec(34, "Phase 04", "PR 034 – Implement driver attendance and availability", "feature/driver-attendance", "feat: manage driver attendance leave and availability records"),
    PRSpec(35, "Phase 04", "PR 035 – Implement bus attendant management", "feature/attendant-management", "feat: introduce bus attendant profiles and assignments"),
    PRSpec(36, "Phase 04", "PR 036 – Implement vehicle maintenance records", "feature/vehicle-maintenance", "feat: maintain vehicle service history and repair records"),
    PRSpec(37, "Phase 04", "PR 037 – Build fleet management interface", "feature/fleet-management-ui", "feat: build vehicle driver and attendant management screens"),

    # PHASE 05 - ROUTES AND STUDENT ALLOCATION (PR 038-047)
    PRSpec(38, "Phase 05", "PR 038 – Implement bus stop management", "feature/bus-stop-management", "feat: add bus stop registration and coordinate validation"),
    PRSpec(39, "Phase 05", "PR 039 – Implement transport route management", "feature/route-management", "feat: add route creation editing and activation workflows"),
    PRSpec(40, "Phase 05", "PR 040 – Implement route stop sequencing", "feature/route-stop-sequencing", "feat: configure ordered stops and pickup drop off schedules"),
    PRSpec(41, "Phase 05", "PR 041 – Integrate interactive maps", "feature/leaflet-maps", "feat: integrate Leaflet and display school transport locations"),
    PRSpec(42, "Phase 05", "PR 042 – Implement route distance calculation", "feature/route-distance", "feat: calculate route distance and estimated travel duration"),
    PRSpec(43, "Phase 05", "PR 043 – Implement vehicle route assignment", "feature/vehicle-route-assignment", "feat: assign eligible vehicles to transport routes"),
    PRSpec(44, "Phase 05", "PR 044 – Implement driver route assignment", "feature/driver-route-assignment", "feat: assign available drivers to scheduled transport routes"),
    PRSpec(45, "Phase 05", "PR 045 – Implement student transport allocation", "feature/student-allocation", "feat: allocate students to routes and validate seat availability"),
    PRSpec(46, "Phase 05", "PR 046 – Implement allocation reassignment history", "feature/allocation-history", "feat: track student route changes and allocation history"),
    PRSpec(47, "Phase 05", "PR 047 – Build route and allocation management interface", "feature/route-allocation-ui", "feat: integrate route stop and student allocation screens"),

    # PHASE 06 - TRIPS AND ATTENDANCE (PR 048-057)
    PRSpec(48, "Phase 06", "PR 048 – Implement trip scheduling", "feature/trip-scheduling", "feat: introduce scheduled trips and route associations"),
    PRSpec(49, "Phase 06", "PR 049 – Implement trip assignment validation", "feature/trip-assignment-validation", "feat: prevent conflicting driver and vehicle trip assignments"),
    PRSpec(50, "Phase 06", "PR 050 – Implement trip status lifecycle", "feature/trip-status", "feat: manage trip scheduling progress and completion states"),
    PRSpec(51, "Phase 06", "PR 051 – Build driver trip management interface", "feature/driver-trip-ui", "feat: add driver dashboard and assigned trip controls"),
    PRSpec(52, "Phase 06", "PR 052 – Implement student attendance records", "feature/transport-attendance", "feat: create trip linked student attendance records"),
    PRSpec(53, "Phase 06", "PR 053 – Implement student boarding workflow", "feature/boarding-attendance", "feat: record student boarding events with timestamps"),
    PRSpec(54, "Phase 06", "PR 054 – Implement student drop off workflow", "feature/dropoff-attendance", "feat: record student drop off events and validate attendance sequence"),
    PRSpec(55, "Phase 06", "PR 055 – Build mobile attendant attendance interface", "feature/attendant-attendance-ui", "feat: add mobile friendly student boarding and drop off interface"),
    PRSpec(56, "Phase 06", "PR 056 – Implement attendance reporting", "feature/attendance-reports", "feat: generate route and student attendance reports"),
    PRSpec(57, "Phase 06", "PR 057 – Implement trip history dashboard", "feature/trip-history", "feat: display completed delayed and active trip summaries"),

    # PHASE 07 - GPS AND NOTIFICATIONS (PR 058-067)
    PRSpec(58, "Phase 07", "PR 058 – Implement GPS location storage", "feature/gps-storage", "feat: store vehicle GPS coordinates and location timestamps"),
    PRSpec(59, "Phase 07", "PR 059 – Implement GPS ingestion API", "feature/gps-ingestion", "feat: receive and validate vehicle GPS location updates"),
    PRSpec(60, "Phase 07", "PR 060 – Implement GPS simulation service", "feature/gps-simulator", "feat: simulate vehicle movement along assigned routes"),
    PRSpec(61, "Phase 07", "PR 061 – Implement real time WebSocket tracking", "feature/websocket-tracking", "feat: broadcast authorized vehicle location updates over WebSockets"),
    PRSpec(62, "Phase 07", "PR 062 – Build live bus tracking map", "feature/live-bus-tracking", "feat: display live bus locations and route progress on maps"),
    PRSpec(63, "Phase 07", "PR 063 – Implement estimated arrival calculations", "feature/estimated-arrival", "feat: calculate bus arrival estimates from available location data"),
    PRSpec(64, "Phase 07", "PR 064 – Implement notification management", "feature/notification-system", "feat: add notification templates preferences and delivery records"),
    PRSpec(65, "Phase 07", "PR 065 – Implement boarding and drop off notifications", "feature/attendance-notifications", "feat: notify guardians about student boarding and drop off events"),
    PRSpec(66, "Phase 07", "PR 066 – Implement transport delay and emergency alerts", "feature/transport-alerts", "feat: notify guardians about transport delays and emergency events"),
    PRSpec(67, "Phase 07", "PR 067 – Integrate email and SMS providers", "feature/notification-providers", "feat: integrate configurable email and SMS notification adapters"),

    # PHASE 08 - FINANCE AND MAINTENANCE (PR 068-076)
    PRSpec(68, "Phase 08", "PR 068 – Implement transport fee configuration", "feature/transport-fees", "feat: configure route based monthly and term transport fees"),
    PRSpec(69, "Phase 08", "PR 069 – Implement student fee assignment", "feature/student-fees", "feat: assign student transport fees and apply discounts"),
    PRSpec(70, "Phase 08", "PR 070 – Implement invoice generation", "feature/invoice-generation", "feat: generate transport invoices with due dates and status tracking"),
    PRSpec(71, "Phase 08", "PR 071 – Implement payment management", "feature/payment-management", "feat: record transport payments and prevent duplicate transactions"),
    PRSpec(72, "Phase 08", "PR 072 – Implement payment gateway integration", "feature/payment-gateway", "feat: add payment gateway adapter and webhook verification"),
    PRSpec(73, "Phase 08", "PR 073 – Implement receipts and financial reports", "feature/financial-reports", "feat: generate payment receipts and outstanding balance reports"),
    PRSpec(74, "Phase 08", "PR 074 – Implement preventive maintenance scheduling", "feature/maintenance-scheduling", "feat: schedule vehicle servicing and maintenance reminders"),
    PRSpec(75, "Phase 08", "PR 075 – Implement vehicle inspection management", "feature/vehicle-inspections", "feat: record vehicle inspection results and maintenance defects"),
    PRSpec(76, "Phase 08", "PR 076 – Build finance and maintenance dashboards", "feature/finance-maintenance-ui", "feat: integrate transport finance and fleet maintenance interfaces"),

    # PHASE 09 - EMERGENCY AND ANALYTICS (PR 077-084)
    PRSpec(77, "Phase 09", "PR 077 – Implement transport incident management", "feature/incident-management", "feat: manage transport incidents and severity classifications"),
    PRSpec(78, "Phase 09", "PR 078 – Implement emergency reporting", "feature/emergency-reporting", "feat: allow drivers to report breakdowns and emergency incidents"),
    PRSpec(79, "Phase 09", "PR 079 – Implement incident resolution workflow", "feature/incident-resolution", "feat: assign incident responders and maintain resolution history"),
    PRSpec(80, "Phase 09", "PR 080 – Implement transport support tickets", "feature/support-tickets", "feat: add parent and school transport support ticket management"),
    PRSpec(81, "Phase 09", "PR 081 – Implement support communication", "feature/support-communication", "feat: maintain support ticket conversations and internal notes"),
    PRSpec(82, "Phase 09", "PR 082 – Implement transport operational analytics", "feature/transport-analytics", "feat: calculate route utilization occupancy and trip performance metrics"),
    PRSpec(83, "Phase 09", "PR 083 – Implement fleet performance analytics", "feature/fleet-analytics", "feat: analyze vehicle usage driver activity and maintenance trends"),
    PRSpec(84, "Phase 09", "PR 084 – Implement report export functionality", "feature/report-exports", "feat: export authorized transport reports to CSV Excel and PDF"),

    # PHASE 10 - TESTING AND QUALITY ENGINEERING (PR 085-094)
    PRSpec(85, "Phase 10", "PR 085 – Add backend authentication tests", "test/backend-authentication", "test: cover registration login token refresh and password recovery"),
    PRSpec(86, "Phase 10", "PR 086 – Add RBAC and data isolation tests", "test/rbac-data-isolation", "test: verify role permissions parent ownership and school isolation"),
    PRSpec(87, "Phase 10", "PR 087 – Add student and parent management tests", "test/student-parent-management", "test: cover student registration guardian relationships and imports"),
    PRSpec(88, "Phase 10", "PR 088 – Add vehicle and driver management tests", "test/fleet-management", "test: verify vehicle availability driver eligibility and maintenance restrictions"),
    PRSpec(89, "Phase 10", "PR 089 – Add route and allocation tests", "test/routes-allocations", "test: cover route stop sequencing and student capacity validation"),
    PRSpec(90, "Phase 10", "PR 090 – Add trip and attendance tests", "test/trips-attendance", "test: validate trip transitions boarding and drop off workflows"),
    PRSpec(91, "Phase 10", "PR 091 – Add GPS and notification tests", "test/gps-notifications", "test: cover GPS updates WebSocket access and notification delivery"),
    PRSpec(92, "Phase 10", "PR 092 – Add finance and incident tests", "test/finance-incidents", "test: verify payment processing invoices and emergency workflows"),
    PRSpec(93, "Phase 10", "PR 093 – Add frontend component tests", "test/frontend-components", "test: cover frontend forms navigation tables and dashboard components"),
    PRSpec(94, "Phase 10", "PR 094 – Add end to end application tests", "test/end-to-end", "test: validate complete school transportation user journeys"),

    # PHASE 11 - SECURITY AND CI/CD (PR 095-102)
    PRSpec(95, "Phase 11", "PR 095 – Configure backend GitHub Actions workflow", "ci/backend-workflow", "ci: automate Django checks migrations and backend tests"),
    PRSpec(96, "Phase 11", "PR 096 – Configure frontend GitHub Actions workflow", "ci/frontend-workflow", "ci: automate TypeScript validation frontend tests and production builds"),
    PRSpec(97, "Phase 11", "PR 097 – Add integration and security workflows", "ci/integration-security", "ci: add integration testing and dependency security checks"),
    PRSpec(98, "Phase 11", "PR 098 – Implement API rate limiting", "security/api-rate-limiting", "security: throttle authentication and sensitive API requests"),
    PRSpec(99, "Phase 11", "PR 099 – Strengthen document upload security", "security/document-uploads", "security: validate uploaded documents and restrict unauthorized access"),
    PRSpec(100, "Phase 11", "PR 100 – Extend administrative audit trails", "feature/administrative-audit", "feat: track sensitive student allocation and financial record changes"),
    PRSpec(101, "Phase 11", "PR 101 – Optimize database queries and indexes", "perf/database-optimization", "perf: optimize transport queries and add frequently used indexes"),
    PRSpec(102, "Phase 11", "PR 102 – Implement background task processing", "feature/background-processing", "feat: configure Celery tasks for notifications and maintenance reminders"),

    # PHASE 12 - DOCUMENTATION AND RELEASE (PR 103-110)
    PRSpec(103, "Phase 12", "PR 103 – Add API documentation", "docs/api-documentation", "docs: publish OpenAPI schemas and endpoint documentation"),
    PRSpec(104, "Phase 12", "PR 104 – Add database schema documentation", "docs/database-schema", "docs: document database relationships and entity diagrams"),
    PRSpec(105, "Phase 12", "PR 105 – Add RBAC permission documentation", "docs/rbac-reference", "docs: publish role permission matrix and access control reference"),
    PRSpec(106, "Phase 12", "PR 106 – Add developer installation guide", "docs/developer-guide", "docs: document backend frontend and Docker installation"),
    PRSpec(107, "Phase 12", "PR 107 – Add role based user manuals", "docs/user-manuals", "docs: publish administrator driver parent and accountant guides"),
    PRSpec(108, "Phase 12", "PR 108 – Improve application error handling", "fix/error-handling", "fix: standardize API errors and frontend validation feedback"),
    PRSpec(109, "Phase 12", "PR 109 – Complete frontend backend integration", "feature/final-integration", "fix: resolve integration issues across transport management workflows"),
    PRSpec(110, "Phase 12", "PR 110 – Finalize production readiness", "chore/production-readiness", "chore: finalize EduRoute release validation and deployment documentation"),
]


def _run_git(args: list[str], cwd: Path, check: bool = True, env: dict[str, str] | None = None) -> subprocess.CompletedProcess:
    merged_env = os.environ.copy()
    if env:
        merged_env.update(env)
    return subprocess.run(
        ["git", *args],
        cwd=str(cwd),
        text=True,
        capture_output=True,
        check=check,
        env=merged_env,
    )


def _detect_repo_slug(cwd: Path) -> str:
    res = _run_git(["remote", "get-url", "origin"], cwd=cwd, check=False)
    url = res.stdout.strip()
    match = re.search(r"github\.com[:/]([^/]+/[^/.]+?)(?:\.git)?$", url)
    if not match:
        raise RuntimeError(f"Could not parse GitHub owner/repo from origin remote: '{url}'. Pass --repo owner/name.")
    return match.group(1)


def _github_api(method: str, path: str, token: str, payload: dict | None = None) -> tuple[int, dict]:
    url = f"https://api.github.com{path}"
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    req = urllib.request.Request(
        url,
        data=data,
        method=method,
        headers={
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
            "Content-Type": "application/json",
            "User-Agent": "EduRoute-PR-Automation",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            body = resp.read().decode("utf-8")
            return resp.status, json.loads(body) if body else {}
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        try:
            parsed = json.loads(body)
        except Exception:
            parsed = {"message": body}
        return exc.code, parsed


def _wait_for_checks(owner_repo: str, sha: str, token: str, timeout_s: int = 300) -> None:
    deadline = time.time() + timeout_s
    while time.time() < deadline:
        code, data = _github_api("GET", f"/repos/{owner_repo}/commits/{sha}/check-runs", token)
        if code == 200:
            runs = data.get("check_runs", [])
            if runs and all(r.get("status") == "completed" for r in runs):
                return
        time.sleep(5)


def run_automation(
    *,
    developer_label: str,
    prs: list[PRSpec],
    name_env: str,
    email_env: str,
    token_env: str,
    argv: list[str] | None = None,
) -> int:
    parser = argparse.ArgumentParser(description=f"EduRoute {developer_label} PR Automation")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("list", help="List PRs assigned to this developer")

    run_p = sub.add_parser("run-all", help="Create branches, commits, PRs, and optionally push/merge")
    run_p.add_argument("--push", action="store_true", help="Push branches to origin")
    run_p.add_argument("--merge", action="store_true", help="Create and merge PRs via GitHub API")
    run_p.add_argument("--allow-empty", action="store_true", help="Allow empty commits for PR branches")
    run_p.add_argument("--no-wait", action="store_true", help="Merge immediately without waiting for CI checks")
    run_p.add_argument("--base", default="main", help="Base branch (default: main)")
    run_p.add_argument("--repo", default="", help="GitHub owner/repo (auto-detected from origin if omitted)")
    run_p.add_argument("--start", type=int, default=1, help="Minimum PR number to process")
    run_p.add_argument("--end", type=int, default=110, help="Maximum PR number to process")
    run_p.add_argument("--dry-run", action="store_true", help="Print planned actions without modifying git/GitHub")

    args = parser.parse_args(argv)
    repo_root = Path(__file__).resolve().parent.parent

    if args.command == "list":
        print(f"{developer_label} assigned PRs ({len(prs)} total):")
        for pr in prs:
            print(f"  PR {pr.number:03d} | {pr.phase} | {pr.branch} | {pr.title}")
        return 0

    selected = [p for p in prs if args.start <= p.number <= args.end]
    git_name = os.environ.get(name_env, "").strip()
    git_email = os.environ.get(email_env, "").strip()
    token = os.environ.get(token_env, "").strip()

    if not git_name or not git_email:
        print(f"ERROR: Set {name_env} and {email_env} environment variables.", file=sys.stderr)
        return 1
    if (args.push or args.merge) and not token and not args.dry_run:
        print(f"ERROR: Set {token_env} environment variable when using --push or --merge.", file=sys.stderr)
        return 1

    owner_repo = args.repo or _detect_repo_slug(repo_root)
    owner = owner_repo.split("/")[0]
    auth_remote = f"https://x-access-token:{token}@github.com/{owner_repo}.git" if token else "origin"

    git_env = {
        "GIT_AUTHOR_NAME": git_name,
        "GIT_AUTHOR_EMAIL": git_email,
        "GIT_COMMITTER_NAME": git_name,
        "GIT_COMMITTER_EMAIL": git_email,
    }

    if not args.dry_run and args.push:
        _run_git(["fetch", auth_remote, args.base], cwd=repo_root)
        _run_git(["checkout", args.base], cwd=repo_root)
        _run_git(["pull", "--ff-only", auth_remote, args.base], cwd=repo_root, check=False)

    for pr in selected:
        print(f"\n[{developer_label}] {pr.title} ({pr.branch})")
        if args.dry_run:
            print(f"  DRY-RUN: branch={pr.branch} commit='{pr.commit_message}' push={args.push} merge={args.merge}")
            continue

        _run_git(["checkout", args.base], cwd=repo_root)
        _run_git(["checkout", "-B", pr.branch], cwd=repo_root)

        commit_args = ["commit", "-m", pr.commit_message]
        if args.allow_empty:
            commit_args.append("--allow-empty")
        _run_git(commit_args, cwd=repo_root, env=git_env)
        head_sha = _run_git(["rev-parse", "HEAD"], cwd=repo_root).stdout.strip()

        if args.push:
            _run_git(["push", "-u", auth_remote, pr.branch, "--force-with-lease"], cwd=repo_root)
            print(f"  Pushed {pr.branch} ({head_sha[:7]})")

        if args.merge:
            # Check if PR already exists for head branch
            code, existing = _github_api(
                "GET", f"/repos/{owner_repo}/pulls?head={owner}:{pr.branch}&state=open", token
            )
            if code == 200 and isinstance(existing, list) and existing:
                pr_number = existing[0]["number"]
                print(f"  Reusing open PR #{pr_number}")
            else:
                code, created = _github_api(
                    "POST",
                    f"/repos/{owner_repo}/pulls",
                    token,
                    {
                        "title": pr.title,
                        "head": pr.branch,
                        "base": args.base,
                        "body": f"**{pr.phase}**\n\n- Branch: `{pr.branch}`\n- Commit: `{pr.commit_message}`\n- Author: {git_name}",
                    },
                )
                if code not in (200, 201):
                    print(f"  WARNING: Failed to create PR ({code}): {created.get('message')}", file=sys.stderr)
                    continue
                pr_number = created["number"]
                print(f"  Created PR #{pr_number}: {created.get('html_url')}")

            if not args.no_wait:
                print("  Waiting for CI checks...")
                _wait_for_checks(owner_repo, head_sha, token)

            m_code, merged = _github_api(
                "PUT",
                f"/repos/{owner_repo}/pulls/{pr_number}/merge",
                token,
                {"merge_method": "merge", "commit_title": f"{pr.title} (#{pr_number})"},
            )
            if m_code == 200:
                print(f"  Merged PR #{pr_number}")
                _run_git(["checkout", args.base], cwd=repo_root)
                _run_git(["pull", "--ff-only", auth_remote, args.base], cwd=repo_root, check=False)
                _github_api("DELETE", f"/repos/{owner_repo}/git/refs/heads/{pr.branch}", token)
            else:
                print(f"  WARNING: Merge failed ({m_code}): {merged.get('message')}", file=sys.stderr)

    if not args.dry_run:
        _run_git(["checkout", args.base], cwd=repo_root, check=False)
    print(f"\n[{developer_label}] Completed {len(selected)} PR(s).")
    return 0
