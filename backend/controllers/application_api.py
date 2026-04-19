from flask_restful import Resource
from flask import request, send_file
from flask_security import auth_token_required, roles_required, current_user
from controllers.database import db
from controllers.model import Job, Application, Users, InterviewSchedule
from tasks import export_applications_csv, _send_email
from controllers.cache_utils import clear_all_cache
from datetime import datetime
import os

from validators.application_validators import (
    validate_application_submission,
    validate_application_status_transition,
)


def _send_application_status_email(student_email, student_name, company_name, company_email, hr_contact, job_title, status):
    status_content = {
        "Shortlisted": {
            "subject": f"Shortlisted: {job_title} at {company_name}",
            "headline": "Congratulations! You have been successfully shortlisted.",
            "next_step": "HR will contact you shortly for the next steps.",
        },
        "Selected": {
            "subject": f"Selected: {job_title} at {company_name}",
            "headline": "Congratulations! You have been selected for this opportunity.",
            "next_step": "Please stay in touch with the company HR team for onboarding or offer-related updates.",
        },
    }

    content = status_content.get(status)
    if not content or not student_email:
        return False

    html_body = (
        f"<p>Hello {student_name},</p>"
        f"<p>{content['headline']}</p>"
        f"<p>{content['next_step']}</p>"
        "<p><strong>Company details:</strong><br>"
        f"Company: {company_name}<br>"
        f"Company Email: {company_email or 'Not provided'}<br>"
        f"HR Contact: {hr_contact or 'Not provided'}<br>"
        f"Job Title: {job_title}</p>"
        "<p>Best wishes for your placement process.</p>"
    )
    text_body = (
        f"Hello {student_name},\n\n"
        f"{content['headline']}\n"
        f"{content['next_step']}\n\n"
        "Company details:\n"
        f"Company: {company_name}\n"
        f"Company Email: {company_email or 'Not provided'}\n"
        f"HR Contact: {hr_contact or 'Not provided'}\n"
        f"Job Title: {job_title}\n\n"
        "Best wishes for your placement process."
    )

    return _send_email(
        subject=content["subject"],
        html_body=html_body,
        text_body=text_body,
        to_email=student_email,
    )


def _send_interview_scheduled_email(
    student_email,
    student_name,
    company_name,
    company_email,
    hr_contact,
    job_title,
    interview,
):
    if not student_email or not interview or not interview.scheduled_at:
        return False

    schedule_text = interview.scheduled_at.strftime("%Y-%m-%d %H:%M")
    interview_mode = interview.mode or "Online"
    meeting_link = interview.meeting_link or "Not provided"
    notes = interview.notes or "No additional notes."

    html_body = (
        f"<p>Hello {student_name},</p>"
        f"<p>Your interview for <strong>{job_title}</strong> at <strong>{company_name}</strong> has been scheduled.</p>"
        "<p><strong>Interview details:</strong><br>"
        f"Date & Time: {schedule_text}<br>"
        f"Mode: {interview_mode}<br>"
        f"Meeting Link: {meeting_link}<br>"
        f"Notes: {notes}</p>"
        "<p><strong>Company details:</strong><br>"
        f"Company Email: {company_email or 'Not provided'}<br>"
        f"HR Contact: {hr_contact or 'Not provided'}</p>"
        "<p>Please be ready a few minutes early. All the best.</p>"
    )
    text_body = (
        f"Hello {student_name},\n\n"
        f"Your interview for {job_title} at {company_name} has been scheduled.\n\n"
        "Interview details:\n"
        f"Date & Time: {schedule_text}\n"
        f"Mode: {interview_mode}\n"
        f"Meeting Link: {meeting_link}\n"
        f"Notes: {notes}\n\n"
        "Company details:\n"
        f"Company Email: {company_email or 'Not provided'}\n"
        f"HR Contact: {hr_contact or 'Not provided'}\n\n"
        "Please be ready a few minutes early. All the best."
    )

    return _send_email(
        subject=f"Interview Scheduled: {job_title} at {company_name}",
        html_body=html_body,
        text_body=text_body,
        to_email=student_email,
    )


def _notification_failure_reason(student_email, mail_sent):
    if mail_sent:
        return None
    if not student_email:
        return "Student email is missing on the application profile."
    return "Mail send failed. Check backend logs for SMTP delivery errors."


