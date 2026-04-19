from flask_restful import Resource
from flask_security import auth_token_required, roles_required
from controllers.database import db
from controllers.model import Job, Users
from controllers.model import CompanyProfile
from controllers.cache_utils import cache_get_json, cache_set_json
from flask import current_app
import os
import smtplib
import socket
import uuid
from datetime import datetime, timedelta, timezone
from sqlalchemy import text
from urllib.parse import urlparse


def _mail_cfg(name, default=None):
    value = current_app.config.get(name)
    if value is not None:
        return value
    return os.getenv(name, default)


def _as_bool(value, default=False):
    if value is None:
        return default
    if isinstance(value, bool):
        return value
    return str(value).strip().lower() in {"1", "true", "yes", "on"}


def _check_database():
    try:
        db.session.execute(text("SELECT 1"))
        return {"ok": True, "detail": "Database query succeeded."}
    except Exception as exc:
        return {"ok": False, "detail": "Database query failed.", "error": str(exc)}


def _check_socket_service(url, default_host="localhost", default_port=None):
    parsed = urlparse(url) if url else None
    host = parsed.hostname if parsed and parsed.hostname else default_host
    port = parsed.port if parsed and parsed.port else default_port

    if not host or not port:
        return {
            "ok": False,
            "detail": "Service URL is not configured.",
            "meta": {"host": host or "Not set", "port": port or "Not set"},
        }

    try:
        with socket.create_connection((host, port), timeout=3):
            return {
                "ok": True,
                "detail": "Socket connection succeeded.",
                "meta": {"host": host, "port": port},
            }
    except Exception as exc:
        return {
            "ok": False,
            "detail": "Socket connection failed.",
            "meta": {"host": host, "port": port},
            "error": str(exc),
        }


def _check_cache_backend():
    cache_ext = current_app.extensions.get("cache", {})
    backend = None
    try:
        backend = next(iter(cache_ext.values()))
    except Exception:
        backend = None

    if backend is None:
        return {"ok": False, "detail": "Cache backend is not available."}

    probe_key = f"health:cache:{uuid.uuid4().hex}"
    probe_value = "ok"
    try:
        backend.set(probe_key, probe_value, timeout=30)
        stored = backend.get(probe_key)
        backend.delete(probe_key)
        if stored in {probe_value, probe_value.encode("utf-8")}:
            return {"ok": True, "detail": "Cache read/write test passed."}
        return {"ok": False, "detail": "Cache returned an unexpected value."}
    except Exception as exc:
        return {"ok": False, "detail": "Cache read/write test failed.", "error": str(exc)}


def _check_celery_worker():
    celery_app = current_app.extensions.get("celery")
    if celery_app is None:
        return {"ok": False, "detail": "Celery app is not registered."}

    try:
        inspect = celery_app.control.inspect(timeout=1)
        result = inspect.ping() or {}
        workers = list(result.keys())
        if workers:
            return {
                "ok": True,
                "detail": f"Celery worker ping succeeded ({len(workers)} worker(s) responding).",
                "meta": {"workers": ", ".join(workers)},
            }
        return {
            "ok": False,
            "detail": "Celery broker is reachable, but no workers responded to ping.",
        }
    except Exception as exc:
        return {"ok": False, "detail": "Celery worker ping failed.", "error": str(exc)}


def _check_celery_beat():
    schedule_path = os.path.join(current_app.root_path, "celerybeat-schedule")
    if not os.path.exists(schedule_path):
        return {
            "ok": False,
            "detail": "Celery Beat schedule file was not found.",
            "meta": {"path": schedule_path},
        }

    try:
        modified_at = datetime.fromtimestamp(os.path.getmtime(schedule_path), tz=timezone.utc)
        age = datetime.now(timezone.utc) - modified_at
        is_recent = age <= timedelta(minutes=10)
        return {
            "ok": is_recent,
            "detail": (
                "Celery Beat schedule file looks active."
                if is_recent
                else "Celery Beat schedule file exists but has not been updated recently."
            ),
            "meta": {
                "path": schedule_path,
                "lastUpdated": modified_at.astimezone().isoformat(),
                "ageSeconds": int(age.total_seconds()),
            },
        }
    except Exception as exc:
        return {
            "ok": False,
            "detail": "Unable to inspect Celery Beat schedule file.",
            "meta": {"path": schedule_path},
            "error": str(exc),
        }


class AdminCompaniesAPI(Resource):

    @auth_token_required
    @roles_required("admin")
    def get(self):

        companies = CompanyProfile.query.all()

        return [
            {
                "id": c.id,
                "company_name": c.company_name,
                "approval_status": c.approval_status
            }
            for c in companies
        ], 200


class HealthCheckAPI(Resource):
    def get(self):
        return {
            "ok": True,
            "service": "backend",
            "message": "Backend API is reachable."
        }, 200
    
class AdminUsersAPI(Resource):

    @auth_token_required
    @roles_required("admin")
    def get(self):

        users = Users.query.all()

        return [
            {
                "id": u.id,
                "email": u.email,
                "is_blacklisted": u.is_blacklisted
            }
            for u in users
        ], 200


