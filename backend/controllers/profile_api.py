from flask_restful import Resource
from flask import request
from flask_security import auth_token_required, current_user, utils
from controllers.database import db
from validators.profile_validator import (
    validate_student_profile,
    validate_company_profile
)
from functools import wraps


def profile_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        if not current_user.profile_completed:
            return {"message": "Complete your profile first."}, 403
        return f(*args, **kwargs)
    return wrapper


class CompleteProfileAPI(Resource):

    # ----------------------------
    # CREATE / COMPLETE PROFILE
    # ----------------------------
    @auth_token_required
    def post(self):
        data = request.get_json()
        if not data:
            return {"message": "Profile data required."}, 400

        user = current_user

        # ---------- STUDENT ----------
        if user.has_role("student"):
            student_data = data.get("student_profile")
            if not student_data:
                return {"message": "Student profile data required."}, 400

            errors = validate_student_profile(student_data)
            if errors:
                return {"errors": errors}, 400

            student_profile = user.student_profile
            if not student_profile:
                return {"message": "Student profile not found."}, 404

            student_profile.full_name = student_data["full_name"]
            student_profile.branch = student_data["branch"]
            student_profile.cgpa = float(student_data["cgpa"])
            student_profile.graduation_year = int(student_data["graduation_year"])
            student_profile.resume_link = student_data["resume_link"]

        # ---------- COMPANY ----------
        elif user.has_role("company"):
            company_data = data.get("company_profile")
            if not company_data:
                return {"message": "Company profile data required."}, 400

            errors = validate_company_profile(company_data)
            if errors:
                return {"errors": errors}, 400

            company_profile = user.company_profile
            if not company_profile:
                return {"message": "Company profile not found."}, 404

            company_profile.company_name = company_data["company_name"]
            company_profile.website = company_data["website"]
            company_profile.description = company_data["description"]
            company_profile.hr_contact = company_data["hr_contact"]

        else:
            return {"message": "Invalid profile type."}, 400

        user.profile_completed = True
        db.session.commit()

        return {"message": "Profile completed successfully."}, 200

    # ----------------------------
    # GET PROFILE
    # ----------------------------
    @auth_token_required
    @profile_required
    def get(self):
        user = current_user

        if user.has_role("student"):
            profile_data = {
                "full_name": user.student_profile.full_name,
                "branch": user.student_profile.branch,
                "cgpa": user.student_profile.cgpa,
                "graduation_year": user.student_profile.graduation_year,
                "resume_link": user.student_profile.resume_link,
                "email": user.email
            }

        elif user.has_role("company"):
            profile_data = {
                "company_name": user.company_profile.company_name,
                "website": user.company_profile.website,
                "description": user.company_profile.description,
                "hr_contact": user.company_profile.hr_contact,
                "email": user.email,
                "approval_status": user.company_profile.approval_status
            }

        else:
            return {"message": "Invalid profile type."}, 400

        return {
            "profile": profile_data,
            "profile_completed": user.profile_completed,
            "is_blacklisted": current_user.is_blacklisted,
            "auth_token": user.get_auth_token()
        }, 200

    # ----------------------------
    # UPDATE PROFILE
    # ----------------------------
    @auth_token_required
    @profile_required
    def put(self):
        data = request.get_json()
        if not data:
            return {"message": "Profile data required."}, 400

        user = current_user

        if user.has_role("student"):
            student_data = data.get("student_profile")
            if not student_data:
                return {"message": "Student profile data required."}, 400

            errors = validate_student_profile(student_data)
            if errors:
                return {"errors": errors}, 400

            student_profile = user.student_profile

            student_profile.full_name = student_data["full_name"]
            student_profile.branch = student_data["branch"]
            student_profile.cgpa = float(student_data["cgpa"])
            student_profile.graduation_year = int(student_data["graduation_year"])
            student_profile.resume_link = student_data["resume_link"]

        elif user.has_role("company"):
            company_data = data.get("company_profile")
            if not company_data:
                return {"message": "Company profile data required."}, 400

            errors = validate_company_profile(company_data)
            if errors:
                return {"errors": errors}, 400

            company_profile = user.company_profile

            company_profile.company_name = company_data["company_name"]
            company_profile.website = company_data["website"]
            company_profile.description = company_data["description"]
            company_profile.hr_contact = company_data["hr_contact"]

        else:
            return {"message": "Invalid profile type."}, 400

        db.session.commit()

        return {
            "message": "Profile updated successfully.",
            "auth_token": utils.generate_auth_token(user.id)
        }, 200

    # ----------------------------
    # DELETE PROFILE
    # ----------------------------
    @auth_token_required
    @profile_required
    def delete(self):
        user = current_user

        if user.has_role("student"):
            db.session.delete(user.student_profile)

        elif user.has_role("company"):
            db.session.delete(user.company_profile)

        else:
            return {"message": "Invalid profile type."}, 400

        user.profile_completed = False
        db.session.commit()

        return {
            "message": "Profile deleted successfully.",
            "auth_token": utils.generate_auth_token(user.id)
        }, 200






