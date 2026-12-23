#!/usr/bin/env python3
"""tempus-969 prove harness (LOCAL PREP ONLY, not run).
Bug: Tempus 4.25.5 adding a track via playlist chooser flips public playlist
private. Fixed 4.26.1 + Navidrome web: public stays true, tracks 1-3.
Seed: admin + 4 fixture tracks + public playlist "Parity Public 969" [Track1]
(public set via Navidrome native API, variants printed in tempus_common)."""
import os, sys, time
sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa: F401,F403
from tempus_common import Navidrome, TRACKS
from prove_tempus800 import setup_account as _setup800

PORT, PKG = 12203, "com.eddyizm.tempus"
ND = Navidrome(PORT, "tempus-969")
NAME = "Parity Public 969"

def seed():
    ND.seed_base()
    ND.delete_playlists([NAME])
    # create_playlist urlencodes songId list wrongly (seed songCount 0,
    # 51350360688); single-id create then native set_public.
    resp = ND.subsonic("createPlaylist.view", name=NAME, songId=ND.song_ids[TRACKS[0]])
    pid = (resp.get("playlist") or {}).get("id")
    if not pid:
        found = ND.find_playlist([NAME]); pid = found.get("id") if found else None
    print("created playlist single", NAME, pid, flush=True)
    if pid: ND.set_public(pid, True, NAME)
    g = get()
    print("seeded public playlist state", g, flush=True)
    if g.get("public") is not True:
        print("WARNING seed public!=true; native-API set_public needs explore lock",
              flush=True)
    return g

def get():
    p = ND.find_playlist([NAME])
    if not p:
        return {"public": None, "tracks": []}
    pl, titles = ND.playlist_detail(p.get("id"))
    pub = pl.get("public", p.get("public"))
    return {"public": bool(pub), "tracks": titles}  # private = field absent

def wait_get(timeout=40):
    t0 = time.time()
    while time.time() - t0 < timeout:
        g = get()
        if len(g["tracks"]) >= 3:
            return g
        time.sleep(2)
    return get()

def setup_account(tag):
    # Same Tempus login UI as tempus-800, but this case's port/URL.
    import prove_tempus800 as t800
    old = t800.ND
    t800.ND = ND
    try:
        _setup800(tag)
    finally:
        t800.ND = old

def add_track_via_chooser(title, tag):
    r = dump(tag + "-row-probe"); print("TRACK UI", texts(r), flush=True)
    rows = [n for n in nodes(r) if title.lower() in n.get("text", "").lower()
            and "search" not in n.get("resource-id", "")
            and n.get("class") != "android.widget.EditText"]
    done = False
    if rows:
        ly = center(rows[0])[1]
        icons = [n for n in nodes(r) if "more" in (n.get("content-desc", "") + n.get("resource-id", "")).lower()
                 and abs(center(n)[1] - ly) < 120]
        if icons:
            tap_node(icons[0]); done = True
    if not done:
        # overflow icon may be unlabeled at row right edge
        if rows:
            ly = center(rows[0])[1]
            adb("shell", "input", "tap", "1010", str(ly)); time.sleep(1.2)
            r = dump(tag + "-row-overflow"); print("TEMPUS969 OVERFLOW", texts(r), flush=True)
            if not exact_nodes(r, "Add to playlist"):
                adb("shell", "input", "keyevent", "KEYCODE_BACK"); time.sleep(1)
                long_press_text(title, tag + "-longpress")
        else:
            long_press_text(title, tag + "-longpress")
    time.sleep(1.2); r = dump(tag + "-track-menu"); print("TEMPUS969 MENU", texts(r), flush=True)
    tap_any([], ["Add to playlist", "Add to Playlist"], tag + "-add-to-playlist")
    time.sleep(1.5); dump(tag + "-chooser")
    tap_any([], [NAME], tag + "-choose")  # do not touch any public switch
    time.sleep(2); dump(tag + "-added")

def do_task(tag, second=False):
    r = dump(tag + "-task0")  # update/battery dialog may reappear
    dismiss_dialogs(r, tag)
    dump(tag + "-task0b")
    if second:
        # Alt route: browse Albums instead of Search.
        tap_any([], ["Albums", "Library"], tag + "-albums")
        time.sleep(2); dump(tag + "-albums-list")
        tap_any([], ["Parity Album"], tag + "-album")
    else:
        tap_any([], ["Search"], tag + "-search")
        time.sleep(1.5)
        set_field_by_rid("open_search_view_edit_text", "Parity Album", tag + "-query")
        time.sleep(2); dump(tag + "-results")
        # tap suggestion row (rid), not the search EditText text match
        r = dump(tag + "-results-rows")
        rows = [n for n in nodes(r) if n.get("text") == "Parity Album"
                and "search_suggestion" in (n.get("resource-id") or "")]
        if rows: tap_node(rows[0])
        else: tap_any([], ["Parity Album"], tag + "-album")
    time.sleep(2); r = dump(tag + "-album-tracks"); print("TEMPUS969 ALBUM", texts(r), flush=True)
    add_track_via_chooser(TRACKS[1], tag + "-add2")
    add_track_via_chooser(TRACKS[2], tag + "-add3")
    try_tap([], ["Playlists"], tag + "-playlists")
    time.sleep(2)
    try_tap([], [NAME], tag + "-open-playlist")
    time.sleep(2); dump(tag + "-final")

def arm(apk, tag, second=False):
    before = seed(); print(tag, "before", before, flush=True)
    install(PKG, apk); launch(PKG, tag); setup_account(tag); do_task(tag, second=second)
    after = wait_get(); print(tag, "after", after, flush=True)
    return {"tag": tag, "before": before, "after": after}

if __name__ == "__main__":
    run_main(arm)
