import hmac
import os
import secrets
import sqlite3
import time
from contextlib import contextmanager
from datetime import date, timedelta
from functools import wraps
from pathlib import Path

from flask import Flask, abort, flash, g, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash

app = Flask(__name__)
app.config["DATABASE"] = Path(__file__).with_name("leave.db")
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
# Persist the signing key so restarting the local app does not change it.
key_file = Path(__file__).with_name(".session_key")
if not key_file.exists():
    try:
        key_file.write_text(secrets.token_hex(32))
    except OSError:
        pass
app.secret_key = os.environ.get("LEAVE_SECRET_KEY") or (
    key_file.read_text() if key_file.exists() else secrets.token_hex(32)
)
LOCK_SECONDS = 300


@contextmanager
def database():
    connection = sqlite3.connect(app.config["DATABASE"], timeout=15)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    try:
        with connection:
            yield connection
    finally:
        connection.close()


def init_db():
    with database() as db:
        db.executescript("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY,
                username TEXT UNIQUE NOT NULL,
                name TEXT NOT NULL,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL CHECK(role IN ('employee', 'manager')),
                balance INTEGER NOT NULL DEFAULT 12 CHECK(balance >= 0)
            );
            CREATE TABLE IF NOT EXISTS login_attempts (
                username TEXT PRIMARY KEY,
                failures INTEGER NOT NULL DEFAULT 0,
                locked_until REAL NOT NULL DEFAULT 0
            );
            CREATE TABLE IF NOT EXISTS leave_requests (
                id INTEGER PRIMARY KEY,
                employee_id INTEGER NOT NULL REFERENCES users(id),
                from_date TEXT NOT NULL,
                to_date TEXT NOT NULL,
                reason TEXT NOT NULL,
                days INTEGER NOT NULL CHECK(days >= 0),
                status TEXT NOT NULL DEFAULT 'Pending'
                    CHECK(status IN ('Pending', 'Approved', 'Rejected')),
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                reviewed_at TEXT,
                reviewed_by INTEGER REFERENCES users(id)
            );
        """)
        accounts = (
            ("employee1", "Shivam Behera", "Employee@123", "employee"),
            ("employee2", "Demo Employee", "Employee@123", "employee"),
            ("manager", "Team Manager", "Manager@123", "manager"),
        )
        for username, name, password, role in accounts:
            if not db.execute("SELECT 1 FROM users WHERE username = ?", (username,)).fetchone():
                db.execute(
                    "INSERT INTO users(username, name, password_hash, role) VALUES (?, ?, ?, ?)",
                    (username, name, generate_password_hash(password), role),
                )


def count_leave_days(start, end):
    """Count both endpoints, excluding every Sunday."""
    length = (end - start).days + 1
    weeks, remainder = divmod(length, 7)
    return weeks * 6 + sum((start.weekday() + day) % 7 != 6 for day in range(remainder))


@app.before_request
def load_user_and_check_csrf():
    g.user = None
    if session.get("user_id"):
        with database() as db:
            g.user = db.execute("SELECT * FROM users WHERE id = ?", (session["user_id"],)).fetchone()
    session.setdefault("csrf", secrets.token_urlsafe(24))
    if request.method == "POST":
        if not hmac.compare_digest(
            request.form.get("csrf", "").encode(), session["csrf"].encode()
        ):
            abort(400, "Invalid form token. Refresh the page and try again.")


def require_login(role=None):
    def decorate(view):
        @wraps(view)
        def wrapped(*args, **kwargs):
            if g.user is None:
                return redirect(url_for("login"))
            if role and g.user["role"] != role:
                abort(403)
            return view(*args, **kwargs)
        return wrapped
    return decorate


@app.route("/", methods=["GET", "POST"])
def login():
    if g.user is not None:
        return redirect(url_for("dashboard"))
    if request.method == "POST":
        username = request.form.get("username", "").strip().lower()[:80]
        password = request.form.get("password", "")
        with database() as db:
            # Serializing attempts prevents concurrent logins bypassing the limit.
            db.execute("BEGIN IMMEDIATE")
            attempt = db.execute("SELECT * FROM login_attempts WHERE username = ?", (username,)).fetchone()
            now = time.time()
            if attempt and attempt["locked_until"] > now:
                flash("Login blocked after 3 failed attempts. Try again in 5 minutes.", "error")
            else:
                user = db.execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()
                if user and check_password_hash(user["password_hash"], password):
                    db.execute("DELETE FROM login_attempts WHERE username = ?", (username,))
                    session.clear()
                    session["user_id"] = user["id"]
                    session["csrf"] = secrets.token_urlsafe(24)
                    return redirect(url_for("dashboard"))
                failures = (attempt["failures"] if attempt and not attempt["locked_until"] else 0) + 1
                locked_until = now + LOCK_SECONDS if failures >= 3 else 0
                db.execute(
                    """INSERT INTO login_attempts VALUES (?, ?, ?)
                       ON CONFLICT(username) DO UPDATE SET
                       failures = excluded.failures, locked_until = excluded.locked_until""",
                    (username, failures, locked_until),
                )
                message = (
                    "Login blocked after 3 failed attempts. Try again in 5 minutes."
                    if failures >= 3 else f"Wrong username or password. {3 - failures} attempt(s) remaining."
                )
                flash(message, "error")
    return render_template("login.html")


@app.get("/dashboard")
@require_login()
def dashboard():
    endpoint = "manager_dashboard" if g.user["role"] == "manager" else "employee_dashboard"
    return redirect(url_for(endpoint))


@app.get("/employee")
@require_login("employee")
def employee_dashboard():
    with database() as db:
        requests = db.execute(
            "SELECT * FROM leave_requests WHERE employee_id = ? ORDER BY id DESC",
            (g.user["id"],),
        ).fetchall()
    return render_template("employee_dashboard.html", requests=requests, today=date.today().isoformat())


@app.get("/manager")
@require_login("manager")
def manager_dashboard():
    with database() as db:
        requests = db.execute("""
            SELECT r.*, u.name, u.balance FROM leave_requests r
            JOIN users u ON r.employee_id = u.id
            ORDER BY CASE WHEN r.status = 'Pending' THEN 0 ELSE 1 END, r.id DESC
        """).fetchall()
    return render_template("manager_dashboard.html", requests=requests)


@app.post("/apply")
@require_login("employee")
def apply_leave():
    try:
        start = date.fromisoformat(request.form.get("from_date", ""))
        end = date.fromisoformat(request.form.get("to_date", ""))
    except ValueError:
        flash("Enter valid from and to dates.", "error")
        return redirect(url_for("dashboard"))
    reason = request.form.get("reason", "").strip()
    if start < date.today():
        flash("From date cannot be in the past.", "error")
    elif end < start:
        flash("To date cannot be before the from date.", "error")
    elif not 1 <= len(reason) <= 1000:
        flash("Enter a reason of up to 1,000 characters.", "error")
    else:
        with database() as db:
            # Check and insert together to prevent concurrent overlapping requests.
            db.execute("BEGIN IMMEDIATE")
            overlap = db.execute("""
                SELECT 1 FROM leave_requests
                WHERE employee_id = ? AND status IN ('Pending', 'Approved')
                AND from_date <= ? AND to_date >= ?
            """, (g.user["id"], end.isoformat(), start.isoformat())).fetchone()
            if overlap:
                flash("These dates overlap an existing Pending or Approved request.", "error")
            else:
                db.execute("""
                    INSERT INTO leave_requests(employee_id, from_date, to_date, reason, days)
                    VALUES (?, ?, ?, ?, ?)
                """, (g.user["id"], start.isoformat(), end.isoformat(), reason, count_leave_days(start, end)))
                flash("Leave request submitted for manager review.", "success")
    return redirect(url_for("dashboard"))


@app.post("/requests/<int:request_id>/<action>")
@require_login("manager")
def review_leave(request_id, action):
    if action not in ("approve", "reject"):
        abort(404)
    with database() as db:
        # A single transaction keeps the decision and balance consistent on retries.
        db.execute("BEGIN IMMEDIATE")
        leave = db.execute("SELECT * FROM leave_requests WHERE id = ?", (request_id,)).fetchone()
        if leave is None:
            abort(404)
        if leave["status"] != "Pending":
            flash("This request has already been reviewed.", "error")
        elif action == "approve" and not db.execute(
            "UPDATE users SET balance = balance - ? WHERE id = ? AND balance >= ?",
            (leave["days"], leave["employee_id"], leave["days"]),
        ).rowcount:
            flash("Approval blocked. The employee has insufficient leave balance.", "error")
        else:
            status = "Approved" if action == "approve" else "Rejected"
            db.execute("""
                UPDATE leave_requests SET status = ?, reviewed_at = CURRENT_TIMESTAMP,
                reviewed_by = ? WHERE id = ?
            """, (status, g.user["id"], request_id))
            flash(f"Request #{request_id} {status.lower()}.", "success")
    return redirect(url_for("dashboard"))


@app.post("/logout")
@require_login()
def logout():
    session.clear()
    return redirect(url_for("login"))


@app.after_request
def prevent_cached_private_pages(response):
    response.headers["Cache-Control"] = "no-store"
    return response


init_db()

if __name__ == "__main__":
    app.run(debug=False)
