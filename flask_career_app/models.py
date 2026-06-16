from datetime import datetime
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from extensions import db


class User(UserMixin, db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    is_admin = db.Column(db.Boolean, default=False, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    profile = db.relationship("StudentProfile", backref="user", uselist=False,
                              cascade="all, delete-orphan")
    assessments = db.relationship("SkillAssessment", backref="user",
                                  cascade="all, delete-orphan")
    recommendations = db.relationship("CareerRecommendation", backref="user",
                                      cascade="all, delete-orphan")
    applications = db.relationship("InternshipApplication", backref="user",
                                   cascade="all, delete-orphan")

    def set_password(self, raw):
        self.password_hash = generate_password_hash(raw)

    def check_password(self, raw):
        return check_password_hash(self.password_hash, raw)


class StudentProfile(db.Model):
    __tablename__ = "student_profiles"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, unique=True)

    phone = db.Column(db.String(20))
    college = db.Column(db.String(200))
    degree = db.Column(db.String(120))
    branch = db.Column(db.String(120))
    year_of_study = db.Column(db.String(20))
    cgpa = db.Column(db.Float)

    # comma-separated lists for simplicity
    skills = db.Column(db.Text)       # e.g. "Python, SQL, React"
    interests = db.Column(db.Text)    # e.g. "AI, Web Dev, Data"
    bio = db.Column(db.Text)

    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class SkillAssessment(db.Model):
    __tablename__ = "skill_assessments"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)

    # JSON-encoded: { "Python": 4, "SQL": 3, ... }   1-5 scale
    answers = db.Column(db.Text, nullable=False)
    score = db.Column(db.Float)        # avg / normalized score
    summary = db.Column(db.Text)       # short text summary
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class CareerRecommendation(db.Model):
    __tablename__ = "career_recommendations"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)

    # full AI response (markdown / JSON)
    content = db.Column(db.Text, nullable=False)
    top_career = db.Column(db.String(120))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class Internship(db.Model):
    __tablename__ = "internships"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(160), nullable=False)
    company = db.Column(db.String(160), nullable=False)
    location = db.Column(db.String(120))
    mode = db.Column(db.String(40))         # Remote / On-site / Hybrid
    duration = db.Column(db.String(60))     # e.g. "3 months"
    stipend = db.Column(db.String(60))
    required_skills = db.Column(db.Text)    # comma-separated
    description = db.Column(db.Text)
    apply_url = db.Column(db.String(400))
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    applications = db.relationship("InternshipApplication", backref="internship",
                                   cascade="all, delete-orphan")


class InternshipApplication(db.Model):
    __tablename__ = "internship_applications"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    internship_id = db.Column(db.Integer, db.ForeignKey("internships.id"), nullable=False)
    status = db.Column(db.String(40), default="applied")  # applied / shortlisted / rejected
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class LearningResource(db.Model):
    __tablename__ = "learning_resources"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    provider = db.Column(db.String(120))    # Coursera / YouTube / freeCodeCamp ...
    skill_tag = db.Column(db.String(80))    # primary skill it teaches
    url = db.Column(db.String(400), nullable=False)
    level = db.Column(db.String(40))        # beginner / intermediate / advanced
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
