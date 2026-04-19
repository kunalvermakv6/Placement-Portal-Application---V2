from celery import shared_task
from controllers.model import StudentProfile, Application, Job, Users
from controllers.database import db
from datetime import datetime, timedelta
from flask import render_template, current_app
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from controllers.cache_utils import clear_all_cache
import csv
import json
import os
import smtplib
import urllib.request


def _cfg(name, default=None):
    try:
        value = current_app.config.get(name)
        if value is not None:
            return value
    except RuntimeError:
        pass
    return os.getenv(name, default)


def _parse_bool(value, default=False):
    if value is None:
        return default
    if isinstance(value, bool):
        return value
    return str(value).strip().lower() in {"1", "true", "yes", "on"}


def _parse_csv_list(raw_value):
    if raw_value is None:
        return []
    return [item.strip() for item in str(raw_value).split(",") if item.strip()]


def _is_student_eligible(job, student_profile):
    if job.eligibility_cgpa is not None:
        if student_profile.cgpa is None or student_profile.cgpa < job.eligibility_cgpa:
            return False

    if job.eligibility_branch:
        branches = _parse_csv_list(job.eligibility_branch)
        if branches and student_profile.branch not in branches:
            return False

    if job.eligibility_graduation_year:
        years = _parse_csv_list(job.eligibility_graduation_year)
        if years and str(student_profile.graduation_year) not in years:
            return False

    return True


def _send_email(subject, html_body, to_email, text_body=None):
    smtp_host = _cfg("SMTP_HOST")
    smtp_port = int(_cfg("SMTP_PORT", 587))
    smtp_username = _cfg("SMTP_USERNAME")
    smtp_password = _cfg("SMTP_PASSWORD")
    smtp_use_tls = _parse_bool(_cfg("SMTP_USE_TLS", "true"), default=True)
    mail_from = _cfg("MAIL_FROM", smtp_username or "noreply@placement-portal.local")

    if not smtp_host:
        print(f"[MAIL SKIPPED] SMTP_HOST not configured. Intended recipient: {to_email}")
        return False

    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"] = mail_from
    msg["To"] = to_email

    if text_body:
        msg.attach(MIMEText(text_body, "plain", "utf-8"))
    msg.attach(MIMEText(html_body, "html", "utf-8"))

    try:
        with smtplib.SMTP(smtp_host, smtp_port, timeout=20) as server:
            if smtp_use_tls:
                server.starttls()
            if smtp_username and smtp_password:
                server.login(smtp_username, smtp_password)
            server.sendmail(mail_from, [to_email], msg.as_string())
        return True
    except Exception as exc:
        print(f"[MAIL ERROR] Could not send mail to {to_email}: {exc}")
        return False


def _send_google_chat_message(message):
    webhook_url = _cfg("GOOGLE_CHAT_WEBHOOK_URL")
    if not webhook_url:
        return False

    payload = json.dumps({"text": message}).encode("utf-8")
    req = urllib.request.Request(
        webhook_url,
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=10):
            return True
    except Exception as exc:
        print(f"[CHAT ERROR] Could not post webhook message: {exc}")
        return False


@shared_task
def close_expired_drives():
    now = datetime.utcnow()
    expired_jobs = Job.query.filter(
        Job.status == "Approved",
        Job.closed_at.is_(None),
        Job.deadline.isnot(None),
        Job.deadline <= now,
    ).all()

    if not expired_jobs:
        return "No expired approved drives found."

    for job in expired_jobs:
        job.status = "Closed"
        job.closed_at = now

    db.session.commit()
    clear_all_cache()

    return f"Closed {len(expired_jobs)} expired drive(s)."


