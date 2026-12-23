#!/usr/bin/env python3
"""Shared website-arm helpers for batch4 (LOCAL PREP ONLY, not run).
Explore-first: DOM controls + screenshot dumped at every step so actual
labels/ids are visible before a full run is trusted. Made-up accounts only."""
import json, os
EVID = os.environ.get("EVIDENCE_DIR", "evidence"); os.makedirs(EVID, exist_ok=True)
MODE = os.environ.get("MODE", "full")

def dump_dom(pg, tag):
    try:
        info = pg.evaluate("""() => ({
          title: document.title, url: location.href,
          buttons: [...document.querySelectorAll('button,a,[role=button],input[type=button],input[type=submit]')]
            .map(e=>({t:(e.textContent||e.value||'').trim().slice(0,80),id:e.id,
                      aria:e.getAttribute('aria-label')||'',title:e.title||''})).slice(0,80),
          inputs: [...document.querySelectorAll('input,textarea,select')]
            .map(e=>({id:e.id,name:e.name,type:e.type||e.tagName,
                      label:(e.labels&&e.labels[0]?e.labels[0].textContent.trim():''),
                      ph:e.placeholder||'',checked:!!e.checked,
                      opts:e.tagName=='SELECT'?[...e.options].map(o=>o.text):undefined})).slice(0,60),
          body: document.body.innerText.slice(0,2500)})""")
    except Exception as e:
        info = {"dom_error": str(e)}
    print("DOM", tag, json.dumps(info)[:7000], flush=True)
    try: pg.screenshot(path=f"{EVID}/web-{tag}.png")
    except Exception as e: print("screenshot fail", tag, e, flush=True)
    return info

def click_any(pg, sels, tag, timeout=5000):
    for sel in sels:
        try:
            pg.click(sel, timeout=timeout); print("clicked", tag, sel, flush=True)
            pg.wait_for_timeout(1200); return sel
        except Exception as e:
            print("click fail", tag, sel, str(e)[:160], flush=True)
    raise RuntimeError(f"click_any failed {tag} {sels}")

def try_click(pg, sels, tag, timeout=3000):
    try: return click_any(pg, sels, tag, timeout=timeout)
    except Exception as e: print("try_click miss", tag, e, flush=True); return None

def fill_any(pg, sels, val, tag):
    for sel in sels:
        try:
            pg.fill(sel, val, timeout=4000); print("filled", tag, sel, flush=True); return sel
        except Exception as e:
            print("fill fail", tag, sel, str(e)[:160], flush=True)
    raise RuntimeError(f"fill_any failed {tag} {sels}")

def fill_by_label(pg, pattern, val, tag):
    """JS fill: input whose id/name/label/placeholder matches regex pattern."""
    out = pg.evaluate("""([pat, val]) => {
      const re = new RegExp(pat, 'i');
      const els = [...document.querySelectorAll('input,textarea')].filter(e =>
        !['hidden','checkbox','radio','file','submit','button'].includes(e.type));
      const el = els.find(e => re.test(e.id+' '+e.name+' '+(e.placeholder||'')+' '+
        (e.labels&&e.labels[0]?e.labels[0].textContent:'')));
      if (!el) return null;
      el.focus(); el.value = val;
      el.dispatchEvent(new Event('input',{bubbles:true}));
      el.dispatchEvent(new Event('change',{bubbles:true})); el.blur();
      return {id:el.id, name:el.name, type:el.type};
    }""", [pattern, val])
    print("fill_by_label", tag, pattern, out, flush=True)
    if not out: raise RuntimeError(f"fill_by_label failed {tag} {pattern}")
    return out

def check_by_label(pg, pattern, want, tag):
    out = pg.evaluate("""([pat, want]) => {
      const re = new RegExp(pat, 'i');
      const els = [...document.querySelectorAll('input[type=checkbox],input[type=radio]')];
      const el = els.find(e => re.test(e.id+' '+e.name+' '+
        (e.labels&&e.labels[0]?e.labels[0].textContent:'')+' '+
        (e.closest('label')?e.closest('label').textContent:'')));
      if (!el) return null;
      if (el.checked !== want) el.click();
      return {id:el.id, name:el.name, checked:el.checked};
    }""", [pattern, want])
    print("check_by_label", tag, pattern, out, flush=True)
    return out

def select_by_option(pg, pattern, tag):
    """Pick first <select> option whose text matches regex; return info."""
    out = pg.evaluate("""(pat) => {
      const re = new RegExp(pat, 'i'); const seen = [];
      for (const s of document.querySelectorAll('select')) {
        const opts = [...s.options].map(o=>o.text.trim());
        seen.push({id:s.id, name:s.name, opts});
        const i = opts.findIndex(o=>re.test(o));
        if (i >= 0) { s.selectedIndex = i;
          s.dispatchEvent(new Event('change',{bubbles:true}));
          return {id:s.id, name:s.name, chosen:opts[i], seen}; }
      }
      return {chosen:null, seen};
    }""", pattern)
    print("select_by_option", tag, pattern, json.dumps(out)[:2000], flush=True)
    return out

def login_generic(pg, user, password, tag="login"):
    dump_dom(pg, tag + "-0")
    fill_any(pg, ["input[name=username]", "input#username", "input[type=email]",
                  "input[autocomplete=username]", "input[type=text]"], user, tag + "-user")
    fill_any(pg, ["input[name=password]", "input#password", "input[type=password]"],
             password, tag + "-pass")
    click_any(pg, ["#loginButton", "button:has-text('Log in')", "button:has-text('Login')",
                   "button:has-text('Sign in')", "button[type=submit]",
                   "input[type=submit]"], tag + "-submit")
    pg.wait_for_timeout(3500); dump_dom(pg, tag + "-after")

def write_result(before, after):
    out = {"tag": "website-explore" if MODE == "explore" else "website",
           "before": before, "after": after}
    json.dump(out, open(f"{EVID}/website-result.json", "w"), indent=2)
    print(json.dumps(out, indent=2), flush=True)
    return out
