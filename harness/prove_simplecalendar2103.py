#!/usr/bin/env python3
"""simplecalendar-2103 prove (ready-to-prove, NOT run, NOT PROVEN).
Tier A floor 20 / ceil 24. Bug: series edit 14:00->16:00 (all/future,
anchored at FIRST/Mon occurrence) recreates Tue/Wed 16:00 occurrences
whose exception (Tue 17:00) / deletion (Wed) should survive.
Right (fixed/website): Mon16 Tue17 Thu16 Fri16. Wrong (buggy): Tue16
and Wed16 recreated alongside Tue17. CalDAV GET readback, expanded
Mon-Fri occurrences of the target week (weekday-relative canonical
state, so case.json right/wrong hold on any run date).

DISPATCH ORDER: mode=website FIRST (hard kill-check, screening ledger
~/workspace/parity-better-staging-A/LEDGER.md). Then explore (1 buggy
arm, label discovery), then full (buggy x3, fixed x3, second-route).
Second route = buggy, final series edit from Thu occurrence with
'Update all occurrences' scope (fallback logged loudly, see do_task).
TZ UTC pinned app+server+web. Companion DAVx5 via COMPANION_APK.
Every screen dumped (png+xml) + UI texts logged: explore-tolerant."""
import datetime, json, os, re, subprocess, sys, time
sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa: F401,F403
from nc_common import (nc_client, enable_app, mkcalendar, all_ics,
                       delete_matching, occ)
from davx5_common import setup_davx5, davx5_sync

PORT, PKG = 10300, "com.simplemobiletools.calendar.pro"
BASE, APP_URL = f"http://127.0.0.1:{PORT}", f"http://10.0.2.2:{PORT}"
CAL, CAL_DISPLAY = "personal", "Personal"
TITLE = "pick up kids from school"
CALENDAR_PIN = "6.6.8"  # NC32 appstore stable; 6.6.8/NC31 all-future hangs before PUT (51445780351)
CALENDAR_TARBALL_URL = os.environ.get(
    "CALENDAR_TARBALL_URL",
    "https://github.com/nextcloud-releases/calendar/releases/download/"
    "v6.6.8/calendar.tar.gz")  # unverified offline; env-overridable
RIGHT = {"occurrences": "Mon 16:00 Tue 17:00 Thu 16:00 Fri 16:00"}
WRONG = {"occurrences":
         "Mon 16:00 Tue 16:00 Tue 17:00 Wed 16:00 Thu 16:00 Fri 16:00"}
EVID = os.environ.get("EVIDENCE_DIR", "evidence")


def target_monday(today=None):
    """First Monday >= 14 days out (deterministic relative to run date)."""
    d = (today or datetime.date.today()) + datetime.timedelta(days=14)
    while d.weekday() != 0:
        d += datetime.timedelta(days=1)
    assert d.weekday() == 0
    return d


MON = target_monday()
TUE, WED, THU, FRI = (MON + datetime.timedelta(days=i) for i in range(1, 5))
print("simplecalendar2103 target week Mon-Fri", MON, FRI, flush=True)


# ---------- CalDAV readback: parse + expand (pure, unit-testable) ----------

def _unfold(txt):
    return re.sub(r"\r?\n[ \t]", "", txt or "")


def parse_ics(txt):
    """All VEVENT components in one .ics as dicts of raw field values.
    Multi-valued EXDATE kept as list; params (TZID=...) stripped, wall
    time kept (TZ pinned UTC everywhere, see seed.md)."""
    comps = []
    for block in re.findall(r"BEGIN:VEVENT(.*?)END:VEVENT",
                            _unfold(txt), re.S):
        comp = {"EXDATE": []}
        for line in block.strip().splitlines():
            if ":" not in line:
                continue
            name, val = line.split(":", 1)
            name = name.split(";")[0].strip().upper()
            val = val.strip()
            if name == "EXDATE":
                comp["EXDATE"] += [v.strip() for v in val.split(",")]
            elif name in ("UID", "SUMMARY", "DTSTART", "DTEND", "RRULE",
                          "RECURRENCE-ID", "RDATE"):
                comp[name] = val
        comps.append(comp)
    return comps


