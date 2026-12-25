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

def xlsx_bytes():
    calc = "if(once(${beneficiaries}=0),'no_info',null)"
    survey = [["type", "name", "label", "required", "calculation", "trigger"],
              ["begin_group", "group1", "General information", "", "", ""],
              ["select_one visit_choices", "visit", "Visit type", "yes", "", ""],
              ["select_one site_choices", "site", "Distribution site type", "yes", "", ""],
              ["integer", "staff", "Staff present", "yes", "", ""],
              ["integer", "beneficiaries", "Beneficiaries observed", "yes", "", ""],
              ["select_one waiting_choices", "waiting", "Waiting duration", "yes", "", ""],
              ["select_one complaint_choices", "complaint", "Complaint mechanism available", "yes", "", ""],
              ["end_group", "", "", "", "", ""],
              ["begin_group", "group2", "Ratings", "", "", ""]]
    for i, r in enumerate(RATINGS, 1):
        survey.append(["select_one rating_choices", r,
                       f"Rating {i} {r.replace('_', ' ')}", "yes", calc,
                       "${beneficiaries}"])
    survey.append(["end_group", "", "", "", "", ""])
    choices = [["list_name", "name", "label"],
               ["visit_choices", "monitoring", "Monitoring"],
               ["site_choices", "distribution_point", "Distribution point"],
               ["waiting_choices", "under_30", "Under 30 minutes"],
               ["complaint_choices", "yes", "Yes"],
               ["rating_choices", "no_info", "No information"],
               ["rating_choices", "good", "Good"]]
    settings = [["form_title", "form_id", "version"],
                [FORM_TITLE, FORM_ID, "1"]]
    sheets = [("survey", survey), ("choices", choices), ("settings", settings)]
    wb = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
          '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
          'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><sheets>'
          + "".join(f'<sheet name="{n}" sheetId="{i+1}" r:id="rId{i+1}"/>'
                    for i, (n, _) in enumerate(sheets)) + "</sheets></workbook>")
    rels = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            + "".join(f'<Relationship Id="rId{i+1}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet{i+1}.xml"/>'
                      for i in range(len(sheets))) + "</Relationships>")
    ct = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
          '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
          '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
          '<Default Extension="xml" ContentType="application/xml"/>'
          '<Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>'
          + "".join(f'<Override PartName="/xl/worksheets/sheet{i+1}.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>'
                    for i in range(len(sheets))) + "</Types>")
    root_rels = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                 '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                 '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/></Relationships>')
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", ct)
        z.writestr("_rels/.rels", root_rels)
        z.writestr("xl/workbook.xml", wb)
        z.writestr("xl/_rels/workbook.xml.rels", rels)
        for i, (_, rows) in enumerate(sheets):
            z.writestr(f"xl/worksheets/sheet{i+1}.xml", _sheet(rows))
    return buf.getvalue()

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

def docker_exec_service(*args):
    r = subprocess.run(["docker", "ps", "-q", "--filter",
                        "label=com.docker.compose.service=service"],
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
        for _ in range(60):
            code, form = c.json("GET", f"/v1/projects/{pid}/forms/{FORM_ID}")
            enketo_id = form.get("enketoId") if isinstance(form, dict) else None
            print("form enketoId", enketo_id, flush=True)
            if enketo_id:
                break
            time.sleep(10)
        if not enketo_id:
            raise RuntimeError("enketoId never appeared (worker/enketo logs)")
        code, roles = c.json("GET", "/v1/roles")
        print("roles", code, roles, flush=True)
        role_by = {r.get("system"): r.get("id") for r in roles} \
            if isinstance(roles, list) else {}
        code, app_user = quiet_json(c, "POST", f"/v1/projects/{pid}/app-users",
                                {"displayName": "parity-collect"})
        print("app-user", code, {k: v for k, v in app_user.items()
                                 if k != "token"}, flush=True)
        token = app_user["token"]
        for sysname in ("app-user", "form-filler", "data-collector"):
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
                                    if k != "token"}, flush=True)
        for sysname in ("public-link", "form-filler", "data-collector"):
            if role_by.get(sysname):
                code, d = c.json(
                    "POST",
                    f"/v1/projects/{pid}/forms/{FORM_ID}/assignments/"
                    f"{role_by[sysname]}/{link['id']}")
                print("public-link assignment", sysname, code,
                      str(d)[:200], flush=True)
                break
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
    if exact_nodes(r, "Configure manually"):
        tap_step(["Configure manually"], tag + "-manual")
        time.sleep(2)
    r = dump(tag + "-manual"); print("MANUAL UI", texts(r), flush=True)
    r = dismiss_dialogs(r, tag)
    edits = [n for n in nodes(r) if "EditText" in n.get("class", "")]
    if not edits:
        raise RuntimeError(f"manual config: no URL field ui={texts(r)}")
    set_field_by_label("URL", url, tag + "-url")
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
    r = dump(tag + "-blank-list"); print("BLANK LIST", texts(r), flush=True)
    if not find(r, substr=FORM_TITLE):
        # download route: back, Get Blank Form, select, Get Selected
        back(); step("back")
        tap_step(["Get Blank Form"], tag + "-get")
        time.sleep(3)
        r = dump(tag + "-get-list"); print("GET LIST", texts(r), flush=True)
        tap_step([FORM_TITLE], tag + "-get-select")
        tap_step(["Get Selected", "Get selected"], tag + "-get-selected")
        for i in range(15):
            time.sleep(3)
            r = dump(tag + f"-dl{i}"); print("DL UI", texts(r), flush=True)
            if exact_nodes(r, "OK"):
                tap_step(["OK"], tag + "-dl-ok")
                break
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
