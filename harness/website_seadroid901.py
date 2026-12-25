#!/usr/bin/env python3
"""seadroid-901 website kill-check/arm: Seahub share dialog reopen must
show/reuse the SAME share-link token (reporter: 'In the WebUI everything
works'). Seed fresh library/folder/file via API, web login, open file share,
generate link, read token via API, close, reopen share, read token again.
after={same_token, links} judged by verdict.py right={same_token:true,links:1}.
"""
import json, os, sys, time, hashlib
sys.path.insert(0, os.path.dirname(__file__))
from prove_seadroid901 import seed, share_links, BASE, USER, PASS, LIB, FOLDER, FILE
from playwright.sync_api import sync_playwright

EVID = os.environ.get("EVIDENCE_DIR", "evidence"); os.makedirs(EVID, exist_ok=True)

def h(t): return hashlib.sha256(t.encode()).hexdigest()[:12]

def controls(pg):
    return pg.evaluate("""() => [...document.querySelectorAll('button,input,a,[role=button],i,span')]
      .map(e=>({tag:e.tagName,type:e.type||'',id:e.id||'',cls:(e.className||'').toString().slice(0,80),
        text:(e.textContent||e.value||'').trim().slice(0,60),title:e.title||'',href:e.href||''}))
      .filter(e=>e.text||e.title||e.id)""")

def click_text(pg, texts_list, timeout=6000):
    for t in texts_list:
        for sel in [f"button:has-text('{t}')", f"a:has-text('{t}')", f"text={t}"]:
            try:
                pg.click(sel, timeout=timeout); print("clicked", sel, flush=True); return True
            except Exception as e:
                print("click fail", sel, str(e)[:120], flush=True)
    return False

def open_share(pg, label):
    # hover file row to reveal action icons, then click share icon / Share text
    try:
        pg.hover(f"text={FILE}", timeout=8000)
    except Exception as e:
        print("hover fail", e, flush=True)
    pg.wait_for_timeout(1200)
    pg.screenshot(path=f"{EVID}/web-{label}-hover.png")
    print("controls", label, json.dumps(controls(pg))[:6000], flush=True)
    # share icon scoped to the file row (unscoped icon-share hits side nav
    # "Shared with me", run 51717864054)
    clicked = pg.evaluate("""(fname) => {
      const els=[...document.querySelectorAll('a,span,i,button')];
      const fileEl=els.find(e=>(e.textContent||'').trim()===fname);
      if(!fileEl) return 'no file el';
      let row=fileEl;
      for(let i=0;i<6 && row;i++){ row=row.parentElement;
        if(row && row.querySelector("[class*='icon-share'],[title='Share']")) break; }
      if(!row) return 'no row';
      const icon=row.querySelector("[class*='icon-share'],[title='Share']");
      if(!icon) return 'no icon in row: '+row.innerHTML.slice(0,500);
      (icon.closest('a,button')||icon).click();
      return 'clicked '+(icon.className||'')+' title='+(icon.title||'');
    }""", FILE)
    print("row share", clicked, flush=True)
    if str(clicked).startswith("clicked"):
        pg.wait_for_timeout(2500); return True
    if click_text(pg, ["Share"]):
        pg.wait_for_timeout(2500); return True
    return False

