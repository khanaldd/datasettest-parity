#!/usr/bin/env python3
"""kashcal-340 prove (LOCAL PREP ONLY, not run, NOT PROVEN). Tier A, 14 actions.
Bug: email-shaped login -> ORGANIZER written as principal path, invitations
never emailed. Right: ORGANIZER:mailto:organizer@example.com.
Seed: NC admin creates user organizer@example.com (+email set), enable
calendar app attempts, MKCALENDAR parity340, delete prior same-title events.
Check: CalDAV REPORT/PROPFIND+GET .ics, parse ORGANIZER (normalized)."""
import os, sys, time, re, base64, urllib.parse, datetime
sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa: F401,F403
from api import Client, wait_health
from teamB_common import kashcal_setup

PORT, PKG = 12307, "org.onekash.kashcal"
BASE, APP_URL = f"http://127.0.0.1:{PORT}", f"http://10.0.2.2:{PORT}"
ORG, TITLE = "organizer@example.com", "Parity KashCal 340"
ATTENDEE = "attendee@example.com"
_admin = None

def admin():
    global _admin
    if _admin:
        return _admin
    c = Client(BASE)
    wait_health(c, "/status.php", want=(200,))
    c.headers["Authorization"] = "Basic " + base64.b64encode(
        f"{USER}:{PASS}".encode()).decode()
    c.headers["OCS-APIRequest"] = "true"
    _admin = c
    return c

def user_client():
    c = Client(BASE)
    c.headers["Authorization"] = "Basic " + base64.b64encode(
        f"{ORG}:{PASS}".encode()).decode()
    return c

def seed(web=False):
    c = admin()
    # CONT8A re-attempt: create email-shaped-login user WITHOUT setting
    # account email. With email set, NC calendar-user-address-set is
    # [mailto, principal-path] and buggy KashCal picks mailto first
    # (full run 51458839321 buggy right 0/3). Reporter shape was
    # principal-path ORGANIZER, i.e. address-set without mailto first.
    # Website arm only: NC Calendar hides attendees when no email is
    # configured (51745932903 full editor had no attendee input), so
    # web seed sets the account email; app arms keep it unset. In full
    # mode the website arm runs after the app arms on the same server.
    c.json("POST", "/ocs/v1.php/cloud/users?format=json",
           {"userid": ORG, "password": PASS}, form=True)
    if web:
        print("web seed set email", c.json(
            "PUT",
            f"/ocs/v1.php/cloud/users/{urllib.parse.quote(ORG)}?format=json",
            {"key": "email", "value": ORG}, form=True)[0], flush=True)
    # calendar app enable attempts (web arm needs it; CalDAV may work without)
    for path in ["/ocs/v2.php/apps/appstore/api/v1/apps/calendar?format=json",
                 "/ocs/v1.php/cloud/apps/calendar?format=json"]:
        print("enable calendar", c.json("POST", path, {}, form=True)[0], flush=True)
    u = user_client()
    code, txt = u.req("PROPFIND",
                      f"/remote.php/dav/principals/users/{urllib.parse.quote(ORG)}/",
                      headers={"Depth": "0", "Content-Type": "application/xml"},
                      body=b'<?xml version="1.0"?><d:propfind xmlns:d="DAV:" '
                           b'xmlns:c="urn:ietf:params:xml:ns:caldav"><d:prop>'
                           b"<c:calendar-user-address-set/></d:prop>"
                           b"</d:propfind>")
    print("address-set", code, txt[:1000], flush=True)
    cal = f"/remote.php/dav/calendars/{urllib.parse.quote(ORG)}/parity340/"
    print("mkcalendar", u.req("MKCALENDAR", cal,
          b'<?xml version="1.0"?><c:mkcalendar xmlns:d="DAV:" '
          b'xmlns:c="urn:ietf:params:xml:ns:caldav"><d:set><d:prop>'
          b"<d:displayname>Parity340</d:displayname></d:prop></d:set>"
          b"</c:mkcalendar>", {"Content-Type": "application/xml"})[0], flush=True)
    # delete prior events with title
    for href in event_hrefs(u):
        code, txt = u.req("GET", href)
        if TITLE in txt:
            print("delete prior", href, u.req("DELETE", href)[0], flush=True)
    return get()

