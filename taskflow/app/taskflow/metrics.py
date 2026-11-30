"""Prometheus metrics: technical (HTTP) and business (tasks, focus time)."""
import time

from flask import Response, g, request
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Gauge, Histogram, generate_latest

REQUESTS = Counter(
    "taskflow_http_requests_total", "HTTP requests", ["method", "endpoint", "status"]
)
LATENCY = Histogram(
    "taskflow_http_request_duration_seconds", "HTTP request latency", ["endpoint"]
)
TASKS_CREATED = Counter("taskflow_tasks_created_total", "Tasks created")
TASKS_COMPLETED = Counter("taskflow_tasks_completed_total", "Tasks completed")
FOCUS_MINUTES = Counter("taskflow_focus_minutes_total", "Focus minutes logged")
OPEN_TASKS = Gauge("taskflow_open_tasks", "Open tasks by quadrant", ["quadrant"])
OVERDUE_TASKS = Gauge("taskflow_overdue_tasks", "Open tasks that are overdue")


def init_metrics(app):
    @app.before_request
    def _start():
        g._start = time.perf_counter()

    @app.after_request
    def _record(resp):
        endpoint = request.url_rule.rule if request.url_rule else "unmatched"
        start = getattr(g, "_start", None)
        if start is not None:
            LATENCY.labels(endpoint).observe(time.perf_counter() - start)
        REQUESTS.labels(request.method, endpoint, resp.status_code).inc()
        return resp


def refresh_gauges():
    from .models import Task

    counts = {"Q1": 0, "Q2": 0, "Q3": 0, "Q4": 0}
    overdue = 0
    for t in Task.query.filter_by(status="open").all():
        d = t.to_dict()
        counts[d["quadrant"]] += 1
        overdue += d["urgency"] == 5
    for q, n in counts.items():
        OPEN_TASKS.labels(q).set(n)
    OVERDUE_TASKS.set(overdue)


def metrics_response():
    refresh_gauges()
    return Response(generate_latest(), mimetype=CONTENT_TYPE_LATEST)
