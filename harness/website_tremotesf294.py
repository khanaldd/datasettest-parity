#!/usr/bin/env python3
"""tremotesf-294 website arm (LOCAL PREP ONLY, not run/pushed).
Transmission 4.0.5 web UI, same task as the app: queue full (parity-active
downloading, parity-queued queued), right-click parity-queued > "Resume now"
(pack wording; exact menu text unverified in source, so the menu is dumped and
Start now / Resume are fallbacks - plain Start/Resume only if no *now entry,
and that is logged because it may send torrent-start instead).
Expect parity-queued status 3 -> 4 (right). Seed/check imported from app harness.
"""
import json, os, sys, time
sys.path.insert(0, os.path.dirname(__file__))
from prove_tremotesf294 import seed, get
from playwright.sync_api import sync_playwright

EVID = os.environ.get("EVIDENCE_DIR", "evidence"); os.makedirs(EVID, exist_ok=True)

def dump_dom(pg, name):
    pg.screenshot(path=f"{EVID}/web-{name}.png")
    info = pg.evaluate("""() => ({
      menu: [...document.querySelectorAll('[role=menuitem],.context-menu li,.menu li,button')].map(e=>({t:e.textContent.trim().slice(0,60),id:e.id,cls:e.className})).filter(x=>x.t),
      text: document.body.innerText.slice(0,3000)})""")
    print("DOM", name, json.dumps(info)[:6000], flush=True)
    return info

before = seed(); print("website before", before, flush=True)
clicked = None
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    pg.goto("http://127.0.0.1:12111/transmission/web/", wait_until="networkidle", timeout=60000)
    pg.wait_for_timeout(3000); dump_dom(pg, "0-list")
    # Right-click the queued torrent row (select first so the menu targets it).
    try:
        pg.click("text=parity-queued", timeout=8000)
        pg.wait_for_timeout(1000)
        pg.click("text=parity-queued", button="right", timeout=8000)
    except Exception as e:
        print("playwright right-click failed, JS contextmenu fallback:", str(e)[:300], flush=True)
        ok = pg.evaluate("""() => {
          const els=[...document.querySelectorAll('*')];
          const el=els.find(e=>e.children.length===0 && e.textContent.trim()==='parity-queued');
          if(!el) return false;
          const row=el.closest('li,tr,div') || el;
          row.dispatchEvent(new MouseEvent('contextmenu',{bubbles:true,clientX:300,clientY:300}));
          return true; }""")
        print("js contextmenu dispatched:", ok, flush=True)
        if not ok:
            raise RuntimeError("parity-queued row not found in web UI (see web-0-list dump)")
    pg.wait_for_timeout(1500); dump_dom(pg, "1-menu")
    for label in ["Resume now", "Start now", "Resume", "Start"]:
        try:
            pg.click(f"text={label}", timeout=4000)
            clicked = label; print("clicked menu item:", label, flush=True); break
        except Exception as e:
            print("menu click fail", label, str(e)[:200], flush=True)
    if clicked is None:  # exact-text JS fallback over menu-ish elements
        for label in ["Resume now", "Start now", "Resume", "Start"]:
            ok = pg.evaluate("""(txt) => {
              const els=[...document.querySelectorAll('[role=menuitem],li,button,div,span')];
              const el=els.find(e=>e.textContent.trim()===txt && (e.offsetWidth||e.offsetHeight));
              if(el){ el.click(); return true; } return false; }""", label)
            print("js menu click", label, ok, flush=True)
            if ok:
                clicked = label; break
    if clicked is None:
        raise RuntimeError("no Resume now/Start now menu item (see web-1-menu dump)")
    if clicked in ("Resume", "Start"):
        print("WARN clicked plain", clicked, "- may be torrent-start, not start-now; "
              "website arm validity must be judged from this log", flush=True)
    pg.wait_for_timeout(2500); dump_dom(pg, "2-after")
    b.close()

samples = []
for _ in range(12):
    time.sleep(1); samples.append(get()["status"])
    if samples[-1] == 4 and len(samples) >= 3:
        break
after = get()
print("website status samples", samples, "after", after, "clicked", clicked, flush=True)
json.dump({"tag": "website", "before": before, "after": after,
           "samples": samples, "menu_item_clicked": clicked},
          open(f"{EVID}/website-result.json", "w"), indent=2)
