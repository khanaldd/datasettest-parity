#!/usr/bin/env python3
"""Team B2 Nextcloud Calendar website helpers.

Fixes from kashcal-292 website run 51379802747 / kashcal-363
51379787814: (1) first-run wizard modal stayed over the calendar
after a bare [aria-label='Close'] click, intercepting real clicks;
(2) JS leaf-text click on 'Personal' hit the sidebar calendar
visibility toggle (x<300), never the editor calendar selector, so
events landed in Personal. All clicks here are real mouse clicks
scoped to the editor area (x>=320) and verified in the DOM.
"""
import json
from web_common import dump_dom


def _wizard_present(pg):
    return pg.evaluate("""() => /A collaboration platform|Introducing the new/
      .test(document.body.innerText)""")

def close_wizard(pg, tag="wizard"):
    # Wizard renders delayed and opens on an intro slide with no
    # visible X (51381916550); earlier bare Close click left it up
    # (51379802747). Wait for it, advance/close, verify gone.
    for i in range(10):
        if _wizard_present(pg):
            break
        pg.wait_for_timeout(1000)
    for i in range(6):
        present = _wizard_present(pg)
        print("wizard present", i, present, flush=True)
        if not present:
            return True
        info = pg.evaluate("""() => {
          const btns=[...document.querySelectorAll(
            "button[aria-label='Close']")].map(b=>{
              const r=b.getBoundingClientRect();
              return {x:r.x+r.width/2, y:r.y+r.height/2,
                      w:r.width, h:r.height,
                      cls:(b.className||'').toString().slice(0,60)};});
          const h=[...document.querySelectorAll('*')].find(e=>
            e.children.length==0 &&
            /A collaboration platform|Introducing the new/
              .test(e.textContent));
          let modal=null;
          if(h){ let n=h;
            for(let d=0; d<12 && n; d++, n=n.parentElement){
              if(/modal/i.test((n.className||'').toString())) modal=n;
            } }
          const mr=modal?modal.getBoundingClientRect():null;
          return {btns, modal: mr?{x:mr.x+mr.width/2,y:mr.y+mr.height/2,
            w:mr.width,h:mr.height,
            cls:(modal.className||'').toString().slice(0,80)}:null};
        }""")
        print("wizard info", info, flush=True)
        vis = [b for b in info["btns"] if b["w"] > 0 and b["h"] > 0]
        if vis:
            pg.mouse.click(vis[-1]["x"], vis[-1]["y"])
        elif info["modal"]:
            # intro slide: click modal to advance to slide with X
            pg.mouse.click(info["modal"]["x"], info["modal"]["y"])
        else:
            pg.keyboard.press("Escape")
        pg.wait_for_timeout(1800)
        dump_dom(pg, f"{tag}-{i}")
    if _wizard_present(pg):
        removed = pg.evaluate("""() => {
          const h=[...document.querySelectorAll('*')].find(e=>
            e.children.length==0 &&
            /A collaboration platform|Introducing the new/
              .test(e.textContent));
          if(!h) return 0;
          let n=h, top=null;
          for(let d=0; d<12 && n; d++, n=n.parentElement){
            if(/modal/i.test((n.className||'').toString())) top=n;
          }
          if(top){ top.remove(); return 1; }
          return 0; }""")
        print("WIZARD overlay removed fallback", removed, flush=True)
        pg.wait_for_timeout(1000)
    return not _wizard_present(pg)

def editor_dump(pg, tag):
    info = pg.evaluate("""() => {
      const vis=e=>{const r=e.getBoundingClientRect();
        return r.width>0 && r.height>0 && r.x>=300;};
      const els=[...document.querySelectorAll(
        'button,a,input,textarea,select,[role=button],[role=option],[role=listbox],li,label')]
        .filter(vis).map(e=>{const r=e.getBoundingClientRect();
          return {tag:e.tagName, t:(e.textContent||e.value||'').trim().slice(0,60),
            aria:e.getAttribute('aria-label')||'', role:e.getAttribute('role')||'',
            cls:(e.className||'').toString().slice(0,80),
            x:Math.round(r.x), y:Math.round(r.y),
            ph:e.placeholder||'', name:e.name||''};});
      return els.slice(0,120); }""")
    print("EDITOR", tag, json.dumps(info)[:6000], flush=True)
    dump_dom(pg, tag)
    return info


