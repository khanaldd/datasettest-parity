#!/usr/bin/env python3
"""vicu-99 prove (LOCAL PREP ONLY, not run, NOT PROVEN). Tier A, 14 actions.
Bug: reminder 'at due time' forgotten/reset when due moved tomorrow 09:00 ->
day-after-tomorrow 10:30. Right: reminder_at_due true (relative reminder, or
reminder time == new due). Raw reminders printed (shape explore-lock)."""
import os, sys, time, datetime
sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa: F401,F403
from vicu_common import seed as vseed, get_task, due_parts

PORT, TITLE = 12302, "Parity Vicu 99"
APP_URL = f"http://10.0.2.2:{PORT}"
_client = None

def seed():
    global _client
    _client, _ = vseed(PORT, TITLE)
    code, d = _client.json("GET", "/api/v1/tasks")
    for r in d if isinstance(d, list) else []:
        if "Vicu 99" in str(r.get("title") or ""):
            print("delete leftover", r.get("title"),
                  _client.json("DELETE", f"/api/v1/tasks/{r['id']}")[0], flush=True)
    return get()

def get():
    t = get_task(_client, TITLE)
    if not t:
        return {"title": TITLE, "due_offset_days": None, "due_time": None,
                "reminder_at_due": False}
    offset, hhmm = due_parts(t)
    rems = t.get("reminders") or []
    at_due = False
    for r in rems if isinstance(rems, list) else []:
        print("reminder raw", r, flush=True)
        if not isinstance(r, dict):
            continue
        # relative reminder shapes: relative_period=0 / relative_to due, or
        # absolute reminder datetime == due_date
        if r.get("relative_period") in (0, "0") or \
           str(r.get("relative_to", "")).lower() in ("due_date", "due", "1"):
            at_due = True
        if r.get("reminder") and str(r["reminder"])[:16] == str(t.get("due_date"))[:16]:
            at_due = True
    return {"title": TITLE, "due_offset_days": offset, "due_time": hhmm,
            "reminder_at_due": bool(at_due)}