def _dt(val):
    """'20260105T140000(Z)' / '20260105' -> (date, 'HH:MM') wall time."""
    m = re.match(r"(\d{4})(\d{2})(\d{2})(?:T(\d{2})(\d{2})(\d{2}))?",
                 val or "")
    if not m:
        return None
    d = datetime.date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
    return d, f"{m.group(4) or '00'}:{m.group(5) or '00'}"


_WD = {"MO": 0, "TU": 1, "WE": 2, "TH": 3, "FR": 4, "SA": 5, "SU": 6}
_WDN = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]


def expand_occurrences(comps, week_monday):
    """Expanded occurrences Mon-Fri of week_monday from master(s) +
    EXDATE + RECURRENCE-ID exceptions + standalone title events.
    Returns sorted ['Mon 16:00', ...]. A series split (2nd master UID)
    or unshifted EXDATE/exception shows up as extra/missing entries,
    i.e. neither RIGHT nor WRONG: fail-closed, raw detail logged."""
    week = [week_monday + datetime.timedelta(days=i) for i in range(5)]
    exdates = {x for c in comps for x in (_dt(v) for v in c["EXDATE"]) if x}
    exceptions = [c for c in comps if c.get("RECURRENCE-ID")]
    replaced = {x for x in (_dt(c["RECURRENCE-ID"]) for c in exceptions)
                if x}
    occs = set()
    for c in comps:
        start = _dt(c.get("DTSTART"))
        if not start:
            continue
        if c.get("RECURRENCE-ID"):
            if start[0] in week:
                occs.add(start)
            continue
        if c.get("RRULE"):
            byday = re.search(r"BYDAY=([A-Z,]+)", c["RRULE"])
            days = ([_WD[d] for d in byday.group(1).split(",")
                     if d in _WD] if byday else [start[0].weekday()])
            for wd in days:
                if wd > 4:
                    continue
                cand = (week[wd], start[1])
                if cand in exdates or cand in replaced:
                    continue
                # occurrence before series start is not an occurrence
                if cand[0] < start[0]:
                    continue
                occs.add(cand)
        elif start[0] in week:  # standalone (e.g. recreated) event
            occs.add(start)
    return [f"{_WDN[d.weekday()]} {t}" for d, t in sorted(occs)]


def get():
    cu = nc_client(PORT)
    comps, raw = [], []
    for cal, href, ics in all_ics(cu, USER, [CAL]):
        if TITLE in ics:
            raw.append({"href": href, "ics": ics})
            comps += [c for c in parse_ics(ics)
                      if c.get("SUMMARY") == TITLE]
    occs = expand_occurrences(comps, MON)
    state = {"occurrences": " ".join(occs) if occs else None}
    detail = {"target_monday": str(MON), "state": state,
              "components": comps, "raw": raw}
    print("simplecalendar2103 state", state, "components",
          json.dumps(comps), flush=True)
    try:
        os.makedirs(EVID, exist_ok=True)
        json.dump(detail, open(f"{EVID}/simplecalendar2103-state.json",
                               "w"), indent=2)
    except Exception as e:
        print("state evidence write miss", e, flush=True)
    return state


# ---------- seed: Calendar 6.6.8 pin (fail-closed) + reset ----------

def _docker_exec(*args, timeout=300):
    """docker exec in the container publishing PORT (nc_common.occ
    pattern; harness runs on the runner host, deck/notes precedent)."""
    ps = subprocess.run(["docker", "ps", "--filter", f"publish={PORT}",
                         "--format", "{{.Names}}"],
                        capture_output=True, text=True, timeout=30)
    names = [n for n in ps.stdout.split() if n]
    print("docker containers", PORT, names, flush=True)
    if not names:
        return 1, "no container publishing port"
    r = subprocess.run(["docker", "exec", "-u", "www-data", names[0],
                        *args], capture_output=True, text=True,
                       timeout=timeout)
    out = (r.stdout + r.stderr)[-1500:]
    print("docker exec", args[:4], r.returncode, out, flush=True)
    return r.returncode, out


def _calendar_version():
    # occ() truncates to last 800 chars; app:list calendar line is lost.
    # installed_version is a single short value.
    code, out = occ(PORT, "config:app:get", "calendar",
                    "installed_version")
    m = re.search(r"([0-9]+\.[0-9]+\.[0-9]+)", out or "")
    return m.group(1) if m else None


