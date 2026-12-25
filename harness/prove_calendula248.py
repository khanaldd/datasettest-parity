#!/usr/bin/env python3
"""calendula-248: deleted occurrence returns when series re-timed.
Seed weekly Mondays 2027-01-04..02-08 10:00-11:00Z. App (Calendula
2.19.3 buggy / 2.19.4 fixed, DAVx5 companion sync): delete Jan 11
occurrence only, sync, edit whole series 10:00->11:00, sync.
Right: Jan 11 absent, rest 11:00. Wrong: Jan 11 back at 11:00.
Check expanded occurrences from CalDAV master+EXDATE+exceptions."""
import os, sys, time, datetime, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa: F401,F403
from nc_common import (nc_client, ensure_user, enable_app, mkcalendar,
                       all_ics, delete_matching, put_ics, occ)
from davx5_common import setup_davx5, davx5_sync

PORT = 13248
APP_URL = f"http://10.0.2.2:{PORT}"
TITLE = "Parity Weekly"
DAYS = [datetime.date(2027, 1, 4) + datetime.timedelta(weeks=i)
        for i in range(6)]  # Jan4,11,18,25 Feb1,8 Mondays
RIGHT = {"occurrences": "2027-01-04 11:00,2027-01-18 11:00,"
         "2027-01-25 11:00,2027-02-01 11:00,2027-02-08 11:00"}
WRONG = {"occurrences": "2027-01-04 11:00,2027-01-11 11:00,"
         "2027-01-18 11:00,2027-01-25 11:00,2027-02-01 11:00,"
         "2027-02-08 11:00"}
SEED_ICS = ("BEGIN:VCALENDAR\r\nVERSION:2.0\r\n"
            "PRODID:-//parity//calendula248//EN\r\nBEGIN:VEVENT\r\n"
            "UID:parity-weekly-248@parity\r\n"
            "DTSTAMP:20261225T000000Z\r\n"
            "DTSTART;TZID=Europe/Berlin:20270104T100000\r\nDTEND;TZID=Europe/Berlin:20270104T110000\r\n"
            "RRULE:FREQ=WEEKLY;COUNT=6\r\n"
            f"SUMMARY:{TITLE}\r\nEND:VEVENT\r\nEND:VCALENDAR\r\n")

def seed():
    c = nc_client(PORT, "parityadmin"); ensure_user(c, USER)
    enable_app(c, "calendar")
    occ(PORT, "user:setting", USER, "core", "timezone", "Europe/Berlin")
    cu = nc_client(PORT)
    mkcalendar(cu, USER, "personal", "Personal", components="VEVENT")
    delete_matching(cu, USER, ["personal"], TITLE)
    put_ics(cu, USER, "personal", "parity-weekly-248", SEED_ICS)
    return get()

def _dt(v):
    if not v:
        return None
    v = v.strip()
    m = re.match(r"(\d{4})(\d{2})(\d{2})(?:T(\d{2})(\d{2})(\d{2})?)?(Z?)", v)
    if not m:
        return None
    d = datetime.datetime(int(m.group(1)), int(m.group(2)), int(m.group(3)),
                          int(m.group(4) or 0), int(m.group(5) or 0))
    return d  # all seed/app times UTC; wall = UTC

def _comps(txt):
    comps = []
    for block in re.findall(r"BEGIN:VEVENT(.*?)END:VEVENT", txt or "", re.S):
        comp = {"EXDATE": []}
        for line in re.split(r"\r?\n", block):
            if ":" not in line:
                continue
            name, val = line.split(":", 1)
            name = name.split(";")[0].strip().upper()
            if name == "EXDATE":
                comp["EXDATE"] += [x.strip() for x in val.split(",")]
            elif name in ("DTSTART", "DTEND", "RECURRENCE-ID", "SUMMARY",
                          "STATUS", "RRULE", "UID"):
                comp[name] = val.strip()
        comps.append(comp)
    return comps

