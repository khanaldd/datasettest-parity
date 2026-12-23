#!/usr/bin/env python3
"""vicu-98 prove (LOCAL PREP ONLY, not run, NOT PROVEN). Tier A, 13 actions.
Bug: typing time by hand ('Tomorrow, <Mon D>, 1:05 p.m.') clears due time;
saved due_date date-only/midnight. Fixed 2.8.0 + web save tomorrow 13:05.
Anti-workaround: do NOT re-pick time in picker after typing. Locale en-US/TZ
recorded at launch. Package discovered by pm diff (pack: UNKNOWN)."""
import os, sys, time, datetime
sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa: F401,F403
from vicu_common import seed as vseed, get_task, due_parts

PORT, TITLE = 12301, "Parity Vicu 98"
APP_URL = f"http://10.0.2.2:{PORT}"
_client = None

def seed():
    global _client
    _client, _ = vseed(PORT, TITLE)
    # delete mangled-title leftovers from prior arms (parser live-edit)
    code, d = _client.json("GET", "/api/v1/tasks")
    for r in d if isinstance(d, list) else []:
        if str(r.get("title") or "").startswith("Parity Vicu"):
            print("delete leftover", r.get("title"), _client.json("DELETE", f"/api/v1/tasks/{r['id']}")[0], flush=True)
    return get()

def get():
    code, d = _client.json("GET", "/api/v1/tasks")
    rows = d if isinstance(d, list) else []
    cand = [r for r in rows if str(r.get("title") or "").startswith("Parity Vicu")]
    print("vicu98 cand", [(r.get("title"), r.get("due_date")) for r in cand], flush=True)
    if not cand:
        return {"title": TITLE, "due_offset_days": None, "due_time": None}
    offset, hhmm = due_parts(cand[-1])
    if hhmm == "23:59": hhmm = None  # date-only stored end-of-day
    return {"title": TITLE, "due_offset_days": offset, "due_time": hhmm}


def vicu_setup(tag):
    """51299125060: generic submit tapped the 'Sign In' TITLE (y952), not
    the button (y1550). Drive the known flow, tap lowest exact Sign In."""
    r = dump(tag + "-setup0"); print("VICU SETUP UI", texts(r), flush=True)
    r = dismiss_dialogs(r, tag)
    set_field(["server", "url"], ["Server URL", "Server"], APP_URL, tag + "-server")
    hide_kb(); tap_any([], ["Continue"], tag + "-continue"); time.sleep(3)
    r = dump(tag + "-auth-choice"); print("VICU AUTH UI", texts(r), flush=True)
    if exact_nodes(r, "Sign in with password"):
        tap_any([], ["Sign in with password"], tag + "-pw-choice"); time.sleep(2)
    set_field(["username", "user"], ["Username"], USER, tag + "-user")
    set_field(["password"], ["Password"], PASS, tag + "-pass")
    hide_kb(); time.sleep(1)
    r = dump(tag + "-setup-filled"); print("VICU FILLED UI", texts(r), flush=True)
    cands = exact_nodes(r, "Sign In") or exact_nodes(r, "Sign in")
    if not cands:
        raise RuntimeError(f"vicu setup: no Sign In button ui={texts(r)}")
    cands.sort(key=lambda n: center(n)[1])
    print("vicu submit tap lowest Sign In", cands[-1].get("bounds"), flush=True)
    tap_node(cands[-1]); time.sleep(6)
    r = dump(tag + "-after-setup"); print("VICU AFTER SETUP", texts(r), flush=True)
    r = dismiss_dialogs(r, tag)
    if exact_nodes(r, "Sign In") and find(r, substr="Username"):
        raise RuntimeError(f"vicu setup gate: still on sign-in ui={texts(r)}")
    # 51301020129: first login lands on Select Inbox Project.
    if find(r, substr="Select Inbox Project"):
        tap_any([], ["Parity Project"], tag + "-inbox-project"); time.sleep(1.5)
        tap_any([], ["Complete Setup"], tag + "-complete-setup"); time.sleep(4)
        r = dump(tag + "-after-inbox"); print("VICU AFTER INBOX", texts(r), flush=True)

