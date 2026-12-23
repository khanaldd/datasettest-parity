#!/usr/bin/env python3
"""tremotesf-53 website arm (LOCAL PREP ONLY). Transmission 3.00 web UI.

Explore-log diagnosis (website run): the old script never opened Preferences
(every click selector timed out - 3.00 has no #toolbar-preferences), then
JS-set values on the hidden prefs inputs (no change handler fired / dialog
never initialised) and clicked alt-speed-time-enabled (Scheduled Times),
the first checkbox matching /alt/ - there is NO alt-speed-enabled checkbox
in the 3.00 prefs dialog. Result: after unchanged {50, 50, disabled}.

3.00 UI (from the log's own DOM/hotkeys dump): footer turtle button (or
hotkey 't') toggles alt-speed-enabled; Preferences opens via the footer
gear (or hotkey ','); Speed tab is a[href="#prefs-page-speed"]; inputs are
#alt-speed-down / #alt-speed-up and only persist on a real edit + blur
(change event), so fill them with Playwright, never JS .value assignment.
Seed is disabled 50/50 with the scheduler off, so enable must happen here.
"""
import json, os, sys, time
sys.path.insert(0, os.path.dirname(__file__))
from prove_tremotesf53 import seed, get
from playwright.sync_api import sync_playwright

EVID = os.environ.get("EVIDENCE_DIR", "evidence"); os.makedirs(EVID, exist_ok=True)
RIGHT = {"down": 111, "up": 222, "enabled": True}
before = seed(); print("website before", before, flush=True)


def dump_ids(pg, name):
    info = pg.evaluate("""() => [...document.querySelectorAll('[id]')]
      .map(e => ({id: e.id, title: e.title || '', cls: String(e.className).slice(0, 40),
                  vis: !!(e.offsetWidth || e.offsetHeight)}))
      .filter(x => /turtle|pref|footer|alt-speed|speed/i.test(x.id + ' ' + x.title))""")
    print("DOM ids", name, info, flush=True)
    return info


def poll_get(want, timeout=12):
    t0 = time.time(); last = get()
    while time.time() - t0 < timeout:
        if all(last.get(k) == v for k, v in want.items()):
            return last
        time.sleep(1); last = get()
        print("poll", round(time.time() - t0), last, flush=True)
    return last


filled = {}
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    pg.goto("http://127.0.0.1:12001/transmission/web/", wait_until="networkidle", timeout=60000)
    pg.wait_for_timeout(3000); pg.screenshot(path=f"{EVID}/web-0.png")
    print(pg.content()[:4000], flush=True)
    dump_ids(pg, "0-home")

    # 1) Enable alternative limits: turtle button, else hotkey 't' (log dump).
    enabled = False
    for sel in ["#turtle-button", "[title*='Alternative Speed' i]", "[title*='turtle' i]"]:
        try:
            pg.click(sel, timeout=4000); print("turtle clicked", sel, flush=True); break
        except Exception as e:
            print("turtle click fail", sel, str(e)[:200], flush=True)
    if poll_get({"enabled": True}, timeout=6).get("enabled"):
        enabled = True
    else:
        pg.keyboard.press("t")  # hotkeys dialog in log: t = Toggle turtle mode
        print("turtle hotkey t pressed", flush=True)
        enabled = bool(poll_get({"enabled": True}, timeout=8).get("enabled"))
    print("alt-speed enabled via website:", enabled, get(), flush=True)
    if not enabled:
        dump_ids(pg, "turtle-fail")
        raise RuntimeError("website: turtle toggle did not enable alt-speed (see DOM ids dump)")
    pg.screenshot(path=f"{EVID}/web-turtle.png")

    # 2) Open Preferences: footer gear, else hotkey ',' (log dump).
    opened = False
    for sel in ["#prefs-button", "[title*='Preferences' i]", "#toolbar-preferences"]:
        try:
            pg.click(sel, timeout=4000); print("prefs clicked", sel, flush=True); opened = True; break
        except Exception as e:
            print("prefs click fail", sel, str(e)[:200], flush=True)
    if not opened:
        pg.keyboard.press(",")  # hotkeys dialog in log: , = Open preferences
        print("prefs hotkey , pressed", flush=True)
    pg.wait_for_timeout(2000); pg.screenshot(path=f"{EVID}/web-prefs.png")
    print(pg.content()[:8000], flush=True)
    dump_ids(pg, "prefs")

    # 3) Speed tab (exact anchor from the log's locator dump).
    for sel in ["a[href='#prefs-page-speed']", "text=Speed"]:
        try:
            pg.click(sel, timeout=4000); print("speed tab clicked", sel, flush=True); break
        except Exception as e:
            print("speed click fail", sel, str(e)[:200], flush=True)
    pg.wait_for_timeout(1500); pg.screenshot(path=f"{EVID}/web-speed.png")
    print(pg.content()[:12000], flush=True)

    # 4) Real edits + Tab/blur so prefs-dialog.js change handlers fire.
    #    Never touch alt-speed-time-enabled (Scheduled Times).
    state = pg.evaluate("""() => { const g = id => { const e = document.getElementById(id);
      return e ? {value: e.value, checked: e.checked, disabled: e.disabled,
                  vis: !!(e.offsetWidth || e.offsetHeight)} : null; };
      return {down: g('alt-speed-down'), up: g('alt-speed-up'),
              sched: g('alt-speed-time-enabled')}; }""")
    print("alt inputs before fill", state, flush=True)
    pg.fill("#alt-speed-down", "111"); pg.keyboard.press("Tab"); pg.wait_for_timeout(1000)
    print("after down=111", get(), flush=True)
    pg.fill("#alt-speed-up", "222"); pg.keyboard.press("Tab"); pg.wait_for_timeout(1000)
    print("after up=222", get(), flush=True)
    filled = pg.evaluate("""() => { const g = id => { const e = document.getElementById(id);
      return e ? {value: e.value, checked: e.checked} : null; };
      return {down: g('alt-speed-down'), up: g('alt-speed-up'),
              sched: g('alt-speed-time-enabled')}; }""")
    print("filled", filled, flush=True)
    pg.keyboard.press("Escape"); pg.wait_for_timeout(1500)
    pg.screenshot(path=f"{EVID}/web-after.png")
    b.close()

after = poll_get(RIGHT, timeout=12)
print("website after", after, flush=True)
json.dump({"tag": "website", "before": before, "after": after, "filled": filled},
          open(f"{EVID}/website-result.json", "w"), indent=2)
if after != RIGHT:
    raise RuntimeError(f"website arm did not reach {RIGHT}: after={after} filled={filled}")