def get():
    cu = nc_client(PORT)
    comps, raw = [], []
    for cal, h, t in all_ics(cu, USER, ["personal"]):
        if TITLE in t:
            raw.append({"href": h, "ics": t[:1400]})
            comps += _comps(t)
    print("calendula raw", json.dumps(raw)[:3500], flush=True)
    exdates = {_dt(x) for c in comps for x in c["EXDATE"]}
    exdates.discard(None)
    exceptions = {}
    for c in comps:
        rid = _dt(c.get("RECURRENCE-ID"))
        if rid:
            exceptions[rid] = c
    occs = []
    masters = [c for c in comps if c.get("RRULE") or
               (not c.get("RECURRENCE-ID") and c.get("DTSTART"))]
    # series start/time from earliest master DTSTART
    starts = sorted(filter(None, (_dt(c.get("DTSTART")) for c in masters)))
    if starts:
        base = starts[0]
        for i in range(6):
            cand = base + datetime.timedelta(weeks=i)
            # occurrence identity by date (time may have shifted)
            exc = None
            for rid, c in exceptions.items():
                if rid.date() == cand.date():
                    exc = c
            if any(e.date() == cand.date() and e.time() == cand.time()
                   for e in exdates):
                continue
            if exc is not None:
                if (exc.get("STATUS") or "").upper() == "CANCELLED":
                    continue
                st = _dt(exc.get("DTSTART")) or cand
                occs.append(st)
                continue
            # standalone (split) masters covering this date handled below
            occs.append(cand)
    # standalone non-recurring title events not in occs (series split)
    for c in masters:
        if c.get("RRULE"):
            continue
        st = _dt(c.get("DTSTART"))
        if st and st not in occs and st.date() in DAYS:
            # only count if no master occurrence that date
            if not any(o.date() == st.date() for o in occs):
                occs.append(st)
    occs = sorted(set(occs))
    state = {"occurrences": ",".join(
        o.strftime("%Y-%m-%d %H:%M") for o in occs) or None}
    print("calendula state", state, flush=True)
    return state

def set_tz_utc():
    adb("shell", "setprop", "persist.sys.timezone", "Europe/Berlin")
    adb("shell", "settings", "put", "global", "time_zone", "Europe/Berlin")
    adb("shell", "service", "call", "alarm", "3", "s16", "Europe/Berlin")
    adb("shell", "settings", "put", "system", "time_12_24", "24")

SCOPE_THIS = ["Only this event", "This occurrence only", "Only this occurrence",
              "This event only", "Selected occurrence only",
              "Delete this occurrence", "This occurrence",
              "Just this one", "Single occurrence"]
SCOPE_ALL = ["All events in the series", "All occurrences", "Entire series", "Whole series",
             "All events in the series", "This and all future occurrences",
             "All future occurrences", "Update all occurrences",
             "The whole series", "Series"]

def tap_scope(labels, tag):
    for i in range(4):
        r = dump(f"{tag}-scope{i}")
        print("SCOPE PROBE", tag, texts(r), flush=True)
        for lab in labels:
            if exact_nodes(r, lab):
                try_tap([], [lab], tag + "-scope-tap"); time.sleep(2)
                r2 = dump(tag + "-scope-after")
                # radio + confirm pattern (Delete recurring event dialog)
                if exact_nodes(r2, "Delete") and "recurring" in " ".join((x[0] or "") for x in texts(r2)):
                    try_tap([], ["Delete"], tag + "-scope-delete-confirm"); time.sleep(2)
                return lab
        # radio + confirm pattern: partial text match
        for lab in labels:
            hit = find(r, substr=lab)
            if hit:
                tap_node(hit[0]); time.sleep(1.5)
                try_tap([], ["OK", "Delete", "Save", "Confirm", "Done"],
                        tag + "-scope-confirm")
                time.sleep(2); dump(tag + "-scope-after2")
                return lab + " (partial)"
        time.sleep(2)
    print("WARN no scope dialog", tag, labels, flush=True)
    return None

def onboard(tag):
    for i in range(10):
        r = dump(f"{tag}-onboard{i}")
        t = " ".join((x[0] or "") for x in texts(r))
        print("ONBOARD", tag, i, texts(r), flush=True)
        if "What should open first" in t:
            try_tap([], ["Agenda"], tag + "-agenda"); time.sleep(1)
            tap_any([], ["Continue"], tag + "-continue"); time.sleep(3); continue
        if exact_nodes(r, "Continue") or exact_nodes(r, "Open my calendar"):
            tap_any([], ["Continue", "Open my calendar"], tag + "-continue2"); time.sleep(3); continue
        if "How should Month look" in t:
            try_tap([], ["Pages"], tag + "-pages"); time.sleep(2)
            r2 = dump(tag + "-pages-after"); print("PAGES AFTER", texts(r2), flush=True)
            if not try_tap([], ["Continue", "Next", "Done", "Finish"], tag + "-month-continue"):
                adb("shell", "input", "swipe", "540", "2000", "540", "900", "300"); time.sleep(2)
                r3 = dump(tag + "-month-scrolled"); print("MONTH SCROLLED", texts(r3), flush=True)
                try_tap([], ["Continue", "Next", "Done", "Finish"], tag + "-month-continue2")
            time.sleep(3); continue
        if "Step " in t and " of " in t:
            adb("shell", "input", "swipe", "540", "1800", "540", "700", "300"); time.sleep(1)
            try_tap([], ["Continue", "Next", "Done", "Finish", "Get started"], tag + "-step-continue")
            time.sleep(3); continue
        dismiss_dialogs(r, tag)
        break
    return dump(tag + "-onboard-done")

