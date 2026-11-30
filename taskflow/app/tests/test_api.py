from datetime import date, timedelta


def make(c, **kw):
    payload = {"title": "Write report", "importance": 5, "due_date": date.today().isoformat()}
    payload.update(kw)
    return c.post("/api/tasks", json=payload)


def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200 and r.get_json()["database"] == "up"


def test_api_requires_login(client):
    assert client.get("/api/tasks").status_code == 401


def test_dashboard_redirects_when_logged_out(client):
    assert client.get("/").status_code == 302


def test_register_login_logout(client):
    assert client.post("/register", data={"username": "bob", "password": "password123"}).status_code == 302
    client.post("/logout")
    bad = client.post("/login", data={"username": "bob", "password": "wrong"})
    assert b"Invalid username or password" in bad.data
    ok = client.post("/login", data={"username": "bob", "password": "password123"})
    assert ok.status_code == 302


def test_weak_password_rejected(client):
    r = client.post("/register", data={"username": "bob", "password": "short"})
    assert b"8+ characters" in r.data


def test_create_and_read(auth_client):
    r = make(auth_client)
    assert r.status_code == 201
    body = r.get_json()
    assert body["quadrant"] == "Q1" and body["status"] == "open"
    assert auth_client.get(f"/api/tasks/{body['id']}").status_code == 200


def test_validation_errors(auth_client):
    assert make(auth_client, title="").status_code == 400
    assert make(auth_client, importance=9).status_code == 400
    assert make(auth_client, due_date="tomorrow").status_code == 400


def test_update_delete(auth_client):
    tid = make(auth_client).get_json()["id"]
    r = auth_client.put(f"/api/tasks/{tid}", json={"importance": 1, "due_date": None})
    assert r.get_json()["quadrant"] == "Q4"
    assert auth_client.delete(f"/api/tasks/{tid}").status_code == 204
    assert auth_client.get(f"/api/tasks/{tid}").status_code == 404


def test_complete_and_focus(auth_client):
    tid = make(auth_client).get_json()["id"]
    assert auth_client.post(f"/api/tasks/{tid}/focus", json={"minutes": 25}).get_json()["focus_minutes"] == 25
    assert auth_client.post(f"/api/tasks/{tid}/focus", json={"minutes": 0}).status_code == 400
    assert auth_client.post(f"/api/tasks/{tid}/complete").get_json()["status"] == "done"
    stats = auth_client.get("/api/stats").get_json()
    assert stats["done"] == 1 and stats["focus_minutes"] == 25 and stats["completion_rate"] == 1.0


def test_smart_next_picks_highest_priority(auth_client):
    make(auth_client, title="later", importance=2, due_date=(date.today() + timedelta(days=20)).isoformat())
    make(auth_client, title="overdue", importance=5, due_date=(date.today() - timedelta(days=1)).isoformat())
    assert auth_client.get("/api/next").get_json()["title"] == "overdue"


def test_users_cannot_see_each_others_tasks(app, auth_client):
    tid = make(auth_client).get_json()["id"]
    other = app.test_client()
    other.post("/register", data={"username": "mallory", "password": "password123"})
    assert other.get(f"/api/tasks/{tid}").status_code == 404
    assert other.delete(f"/api/tasks/{tid}").status_code == 404


def test_metrics_exposed(auth_client):
    make(auth_client)
    body = auth_client.get("/metrics").data.decode()
    assert "taskflow_tasks_created_total" in body
    assert 'taskflow_open_tasks{quadrant="Q1"}' in body
    assert "taskflow_http_requests_total" in body
