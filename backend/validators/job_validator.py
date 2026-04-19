from datetime import datetime


ALLOWED_JOB_STATUSES = ["Pending", "Approved", "Rejected", "Closed"]


def validate_job_creation(data):
    errors = []

    if not data.get("title") or len(data["title"].strip()) < 3:
        errors.append("Job title must be at least 3 characters long.")

    if not data.get("description") or len(data["description"].strip()) < 10:
        errors.append("Job description must be at least 10 characters long.")

    # Package validation
    if data.get("package") is not None:
        try:
            package = float(data["package"])
            if package <= 0:
                errors.append("Package must be positive.")
        except (TypeError, ValueError):
            errors.append("Package must be a valid number.")

    # CGPA eligibility
    if data.get("eligibility_cgpa") is not None:
        try:
            cgpa = float(data["eligibility_cgpa"])
            if cgpa < 0 or cgpa > 10:
                errors.append("Eligibility CGPA must be between 0 and 10.")
        except (TypeError, ValueError):
            errors.append("Eligibility CGPA must be numeric.")

    # Graduation year eligibility
    if not data.get("eligibility_graduation_year"):
        errors.append("At least one eligibility graduation year is required.")

    # Deadline validation
    if data.get("deadline"):
        try:
            deadline = datetime.fromisoformat(data["deadline"])
            if deadline <= datetime.utcnow():
                errors.append("Deadline must be in the future.")
        except ValueError:
            errors.append("Deadline must be in ISO format (YYYY-MM-DDTHH:MM:SS).")

    return errors


def validate_job_status_update(new_status):
    if new_status not in ALLOWED_JOB_STATUSES:
        return ["Invalid job status."]
    return []