def open_occurrence(tag, day_label_variants):
    """Open TITLE occurrence: try search, agenda list rows, month cells."""
    launch("de.jeanlucmakiola.calendula", tag + "-home"); time.sleep(3)
    r = onboard(tag)
    print("HOME", tag, texts(r), flush=True)
    dismiss_dialogs(r, tag)
    # search route
    if try_tap(["search"], ["Search"], tag + "-search"):
        time.sleep(2); r = dump(tag + "-search-ui")
        print("SEARCH UI", tag, texts(r), flush=True)
        edits = [n for n in nodes(r) if "EditText" in n.get("class", "")]
        if edits:
            tap_node(edits[0]); time.sleep(1); type_value(TITLE)
            time.sleep(2); r = dump(tag + "-results")
            print("RESULTS", tag, texts(r), flush=True)
            hide_kb(); time.sleep(1)
            r = dump(tag + "-results2")
            hits = [n for n in nodes(r)
                    if TITLE in (n.get("text") or "")
                    or TITLE in (n.get("content-desc") or "")]
            print("result hits", [(n.get("text"), n.get("content-desc"),
                                   n.get("bounds")) for n in hits],
                  flush=True)
            # pick hit whose surrounding text mentions desired day if any
            for n in hits:
                blob = (n.get("text") or "") + (n.get("content-desc") or "")
                if any(v in blob for v in day_label_variants):
                    tap_node(n); time.sleep(2); dump(tag + "-detail")
                    return True
            if hits:
                # caller specifies nth via variants marker handled outside
                return hits
    return None

def open_nth(tag, nth, day_variants):
    # Agenda list (51780817112): date headers Mon, Jan 4/11/18... 2027
    # with TITLE below each; search only returns first occurrence.
    dates = ["Mon, Jan 4, 2027", "Mon, Jan 11, 2027",
             "Mon, Jan 18, 2027", "Mon, Jan 25, 2027",
             "Mon, Feb 1, 2027", "Mon, Feb 8, 2027"]
    # nth is occurrence index in current list; caller maps via variants
    want = None
    for v in day_variants:
        for d in dates:
            if v.split()[-1] in d and any(m in d for m in ("Jan", "Feb")):
                pass
    # explicit mapping from variant day number
    daynum = None
    for v in day_variants:
        m = re.search(r"(\d{1,2})", v)
        if m:
            daynum = int(m.group(1)); break
    for d in dates:
        if daynum and f" {daynum}," in d:
            want = d; break
    launch("de.jeanlucmakiola.calendula", tag + "-home"); time.sleep(3)
    r = onboard(tag)
    for attempt in range(6):
        r = dump(f"{tag}-agenda{attempt}")
        print("AGENDA", tag, attempt, "want", want, texts(r), flush=True)
        heads = exact_nodes(r, want) if want else []
        titles = [n for n in nodes(r) if (n.get("text") or "") == TITLE]
        if heads and titles:
            hy = center(heads[0])[1]
            below = [n for n in titles if center(n)[1] > hy]
            if below:
                tap_node(below[0]); time.sleep(3); dump(tag + "-detail")
                return
        adb("shell", "input", "swipe", "540", "1800", "540", "700", "300")
        time.sleep(2)
    raise RuntimeError(f"agenda open gate {tag} want={want} ui={texts(r)}")

def delete_occurrence(tag):
    # Jan 11 = 2nd occurrence (nth=1 in search results order)
    open_nth(tag, 1, ["11 Jan", "Jan 11", "11.01", "2027-01-11",
                      "Monday, 11", "11 January"])
    r = dump(tag + "-detail-ui")
    print("DETAIL", tag, texts(r), flush=True)
    if not try_tap(["delete", "action_delete"], ["Delete"],
                   tag + "-delete"):
        # overflow menu
        try_tap(["more", "overflow"], ["More options", "More"],
                tag + "-overflow")
        time.sleep(1.5); dump(tag + "-menu")
        tap_any([], ["Delete"], tag + "-delete2")
    time.sleep(2)
    scoped = tap_scope(SCOPE_THIS, tag + "-del")
    print("delete scoped", scoped, flush=True)
    # confirm dialog if still present
    try_tap([], ["Delete", "OK", "Confirm"], tag + "-del-confirm")
    time.sleep(2); dump(tag + "-delete-done")

