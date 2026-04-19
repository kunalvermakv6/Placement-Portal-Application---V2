from flask_restful import Resource
from flask import request
from flask_security import auth_token_required, roles_required
from controllers.database import db
from controllers.model import CompanyProfile
from controllers.cache_utils import clear_all_cache


class AdminCompanyApprovalAPI(Resource):
    @auth_token_required
    @roles_required("admin")
    def get(self):
        companies = CompanyProfile.query.all()
        result = []
        for c in companies:
            result.append({
                "id": c.id,
                "company_name": c.company_name,
                "email": c.user.email,
                "approval_status": c.approval_status,
                "description": c.description,
                "website": c.website
            })
        return result, 200    

    @auth_token_required
    @roles_required("admin")
    def put(self, company_id):
        company = CompanyProfile.query.get(company_id)

        if not company:
            return {"message": "Company not found."}, 404

        data = request.get_json()
        status = data.get("status")

        # Added "Blacklisted" to the allowed statuses
        if status not in ["Approved", "Rejected", "Blacklisted"]:
            return {"message": "Status must be Approved, Rejected, or Blacklisted."}, 400

        company.approval_status = status
        db.session.commit()
        clear_all_cache()

        return {
            "message": f"Company {status.lower()} successfully."
        }, 200
