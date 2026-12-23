#!/usr/bin/env python3
"""tempus-800 prove harness (LOCAL PREP ONLY, not run).
Bug: Tempus 4.25.5 playlist edit sends whole list as songIdToAdd, so edited
playlist appends (removed track retained, others duplicated, 7 entries).
Fixed 4.26.1 + Navidrome web: exactly [Track1, Track3, Track2], renamed.
Seed: Navidrome admin + 4 fixture tracks, no playlist (app creates it).
Explore-first dumps; drag-reorder via row bounds long-press swipe."""
import os, sys, time
sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa: F401,F403
from tempus_common import Navidrome, TRACKS

PORT, PKG = 12201, "com.eddyizm.tempus"
ND = Navidrome(PORT, "tempus-800")
NAMES = ["Parity Edit 800", "Parity Edit 800 Renamed"]

def seed():
    ND.seed_base()
    ND.delete_playlists(NAMES)
    return get()

def get():
    p = ND.find_playlist(NAMES)
    if not p:
        return {"name": None, "tracks": []}
    pl, titles = ND.playlist_detail(p.get("id"))
    return {"name": pl.get("name") or p.get("name"), "tracks": titles}

def wait_get(timeout=40):
    t0 = time.time()
    while time.time() - t0 < timeout:
        g = get()
        if g["name"] == NAMES[1] and g["tracks"]:
            return g
        time.sleep(2)
    return get()

def setup_account(tag):
    """51302781721: Add opens Add-server dialog with rids server_name/
    username/password/server_text_view(Server URL)/local/low_security.
    Generic setup put URL in server_name, Server URL empty, Save never
    tapped. Fill by rid, check Low security, tap Save (button1)."""
    r = dump(tag + "-setup0"); print("SETUP UI", texts(r), flush=True)
    r = dismiss_dialogs(r, tag)
    if not find(r, rid="server_text_view"):
        tap_any(["action_add"], ["Add", "Add server"], tag + "-add"); time.sleep(2)
        r = dump(tag + "-dialog"); print("TEMPUS DIALOG", texts(r), flush=True)
        r = dismiss_dialogs(r, tag)
    set_field_by_rid("server_name_text_view", "parity", tag + "-name")
    set_field_by_rid("username_text_view", USER, tag + "-user")
    set_field_by_rid("password_text_view", PASS, tag + "-pass")
    set_field_by_rid("server_text_view", ND.app_url, tag + "-server")
    hide_kb()
    r = dump(tag + "-filled"); print("TEMPUS FILLED", texts(r), flush=True)
    low = find(r, rid="low_security_checkbox")
    if low and low[0].get("checked") != "true":
        tap_node(low[0]); time.sleep(1); dump(tag + "-lowsec")
    tap_any(["button1"], ["Save"], tag + "-save"); time.sleep(7)
    r = dump(tag + "-after-setup"); print("AFTER SETUP", texts(r), flush=True)
    r = dismiss_dialogs(r, tag); print("AFTER SETUP2", texts(r), flush=True)
    if find(r, rid="server_text_view"):
        raise RuntimeError(f"tempus setup gate: still on Add server dialog ui={texts(r)}")
    # select the saved server row if list shown
    if find(r, substr="parity") and not find(r, substr="Playlists"):
        try_tap([], ["parity"], tag + "-pick-server"); time.sleep(5)
        r = dump(tag + "-server-open"); print("TEMPUS SERVER OPEN", texts(r), flush=True)
        dismiss_dialogs(r, tag)

def drag_track_above(moving, target, tag):
    r = dump(tag + "-drag-probe"); print("DRAG UI", texts(r), flush=True)
    fm, ft = find(r, substr=moving), find(r, substr=target)
    if not fm or not ft:
        raise RuntimeError(f"drag rows not found {moving}/{target} ui={texts(r)}")
    x1, y1 = center(fm[0]); x2, y2 = center(ft[0])
    # Long-press then drag to just above target row (handle may be at right edge;
    # try row centre first, explore dump shows handles for locking).
    adb("shell", "input", "swipe", str(x1), str(y1), str(x2), str(max(y2 - 40, 0)), "1200")
    time.sleep(1.5); dump(tag + "-drag-after")

def remove_track(title, tag):
    r = dump(tag + "-remove-probe"); print("REMOVE UI", texts(r), flush=True)
    # Remove icon on same row as title, else overflow menu on the row.
    rows = [n for n in nodes(r) if title.lower() in (n.get("text", "")).lower()]
    if rows:
        ly = center(rows[0])[1]
        icons = [n for n in nodes(r) if any(k in (n.get("content-desc", "") + n.get("resource-id", "")).lower()
                 for k in ("remove", "delete", "close", "minus"))
                 and abs(center(n)[1] - ly) < 120]
        if icons:
            tap_node(icons[0]); time.sleep(1.2); dump(tag + "-removed"); return
    long_press_text(title, tag + "-longpress")
    tap_any([], ["Remove", "Delete", "Remove from playlist"], tag + "-remove-pick")

