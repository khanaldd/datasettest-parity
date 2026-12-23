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
    return get()

def get():
    t = get_task(_client, TITLE)
    if not t:
        return {"title": TITLE, "due_offset_days": None, "due_time": None}
    offset, hhmm = due_parts(t)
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
    set_field(["title", "name"], ["Title", "Task name", "Name"], TITLE, tag + "-title")
    # date/time field -> picker: tomorrow + 1:00 PM (labels explore-locked)
    tap_any(["due", "date", "when"], ["Due date", "Date", "When", "Due"], tag + "-due-open")
    time.sleep(2); r = dump(tag + "-picker"); print("PICKER", texts(r), flush=True)
    tomorrow = datetime.date.today() + datetime.timedelta(days=1)
    if not try_tap([], ["Tomorrow"], tag + "-tomorrow"):
        try_tap([], [str(tomorrow.day)], tag + "-tomorrow-day")
    dump(tag + "-date-picked")
    # time entry in picker: typed 1:00 PM if field exists, else clock labels
    try:
        set_field(["time"], ["Time"], "1:00 PM", tag + "-time-100")
    except Exception as e:
        print("picker time field miss", e, flush=True)
        for lab in ["1:00", "13:00", "PM", "p.m."]:
            try_tap([], [lab], tag + f"-time-{lab}")
    dump(tag + "-before-picker-done")
    tap_any([], ["Done", "OK", "Confirm", "Save", "Set"], tag + "-picker-done")
    time.sleep(2); dump(tag + "-due-set")
    # reopen + hand-type full text (BUG STEP)
    tap_any(["due", "date", "when"], ["Due date", "Date", "When", "Due", "Tomorrow"], tag + "-due-reopen")
    time.sleep(2); r = dump(tag + "-sheet"); print("SHEET", texts(r), flush=True)
    typed = tomorrow.strftime("Tomorrow, %b %-d, 1:05 p.m.") if os.name != "nt" else \
        tomorrow.strftime("Tomorrow, %b %d, 1:05 p.m.").replace(" 0", " ")
    print("typed due text", typed, flush=True)
    if second:  # alt route: edit only the time substring via select-all retype of time part
        set_field(["due", "date", "when", "text"], ["Due date", "Date", "When"], typed, tag + "-typed-alt")
    else:
        set_field(["due", "date", "when", "text"], ["Due date", "Date", "When"], typed, tag + "-typed")
    dump(tag + "-before-save")
    tap_any([], ["Done", "OK", "Confirm", "Set"], tag + "-typed-done")
    time.sleep(2); dump(tag + "-after-typed-done")
    tap_any(["save", "done"], ["Save", "Create", "Done", "Add"], tag + "-save")
    time.sleep(4); dump(tag + "-after-save")

def arm(apk, tag, second=False):
    before = seed(); print(tag, "before", before, flush=True)
    pkg = install_discover(apk, tag)
    adb("shell", "setprop", "persist.sys.locale", "en-US")
    launch(pkg, tag); vicu_setup(tag); do_task(tag, second=second)
    time.sleep(3)
    after = get(); print(tag, "after", after, flush=True)
    return {"tag": tag, "before": before, "after": after}

if __name__ == "__main__":
    run_main(arm)
