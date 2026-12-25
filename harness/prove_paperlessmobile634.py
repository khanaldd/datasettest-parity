#!/usr/bin/env python3
"""paperless-mobile-634 attempt. Bug (v4.4.0): select custom-field dropdown
uses option LABEL as value (PR #635 fix: use option id); changing Status
Unpaid->Paid faults on PATCH, value not saved correctly. Fixed v4.5.0.
Seed: doc 'Harbour crane invoice', no correspondent/type, Status=Unpaid.
Task: retitle March, correspondent Harbour Cranes Ltd, type Invoice,
Status Paid, Save. Check API stored title/corr/type/custom_fields.
Class gate: if buggy PATCH faults and NOTHING saves, that is missing-save,
not wrong saved data -> NOT PROVEN regardless of verdict.py equality."""
import os, sys, time, json, uuid
sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa: F401,F403
import prove_paperlessmobile596 as _p596  # ANR patch + proven setup flow
from api import Client, wait_health

PORT, PKG = 12930, "de.astubenbord.paperless_mobile"
BASE, APP_URL = f"http://127.0.0.1:{PORT}", f"http://10.0.2.2:{PORT}"
_p596.APP_URL = APP_URL
TITLE, NEW_TITLE = "Harbour crane invoice", "Harbour crane invoice March"
_client = None
_ids = {}

def client():
    global _client
    if _client:
        return _client
    c = Client(BASE); wait_health(c, "/", want=(200, 302))
    code, tok = c.json("POST", "/api/token/", {"username": USER, "password": PASS})
    token = tok.get("token") if isinstance(tok, dict) else None
    if not token:
        raise RuntimeError(f"paperless token gate: {code} {str(tok)[:300]}")
    c.headers["Authorization"] = f"Token {token}"  # in memory, never printed
    _client = c
    return c

def _rows(c, path):
    code, data = c.json("GET", path)
    rows = data.get("results", data) if isinstance(data, dict) else data
    return rows if isinstance(rows, list) else []

def _find(c, path, name):
    for r in _rows(c, path):
        if isinstance(r, dict) and r.get("name") == name:
            return r
    return None

def _doc(c):
    for r in _rows(c, "/api/documents/?title__icontains=Harbour%20crane&page_size=50"):
        if r.get("title") in (TITLE, NEW_TITLE):
            return r
    return None

def _status_field(c):
    f = _find(c, "/api/custom_fields/?page_size=100", "Status")
    if not f:
        payload = {"name": "Status", "data_type": "select",
                   "extra_data": {"select_options": [
                       {"id": "status-paid", "label": "Paid"},
                       {"id": "status-unpaid", "label": "Unpaid"}]}}
        code, out = c.json("POST", "/api/custom_fields/", payload)
        print("create custom field", code, str(out)[:500], flush=True)
        f = _find(c, "/api/custom_fields/?page_size=100", "Status")
    if not f:
        raise RuntimeError("seed gate: Status custom field not created/found")
    opts = ((f.get("extra_data") or {}).get("select_options")) or []
    print("status field", f.get("id"), "options", opts, flush=True)
    _ids["field"] = f["id"]
    for o in opts:
        if isinstance(o, dict):
            _ids[o.get("label")] = o.get("id")
    if "Paid" not in _ids or "Unpaid" not in _ids:
        raise RuntimeError(f"seed gate: Paid/Unpaid options missing {opts}")
    return f

