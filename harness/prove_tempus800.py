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
    resp = ND.subsonic("createPlaylist.view", name=NAMES[0], songId=ND.song_ids[TRACKS[0]])
    pid = (resp.get("playlist") or {}).get("id")
    if not pid:
        found = ND.find_playlist([NAMES[0]]); pid = found.get("id") if found else None
    for tr in TRACKS[1:]:
        print("seed add", tr, ND.subsonic("updatePlaylist.view", playlistId=pid,
              songIdToAdd=ND.song_ids[tr]).get("status"), flush=True)
    print("seeded playlist", get(), flush=True)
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
    for i in range(4):
        r = dump(tag + f"-setup0-{i}"); print("SETUP UI", texts(r), flush=True)
        if exact_nodes(r, "Wait"):
            try_tap([], ["Wait"], tag + "-anr-wait"); time.sleep(8); continue
        break
    r = dump(tag + "-setup0")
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
    dest = y2 + 80 if y2 > y1 else max(y2 - 80, 0)
    adb("shell", "input", "swipe", "900", str(y1), "900", str(y1), "900")
    adb("shell", "input", "draganddrop", "900", str(y1), "900", str(dest), "3000")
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
    rows = [n for n in nodes(r) if title.lower() in (n.get("text", "")).lower()]
    if rows:
        ly = center(rows[0])[1]
        adb("shell", "input", "swipe", "800", str(ly), "200", str(ly), "600"); time.sleep(1.5)
        r = dump(tag + "-swiped"); print("REMOVE SWIPED", texts(r), flush=True)
        if not exact_nodes(r, title):
            return
        try_tap([], ["Remove", "Delete"], tag + "-swipe-remove"); time.sleep(1)
        if not exact_nodes(dump(tag + "-swipe-check"), title):
            return
    long_press_text(title, tag + "-longpress")
    tap_any([], ["Remove", "Delete", "Remove from playlist"], tag + "-remove-pick")

def do_task(tag, second=False):
    r = dump(tag + "-task0"); dismiss_dialogs(r, tag); time.sleep(2)
    # Library page sections (seeded playlist may surface Playlists)
    adb("shell", "input", "tap", "540", "2230"); time.sleep(2)
    opened = False
    for i in range(12):
        r = dump(tag + f"-libscroll{i}"); print("LIBSCROLL", i, texts(r)[:25], flush=True)
        if exact_nodes(r, NAMES[0]):
            tap_any([], [NAMES[0]], tag + "-open-playlist"); opened = True; break
        if exact_nodes(r, "Playlists"):
            tap_any([], ["Playlists"], tag + "-playlists"); time.sleep(2)
            r = dump(tag + "-playlists-list"); print("PLAYLISTS LIST", texts(r), flush=True)
            if exact_nodes(r, NAMES[0]):
                tap_any([], [NAMES[0]], tag + "-open-playlist"); opened = True; break
        adb("shell", "input", "swipe", "1040", "1900", "1040", "450", "800"); time.sleep(1.5)
    if not opened:
        raise RuntimeError("tempus800 playlist not reachable in Library")
    time.sleep(3)
    r = dump(tag + "-playlist-open"); print("PLAYLIST OPEN", texts(r), flush=True)
    dump(tag + "-before-save")
    if second:
        if not try_tap([], ["Edit", "Edit playlist", "Edit details"], tag + "-edit-inside"):
            tap_any(["more","overflow"], ["More options"], tag + "-overflow")
            time.sleep(1.5); dump(tag + "-edit-menu")
            tap_any([], ["Edit", "Edit playlist", "Edit details"], tag + "-edit-menu-pick")
    else:
        if not try_tap(["more","overflow"], ["More options"], tag + "-overflow"):
            long_press_text(NAMES[0], tag + "-longpress")
        time.sleep(1.5); r = dump(tag + "-edit-menu"); print("EDIT MENU", texts(r), flush=True)
        tap_any([], ["Edit", "Edit playlist", "Edit details"], tag + "-edit")
    time.sleep(2); r = dump(tag + "-editor"); print("EDITOR", texts(r), flush=True)
    try:
        set_field(["name", "title"], ["Name", "Playlist name", "Title"], NAMES[1], tag + "-rename")
    except Exception as e:
        print("rename set_field miss", e, flush=True)
        r = dump(tag + "-rename-probe")
        edits = [n for n in nodes(r) if "EditText" in n.get("class", "")]
        tap_node(edits[0]); time.sleep(1); clear_field()
        for word in NAMES[1].split(" "):
            adb("shell", "input", "text", word); adb("shell", "input", "text", "%s")
        time.sleep(1); dump(tag + "-rename-done")
    hide_kb(); time.sleep(1)
    remove_track(TRACKS[3], tag + "-remove4")
    drag_track_above(TRACKS[1], TRACKS[2], tag + "-drag2down")
    hide_kb(); time.sleep(1); dump(tag + "-before-save2")
    tap_any(["save", "done"], ["Save", "Done", "OK"], tag + "-save")
    time.sleep(4); dump(tag + "-after-save")

def arm(apk, tag, second=False):
    before = seed(); print(tag, "before", before, flush=True)
    install(PKG, apk); launch(PKG, tag); setup_account(tag); do_task(tag, second=second)
    after = wait_get(); print(tag, "after", after, flush=True)
    return {"tag": tag, "before": before, "after": after}

if __name__ == "__main__":
    run_main(arm)