@shared_task
def send_daily_reminders():
    now = datetime.utcnow()
    tomorrow = now + timedelta(days=1)

    urgent_jobs = Job.query.filter(
        Job.deadline <= tomorrow,
        Job.deadline > now,
        Job.status == "Approved",
    ).all()

    if not urgent_jobs:
        return "No urgent jobs found for reminder window."

    urgent_job_ids = [job.id for job in urgent_jobs]
    existing_applications = Application.query.filter(Application.job_id.in_(urgent_job_ids)).all()
    applied_pairs = {(app.student_id, app.job_id) for app in existing_applications}

    students = StudentProfile.query.join(Users, StudentProfile.user_id == Users.id).filter(
        Users.active.is_(True),
        Users.is_blacklisted.is_(False),
    ).all()

    notified_students = 0

    for student in students:
        matching_jobs = []
        for job in urgent_jobs:
            if not _is_student_eligible(job, student):
                continue
            if (student.id, job.id) in applied_pairs:
                continue
            matching_jobs.append(job)

        if not matching_jobs or not student.user or not student.user.email:
            continue

        lines_html = []
        lines_text = []
        for job in matching_jobs:
            deadline_text = job.deadline.strftime("%Y-%m-%d %H:%M UTC") if job.deadline else "N/A"
            lines_html.append(
                f"<li><strong>{job.title}</strong> at {job.company.company_name} (Deadline: {deadline_text})</li>"
            )
            lines_text.append(f"- {job.title} at {job.company.company_name} (Deadline: {deadline_text})")

        student_name = student.full_name or "Student"
        html_body = (
            f"<h3>Hello {student_name},</h3>"
            "<p>You have upcoming placement application deadlines in the next 24 hours:</p>"
            f"<ul>{''.join(lines_html)}</ul>"
            "<p>Please apply before the deadlines.</p>"
        )
        text_body = (
            f"Hello {student_name},\n\n"
            "You have upcoming placement application deadlines in the next 24 hours:\n"
            f"{chr(10).join(lines_text)}\n\nPlease apply before the deadlines."
        )
        sent = _send_email(
            subject="Placement Reminder: Upcoming Application Deadlines",
            html_body=html_body,
            text_body=text_body,
            to_email=student.user.email,
        )
        if sent:
            notified_students += 1

    _send_google_chat_message(
        f"Daily reminder run complete. Urgent jobs: {len(urgent_jobs)}, Students notified: {notified_students}."
    )
    return f"Daily reminder run complete. Urgent jobs: {len(urgent_jobs)}, Students notified: {notified_students}."


@shared_task
def generate_monthly_report():
    report_end = datetime.utcnow()
    report_start = report_end - timedelta(days=30)

    stats = {
        "drives_created": Job.query.filter(Job.created_at >= report_start).count(),
        "drives_approved": Job.query.filter(
            Job.created_at >= report_start, Job.status == "Approved"
        ).count(),
        "drives_closed": Job.query.filter(Job.closed_at >= report_start).count(),
        "applications_submitted": Application.query.filter(
            Application.applied_at >= report_start
        ).count(),
        "students_selected": Application.query.filter(
            Application.applied_at >= report_start, Application.status == "Selected"
        ).count(),
    }

    admin_user = Users.query.filter(Users.roles.any(name="admin")).first()
    if not admin_user or not admin_user.email:
        return "Monthly report skipped: admin email not found."

    html_body = render_template(
        "monthly_report.html",
        stats=stats,
        report_start=report_start,
        report_end=report_end,
        generated_at=report_end,
    )
    text_body = (
        "Monthly Placement Activity Report\n"
        f"Period: {report_start.strftime('%Y-%m-%d')} to {report_end.strftime('%Y-%m-%d')}\n"
        f"Drives created: {stats['drives_created']}\n"
        f"Drives approved: {stats['drives_approved']}\n"
        f"Drives closed: {stats['drives_closed']}\n"
        f"Applications submitted: {stats['applications_submitted']}\n"
        f"Students selected: {stats['students_selected']}\n"
    )

    sent = _send_email(
        subject="Monthly Placement Activity Report",
        html_body=html_body,
        text_body=text_body,
        to_email=admin_user.email,
    )

    if sent:
        _send_google_chat_message("Monthly placement activity report sent to admin.")
        return "Monthly placement report generated and sent."

    return "Monthly placement report generated but email delivery failed."


@shared_task
def export_applications_csv(student_id, email):
    apps = Application.query.filter_by(student_id=student_id).all()

    os.makedirs("static/exports", exist_ok=True)
    filename = f"applications_student_{student_id}.csv"
    filepath = os.path.join("static/exports", filename)

    with open(filepath, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["Student ID", "Company", "Job Title", "Status", "Date"])
        for app in apps:
            writer.writerow(
                [
                    student_id,
                    app.job.company.company_name,
                    app.job.title,
                    app.status,
                    app.applied_at.isoformat(),
                ]
            )

    export_notice = (
        "<p>Your CSV export is ready.</p>"
        f"<p>File path: <code>{filepath}</code></p>"
    )
    _send_email(
        subject="Placement Application Export Ready",
        html_body=export_notice,
        text_body=f"Your CSV export is ready.\nFile path: {filepath}",
        to_email=email,
    )
    return f"CSV exported to {filepath}"
