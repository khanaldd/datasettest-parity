#!/usr/bin/env python3
"""odk-34460 prove. Bug: group-triggered dynamic default
if(once(${beneficiaries}=0),'no_info',null) on eight rating fields in
group2 overrides user choice 'good' on submit in Collect v2022.2.3;
fixed v2022.3.0 + Enketo save 'good'. Seed via Central v1.5.4 API
(harness seeding, not agent steps). Step = one agent action incl
setup/navigation/swipes, counted live in STEPS per arm."""
import os, sys, time, re, json, zipfile, io, subprocess
import xml.etree.ElementTree as ET
sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa: F401,F403
from api import Client

PORT, PKG = 9915, "org.odk.collect.android"
BASE = f"http://127.0.0.1:{PORT}"
API = "http://127.0.0.1:9916"  # seed/readback direct to service
EMAIL, PASS = "parity@example.invalid", "parity-madeup-pass-123"
FORM_ID, FORM_TITLE = "odk34460", "Distribution Monitoring 34460"
RATINGS = ["distribution", "entitlements", "quality", "quantity",
           "timeliness", "staff_conduct", "safety", "overall"]
EVID = os.environ.get("EVIDENCE_DIR", "evidence")
STATE_F = os.path.join(EVID, "odk-state.json")
_c, _state, STEPS = None, {}, []

def step(what):
    STEPS.append(what)
    print("STEP", len(STEPS), what, flush=True)

# ---------- XLSX (minimal, inline strings; pyxform converts) ----------
def _sheet(rows):
    def col(i):
        s = ""
        i += 1
        while i:
            i, r = divmod(i - 1, 26)
            s = chr(65 + r) + s
        return s
    out = ['<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
           '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><sheetData>']
    for ri, row in enumerate(rows, 1):
        out.append(f'<row r="{ri}">')
        for ci, v in enumerate(row):
            if v is None or v == "":
                continue
            esc = (str(v).replace("&", "&amp;").replace("<", "&lt;")
                   .replace(">", "&gt;"))
            out.append(f'<c r="{col(ci)}{ri}" t="inlineStr"><is><t>{esc}</t></is></c>')
        out.append("</row>")
    out.append("</sheetData></worksheet>")
    return "".join(out)

_XLSX_B64 = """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"""

def xlsx_bytes():
    # XLSForm generated with openpyxl mirroring the reported structure
    # (see seed.md); embedded so the runner needs no xlsx library.
    import base64
    return base64.b64decode(_XLSX_B64)

# ---------- Central API seed/check ----------
def client():
    global _c
    if _c:
        return _c
    c = Client(API)
    t0 = time.time()
    while time.time() - t0 < 900:
        code, _ = c.req("GET", "/v1/projects")
        if code in (200, 401, 403):
            break
        time.sleep(10)
    else:
        raise RuntimeError("central service not up in 900s (docker logs)")
    _c = c
    return c

def docker_exec_service(*args, service="service"):
    r = subprocess.run(["docker", "ps", "-q", "--filter",
                        f"label=com.docker.compose.service={service}"],
                       capture_output=True, text=True)
    cid = r.stdout.strip().splitlines()
    if not cid:
        raise RuntimeError("service container not found: " + r.stdout + r.stderr)
    r = subprocess.run(["docker", "exec", cid[0]] + list(args),
                       capture_output=True, text=True, timeout=300)
    print("docker exec", args[0], args[1] if len(args) > 1 else "",
          "rc", r.returncode, (r.stdout + r.stderr)[:600], flush=True)
    return r

def quiet_json(c, method, path, body=None):
    """Like Client.json but never prints the response (tokens)."""
    import urllib.request, urllib.error
    data = json.dumps(body).encode() if body is not None else None
    h = dict(c.headers)
    if data:
        h["Content-Type"] = "application/json"
    req = urllib.request.Request(c.base + path, method=method, data=data,
                                 headers=h)
    try:
        with c.opener.open(req, timeout=60) as resp:
            code, txt = resp.status, resp.read().decode("utf-8", "ignore")
    except urllib.error.HTTPError as e:
        code, txt = e.code, e.read().decode("utf-8", "ignore")
    print("http(quiet)", method, path, code, flush=True)
    try:
        return code, json.loads(txt)
    except Exception:
        return code, txt

def login(c):
    code, d = quiet_json(c, "POST", "/v1/sessions",
                         {"email": EMAIL, "password": PASS})
    if code != 200 or not isinstance(d, dict) or not d.get("token"):
        raise RuntimeError(f"admin login failed {code} {str(d)[:300]}")
    c.headers["Authorization"] = "Bearer " + d["token"]

