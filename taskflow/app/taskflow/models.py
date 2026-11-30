from datetime import datetime, timezone

from flask_login import UserMixin
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import check_password_hash, generate_password_hash

from .scoring import QUADRANT_LABELS, priority_score, quadrant, urgency

db = SQLAlchemy()


def _now():
    return datetime.now(timezone.utc).replace(tzinfo=None)


class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(40), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    tasks = db.relationship("Task", backref="owner", cascade="all, delete-orphan")

    def set_password(self, password: str) -> None:
        self.password_hash = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        return check_password_hash(self.password_hash, password)


class Task(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False, index=True)
    title = db.Column(db.String(120), nullable=False)
    description = db.Column(db.Text, nullable=False, default="")
    importance = db.Column(db.Integer, nullable=False, default=3)
    due_date = db.Column(db.Date, nullable=True)
    status = db.Column(db.String(10), nullable=False, default="open")
    focus_minutes = db.Column(db.Integer, nullable=False, default=0)
    created_at = db.Column(db.DateTime, nullable=False, default=_now)
    completed_at = db.Column(db.DateTime, nullable=True)

    def to_dict(self, today=None):
        q = quadrant(self.importance, self.due_date, today)
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "importance": self.importance,
            "due_date": self.due_date.isoformat() if self.due_date else None,
            "status": self.status,
            "focus_minutes": self.focus_minutes,
            "urgency": urgency(self.due_date, today),
            "priority_score": priority_score(self.importance, self.due_date, today),
            "quadrant": q,
            "quadrant_label": QUADRANT_LABELS[q],
            "created_at": self.created_at.isoformat(),
            "completed_at": self.completed_at.isoformat() if self.completed_at else None,
        }
