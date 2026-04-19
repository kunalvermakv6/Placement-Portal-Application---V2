from datetime import datetime
import re


def validate_student_profile(data):
    errors = []

    if not data.get("full_name") or len(data["full_name"].strip()) < 3:
        errors.append("Full name must be at least 3 characters long.")

    if not data.get("branch"):
        errors.append("Branch is required.")

    # CGPA validation
    try:
        cgpa = float(data.get("cgpa"))
        if cgpa < 0 or cgpa > 10:
            errors.append("CGPA must be between 0 and 10.")
    except (TypeError, ValueError):
        errors.append("CGPA must be a valid number.")

    # Graduation year validation
    try:
        grad_year = int(data.get("graduation_year"))
        current_year = datetime.utcnow().year
        if grad_year < current_year - 10 or grad_year > current_year + 10:
            errors.append("Invalid graduation year.")
    except (TypeError, ValueError):
        errors.append("Graduation year must be a valid number.")

    # Resume link validation
    resume = data.get("resume_link")
    if not resume:
        errors.append("Resume link is required.")
    elif not re.match(r"^https?://", resume):
        errors.append("Resume link must start with http:// or https://")

    return errors


def validate_company_profile(data):
    errors = []

    if not data.get("company_name") or len(data["company_name"].strip()) < 2:
        errors.append("Company name must be at least 2 characters long.")

    website = data.get("website")
    if not website:
        errors.append("Website is required.")
    elif not re.match(r"^https?://", website):
        errors.append("Website must start with http:// or https://")

    if not data.get("description") or len(data["description"].strip()) < 10:
        errors.append("Description must be at least 10 characters long.")

    if not data.get("hr_contact"):
        errors.append("HR contact is required.")

    return errors