def do_task(tag, second=False):
    r = dump(tag + "-task0")
    dismiss_dialogs(r, tag)  # battery dialog may reappear after login
    dump(tag + "-task0b")
    for i in range(4):
        r = dump(tag + f"-home{i}")
        if exact_nodes(r, "Playlists"): break
        adb("shell", "input", "tap", "540", "2230"); time.sleep(2)
        r = dump(tag + "-library-open"); print("TEMPUS LIBRARY", texts(r), flush=True)
    # 51344887147: Music Library is an artist index, no Playlists.
    # Playlists section is further down the Library page itself.
    for i in range(10):
        if exact_nodes(dump(tag + f"-libscroll{i}"), "Playlists"): break
        # Artists carousel traps center swipes; swipe right edge.
        adb("shell", "input", "swipe", "1040", "1900", "1040", "450", "800"); time.sleep(1.5)
    if not exact_nodes(dump(tag + "-lib-end"), "Playlists"):
        try_tap([], ["Home"], tag + "-go-home0"); time.sleep(2)
        if try_tap([], ["Reorganize"], tag + "-reorganize"):
            time.sleep(2); r = dump(tag + "-reorganize-ui"); print("TEMPUS REORG", texts(r), flush=True)
            for i in range(8):
                if exact_nodes(dump(tag + f"-reorgscroll{i}"), "Playlists"): break
                adb("shell", "input", "swipe", "540", "1900", "540", "600", "700"); time.sleep(1.2)
            try_tap([], ["Playlists"], tag + "-reorg-playlists"); time.sleep(1)
            try_tap([], ["Done", "Save", "OK"], tag + "-reorg-done"); time.sleep(2)
            dump(tag + "-after-reorg")
        try_tap([], ["Home"], tag + "-go-home"); time.sleep(2)
        for i in range(6):
            if exact_nodes(dump(tag + f"-homescroll{i}"), "Playlists"): break
            adb("shell", "input", "swipe", "1040", "1900", "1040", "450", "800"); time.sleep(1.5)
    tap_any([], ["Playlists"], tag + "-playlists")
    time.sleep(2); dump(tag + "-playlists-list")
    tap_any(["fab", "add", "create"], ["New playlist", "Create playlist", "Add", "+"],
            tag + "-new")
    time.sleep(1.5)
    set_field(["name", "title"], ["Name", "Playlist name", "Title"], NAMES[0], tag + "-name")
    if try_tap([], ["Add tracks", "Add songs", "Add"], tag + "-add-tracks"):
        time.sleep(2); dump(tag + "-track-picker")
        for t in TRACKS:
            tap_any([], [t], tag + f"-pick-{t[-1]}")
            time.sleep(0.8)
        try_tap([], ["Done", "Save", "Add", "OK"], tag + "-picker-done")
    else:
        tap_any([], ["Create", "Save", "OK", "Done"], tag + "-create")
        time.sleep(2)
        tap_any([], [NAMES[0]], tag + "-open-created")
        time.sleep(2)
        tap_any([], ["Add tracks", "Add songs", "Add"], tag + "-add-tracks2")
        time.sleep(2)
        for t in TRACKS:
            tap_any([], [t], tag + f"-pick-{t[-1]}")
            time.sleep(0.8)
        try_tap([], ["Done", "Save", "Add", "OK"], tag + "-picker-done")
    time.sleep(2); dump(tag + "-created")
    back(); time.sleep(1)
    tap_any([], ["Playlists"], tag + "-playlists2")
    time.sleep(2); dump(tag + "-list-before-edit")
    if second:
        # Alt route: open playlist, edit from inside.
        tap_any([], [NAMES[0]], tag + "-open")
        time.sleep(2)
        if not try_tap([], ["Edit", "Edit playlist", "Edit details"], tag + "-edit-inside"):
            tap_any([], ["More options"], tag + "-overflow")
            tap_any([], ["Edit", "Edit playlist", "Edit details"], tag + "-edit-menu")
    else:
        # Report route: overflow on playlist in the list.
        r = dump(tag + "-overflow-probe")
        rows = [n for n in nodes(r) if NAMES[0].lower() in n.get("text", "").lower()]
        done = False
        if rows:
            ly = center(rows[0])[1]
            icons = [n for n in nodes(r) if "more" in (n.get("content-desc", "") + n.get("resource-id", "")).lower()
                     and abs(center(n)[1] - ly) < 120]
            if icons:
                tap_node(icons[0]); done = True
        if not done:
            long_press_text(NAMES[0], tag + "-longpress")
        time.sleep(1.2); dump(tag + "-edit-menu")
        tap_any([], ["Edit", "Edit playlist", "Edit details"], tag + "-edit")
    time.sleep(2); dump(tag + "-editor")
    set_field(["name", "title"], ["Name", "Playlist name", "Title"], NAMES[1], tag + "-rename")
    remove_track(TRACKS[3], tag + "-remove4")
    drag_track_above(TRACKS[2], TRACKS[1], tag + "-drag3")
    back(); dump(tag + "-before-save")
    tap_any(["save", "done"], ["Save", "Done", "OK"], tag + "-save")
    time.sleep(4); dump(tag + "-after-save")

def arm(apk, tag, second=False):
    before = seed(); print(tag, "before", before, flush=True)
    install(PKG, apk); launch(PKG, tag); setup_account(tag); do_task(tag, second=second)
    after = wait_get(); print(tag, "after", after, flush=True)
    return {"tag": tag, "before": before, "after": after}

if __name__ == "__main__":
    run_main(arm)
