#!/usr/bin/env python3
"""lissen-296 prove (LOCAL PREP ONLY, not run, NOT PROVEN). Tier B per INDEX.
Wrong: {'latest_episode_isFinished': False} Right: {'latest_episode_isFinished': True}
51291896217 fixes: (1) ABS login token was discarded, every /api call
401'd -- capture user.token/accessToken and send Bearer. (2) No podcast
seed existed -- generate 4 episode MP3s into ./podcasts bind, create
podcast library, scan, poll episodes, reset progress each arm.
(3) Generic setup submit rid-substring tapped Settings gear instead of
Connect (common.tap_any fixed too) -- use exact Lissen form labels
(Server URL/Login/Password/Connect, lissen-337 pattern) and verify the
Connect screen is left. Gate: mark-finished affordance unverified."""
import os, sys, time, subprocess
sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa: F401,F403
from api import Client, wait_health
PORT = 12704
BASE, APP_URL = f"http://127.0.0.1:{PORT}", f"http://10.0.2.2:{PORT}"
PKG = 'org.grakovne.lissen'
STEPS = [('tap', ['Podcasts', 'Library']), ('tap', ['Parity Podcast']), ('tap', ['Mark as finished', 'Finished']), ('tap', ['Mark as finished', 'Finished']), ('tap', ['Mark as finished', 'Finished']), ('tap', ['Mark as finished', 'Finished']), ('tap', ['Back', 'Podcasts']), ('tap', ['Parity Podcast']), ('save', [])]
_state = {"token": None, "item": None, "episodes": []}

def client():
    c = Client(BASE); wait_health(c, "/", want=(200, 302, 401, 403, 404)); return c

def _login(c):
    code, d = c.json("POST", "/login", {"username": USER, "password": PASS},
                     {"x-return-tokens": "true"})
    print("abs login try", code, flush=True)
    if code == 200 and isinstance(d, dict):
        user = d.get("user") or {}
        tok = (user.get("accessToken") or user.get("token")
               or d.get("accessToken") or d.get("token"))
        if tok:
            _state["token"] = tok  # value never printed
            return True
    return False

def auth_client():
    c = client()
    if not _state["token"]:
        ensure_root(c)
    c.headers["Authorization"] = "Bearer " + _state["token"]
    return c

def ensure_root(c):
    for i in range(15):
        if _login(c):
            return
        code, d = c.json("GET", "/status")
        print("abs status", code,
              {k: d.get(k) for k in ("isInit", "serverVersion")}
              if isinstance(d, dict) else str(d)[:200], flush=True)
        if isinstance(d, dict) and d.get("isInit") is False:
            print("abs init", c.req("POST", "/init",
                  {"newRoot": {"username": USER, "password": PASS}})[0],
                  flush=True)
        time.sleep(2)
    raise RuntimeError("abs root seed gate: login/init never succeeded")

def generate_episodes():
    here = os.path.dirname(os.path.abspath(__file__))
    d = os.path.join(here, "..", "cases", "lissen-296", "docker",
                     "podcasts", "Parity Podcast")
    os.makedirs(d, exist_ok=True)
    for i in range(1, 5):
        mp3 = os.path.join(d, f"Parity Episode {i}.mp3")
        if os.path.exists(mp3) and os.path.getsize(mp3) > 1000:
            continue
        r = subprocess.run(["ffmpeg", "-y", "-f", "lavfi",
            "-i", f"sine=frequency={400 + i * 30}:duration=10",
            "-metadata", f"title=Parity Episode {i}",
            "-metadata", "album=Parity Podcast",
            "-metadata", f"track={i}", mp3],
            capture_output=True, text=True)
        print("ffmpeg episode", i, r.returncode, (r.stderr or "")[-200:],
              flush=True)
        if r.returncode != 0:
            raise RuntimeError("abs seed gate: ffmpeg episode failed")