def seed():
    c = client()
    for path, name in [("/api/correspondents/", "Harbour Cranes Ltd"),
                       ("/api/document_types/", "Invoice")]:
        if not _find(c, path, name):
            print("create", path, c.json("POST", path, {"name": name})[0], flush=True)
    _status_field(c)
    doc = _doc(c)
    if not doc:
        boundary = uuid.uuid4().hex
        pdf = (b"%PDF-1.4\n1 0 obj<</Type/Catalog/Pages 2 0 R>>endobj\n"
               b"2 0 obj<</Type/Pages/Kids[3 0 R]/Count 1>>endobj\n"
               b"3 0 obj<</Type/Page/Parent 2 0 R/MediaBox[0 0 612 792]>>endobj\n"
               b"trailer<</Root 1 0 R>>\n%%EOF\n")
        body = (f"--{boundary}\r\nContent-Disposition: form-data; "
                f'name="document"; filename="harbour.pdf"\r\n'
                "Content-Type: application/pdf\r\n\r\n").encode() + pdf + \
               (f"\r\n--{boundary}\r\nContent-Disposition: form-data; "
                f'name="title"\r\n\r\n{TITLE}\r\n--{boundary}--\r\n').encode()
        code, txt = c.req("POST", "/api/documents/post_document/", body,
                          {"Content-Type": f"multipart/form-data; boundary={boundary}"})
        print("upload doc", code, txt[:300], flush=True)
        for _ in range(30):
            time.sleep(5); doc = _doc(c)
            if doc:
                break
    if not doc:
        raise RuntimeError("seed gate: document not consumed/found")
    _ids["doc"] = doc["id"]
    code, out = c.json("PATCH", f"/api/documents/{doc['id']}/",
                       {"title": TITLE, "correspondent": None,
                        "document_type": None,
                        "custom_fields": [{"field": _ids["field"],
                                           "value": _ids["Unpaid"]}]})
    print("reset doc", doc["id"], code, str(out)[:400], flush=True)
    if code not in (200, 201):
        raise RuntimeError(f"seed gate: reset PATCH {code} {str(out)[:400]}")
    return get()

def get():
    c = client()
    if "field" not in _ids:
        _status_field(c)
    doc = _doc(c)
    if not doc:
        return {"title": None, "correspondent": None,
                "document_type": None, "status": None}
    code, full = c.json("GET", f"/api/documents/{doc['id']}/")
    d = full if isinstance(full, dict) else doc
    def name_of(path, rid):
        if rid is None:
            return None
        for r in _rows(c, path + "?page_size=100"):
            if r.get("id") == rid:
                return r.get("name")
        return f"id:{rid}"
    raw = None
    for cf in d.get("custom_fields") or []:
        if cf.get("field") == _ids["field"]:
            raw = cf.get("value")
    if raw == _ids.get("Paid"):
        status = "Paid(id)"
    elif raw == _ids.get("Unpaid"):
        status = "Unpaid(id)"
    elif raw is None:
        status = None
    else:
        status = f"raw:{raw}"
    out = {"title": d.get("title"),
           "correspondent": name_of("/api/correspondents/", d.get("correspondent")),
           "document_type": name_of("/api/document_types/", d.get("document_type")),
           "status": status}
    print("paperless634 doc raw_custom_fields", d.get("custom_fields"),
          "normalised", out, flush=True)
    return out

def _exact(r, label):
    return [n for n in nodes(r)
            if (n.get("text") or "").strip() == label
            or (n.get("content-desc") or "").strip() == label]

