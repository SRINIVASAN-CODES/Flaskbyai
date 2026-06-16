from functools import wraps
from flask import Blueprint, render_template, request, redirect, url_for, flash, abort
from flask_login import login_required, current_user
from sqlalchemy import func

from extensions import db
from models import (
    User, Internship, InternshipApplication,
    LearningResource, CareerRecommendation, SkillAssessment,
)

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


def admin_required(fn):
    @wraps(fn)
    @login_required
    def wrapper(*args, **kwargs):
        if not current_user.is_admin:
            abort(403)
        return fn(*args, **kwargs)
    return wrapper


@admin_bp.route("/")
@admin_required
def dashboard():
    stats = {
        "users": User.query.filter_by(is_admin=False).count(),
        "internships": Internship.query.count(),
        "applications": InternshipApplication.query.count(),
        "recommendations": CareerRecommendation.query.count(),
        "resources": LearningResource.query.count(),
    }
    return render_template("admin/dashboard.html", stats=stats)


# ---------------- Users ----------------
@admin_bp.route("/users")
@admin_required
def users():
    items = User.query.order_by(User.created_at.desc()).all()
    return render_template("admin/users.html", items=items)


@admin_bp.route("/users/<int:user_id>/delete", methods=["POST"])
@admin_required
def delete_user(user_id):
    u = db.session.get(User, user_id)
    if u and not u.is_admin:
        db.session.delete(u)
        db.session.commit()
        flash("User deleted.", "info")
    return redirect(url_for("admin.users"))


# ---------------- Internships ----------------
@admin_bp.route("/internships", methods=["GET", "POST"])
@admin_required
def internships():
    if request.method == "POST":
        it = Internship(
            title=request.form.get("title", "").strip(),
            company=request.form.get("company", "").strip(),
            location=request.form.get("location", "").strip(),
            mode=request.form.get("mode", "Remote"),
            duration=request.form.get("duration", ""),
            stipend=request.form.get("stipend", ""),
            required_skills=request.form.get("required_skills", ""),
            description=request.form.get("description", ""),
            apply_url=request.form.get("apply_url", ""),
            is_active=bool(request.form.get("is_active")),
        )
        if not it.title or not it.company:
            flash("Title and company are required.", "danger")
        else:
            db.session.add(it)
            db.session.commit()
            flash("Internship added.", "success")
        return redirect(url_for("admin.internships"))

    items = Internship.query.order_by(Internship.created_at.desc()).all()
    return render_template("admin/internships.html", items=items)


@admin_bp.route("/internships/<int:iid>/delete", methods=["POST"])
@admin_required
def delete_internship(iid):
    it = db.session.get(Internship, iid)
    if it:
        db.session.delete(it)
        db.session.commit()
        flash("Internship deleted.", "info")
    return redirect(url_for("admin.internships"))


@admin_bp.route("/internships/<int:iid>/toggle", methods=["POST"])
@admin_required
def toggle_internship(iid):
    it = db.session.get(Internship, iid)
    if it:
        it.is_active = not it.is_active
        db.session.commit()
    return redirect(url_for("admin.internships"))


# ---------------- Learning resources ----------------
@admin_bp.route("/resources", methods=["GET", "POST"])
@admin_required
def resources():
    if request.method == "POST":
        r = LearningResource(
            title=request.form.get("title", "").strip(),
            provider=request.form.get("provider", "").strip(),
            skill_tag=request.form.get("skill_tag", "").strip(),
            url=request.form.get("url", "").strip(),
            level=request.form.get("level", "beginner"),
        )
        if not r.title or not r.url:
            flash("Title and URL are required.", "danger")
        else:
            db.session.add(r)
            db.session.commit()
            flash("Resource added.", "success")
        return redirect(url_for("admin.resources"))

    items = LearningResource.query.order_by(LearningResource.skill_tag).all()
    return render_template("admin/resources.html", items=items)


@admin_bp.route("/resources/<int:rid>/delete", methods=["POST"])
@admin_required
def delete_resource(rid):
    r = db.session.get(LearningResource, rid)
    if r:
        db.session.delete(r)
        db.session.commit()
        flash("Resource deleted.", "info")
    return redirect(url_for("admin.resources"))


# ---------------- Reports & analytics ----------------
@admin_bp.route("/reports")
@admin_required
def reports():
    top_careers = (db.session.query(
                       CareerRecommendation.top_career,
                       func.count(CareerRecommendation.id).label("c"))
                   .filter(CareerRecommendation.top_career.isnot(None))
                   .group_by(CareerRecommendation.top_career)
                   .order_by(func.count(CareerRecommendation.id).desc())
                   .limit(10).all())

    top_internships = (db.session.query(
                            Internship.title,
                            func.count(InternshipApplication.id).label("c"))
                       .join(InternshipApplication,
                             InternshipApplication.internship_id == Internship.id)
                       .group_by(Internship.id)
                       .order_by(func.count(InternshipApplication.id).desc())
                       .limit(10).all())

    avg_score = db.session.query(func.avg(SkillAssessment.score)).scalar() or 0
    total_assessments = SkillAssessment.query.count()

    return render_template("admin/reports.html",
                           top_careers=top_careers,
                           top_internships=top_internships,
                           avg_score=round(float(avg_score), 2),
                           total_assessments=total_assessments)