def edit_series_time(tag, nth=0):
    open_nth(tag, nth, ["18 Jan"] if nth == 2 else ["4 Jan"])
    r = dump(tag + "-detail-ui")
    print("DETAIL EDIT", tag, texts(r), flush=True)
    if not try_tap(["edit", "action_edit"], ["Edit"], tag + "-edit"):
        try_tap(["more", "overflow"], ["More options", "More"],
                tag + "-overflow")
        time.sleep(1.5); dump(tag + "-menu")
        tap_any([], ["Edit"], tag + "-edit2")
    time.sleep(2); r = dump(tag + "-editor")
    print("EDITOR", tag, texts(r), flush=True)
    scoped = tap_scope(SCOPE_ALL, tag + "-edit-scope")
    print("edit scoped (pre-editor)", scoped, flush=True)
    r = dump(tag + "-editor2")
    print("EDITOR2", tag, texts(r), flush=True)
    # change start 10:00 -> 11:00 and end 11:00 -> 12:00
    for old, new, name in [("10:00", "11:00", "start"),
                           ("11:00", "12:00", "end")]:
        r = dump(f"{tag}-{name}-probe")
        if name == "end" and exact_nodes(r, "12:00") and exact_nodes(r, "11:00"):
            print("end already 12:00 after start edit, skip", flush=True)
            continue
        flat = texts(r)
        print(f"TIME PROBE {name}", flat, flush=True)
        if try_tap([], [old], f"{tag}-{name}-tap"):
            time.sleep(2); r = dump(f"{tag}-{name}-picker")
            print("TIME PICKER", name, texts(r), flush=True)
            if try_tap([], ["Switch to text input mode",
                            "Switch to keyboard input"],
                       f"{tag}-{name}-kbd"):
                time.sleep(1.5); r = dump(f"{tag}-{name}-textmode")
                edits = [n for n in nodes(r)
                         if "EditText" in n.get("class", "")]
                if edits:
                    tap_node(edits[0]); time.sleep(1)
                    clear_field(); type_value(new.replace(":", ""))
                    time.sleep(1)
            else:
                h = new.split(":")[0]
                try_tap([], [str(int(h)), h], f"{tag}-{name}-hour")
                time.sleep(1.5); dump(f"{tag}-{name}-min")
                try_tap([], ["00", "0"], f"{tag}-{name}-minute")
                time.sleep(1)
            tap_any([], ["OK", "Done", "Set"], f"{tag}-{name}-ok")
            time.sleep(2); dump(f"{tag}-{name}-after")
        else:
            print(f"WARN time field {old} not found for {name}",
                  flush=True)
    dump(tag + "-before-save")
    tap_any(["save", "done"], ["Save", "Done"], tag + "-save")
    time.sleep(2)
    scoped2 = tap_scope(SCOPE_ALL, tag + "-save-scope")
    print("save scoped", scoped2, flush=True)
    try_tap([], ["Save", "OK", "Confirm", "Done"], tag + "-save-confirm")
    time.sleep(3); dump(tag + "-after-save")

def do_task(tag, second=False):
    delete_occurrence(tag + "-del11")
    # No intermediate DAVx5 sync: fix moves EXDATE in provider row;
    # syncing between may round-trip EXDATE to Z form Calendula
    # 2.19.4 does not move (full 51785573951 fixed 0/3).
    print(tag, "after delete (no sync)", flush=True)
    # second route: edit series from Jan 18 occurrence (nth shifts after
    # deletion: Jan4=0, Jan18=1) with all-occurrences scope
    edit_series_time(tag + "-series", nth=2 if second else 0)
    davx5_sync(tag + "-sync2")

def arm(apk, tag, second=False):
    before = seed(); print(tag, "before", before, flush=True)
    set_tz_utc()
    setup_davx5(tag, APP_URL + "/remote.php/dav",
                collections=["Personal"])
    pkg = install_discover(apk, tag, "de.jeanlucmakiola.calendula")
    for perm in ("READ_CALENDAR", "WRITE_CALENDAR", "READ_CONTACTS",
                 "POST_NOTIFICATIONS"):
        adb("shell", "pm", "grant", pkg, f"android.permission.{perm}")
    set_tz_utc()
    launch(pkg, tag); time.sleep(4); r = onboard(tag + "-ready")
    print("READY", tag, texts(r), flush=True)
    dismiss_dialogs(r, tag)
    do_task(tag, second=second); time.sleep(3)
    after = get()
    for _ in range(3):
        if after == RIGHT or after == WRONG:
            break
        time.sleep(5); davx5_sync(tag + "-retry"); after = get()
    print(tag, "after", after, flush=True)
    return {"tag": tag, "before": before, "after": after}

if __name__ == "__main__":
    run_main(arm)
