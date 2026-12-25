#!/usr/bin/env python3
"""transmissionremote-78 website arm, Transmission 4.0.6 web client.

CONT2F-RETRY: 3.00 WebUI has no add-tracker at all (51781335122
inspector.js probe: no addTracker/trackerAdd). Server moved to
4.0.6 for all arms (disclosed in compose/case.json). Same task:
select seeded torrent > inspector/details > trackers > add
udp://tracker.example.invalid:6969/announce, expect stored verbatim.
Explore-lock: DOM dump + screenshot every stage, exact-text clicks,
context-menu attempts on tracker list/row, native prompt auto-accept.
Seed tracker via RPC only as fallback if empty-list context menu has
no Add (disclosed); then remove it via the same web UI.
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
      buttons: [...document.querySelectorAll('button,a,[role=button],[role=tab],li')]
        .map(e=>({t:e.textContent.trim().slice(0,60),id:e.id,cls:String(e.className).slice(0,40),title:e.title}))
        .filter(x=>x.t||x.id||x.title),
      inputs: [...document.querySelectorAll('input,textarea')]
        .map(i=>({id:i.id,name:i.name,type:i.type,value:i.value,visible:!!(i.offsetWidth||i.offsetHeight)})),
      text: document.body.innerText.slice(0,3000)})""")
    print("DOM", name, json.dumps(info)[:6000], flush=True)
    return info

def click_text(pg, texts, name):
    for txt in texts:
        ok = pg.evaluate("""(txt) => {
          const els=[...document.querySelectorAll('button,a,[role=button],[role=tab],li,div,span')];
          const el=els.find(e=>e.textContent.trim()===txt && (e.offsetWidth||e.offsetHeight));
          if(el){ el.click(); return el.tagName+' '+el.className; } return null; }""", txt)
        print("click", name, txt, ok, flush=True)
        if ok:
            return True
    return False

def body_has(pg, s):
    return s.lower() in pg.inner_text("body").lower()

def try_add_tracker(pg, label):
    """Open trackers pane + context menus; click Add tracker if present."""
    dump_dom(pg, label + "-trackers")
    # JS bundle probe: does this web client implement tracker add?
    print("bundle probe", pg.evaluate("""async () => {
      const srcs=[...document.querySelectorAll('script[src]')].map(s=>s.src);
      const out={srcs};
      for (const u of srcs.slice(0,6)){ try{ const t=await (await fetch(u)).text();
        out[u.split('/').pop()]={len:t.length,
          add:[...t.matchAll(/.{0,30}(addTracker|trackerAdd|Add tracker|editTrackers|Edit trackers).{0,40}/gi)].map(m=>m[0]).slice(0,8)}; }
        catch(e){ out[u]=String(e); } }
      return out; }"""), flush=True)
    if click_text(pg, ["Add tracker", "Add Tracker", "Edit trackers", "Edit Trackers"], label + "-add-direct"):
        return True
    # right-clicks: tracker row/list, inspector pane, torrent row
    targets = pg.evaluate("""() => {
      const out=[];
      const sels=['[class*=tracker]','[id*=tracker]','[class*=inspector]','[class*=torrent]'];
      for (const sel of sels) for (const e of document.querySelectorAll(sel)) {
        const r=e.getBoundingClientRect();
        if (r.width>40 && r.height>10) out.push([sel, r.x+r.width/2, r.y+Math.min(r.height/2,60)]);
        if (out.length>=8) return out;
      }
      return out; }""")
    print("context targets", targets, flush=True)
    for i, (sel, x, y) in enumerate(targets):
        pg.mouse.click(x, y, button="right"); pg.wait_for_timeout(1000)
        dump_dom(pg, f"{label}-ctx{i}")
        print("ctx body", pg.inner_text("body")[:1000], flush=True)
        if click_text(pg, ["Add tracker", "Add Tracker", "Edit trackers", "Edit Trackers"], f"{label}-ctx{i}-add"):
            return True
        pg.keyboard.press("Escape"); pg.wait_for_timeout(400)
    return False