def main():
    repo_id = seed()
    path = f"/{FOLDER}/{FILE}"
    before = {"links": 0}
    with sync_playwright() as p:
        b = p.chromium.launch(headless=True)
        pg = b.new_page(viewport={"width": 1400, "height": 950})
        pg.goto(BASE + "/", wait_until="networkidle", timeout=90000)
        pg.wait_for_timeout(2500); pg.screenshot(path=f"{EVID}/web-0.png")
        print(pg.content()[:6000], flush=True)
        for sel, val in [("input[name=username]", USER), ("input[name=password]", PASS),
                         ("input[type=text]", USER), ("input[type=password]", PASS)]:
            try: pg.fill(sel, val, timeout=4000); print("filled", sel, flush=True)
            except Exception as e: print("fill fail", sel, str(e)[:120], flush=True)
        click_text(pg, ["Log In", "Log in", "Login"])
        pg.wait_for_timeout(4000); pg.screenshot(path=f"{EVID}/web-home.png")
        # first-login Welcome dialog blocks library clicks (run 51716098258)
        for sel in [".modal button.close", "button.close", ".modal [aria-label='Close']",
                    "[class*='modal'] [class*='close']"]:
            try: pg.click(sel, timeout=3000); print("welcome dismissed", sel, flush=True); break
            except Exception as e: print("welcome dismiss fail", sel, str(e)[:100], flush=True)
        pg.keyboard.press("Escape"); pg.wait_for_timeout(1500)
        pg.screenshot(path=f"{EVID}/web-home2.png")
        print("home controls", json.dumps(controls(pg))[:6000], flush=True)
        click_text(pg, [LIB])
        pg.wait_for_timeout(3000); pg.screenshot(path=f"{EVID}/web-lib.png")
        click_text(pg, [FOLDER])
        pg.wait_for_timeout(3000); pg.screenshot(path=f"{EVID}/web-folder.png")
        print("folder controls", json.dumps(controls(pg))[:6000], flush=True)
        if not open_share(pg, "first"):
            raise RuntimeError("could not open share dialog first time")
        pg.screenshot(path=f"{EVID}/web-share-1.png")
        print("share1 controls", json.dumps(controls(pg))[:8000], flush=True)
        print(pg.content()[:12000], flush=True)
        # generate link if needed (tab + generate button variants)
        click_text(pg, ["Download Link", "Share Link", "Share link"], timeout=3000)
        pg.wait_for_timeout(1500)
        click_text(pg, ["Generate", "Create", "Get Link", "Generate Link"], timeout=3000)
        pg.wait_for_timeout(3000)
        pg.screenshot(path=f"{EVID}/web-after-save-1.png")
        print("share1b controls", json.dumps(controls(pg))[:8000], flush=True)
        toks1 = share_links(repo_id, path)
        print("website after first", [h(t) for t in toks1], flush=True)
        if not toks1:
            raise RuntimeError("website did not create share link")
        # close dialog
        for sel in ["button.close", "[aria-label='Close']", "i.sf2-icon-x", "[class*='icon-x']"]:
            try: pg.click(sel, timeout=3000); print("closed via", sel, flush=True); break
            except Exception as e: print("close fail", sel, str(e)[:100], flush=True)
        pg.keyboard.press("Escape"); pg.wait_for_timeout(2000)
        pg.screenshot(path=f"{EVID}/web-closed.png")
        # reopen share (kill-check step)
        if not open_share(pg, "second"):
            raise RuntimeError("could not reopen share dialog")
        pg.screenshot(path=f"{EVID}/web-after-save.png")
        print("share2 controls", json.dumps(controls(pg))[:8000], flush=True)
        print(pg.content()[:12000], flush=True)
        # if a Generate button is offered again, that itself is the question:
        # click it only if no link is shown (mirrors app re-share action)
        body = pg.content()
        if toks1[0] not in body:
            print("token1 not shown in reopened dialog body", flush=True)
            click_text(pg, ["Generate", "Create", "Get Link", "Generate Link"], timeout=3000)
            pg.wait_for_timeout(3000)
            pg.screenshot(path=f"{EVID}/web-after-save-2.png")
        toks2 = share_links(repo_id, path)
        print("website after reopen", [h(t) for t in toks2], flush=True)
        b.close()
    after = {"same_token": bool(toks1 and toks2 and toks1[0] in toks2), "links": len(toks2)}
    result = {"tag": "website", "before": {**before, "first_token_hash": h(toks1[0])},
              "after": after,
              "detail": {"second_token_hashes": [h(t) for t in toks2]}}
    print("website result", result, flush=True)
    json.dump(result, open(f"{EVID}/website-result.json", "w"), indent=2)

if __name__ == "__main__":
    main()
