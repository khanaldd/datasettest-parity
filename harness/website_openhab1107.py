#!/usr/bin/env python3
"""openhab-1107 website: BasicUI setpoint + twice (70F->72F). Dumps buttons;
falls back to range/keyboard if BasicUI renders a slider instead."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from website_common import run_website, slider_keyboard
from prove_openhab1107 import CFG, wait_thing
def act(pg, dom):
    # BasicUI 2.4 setpoint buttons are icon glyphs with classes
    # mdl-form__setpoint--up/down, not "+" text (51751101183).
    ups = [b for b in dom["buttons"] if "setpoint--up" in b["cls"]]
    print("setpoint up buttons", ups, flush=True)
    if ups:
        # JS .click() sent no command (51754714100: state unchanged).
        # Use real Playwright clicks + log item REST traffic.
        pg.on("request", lambda r: print("WEBREQ", r.method, r.url,
              (r.post_data or "")[:200], flush=True)
              if "/rest/items" in r.url else None)
        pg.on("response", lambda r: print("WEBRESP", r.status, r.url, flush=True)
              if "/rest/items" in r.url else None)
        for i in range(2):
            pg.click(".mdl-form__setpoint--up")
            pg.wait_for_timeout(2500)
            print("web body after up", i,
                  pg.evaluate("() => document.body.innerText")[:300], flush=True)
            pg.screenshot(path=f"{os.environ.get('EVIDENCE_DIR','evidence')}/web-plus{i}.png")
        return "basicui-setpoint-up-x2"
    plus = [b for b in dom["buttons"] if b["t"] == "+"]
    print("plus buttons", plus, flush=True)
    if plus:
        for i in range(2):
            pg.evaluate("""() => { const b=[...document.querySelectorAll('button,a')]
              .find(e=>e.textContent.trim()==='+'); if(b) b.click(); }""")
            pg.wait_for_timeout(1200)
            pg.screenshot(path=f"{os.environ.get('EVIDENCE_DIR','evidence')}/web-plus{i}.png")
        return "basicui-setpoint-plus-x2"
    # setpoint rendered as range/slider: Home=min50 then 22 rights to 72 (step1)
    return slider_keyboard(pg, dom, 22, end=False)
if __name__ == "__main__":
    wait_thing(); run_website(CFG, act)