def ensure_calendar_pinned(c):
    """Calendar app is not in nextcloud:32.0.15-apache and
    `occ app:install` takes no version, so: enable_app first
    (appstore latest-compatible; may already be exactly 6.6.8),
    verify via occ app:list, else replace with pinned tarball in
    custom_apps and re-verify. Raise if still unpinned: never run
    arms (or the kill-check) on an unpinned Calendar."""
    enable_app(c, "calendar")
    ver = _calendar_version()
    print("calendar version after enable_app", ver, "pin", CALENDAR_PIN,
          flush=True)
    if ver != CALENDAR_PIN:
        print("calendar pin miss; installing pinned tarball",
              CALENDAR_TARBALL_URL, flush=True)
        script = (
            "set -e; cd /var/www/html; "
            "(curl -fsSL -o /tmp/calendar.tar.gz \"$1\" || "
            "wget -q -O /tmp/calendar.tar.gz \"$1\"); "
            "mkdir -p custom_apps; rm -rf custom_apps/calendar; "
            "tar -xzf /tmp/calendar.tar.gz -C custom_apps; "
            "ls custom_apps/calendar/appinfo/info.xml")
        code, out = _docker_exec("sh", "-c", script, "sh",
                                 CALENDAR_TARBALL_URL)
        print("pinned tarball install", code, flush=True)
        occ(PORT, "app:enable", "calendar")
        ver = _calendar_version()
        print("calendar version after pinned install", ver, flush=True)
    try:
        os.makedirs(EVID, exist_ok=True)
        json.dump({"calendar_version": ver, "pin": CALENDAR_PIN,
                   "tarball_url": CALENDAR_TARBALL_URL},
                  open(f"{EVID}/calendar-version.json", "w"), indent=2)
    except Exception as e:
        print("calendar-version evidence miss", e, flush=True)
    if ver != CALENDAR_PIN:
        raise RuntimeError(
            f"seed gate: Calendar version {ver!r} != pin {CALENDAR_PIN} "
            f"(appstore served other version and pinned tarball route "
            f"failed; check CALENDAR_TARBALL_URL={CALENDAR_TARBALL_URL})")
    return ver


def seed():
    c = nc_client(PORT)
    ensure_calendar_pinned(c)
    occ(PORT, "config:system:set", "trusted_domains", "2",
        "--value=10.0.2.2")
    occ(PORT, "config:system:set", "trusted_domains", "3",
        "--value=127.0.0.1")
    print("occ user timezone UTC",
          occ(PORT, "user:setting", USER, "core", "timezone", "UTC"),
          flush=True)
    mkcalendar(c, USER, CAL, CAL_DISPLAY, components="VEVENT")
    delete_matching(c, USER, [CAL], TITLE)
    return get()


# ---------- app UI helpers (explore-tolerant, dump every screen) ----------

def pin_tz():
    adb("shell", "setprop", "persist.sys.timezone", "UTC")
    adb("shell", "settings", "put", "global", "time_zone", "UTC")
    adb("shell", "service", "call", "alarm", "3", "s16", "UTC")
    adb("shell", "settings", "put", "system", "time_12_24", "24")


def ensure_app(tag):
    r = dump(tag + "-ensure")
    flat = " ".join((x[0] or "") + " " + (x[1] or "") for x in texts(r))
    if "DAVx5" in flat or "at.bitfire" in flat:
        print("ensure_app: DAVx5 foreground, relaunch", flush=True)
        launch(PKG, tag + "-relaunch")
    return dump(tag + "-app")


def sync_poll(tag, want=None, tries=6):
    """DAVx5 sync + bounded CalDAV poll. want=None: single readback.
    Intermediate wants are logged, not hard-failed (local app state
    can still proceed); final caller decides."""
    state = None
    for i in range(tries):
        davx5_sync(f"{tag}-sync{i}")
        state = get()
        print("sync_poll", tag, i, state, "want", want, flush=True)
        if want is None or state == want:
            break
        time.sleep(8)
    if want is not None and state != want:
        print("sync_poll WARN", tag, "state", state, "!= want", want,
              "(continuing; explore dumps + raw ICS decide)", flush=True)
    ensure_app(tag + "-back")
    return state


def _flat(r):
    return " ".join((x[0] or "") + " " + (x[1] or "") for x in texts(r))