def do_task(tag, second=False):
    r = dump(tag + "-home"); print("HOME", texts(r), flush=True)
    tab = [n for n in nodes(r) if (n.get("content-desc") or "").startswith("Documents")]
    if tab:
        tap_node(tab[-1])
    else:
        adb("shell", "input", "tap", "324", "2232")
    time.sleep(3); r = dump(tag + "-docs-open"); print("DOCS", texts(r), flush=True)
    if not second:
        # Pack route: tap search bar ('Search documents' View, 51718023419),
        # type title, tap result. Fall back to the list row if no search UI.
        search = _exact(r, "Search documents") or \
            [n for n in nodes(r) if "EditText" in n.get("class", "")]
        if search:
            tap_node(search[0]); time.sleep(2)
            r = dump(tag + "-search-open"); print("SEARCH OPEN", texts(r), flush=True)
            adb("shell", "input", "text", TITLE.replace(" ", "%s"))
            time.sleep(2)
            adb("shell", "input", "keyevent", "KEYCODE_ENTER")
            time.sleep(6); hide_kb()
            r = dump(tag + "-search-results")
            print("SEARCH", texts(r), flush=True)
            if not [n for n in nodes(r)
                    if TITLE in ((n.get("text") or "") + (n.get("content-desc") or ""))
                    and "EditText" not in n.get("class", "")]:
                # 51719493968: search said 'No matches found' for the exact
                # title. Fall back to Documents list row (still same task).
                print("search no result row, falling back to list", flush=True)
                back(); time.sleep(2)
                r = dump(tag + "-docs-fallback")
                tab = [n for n in nodes(r)
                       if (n.get("content-desc") or "").startswith("Documents")]
                if tab:
                    tap_node(tab[-1]); time.sleep(3)
                    r = dump(tag + "-docs-open2")
                print("DOCS FALLBACK", texts(r), flush=True)
    for i in range(3):
        hit = [n for n in nodes(r)
               if TITLE in ((n.get("text") or "") + (n.get("content-desc") or ""))
               and "EditText" not in n.get("class", "")]
        if hit:
            tap_node(hit[0]); break
        swipe("up", tag + f"-docs-scroll{i}"); time.sleep(2); r = dump(tag + f"-docs{i}")
    else:
        raise RuntimeError(f"doc row not found ui={texts(r)}")
    time.sleep(3); r = dump(tag + "-doc-open"); print("DOC OPEN", texts(r), flush=True)
    tap_any(["edit"], ["Edit"], tag + "-edit"); time.sleep(2)
    r = dump(tag + "-form"); print("FORM", texts(r), flush=True)
    set_field(["title"], ["Title"], NEW_TITLE, tag + "-title")
    hide_kb()
    if try_tap([], ["Correspondent"], tag + "-corr-open"):
        time.sleep(2); r = dump(tag + "-corr-list"); print("CORR LIST", texts(r), flush=True)
        try_tap([], ["Harbour Cranes Ltd"], tag + "-corr-pick"); time.sleep(1.5)
    if try_tap([], ["Document type", "Type"], tag + "-type-open"):
        time.sleep(2); r = dump(tag + "-type-list"); print("TYPE LIST", texts(r), flush=True)
        try_tap([], ["Invoice"], tag + "-type-pick"); time.sleep(1.5)
    # Status select custom field: scroll until visible, tap it, pick Paid.
    # 51718023419: keyboard stayed up, swipes typed ' GT' into the title
    # and the form never scrolled. Hide kb before every swipe.
    hide_kb(); time.sleep(1)
    picked = False
    for i in range(6):
        r = dump(tag + f"-status-seek{i}"); print("STATUS SEEK", texts(r), flush=True)
        hit = [n for n in nodes(r)
               if (n.get("content-desc") or "").startswith("Status")
               or (n.get("text") or "").strip() in ("Status", "Unpaid")
               or (n.get("content-desc") or "").strip() == "Unpaid"]
        if hit:
            tap_node(hit[0]); time.sleep(2)
            r = dump(tag + "-status-list"); print("STATUS LIST", texts(r), flush=True)
            paid = _exact(r, "Paid")
            if paid:
                tap_node(paid[0]); picked = True; time.sleep(1.5)
                break
            print("Paid option not in list, backing", flush=True)
            back(); time.sleep(1.5)
        hide_kb()
        adb("shell", "input", "swipe", "540", "1700", "540", "600", "300")
        time.sleep(1.5); dump(tag + f"-form-scroll{i}")
    print("status picked", picked, flush=True)
    if not picked:
        raise RuntimeError("Status Paid option never picked")
    r = dump(tag + "-before-save"); print("BEFORE SAVE", texts(r), flush=True)
    tap_any(["save", "done"], ["Save changes", "Save", "Done"], tag + "-save")
    time.sleep(5)
    r = dump(tag + "-after-save"); print("AFTER SAVE", texts(r), flush=True)
    time.sleep(3)
    r = dump(tag + "-after-save2"); print("AFTER SAVE2", texts(r), flush=True)

def arm(apk, tag, second=False):
    before = seed(); print(tag, "before", before, flush=True)
    pkg = install_discover(apk, tag, PKG); launch(pkg, tag)
    _p596.paperless_setup(tag); time.sleep(5); dump(tag + "-ready")
    do_task(tag, second=second); time.sleep(4)
    after = get(); print(tag, "after", after, flush=True)
    return {"tag": tag, "before": before, "after": after}

if __name__ == "__main__":
    run_main(arm)
