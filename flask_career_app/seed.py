"""
Seed script — creates an admin account, sample internships and learning resources.

Run:
    python seed.py
"""
from app import app
from extensions import db
from models import User, Internship, LearningResource


def run():
    with app.app_context():
        db.create_all()

        # Admin
        if not User.query.filter_by(email="admin@career.local").first():
            admin = User(name="Admin", email="admin@career.local", is_admin=True)
            admin.set_password("Admin@123")
            db.session.add(admin)

        if Internship.query.count() == 0:
            samples = [
                dict(title="Frontend Developer Intern", company="Lumen Labs",
                     location="Bengaluru", mode="Hybrid", duration="3 months",
                     stipend="₹15,000/mo",
                     required_skills="HTML, CSS, JavaScript, React",
                     description="Build interactive UIs for a SaaS product.",
                     apply_url="https://example.com/apply/frontend"),
                dict(title="Data Analyst Intern", company="Northwind Analytics",
                     location="Remote", mode="Remote", duration="6 months",
                     stipend="₹20,000/mo",
                     required_skills="Python, SQL, Statistics, Excel",
                     description="Build dashboards and analyse customer data.",
                     apply_url="https://example.com/apply/data-analyst"),
                dict(title="Backend Developer Intern", company="Volt Systems",
                     location="Hyderabad", mode="On-site", duration="3 months",
                     stipend="₹18,000/mo",
                     required_skills="Python, Flask, SQL, REST APIs",
                     description="Work on production REST services.",
                     apply_url="https://example.com/apply/backend"),
                dict(title="ML Research Intern", company="Indigo AI",
                     location="Remote", mode="Remote", duration="4 months",
                     stipend="₹25,000/mo",
                     required_skills="Python, Machine Learning, Statistics, PyTorch",
                     description="Prototype models for an NLP product.",
                     apply_url="https://example.com/apply/ml"),
                dict(title="Web Developer Intern", company="Crestline Studio",
                     location="Pune", mode="Hybrid", duration="2 months",
                     stipend="₹10,000/mo",
                     required_skills="HTML, CSS, JavaScript",
                     description="Build marketing sites and landing pages.",
                     apply_url="https://example.com/apply/web"),
            ]
            for s in samples:
                db.session.add(Internship(**s))

        if LearningResource.query.count() == 0:
            res = [
                ("Python for Everybody", "Coursera", "Python",
                 "https://www.coursera.org/specializations/python", "beginner"),
                ("CS50 SQL", "Harvard / edX", "SQL",
                 "https://cs50.harvard.edu/sql/", "beginner"),
                ("The Odin Project", "Open Source", "Web Development",
                 "https://www.theodinproject.com/", "beginner"),
                ("Machine Learning Specialization", "Coursera",
                 "Machine Learning",
                 "https://www.coursera.org/specializations/machine-learning-introduction",
                 "intermediate"),
                ("JavaScript.info", "Open Web", "JavaScript",
                 "https://javascript.info/", "beginner"),
                ("Statistics with Python", "Coursera", "Statistics",
                 "https://www.coursera.org/specializations/statistics-with-python",
                 "intermediate"),
                ("NeetCode 150", "NeetCode", "Data Structures",
                 "https://neetcode.io/practice", "intermediate"),
            ]
            for t, p, s, u, lvl in res:
                db.session.add(LearningResource(
                    title=t, provider=p, skill_tag=s, url=u, level=lvl))

        db.session.commit()
        print("Seed complete.")
        print("Admin login -> admin@career.local / Admin@123")


if __name__ == "__main__":
    run()