def event_hrefs(u):
    cal = f"/remote.php/dav/calendars/{urllib.parse.quote(ORG)}/"
    code, txt = u.req("PROPFIND", cal, headers={"Depth": "1",
                      "Content-Type": "application/xml"},
                      body=b'<?xml version="1.0"?><d:propfind xmlns:d="DAV:">'
                           b"<d:prop><d:displayname/></d:prop></d:propfind>")
    hrefs = re.findall(r"<d:href>([^<]+\.ics)</d:href>", txt)
    # also probe parity340 + personal calendars directly
    for name in ["parity340", "personal"]:
        code, txt = u.req("PROPFIND", cal + name + "/",
                          headers={"Depth": "1", "Content-Type": "application/xml"},
                          body=b'<?xml version="1.0"?><d:propfind xmlns:d="DAV:">'
                               b"<d:prop><d:getetag/></d:prop></d:propfind>")
        hrefs += re.findall(r"<d:href>([^<]+\.ics)</d:href>", txt)
    print("event hrefs", hrefs, flush=True)
    return sorted(set(hrefs))

def get():
    u = user_client()
    for href in event_hrefs(u):
        code, txt = u.req("GET", href)
        txt = re.sub(r"\r?\n[ \t]", "", txt)  # unfold ICS lines (CONT8A)
        sm = re.search(r"^SUMMARY[^:]*:(.+)$", txt, re.M)
        print("ics summary raw", sm.group(1).strip() if sm else None,
              "href", href, flush=True)
        if "ATTENDEE" not in txt and TITLE not in txt:
            continue
        m = re.search(r"^ORGANIZER[^:]*:(.+)$", txt, re.M)
        org = m.group(1).strip() if m else None
        print("ics organizer raw", org, flush=True)
        if org and "principals/" in org:
            org = "mailto:/remote.php/dav/principals/users/organizer@example.com/"
        return {"organizer": org}
    return {"organizer": None}

def pick_time(tag, label, typed):
    tap_any([], [label], tag + "-open"); time.sleep(2)
    r = dump(tag + "-picker"); print("PICKER", label, texts(r), flush=True)
    try:
        set_field(["time"], ["Time"], typed, tag + "-typed")
    except Exception as e:
        print("time field miss", e, flush=True)
        for lab in typed.split(":")[0], typed.split(":")[1][:2]:
            try_tap([], [lab], tag + "-part")
    dump(tag + "-before-picker-done")
    tap_any([], ["Done", "OK", "Set"], tag + "-done")
    time.sleep(1.5); dump(tag + "-picked")

def do_task(tag, second=False):
    tap_any(["fab", "add", "create"], ["New event", "Add event", "Create", "+"],
            tag + "-new-event")
    time.sleep(2); dump(tag + "-form")
    set_field(["title", "name"], ["Title", "Event title", "Name"], TITLE, tag + "-title")
    try: set_field(["location"], ["Location"], "Parity Room", tag + "-location")
    except Exception as e: print("location miss", e, flush=True)
    try: set_field(["note", "description"], ["Notes", "Note", "Description"],
                   "parity note 340", tag + "-note")
    except Exception as e: print("note miss", e, flush=True)
    hide_kb(); swipe("up", tag + "-cal-scroll"); time.sleep(1.5)
    dump(tag + "-cal-scroll-open")
    # calendar selector -> Parity340 if present
    if try_tap([], ["Local", "Calendar"], tag + "-calendar-open"):
        time.sleep(1.5); dump(tag + "-calendars")
        try_tap([], ["Parity340", "parity340"], tag + "-calendar-pick")
        time.sleep(1.5); dump(tag + "-calendar-picked")
    # Default start/end rows are datetime text (51310803381); keep defaults.
    hide_kb(); swipe("up", tag + "-form-scroll"); time.sleep(2)
    dump(tag + "-form-scrolled")
    # attendees
    tap_any([], ["Attendees", "Add attendees", "Invite"], tag + "-attendees")
    time.sleep(2); dump(tag + "-attendee-form")
    set_field(["attendee", "email", "search"], ["Attendee", "Email", "Search"],
              ATTENDEE, tag + "-attendee-email")
    time.sleep(2); dump(tag + "-attendee-suggest")
    if not try_tap([], [f'Add "{ATTENDEE}"', "Add"], tag + "-attendee-add"):
        # Fixed build auto-returns to the event form after attendee
        # entry (51752505481 fixed arms): pressing Enter there opens
        # the date picker and the event never saves. Only Enter/back
        # when still on the attendee screen.
        r = dump(tag + "-attendee-entered")
        if "New Event" not in " ".join((x[0] or "") for x in texts(r)):
            adb("shell", "input", "keyevent", "KEYCODE_ENTER")
            time.sleep(1.5); dump(tag + "-attendee-entered2")
            hide_kb(); back(); time.sleep(2)
    else:
        hide_kb(); back(); time.sleep(2)
    dump(tag + "-attendee-back")
    try:  # note field may have overwritten title (51310803381)
        swipe("down", tag + "-form-top"); time.sleep(1.5)
        set_field(["title", "name"], ["Title", "Event title", "Name"], TITLE,
                  tag + "-title2"); hide_kb()
    except Exception as e:
        print("title re-set miss", e, flush=True)
    dump(tag + "-before-save")
    tap_any(["save", "done"], ["Save", "Done", "Create"], tag + "-save")
    time.sleep(5); dump(tag + "-after-save")
    # sync trigger if present
    try_tap([], ["Sync", "Refresh"], tag + "-sync"); time.sleep(4)
    dump(tag + "-synced")

