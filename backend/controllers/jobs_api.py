from flask_restful import Resource
from flask import request
from flask_security import auth_token_required, roles_required, roles_accepted, current_user
from sqlalchemy import or_
from controllers.database import db
from controllers.model import Job, CompanyProfile
from validators.job_validator import validate_job_creation, validate_job_status_update
from datetime import datetime
from controllers.cache_utils import cache_get_json, cache_set_json, clear_all_cache


class JobsAPI(Resource):

    @auth_token_required
    @roles_required("company")
    def post(self):
        data = request.get_json()
        if not data:
            return {"message": "Job data required."}, 400

        errors = validate_job_creation(data)
        if errors:
            return {"errors": errors}, 400

        company_profile = CompanyProfile.query.filter_by(user_id=current_user.id).first()
        if not company_profile:
            return {"message": "Company profile not found."}, 404

        if company_profile.approval_status != "Approved":
            return {"message": "Your company is not approved yet."}, 403

        job = Job(
            company_id=company_profile.id,
            title=data["title"],
            description=data["description"],
            package=data.get("package"),
            location=data.get("location"),
            eligibility_cgpa=data.get("eligibility_cgpa"),
            eligibility_branch=data.get("eligibility_branch"),
            eligibility_graduation_year=data.get("eligibility_graduation_year"),
            deadline=datetime.fromisoformat(data["deadline"]) if data.get("deadline") else None,
            status="Pending",
        )

        db.session.add(job)
        db.session.commit()
        clear_all_cache()

        return {"message": "Job created and awaiting admin approval.", "job_id": job.id}, 201

    def get(self):
        cached_jobs = cache_get_json("jobs:approved")
        if cached_jobs:
            return cached_jobs, 200

        now = datetime.utcnow()
        jobs = Job.query.filter(
            Job.status == "Approved",
            Job.closed_at.is_(None),
            or_(Job.deadline.is_(None), Job.deadline > now),
        ).all()

        result = []
        for job in jobs:
            result.append({
                "id": job.id,
                "title": job.title,
                "company": job.company.company_name,
                "status": job.status,
                "location": job.location,
                "package": job.package,
                "deadline": job.deadline.strftime("%Y-%m-%d") if job.deadline else None,
                "closed_at": job.closed_at.strftime("%Y-%m-%d") if job.closed_at else None,
                "eligibility_cgpa": job.eligibility_cgpa,
                "eligibility_branch": job.eligibility_branch,
                "eligibility_graduation_year": job.eligibility_graduation_year,
                "description": job.description,
            })

        cache_set_json("jobs:approved", result, timeout=120)
        return result, 200


class JobDetailAPI(Resource):

    @auth_token_required
    @roles_required("company")
    def put(self, job_id):
        job = Job.query.get(job_id)
        if not job:
            return {"message": "Job not found."}, 404

        company_profile = current_user.company_profile
        if job.company_id != company_profile.id:
            return {"message": "Unauthorized action."}, 403

        if job.status == "Approved":
            return {"message": "Cannot edit approved job. Contact admin."}, 403

        data = request.get_json()
        errors = validate_job_creation(data)
        if errors:
            return {"errors": errors}, 400

        job.title = data["title"]
        job.description = data["description"]
        job.package = data.get("package")
        job.location = data.get("location")
        job.eligibility_cgpa = data.get("eligibility_cgpa")
        job.eligibility_branch = data.get("eligibility_branch")
        job.eligibility_graduation_year = data.get("eligibility_graduation_year")
        job.deadline = datetime.fromisoformat(data["deadline"]) if data.get("deadline") else None

        db.session.commit()
        clear_all_cache()

        return {"message": "Job updated successfully."}, 200

    @auth_token_required
    @roles_required("company")
    def delete(self, job_id):
        job = Job.query.get(job_id)
        if not job:
            return {"message": "Job not found."}, 404

        company_profile = current_user.company_profile
        if job.company_id != company_profile.id:
            return {"message": "Unauthorized action."}, 403

        job.status = "Closed"
        job.closed_at = datetime.utcnow()

        db.session.commit()
        clear_all_cache()

        return {"message": "Job closed successfully."}, 200


class CompanyJobsAPI(Resource):

    @auth_token_required
    @roles_accepted("company", "admin")
    def get(self):
        if current_user.has_role("admin"):
            jobs = Job.query.all()
        else:
            company_profile = current_user.company_profile
            jobs = Job.query.filter_by(company_id=company_profile.id).all()

        result = []
        for job in jobs:
            result.append({
                "id": job.id,
                "title": job.title,
                "company": job.company.company_name,
                "status": job.status,
                "location": job.location,
                "package": job.package,
                "deadline": job.deadline.strftime("%Y-%m-%d") if job.deadline else None,
                "closed_at": job.closed_at.strftime("%Y-%m-%d") if job.closed_at else None,
                "eligibility_cgpa": job.eligibility_cgpa,
                "eligibility_branch": job.eligibility_branch,
                "eligibility_graduation_year": job.eligibility_graduation_year,
                "description": job.description,
            })

        return result, 200


class AdminJobApprovalAPI(Resource):

    @auth_token_required
    @roles_required("admin")
    def put(self, job_id):
        job = Job.query.get(job_id)
        if not job:
            return {"message": "Job not found."}, 404

        data = request.get_json()
        new_status = data.get("status")

        errors = validate_job_status_update(new_status)
        if errors:
            return {"errors": errors}, 400

        job.status = new_status
        db.session.commit()
        clear_all_cache()

        return {"message": f"Job {new_status.lower()} successfully."}, 200
