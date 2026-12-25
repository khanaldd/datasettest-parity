#!/usr/bin/env python3
"""simplecalendar-571 prove. Bug (4.1.3): create Event A in Green
CalDAV calendar, Event B in Red, edit A (editor shows Green), save
unchanged -> A moves to Red on server. Root cause: saveEvent source
= "CALDAV-${config.lastUsedCaldavCalendarId}" (last actively entered
= Red). Fix 7a618de2 in 4.2.0: source = "CALDAV-$mEventCalendarId"
(event's own Green) -- that fully fixes the SERVER-data move.
6a783df2 in 5.1.0 only also fixes local eventType derivation, so
5.0.1 already saves to Green on server; pair is therefore
4.1.3 -> 4.2.0 (gate in pack bug.md, decided from fix commits).
Right (fixed/website): Event A in Green. Wrong (buggy): Red.
CalDAV GET readback of Green/Red collections. Companion DAVx5
4.4.3.2-ose cleartext to http://10.0.2.2:10301, NC 31.0.8.
Second route = buggy, open Event A from simple event list view
instead of search, edit, save unchanged.
Every screen dumped (png+xml): explore-tolerant. Made-up account."""
import json, os, sys, time
sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa: F401,F403
from nc_common import (nc_client, enable_app, mkcalendar, all_ics,
                       delete_matching, occ)
from davx5_common import setup_davx5, davx5_sync

PORT, PKG = 10301, "com.simplemobiletools.calendar"
BASE, APP_URL = f"http://127.0.0.1:{PORT}", f"http://10.0.2.2:{PORT}"
CALS = [("green", "Green"), ("red", "Red")]
RIGHT = {"event_a_calendar": "Green"}
WRONG = {"event_a_calendar": "Red"}
EVID = os.environ.get("EVIDENCE_DIR", "evidence")


def get():
    cu = nc_client(PORT)
    found = {}
    raw = []
    for cal, href, ics in all_ics(cu, USER, [c for c, _ in CALS]):
        for title in ("Event A", "Event B"):
            if f"SUMMARY:{title}" in ics or f"SUMMARY;VALUE=TEXT:{title}" in ics:
                disp = dict(CALS)[cal]
                found.setdefault(title, []).append(disp)
                raw.append({"title": title, "calendar": disp,
                            "href": href, "ics": ics})
    a = found.get("Event A", [])
    state = {"event_a_calendar": a[0] if len(a) == 1 else
             ("both" if len(a) > 1 else None)}
    print("simplecalendar571 state", state, "found", found, flush=True)
    try:
        os.makedirs(EVID, exist_ok=True)
        json.dump({"state": state, "found": found, "raw": raw},
                  open(f"{EVID}/simplecalendar571-state.json", "w"),
                  indent=2)
    except Exception as e:
        print("state evidence write miss", e, flush=True)
    return state


def seed():
    c = nc_client(PORT)
    if not enable_app(c, "calendar"):
        # appstore flake (explore 51719269917 enable FAILED but seed
        # continued); occ fallback so website arm has Calendar app.
        print("enable_app failed, occ fallback", flush=True)
        occ(PORT, "app:install", "calendar")
        occ(PORT, "app:enable", "calendar")
    occ(PORT, "config:system:set", "trusted_domains", "2",
        "--value=10.0.2.2")
    occ(PORT, "config:system:set", "trusted_domains", "3",
        "--value=127.0.0.1")
    print("occ user timezone UTC",
          occ(PORT, "user:setting", USER, "core", "timezone", "UTC"),
          flush=True)
    for name, disp in CALS:
        mkcalendar(c, USER, name, disp, components="VEVENT")
    delete_matching(c, USER, [c for c, _ in CALS], "Event A")
    delete_matching(c, USER, [c for c, _ in CALS], "Event B")
    return get()


def pin_tz():
    adb("shell", "setprop", "persist.sys.timezone", "UTC")
    adb("shell", "settings", "put", "global", "time_zone", "UTC")
    adb("shell", "service", "call", "alarm", "3", "s16", "UTC")
    adb("shell", "settings", "put", "system", "time_12_24", "24")


