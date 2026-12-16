import os
import re
from datetime import datetime
import pymysql
from flask import Flask, flash, jsonify, redirect, render_template, request, url_for

import db

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev-secret-key-change-in-production")

EMAIL_REGEX = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

PROFILE = {
    "name": "Alex Carter",
    "title": "Computer Science Student & Aspiring Cloud/DevOps Engineer",
    "tagline": "Building reliable web applications, cloud infrastructure, and clean software systems.",
    "university": "B.S. in Computer Science (Class of 2027)",
    "location": "Austin, TX",
    "email": "alex.carter@example.edu",
    "github": "https://github.com/alexcarter-cs",
    "linkedin": "https://linkedin.com/in/alexcarter-cs",
    "bio": (
        "I am an undergraduate Computer Science student passionate about full-stack web "
        "development, Linux systems administration, and cloud infrastructure. I enjoy turning "
        "complex ideas into clean, maintainable applications and automating deployments with "
        "modern DevOps tooling."
    ),
    "highlights": [
        "Dean's List Honors (4 consecutive semesters)",
        "Undergraduate Teaching Assistant for Data Structures & Algorithms",
        "AWS Cloud Practitioner & Linux Homelab Enthusiast",
    ],
}

SKILLS = [
    {
        "category": "Languages",
        "icon": "bi-code-slash",
        "items": ["Python", "JavaScript (ES6+)", "SQL", "Bash", "HTML5 / CSS3"],
    },
    {
        "category": "Web & Frameworks",
        "icon": "bi-window-stack",
        "items": ["Flask", "Jinja2", "Bootstrap 5", "REST APIs", "Gunicorn"],
    },
    {
        "category": "Cloud & DevOps",
        "icon": "bi-cloud-check",
        "items": ["AWS EC2", "Nginx", "Ubuntu Linux", "Git & GitHub", "Systemd"],
    },
    {
        "category": "Databases & Tools",
        "icon": "bi-database",
        "items": ["PostgreSQL", "SQLite", "Docker", "VS Code", "Postman"],
    },
]

PROJECTS = [
    {
        "title": "CloudTask — Distributed Task Tracker",
        "category": "Cloud & DevOps",
        "summary": (
            "A Flask-based task management application deployed behind Nginx and Gunicorn on "
            "AWS EC2 with automated systemd service recovery and health monitoring."
        ),
        "tech": ["Python", "Flask", "Nginx", "AWS EC2", "Bootstrap 5"],
        "github": "https://github.com/alexcarter-cs/cloudtask",
        "featured": True,
    },
    {
        "title": "AlgoViz — Interactive Algorithm Visualizer",
        "category": "Web App",
        "summary": (
            "An educational web tool that animates sorting and graph traversal algorithms "
            "step-by-step to help CS students understand time and space complexity."
        ),
        "tech": ["JavaScript", "HTML5", "CSS3", "Bootstrap 5"],
        "github": "https://github.com/alexcarter-cs/algoviz",
        "featured": True,
    },
    {
        "title": "CampusPulse — Study Group Finder",
        "category": "Full Stack",
        "summary": (
            "A responsive web portal connecting university students by course code to schedule "
            "peer study sessions and share lecture notes."
        ),
        "tech": ["Python", "Flask", "SQLite", "Jinja2"],
        "github": "https://github.com/alexcarter-cs/campuspulse",
        "featured": True,
    },
    {
        "title": "NetProbe — Server Uptime & Latency Monitor",
        "category": "Systems",
        "summary": (
            "A lightweight Linux CLI and web dashboard that polls HTTP endpoints, tracks "
            "response times, and logs downtime alerts."
        ),
        "tech": ["Python", "Bash", "Linux", "REST API"],
        "github": "https://github.com/alexcarter-cs/netprobe",
        "featured": False,
    },
]


@app.context_processor
def inject_globals():
    """Make profile info and current year available to all templates."""
    return {
        "profile": PROFILE,
        "current_year": datetime.now().year,
    }


@app.route("/")
def index():
    """Render the home page with hero, about, skills, and featured projects."""
    featured_projects = [project for project in PROJECTS if project["featured"]]
    return render_template(
        "index.html",
        skills=SKILLS,
        projects=featured_projects,
    )


@app.route("/projects")
def projects():
    """Render the full projects portfolio page."""
    categories = sorted({project["category"] for project in PROJECTS})
    return render_template(
        "projects.html",
        projects=PROJECTS,
        categories=categories,
    )


@app.route("/contact", methods=["GET", "POST"])
def contact():
    """Render the contact page and validate submitted messages."""
    form_data = {"name": "", "email": "", "subject": "", "message": ""}

    if request.method == "POST":
        form_data = {
            "name": request.form.get("name", "").strip(),
            "email": request.form.get("email", "").strip(),
            "subject": request.form.get("subject", "").strip(),
            "message": request.form.get("message", "").strip(),
        }

        errors = _validate_contact_form(form_data)
        if errors:
            for error in errors:
                flash(error, "danger")
            return render_template("contact.html", form_data=form_data), 400

        try:
            db.save_message(**form_data)
        except pymysql.MySQLError:
            app.logger.exception("Could not save contact message to MySQL")
            flash("Sorry, your message could not be saved right now. Please try again later.", "danger")
            return render_template("contact.html", form_data=form_data), 503

        app.logger.info(
            "Contact inquiry received from %s <%s>: %s",
            form_data["name"],
            form_data["email"],
            form_data["subject"],
        )
        flash(
            f"Thank you, {form_data['name']}! Your message has been received and I will reply soon.",
            "success",
        )
        return redirect(url_for("contact"))

    return render_template("contact.html", form_data=form_data)


@app.route("/health")
def health():
    """Simple health-check endpoint for Nginx/load-balancer monitoring."""
    return jsonify({"status": "ok"}), 200


@app.route("/db-health")
def db_health():
    """Report whether the app can reach MySQL."""
    if db.ping():
        return jsonify({"database": "ok"}), 200
    return jsonify({"database": "unreachable"}), 503


@app.route("/messages")
def messages():
    """Return the latest contact messages stored in MySQL as JSON."""
    rows = db.list_messages()
    for row in rows:
        row["created_at"] = row["created_at"].isoformat()
    return jsonify(rows), 200


def _validate_contact_form(data):
    """Validate contact form fields and return a list of error messages."""
    errors = []
    if len(data["name"]) < 2 or len(data["name"]) > 100:
        errors.append("Please enter your full name (between 2 and 100 characters).")
    if not EMAIL_REGEX.match(data["email"]):
        errors.append("Please enter a valid email address.")
    if len(data["subject"]) < 3 or len(data["subject"]) > 150:
        errors.append("Please provide a subject (between 3 and 150 characters).")
    if len(data["message"]) < 10 or len(data["message"]) > 2000:
        errors.append("Your message must be between 10 and 2000 characters.")
    return errors


if __name__ == "__main__":
    debug_mode = os.environ.get("FLASK_DEBUG", "false").lower() == "true"
    app.run(host="0.0.0.0", port=5000, debug=debug_mode)
