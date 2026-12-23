#!/usr/bin/env python3
"""transmissionremote-78 website arm (LOCAL PREP ONLY, not run/pushed).
Transmission 3.00 web UI, same task as the app: select seeded torrent
"Parity Tracker 78" > Inspector/Properties > Trackers > Add
udp://tracker.example.invalid:6969/announce. Expect stored verbatim (right).
Explore-first: DOM buttons/inputs/text dumped + screenshot at every stage;
selector -> exact-text -> JS-evaluate fallbacks; native prompt() auto-accepted
with the tracker URL in case Add uses window.prompt. Seed/check imported from
the app harness (fresh synthetic torrent, trackers=[] before).
"""
import json, os, sys, time
sys.path.insert(0, os.path.dirname(__file__))
from prove_transmissionremote78 import seed, get, TRACKER
from playwright.sync_api import sync_playwright

EVID = os.environ.get("EVIDENCE_DIR", "evidence"); os.makedirs(EVID, exist_ok=True)

def dump_dom(pg, name):
    pg.screenshot(path=f"{EVID}/web-{name}.png")
    info = pg.evaluate("""() => ({
      buttons: [...document.querySelectorAll('button,a,[role=button],[role=tab],li')].map(e=>({t:e.textContent.trim().slice(0,60),id:e.id,cls:e.className,title:e.title})).filter(x=>x.t||x.id||x.title),
      inputs: [...document.querySelectorAll('input,textarea')].map(i=>({id:i.id,name:i.name,type:i.type,value:i.value,visible:!!(i.offsetWidth||i.offsetHeight)})),
      text: document.body.innerText.slice(0,3000)})""")
    print("DOM", name, json.dumps(info)[:6000], flush=True)
    return info

def click_any(pg, selectors, texts, name):
    for sel in selectors:
        try:
            pg.click(sel, timeout=4000); print("clicked", name, sel, flush=True); return True
        except Exception as e:
            print("click fail", name, sel, str(e)[:200], flush=True)
    for txt in texts:  # exact-text JS fallback (visible elements only)
        ok = pg.evaluate("""(txt) => {
          const els=[...document.querySelectorAll('button,a,[role=button],[role=tab],li,div,span')];
          const el=els.find(e=>e.textContent.trim()===txt && (e.offsetWidth||e.offsetHeight));
          if(el){ el.click(); return true; } return false; }""", txt)
        print("js click", name, txt, ok, flush=True)
        if ok:
            return True
    return False