def choose_scope(tag, labels):
    """Recurring-scope dialog if present: tap first matching scope
    label (exact, else substring), then OK/Confirm if shown.
    Returns True if a scope label was tapped."""
    r = dump(tag + "-scope-probe")
    print("SCOPE PROBE", tag, texts(r), flush=True)
    for lab in labels:
        if exact_nodes(r, lab):
            tap_any([], [lab], tag + "-scope")
            time.sleep(1.5)
            try_tap([], ["OK", "Confirm"], tag + "-scope-ok")
            dump(tag + "-scope-done")
            return True
    for lab in labels:
        if find(r, substr=lab):
            tap_any([], [lab], tag + "-scope-substr")
            time.sleep(1.5)
            try_tap([], ["OK", "Confirm"], tag + "-scope-ok")
            dump(tag + "-scope-done")
            return True
    return False


SCOPE_SELECTED = ["Update the selected occurrence only",
                  "Delete the selected occurrence only",
                  "Selected occurrence only", "This occurrence only",
                  "Only this occurrence", "This event only"]
SCOPE_ALL_FUTURE = ["Update this and all future occurrences",
                    "This and all future occurrences",
                    "This and future occurrences",
                    "All future occurrences"]
SCOPE_ALL = ["Update all occurrences", "All occurrences",
             "All events in the series", "Entire series"]


def set_start_date(tag, day):
    """Editor start-date field -> picker -> target day. Picker opens
    on the current start date (today for a new event, the occurrence
    date when editing); navigate whole months from today (create) --
    caller passes from_today=True only on create."""
    r = dump(tag + "-date-probe")
    print("DATE PROBE", tag, texts(r), flush=True)
    if not try_tap(["start_date", "event_start_date"],
                   ["Start date", "Starts"], tag + "-date-open"):
        # date text node containing a year / month name
        cands = [n for n in nodes(r)
                 if re.search(r"\b(20\d\d|Jan|Feb|Mar|Apr|May|Jun|Jul|"
                              r"Aug|Sep|Oct|Nov|Dec)\b",
                              (n.get("text") or ""))
                 and "EditText" not in n.get("class", "")]
        if not cands:
            raise RuntimeError(f"start-date field not found {tag} "
                               f"ui={texts(r)}")
        tap_node(cands[0]); time.sleep(2)
    r = dump(tag + "-date-picker")
    print("DATE PICKER", tag, texts(r), flush=True)
    today = datetime.date.today()
    diff = (day.year - today.year) * 12 + day.month - today.month
    nav = (["Next month", "Next"] if diff > 0
           else ["Previous month", "Previous", "Prev"])
    for i in range(abs(diff)):
        if not try_tap(["next", "prev", "month_navigation_next",
                        "month_navigation_previous"], nav,
                       f"{tag}-month-nav{i}"):
            print("month nav miss (picker may already show target "
                  "month)", tag, flush=True)
            break
        time.sleep(1)
    dump(tag + "-date-picker-target")
    tap_any([], [str(day.day)], tag + "-pick-day")
    time.sleep(1); dump(tag + "-before-save-date")
    try_tap([], ["OK", "Done", "Set"], tag + "-date-ok")
    time.sleep(1.5); dump(tag + "-after-save-date")


