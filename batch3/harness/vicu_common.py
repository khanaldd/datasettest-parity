"""Shared Vikunja seed/check for vicu-98/99 (LOCAL PREP ONLY, not run).
Register made-up user via API (idempotent), login -> JWT, one project,
delete same-title tasks before each arm. Task shape printed raw (explore)."""
import os, sys, datetime
sys.path.insert(0, os.path.dirname(__file__))
from common import USER, PASS
from api import Client, wait_health

def make_client(port):
    c = Client(f"http://127.0.0.1:{port}")
    wait_health(c, "/api/v1/info")
    # register (409/400 if exists is fine), then login
    c.json("POST", "/api/v1/register",
           {"username": USER, "email": "parity@example.invalid", "password": PASS})
    code, d = c.json("POST", "/api/v1/login", {"username": USER, "password": PASS})
    tok = d.get("token") if isinstance(d, dict) else None
    if not tok:
        raise RuntimeError(f"vikunja login failed code={code} (explore: check register shape)")
    c.headers["Authorization"] = "Bearer " + tok  # value never printed
    return c

def ensure_project(c):
    code, d = c.json("GET", "/api/v1/projects")
    rows = d if isinstance(d, list) else []
    for p in rows:
        if p.get("title") == "Parity Project":
            return p["id"]
    code, d = c.json("PUT", "/api/v1/projects", {"title": "Parity Project"})
    if isinstance(d, dict) and d.get("id"):
        return d["id"]
    raise RuntimeError(f"project create failed code={code} {str(d)[:400]}")

def tasks(c, title, pid=None):
    # 51294159129: /tasks/all?per_page=100 -> HTTP 400 on pinned
    # Vikunja. Try route variants, print each code, use first list.
    paths = ["/api/v1/tasks/all", "/api/v1/tasks"]
    if pid:
        paths.append(f"/api/v1/projects/{pid}/tasks")
    rows = []
    for path in paths:
        code, d = c.json("GET", path)
        print("tasks try", path, code, flush=True)
        rows = d if isinstance(d, list) else (d.get("tasks") or []) if isinstance(d, dict) else []
        if code == 200:
            break
    print("tasks total", len(rows), [r.get("title") for r in rows][:20], flush=True)
    return [r for r in rows if r.get("title") == title]

def seed(port, title):
    c = make_client(port)
    pid = ensure_project(c)
    for t in tasks(c, title, pid):
        c.json("DELETE", f"/api/v1/tasks/{t['id']}")
    print("seeded vikunja project", pid, "title cleared", title, flush=True)
    return c, pid

def get_task(c, title):
    rows = tasks(c, title)
    if not rows:
        return None
    code, d = c.json("GET", f"/api/v1/tasks/{rows[0]['id']}")
    print("task raw", str(d)[:2000], flush=True)
    return d if isinstance(d, dict) else rows[0]

def due_parts(task):
    """(offset_days_from_today, 'HH:MM'|None) from due_date; None time if
    null/zero/midnight/date-only (vicu-98 wrong shape)."""
    if not task:
        return None, None
    raw = str(task.get("due_date") or "")
    print("due_date raw", raw, "reminders raw", task.get("reminders"), flush=True)
    if not raw or raw.startswith("0001"):
        return None, None
    try:
        dt = datetime.datetime.fromisoformat(raw.replace("Z", "+00:00"))
    except Exception:
        return None, None
    offset = (dt.date() - datetime.date.today()).days
    # local-date offset can shift by TZ; also accept tomorrow-ish raw date
    hhmm = dt.strftime("%H:%M")
    if hhmm == "00:00":
        hhmm = None
    return offset, hhmm
