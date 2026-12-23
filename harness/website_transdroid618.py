#!/usr/bin/env python3
"""Website arm transdroid-618: qBittorrent 4.4.5 WebUI, same task: Add
torrent link, paste same magnet (dn=Parity%20Magnet%20Name%20618).
Expect right: {"name": "Parity Magnet Name 618"}.
Explore-style: dumps DOM controls/screenshots at each step, label/id
fallbacks. Default admin/adminadmin (made-up test account only)."""
import json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from prove_transdroid618 import seed, get, wait_get, BASE, MAGNET, USER, PASS
from playwright.sync_api import sync_playwright

EVID = os.environ.get("EVIDENCE_DIR", "evidence"); os.makedirs(EVID, exist_ok=True)

def dump_dom(pg, tag):
    info = pg.evaluate("""() => ({
      buttons: [...document.querySelectorAll('button,a,[role=button],input[type=button],input[type=submit]')]
        .map(e=>({t:(e.textContent||e.value||'').trim().slice(0,60),id:e.id,title:e.title||''})),
      inputs: [...document.querySelectorAll('input,textarea,select')]
        .map(e=>({id:e.id,name:e.name,type:e.type||e.tagName,
                  label:(e.labels&&e.labels[0]?e.labels[0].textContent.trim():'')}))
    })""")
    print("DOM", tag, json.dumps(info)[:6000], flush=True)
    pg.screenshot(path=f"{EVID}/web-{tag}.png")
    return info

def click_any(pg, sels, tag):
    for sel in sels:
        try:
            pg.click(sel, timeout=4000); print("clicked", tag, sel, flush=True); return sel
        except Exception as e:
            print("click fail", tag, sel, str(e)[:200], flush=True)
    raise RuntimeError(f"click_any failed {tag} {sels}")

before = seed(); print("website before", before, flush=True)
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    pg.goto(BASE + "/", wait_until="networkidle", timeout=60000)
    pg.wait_for_timeout(2500); dump_dom(pg, "0-login")
    for sel in ["#username", "input[name=username]"]:
        try: pg.fill(sel, USER, timeout=3000); break
        except Exception as e: print("user fill fail", sel, str(e)[:150])
    for sel in ["#password", "input[name=password]", "input[type=password]"]:
        try: pg.fill(sel, PASS, timeout=3000); break
        except Exception as e: print("pass fill fail", sel, str(e)[:150])
    click_any(pg, ["#loginButton", "button:has-text('Login')", "input[type=submit]"], "login")
    pg.wait_for_timeout(3500); dump_dom(pg, "1-main")
    click_any(pg, ["#downloadButton", "button[title*='Add Torrent Link']",
                   "[title*='torrent link' i]", "text=Add Torrent Link"], "add-link")
    pg.wait_for_timeout(2000); dump_dom(pg, "2-add-dialog")
    # 51342855331 JS dispatch crashed (Mootools); 51350261151 textarea
    # not in main frame -> dialog is an iframe. Fill in whichever frame
    # owns a visible textarea, click its Download button.
    print("frames", [f.url for f in pg.frames], flush=True)
    target = None
    for f in pg.frames:
        try:
            if f.locator("textarea:visible").count():
                target = f; break
        except Exception as e:
            print("frame probe miss", f.url, str(e)[:120], flush=True)
    if target is None:
        raise RuntimeError(f"no frame with visible textarea frames={[f.url for f in pg.frames]}")
    print("magnet frame", target.url, flush=True)
    target.fill("textarea:visible", MAGNET, timeout=10000)
    print("magnet filled via frame fill", flush=True)
    dump_dom(pg, "3-filled")
    try:
        target.click("button:text-is('Download')", timeout=5000)
        print("clicked confirm in frame", flush=True)
    except Exception as e:
        print("frame download click miss", str(e)[:200], flush=True)
        click_any(pg, ["button:text-is('Download')", "button:has-text('Download')",
                       "input[value='Download']"], "confirm")
    pg.wait_for_timeout(3000); dump_dom(pg, "4-after")
    b.close()
after = wait_get(); print("website after", after, flush=True)
json.dump({"tag": "website", "before": before, "after": after},
          open(f"{EVID}/website-result.json", "w"), indent=2)