def set_start_time(tag, hhmm):
    """Editor start-time field -> picker -> HH:MM (24h pinned).
    Strategies: exact time text, keyboard/text-input mode with
    hour+minute fields, else raise with picker UI for explore lock."""
    hour, minute = hhmm.split(":")
    r = dump(tag + "-time-probe")
    print("TIME PROBE", tag, hhmm, texts(r), flush=True)
    opened = try_tap(["start_time", "event_start_time"],
                     ["Start time"], tag + "-time-open")
    if not opened:
        cands = [n for n in nodes(r)
                 if re.fullmatch(r"\d{1,2}:\d{2}(\s*[AP]M)?",
                                 (n.get("text") or "").strip())
                 and "EditText" not in n.get("class", "")]
        print("time text cands", tag,
              [(n.get("text"), n.get("bounds")) for n in cands],
              flush=True)
        if not cands:
            raise RuntimeError(f"start-time field not found {tag} "
                               f"ui={texts(r)}")
        tap_node(cands[0]); time.sleep(2)  # first time = start
    r = dump(tag + "-time-picker")
    print("TIME PICKER", tag, texts(r), flush=True)
    if exact_nodes(r, hhmm):
        tap_any([], [hhmm], tag + "-pick-time")
    else:
        # keyboard / text-input mode toggle (Material time picker)
        try_tap(["toggle_mode", "keyboard"],
                ["Switch to text input mode", "Text input mode",
                 "Keyboard"], tag + "-time-kb")
        time.sleep(1.5)
        r = dump(tag + "-time-kb-open")
        print("TIME KB", tag, texts(r), flush=True)
        edits = sorted([n for n in nodes(r)
                        if "EditText" in n.get("class", "")],
                       key=lambda n: center(n)[0])
        if len(edits) >= 2:
            for node, val, name in ((edits[0], hour, "hour"),
                                    (edits[1], minute, "minute")):
                tap_node(node); time.sleep(0.8)
                clear_field(); type_value(val)
                dump(f"{tag}-time-{name}-typed")
            hide_kb()
        elif len(edits) == 1:
            tap_node(edits[0]); time.sleep(0.8)
            clear_field(); type_value(hhmm); hide_kb()
            dump(tag + "-time-typed")
        else:
            raise RuntimeError(
                f"time picker gate {tag}: no exact {hhmm}, no text "
                f"input fields (clock dial only?) ui={texts(r)}")
    dump(tag + "-before-save-time")
    try_tap([], ["OK", "Done", "Set"], tag + "-time-ok")
    time.sleep(1.5); dump(tag + "-after-save-time")


def pick_calendar(tag):
    """Editor calendar selector must be the DAVx5 'Personal' calendar,
    not a local calendar, or nothing reaches the server."""
    r = dump(tag + "-cal-probe")
    print("CAL PROBE", tag, texts(r), flush=True)
    if exact_nodes(r, CAL_DISPLAY):
        print("calendar already", CAL_DISPLAY, flush=True)
        return True
    if try_tap(["calendar", "event_calendar"],
               ["Calendar", "Local calendar", "Local"], tag + "-cal-open"):
        time.sleep(2)
        r = dump(tag + "-cal-list")
        print("CAL LIST", tag, texts(r), flush=True)
        if exact_nodes(r, CAL_DISPLAY) or find(r, substr=CAL_DISPLAY):
            tap_any([], [CAL_DISPLAY], tag + "-cal-pick")
            time.sleep(1.5); dump(tag + "-cal-picked")
            return True
        # DAVx5 account row may carry the calendar name as substring
        rows = [n for n in nodes(r)
                if "10.0.2.2" in (n.get("text") or "")
                or USER in (n.get("text") or "")]
        if rows:
            tap_node(rows[0]); time.sleep(1.5); dump(tag + "-cal-picked2")
            return True
        back(); time.sleep(1)
    print("CAL GATE WARN", tag, CAL_DISPLAY,
          "not selectable (DAVx5 collection synced? permission?) ui=",
          texts(r), flush=True)
    return False