def setup_account(tag):
    """KashCal account route (round5 kashcal-340 51284051063: first
    run shows an 'Apple Calendar? Connect / Not Now' sheet, then the
    calendar home with NO server/user/pass fields; generic setup
    missed every field and died tapping submit). Dismiss the sheet,
    then walk Open drawer / More menu -> Settings/Accounts ->
    Add account/CalDAV/Nextcloud, dumping every screen, until an
    EditText form appears; only then hand to setup_server_login.
    Exact labels only, each label tried once per screen signature
    so the walk cannot loop on a title."""
    r = dump(tag + "-kash-home")
    r = dismiss_dialogs(r, tag)
    print("KASHCAL HOME", texts(r), flush=True)
    if exact_nodes(r, "Not Now"):
        try_tap([], ["Not Now"], tag + "-not-now"); time.sleep(2)
    tried = {}
    for step in range(8):
        r = dump(f"{tag}-kash-route{step}")
        r = dismiss_dialogs(r, tag)
        print("KASHCAL ROUTE", step, texts(r), flush=True)
        edits = [n for n in nodes(r) if "EditText" in n.get("class", "")]
        t = " ".join((x[0] or "") for x in texts(r)).lower()
        if edits and any(k in t for k in ("server", "caldav", "url",
                                          "username", "password",
                                          "account", "nextcloud")):
            print("kashcal: account form reached at step", step, flush=True)
            break
        sig = tuple(texts(r))
        done = tried.setdefault(sig, set())
        acted = False
        for lab in ("Add account", "Add CalDAV account", "CalDAV",
                    "Nextcloud", "Accounts", "Account", "Sync",
                    "Settings", "Connect account", "Connect"):
            if lab in done:
                continue
            if exact_nodes(r, lab):
                done.add(lab)
                print("kashcal: route tap", lab, flush=True)
                try_tap([], [lab], tag + "-kash-" + lab.lower().replace(" ", "-"))
                time.sleep(2.5); acted = True; break
        if acted:
            continue
        for desc in ("Open drawer", "More menu", "More options",
                     "Settings"):
            if desc in done:
                continue
            hit = [n for n in nodes(r)
                   if (n.get("content-desc") or "") == desc]
            if hit:
                done.add(desc)
                print("kashcal: route tap desc", desc, flush=True)
                tap_node(hit[0]); time.sleep(2.5); acted = True; break
        if not acted:
            raise RuntimeError(
                f"kashcal gate: no route to account form at step {step} "
                f"ui={texts(r)}")
    else:
        raise RuntimeError("kashcal gate: account form never appeared")
    setup_server_login(tag, APP_URL, user=ORG)

def arm(apk, tag, second=False):
    before = seed(); print(tag, "before", before, flush=True)
    pkg = install_discover(apk, tag, PKG)
    launch(pkg, tag)
    kashcal_setup(tag, APP_URL, user=ORG)
    time.sleep(4); dump(tag + "-synced-setup")
    do_task(tag, second=second); time.sleep(4)
    after = get()
    for i in range(12):  # CONT8A explore 51747521936: local save, no sync yet
        if after.get("organizer"):
            break
        print(tag, "sync poll", i, after, flush=True)
        try_tap([], ["Sync", "Refresh"], tag + "-syncpoll")
        time.sleep(10); after = get()
    print(tag, "after", after, flush=True)
    return {"tag": tag, "before": before, "after": after}

if __name__ == "__main__":
    run_main(arm)
