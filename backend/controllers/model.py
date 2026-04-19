from controllers.database import db
from flask_security import UserMixin, RoleMixin
from datetime import datetime


# ==========================
# Association Table
# ==========================

class UserRoles(db.Model):
    __tablename__ = "user_roles"

    id = db.Column(db.Integer(), primary_key=True)
    user_id = db.Column(db.Integer(), db.ForeignKey('users.id'))
    role_id = db.Column(db.Integer(), db.ForeignKey('roles.id'))


# ==========================
# Role Model
# ==========================

class Roles(db.Model, RoleMixin):
    __tablename__ = "roles"

    id = db.Column(db.Integer(), primary_key=True)
    name = db.Column(db.String(80), unique=True, nullable=False)
    description = db.Column(db.String(255))


# ==========================
# User Model (Auth Core)
# ==========================

class Users(db.Model, UserMixin):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(255), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    active = db.Column(db.Boolean(), default=True)
    is_blacklisted = db.Column(db.Boolean(), default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    fs_uniquifier = db.Column(db.String(255), unique=True, nullable=False)
    fs_token_uniquifier = db.Column(db.String(255), unique=True, nullable=False)
    profile_completed = db.Column(db.Boolean, default=False)

    roles = db.relationship(
        'Roles',
        secondary='user_roles',
        backref=db.backref('users', lazy='dynamic')
    )

    student_profile = db.relationship(
        "StudentProfile",
        backref="user",
        uselist=False,
        cascade="all, delete-orphan"
    )

    company_profile = db.relationship(
        "CompanyProfile",
        backref="user",
        uselist=False,
        cascade="all, delete-orphan"
    )



# ==========================
# Student Profile
# ==========================

class StudentProfile(db.Model):
    __tablename__ = "student_profiles"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), unique=True)

    full_name = db.Column(db.String(150), nullable=False)
    branch = db.Column(db.String(100))
    cgpa = db.Column(db.Float)
    graduation_year = db.Column(db.Integer)
    resume_link = db.Column(db.String(255))
    

    applications = db.relationship(
        "Application",
        backref="student",
        cascade="all, delete-orphan",
        lazy=True
    )

# ==========================
# Company Profile
# ==========================

class CompanyProfile(db.Model):
    __tablename__ = "company_profiles"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), unique=True)

    company_name = db.Column(db.String(150), nullable=False)
    website = db.Column(db.String(255))
    description = db.Column(db.Text)
    hr_contact = db.Column(db.String(100))
    approval_status = db.Column(db.String(50), default="Pending")
    
    jobs = db.relationship(
        "Job",
        backref="company",
        cascade="all, delete-orphan",
        lazy=True
    )

# ==========================
# Job Model
# ==========================

class Job(db.Model):
    __tablename__ = "jobs"

    id = db.Column(db.Integer, primary_key=True)
    company_id = db.Column(db.Integer, db.ForeignKey('company_profiles.id'))

    title = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text, nullable=False)
    package = db.Column(db.Float)
    location = db.Column(db.String(100))
    eligibility_cgpa = db.Column(db.Float)
    eligibility_branch = db.Column(db.String(250))
    eligibility_graduation_year = db.Column(db.String(100))
    deadline = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    closed_at = db.Column(db.DateTime)
    status = db.Column(db.String(50), default="Pending")
    applications = db.relationship(
        "Application",
        backref="job",
        cascade="all, delete-orphan",
        lazy=True
    )


# ==========================
# Application Model
# ==========================

class Application(db.Model):
    __tablename__ = "applications"

    id = db.Column(db.Integer, primary_key=True)

    student_id = db.Column(db.Integer, db.ForeignKey('student_profiles.id'))
    job_id = db.Column(db.Integer, db.ForeignKey('jobs.id'))

    status = db.Column(db.String(50), default="Applied")
    applied_at = db.Column(db.DateTime, default=datetime.utcnow)
    interview = db.relationship(
        "InterviewSchedule",
        backref="application",
        uselist=False,
        cascade="all, delete-orphan",
        lazy=True
    )
    __table_args__ = (
        db.UniqueConstraint('student_id', 'job_id', name='unique_student_job'),
    )


class InterviewSchedule(db.Model):
    __tablename__ = "interview_schedules"

    id = db.Column(db.Integer, primary_key=True)
    application_id = db.Column(
        db.Integer,
        db.ForeignKey("applications.id"),
        unique=True,
        nullable=False
    )
    scheduled_at = db.Column(db.DateTime, nullable=False)
    mode = db.Column(db.String(50), default="Online")
    meeting_link = db.Column(db.String(255))
    notes = db.Column(db.Text)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)




