from flask_restful import Resource
from flask_security import auth_token_required, roles_required, current_user
from controllers.model import Job, Application


class CompanyDashboardAPI(Resource):

    @auth_token_required
    @roles_required("company")
    def get(self):

        company_profile = current_user.company_profile

        jobs = Job.query.filter_by(company_id=company_profile.id).all()

        job_ids = [job.id for job in jobs]

        applications = Application.query.filter(
            Application.job_id.in_(job_ids)
        ).all()

        selected = [
            app for app in applications if app.status == "Selected"
        ]

        return {
            "jobs_posted": len(jobs),
            "applications_received": len(applications),
            "students_selected": len(selected)
        }, 200
    