def ensure_app(tag):
    r = dump(tag + "-ensure")
    # DAVx5 foreground shows CalDAV/CardDAV tabs, no calendar_fab
    # (explore 51719269917: post-a sync left DAVx5 up, create B
    # hunted New Event there). Relaunch unless app UI present.
    if not find(r, rid="calendar_fab") and \
            not find(r, rid="event_title"):
        print("ensure_app: app not foreground, relaunch ui=",
              texts(r)[:6], flush=True)
        launch(PKG, tag + "-relaunch")
        for i in range(4):
            r = dump(f"{tag}-relaunch-wait{i}")
            if find(r, rid="calendar_fab") or find(r, rid="event_title"):
                break
            time.sleep(3)
    return dump(tag + "-app")


def sync_poll(tag, want=None, tries=6):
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
              flush=True)
    ensure_app(tag + "-back")
    return state


def enable_caldav(tag):
    """Settings -> CalDAV sync -> select Green+Red -> OK -> back.
    Setup step (not part of the counted journey)."""
    r = dump(tag + "-main")
    print("MAIN", tag, texts(r), flush=True)
    if not try_tap(["more", "overflow"], ["More options"],
                   tag + "-overflow"):
        # top-right corner tap fallback (toolbar overflow icon)
        adb("shell", "input", "tap", "1000", "150"); time.sleep(2)
    r = dump(tag + "-menu")
    print("MENU", tag, texts(r), flush=True)
    tap_any(["settings"], ["Settings"], tag + "-settings")
    time.sleep(2)
    # scroll until CalDAV sync row visible
    for i in range(8):
        r = dump(f"{tag}-settings{i}")
        print("SETTINGS", tag, i, texts(r), flush=True)
        if exact_nodes(r, "CalDAV sync") or find(r, rid="settings_caldav_sync"):
            break
        swipe("up", f"{tag}-settings-scroll{i}")
    tap_any(["settings_caldav_sync_holder", "settings_caldav_sync"],
            ["CalDAV sync"], tag + "-caldav-toggle")
    time.sleep(2)
    r = dump(tag + "-select-calendars")
    r = dismiss_dialogs(r, tag)
    print("SELECT CALENDARS", tag, texts(r), flush=True)
    for disp in ("Green", "Red"):
        r = dump(f"{tag}-sel-{disp}")
        # SwitchCompat label is "Green OFF"/"Green ON" (explore
        # 51716737449), not exact "Green".
        hit = exact_nodes(r, disp) or [n for n in nodes(r)
                if (n.get("text") or "").startswith(disp + " ")]
        if not hit:
            raise RuntimeError(f"caldav select gate: {disp} absent "
                               f"ui={texts(r)}")
        node = hit[0]
        print("calendar switch", disp, "checked",
              node.get("checked"), node.get("bounds"), flush=True)
        if node.get("checked") != "true":
            tap_node(node); time.sleep(1.5)
            dump(f"{tag}-sel-{disp}-tapped")
    tap_any([], ["OK"], tag + "-select-ok")
    time.sleep(4)
    r = dump(tag + "-settings-after")
    print("SETTINGS AFTER", tag, texts(r), flush=True)
    back(); time.sleep(2)
    r = dump(tag + "-back-main")
    print("BACK MAIN", tag, texts(r), flush=True)


def pick_calendar(tag, disp):
    """Editor calendar holder -> radio '<disp> (<account>)'."""
    for i in range(6):
        r = dump(f"{tag}-cal-probe{i}")
        print("CAL PROBE", tag, i, texts(r), flush=True)
        if find(r, rid="event_caldav_calendar_holder") or \
                find(r, rid="event_caldav_calendar_name"):
            break
        swipe("up", f"{tag}-cal-scroll{i}")
    else:
        raise RuntimeError(f"calendar holder gate {tag} ui={texts(r)}")
    # already showing target? Still tap+select: actively entering the
    # calendar is what sets lastUsedCaldavCalendarId (report journey).
    tap_any(["event_caldav_calendar_holder",
             "event_caldav_calendar_name"], [], tag + "-cal-open")
    time.sleep(2)
    r = dump(tag + "-cal-list")
    print("CAL LIST", tag, texts(r), flush=True)
    cands = [n for n in nodes(r)
             if (n.get("text") or "").startswith(disp + " (")]
    if not cands:
        cands = exact_nodes(r, disp)
    if not cands:
        raise RuntimeError(f"calendar radio gate {tag} {disp} "
                           f"ui={texts(r)}")
    tap_node(cands[0]); time.sleep(2)
    r = dump(tag + "-cal-picked")
    print("CAL PICKED", tag, disp, texts(r), flush=True)
    shown = [n.get("text") for n in find(r, rid="event_caldav_calendar_name")]
    print("calendar name shown", tag, shown, flush=True)
    if shown and disp not in shown[0]:
        raise RuntimeError(f"calendar pick verify {tag}: shown={shown} "
                           f"want {disp}")


