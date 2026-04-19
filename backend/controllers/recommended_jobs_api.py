from flask_restful import Resource
from flask_security import auth_token_required, roles_required, current_user
from controllers.model import Job
from datetime import datetime
from controllers.cache_utils import cache_get_json, cache_set_json


# controllers/recommended_jobs_api.py

class RecommendedJobsAPI(Resource):
    @auth_token_required
    @roles_required("student")
    def get(self):
        student = current_user.student_profile
        cache_key = f"jobs:recommended:{student.id}"
        cached_data = cache_get_json(cache_key)
        if cached_data:
            return cached_data, 200

        jobs = Job.query.filter(
            Job.status == "Approved",
            Job.deadline > datetime.utcnow()
        ).all()

        recommended = []
        for job in jobs:
            # 1. CGPA Check
            if job.eligibility_cgpa and student.cgpa < job.eligibility_cgpa:
                continue

            # 2. Multi-Branch Check
            if job.eligibility_branch:
                # Split "CS, Electronics" into ["CS", "Electronics"]
                allowed_branches = [b.strip() for b in job.eligibility_branch.split(',')]
                if student.branch not in allowed_branches:
                    continue

            # 3. Multi-Graduation Year Check
            if job.eligibility_graduation_year:
                # Split "2027, 2028" into ["2027", "2028"]
                # Convert job years to strings for comparison with student_year
                allowed_years = [y.strip() for y in str(job.eligibility_graduation_year).split(',')]
                if str(student.graduation_year) not in allowed_years:
                    continue

            recommended.append({
                "job_id": job.id,
                "title": job.title,
                "company": job.company.company_name,
                "package": job.package,
                "location": job.location
            })

        cache_set_json(cache_key, recommended, timeout=120)
        return recommended, 200