def ensure_podcast(timeout=240):
    generate_episodes()
    c = auth_client()
    code, d = c.json("GET", "/api/libraries")
    libs = d.get("libraries") if isinstance(d, dict) else []
    print("libraries", code, [(l.get("id"), l.get("name")) for l in libs or []],
          flush=True)
    lib_id = next((l.get("id") for l in libs or []
                   if l.get("name") == "Parity Podcasts"), None)
    if not lib_id:
        code, d = c.json("POST", "/api/libraries",
                         {"name": "Parity Podcasts",
                          "folders": [{"fullPath": "/podcasts"}],
                          "mediaType": "podcast", "provider": "itunes"})
        print("create library", code, str(d)[:500], flush=True)
        lib_id = d.get("id") if isinstance(d, dict) else None
    t0 = time.time()
    while True:
        if lib_id:
            print("scan", c.req("POST", f"/api/libraries/{lib_id}/scan")[0],
                  flush=True)
        code, d = c.json("GET", f"/api/libraries/{lib_id}/items?limit=50")
        rows = d.get("results") if isinstance(d, dict) else []
        print("items", code,
              [(r.get("id"), ((r.get("media") or {}).get("metadata") or {})
                .get("title")) for r in rows or []], flush=True)
        for r in rows or []:
            title = ((r.get("media") or {}).get("metadata") or {}).get("title") or ""
            if "Parity" in title:
                _state["item"] = r.get("id")
                eps = (r.get("media") or {}).get("episodes") or []
                if len(eps) < 4:  # expanded item fetch
                    code2, d2 = c.json("GET",
                                       f"/api/items/{r.get('id')}?expanded=1")
                    eps = ((d2.get("media") or {}).get("episodes")
                           if isinstance(d2, dict) else []) or eps
                    print("item expanded", code2, "episodes", len(eps),
                          flush=True)
                _state["episodes"] = eps
                if len(eps) >= 4:
                    return
        if time.time() - t0 > timeout:
            raise RuntimeError("abs seed gate: Parity Podcast with >=4 "
                               "episodes not indexed (see scan/items)")
        time.sleep(6)

def seed():
    c = client(); ensure_root(c)
    ensure_podcast()
    c = auth_client()
    for ep in _state["episodes"]:
        print("reset episode progress", ep.get("id"),
              c.req("DELETE",
                    f"/api/me/progress/{_state['item']}/{ep.get('id')}")[0],
              flush=True)
    return get()

def get():
    c = auth_client()
    code, d = c.json("GET", "/api/me/progress")
    rows = d.get("mediaProgress") if isinstance(d, dict) else []
    print("progress", code, str(rows)[:900], flush=True)
    eps = _state["episodes"]
    latest = eps[-1] if eps else {}
    mine = [r for r in rows or []
            if r.get("libraryItemId") == _state["item"]]
    latest_prog = next((r for r in mine
                        if r.get("episodeId") == latest.get("id")), None)
    print("latest progress", latest_prog, flush=True)
    return {"latest_episode_isFinished":
            bool(latest_prog and latest_prog.get("isFinished"))}

def setup_account(tag):
    r = dump(tag + "-setup0"); print("SETUP UI", texts(r), flush=True)
    if not [n for n in nodes(r) if "EditText" in n.get("class", "")]:
        if try_tap([], ["Add server", "Add"], tag + "-add"):
            time.sleep(2)
    set_field([], ["Server URL"], APP_URL, tag + "-server")
    set_field([], ["Login"], USER, tag + "-user")
    set_field([], ["Password"], PASS, tag + "-pass")
    hide_kb()
    r = dump(tag + "-setup-filled"); print("SETUP FILLED", texts(r), flush=True)
    vals = [(n.get("text") or "") for n in nodes(r)
            if "EditText" in n.get("class", "")]
    if APP_URL not in vals or USER not in vals:
        raise RuntimeError(f"lissen setup fields wrong before Connect: {vals}")
    tap_any([], ["Connect"], tag + "-connect")  # exact label, never rid
    for i in range(8):
        time.sleep(3)
        r = dump(tag + f"-after-setup{i}")
        print("AFTER SETUP", texts(r), flush=True)
        if dismiss_permission_dialog(r, tag):
            continue
        t = " ".join((x[0] or "") for x in texts(r))
        if "Server address, proxy, and SSL" in t:  # Settings gear trap
            print("setup landed in Settings, backing out", flush=True)
            back(); time.sleep(2); continue
        if "Connect to server" not in t:
            return
    raise RuntimeError(f"lissen still on Connect-to-server ui={texts(r)}")