def save_editor(tag):
    dump(tag + "-before-save")
    tap_any(["save"], ["Save"], tag + "-save")
    time.sleep(3)
    r = dump(tag + "-after-save")
    print("AFTER SAVE", tag, texts(r), flush=True)


def create_event(tag, title, disp):
    ensure_app(tag)
    tap_any(["calendar_fab", "fab"], ["New Event", "New event"],
            tag + "-new")
    time.sleep(2)
    r = dump(tag + "-editor")
    print("EDITOR", tag, title, texts(r), flush=True)
    set_field(["event_title", "title"], ["Title"], title, tag + "-title")
    hide_kb(); time.sleep(1)
    pick_calendar(tag, disp)
    save_editor(tag)


def open_event_a(tag, second=False):
    ensure_app(tag)
    if second:
        # SECOND ROUTE: open Event A from a calendar view (not
        # search). Simple event list showed only Event B (explore-
        # second 51725712137: same-slot A absent from list), so try
        # list, then Daily, then Weekly, then Monthly day cell.
        def try_view(label, slug):
            if not try_tap(["change_view"], ["Change view"],
                           tag + f"-cv-{slug}"):
                adb("shell", "input", "tap", "910", "200")
                time.sleep(2)
            r = dump(tag + f"-view-menu-{slug}")
            print("VIEW MENU", tag, slug, texts(r), flush=True)
            tap_any([], [label], tag + f"-view-{slug}")
            time.sleep(3)
            for i in range(3):
                r = dump(tag + f"-{slug}{i}")
                print("VIEW", tag, slug, i, texts(r), flush=True)
                hit = [n for n in exact_nodes(r, "Event A")
                       if center(n)[1] > 300]
                if hit:
                    tap_node(hit[0]); time.sleep(3)
                    r = dump(tag + f"-opened-{slug}")
                    print("OPENED", tag, slug, texts(r), flush=True)
                    return r
                if i == 0:
                    swipe("up", tag + f"-{slug}-scroll")
                elif i == 1:
                    swipe("down", tag + f"-{slug}-scrollback")
            return None
        for label, slug in [("Simple event list", "list"),
                            ("Daily view", "daily"),
                            ("Weekly view", "weekly")]:
            try:
                r = try_view(label, slug)
            except Exception as e:
                print("SECOND-ROUTE", slug, "failed:", e, flush=True)
                r = None
            if r is not None:
                print("SECOND-ROUTE opened via", slug, flush=True)
                return r
            ensure_app(tag + f"-after-{slug}")
        # Monthly: tap today's date cell, then Event A in day list.
        try:
            r = try_view("Monthly view", "monthly")
            if r is not None:
                print("SECOND-ROUTE opened via monthly", flush=True)
                return r
            import datetime
            day = str(datetime.datetime.now(
                datetime.timezone.utc).day)
            r = dump(tag + "-monthly-cells")
            cells = [n for n in exact_nodes(r, day)
                     if center(n)[1] > 300]
            print("MONTHLY day cells", day,
                  [(n.get("bounds")) for n in cells], flush=True)
            for c in cells:
                tap_node(c); time.sleep(3)
                r = dump(tag + "-monthly-day")
                print("MONTHLY DAY", texts(r), flush=True)
                hit = [n for n in exact_nodes(r, "Event A")
                       if center(n)[1] > 300]
                if hit:
                    tap_node(hit[0]); time.sleep(3)
                    r = dump(tag + "-opened-monthly-day")
                    print("OPENED monthly-day", texts(r), flush=True)
                    return r
                back(); time.sleep(2)
        except Exception as e:
            print("SECOND-ROUTE monthly failed:", e, flush=True)
        print("SECOND-ROUTE all views failed, fallback search "
              "(monthly view first)", flush=True)
        ensure_app(tag + "-fallback")
    # PRIMARY: search -> Event A -> tap result.
    if not try_tap(["search"], ["Search"], tag + "-search-open"):
        adb("shell", "input", "tap", "560", "150"); time.sleep(2)
    r = dump(tag + "-search")
    print("SEARCH", tag, texts(r), flush=True)
    # Search field is AutoCompleteTextView rid search_src_text, NOT
    # an EditText class (explore 51721020963: typing was skipped,
    # placeholder remained, search gate fired).
    for attempt in range(3):
        edits = find(r, rid="search_src_text") or \
            [n for n in nodes(r) if "EditText" in n.get("class", "")
             or "AutoCompleteTextView" in n.get("class", "")]
        if not edits:
            raise RuntimeError(f"search field gate {tag} ui={texts(r)}")
        tap_node(edits[0]); time.sleep(0.8)
        if attempt:
            clear_field()
        type_value("Event A"); time.sleep(3)
        r = dump(f"{tag}-search-typed{attempt}")
        vals = [(n.get("text") or "") for n in nodes(r)]
        print("SEARCH TYPED", tag, attempt, vals, flush=True)
        if any("Event A" in v for v in vals):
            break
    r = dump(tag + "-search-results")
    print("SEARCH RESULTS", tag, texts(r), flush=True)
    hits = [n for n in exact_nodes(r, "Event A")
            if "EditText" not in n.get("class", "")
            and center(n)[1] > 300]
    if not hits:
        raise RuntimeError(f"search gate {tag}: Event A absent "
                           f"ui={texts(r)}")
    tap_node(hits[0]); time.sleep(3)
    r = dump(tag + "-opened")
    print("OPENED", tag, texts(r), flush=True)
    return r


