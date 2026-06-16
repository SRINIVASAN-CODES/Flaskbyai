import json
from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user

from extensions import db
from models import (
    StudentProfile, SkillAssessment, CareerRecommendation,
    Internship, InternshipApplication, LearningResource,
)
from ai_service import generate_career_recommendation

student_bp = Blueprint("student", __name__, url_prefix="/student")


# Skills used in the assessment quiz (1-5 self-rating)
QUIZ_SKILLS = [
    "Python", "JavaScript", "SQL", "Data Structures",
    "Machine Learning", "Web Development", "Statistics",
    "Communication", "Problem Solving",
]


@student_bp.route("/profile", methods=["GET", "POST"])
@login_required
def profile():
    profile = current_user.profile
    if not profile:
        profile = StudentProfile(user_id=current_user.id)
        db.session.add(profile)
        db.session.commit()

    if request.method == "POST":
        profile.phone = request.form.get("phone")
        profile.college = request.form.get("college")
        profile.degree = request.form.get("degree")
        profile.branch = request.form.get("branch")
        profile.year_of_study = request.form.get("year_of_study")
        cgpa = request.form.get("cgpa")
        try:
            profile.cgpa = float(cgpa) if cgpa else None
        except ValueError:
            profile.cgpa = None
        profile.skills = request.form.get("skills")
        profile.interests = request.form.get("interests")
        profile.bio = request.form.get("bio")
        db.session.commit()
        flash("Profile updated.", "success")
        return redirect(url_for("student.profile"))

    return render_template("student/profile.html", profile=profile)


@student_bp.route("/skills", methods=["GET", "POST"])
@login_required
def skills():
    if request.method == "POST":
        answers = {}
        for s in QUIZ_SKILLS:
            try:
                answers[s] = int(request.form.get(f"skill_{s}", 1))
            except ValueError:
                answers[s] = 1

        avg = sum(answers.values()) / len(answers)
        summary = f"Average self-rating: {avg:.2f} / 5 across {len(answers)} skills."

        record = SkillAssessment(
            user_id=current_user.id,
            answers=json.dumps(answers),
            score=avg,
            summary=summary,
        )
        db.session.add(record)
        db.session.commit()
        flash("Skill assessment saved.", "success")
        return redirect(url_for("student.career"))

    last = (SkillAssessment.query
            .filter_by(user_id=current_user.id)
            .order_by(SkillAssessment.created_at.desc()).first())
    last_answers = json.loads(last.answers) if last else {}
    return render_template("student/skills.html",
                           quiz_skills=QUIZ_SKILLS,
                           last_answers=last_answers,
                           last=last)


@student_bp.route("/career", methods=["GET", "POST"])
@login_required
def career():
    profile = current_user.profile
    last_assessment = (SkillAssessment.query
                       .filter_by(user_id=current_user.id)
                       .order_by(SkillAssessment.created_at.desc()).first())

    if request.method == "POST":
        if not profile or not (profile.skills or profile.interests):
            flash("Please complete your profile (skills & interests) first.", "warning")
            return redirect(url_for("student.profile"))

        profile_dict = {
            "name": current_user.name,
            "degree": profile.degree,
            "branch": profile.branch,
            "year_of_study": profile.year_of_study,
            "cgpa": profile.cgpa,
            "skills": profile.skills,
            "interests": profile.interests,
            "bio": profile.bio,
        }
        assessment_dict = json.loads(last_assessment.answers) if last_assessment else None

        result = generate_career_recommendation(profile_dict, assessment_dict)
        if not result["ok"]:
            flash(f"AI recommendation failed: {result.get('error')}", "danger")
            return redirect(url_for("student.career"))

        data = result["data"]
        top_career = ""
        if data.get("top_careers"):
            top_career = data["top_careers"][0].get("title", "")

        rec = CareerRecommendation(
            user_id=current_user.id,
            content=json.dumps(data),
            top_career=top_career,
        )
        db.session.add(rec)
        db.session.commit()
        flash("Fresh career recommendation generated!", "success")
        return redirect(url_for("student.career"))

    latest = (CareerRecommendation.query
              .filter_by(user_id=current_user.id)
              .order_by(CareerRecommendation.created_at.desc()).first())
    parsed = json.loads(latest.content) if latest else None
    return render_template("student/career.html", rec=latest, data=parsed)


@student_bp.route("/internships")
@login_required
def internships():
    q = (request.args.get("q") or "").strip()
    query = Internship.query.filter_by(is_active=True)
    if q:
        like = f"%{q}%"
        query = query.filter(
            db.or_(Internship.title.ilike(like),
                   Internship.company.ilike(like),
                   Internship.required_skills.ilike(like))
        )
    items = query.order_by(Internship.created_at.desc()).all()

    # Personalised ranking — simple skill overlap score
    profile = current_user.profile
    user_skills = set()
    if profile and profile.skills:
        user_skills = {s.strip().lower() for s in profile.skills.split(",") if s.strip()}

    ranked = []
    for it in items:
        req = set()
        if it.required_skills:
            req = {s.strip().lower() for s in it.required_skills.split(",") if s.strip()}
        overlap = len(req & user_skills)
        match = int((overlap / len(req)) * 100) if req else 0
        ranked.append((it, match))

    ranked.sort(key=lambda x: x[1], reverse=True)

    # Applied IDs for badge
    applied_ids = {a.internship_id for a in current_user.applications}

    return render_template("student/internships.html",
                           ranked=ranked, q=q, applied_ids=applied_ids)


@student_bp.route("/internships/<int:internship_id>/apply", methods=["POST"])
@login_required
def apply_internship(internship_id):
    existing = InternshipApplication.query.filter_by(
        user_id=current_user.id, internship_id=internship_id).first()
    if existing:
        flash("You have already applied.", "info")
    else:
        db.session.add(InternshipApplication(
            user_id=current_user.id, internship_id=internship_id))
        db.session.commit()
        flash("Application submitted!", "success")
    return redirect(url_for("student.internships"))


@student_bp.route("/resources")
@login_required
def resources():
    items = LearningResource.query.order_by(LearningResource.skill_tag).all()
    return render_template("student/resources.html", items=items)
