#!/usr/bin/env python3
"""tasks-1672 seed/check (oracle kill-check phase, NOT PROVEN).

Bug: Tasks.org tag rename does not update existing task VTODO
CATEGORIES on server. Fix commit 22a8f3a (2026-06-12), first-fixed
stable 15.7.3, last-buggy stable 15.7.2 (compare-verified).
Gate FIRST: NC Tasks web global tag rename reportedly absent.
App arm must not run until website oracle produces right data;
no API-oracle substitute. Seed = one existing task with old tag,
as the website journey would have before the rename step.
Made-up account only."""
import os, sys, re
sys.path.insert(0, os.path.dirname(__file__))
from common import USER, PASS  # noqa: F401
from nc_common import nc_client, enable_app, dav, hrefs, occ

PORT = 12712
BASE = f"http://127.0.0.1:{PORT}"
COLL = "parity1672"
OLD_TAG, NEW_TAG = "Test tag", "Test tag 2"
T1, T2 = "Test task", "Another task"

def cal_path():
    return f"/remote.php/dav/calendars/{USER}/{COLL}/"

def seed():
    c = nc_client(PORT)
    print("enable tasks app", enable_app(c, "tasks"), flush=True)
    occ(PORT, "app:list")
    body = (b'<?xml version="1.0"?><c:mkcalendar xmlns:d="DAV:" '
            b'xmlns:c="urn:ietf:params:xml:ns:caldav"><d:set><d:prop>'
            b"<d:displayname>" + COLL.encode() + b"</d:displayname>"
            b"<c:supported-calendar-component-set>"
            b'<c:comp name="VTODO"/></c:supported-calendar-component-set>'
            b"</d:prop></d:set></c:mkcalendar>")
    print("mkcalendar", dav(c, "MKCALENDAR", cal_path(), body)[0],
          flush=True)
    code, txt = dav(c, "PROPFIND", cal_path(), depth=1,
                    body=b'<?xml version="1.0"?><d:propfind xmlns:d="DAV:">'
                         b"<d:prop><d:getetag/></d:prop></d:propfind>")
    for h in hrefs(txt):
        if h.endswith(".ics"):
            print("delete prior", h, c.req("DELETE", h)[0], flush=True)
    ics = ("BEGIN:VCALENDAR\r\nVERSION:2.0\r\n"
           "PRODID:-//parity//tasks1672//EN\r\nBEGIN:VTODO\r\n"
           "UID:parity1672-test-task\r\n"
           "DTSTAMP:20261107T152200Z\r\nCREATED:20261107T152158Z\r\n"
           f"SUMMARY:{T1}\r\nDESCRIPTION:First task description\r\n"
           f"CATEGORIES:{OLD_TAG}\r\nPRIORITY:5\r\n"
           "STATUS:NEEDS-ACTION\r\nEND:VTODO\r\nEND:VCALENDAR\r\n")
    code, txt = c.req("PUT", cal_path() + "parity1672-test-task.ics",
                      ics.encode(), {"Content-Type": "text/calendar"})
    print("seed put", code, str(txt)[:200], flush=True)
    return get()

def get():
    c = nc_client(PORT)
    cats = {}
    code, txt = dav(c, "PROPFIND", cal_path(), depth=1,
                    body=b'<?xml version="1.0"?><d:propfind xmlns:d="DAV:">'
                         b"<d:prop><d:getetag/></d:prop></d:propfind>")
    for h in hrefs(txt):
        if h.endswith(".ics"):
            code2, ics = c.req("GET", h)
            m = re.search(r"^SUMMARY[^:]*:(.+)$", ics, re.M)
            k = re.search(r"^CATEGORIES[^:]*:(.+)$", ics, re.M)
            if m:
                cats[m.group(1).strip()] = \
                    k.group(1).strip() if k else None
    print("raw categories", cats, flush=True)
    return {"test_task_categories": cats.get(T1),
            "another_task_categories": cats.get(T2)}

if __name__ == "__main__":
    raise RuntimeError(
        "tasks-1672 oracle gate: app arm blocked until NC Tasks web "
        "global tag rename is shown to produce right data in CI "
        "(website mode first; no API-oracle substitute)")
