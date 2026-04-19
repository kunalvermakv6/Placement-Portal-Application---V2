from flask import Flask
from flask_security import Security, utils
from flask_restful import Api
from flask_cors import CORS

# Corrected imports (removed 'backend.' prefix)
from controllers.admin_events_api import AdminEventsAPI
from controllers.admin_dashboard_api import AdminCompaniesAPI, AdminStatsAPI, AdminUsersAPI, AdminStudentAPI, AdminSMTPHealthAPI, HealthCheckAPI, AdminSystemHealthAPI
from controllers.admin_company_api import AdminCompanyApprovalAPI
from controllers.admin_user_api import AdminUserBlacklistAPI
from controllers.company_dashboard_api import CompanyDashboardAPI
from controllers.recommended_jobs_api import RecommendedJobsAPI
from controllers.application_api import (
    ApplicationStatusAPI,
    ApplicationsAPI,
    CompanyAllApplicationsAPI,
    JobApplicationsAPI,
    AdminAllApplicationsAPI,
    ApplicationInterviewAPI,
    ExportApplicationsDownloadAPI,
)
from controllers.jobs_api import (
    AdminJobApprovalAPI,
    CompanyJobsAPI,
    JobDetailAPI,
    JobsAPI,
)
from controllers.profile_api import CompleteProfileAPI
from controllers.authentication_apis import LoginAPI, LogoutAPI, RegisterAPI 

from controllers.database import db
from controllers.config import Config
from controllers.user_datastore import user_datastore
from celery_init import make_celery

from flask_caching import Cache

# Initialize cache object
cache = Cache()

def create_app():
    app = Flask(__name__)
    CORS(app, resources={r"/api/*": {"origins": "http://localhost:5173"}}, 
     methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"])
    app.config.from_object(Config)

    app.config.update({k: v for k, v in Config.__dict__.items() if not k.startswith('_')})

    # Initialize Cache with app
    cache.init_app(app)

    db.init_app(app)
    security = Security(app, user_datastore)
    

    api = Api(app, prefix="/api")

    with app.app_context():
        db.create_all()
        # Role/Admin setup
        admin_role = user_datastore.find_or_create_role(name='admin', description='Administrator')
        student_role = user_datastore.find_or_create_role(name='student', description='Regular User')
        company_role = user_datastore.find_or_create_role(name='company', description='Company User')

        if not user_datastore.find_user(email='admin@example.com'):
            user_datastore.create_user(
                email='admin@example.com',
                password=utils.hash_password("admin123"),
                roles=[admin_role],
                profile_completed=True
            )
        db.session.commit()
    

    # Add this line to tell Celery to look into tasks.py
    celery_instance = make_celery(app)
    app.extensions["celery"] = celery_instance
    # Ensure @shared_task in request handlers uses this Redis-backed app,
    # not Celery's implicit default AMQP app.
    celery_instance.set_default()
    celery_instance.autodiscover_tasks(['tasks'])
    
    return app, api, celery_instance

# Global objects for the worker and API
app, api, celery_app = create_app()

@app.route('/')
def home():
    return {"message": "Welcome to the MAD API!"}, 200

# API Resource Registrations
from controllers.application_api import ExportApplicationsAPI

api.add_resource(ExportApplicationsAPI, '/applications/export')
api.add_resource(ExportApplicationsDownloadAPI, '/applications/export/download')


api.add_resource(LoginAPI, '/login')
api.add_resource(LogoutAPI, '/logout')
api.add_resource(RegisterAPI, '/register')
api.add_resource(HealthCheckAPI, '/health')
api.add_resource(CompleteProfileAPI, '/profile')
api.add_resource(JobDetailAPI, '/jobs/<int:job_id>')
api.add_resource(JobsAPI, '/jobs')
api.add_resource(ApplicationsAPI, '/applications')
api.add_resource(JobApplicationsAPI, '/applications/<int:job_id>')
api.add_resource(AdminCompanyApprovalAPI, '/admin/companies','/admin/companies/approve/<int:company_id>')
api.add_resource(AdminUserBlacklistAPI, "/admin/user/<int:user_id>/blacklist")
api.add_resource(CompanyDashboardAPI, "/company/dashboard")
api.add_resource(RecommendedJobsAPI, "/jobs/recommended")
api.add_resource(AdminCompaniesAPI, "/company-profiles")
api.add_resource(CompanyJobsAPI, "/company/jobs")
api.add_resource(AdminUsersAPI, "/users")
api.add_resource(AdminEventsAPI, "/admin/events")
api.add_resource(AdminJobApprovalAPI, "/admin/jobs/approve/<int:job_id>")
api.add_resource(AdminStatsAPI, '/admin/stats')
api.add_resource(AdminSMTPHealthAPI, '/admin/smtp-health')
api.add_resource(AdminSystemHealthAPI, '/admin/system-health')
api.add_resource(CompanyAllApplicationsAPI, '/company/all-applications')
api.add_resource(AdminAllApplicationsAPI, '/admin/all-applications')
api.add_resource(ApplicationStatusAPI, '/applications/<int:application_id>')
api.add_resource(ApplicationInterviewAPI, '/applications/<int:application_id>/interview')
api.add_resource(AdminStudentAPI, '/admin/students')





if __name__ == '__main__':
    app.run(debug=True)
