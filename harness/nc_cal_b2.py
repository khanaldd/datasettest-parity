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


def close_wizard(pg, tag="wizard"):
    for i in range(4):
        present = pg.evaluate(
            "() => document.body.innerText.includes('A collaboration platform')")
        print("wizard present", i, present, flush=True)
        if not present:
            return True
        # Click the X inside the wizard modal itself (ancestor of the
        # heading that also contains a Close button), real mouse click.
        rect = pg.evaluate("""() => {
          const h=[...document.querySelectorAll('*')].find(e=>
            e.children.length==0 &&
            e.textContent.includes('A collaboration platform'));
          if(!h) return null;
          let n=h;
          for(let d=0; d<10 && n; d++, n=n.parentElement){
            const b=n.querySelector("button[aria-label='Close']");
            if(b){ const r=b.getBoundingClientRect();
              return {x:r.x+r.width/2, y:r.y+r.height/2, depth:d,
                      cls:(n.className||'').toString().slice(0,120)}; }
          }
          return null; }""")
        print("wizard close rect", rect, flush=True)
        if rect:
            pg.mouse.click(rect["x"], rect["y"])
        else:
            pg.keyboard.press("Escape")
        pg.wait_for_timeout(1800)
        dump_dom(pg, f"{tag}-{i}")
    present = pg.evaluate(
        "() => document.body.innerText.includes('A collaboration platform')")
    if present:
        # Last resort: drop the unrelated overlay node only (no data
        # path touched); logged loudly so evidence stays honest.
        removed = pg.evaluate("""() => {
          const h=[...document.querySelectorAll('*')].find(e=>
            e.children.length==0 &&
            e.textContent.includes('A collaboration platform'));
          if(!h) return 0;
          let n=h, top=null;
          for(let d=0; d<12 && n; d++, n=n.parentElement){
            if(/modal/i.test((n.className||'').toString())) top=n;
          }
          if(top){ top.remove(); return 1; }
          return 0; }""")
        print("WIZARD overlay removed fallback", removed, flush=True)
        pg.wait_for_timeout(1000)
    return not pg.evaluate(
        "() => document.body.innerText.includes('A collaboration platform')")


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