before = seed(); print("website before", before, flush=True)
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(viewport={"width": 1400, "height": 1100})
    pg.on("dialog", lambda d: (print("native dialog:", d.type, d.message, flush=True),
                               d.accept(TRACKER)))
    pg.goto("http://127.0.0.1:12110/transmission/web/", wait_until="networkidle", timeout=60000)
    pg.wait_for_timeout(3000); dump_dom(pg, "0-list")
    if not click_any(pg, ["text=Parity Tracker 78"], ["Parity Tracker 78"], "torrent-row"):
        raise RuntimeError("seeded torrent row not found in web UI (see web-0-list dump)")
    pg.wait_for_timeout(1500); dump_dom(pg, "1-selected")
    # Inspector / properties (3.00 toolbar icon; may already show trackers pane)
    click_any(pg, ["#toolbar-inspector", "button[title*='Inspector']", "[aria-label*='Inspector']",
                   "button[title*='Properties']", "text=Properties"],
              ["Inspector", "Properties"], "inspector")
    pg.wait_for_timeout(2000); dump_dom(pg, "2-inspector")
    if not click_any(pg, ["text=Trackers", "#inspector-tab-trackers", "[id*='tracker'][role=tab]"],
                     ["Trackers"], "trackers-tab"):
        print("WARN no Trackers tab clicked; continuing - pane may already show trackers", flush=True)
    pg.wait_for_timeout(1500); dump_dom(pg, "3-trackers")
    print("tracker els", pg.evaluate("""() => [...document.querySelectorAll('[id]')]
      .filter(e => /tracker/i.test(e.id)).map(e => [e.id, e.tagName, e.innerText])"""), flush=True)
    clicked = pg.evaluate("""() => {
      const els = [...document.querySelectorAll('[id]')]
        .filter(e => /tracker.*add|add.*tracker/i.test(e.id));
      if (els.length) { els[0].click(); return els[0].id; }
      return null; }""")
    print("tracker add js click", clicked, flush=True)
    if not clicked:
        # 51341091875: list div zero-height (no trackers) -> click timeout.
        # Right-click the inspector pane coordinates instead.
        print("inspector geom", pg.evaluate("""() => ['inspector-page-trackers','inspector_trackers_list','inspector'].map(id=>{const e=document.getElementById(id); if(!e) return [id,null]; const r=e.getBoundingClientRect(); return [id,r.x,r.y,r.width,r.height,e.innerHTML.slice(0,500)]})"""), flush=True)
        pg.mouse.click(900, 400, button="right")
        pg.wait_for_timeout(1000); dump_dom(pg, "3b-context-mouse")
        # list element is zero-height so a coordinate right-click never
        # lands on it; dispatch the contextmenu event a right-click on
        # the (empty) trackers list would fire, at pane coordinates.
        print("contextmenu dispatch", pg.evaluate("""() => {
          const els = [document.getElementById('inspector_trackers_list'),
            document.querySelector('#inspector_trackers_list .inspector_group'),
            document.getElementById('inspector-page-trackers')].filter(Boolean);
          return els.map(el => { const ev = new MouseEvent('contextmenu',
            {bubbles:true, cancelable:true, clientX:900, clientY:400, button:2});
            el.dispatchEvent(ev); return [el.id || el.className, ev.defaultPrevented]; }); }"""), flush=True)
        pg.wait_for_timeout(1000); dump_dom(pg, "3c-context-dispatch")
        print("tracker html", pg.evaluate(
            "() => document.body.innerHTML.slice(Math.max(0,document.body.innerHTML.toLowerCase().indexOf('tracker')-200), document.body.innerHTML.toLowerCase().indexOf('tracker')+3000)"), flush=True)
        pg.wait_for_timeout(1500); dump_dom(pg, "3b-context")
        print("context body", pg.inner_text("body")[:2000], flush=True)
        if not click_any(pg, ["text=Add tracker", "text=Add Tracker"], ["Add tracker"], "ctx1"):
            pg.mouse.dblclick(900, 400); pg.wait_for_timeout(1000); dump_dom(pg, "3d-dblclick")
        if not click_any(pg, ["text=Add tracker", "text=Add Tracker"], ["Add tracker"], "ctx2"):
            pg.evaluate("() => { const e=document.getElementById('inspector_trackers_list'); if(e){e.tabIndex=0; e.focus();} }")
            pg.keyboard.press("Shift+F10"); pg.wait_for_timeout(1000); dump_dom(pg, "3e-shiftf10")
        if not click_any(pg, ["text=Add tracker", "text=Add Tracker"], ["Add tracker"], "ctx3"):
            pg.mouse.click(400, 200, button="right"); pg.wait_for_timeout(1000); dump_dom(pg, "3f-row-context")
        clicked = click_any(pg, ["text=Add tracker", "text=Add Tracker", "text=Add"],
                            ["Add tracker", "Add"], "context-add")
    if not clicked and not click_any(pg, ["button:has-text('Add')", "#tracker-add", "[id*='tracker-add']",
                          "button[title*='Add']"], ["Add", "Add tracker"], "add-tracker"):
        raise RuntimeError("Add tracker button not found (see web-3-trackers dump)")
    pg.wait_for_timeout(1500); info = dump_dom(pg, "4-add-dialog")
    # If a native prompt was used, the URL is already submitted. Otherwise fill
    # the visible text input in the dialog and confirm.
    visible = [i for i in info["inputs"] if i["visible"] and i["type"] in ("text", "", "url")]
    if visible:
        filled = pg.evaluate("""(url) => {
          const inputs=[...document.querySelectorAll('input,textarea')]
            .filter(i=>(i.offsetWidth||i.offsetHeight) && ['text','url',''].includes(i.type));
          const el=inputs[inputs.length-1];
          if(!el) return false;
          el.focus(); el.value=url;
          el.dispatchEvent(new Event('input',{bubbles:true}));
          el.dispatchEvent(new Event('change',{bubbles:true}));
          return el.id || el.name || true; }""", TRACKER)
        print("filled tracker input:", filled, flush=True)
        pg.wait_for_timeout(800); dump_dom(pg, "5-filled")
        if not click_any(pg, ["button:has-text('Add')", "button:has-text('OK')",
                              "button:has-text('Save')"], ["Add", "OK", "Save"], "confirm-add"):
            pg.keyboard.press("Enter"); print("confirm via Enter", flush=True)
    pg.wait_for_timeout(2500); dump_dom(pg, "6-after")
    b.close()

after = get()
for _ in range(15):
    if after.get("trackers"):
        break
    time.sleep(1); after = get()
print("website after", after, flush=True)
json.dump({"tag": "website", "before": before, "after": after},
          open(f"{EVID}/website-result.json", "w"), indent=2)