def set_repeat_mon_fri(tag):
    """Repeat row -> Custom/Weekly -> Mon-Fri weekday selection.
    Checked state trusted when exposed; if no checked attr anywhere,
    tap Tue-Fri only (Mon preselected as start weekday is the common
    Simple Calendar behaviour) and log the assumption for explore."""
    r = dump(tag + "-repeat-probe")
    print("REPEAT PROBE", tag, texts(r), flush=True)
    tap_any(["repeat", "repetition"],
            ["No repetition", "Repeat", "Repetition", "Does not repeat",
             "Never"], tag + "-repeat-open")
    time.sleep(2)
    r = dump(tag + "-repeat-options")
    print("REPEAT OPTIONS", tag, texts(r), flush=True)
    # Custom first (weekly alone = same weekday only), else Weekly.
    if not try_tap([], ["Custom", "Custom repetition"], tag + "-repeat-custom"):
        try_tap([], ["Weekly", "Every week"], tag + "-repeat-weekly")
    time.sleep(2)
    r = dump(tag + "-repeat-weekdays")
    print("REPEAT WEEKDAYS", tag, texts(r), flush=True)
    full = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]
    short = ["Mon", "Tue", "Wed", "Thu", "Fri"]
    labels = full if any(exact_nodes(r, x) for x in full) else \
        short if any(exact_nodes(r, x) for x in short) else None
    if labels:
        any_checked = any(n.get("checked") in ("true", "false")
                          for n in nodes(r))
        for i, lab in enumerate(labels):
            hit = exact_nodes(r, lab)
            if not hit:
                # checkbox may be a sibling checkable near the label
                print("weekday label absent", lab, flush=True)
                continue
            node = hit[0]
            ly = center(node)[1]
            near = [n for n in nodes(r)
                    if n.get("checkable") == "true"
                    and abs(center(n)[1] - ly) < 120]
            target = near[0] if near else node
            checked = target.get("checked")
            print("weekday", lab, "checked", checked, flush=True)
            if checked == "true":
                continue
            if checked is None and not any_checked and i == 0:
                print("weekday Mon: no checked state exposed, assuming "
                      "preselected (explore-verify)", flush=True)
                continue
            tap_node(target); time.sleep(1)
            dump(f"{tag}-weekday-{lab}")
    else:
        # single-letter chips M T W T F S S in x order
        chips = [n for n in nodes(r)
                 if (n.get("text") or "").strip() in
                 ("M", "T", "W", "F", "S")]
        chips.sort(key=lambda n: center(n)[0])
        print("weekday chips", [(n.get("text"), n.get("checked"),
                                 n.get("bounds")) for n in chips],
              flush=True)
        if len(chips) >= 7:
            for i, chip in enumerate(chips[:7]):
                want = i < 5
                if (chip.get("checked") == "true") != want:
                    if chip.get("checked") is None and i == 0:
                        print("chip Mon: assuming preselected",
                              flush=True)
                        continue
                    tap_node(chip); time.sleep(1)
        else:
            print("REPEAT GATE WARN no weekday selector found ui=",
                  texts(r), flush=True)
    dump(tag + "-before-save-repeat")
    try_tap([], ["OK", "Done", "Confirm", "Save"], tag + "-repeat-ok")
    time.sleep(2); dump(tag + "-after-save-repeat")
    # a second dialog layer (interval/end) may need its own OK
    try_tap([], ["OK", "Done"], tag + "-repeat-ok2")
    time.sleep(1.5); dump(tag + "-repeat-done")


def _date_variants(day):
    return [day.isoformat(), day.strftime("%d %b"), day.strftime("%b %d"),
            day.strftime("%d.%m"), day.strftime("%m/%d"),
            f"{day.strftime('%a')} {day.day}",
            f"{day.strftime('%A')}"]


def open_occurrence(tag, day, nth_hint):
    """Open the occurrence on `day`. Primary: in-app search for the
    title (results chronological; match by nearby date text, else
    nth_hint-th hit). Fallback: tap title in current list/month view.
    Raises with UI if neither works (explore locks the real route)."""
    ensure_app(tag)
    r = dump(tag + "-open0")
    print("OPEN", tag, day, texts(r), flush=True)
    if try_tap(["search"], ["Search"], tag + "-search-open"):
        time.sleep(2)
        r = dump(tag + "-search")
        print("SEARCH", tag, texts(r), flush=True)
        edits = [n for n in nodes(r) if "EditText" in n.get("class", "")]
        if edits:
            tap_node(edits[0]); time.sleep(0.8)
            clear_field(); type_value(TITLE); time.sleep(3)
        r = dump(tag + "-search-results")
        print("SEARCH RESULTS", tag, day, texts(r), flush=True)
        hits = [n for n in exact_nodes(r, TITLE)
                if "EditText" not in n.get("class", "")
                and center(n)[1] > 300]
        hits.sort(key=lambda n: center(n)[1])
        print("search hits", len(hits),
              [n.get("bounds") for n in hits], flush=True)
        pick = None
        for h in hits:  # date text on same row as the title hit
            hy = center(h)[1]
            row = " ".join((n.get("text") or "") for n in nodes(r)
                           if abs(center(n)[1] - hy) < 140)
            if any(v in row for v in _date_variants(day)):
                pick = h
                print("search pick by date row", row, flush=True)
                break
        if pick is None and len(hits) > nth_hint:
            pick = hits[nth_hint]
            print("search pick by nth_hint", nth_hint, flush=True)
        if pick is not None:
            tap_node(pick); time.sleep(3)
            r = dump(tag + "-opened")
            print("OPENED", tag, day, texts(r), flush=True)
            return r
        back(); time.sleep(1.5)
    # fallback: title visible in current view (list/agenda/month)
    r = dump(tag + "-open-fallback")
    hits = [n for n in exact_nodes(r, TITLE)
            if "EditText" not in n.get("class", "")]
    print("fallback hits", len(hits), texts(r), flush=True)
    if len(hits) > nth_hint:
        tap_node(hits[nth_hint]); time.sleep(3)
        r = dump(tag + "-opened-fallback")
        print("OPENED FALLBACK", tag, day, texts(r), flush=True)
        return r
    raise RuntimeError(f"open occurrence gate {tag} day={day} "
                       f"nth={nth_hint} ui={texts(r)}")


