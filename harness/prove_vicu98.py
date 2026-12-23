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

def do_task(tag, second=False):
    # open project, new task, title
    tap_any([], ["Parity Project"], tag + "-project"); time.sleep(2); dump(tag + "-project-open")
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
    launch(pkg, tag); setup_server_login(tag, APP_URL); do_task(tag, second=second)
    time.sleep(3)
    after = get(); print(tag, "after", after, flush=True)
    return {"tag": tag, "before": before, "after": after}

if __name__ == "__main__":
    run_main(arm)