def seed():
    global _state
    c = client()
    if os.path.exists(STATE_F):
        _state = json.load(open(STATE_F))
    if not _state.get("project_id"):
        docker_exec_service("odk-cmd", "user-create", "-u", EMAIL, "-p", PASS)
        docker_exec_service("odk-cmd", "user-promote", "-u", EMAIL)
        login(c)
        code, projects = c.json("GET", "/v1/projects")
        proj = next((p for p in projects if p.get("name") == "Parity 34460"),
                    None) if isinstance(projects, list) else None
        if not proj:
            code, proj = c.json("POST", "/v1/projects", {"name": "Parity 34460"})
        print("project", code, proj, flush=True)
        pid = proj["id"]
        code, forms = c.json("GET", f"/v1/projects/{pid}/forms")
        if not (isinstance(forms, list)
                and any(f.get("xmlFormId") == FORM_ID for f in forms)):
            code, d = c.req(
                "POST", f"/v1/projects/{pid}/forms?publish=true",
                xlsx_bytes(),
                headers={"Content-Type":
                         "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                         "X-XlsForm-FormId-Fallback": FORM_ID})
            print("form upload", code, str(d)[:800], flush=True)
            if code not in (200, 201):
                raise RuntimeError(f"form upload failed {code}")
        # wait enketoId (worker pushes form to enketo after publish)
        enketo_id = None
        for _ in range(36):
            code, form = c.json("GET", f"/v1/projects/{pid}/forms/{FORM_ID}")
            enketo_id = form.get("enketoId") if isinstance(form, dict) else None
            print("form enketoId", enketo_id, flush=True)
            if enketo_id:
                break
            time.sleep(10)
        if not enketo_id:
            docker_exec_service("node", "-e",
                "require('http').get('http://enketo:8005/-/',r=>{"
                "console.log('enketo status',r.statusCode);r.resume()})"
                ".on('error',e=>console.log('enketo err',e.message))")
            raise RuntimeError("enketoId never appeared (worker/enketo logs)")
        code, roles = c.json("GET", "/v1/roles")
        print("roles", code, roles, flush=True)
        role_by = {r.get("system"): r.get("id") for r in roles} \
            if isinstance(roles, list) else {}
        code, app_user = quiet_json(c, "POST", f"/v1/projects/{pid}/app-users",
                                {"displayName": "parity-collect"})
        print("app-user", code, {k: v for k, v in app_user.items()
                                 if k not in ("token", "csrf")}, flush=True)
        token = app_user["token"]
        for sysname in ("app-user", "formfill"):
            if role_by.get(sysname):
                code, d = c.json(
                    "POST",
                    f"/v1/projects/{pid}/forms/{FORM_ID}/assignments/"
                    f"{role_by[sysname]}/{app_user['id']}")
                print("app-user assignment", sysname, code, str(d)[:200],
                      flush=True)
                break
        code, link = quiet_json(
            c, "POST", f"/v1/projects/{pid}/forms/{FORM_ID}/public-links",
            {"displayName": "parity-web"})
        print("public-link", code, {k: v for k, v in link.items()
                                    if k not in ("token", "csrf")}, flush=True)
        for sysname in ("pub-link", "public-link", "formfill"):
            if role_by.get(sysname):
                code, d = c.json(
                    "POST",
                    f"/v1/projects/{pid}/forms/{FORM_ID}/assignments/"
                    f"{role_by[sysname]}/{link['id']}")
                print("public-link assignment", sysname, code,
                      str(d)[:200], flush=True)
                break
        # enketo fetches downloadUrl http://10.0.2.2:9915/... by IP
        # literal; alias that IP on runner lo so gateway routing lands
        # on nginx (published all-interfaces).
        r = subprocess.run(["sudo", "ip", "addr", "add", "10.0.2.2/32",
                            "dev", "lo"], capture_output=True, text=True)
        print("ip alias 10.0.2.2 rc", r.returncode, r.stderr[:200],
              flush=True)
        docker_exec_service("sh", "-c",
            "wget -qO- -T 5 http://10.0.2.2:9915/; "
            "echo wget_rc=$?; wget -qO- -T 5 http://service:8383/v1/projects; "
            "echo svc_rc=$?", service="enketo")
        _state = {"project_id": pid, "enketo_id": enketo_id,
                  "app_token": token, "public_token": link["token"]}
        os.makedirs(EVID, exist_ok=True)
        json.dump(_state, open(STATE_F, "w"))
    else:
        login(c)
    print("seed state project", _state["project_id"],
          "enketo", _state["enketo_id"], flush=True)
    return snapshot()

def submissions():
    c = client()
    pid = _state["project_id"]
    code, d = c.json("GET", f"/v1/projects/{pid}/forms/{FORM_ID}/submissions")
    return d if isinstance(d, list) else []

def snapshot():
    return {s.get("instanceId") for s in submissions()}

def get(exclude=(), wait=180):
    """Newest submission not in exclude; ratings from its XML."""
    c = client()
    pid = _state["project_id"]
    t0 = time.time()
    while True:
        subs = [s for s in submissions()
                if s.get("instanceId") not in set(exclude)]
        if subs:
            subs.sort(key=lambda s: s.get("createdAt") or "")
            inst = subs[-1]["instanceId"]
            code, xml = c.req(
                "GET",
                f"/v1/projects/{pid}/forms/{FORM_ID}/submissions/{inst}.xml")
            print("submission xml", code, str(xml)[:1500], flush=True)
            vals = []
            for r in RATINGS:
                m = re.search(rf"<{r}>([^<]*)</{r}>", xml or "")
                vals.append(m.group(1).strip() if m else None)
            return {"ratings": vals}
        if time.time() - t0 > wait:
            return {"ratings": [None] * 8}
        time.sleep(5)

# ---------- Collect UI ----------
def tap_step(labels, name, rids=()):
    tap_any(list(rids), labels, name)
    step("tap " + "/".join(labels[:2]))

def swipe_next(tag):
    adb("shell", "input", "swipe", "900", "1200", "200", "1200", "300")
    time.sleep(1.5)
    step("swipe next")
    return dump(tag)

def setup_collect(tag):
    url = (f"http://10.0.2.2:{PORT}/v1/key/{_state['app_token']}"
           f"/projects/{_state['project_id']}")
    r = dump(tag + "-setup0"); print("SETUP UI", texts(r), flush=True)
    r = dismiss_dialogs(r, tag)
    if exact_nodes(r, "Manually enter project details") or \
            exact_nodes(r, "Configure manually"):
        tap_step(["Manually enter project details", "Configure manually"],
                 tag + "-manual", rids=["configure_manually_button"])
        time.sleep(2)
    r = dump(tag + "-manual"); print("MANUAL UI", texts(r), flush=True)
    r = dismiss_dialogs(r, tag)
    edits = [n for n in nodes(r) if "EditText" in n.get("class", "")]
    if not edits:
        raise RuntimeError(f"manual config: no URL field ui={texts(r)}")
    # adb input text dropped the /projects/1 suffix on a long URL
    # (explore 51727143280); type in chunks and verify exact value.
    for attempt in range(3):
        set_field_by_label("URL", url[:40], tag + "-url")
        for i in range(40, len(url), 20):
            type_value(url[i:i + 20])
        r = dump(tag + "-url-check")
        vals = [(n.get("text") or "") for n in nodes(r)
                if "url_input" in (n.get("resource-id") or "")]
        print("URL CHECK attempt", attempt, vals == [url], flush=True)
        if vals == [url]:
            break
    else:
        raise RuntimeError("URL field never held exact token URL")
    step("type server token URL")
    hide_kb()
    r = dump(tag + "-url-filled"); print("URL FILLED", texts(r), flush=True)
    # submit button: Add / Next / Done (exact clickable)
    for lab in ("Add", "Next", "Done", "Save"):
        if exact_nodes(r, lab):
            tap_step([lab], tag + "-add")
            break
    else:
        raise RuntimeError(f"manual config: no Add/Next ui={texts(r)}")
    for i in range(20):
        time.sleep(3)
        r = dump(tag + f"-home{i}"); print("HOME UI", texts(r), flush=True)
        r = dismiss_dialogs(r, tag)
        t = " ".join((x[0] or "") for x in texts(r))
        if "Fill Blank Form" in t:
            return
    raise RuntimeError(f"collect home never appeared ui={texts(r)}")

def open_form(tag):
    tap_step(["Fill Blank Form"], tag + "-fill")
    time.sleep(2)
    r = dismiss_dialogs(dump(tag + "-blank-list"), tag)
    r = dump(tag + "-blank-list2"); print("BLANK LIST", texts(r), flush=True)
    if not find(r, substr=FORM_TITLE):
        # download route: back, Get Blank Form, select, Get Selected
        back(); step("back")
        tap_step(["Get Blank Form"], tag + "-get")
        time.sleep(3)
        r = dump(tag + "-get-list"); print("GET LIST", texts(r), flush=True)
        if not exact_nodes(r, "Clear All"):
            tap_step([FORM_TITLE], tag + "-get-select")
        tap_step(["Get Selected", "Get selected"], tag + "-get-selected")
        for i in range(15):
            time.sleep(3)
            r = dump(tag + f"-dl{i}"); print("DL UI", texts(r), flush=True)
            if exact_nodes(r, "OK"):
                tap_step(["OK"], tag + "-dl-ok")
                break
            if exact_nodes(r, "Fill Blank Form") and \
                    find(r, rid="enter_data"):
                break
        else:
            back(); step("back")
        r = dump(tag + "-after-dl"); print("AFTER DL", texts(r), flush=True)
        if not find(r, rid="enter_data"):
            back(); step("back")
        tap_step(["Fill Blank Form"], tag + "-fill2")
        time.sleep(2)
        r = dump(tag + "-blank-list2")
        print("BLANK LIST2", texts(r), flush=True)
    tap_step([FORM_TITLE], tag + "-open-form")
    time.sleep(3)
    r = dump(tag + "-q0"); print("Q0 UI", texts(r), flush=True)

FIELDS = [("Visit type", "select", "Monitoring"),
          ("Distribution site type", "select", "Distribution point"),
          ("Staff present", "int", "3"),
          ("Beneficiaries observed", "int", "0"),
          ("Waiting duration", "select", "Under 30 minutes"),
          ("Complaint mechanism available", "select", "Yes")] + \
         [(f"Rating {i} {r.replace('_', ' ')}", "select", "Good")
          for i, r in enumerate(RATINGS, 1)]

def fill_fields(tag):
    for i, (label, kind, value) in enumerate(FIELDS):
        r = dump(f"{tag}-field{i}")
        print("FIELD UI", label, texts(r), flush=True)
        if label.lower() not in " ".join(
                (x[0] or "") for x in texts(r)).lower():
            raise RuntimeError(f"field {label} not on screen ui={texts(r)}")
        if kind == "select":
            tap_step([value], f"{tag}-field{i}-pick")
        else:
            edits = [n for n in nodes(r) if "EditText" in n.get("class", "")]
            if not edits:
                raise RuntimeError(f"no EditText for {label} ui={texts(r)}")
            tap_node(edits[0]); step(f"tap {label} field")
            time.sleep(0.8)
            type_value(value); step(f"type {label}={value}")
            hide_kb()
        swipe_next(f"{tag}-field{i}-next")

def finalize_and_send(tag, second=False):
    r = dump(tag + "-end"); print("END UI", texts(r), flush=True)
    if second:
        # alt route: save as draft, reopen, swipe to end, finalize, send
        if exact_nodes(r, "Mark form as finalized"):
            tap_step(["Mark form as finalized"], tag + "-unfinalize")
        tap_step(["Save Form and Exit"], tag + "-save-draft")
        time.sleep(3)
        tap_step(["Edit Saved Form"], tag + "-edit-saved")
        time.sleep(2)
        r = dump(tag + "-saved-list"); print("SAVED LIST", texts(r), flush=True)
        tap_step([FORM_TITLE], tag + "-reopen")
        time.sleep(3)
        for i in range(len(FIELDS)):
            swipe_next(f"{tag}-reopen-next{i}")
        r = dump(tag + "-end2"); print("END2 UI", texts(r), flush=True)
        if exact_nodes(r, "Mark form as finalized"):
            tap_step(["Mark form as finalized"], tag + "-finalize")
    tap_step(["Save Form and Exit"], tag + "-save-exit")
    time.sleep(3)
    r = dump(tag + "-home2"); print("HOME2 UI", texts(r), flush=True)
    tap_step(["Send Finalized Form"], tag + "-send-list")
    time.sleep(2)
    r = dump(tag + "-finalized-list")
    print("FINALIZED LIST", texts(r), flush=True)
    tap_step([FORM_TITLE], tag + "-select-finalized")
    tap_step(["Send Selected", "Send selected"], tag + "-send-selected")
    for i in range(20):
        time.sleep(3)
        r = dump(tag + f"-sent{i}"); print("SENT UI", texts(r), flush=True)
        if exact_nodes(r, "OK"):
            tap_step(["OK"], tag + "-sent-ok")
            return
        t = " ".join((x[0] or "") for x in texts(r)).lower()
        if "success" in t or "sent" in t:
            return
    print("send completion unclear, polling server anyway", flush=True)

def arm(apk, tag, second=False):
    global STEPS
    STEPS = []
    before_ids = seed()
    print(tag, "before submissions", len(before_ids), flush=True)
    pkg = install_discover(apk, tag, PKG)
    adb("shell", "pm", "grant", pkg,
        "android.permission.POST_NOTIFICATIONS")
    launch(pkg, tag)
    setup_collect(tag)
    open_form(tag)
    fill_fields(tag)
    finalize_and_send(tag, second=second)
    after = get(exclude=before_ids)
    print(tag, "after", after, "verified_steps", len(STEPS), STEPS,
          flush=True)
    return {"tag": tag,
            "before": {"ratings": [None] * 8},
            "after": after, "verified_steps": len(STEPS),
            "step_list": list(STEPS)}

if __name__ == "__main__":
    run_main(arm)
