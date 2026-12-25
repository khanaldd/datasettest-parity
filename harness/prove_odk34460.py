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

def scroll_find(tag, substr, tries=8):
    for i in range(tries):
        r = dump(f"{tag}-scroll{i}")
        if find(r, substr=substr):
            return r
        adb("shell", "input", "swipe", "540", "1800", "540", "700", "300")
        time.sleep(1.2)
        step("scroll")
    raise RuntimeError(f"scroll_find {substr} ui={texts(r)}")

def tap_choice_below(tag, label, choice):
    """Tap choice radio below a specific question label (field-list:
    many identical 'Good' labels on one screen)."""
    r = scroll_find(tag, label)
    labs = [n for n in nodes(r) if label.lower() in
            (n.get("text") or "").lower()]
    ly = center(labs[0])[1]
    cands = [n for n in nodes(r)
             if (n.get("text") or "").strip() == choice
             and center(n)[1] > ly]
    if not cands:
        # choice may be just below fold
        adb("shell", "input", "swipe", "540", "1800", "540", "900", "300")
        time.sleep(1.2); step("scroll")
        return tap_choice_below(tag + "b", label, choice)
    cands.sort(key=lambda n: center(n)[1])
    print("CHOICE", label, choice, "checked-before",
          cands[0].get("checked"),
          [(n.get("text"), n.get("checked")) for n in nodes(r)
           if (n.get("text") or "").strip() in ("No information", "Good")],
          flush=True)
    tap_node(cands[0]); step(f"tap {choice} for {label}")
    time.sleep(1)

def fill_fields(tag):
    # group1 field-list screen
    for label, kind, value in FIELDS[:6]:
        if kind == "select":
            tap_choice_below(f"{tag}-{label}", label, value)
        else:
            r = scroll_find(f"{tag}-{label}", label)
            print("FIELD UI", label, texts(r), flush=True)
            labs = [n for n in nodes(r) if label.lower() in
                    (n.get("text") or "").lower()]
            ly = center(labs[0])[1]
            edits = [n for n in nodes(r)
                     if "EditText" in n.get("class", "")
                     and center(n)[1] > ly - 50]
            if not edits:
                raise RuntimeError(f"no EditText below {label} ui={texts(r)}")
            edits.sort(key=lambda n: center(n)[1])
            tap_node(edits[0]); step(f"tap {label} field")
            time.sleep(0.8)
            clear_field(); type_value(value)
            step(f"type {label}={value}")
            hide_kb()
    swipe_next(tag + "-to-group2")
    for label, kind, value in FIELDS[6:]:
        tap_choice_below(f"{tag}-{label}", label, value)
    swipe_next(tag + "-to-end")

def finalize_and_send(tag, second=False):
    r = dump(tag + "-end"); print("END UI", texts(r), flush=True)
    def set_finalized(want, name):
        rr = dump(name + "-probe")
        box = [n for n in nodes(rr)
               if "mark_finished" in (n.get("resource-id") or "")]
        print("FINALIZED CHECKED", box[0].get("checked") if box else None,
              "want", want, flush=True)
        if box and (box[0].get("checked") == "true") != want:
            tap_step(["Mark form as finalized"], name)
    if second:
        # alt route: save as draft, reopen, Go To End, finalize, send
        set_finalized(False, tag + "-unfinalize")
        tap_step(["Save Form and Exit"], tag + "-save-draft")
        time.sleep(3)
        tap_step(["Edit Saved Form"], tag + "-edit-saved")
        time.sleep(2)
        r = dump(tag + "-saved-list"); print("SAVED LIST", texts(r), flush=True)
        tap_step([FORM_TITLE], tag + "-reopen")
        time.sleep(3)
        r = dump(tag + "-reopened")
        print("REOPENED UI", texts(r), flush=True)
        if exact_nodes(r, "Go To End"):
            tap_step(["Go To End"], tag + "-goto-end",
                     rids=["jumpEndButton"])
            time.sleep(2)
        else:
            for i in range(2):
                swipe_next(f"{tag}-reopen-next{i}")
        r = dump(tag + "-end2"); print("END2 UI", texts(r), flush=True)
        set_finalized(True, tag + "-finalize")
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
    if os.environ.get("MODE") == "explore-second":
        import json as _json
        res = [arm(os.environ["BUGGY_APK"], "explore-second", second=True)]
        _json.dump(res, open(os.path.join(EVID, "app-results.json"), "w"),
                   indent=2)
        print(_json.dumps(res, indent=2))
    else:
        run_main(arm)