before = seed(); print("website before", before, flush=True)
seeded = False
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(viewport={"width": 1400, "height": 1100})
    pg.on("dialog", lambda d: (print("native dialog:", d.type, d.message, flush=True),
                               d.accept(TRACKER)))
    pg.goto("http://127.0.0.1:12110/transmission/web/", wait_until="networkidle", timeout=60000)
    pg.wait_for_timeout(3000); dump_dom(pg, "0-list")
    if not click_text(pg, ["Parity Tracker 78"], "torrent-row"):
        try:
            pg.click("text=Parity Tracker 78", timeout=5000)
        except Exception as e:
            raise RuntimeError(f"seeded torrent row not found: {e}")
    pg.wait_for_timeout(1500); dump_dom(pg, "1-selected")
    # inspector/details: toolbar button by title/aria, else 'i' hotkey
    opened = pg.evaluate("""() => {
      const els=[...document.querySelectorAll('button,a,[role=button]')];
      const el=els.find(e=>/inspector|details|properties/i.test(
        (e.title||'')+' '+(e.getAttribute('aria-label')||'')+' '+e.id+' '+e.className));
      if(el){ el.click(); return el.id+' '+el.className+' '+el.title; } return null; }""")
    print("inspector open", opened, flush=True)
    if not opened:
        pg.keyboard.press("i")
    pg.wait_for_timeout(2000); dump_dom(pg, "2-inspector")
    click_text(pg, ["Trackers", "Tiers"], "trackers-tab")
    pg.wait_for_timeout(1500)
    clicked = try_add_tracker(pg, "3")
    if not clicked:
        # fallback: seed one tracker via RPC (disclosed) so list has a
        # row, reload, retry; remove seed via web UI afterwards.
        ids = [t["id"] for t in torrents() if t["name"] == "Parity Tracker 78"]
        print("seed existing tracker", rpc("torrent-set", {"ids": ids, "trackerAdd": [SEED_TRACKER]}), flush=True)
        seeded = True
        print("website before+seed-tracker", get(), flush=True)
        pg.reload(wait_until="networkidle"); pg.wait_for_timeout(3000)
        click_text(pg, ["Parity Tracker 78"], "torrent-row2")
        pg.wait_for_timeout(1500)
        opened = pg.evaluate("""() => {
          const els=[...document.querySelectorAll('button,a,[role=button]')];
          const el=els.find(e=>/inspector|details|properties/i.test(
            (e.title||'')+' '+(e.getAttribute('aria-label')||'')+' '+e.id+' '+e.className));
          if(el){ el.click(); return true; } return null; }""")
        if not opened:
            pg.keyboard.press("i")
        pg.wait_for_timeout(2000)
        click_text(pg, ["Trackers", "Tiers"], "trackers-tab2")
        pg.wait_for_timeout(1500)
        clicked = try_add_tracker(pg, "3b")
    if not clicked:
        raise RuntimeError("Add tracker not found in Transmission 4.0.6 WebUI (see web-3 dumps)")
    pg.wait_for_timeout(1500); info = dump_dom(pg, "4-add-dialog")
    visible = [i for i in info["inputs"] if i["visible"] and i["type"] in ("text", "", "url")]
    if visible:
        # edit-trackers dialog may be a textarea listing trackers: append
        filled = pg.evaluate("""(url) => {
          const inputs=[...document.querySelectorAll('input,textarea')]
            .filter(i=>(i.offsetWidth||i.offsetHeight) && ['text','url',''].includes(i.type));
          const el=inputs[inputs.length-1];
          if(!el) return false;
          el.focus();
          el.value = el.value && el.tagName==='TEXTAREA'
            ? el.value.replace(/\\s+$/,'') + '\\n\\n' + url : url;
          el.dispatchEvent(new Event('input',{bubbles:true}));
          el.dispatchEvent(new Event('change',{bubbles:true}));
          return el.id || el.name || el.tagName; }""", TRACKER)
        print("filled tracker input:", filled, flush=True)
        pg.wait_for_timeout(800); dump_dom(pg, "5-filled")
        if not click_text(pg, ["Add", "OK", "Save", "Apply"], "confirm-add"):
            pg.keyboard.press("Enter"); print("confirm via Enter", flush=True)
    pg.wait_for_timeout(2500); dump_dom(pg, "6-after")
    print("after add (raw)", get(), flush=True)
    if seeded and SEED_TRACKER in get().get("trackers", []):
        # remove seed via web UI context menu on its row
        for attempt in range(3):
            if SEED_TRACKER not in get().get("trackers", []):
                break
            pt = pg.evaluate("""() => {
              const els=[...document.querySelectorAll('*')];
              const el=els.find(e=>e.children.length===0 &&
                e.textContent.includes('seed.example.invalid'));
              if(!el) return null; const r=el.getBoundingClientRect();
              return [r.x+r.width/2, r.y+r.height/2]; }""")
            print("seed row for remove", attempt, pt, flush=True)
            if not pt:
                break
            pg.mouse.click(pt[0], pt[1]); pg.wait_for_timeout(600)
            pg.mouse.click(pt[0], pt[1], button="right"); pg.wait_for_timeout(1000)
            dump_dom(pg, f"7-remove-ctx{attempt}")
            if not click_text(pg, ["Remove tracker", "Remove Tracker", "Remove"], "remove-seed"):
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
