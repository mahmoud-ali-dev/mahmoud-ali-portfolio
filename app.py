import os
import sqlite3
from functools import wraps
from flask import Flask, render_template, request, jsonify, redirect, url_for, session, flash, abort

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "change-this-secret-before-deployment")
DB_PATH = os.path.join(os.path.dirname(__file__), "portfolio.db")

PROFILE = {
    "name": "Mahmoud Ali",
    "role": "Python Backend Developer",
    "email": "mahmoud@example.com",  # Change to your real email
    "github": "https://github.com/",  # Change to your profile
    "linkedin": "https://www.linkedin.com/",  # Change to your profile
}

# Change these before publishing. You can also set ADMIN_USERNAME and ADMIN_PASSWORD
# as environment variables.
ADMIN_USERNAME = os.environ.get("ADMIN_USERNAME", "admin")
ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "ChangeMe123!")

DEFAULT_PROJECTS = [
    ("01", "REST API Starter", "A structured REST API starter project with clean routes, validation, and database-ready architecture.", "Python, Flask, REST API", "Demo project"),
    ("02", "Task Manager Backend", "A backend concept for managing tasks, users, and application data with clear CRUD operations.", "Python, SQL, CRUD", "Demo project"),
    ("03", "Automation Toolkit", "A collection of Python automation scripts designed to reduce repetitive tasks and simplify workflows.", "Python, Automation", "Demo project"),
]

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with get_db() as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS projects (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                number TEXT NOT NULL,
                title TEXT NOT NULL,
                description TEXT NOT NULL,
                tech TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'Project'
            )
        """)
        db.execute("""
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL,
                message TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
        """)
        count = db.execute("SELECT COUNT(*) FROM projects").fetchone()[0]
        if count == 0:
            db.executemany(
                "INSERT INTO projects (number, title, description, tech, status) VALUES (?, ?, ?, ?, ?)",
                DEFAULT_PROJECTS
            )

def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not session.get("admin_logged_in"):
            return redirect(url_for("admin_login"))
        return view(*args, **kwargs)
    return wrapped

@app.route("/")
def home():
    with get_db() as db:
        projects = db.execute("SELECT * FROM projects ORDER BY id DESC").fetchall()
    return render_template("index.html", profile=PROFILE, projects=projects)

@app.route("/api/contact", methods=["POST"])
def contact():
    data = request.get_json(silent=True) or {}
    name = (data.get("name") or "").strip()
    email = (data.get("email") or "").strip()
    message = (data.get("message") or "").strip()

    if not name or not email or not message:
        return jsonify({"ok": False, "message": "Please complete all fields."}), 400
    if len(name) > 100 or len(email) > 254 or len(message) > 5000:
        return jsonify({"ok": False, "message": "One or more fields are too long."}), 400

    with get_db() as db:
        db.execute(
            "INSERT INTO messages (name, email, message) VALUES (?, ?, ?)",
            (name, email, message)
        )
    return jsonify({"ok": True, "message": "Thanks! Your message has been saved."})

@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    if session.get("admin_logged_in"):
        return redirect(url_for("admin_dashboard"))
    if request.method == "POST":
        username = request.form.get("username", "")
        password = request.form.get("password", "")
        if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
            session.clear()
            session["admin_logged_in"] = True
            return redirect(url_for("admin_dashboard"))
        flash("Incorrect username or password.")
    return render_template("admin_login.html")

@app.route("/admin/logout")
@login_required
def admin_logout():
    session.clear()
    return redirect(url_for("admin_login"))

@app.route("/admin")
@login_required
def admin_dashboard():
    with get_db() as db:
        projects = db.execute("SELECT * FROM projects ORDER BY id DESC").fetchall()
        messages = db.execute("SELECT * FROM messages ORDER BY id DESC").fetchall()
    return render_template("admin.html", projects=projects, messages=messages)

@app.route("/admin/projects/add", methods=["POST"])
@login_required
def add_project():
    title = request.form.get("title", "").strip()
    description = request.form.get("description", "").strip()
    tech = request.form.get("tech", "").strip()
    status = request.form.get("status", "Project").strip() or "Project"
    if not title or not description or not tech:
        flash("Please fill in all project fields.")
        return redirect(url_for("admin_dashboard"))
    with get_db() as db:
        number = f"{db.execute('SELECT COUNT(*) FROM projects').fetchone()[0] + 1:02d}"
        db.execute(
            "INSERT INTO projects (number, title, description, tech, status) VALUES (?, ?, ?, ?, ?)",
            (number, title, description, tech, status)
        )
    flash("Project added successfully.")
    return redirect(url_for("admin_dashboard"))

@app.route("/admin/projects/<int:project_id>/delete", methods=["POST"])
@login_required
def delete_project(project_id):
    with get_db() as db:
        db.execute("DELETE FROM projects WHERE id = ?", (project_id,))
    flash("Project deleted.")
    return redirect(url_for("admin_dashboard"))

@app.route("/admin/messages/<int:message_id>/delete", methods=["POST"])
@login_required
def delete_message(message_id):
    with get_db() as db:
        db.execute("DELETE FROM messages WHERE id = ?", (message_id,))
    flash("Message deleted.")
    return redirect(url_for("admin_dashboard"))

init_db()

if __name__ == "__main__":
    app.run(debug=True)
