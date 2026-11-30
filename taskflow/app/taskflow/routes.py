from datetime import date, datetime, timezone

from flask import Blueprint, flash, jsonify, redirect, render_template, request, url_for
from flask_login import current_user, login_required, login_user, logout_user
from sqlalchemy import text

from . import metrics
from .models import Task, User, db

web = Blueprint("web", __name__)
api = Blueprint("api", __name__, url_prefix="/api")


# ---------------------------------------------------------------- web pages
@web.get("/")
@login_required
def index():
    return render_template("dashboard.html")


@web.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        user = User.query.filter_by(username=request.form.get("username", "").strip()).first()
        if user and user.check_password(request.form.get("password", "")):
            login_user(user)
            return redirect(url_for("web.index"))
        flash("Invalid username or password", "error")
    return render_template("auth.html", mode="login")


@web.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        if not (3 <= len(username) <= 40) or len(password) < 8:
            flash("Username needs 3+ characters and password 8+ characters", "error")
        elif User.query.filter_by(username=username).first():
            flash("Username already taken", "error")
        else:
            user = User(username=username)
            user.set_password(password)
            db.session.add(user)
            db.session.commit()
            login_user(user)
            return redirect(url_for("web.index"))
    return render_template("auth.html", mode="register")


@web.post("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("web.login"))


@web.get("/health")
def health():
    try:
        db.session.execute(text("SELECT 1"))
    except Exception:  # noqa: BLE001
        return jsonify(status="unhealthy", database="down"), 503
    return jsonify(status="ok", database="up")


@web.get("/metrics")
def prometheus_metrics():
    return metrics.metrics_response()


# ------------------------------------------------------------------ REST API
def _parse(data, partial=False):
    clean, errors = {}, {}
    if not isinstance(data, dict):
        return {}, {"body": "JSON object expected"}
    if "title" in data or not partial:
        title = str(data.get("title", "")).strip()
        if not title or len(title) > 120:
            errors["title"] = "required, max 120 characters"
        clean["title"] = title
    if "description" in data:
        desc = str(data["description"] or "")
        if len(desc) > 1000:
            errors["description"] = "max 1000 characters"
        clean["description"] = desc
    if "importance" in data or not partial:
        try:
            imp = int(data.get("importance", 3))
            if not 1 <= imp <= 5:
                raise ValueError
            clean["importance"] = imp
        except (TypeError, ValueError):
            errors["importance"] = "integer between 1 and 5"
    if "due_date" in data:
        raw = data["due_date"]
        if raw in (None, ""):
            clean["due_date"] = None
        else:
            try:
                clean["due_date"] = date.fromisoformat(str(raw))
            except ValueError:
                errors["due_date"] = "use YYYY-MM-DD"
    return clean, errors


def _own_task(task_id):
    task = db.session.get(Task, task_id)
    if task is None or task.user_id != current_user.id:
        return None
    return task


def _not_found():
    return jsonify(error="task not found"), 404


@api.get("/tasks")
@login_required
def list_tasks():
    q = Task.query.filter_by(user_id=current_user.id)
    status = request.args.get("status")
    if status in ("open", "done"):
        q = q.filter_by(status=status)
    tasks = [t.to_dict() for t in q.all()]
    tasks.sort(key=lambda t: -t["priority_score"])
    return jsonify(tasks)


@api.post("/tasks")
@login_required
def create_task():
    clean, errors = _parse(request.get_json(silent=True))
    if errors:
        return jsonify(error="validation failed", details=errors), 400
    task = Task(user_id=current_user.id, **clean)
    db.session.add(task)
    db.session.commit()
    metrics.TASKS_CREATED.inc()
    return jsonify(task.to_dict()), 201


@api.get("/tasks/<int:task_id>")
@login_required
def get_task(task_id):
    task = _own_task(task_id)
    return jsonify(task.to_dict()) if task else _not_found()


@api.put("/tasks/<int:task_id>")
@login_required
def update_task(task_id):
    task = _own_task(task_id)
    if not task:
        return _not_found()
    clean, errors = _parse(request.get_json(silent=True), partial=True)
    if errors:
        return jsonify(error="validation failed", details=errors), 400
    for key, value in clean.items():
        setattr(task, key, value)
    db.session.commit()
    return jsonify(task.to_dict())


@api.delete("/tasks/<int:task_id>")
@login_required
def delete_task(task_id):
    task = _own_task(task_id)
    if not task:
        return _not_found()
    db.session.delete(task)
    db.session.commit()
    return "", 204


@api.post("/tasks/<int:task_id>/complete")
@login_required
def complete_task(task_id):
    task = _own_task(task_id)
    if not task:
        return _not_found()
    if task.status != "done":
        task.status = "done"
        task.completed_at = datetime.now(timezone.utc).replace(tzinfo=None)
        db.session.commit()
        metrics.TASKS_COMPLETED.inc()
    return jsonify(task.to_dict())


@api.post("/tasks/<int:task_id>/focus")
@login_required
def log_focus(task_id):
    task = _own_task(task_id)
    if not task:
        return _not_found()
    data = request.get_json(silent=True) or {}
    try:
        minutes = int(data.get("minutes", 0))
        if not 1 <= minutes <= 240:
            raise ValueError
    except (TypeError, ValueError):
        return jsonify(error="minutes must be an integer between 1 and 240"), 400
    task.focus_minutes += minutes
    db.session.commit()
    metrics.FOCUS_MINUTES.inc(minutes)
    return jsonify(task.to_dict())


@api.get("/next")
@login_required
def next_task():
    """Smart pick: the open task you should work on right now."""
    tasks = [t.to_dict() for t in Task.query.filter_by(user_id=current_user.id, status="open")]
    if not tasks:
        return jsonify(message="nothing open - enjoy the free time"), 200
    tasks.sort(key=lambda t: (-t["priority_score"], t["due_date"] or "9999-12-31"))
    return jsonify(tasks[0])


@api.get("/stats")
@login_required
def stats():
    tasks = [t.to_dict() for t in Task.query.filter_by(user_id=current_user.id)]
    open_tasks = [t for t in tasks if t["status"] == "open"]
    by_q = {"Q1": 0, "Q2": 0, "Q3": 0, "Q4": 0}
    for t in open_tasks:
        by_q[t["quadrant"]] += 1
    done = len(tasks) - len(open_tasks)
    return jsonify(
        total=len(tasks),
        open=len(open_tasks),
        done=done,
        overdue=sum(t["urgency"] == 5 for t in open_tasks),
        completion_rate=round(done / len(tasks), 2) if tasks else 0,
        focus_minutes=sum(t["focus_minutes"] for t in tasks),
        by_quadrant=by_q,
    )