def edit_a_save_unchanged(tag, second=False):
    r = open_event_a(tag, second=second)
    # Already in editor? (title field present) else detail -> Edit.
    if not find(r, rid="event_title"):
        if not try_tap(["edit", "action_edit"], ["Edit"],
                       tag + "-edit-open"):
            # detail dialog may need a tap on the event / overflow
            if not try_tap(["more", "overflow"], ["More options"],
                           tag + "-menu"):
                raise RuntimeError(f"edit gate {tag} ui={texts(r)}")
            time.sleep(1.5); dump(tag + "-menu-open")
            tap_any([], ["Edit"], tag + "-edit-open2")
        time.sleep(2)
        r = dump(tag + "-editor")
        print("EDIT EDITOR", tag, texts(r), flush=True)
    # Scroll to calendar field, verify it shows Green, DO NOT tap it
    # (tapping/re-selecting is the reporter's workaround), scroll
    # back to top, save unchanged.
    shown = None
    for i in range(6):
        r = dump(f"{tag}-edit-cal-probe{i}")
        names = [n.get("text") for n in
                 find(r, rid="event_caldav_calendar_name")]
        print("EDIT CAL PROBE", tag, i, names, texts(r), flush=True)
        if names:
            shown = names[0]
            break
        swipe("up", f"{tag}-edit-scroll{i}")
    print("edit shows calendar", tag, shown, flush=True)
    if shown is not None and "Green" not in shown:
        print("WARN edit calendar shows", shown, "not Green",
              flush=True)
    for i in range(3):
        swipe("down", f"{tag}-edit-scrollback{i}")
    save_editor(tag + "-edit")


def do_task(tag, second=False):
    create_event(tag + "-a", "Event A", "Green")
    sync_poll(tag + "-post-a", want=RIGHT)
    create_event(tag + "-b", "Event B", "Red")
    sync_poll(tag + "-post-b", want=RIGHT)
    edit_a_save_unchanged(tag + "-edit-a", second=second)
    state = None
    for i in range(8):
        state = sync_poll(f"{tag}-final{i}", tries=1)
        print("final poll", tag, i, state, flush=True)
        if state in (RIGHT, WRONG):
            # one more sync+read to confirm stable (delete+recreate
            # can transiently show both/absent)
            state2 = sync_poll(f"{tag}-final-confirm{i}", tries=1)
            print("final confirm", tag, state2, flush=True)
            if state2 == state:
                break
            state = state2
        time.sleep(8)
    return state


def arm(apk, tag, second=False):
    before = seed(); print(tag, "before", before, flush=True)
    pin_tz()
    setup_davx5(tag, APP_URL + "/remote.php/dav",
                collections=["Green", "Red"])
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
    enable_caldav(tag)
    do_task(tag, second=second)
    time.sleep(3)
    after = get(); print(tag, "after", after, flush=True)
    return {"tag": tag, "before": before, "after": after}


if __name__ == "__main__":
    if os.environ.get("MODE") == "explore-second":
        # Pre-full check of the second route only (list view open).
        res = [arm(os.environ["BUGGY_APK"], "explore-second",
                   second=True)]
        json.dump(res, open(os.path.join(EVID, "app-results.json"),
                            "w"), indent=2)
        print(json.dumps(res, indent=2))
    else:
        run_main(arm)