def do_task(tag, second=False):
    # open project, new task, title
    r = dump(tag + "-home"); print("VICU HOME", texts(r), flush=True)
    if exact_nodes(r, "Not now"):
        try_tap([], ["Not now"], tag + "-not-now"); time.sleep(2)
        r = dump(tag + "-home2"); print("VICU HOME2", texts(r), flush=True)
    # Parity Project was chosen as Inbox at setup; menu lists Inbox.
    if not exact_nodes(r, "Parity Project") and not exact_nodes(r, "Inbox is empty"):
        try_tap([], ["Open menu"], tag + "-open-menu"); time.sleep(2)
        r = dump(tag + "-menu"); print("VICU MENU", texts(r), flush=True)
        if exact_nodes(r, "Parity Project"):
            tap_any([], ["Parity Project"], tag + "-project")
        elif exact_nodes(r, "Inbox"):
            tap_any([], ["Inbox"], tag + "-project")
        time.sleep(2); dump(tag + "-project-open")
    tap_any(["fab", "add", "create"], ["New task", "Add task", "Create task", "+"], tag + "-new-task")
    time.sleep(2); dump(tag + "-task-form")
    tomorrow = datetime.date.today() + datetime.timedelta(days=1)
    typed = tomorrow.strftime("Tomorrow, %b %-d, 1:05 p.m.")
    # Exact reported route: title only, picker tomorrow + custom time,
    # reopen date/time text, hand-type it, Done, Save. Quick-add route
    # gave wrong on BOTH buggy and fixed (51358326091).
    r = dump(tag + "-title-probe")
    edits = [n for n in nodes(r) if n.get("class") == "android.widget.EditText"]
    if edits: tap_node(edits[0]); time.sleep(1)
    # 51435865846: word-at-a-time input text mangled title to
    # 'Paity Vicu 98 r' (Compose drops/reorders fast input). Type
    # char-by-char slowly and verify the field before proceeding.
    for attempt in range(3):
        clear_field()
        for ch in TITLE:
            adb("shell", "input", "text", "%s" if ch == " " else ch)
            time.sleep(0.25)
        time.sleep(1); r = dump(tag + "-title-typed")
        print("VICU98 TITLE UI", texts(r), flush=True)
        if exact_nodes(r, TITLE):
            break
        print(f"vicu98 title mismatch attempt {attempt}, retrying slower", flush=True)
        time.sleep(1)
    else:
        raise RuntimeError(f"vicu98 title never typed cleanly ui={texts(r)}")
    hide_kb(); time.sleep(1)
    tap_any([], ["When"], tag + "-when-open"); time.sleep(2)
    r = dump(tag + "-when-sheet"); print("WHEN SHEET", texts(r), flush=True)
    try_tap([], ["Tomorrow"], tag + "-tomorrow"); time.sleep(1.5)
    r = dump(tag + "-tomorrow-picked"); print("TOMORROW PICKED", texts(r), flush=True)
    if try_tap([], ["Other time…", "Other time", "Custom"], tag + "-custom-time"):
        time.sleep(2); r = dump(tag + "-time-picker"); print("TIME PICKER", texts(r), flush=True)
        # clock dial: desc taps 1 o'clock, then 0 minutes, PM (spec 1:00 PM)
        try_tap([], ["1 o'clock"], tag + "-hour1"); time.sleep(1.5)
        r = dump(tag + "-minute-picker"); print("MINUTE PICKER", texts(r), flush=True)
        try_tap([], ["0 minutes"], tag + "-min0"); time.sleep(1)
        try_tap([], ["PM"], tag + "-pm"); time.sleep(0.8)
        dump(tag + "-time-set")
        try_tap([], ["OK", "Done", "Set", "Confirm"], tag + "-time-ok"); time.sleep(2)
    r = dump(tag + "-due-chip"); print("DUE CHIP", texts(r), flush=True)
    # Save, reopen: existing-task due picker dialog has the hand-typed
    # Date and time field (new-task detail does not, 51383836033).
    try_tap([], ["Show all details"], tag + "-show-details"); time.sleep(2)
    dump(tag + "-detail")
    try_tap([], ["Add"], tag + "-add-first"); time.sleep(4)
    r = dump(tag + "-reopen-probe"); print("REOPEN PROBE", texts(r), flush=True)
    def _rows(rr):
        return [n for n in nodes(rr)
                if "Vicu 98" in (n.get("text") or "")
                and "CheckBox" not in n.get("class", "")
                and "EditText" not in n.get("class", "")]
    rows = _rows(r)
    if not rows:
        # Row not on screen: go via menu -> Inbox/Parity Project.
        # (51435865846: row WAS visible but exact-title match failed,
        # menu opened, then BACK exited to launcher.)
        try_tap([], ["Open menu"], tag + "-reopen-menu"); time.sleep(2)
        r = dump(tag + "-reopen-menu-open")
        for lab in ("Parity Project", "Inbox"):
            if exact_nodes(r, lab):
                tap_any([], [lab], tag + "-reopen-project"); time.sleep(2)
                break
        r = dump(tag + "-reopen-rows"); print("REOPEN ROWS", texts(r), flush=True)
        rows = _rows(r)
    if not rows: raise RuntimeError(f"vicu98 reopen row not found ui={texts(r)}")
    tap_node(rows[0]); time.sleep(2)
    r = dump(tag + "-reopened"); print("VICU98 REOPENED", texts(r), flush=True)
    cands = [n for n in nodes(r) if "Tomorrow" in (n.get("text") or "")
             and "CheckBox" not in n.get("class", "")]
    if cands: tap_node(cands[-1]); time.sleep(2)
    else: try_tap(["due","date","when"], ["Due date","Date","When","Due"], tag + "-due-open"); time.sleep(2)
    r = dump(tag + "-due-picker"); print("DUE PICKER", texts(r), flush=True)
    for i in range(4):
        if try_tap([], ["Pick a date...", "Pick a date…", "Pick a date"], tag + "-pick-date"):
            break
        adb("shell", "input", "swipe", "540", "2150", "540", "800", "400"); time.sleep(1.5)
        r = dump(tag + f"-detail-scroll{i}-after"); print("DETAIL SCROLL", texts(r), flush=True)
    time.sleep(2); r = dump(tag + "-calendar"); print("VICU98 CALENDAR", texts(r), flush=True)
    edits = [n for n in nodes(r) if "EditText" in n.get("class", "")
             and TITLE not in (n.get("text") or "")]
    print("vicu98 date edits", [(n.get("text"), n.get("bounds")) for n in edits], flush=True)
    if not edits:
        raise RuntimeError(f"vicu98 date/time text field not found ui={texts(r)}")
    tap_node(edits[0]); time.sleep(1); clear_field()
    for word in typed.split(" "):
        adb("shell", "input", "text", word); adb("shell", "input", "text", "%s"); time.sleep(0.6)
    time.sleep(1.5); dump(tag + "-date-typed")
    hide_kb(); time.sleep(1)
    try_tap([], ["Done", "OK", "Confirm"], tag + "-date-done"); time.sleep(2)
    r = dump(tag + "-due-final"); print("DUE FINAL", texts(r), flush=True)
    dump(tag + "-before-save")
    try_tap([], ["Save task", "Save", "Create", "Done", "Add"], tag + "-save")
    time.sleep(4); dump(tag + "-after-save")

def arm(apk, tag, second=False):
    before = seed(); print(tag, "before", before, flush=True)
    pkg = install_discover(apk, tag, "com.rendyhd.vicu")
    adb("shell", "setprop", "persist.sys.locale", "en-US")
    launch(pkg, tag); vicu_setup(tag); do_task(tag, second=second)
    time.sleep(3)
    after = get(); print(tag, "after", after, flush=True)
    return {"tag": tag, "before": before, "after": after}

if __name__ == "__main__":
    run_main(arm)