def _save_editor(tag):
    dump(tag + "-before-save")
    tap_any(["save", "done", "action_save"], ["Save", "Done"],
            tag + "-save")
    time.sleep(3); dump(tag + "-after-save")


def create_series(tag):
    ensure_app(tag)
    tap_any(["fab", "add", "new_event"],
            ["New event", "Create event", "Add event", "+"],
            tag + "-new")
    time.sleep(2)
    r = dump(tag + "-editor")
    print("EDITOR", tag, texts(r), flush=True)
    # event-type picker (Event/Task/...) if shown
    if exact_nodes(r, "Event") and not exact_nodes(r, "Title"):
        try_tap([], ["Event"], tag + "-type-event"); time.sleep(2)
        dump(tag + "-editor2")
    set_field(["title", "event_title"], ["Title", "Event title"], TITLE,
              tag + "-title")
    hide_kb()
    pick_calendar(tag + "-create")
    set_start_date(tag + "-create", MON)
    set_start_time(tag + "-create", "14:00")
    set_repeat_mon_fri(tag + "-create")
    dump(tag + "-editor-filled")
    _save_editor(tag + "-create")
    # scope dialog should not appear on create; log if it does
    if choose_scope(tag + "-create", SCOPE_ALL_FUTURE + SCOPE_ALL):
        print("WARN scope dialog on create (unexpected)", flush=True)


def edit_occurrence(tag, day, nth_hint, hhmm, scope_labels):
    open_occurrence(tag, day, nth_hint)
    r = dump(tag + "-detail")
    print("DETAIL", tag, day, texts(r), flush=True)
    # already in editor? (search tap may open editor directly)
    if not (exact_nodes(r, "Title") or find(r, rid="title")):
        if not try_tap(["edit", "action_edit"], ["Edit"],
                       tag + "-edit-open"):
            tap_any(["more", "overflow"], ["More options"],
                    tag + "-menu")
            time.sleep(1.5); dump(tag + "-menu-open")
            tap_any([], ["Edit"], tag + "-edit-open2")
        time.sleep(2); dump(tag + "-editor")
    # scope may be asked on entering the editor OR on save: handle both
    scoped = choose_scope(tag + "-pre", scope_labels)
    set_start_time(tag, hhmm)
    _save_editor(tag)
    if not scoped:
        scoped = choose_scope(tag + "-post", scope_labels)
    print("edit_occurrence scoped", tag, scoped, flush=True)
    if not scoped:
        print("WARN no scope dialog seen for", tag,
              "(single-occurrence edit? explore-verify)", flush=True)
    time.sleep(2); dump(tag + "-edit-done")
    return scoped


def delete_occurrence(tag, day, nth_hint):
    open_occurrence(tag, day, nth_hint)
    r = dump(tag + "-detail")
    print("DELETE DETAIL", tag, day, texts(r), flush=True)
    if not try_tap(["delete", "action_delete"], ["Delete"],
                   tag + "-delete-open"):
        tap_any(["more", "overflow"], ["More options"], tag + "-menu")
        time.sleep(1.5); dump(tag + "-menu-open")
        tap_any([], ["Delete"], tag + "-delete-open2")
    time.sleep(2)
    # scope + confirm in either order, up to 3 rounds
    scoped = False
    for i in range(3):
        if choose_scope(f"{tag}-del{i}", SCOPE_SELECTED):
            scoped = True
        r = dump(f"{tag}-del-confirm{i}")
        print("DELETE CONFIRM", tag, i, texts(r), flush=True)
        if exact_nodes(r, "OK") or exact_nodes(r, "Delete"):
            # only confirm if a dialog (not the detail screen) is up
            if scoped or find(r, substr="selected occurrence") \
                    or find(r, substr="Delete event") \
                    or find(r, substr="Are you sure"):
                try_tap([], ["OK", "Delete"], f"{tag}-del-ok{i}")
                time.sleep(2)
                continue
        break
    print("delete_occurrence scoped", tag, scoped, flush=True)
    if not scoped:
        print("WARN no selected-only scope dialog on delete", tag,
              flush=True)
    dump(tag + "-delete-done")
    return scoped