def _serialize_interview(interview):
    if not interview:
        return None
    return {
        "scheduled_at": interview.scheduled_at.isoformat() if interview.scheduled_at else None,
        "mode": interview.mode,
        "meeting_link": interview.meeting_link,
        "notes": interview.notes,
    }


def _normalized_status(status):
    return {"Accepted": "Shortlisted", "Pending": "Applied"}.get(status, status)


class ApplicationsAPI(Resource):

    @auth_token_required
    @roles_required("student")
    def post(self):
        data = request.get_json()
        if not data:
            return {"message": "Application data required."}, 400

        job_id = data.get("job_id")
        if not job_id:
            return {"message": "Job ID is required."}, 400

        job = Job.query.get(job_id)
        if not job:
            return {"message": "Job not found."}, 404

        student_profile = current_user.student_profile
        if not student_profile:
            return {"message": "Student profile not found."}, 404

        errors = validate_application_submission(job, student_profile)
        if errors:
            return {"errors": errors}, 400

        application = Application(student_id=student_profile.id, job_id=job.id, status="Applied")

        try:
            db.session.add(application)
            db.session.commit()
            clear_all_cache()
        except Exception:
            db.session.rollback()
            return {"message": "You have already applied to this job."}, 400

        return {"message": "Application submitted successfully."}, 201

    @auth_token_required
    @roles_required("student")
    def get(self):
        student_profile = current_user.student_profile
        if not student_profile:
            return {"message": "Student profile not found."}, 404

        applications = Application.query.filter_by(student_id=student_profile.id).all()

        result = []
        for app in applications:
            result.append({
                "application_id": app.id,
                "job_id": app.job.id,
                "job_title": app.job.title,
                "company": app.job.company.company_name,
                "status": _normalized_status(app.status),
                "applied_at": app.applied_at.isoformat(),
                "interview": _serialize_interview(app.interview),
            })

        return result, 200


class JobApplicationsAPI(Resource):

    @auth_token_required
    @roles_required("company")
    def get(self, job_id):
        job = Job.query.get(job_id)
        if not job:
            return {"message": "Job not found."}, 404

        company_profile = current_user.company_profile
        if job.company_id != company_profile.id:
            return {"message": "Unauthorized."}, 403

        applications = Application.query.filter_by(job_id=job.id).all()
        result = []

        for app in applications:
            result.append({
                "application_id": app.id,
                "student_name": app.student.full_name,
                "cgpa": app.student.cgpa,
                "branch": app.student.branch,
                "status": _normalized_status(app.status),
                "applied_at": app.applied_at.isoformat(),
                "interview": _serialize_interview(app.interview),
            })

        return result, 200


class ApplicationStatusAPI(Resource):
    @auth_token_required
    @roles_required("company")
    def put(self, application_id):
        app = Application.query.get(application_id)
        if not app:
            return {"message": "Application not found."}, 404

        company_profile = current_user.company_profile
        if app.job.company_id != company_profile.id:
            return {"message": "Unauthorized."}, 403

        data = request.get_json()
        if not data:
            return {"message": "Status update required."}, 400

        raw_new_status = data.get("status")
        if not raw_new_status:
            return {"message": "Status is required."}, 400

        status_alias = {"Accepted": "Shortlisted", "Pending": "Applied"}
        if app.status in status_alias:
            app.status = status_alias[app.status]
        new_status = status_alias.get(raw_new_status, raw_new_status)

        transition_errors = validate_application_status_transition(app.status, new_status)
        if transition_errors:
            return {"errors": transition_errors}, 400

        app.status = new_status
        db.session.commit()
        clear_all_cache()

        mail_sent = False
        if new_status in {"Shortlisted", "Selected"}:
            student = app.student
            student_email = student.user.email if student and student.user else None
            if student_email:
                mail_sent = _send_application_status_email(
                    student_email=student_email,
                    student_name=student.full_name or "Student",
                    company_name=current_user.company_profile.company_name,
                    company_email=current_user.email,
                    hr_contact=current_user.company_profile.hr_contact,
                    job_title=app.job.title,
                    status=new_status,
                )

        response = {"message": "Application status updated successfully.", "status": new_status}
        response["notification_recipient"] = student_email
        if new_status == "Shortlisted":
            response["shortlist_email_sent"] = mail_sent
            response["shortlist_email_error"] = _notification_failure_reason(student_email, mail_sent)
        if new_status == "Selected":
            response["selection_email_sent"] = mail_sent
            response["selection_email_error"] = _notification_failure_reason(student_email, mail_sent)

        return response, 200


