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
from prove_transmissionremote78 import seed, get, TRACKER, rpc, torrents
SEED_TRACKER = "udp://seed.example.invalid:6969/announce"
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
# 51380555734: empty trackers pane is zero-height, context menu never
# opens. Seed one existing tracker (harness seed, disclosed) so the
# trackers list has a row to right-click; remove it via the same web
# UI after adding, final readback must be exactly [TRACKER].
_ids = [t["id"] for t in torrents() if t["name"] == "Parity Tracker 78"]
print("seed existing tracker", rpc("torrent-set", {"ids": _ids, "trackerAdd": [SEED_TRACKER]}), flush=True)
print("website before+seed-tracker", get(), flush=True)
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
    # Right-click the seeded tracker row -> context menu -> Add tracker
    row = pg.evaluate("""(seed) => {
      const els=[...document.querySelectorAll('#inspector_trackers_list *')];
      const el=els.find(e=>e.textContent.includes('seed.example.invalid'));
      if(!el) return null; const r=el.getBoundingClientRect();
      return [r.x+r.width/2, r.y+r.height/2, el.tagName, el.className]; }""", SEED_TRACKER)
    print("seed tracker row", row, flush=True)
    print("trackers list html", pg.evaluate(
        "() => document.getElementById('inspector_trackers_list').innerHTML.slice(0,3000)"), flush=True)
    if row:
        # 51734781924: right-click at group centre (1100,182, on the
        # Seeders stats) opened no menu. Right-click the announce
        # line itself, then dispatch contextmenu on it as fallback.
        # select entry first, then right-click the entry element
        try:
            pg.click(".inspector_tracker_entry", timeout=4000)
            pg.wait_for_timeout(600)
            pg.click(".inspector_tracker_entry", button="right", timeout=4000)
        except Exception as e:
            print("entry click fail", str(e)[:200], flush=True)
            pg.mouse.click(880, 170, button="right")
        pg.wait_for_timeout(1200); dump_dom(pg, "3g-row-context")
        if "Add tracker" not in pg.inner_text("body"):
            # right-click empty tier-list area below the entry
            pg.mouse.click(900, 300, button="right")
            pg.wait_for_timeout(1200); dump_dom(pg, "3g2-empty-context")
            print("empty-area context body", pg.inner_text("body")[:800], flush=True)
        if "Add tracker" not in pg.inner_text("body"):
            print("contextmenu dispatch announce", pg.evaluate("""() => {
              const els=[...document.querySelectorAll('#inspector_trackers_list *')];
              const el=els.find(e=>e.textContent.includes('seed.example.invalid') && e.children.length===0)
                || els.find(e=>e.textContent.includes('seed.example.invalid'));
              if(!el) return null;
              for (const type of ['mousedown','contextmenu','mouseup']) {
                el.dispatchEvent(new MouseEvent(type,{bubbles:true,cancelable:true,button:2,clientX:880,clientY:170}));
              }
              return el.tagName+' '+el.className; }"""), flush=True)
            pg.wait_for_timeout(1200); dump_dom(pg, "3h-announce-context")
        print("context body", pg.inner_text("body")[:1500], flush=True)
    print("inspector js probe", pg.evaluate("""async () => {
      const urls=['/transmission/web/javascript/inspector.js','/transmission/web/javascript/transmission.js'];
      const out={};
      for (const u of urls){ try{ const t=await (await fetch(u)).text();
        out[u]={len:t.length,add:[...t.matchAll(/.{0,40}(addTracker|trackerAdd|Add tracker|tracker-add).{0,60}/gi)].map(m=>m[0])}; }
        catch(e){ out[u]=String(e); } }
      return out; }"""), flush=True)
    print("add tracker els", pg.evaluate("""() =>
      [...document.querySelectorAll('*')].filter(e=>e.children.length===0 &&
        /add tracker/i.test(e.textContent)).map(e=>e.tagName+' '+e.className+' '+e.id+' vis='+(e.offsetWidth>0))"""), flush=True)
    pre_clicked = pg.evaluate("""() => {
      const el=[...document.querySelectorAll('*')].find(e=>e.children.length===0 &&
        /add tracker/i.test(e.textContent));
      if(el){ el.click(); return el.tagName+' '+el.className; } return null; }""")
    print("add tracker js direct", pre_clicked, flush=True)
    if not pre_clicked:
        pre_clicked = click_any(pg, ["text=Add tracker", "text=Add Tracker"],
                                ["Add tracker"], "row-context-add") if row else False
    clicked = "row-context" if pre_clicked else pg.evaluate("""() => {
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
    print("after add (raw, incl seed)", get(), flush=True)
    # Remove the seeded tracker through the web UI context menu.
    for attempt in range(3):
        if SEED_TRACKER not in get().get("trackers", []):
            break
        row = pg.evaluate("""() => {
          const els=[...document.querySelectorAll('#inspector_trackers_list *')];
          const el=els.find(e=>e.textContent.includes('seed.example.invalid'));
          if(!el) return null; const r=el.getBoundingClientRect();
          return [r.x+r.width/2, r.y+r.height/2]; }""")
        print("seed row for remove", attempt, row, flush=True)
        if not row:
            break
        pg.mouse.click(row[0], row[1], button="left"); pg.wait_for_timeout(600)
        pg.mouse.click(row[0], row[1], button="right"); pg.wait_for_timeout(1000)
        dump_dom(pg, f"7-remove-context{attempt}")
        print("remove context body", pg.inner_text("body")[:1200], flush=True)
        if not click_any(pg, ["text=Remove tracker", "text=Remove Tracker",
                              "text=Remove"], ["Remove tracker", "Remove"],
                         "remove-seed"):
            break
        pg.wait_for_timeout(1500); dump_dom(pg, f"8-removed{attempt}")
    print("after remove-seed attempt (raw)", get(), flush=True)
    b.close()

after = get()
for _ in range(15):
    if after.get("trackers"):
        break
    time.sleep(1); after = get()
print("website after", after, flush=True)
json.dump({"tag": "website", "before": before, "after": after},
          open(f"{EVID}/website-result.json", "w"), indent=2)