def do_task(tag, second=False):
    create_series(tag)
    sync_poll(tag + "-post-create",
              want={"occurrences":
                    "Mon 14:00 Tue 14:00 Wed 14:00 Thu 14:00 Fri 14:00"})
    # Tue -> 17:00 selected-only (search nth: Mon0 Tue1 Wed2 Thu3 Fri4)
    edit_occurrence(tag + "-tue", TUE, 1, "17:00", SCOPE_SELECTED)
    sync_poll(tag + "-post-tue",
              want={"occurrences":
                    "Mon 14:00 Tue 17:00 Wed 14:00 Thu 14:00 Fri 14:00"})
    # Wed deleted selected-only (nth still 2: Mon Tue17 Wed Thu Fri)
    delete_occurrence(tag + "-wed", WED, 2)
    sync_poll(tag + "-post-wed",
              want={"occurrences":
                    "Mon 14:00 Tue 17:00 Thu 14:00 Fri 14:00"})
    if second:
        # SECOND ROUTE: Thu occurrence (nth 2 now: Mon Tue17 Thu Fri),
        # 'Update all occurrences' scope. Fallback Thu all/future is
        # a legitimate route difference (Mon stays 14:00), NOT bug
        # evidence: log loudly for parent judgement.
        scoped = edit_occurrence(tag + "-series2", THU, 2, "16:00",
                                 SCOPE_ALL)
        if not scoped:
            print("SECOND-ROUTE FALLBACK: no all-occurrences scope "
                  "from Thu; state may legitimately keep Mon 14:00",
                  flush=True)
    else:
        # PRIMARY: Mon (first/master) occurrence, all/future scope.
        # Anchoring anywhere else splits the series / leaves Mon
        # 14:00 and must not be scored against RIGHT (ledger §1.6).
        edit_occurrence(tag + "-series", MON, 0, "16:00",
                        SCOPE_ALL_FUTURE + SCOPE_ALL)
    # final bounded poll until a verdict-shaped state or timeout
    state = None
    for i in range(8):
        state = sync_poll(f"{tag}-final{i}", tries=1)
        print("final poll", tag, i, state, flush=True)
        if state in (RIGHT, WRONG):
            break
        time.sleep(8)
    return state


def arm(apk, tag, second=False):
    before = seed(); print(tag, "before", before, flush=True)
    pin_tz()
    setup_davx5(tag, APP_URL + "/remote.php/dav",
                collections=[CAL_DISPLAY])
    pkg = install_discover(apk, tag, PKG)
    for perm in ("READ_CALENDAR", "WRITE_CALENDAR", "READ_CONTACTS",
                 "WRITE_CONTACTS", "POST_NOTIFICATIONS", "GET_ACCOUNTS"):
        adb("shell", "pm", "grant", pkg,
            f"android.permission.{perm}")
    pin_tz()
    launch(pkg, tag); time.sleep(3)
    r = dump(tag + "-ready")
    r = dismiss_dialogs(r, tag)
    print("READY", tag, texts(r), flush=True)
    # first-run onboarding: skip/continue/next exact labels only
    for i in range(4):
        acted = False
        for lab in ("Skip", "Continue", "Next", "Get started", "OK"):
            if exact_nodes(r, lab) and not find(r, substr=TITLE):
                try_tap([], [lab], f"{tag}-onboard{i}")
                time.sleep(2); acted = True; break
        if not acted:
            break
        r = dump(f"{tag}-onboard-done{i}")
        print("ONBOARD", tag, i, texts(r), flush=True)
    do_task(tag, second=second)
    time.sleep(3)
    after = get(); print(tag, "after", after, flush=True)
    return {"tag": tag, "before": before, "after": after}


if __name__ == "__main__":
    run_main(arm)
