#!/usr/bin/env python3
"""BasicUI website arm (LOCAL PREP ONLY). Explore-first DOM/screenshot dumps;
slider via keyboard on the range input (Home/End/arrows = deterministic),
geometry click fallback; setpoint via + buttons. MODE=explore dumps only."""
import os, sys, json, time
sys.path.insert(0, os.path.dirname(__file__))
from openhab_common import wait_server, api_seed_item, reset_state, get_raw
from playwright.sync_api import sync_playwright
EVID = os.environ.get("EVIDENCE_DIR", "evidence"); os.makedirs(EVID, exist_ok=True)

def run_website(cfg, act):
    port, item = cfg["port"], cfg["item"]
    wait_server(port, item)
    api_seed_item(port, item, cfg["item_type"], cfg["label"])
    before_raw = reset_state(port, item, cfg["seed_state"], cfg["normalize"], cfg["seed_norm"])
    explore = os.environ.get("MODE", "full") == "explore"
    method = "explore-dump-only"
    with sync_playwright() as p:
        b = p.chromium.launch(headless=True)
        pg = b.new_page(viewport={"width": 1280, "height": 900})
        url = f"http://127.0.0.1:{port}/basicui/app?sitemap=parity"
        resp = pg.goto(url, wait_until="networkidle", timeout=90000)
        print("basicui status", resp.status if resp else None, url, flush=True)
        pg.wait_for_timeout(3000)
        pg.screenshot(path=f"{EVID}/web-0.png")
        dom = pg.evaluate("""() => ({title: document.title,
          inputs: [...document.querySelectorAll('input')].map(i=>({type:i.type,id:i.id,
            cls:i.className,value:i.value,min:i.min,max:i.max,step:i.step})),
          buttons: [...document.querySelectorAll('button,a')].map(e=>({t:e.textContent.trim(),
            id:e.id,cls:e.className})).slice(0,60),
          body: document.body.innerText.slice(0,3000)})""")
        print("WEB DOM", json.dumps(dom)[:6000], flush=True)
        if not explore:
            method = act(pg, dom)
            pg.wait_for_timeout(2500)
            pg.screenshot(path=f"{EVID}/web-after.png")
        b.close()
    raw = get_raw(port, item); after = cfg["normalize"](raw)
    print("website method=", method, "before_raw=", before_raw, "after_raw=", raw, "after=", after, flush=True)
    out = {"tag": "website-explore" if explore else "website", "method": method,
           "before": cfg["seed_norm"], "before_raw": before_raw, "after": after, "after_raw": raw}
    json.dump(out, open(f"{EVID}/website-result.json", "w"), indent=2)
    return out

def slider_keyboard(pg, dom, arrows, end=False):
    """Focus range input, Home (min), then ArrowRight x arrows (or End=max)."""
    ranges = [i for i in dom["inputs"] if i["type"] == "range"]
    if ranges:
        sel = "input[type=range]"
        pg.focus(sel); pg.keyboard.press("Home"); pg.wait_for_timeout(500)
        if end:
            pg.keyboard.press("End")
        else:
            for _ in range(arrows):
                pg.keyboard.press("ArrowRight"); pg.wait_for_timeout(120)
        pg.keyboard.press("Tab"); pg.wait_for_timeout(800)
        val = pg.evaluate("() => document.querySelector('input[type=range]')?.value")
        print("range value after keys", val, flush=True)
        return "basicui-range-keyboard"
    # fallback: click at fraction of the widest slider-ish element
    box = pg.evaluate("""() => { const els=[...document.querySelectorAll(
      '[class*=slider],[class*=Slider],input')].map(e=>{const r=e.getBoundingClientRect();
      return {x:r.x,y:r.y,w:r.width,h:r.height,cls:e.className}});
      els.sort((a,b)=>b.w-a.w); return els[0] || null; }""")
    print("no range input, slider-ish box", box, flush=True)
    if not box: raise RuntimeError("no BasicUI slider element found; see web-0.png/DOM dump")
    frac = 0.99 if end else arrows / 100.0
    pg.mouse.click(box["x"] + frac * box["w"], box["y"] + box["h"] / 2)
    return "basicui-slider-click-fallback"
