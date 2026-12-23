#!/usr/bin/env python3
"""kore-362 prove (LOCAL PREP ONLY, not run, NOT PROVEN). Tier B 6.
Play Parity Song E from search: buggy playlist = random/other songs,
fixed/website = exactly [Song E]. Playlist cleared before each arm."""
import os, sys, time, base64, subprocess
sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa: F401,F403
from api import Client, wait_health
from teamB_common import dismiss_anr, tap_exact

PORT = 12807
BASE, APP_URL = f"http://127.0.0.1:{PORT}", f"http://10.0.2.2:{PORT}"
SONG = "Parity Song E"

def rpc(method, params=None):
    c = Client(BASE); wait_health(c, "/", want=(200, 401))
    # kodi-headless image default web creds are kodi/kodi; parity/PASS
    # got 401 on every JSON-RPC call (51291989539).
    c.headers["Authorization"] = "Basic " + base64.b64encode(
        b"kodi:kodi").decode()
    code, out = c.json("POST", "/jsonrpc",
                       {"jsonrpc": "2.0", "id": 1, "method": method,
                        "params": params or {}})
    print("rpc", method, code, str(out)[:900], flush=True)
    return out

def generate_songs():
    here = os.path.dirname(os.path.abspath(__file__))
    d = os.path.join(here, "..", "cases", "kore-362", "docker", "music")
    os.makedirs(d, exist_ok=True)
    for i, letter in enumerate("ABCDE", 1):
        title = f"Parity Song {letter}"
        mp3 = os.path.join(d, f"{title}.mp3")
        if os.path.exists(mp3) and os.path.getsize(mp3) > 1000:
            continue
        r = subprocess.run(["ffmpeg", "-y", "-f", "lavfi",
            "-i", f"sine=frequency={440 + i * 40}:duration=5",
            "-metadata", f"title={title}",
            "-metadata", "artist=Parity Artist",
            "-metadata", "album=Parity Album",
            "-metadata", f"track={i}", mp3],
            capture_output=True, text=True)
        print("ffmpeg song", title, r.returncode, (r.stderr or "")[-200:],
              flush=True)
        if r.returncode != 0:
            raise RuntimeError("seed gate: ffmpeg song generation failed")

def seed(timeout=240):
    generate_songs()
    rpc("AudioLibrary.Scan", {"directory": "/music/"})
    t0 = time.time()
    while True:
        songs = rpc("AudioLibrary.GetSongs",
                    {"properties": ["title"], "sort": {"method": "title"}})
        lst = (songs or {}).get("result", {}).get("songs", [])
        print("seeded songs", lst, flush=True)
        if len(lst) >= 5:
            break
        if time.time() - t0 > timeout:
            raise RuntimeError("seed gate: >=5 tagged Parity songs + "
                               "library scan (see rpc dumps; sources.xml "
                               "/music + kodi/kodi auth)")
        time.sleep(8)
        rpc("AudioLibrary.Scan", {"directory": "/music/"})
    rpc("Playlist.Clear", {"playlistid": 0})
    return get()

def get():
    labels = []
    for pid in (0, 1):
        out = rpc("Playlist.GetItems",
                  {"playlistid": pid, "properties": ["title"]})
        items = (out or {}).get("result", {}).get("items", [])
        lab = [i.get("label") or i.get("title") for i in items]
        print("kore playlist", pid, lab, flush=True)
        if lab:
            labels = lab; break
    print("kore players", rpc("Player.GetActivePlayers", {}), flush=True)
    print("kore playlist labels", labels, flush=True)
    if labels == [SONG]:
        return {"playlist": [SONG]}
    if not labels:
        return {"playlist": []}
    return {"playlist": "random/other songs != [Parity Song E]"}

