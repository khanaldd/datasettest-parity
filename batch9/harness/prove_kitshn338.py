#!/usr/bin/env python3
"""kitshn-338: shopping entry olive oil split food=oil unit=olive; right food olive oil unit tbsp amount 2 (LOCAL PREP ONLY, not run, NOT PROVEN). Tier B.
Arms: MODE=explore one buggy arm; full buggy x3/fixed x3/second-route.
Every step dumps UI+screenshot; before-save/after-save around saves.
Made-up accounts only; tokens in memory, never printed."""
import os, sys, time, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa: F401,F403
from api import Client, wait_health
PORT, PKG = 12914, "de.kitshn.android"
BASE, APP_URL = f"http://127.0.0.1:{PORT}", f"http://10.0.2.2:{PORT}"

_client, _token = None, None
def _seed_user_space():
    # 51294242264: /api-token-auth/ 400, no user/space existed.
    # Create made-up user + space with Tandoor's own helper
    # (cookbook.helper.permission_helper.create_space_for_user);
    # credentials via container env, never printed.
    import subprocess
    compose = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                           "..", "cases", "kitshn-338", "docker",
                           "compose.yml")
    script = (
        "import os;"
        "from django.contrib.auth.models import Group, User;"
        "from django_scopes import scopes_disabled;"
        "ctx = scopes_disabled(); ctx.__enter__();"
        "[Group.objects.get_or_create(name=n) for n in ('guest','user','admin')];"
        "u, _ = User.objects.get_or_create(username=os.environ.get('PARITY_USER','parity'));"
        "u.set_password(os.environ.get('PARITY_PASS','parity-madeup-pass-123'));"
        "u.is_staff = True; u.is_superuser = True; u.save();"
        "from cookbook.models import UserSpace;"
        "print('userspace exists', UserSpace.objects.filter(user=u).exists());"
        "exec(\"if not UserSpace.objects.filter(user=u).exists():\\n"
        "    from cookbook.helper.permission_helper import create_space_for_user\\n"
        "    create_space_for_user(u, name='Parity Space')\");"
        "print('kitshn seed ok')")
    env = dict(os.environ); env["PARITY_USER"] = USER; env["PARITY_PASS"] = PASS
    try:
        r = subprocess.run(["docker", "compose", "-f", compose, "exec",
                            "-T", "-e", "PARITY_USER", "-e", "PARITY_PASS",
                            "web", "python", "manage.py", "shell", "-c",
                            script], capture_output=True, text=True,
                           timeout=180, env=env)
        print("kitshn seed rc", r.returncode, (r.stdout or "")[-400:],
              (r.stderr or "")[-400:], flush=True)
    except Exception as e:
        print("kitshn seed ERR", repr(e), flush=True)
def client():
    global _client, _token
    if _client: return _client
    c = Client(BASE); wait_health(c, "/", want=(200,302,401,403,404))
    def _try_token():
        global _token
        code, out = c.json("POST", "/api-token-auth/", {"username": USER, "password": PASS})
        _token = out.get("token") if isinstance(out, dict) else None
        print("tandoor token", code, "ok" if _token else str(out)[:240], flush=True)
        return bool(_token)
    if not _try_token():
        _seed_user_space()
        if not _try_token():
            raise RuntimeError("seed gate: Tandoor user/space seed failed, token auth still 400 (51294242264); do not launch app into login-failed screen")
    c.headers["Authorization"] = "Token " + _token  # memory only
    _client = c; return c
def _list(c, path):
    code, d = c.json("GET", path)
    print("get", path, code, str(d)[:600], flush=True)
    return d.get("results", d) if isinstance(d, dict) else d if isinstance(d, list) else []
def seed():
    c = client()
    for r in _list(c, "/api/shopping-list-entry/"):
        if isinstance(r, dict) and "olive" in json.dumps(r).lower():
            print("delete prior entry", r.get("id"), c.req("DELETE", f"/api/shopping-list-entry/{r.get('id')}/")[0], flush=True)
    for path, name in [("/api/food/","olive oil"),("/api/unit/","tbsp")]:
        rows = _list(c, path)
        if _token and not any(r.get("name") == name for r in rows if isinstance(r, dict)):
            print("create", path, name, c.json("POST", path, {"name": name})[0], flush=True)
    return get()
def get():
    c = client(); out = []
    for r in _list(c, "/api/shopping-list-entry/"):
        if isinstance(r, dict) and ("olive" in json.dumps(r).lower() or "oil" in json.dumps(r).lower()):
            out.append(r)
    print("shopping olive", json.dumps(out)[:1200], flush=True); return {"entries": out}
def do_task(tag, second=False):
    tap_any([], ["Shopping", "Shopping list"], tag+"-shopping"); time.sleep(3); dump(tag+"-shopping-list")
    tap_any(["add","fab"], ["Add", "New entry", "Add entry", "+"], tag+"-add"); time.sleep(2); dump(tag+"-entry-form")
    set_field(["food","ingredient","name"], ["Food", "Ingredient", "Name"], "olive oil", tag+"-food")
    time.sleep(2); dump(tag+"-suggestions")
    tap_any([], ["olive oil"], tag+"-pick-suggestion"); time.sleep(2); dump(tag+"-after-pick")  # BUG TRIGGER
    try: set_field(["amount"], ["Amount"], "2", tag+"-amount"); hide_kb()
    except Exception as e: print("amount miss", e, flush=True)
    try:
        tap_any([], ["Unit"], tag+"-unit-field"); time.sleep(2); dump(tag+"-unit-picker")
        tap_any([], ["tbsp"], tag+"-pick-tbsp"); time.sleep(1.5)
    except Exception as e: print("unit miss", e, flush=True)
    dump(tag+"-before-save")
    tap_any(["save","add"], ["Save", "Add", "Confirm"], tag+"-save"); time.sleep(5); dump(tag+"-after-save")

def arm(apk, tag, second=False):
    before = seed(); print(tag, "before", str(before)[:900], flush=True)
    pkg = install_discover(apk, tag, PKG)
    launch(pkg, tag)
    setup_server_login(tag, APP_URL)
    time.sleep(5); r = dump(tag + "-ready"); print("READY UI", texts(r), flush=True)
    if find(r, substr="Login failed"):
        raise RuntimeError(f"setup gate: kitshn login failed ui={texts(r)}")
    do_task(tag, second=second); time.sleep(4)
    after = get(); print(tag, "after", str(after)[:900], flush=True)
    return {"tag": tag, "before": before, "after": after}
if __name__ == "__main__":
    run_main(arm)