class AdminStatsAPI(Resource):
    @auth_token_required
    @roles_required("admin")
    def get(self):
        cached_stats = cache_get_json("admin:stats")
        if cached_stats:
            return cached_stats, 200

        # 1. Count Students by checking for the 'student' role
        total_students = Users.query.filter(Users.roles.any(name='student')).count()

        # 2. Count all registered companies
        total_companies = CompanyProfile.query.count()

        # 3. Count Placement Drives by status
        total_drives = Job.query.count()
        pending_drives = Job.query.filter_by(status='Pending').count()
        approved_drives = Job.query.filter_by(status='Approved').count()

        # 4. Count pending company approvals
        pending_companies = CompanyProfile.query.filter_by(approval_status='Pending').count()

        result = {
            "totalStudents": total_students,
            "totalCompanies": total_companies,
            "totalDrives": total_drives,
            "pendingDrives": pending_drives,
            "approvedDrives": approved_drives,
            "pendingActions": pending_companies + pending_drives
        }
        cache_set_json("admin:stats", result, timeout=120)
        return result, 200

class AdminStudentAPI(Resource):
    @auth_token_required
    @roles_required("admin")
    def get(self):
        # 1. Fetch only users with the 'student' role to prevent leaking Admin/Company data
        # We use a join with StudentProfile to get all details in one query
        students = Users.query.filter(Users.roles.any(name='student')).all()

        results = []
        for s in students:
            # 2. Whitelist: Only include exactly what the table needs
            student_data = {
                "id": s.id,
                "email": s.email,
                "is_blacklisted": s.is_blacklisted,
                "student_profile": None
            }

            # 3. Add profile details only if they exist
            if s.student_profile:
                student_data["student_profile"] = {
                    "full_name": s.student_profile.full_name,
                    "branch": s.student_profile.branch,
                    "cgpa": s.student_profile.cgpa,
                    "graduation_year": s.student_profile.graduation_year,
                    "resume_link": s.student_profile.resume_link
                }
            
            results.append(student_data)

        return results, 200


class AdminSMTPHealthAPI(Resource):
    @auth_token_required
    @roles_required("admin")
    def get(self):
        smtp_host = _mail_cfg("SMTP_HOST")
        smtp_port = int(_mail_cfg("SMTP_PORT", 587))
        smtp_username = _mail_cfg("SMTP_USERNAME")
        smtp_password = _mail_cfg("SMTP_PASSWORD")
        smtp_use_tls = _as_bool(_mail_cfg("SMTP_USE_TLS", "true"), default=True)
        mail_from = _mail_cfg("MAIL_FROM", smtp_username or "noreply@placement-portal.local")

        result = {
            "configured": bool(smtp_host),
            "host": smtp_host,
            "port": smtp_port,
            "use_tls": smtp_use_tls,
            "has_username": bool(smtp_username),
            "has_password": bool(smtp_password),
            "mail_from": mail_from,
        }

        if not smtp_host:
            result.update({
                "ok": False,
                "message": "SMTP is not configured. Set SMTP_HOST and related mail environment variables.",
            })
            return result, 200

        try:
            with smtplib.SMTP(smtp_host, smtp_port, timeout=10) as server:
                server.ehlo()
                if smtp_use_tls:
                    server.starttls()
                    server.ehlo()
                if smtp_username and smtp_password:
                    server.login(smtp_username, smtp_password)
            result.update({
                "ok": True,
                "message": "SMTP connectivity check passed.",
            })
            return result, 200
        except Exception as exc:
            result.update({
                "ok": False,
                "message": "SMTP connectivity check failed.",
                "error": str(exc),
            })
            return result, 200


class AdminSystemHealthAPI(Resource):
    @auth_token_required
    @roles_required("admin")
    def get(self):

        cache_key = "system:health"

        # 🔹 Step 1: Check cache
        cached = cache_get_json(cache_key)
        if cached:
            return cached, 200

        # 🔹 Step 2: Your existing logic (unchanged)
        broker_url = current_app.config.get("broker_url") or os.getenv("broker_url")
        cache_url = current_app.config.get("CACHE_REDIS_URL") or os.getenv("CACHE_REDIS_URL")

        smtp_result = AdminSMTPHealthAPI().get()[0]

        checks = [
            {
                "key": "backend-api",
                "title": "Backend API",
                "description": "Confirms authenticated admin requests can reach the backend.",
                "ok": True,
                "detail": "Backend API is reachable for authenticated admin requests.",
            },
            {
                "key": "database",
                "title": "Database",
                "description": "Runs a lightweight database query to verify persistence is available.",
                **_check_database(),
            },
            {
                "key": "redis-broker",
                "title": "Redis Broker",
                "description": "Checks connectivity to the Redis broker used by Celery.",
                **_check_socket_service(broker_url, default_port=6379),
            },
            {
                "key": "cache",
                "title": "Cache Service",
                "description": "Performs a cache write/read/delete probe against the configured cache backend.",
                **_check_cache_backend(),
            },
            {
                "key": "celery-worker",
                "title": "Celery Worker",
                "description": "Pings Celery workers through the broker to confirm background jobs can run.",
                **_check_celery_worker(),
            },
            {
                "key": "celery-beat",
                "title": "Celery Beat",
                "description": "Checks whether the Beat schedule state file exists and has been updated recently.",
                **_check_celery_beat(),
            },
            {
                "key": "mail-service",
                "title": "Mail Service Health",
                "description": "Checks mail configuration and SMTP server connectivity.",
                "ok": bool(smtp_result.get("ok")),
                "detail": smtp_result.get("message", "SMTP health response received."),
            },
        ]

        cache_socket = _check_socket_service(cache_url, default_port=6379)

        for check in checks:
            if check["key"] == "cache" and cache_socket.get("meta"):
                existing_meta = check.get("meta") or {}
                check["meta"] = {**cache_socket["meta"], **existing_meta}

        result = {
            "checks": checks,
            "summary": {
                "total": len(checks),
                "healthy": len([c for c in checks if c.get("ok")]),
            },
        }

        # 🔹 Step 3: Cache for 2 minutes
        cache_set_json(cache_key, result, timeout=120)

        return result, 200