def do_task(tag, second=False):
    r0 = dump(tag + "-drawer-probe")
    drawer_music = [n for n in nodes(r0) if (n.get("text") or "") == "Music"
                    and "drawer" in (n.get("resource-id") or "")]
    if drawer_music:
        tap_node(drawer_music[0]); print("kore drawer Music tapped", flush=True)
    else:
        try_tap([], ["Music"], tag + "-music")
    time.sleep(3)
    r = dump(tag + "-music-open"); print("KORE MUSIC UI", texts(r)[:20], flush=True)
    tap_exact(["SONGS", "Songs"], tag + "-songs-tab0"); time.sleep(3)
    r = dump(tag + "-songs-list"); print("KORE SONGS LIST", texts(r)[:20], flush=True)
    if not try_tap(["search"], ["Search"], tag + "-search"):
        # No search affordance: browse Songs list directly.
        try_tap([], ["Songs", "All songs", "Library"], tag + "-songs")
        time.sleep(3); r = dump(tag + "-songs-open")
        print("KORE SONGS UI", texts(r)[:20], flush=True)
        if exact_nodes(r, SONG):
            long_press_text(SONG, tag + "-song-lp"); dump(tag + "-before-save")
            tap_any([], ["Play"], tag + "-play"); time.sleep(4)
            dump(tag + "-after-save"); return
        if not try_tap(["search"], ["Search"], tag + "-search2"):
            raise RuntimeError(f"kore gate: no search/songs route ui={texts(r)}")
    time.sleep(2); r = dump(tag + "-search-open")
    print("KORE SEARCH UI", texts(r)[:16], flush=True)
    # Type once into focused search field (set_field spliced duplicate).
    clear_field(); type_value(SONG); time.sleep(1)
    adb("shell", "input", "keyevent", "KEYCODE_ENTER"); time.sleep(3)
    r = dump(tag + "-search-submitted")
    print("KORE RESULTS UI", texts(r)[:20], flush=True)
    if not exact_nodes(r, SONG):
        tap_exact(["SONGS", "Songs"], tag + "-songs-tab"); time.sleep(3)
        r = dump(tag + "-songs-results")
        print("KORE SONGS RESULTS", texts(r)[:20], flush=True)
    time.sleep(3); dump(tag + "-results")
    r = dump(tag + "-results2")
    title_nodes = [n for n in nodes(r) if (n.get("text") or "") == SONG
                   and "title" in (n.get("resource-id") or "")]
    if title_nodes:
        x, y = center(title_nodes[0])
        adb("shell", "input", "swipe", str(x), str(y), str(x), str(y), "900")
        time.sleep(2)
    else:
        long_press_text(SONG, tag + "-song-lp")
    r = dump(tag + "-song-menu")
    print("KORE SONG MENU", texts(r)[:20], flush=True)
    dump(tag + "-before-save")
    # Menu Play with empty songid left playlist empty (51383198785);
    # queueing is the other half of #362: Add to playlist first.
    # Second route uses Play.
    tap_any([], ["Play" if second else "Add to playlist"], tag + "-play")
    time.sleep(6); dump(tag + "-after-save")
    # 51330001320: Play tapped, playlist stayed empty. Poll server;
    # if still empty, direct tap on song row (play) as second try.
    for i in range(4):
        if get().get("playlist"):
            break
        time.sleep(5)
    else:
        print("kore: playlist empty after menu Play, direct tap row",
              flush=True)
        r = dump(tag + "-retry-list")
        if exact_nodes(r, SONG):
            try_tap([], [SONG], tag + "-song-direct")
            time.sleep(6); dump(tag + "-after-save-direct")

def kore_setup(tag):
    # 51294091389: generic setup typed the full URL as server address;
    # Kore manual config wants name/address/port/user/pass separately.
    r = dump(tag + "-kore0"); print("KORE SETUP UI", texts(r), flush=True)
    r = dismiss_dialogs(r, tag)
    for lab in ("Add manually", "Manual configuration", "Configure manually",
                "Add server", "Next"):
        if exact_nodes(r, lab) and not [n for n in nodes(r)
                                        if "EditText" in n.get("class", "")]:
            try_tap([], [lab], tag + "-entry"); time.sleep(2)
            r = dump(tag + "-kore-entry"); print("KORE ENTRY UI", texts(r), flush=True)
            break
    # 51299145885: Next -> 'No media center found', Next again = manual.
    for i in range(3):
        r = dump(tag + f"-kore-manual{i}")
        if [n for n in nodes(r) if "EditText" in n.get("class", "")]:
            break
        if not tap_exact(["NEXT", "Next"], tag + "-kore-next"):
            break
        time.sleep(2)
    set_field(["xbmc_name"], ["Media center name", "Name"], "Parity", tag + "-name")
    set_field(["xbmc_ip_address"], ["Address"], "10.0.2.2", tag + "-address")
    set_field(["xbmc_http_port"], ["Port"], str(PORT), tag + "-port")
    set_field(["xbmc_username"], ["Username"], "kodi", tag + "-user")
    set_field(["xbmc_password"], ["Password"], "kodi", tag + "-pass")
    hide_kb(); dump(tag + "-kore-filled")
    tap_any(["next"], ["TEST", "Test"], tag + "-test")
    time.sleep(6); r = dump(tag + "-kore-tested")
    print("KORE TESTED UI", texts(r), flush=True)
    r = dismiss_dialogs(r, tag)
    flat = " ".join((n.get("text") or "") for n in nodes(r))
    if "Media center name" in flat and ("TEST" in flat or "Test" in flat):
        raise RuntimeError(f"setup gate: Kore still on manual configuration after TEST ui={texts(r)}")
    for lab in ("Finish", "Done", "Save", "Next", "Continue", "OK"):
        if exact_nodes(r, lab):
            try_tap([], [lab], tag + "-finish"); time.sleep(3); break
    r = dump(tag + "-kore-ready"); print("KORE READY UI", texts(r), flush=True)

def arm(apk, tag, second=False):
    before = seed(); print(tag, "before", before, flush=True)
    pkg = install_discover(apk, tag, "org.xbmc.kore")
    launch(pkg, tag)
    kore_setup(tag)
    time.sleep(5); dump(tag + "-ready")
    do_task(tag, second=second); time.sleep(2)
    after = get(); print(tag, "after", after, flush=True)
    return {"tag": tag, "before": before, "after": after}

if __name__ == "__main__":
    run_main(arm)