class ApplicationInterviewAPI(Resource):
    @auth_token_required
    @roles_required("company")
    def put(self, application_id):
        app = Application.query.get(application_id)
        if not app:
            return {"message": "Application not found."}, 404

        if app.job.company_id != current_user.company_profile.id:
            return {"message": "Unauthorized."}, 403

        data = request.get_json() or {}
        scheduled_at_raw = data.get("scheduled_at")
        if not scheduled_at_raw:
            return {"message": "scheduled_at is required (ISO format)."}, 400

        try:
            scheduled_at = datetime.fromisoformat(scheduled_at_raw)
        except ValueError:
            return {"message": "Invalid datetime format. Use ISO format."}, 400

        interview = app.interview
        if not interview:
            interview = InterviewSchedule(application_id=app.id, scheduled_at=scheduled_at)
            db.session.add(interview)

        interview.scheduled_at = scheduled_at
        interview.mode = data.get("mode", interview.mode or "Online")
        interview.meeting_link = data.get("meeting_link")
        interview.notes = data.get("notes")

        if app.status == "Applied":
            app.status = "Shortlisted"

        db.session.commit()
        clear_all_cache()

        student = app.student
        student_email = student.user.email if student and student.user else None
        interview_mail_sent = False
        if student_email:
            interview_mail_sent = _send_interview_scheduled_email(
                student_email=student_email,
                student_name=student.full_name or "Student",
                company_name=current_user.company_profile.company_name,
                company_email=current_user.email,
                hr_contact=current_user.company_profile.hr_contact,
                job_title=app.job.title,
                interview=interview,
            )

        return {
            "message": "Interview scheduled successfully.",
            "application_id": app.id,
            "status": app.status,
            "notification_recipient": student_email,
            "interview_email_sent": interview_mail_sent,
            "interview_email_error": _notification_failure_reason(student_email, interview_mail_sent),
            "interview": _serialize_interview(interview),
        }, 200


class ExportApplicationsAPI(Resource):
    @auth_token_required
    @roles_required("student")
    def post(self):
        export_applications_csv.delay(current_user.student_profile.id, current_user.email)
        return {"message": "CSV Export started! You will receive a notification once it is ready."}, 202


class ExportApplicationsDownloadAPI(Resource):
    @auth_token_required
    @roles_required("student")
    def get(self):
        student_id = current_user.student_profile.id
        csv_path = os.path.abspath(f"static/exports/applications_student_{student_id}.csv")
        if not os.path.exists(csv_path):
            return {"message": "CSV not ready yet. Please trigger export first."}, 404

        return send_file(csv_path, as_attachment=True, download_name=f"applications_student_{student_id}.csv")


class CompanyAllApplicationsAPI(Resource):
    @auth_token_required
    @roles_required("company")
    def get(self):
        company_profile = current_user.company_profile
        if not company_profile:
            return {"message": "Company profile not found."}, 404

        applications = Application.query.join(Job).filter(Job.company_id == company_profile.id).all()

        result = []
        for app in applications:
            result.append({
                "id": app.id,
                "student_name": app.student.full_name,
                "student_email": app.student.user.email if hasattr(app.student, "user") else "Email Hidden",
                "job_title": app.job.title,
                "cgpa": app.student.cgpa,
                "resume_link": app.student.resume_link or "#",
                "status": _normalized_status(app.status),
                "applied_at": app.applied_at.isoformat(),
                "interview": _serialize_interview(app.interview),
            })

        return result, 200


class AdminAllApplicationsAPI(Resource):
    @auth_token_required
    @roles_required("admin")
    def get(self):
        applications = Application.query.join(Job).all()

        result = []
        for app in applications:
            result.append({
                "id": app.id,
                "student_name": app.student.full_name,
                "student_email": app.student.user.email if app.student and app.student.user else None,
                "company_name": app.job.company.company_name,
                "company_email": app.job.company.user.email if app.job.company and app.job.company.user else None,
                "job_title": app.job.title,
                "status": _normalized_status(app.status),
                "applied_at": app.applied_at.isoformat(),
                "interview": _serialize_interview(app.interview),
            })

        return result, 200