def pick_due(tag, day_offset, hhmm_label, typed):
    r = dump(tag + "-due-probe"); print("VICU99 DUE PROBE", texts(r), flush=True)
    # 51446553741: substr 'When' matched the Save button. Tap the due
    # chip itself (text contains a date) before any label fallback.
    chips = [n for n in nodes(r)
             if ((n.get("text") or "").startswith(("Tomorrow,", "Today,"))
                 or (n.get("content-desc") or "").startswith("When:"))
             and "CheckBox" not in n.get("class", "")
             and "EditText" not in n.get("class", "")]
    if chips:
        print("due chip tap", chips[-1].get("text"), chips[-1].get("bounds"), flush=True)
        tap_node(chips[-1])
    elif not try_tap([], ["Due date", "Date", "When", "Due"],
                   tag + "-due-open"):
        # reopened detail: due value chip e.g. "Tomorrow, 9:00 AM"
        cands = [n for n in nodes(r) if "Tomorrow" in (n.get("text") or "")
                 and "CheckBox" not in n.get("class", "")]
        if not cands: raise RuntimeError(f"vicu99 due entry not found ui={texts(r)}")
        tap_node(cands[-1])
    time.sleep(2)
    # Reminder-permission sheet can intercept the due-chip tap in the
    # create session (51448353522): dismiss it and tap the chip again
    # until the When picker is actually showing.
    for attempt in range(3):
        r = dump(tag + "-picker"); print("PICKER", texts(r), flush=True)
        tt = [t for t, *_ in texts(r)]
        if any("Pick a date" in t or t == "Today" or t == "Tomorrow" for t in tt):
            break
        dismissed = False
        for lbl in ("Not now", "No thanks", "Skip", "Close"):
            if try_tap([], [lbl], tag + "-perm-dismiss"):
                dismissed = True; break
        if not dismissed:
            back()
        time.sleep(2)
        r = dump(tag + "-due-retry")
        chips = [n for n in nodes(r)
                 if (("Tomorrow," in (n.get("text") or "")
                      or "Dec " in (n.get("text") or "")
                      or "Jan " in (n.get("text") or ""))
                     and "CheckBox" not in n.get("class", "")
                     and "EditText" not in n.get("class", ""))]
        if chips:
            print("due chip retry tap", chips[-1].get("text"), flush=True)
            tap_node(chips[-1]); time.sleep(2)
    day = datetime.date.today() + datetime.timedelta(days=day_offset)
    if day_offset == 1:
        try_tap([], ["Tomorrow"], tag + "-day")
    else:
        # +2d has no chip (Tomorrow/Weekend/Next week only): tap the due
        # text / calendar affordance if present, else day number grid.
        r = dump(tag + "-day-probe"); print("VICU99 DAY PROBE", texts(r), flush=True)
        # 51350306599 picker has "Pick a date…" -> calendar grid.
        if try_tap([], ["Pick a date…", "Pick a date"], tag + "-pick-date"):
            time.sleep(2); r = dump(tag + "-calendar"); print("VICU99 CALENDAR", texts(r), flush=True)
            # Hand-type the Date and time field (calendar+Custom route
            # 51357673693 gave right value on buggy; bug is in typed edit).
            edits = [n for n in nodes(r) if "EditText" in n.get("class", "")]
            print("vicu99 date edits", [(n.get("text"), n.get("bounds")) for n in edits], flush=True)
            typed_val = day.strftime("%a, %b %-d, ") + hhmm_label + " AM"
            if edits and TITLE not in (edits[0].get("text") or ""):
                # Typed When edit is the suspected bug route (calendar
                # grid route gave RIGHT on buggy, 51468129488). Type
                # the full new date/time, Done, and do NOT re-pick
                # time in the picker afterwards.
                tap_node(edits[0]); time.sleep(1); clear_field()
                for word in typed_val.split(" "):
                    adb("shell", "input", "text", word); adb("shell", "input", "text", "%s"); time.sleep(0.6)
                time.sleep(1.5); dump(tag + "-date-typed")
                hide_kb(); time.sleep(1)
                try_tap([], ["Done", "OK", "Confirm", "Set"],
                        tag + "-typed-done")
                time.sleep(2); dump(tag + "-due-set")
                return
            else:
                # 51456105063: create-details calendar grid is below
                # the fold; hand-typing hit the title field. Scroll
                # and tap the day number in the grid.
                for i in range(3):
                    swipe("up", tag + f"-cal-scroll{i}")
                    r = dump(tag + "-cal-grid")
                    want = day.strftime("%B %-d, %Y")
                    days = [n for n in nodes(r)
                            if (n.get("text") or "") == str(day.day)
                            or want in (n.get("content-desc") or "")]
                    print("cal day cands", [(n.get("bounds")) for n in days], flush=True)
                    if days:
                        tap_node(days[-1]); time.sleep(2); break
                r = dump(tag + "-cal-day-picked")
                if not exact_nodes(r, "Done"):
                    swipe("down", tag + "-cal-scroll-back")
            dump(tag + "-cal-picked")
            if not exact_nodes(dump(tag + "-cal-done-probe"), "Custom"):
                try_tap([], ["Done", "OK", "Confirm", "Set"], tag + "-cal-done")
        elif not try_tap([], [day.strftime("%a %-d"), day.strftime("%b %-d"), str(day.day)], tag + "-day-num"):
            cands = [n for n in nodes(r) if "Dec" in (n.get("text") or "") or "calendar" in (n.get("content-desc") or "").lower()]
            print("vicu99 calendar cands", [(n.get("text"), n.get("content-desc"), n.get("bounds")) for n in cands], flush=True)
            if cands:
                tap_node(cands[-1]); time.sleep(2)
                r = dump(tag + "-calendar"); print("VICU99 CALENDAR", texts(r), flush=True)
                try_tap([], [str(day.day)], tag + "-cal-day")
    time.sleep(1); dump(tag + "-date-picked")
    if not try_tap([], [hhmm_label, hhmm_label.replace("9:00", "9:00 AM"),
                        hhmm_label.replace("10:30", "10:30 AM")], tag + "-time-label"):
        if try_tap([], ["Other time…", "Other time", "Custom"], tag + "-other-time"):
            time.sleep(2); r = dump(tag + "-time-picker"); print("TIME PICKER", texts(r), flush=True)
            # clock dial (vicu-98): hour/minute desc taps
            hh, mm = hhmm_label.split(":")
            if try_tap([], [f"{int(hh)} o'clock"], tag + "-clock-hour"):
                time.sleep(1.5); dump(tag + "-clock-min")
                try_tap([], [f"{int(mm)} minutes"], tag + "-clock-min-tap")
                time.sleep(1); try_tap([], ["AM"], tag + "-clock-am")
            try:
                set_field(["time"], ["Time"], hhmm_label, tag + "-time-typed")
            except Exception as e:
                print("time typed miss", e, flush=True)
            try_tap([], ["OK", "Done", "Set", "Confirm"], tag + "-time-ok")
    dump(tag + "-before-picker-done")
    try_tap([], ["Done", "OK", "Confirm", "Set"], tag + "-picker-done")
    time.sleep(2); dump(tag + "-due-set")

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
    r = dump(tag + "-title-probe")
    edits = [n for n in nodes(r) if n.get("class") == "android.widget.EditText"]
    if edits: tap_node(edits[0]); time.sleep(1)
    # 51435865961: chunk input mangled title to 'Parit Vicu 99y'.
    # Char-by-char slow typing + verify (as vicu-98 fix).
    for attempt in range(3):
        clear_field()
        for ch in TITLE:
            adb("shell", "input", "text", "%s" if ch == " " else ch)
            time.sleep(0.25)
        time.sleep(1); r = dump(tag + "-title-typed")
        print("VICU99 TITLE UI", texts(r), flush=True)
        if exact_nodes(r, TITLE):
            break
        print(f"vicu99 title mismatch attempt {attempt}, retrying", flush=True)
    else:
        raise RuntimeError(f"vicu99 title never typed cleanly ui={texts(r)}")
    d1 = datetime.date.today() + datetime.timedelta(days=1)
    pick_due(tag + "-first", 1, "9:00", d1.strftime("Tomorrow, %b %-d, 9:00 a.m."))
    # reminders -> at due time
    tap_any(["reminder"], ["Remind", "Reminders", "Reminder", "Add reminder"], tag + "-reminders")
    time.sleep(2); r = dump(tag + "-reminder-sheet"); print("REMINDERS", texts(r), flush=True)
    tap_any([], ["At due time", "At due date", "When due", "At time of due date"],
            tag + "-reminder-at-due")
    time.sleep(1.5); dump(tag + "-reminder-set")
    try_tap([], ["Done", "OK", "Save"], tag + "-reminder-done")
    if second:
        # 51459824761: same-session route also RIGHT on buggy;
        # it is now the second route. Main = reopen + calendar grid.
        # Variant: change due in the SAME create session, after the
        # at-due reminder is set, before first save (report wording:
        # 'when the task's when date/time is changed').
        d2 = datetime.date.today() + datetime.timedelta(days=2)
        # 51454047891: create-sheet When picker has only quick chips
        # (no +2d, no Pick a date). Expand full details first; the
        # detail due row offers Pick a date hand-typing (vicu-98).
        if try_tap([], ["Show all details"], tag + "-show-details"):
            time.sleep(3); r = dump(tag + "-details")
            print("VICU99 DETAILS", texts(r), flush=True)
        pick_due(tag + "-second", 2, "10:30", d2.strftime("%b %-d, 10:30 a.m."))
        dump(tag + "-before-save")
        try_tap(["save", "done"], ["Save task", "Save", "Create", "Done", "Add"], tag + "-save")
        time.sleep(4); dump(tag + "-after-save")
        return
    dump(tag + "-before-save")
    try_tap(["save", "done"], ["Save task", "Save", "Create", "Done", "Add"], tag + "-save")
    time.sleep(4); dump(tag + "-after-save")
    # reopen and move due (BUG STEP)
    def _rows(rr):
        return [n for n in nodes(rr)
                if "Vicu 99" in (n.get("text") or "")
                and "CheckBox" not in n.get("class", "")
                and "EditText" not in n.get("class", "")]
    r = dump(tag + "-reopen-probe"); print("REOPEN PROBE", texts(r), flush=True)
    rows = _rows(r)
    if not rows:
        try_tap([], ["Open menu"], tag + "-reopen-menu"); time.sleep(2)
        r = dump(tag + "-reopen-menu-open"); print("VICU REOPEN MENU", texts(r), flush=True)
        for lab in ("Parity Project", "Inbox"):
            if exact_nodes(r, lab):
                tap_any([], [lab], tag + "-reopen-project"); time.sleep(2)
                break
        r = dump(tag + "-reopen-rows"); print("REOPEN ROWS", texts(r), flush=True)
        rows = _rows(r)
    if not rows: raise RuntimeError(f"vicu99 reopen row not found ui={texts(r)}")
    tap_node(rows[0]); time.sleep(2); r = dump(tag + "-reopened"); print("VICU99 REOPENED", texts(r), flush=True)
    if not try_tap(["edit"], ["Edit"], tag + "-edit"):
        dump(tag + "-edit-probe")
    d2 = datetime.date.today() + datetime.timedelta(days=2)
    pick_due(tag + "-reopen", 2, "10:30", d2.strftime("%b %-d, 10:30 a.m."))
    dump(tag + "-before-save2")
    try_tap(["save", "done"], ["Save task", "Save", "Done", "Update"], tag + "-save2")
    time.sleep(4); dump(tag + "-after-save2")

def arm(apk, tag, second=False):
    before = seed(); print(tag, "before", before, flush=True)
    pkg = install_discover(apk, tag, "com.rendyhd.vicu")
    launch(pkg, tag); vicu_setup(tag); do_task(tag, second=second)
    time.sleep(3)
    after = get(); print(tag, "after", after, flush=True)
    return {"tag": tag, "before": before, "after": after}

if __name__ == "__main__":
    run_main(arm)
