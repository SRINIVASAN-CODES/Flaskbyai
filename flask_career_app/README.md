# AI Career Guidance & Internship Recommendation System

Flask + MySQL + Bootstrap 5 + Claude Sonnet 4.5 (via Emergent Universal LLM key).

## Features
- Student registration & login (Flask-Login, password hashing)
- Student profile management (academics, skills, interests)
- Skill self-assessment (1–5 quiz)
- AI-powered career recommendations + skill-gap analysis (Claude Sonnet 4.5)
- Internship listings with **personalised match score** (skill overlap)
- Apply to internships
- Curated learning resources
- Admin panel: manage users, internships, resources
- Reports & analytics (top careers recommended, top applied internships, avg skill score)

## Tech stack
- Python 3.10+ • Flask 3 • SQLAlchemy
- MySQL 8 (via PyMySQL)
- Bootstrap 5 (CDN) + Jinja2 templates
- `emergentintegrations` for Claude Sonnet 4.5

---

## Setup (local)

### 1. Clone / copy the project
```bash
cd flask_career_app
python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt
pip install emergentintegrations --extra-index-url https://d33sy5i8bnduwe.cloudfront.net/simple/
```

### 2. Create MySQL database
```bash
mysql -u root -p < schema.sql
```

### 3. Configure environment
```bash
cp .env.example .env
# Edit .env — set MYSQL_PASSWORD, SECRET_KEY, EMERGENT_LLM_KEY
```

Get an Emergent Universal LLM key:
1. Sign in at https://app.emergent.sh
2. Profile → Universal Key → copy the `sk-emergent-...` value
3. Paste into `.env` as `EMERGENT_LLM_KEY`

### 4. Initialise tables + seed data
```bash
python seed.py
```
This creates all tables and seeds:
- Admin: `admin@career.local` / `Admin@123`
- 5 sample internships
- 7 learning resources

### 5. Run
```bash
python app.py
# or
flask run --port 5000
```
Open http://localhost:5000

---

## Routes

| Path | Description |
|------|-------------|
| `/` | Landing page |
| `/auth/register` | Student sign-up |
| `/auth/login` | Login (student or admin) |
| `/student/profile` | Edit profile (skills, interests, academics) |
| `/student/skills` | Take skill self-assessment |
| `/student/career` | Generate AI career recommendation |
| `/student/internships` | Browse + apply (ranked by skill match) |
| `/student/resources` | Curated learning resources |
| `/admin/` | Admin dashboard |
| `/admin/users` | Manage users |
| `/admin/internships` | Add / toggle / delete internships |
| `/admin/resources` | Manage learning resources |
| `/admin/reports` | Analytics |

---

## File map
```
flask_career_app/
├── app.py                 # Flask app factory + entry point
├── config.py              # Loads .env, builds SQLAlchemy URI
├── extensions.py          # db, login_manager
├── models.py              # SQLAlchemy models
├── ai_service.py          # Claude Sonnet 4.5 wrapper
├── seed.py                # Creates admin + sample data
├── schema.sql             # CREATE DATABASE statement
├── requirements.txt
├── .env.example
├── routes/
│   ├── auth.py            # register / login / logout
│   ├── student.py         # profile, skills, career, internships
│   └── admin.py           # admin panel + reports
├── templates/             # Jinja2 + Bootstrap
└── static/                # CSS / JS
```

---

## Troubleshooting

**`(2003, "Can't connect to MySQL server")`** — start MySQL: `brew services start mysql` / `sudo service mysql start`.

**`EMERGENT_LLM_KEY not configured`** — make sure `.env` is in the project root and you've installed `python-dotenv`.

**`Could not parse LLM JSON response`** — the model occasionally returns prose. The app stores the raw response — refresh and click *Generate again*.