def close_toasts(pg):
    # Timezone toast overlays top-right Save / calendar selector
    # (kashcal-292/363 attempt 2, 51382610832/51382623983).
    for _ in range(3):
        pts = pg.evaluate("""() => [...document.querySelectorAll(
          '.toast-close,button[aria-label=Close]')]
          .map(b=>{const r=b.getBoundingClientRect();
            return {x:r.x+r.width/2,y:r.y+r.height/2,w:r.width,
              cls:(b.className||'').toString()};})
          .filter(c=>c.w>0 && /toast/.test(c.cls))""")
        if not pts:
            return
        print("close_toasts", pts, flush=True)
        pg.mouse.click(pts[0]["x"], pts[0]["y"])
        pg.wait_for_timeout(700)


def click_text(pg, text, tag, min_x=320):
    """Real mouse click on exact-text leaf at x>=min_x (editor area,
    never the sidebar). Returns rect info or raises."""
    cands = pg.evaluate("""([text, minX]) => {
      return [...document.querySelectorAll('*')]
        .filter(e=>e.children.length==0 &&
          e.textContent.trim()===text)
        .map(e=>{const r=e.getBoundingClientRect();
          return {x:r.x+r.width/2, y:r.y+r.height/2, rx:r.x, ry:r.y,
            w:r.width, h:r.height, tag:e.tagName,
            cls:(e.className||'').toString().slice(0,80),
            role:e.getAttribute('role')||''};})
        .filter(c=>c.w>0 && c.h>0 && c.rx>=minX); }""", [text, min_x])
    print("click_text cands", tag, text, cands, flush=True)
    if not cands:
        raise RuntimeError(f"click_text no scoped candidate {tag} {text!r}")
    c = cands[-1]
    pg.mouse.click(c["x"], c["y"])
    pg.wait_for_timeout(1500)
    return c


def try_click_text(pg, text, tag, min_x=320):
    try:
        return click_text(pg, text, tag, min_x)
    except Exception as e:
        print("try_click_text miss", tag, text, e, flush=True)
        return None


def click_button(pg, texts, tag, min_x=320):
    close_toasts(pg)
    for t in texts:
        cands = pg.evaluate("""([text, minX]) => {
          return [...document.querySelectorAll('button,[role=button]')]
            .filter(e=>e.textContent.trim()===text ||
              (e.getAttribute('aria-label')||'')===text)
            .map(e=>{const r=e.getBoundingClientRect();
              return {x:r.x+r.width/2, y:r.y+r.height/2, rx:r.x,
                w:r.width, h:r.height,
                cls:(e.className||'').toString().slice(0,80)};})
            .filter(c=>c.w>0 && c.h>0 && c.rx>=minX); }""", [t, min_x])
        print("click_button cands", tag, t, cands, flush=True)
        if cands:
            c = cands[-1]
            pg.mouse.click(c["x"], c["y"])
            pg.wait_for_timeout(1500)
            return t
    raise RuntimeError(f"click_button failed {tag} {texts}")


def pick_calendar(pg, current, target, tag):
    """Open editor calendar selector (showing `current`) and pick
    `target` from the dropdown options; verify selector shows target."""
    close_toasts(pg)
    editor_dump(pg, tag + "-before-pick")
    click_text(pg, current, tag + "-open-selector")
    pg.wait_for_timeout(1200)
    editor_dump(pg, tag + "-dropdown")
    click_text(pg, target, tag + "-pick")
    pg.wait_for_timeout(1200)
    editor_dump(pg, tag + "-picked")
    shown = pg.evaluate("""(target) => [...document.querySelectorAll('*')]
      .some(e=>e.children.length==0 && e.textContent.trim()===target &&
        e.getBoundingClientRect().x>=320 &&
        e.getBoundingClientRect().width>0)""", target)
    print("pick_calendar", tag, current, "->", target, "shown", shown,
          flush=True)
    if not shown:
        raise RuntimeError(f"calendar pick not shown {tag} {target}")
    return shown
