from datetime import datetime


ALLOWED_APPLICATION_STATUSES = {
    "Applied": ["Shortlisted", "Rejected"],
    "Shortlisted": ["Selected", "Rejected"],
    "Selected": [],
    "Rejected": []
}


# application_validators.py

def validate_application_submission(job, student_profile):
    errors = []

    if job.status != "Approved":
        errors.append("Cannot apply to a non-approved job.")

    if job.deadline and job.deadline < datetime.utcnow():
        errors.append("Application deadline has passed.")

    # CGPA eligibility remains the same
    if job.eligibility_cgpa is not None:
        if student_profile.cgpa is None:
            errors.append("Your CGPA is missing.")
        elif student_profile.cgpa < job.eligibility_cgpa:
            errors.append("CGPA criteria not met.")

    # --- FIX: Handle Multiple Branches ---
    if job.eligibility_branch:
        # Split the job's allowed branches into a list
        allowed_branches = [b.strip() for b in job.eligibility_branch.split(',')]
        if student_profile.branch not in allowed_branches:
            errors.append("Branch criteria not met.")

    # --- FIX: Handle Multiple Graduation Years ---
    if job.eligibility_graduation_year:
        # Convert student year to string for comparison and split the job list
        student_year_str = str(student_profile.graduation_year)
        allowed_years = [y.strip() for y in str(job.eligibility_graduation_year).split(',')]
        if student_year_str not in allowed_years:
            errors.append("Graduation year criteria not met.")

    return errors

def validate_application_status_transition(current_status, new_status):
    allowed = ALLOWED_APPLICATION_STATUSES.get(current_status, [])

    if new_status not in allowed:
        return ["Invalid status transition."]

    return []