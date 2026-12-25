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

_XLSX_B64 = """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
bWxQSwUGAAAAAAsACwDKAgAALBgAAAAA"""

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