def _mark_finished(tag, title):
    long_press_text(title, tag + "-lp-" + title.replace(" ", "-"))
    time.sleep(2); r = dump(tag + "-menu-" + title.replace(" ", "-"))
    print("EPISODE MENU", title, texts(r), flush=True)
    for lab in ("Mark as finished", "Mark finished", "Finished", "Complete"):
        if exact_nodes(r, lab):
            try_tap([], [lab], tag + "-mark-" + title.replace(" ", "-"))
            time.sleep(2); dump(tag + "-marked-" + title.replace(" ", "-"))
            return
    # No menu affordance (51301562780 queue list): play episode to
    # natural end (10s fixture) in-app, then back to Episodes tab.
    print("no mark menu; playing to end", title, flush=True)
    try_tap([], [title], tag + "-play-" + title.replace(" ", "-"))
    time.sleep(3); r = dump(tag + "-playing-" + title.replace(" ", "-"))
    print("PLAYING UI", texts(r), flush=True)
    if exact_nodes(r, "Play"):
        try_tap([], ["Play"], tag + "-play-btn")
    time.sleep(14); dump(tag + "-played-" + title.replace(" ", "-"))
    if exact_nodes(dump(tag+"-after-play"), "Episodes"):
        try_tap([], ["Episodes"], tag + "-back-episodes"); time.sleep(2)

def do_task(tag, second=False):
    # 51294132979: step0 tapped "Podcasts", substring-matched library
    # title "Parity Podcasts" and opened the library picker sheet;
    # step1 then matched the sheet row. Start from the exact item.
    tap_any([], ["Parity Podcast"], tag + "-open-podcast")
    time.sleep(3); r = dump(tag + "-player")
    # 51297533070: opening podcast lands in player (Episode 1, queue);
    # long-press queue row just switches episode. Bottom "Episodes" tab
    # is the episode list where mark-finished should live.
    if exact_nodes(r, "Episodes"):
        try_tap([], ["Episodes"], tag + "-episodes-tab"); time.sleep(3)
    r = dump(tag + "-episodes")
    print("EPISODES UI", texts(r), flush=True)
    for i in (4, 3, 2, 1):  # four newest episodes finished
        _mark_finished(tag, f"Parity Episode {i}")
        r = dump(tag + f"-episodes-after-{i}")
        print("EPISODES UI after", i, texts(r), flush=True)
    back(); time.sleep(3); dump(tag + "-back-to-library")
    dump(tag + "-before-save")
    tap_any([], ["Parity Podcast"], tag + "-reopen-podcast")  # BUG STEP
    time.sleep(3); r = dump(tag + "-reopened")
    print("REOPENED UI", texts(r), flush=True)
    try_tap([], ["Parity Episode 4"], tag + "-open-latest")
    time.sleep(3); dump(tag + "-after-save")

def arm(apk, tag, second=False):
    before = seed(); print(tag, "before", str(before)[:800], flush=True)
    pkg = install_discover(apk, tag, PKG)
    launch(pkg, tag)
    setup_account(tag); time.sleep(5); dump(tag + "-ready")
    do_task(tag, second=second); time.sleep(4)
    after = get(); print(tag, "after", str(after)[:800], flush=True)
    return {"tag": tag, "before": before, "after": after}

if __name__ == "__main__":
    run_main(arm)
