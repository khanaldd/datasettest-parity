#!/usr/bin/env python3
"""opentasks-923 website: NC Tasks web, task start 19:00 completed 20:00
2026-07-15 Europe/Berlin. Expect COMPLETED 18:00Z.
51719224239: detail pane has Set start/due date, status dropdown,
% completed; no completed-date row until status=Completed (to verify).
Clicking Set start date sets start=now with date+time text inputs."""
import os, sys, json
sys.path.insert(0, os.path.dirname(__file__))
from prove_opentasks923 import seed, get, BASE, TITLE, DATE
from common import USER, PASS
from web_common import *  # noqa: F401,F403
from nc_web_common import dismiss_nc_wizard
from playwright.sync_api import sync_playwright

def inputs(pg, tag):
    out = pg.evaluate("""() => [...document.querySelectorAll('input,textarea,select')]
      .filter(e => e.offsetParent !== null)
      .map(e => { const r=e.getBoundingClientRect();
        return {id:e.id,name:e.name,type:e.type,value:e.value,
          ph:e.placeholder||'',aria:e.getAttribute('aria-label')||'',
          x:Math.round(r.x),y:Math.round(r.y),w:Math.round(r.width)} })""")
    print("INPUTS", tag, json.dumps(out), flush=True)
    print("BODYTAIL", tag, pg.inner_text("body")[-1800:], flush=True)
    return out

def detail_inputs(pg):
    return [i for i in inputs(pg, "detail") if i["x"] > 900]

before = seed(); print("website before", before, flush=True)
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    ctx = b.new_context(viewport={"width": 1280, "height": 900},
                        timezone_id="Europe/Berlin")
    pg = ctx.new_page()
    pg.goto(BASE + "/login", wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(3000); login_generic(pg, USER, PASS, "web-login")
    dismiss_nc_wizard(pg)
    pg.goto(BASE + "/apps/tasks/", wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(5000)
    for i in range(4):
        body = pg.inner_text("body")
        if "collaboration platform" not in body and "What's new" not in body:
            break
        pg.mouse.click(919, 191); pg.wait_for_timeout(2500)
    dump_dom(pg, "tasks")
    if MODE != "explore":
        click_any(pg, ["text=Parity923"], "list")
        pg.wait_for_timeout(3000)
        inp = pg.locator("input[placeholder*='Add a task' i]").first
        inp.click(); inp.fill(TITLE); pg.keyboard.press("Enter")
        pg.wait_for_timeout(3000); dump_dom(pg, "created")
        pg.get_by_text(TITLE, exact=True).first.click()
        pg.wait_for_timeout(3000); dump_dom(pg, "task-detail")
        inputs(pg, "task-detail")

        def popup_buttons():
            return pg.evaluate("""() => [...document.querySelectorAll('button,[role=button]')]
              .filter(e => e.offsetParent !== null)
              .map(e => { const r=e.getBoundingClientRect();
                return {text:(e.innerText||'').trim().slice(0,30),
                  aria:e.getAttribute('aria-label')||'', cls:(e.className||'').toString().slice(0,80),
                  x:Math.round(r.x+r.width/2), y:Math.round(r.y+r.height/2),
                  w:Math.round(r.width), h:Math.round(r.height)} })
              .filter(b => b.x > 850 && b.y > 90)""")

        def set_datetime_row(row_label, target_hour, tag):
            # NcDateTimePicker v9 discards text input (nextcloud-vue
            # #8635; runs 51733505254/51734579719/51735746486): use
            # calendar + time-spinner popover clicks only.
            # Target date 2026-07-15, minute 00, hour target_hour Berlin.
            if row_label != "Completed":
                try_click(pg, [f"text={row_label}"], tag + "-row")
            pg.wait_for_timeout(2500); dump_dom(pg, tag + "-open")
            di = detail_inputs(pg)
            texts_in = [i for i in di if i["type"] in ("text", "date", "time", "")]
            print("ROW INPUTS", tag, texts_in, flush=True)
            locs = pg.locator("input[placeholder='Set date'], input[placeholder='Set time']")
            pane = []
            for idx in range(locs.count()):
                box = locs.nth(idx).bounding_box()
                if box and box["x"] > 900:
                    pane.append(idx)
            print("pane idx", pane, [locs.nth(i).input_value() for i in pane], flush=True)
            date_i, time_i = pane[0], pane[1]
            # --- date via calendar: prev-month until Jul, click day 15
            locs.nth(date_i).click(); pg.wait_for_timeout(1200)
            dump_dom(pg, tag + "-cal")
            # Input value does not change on month nav (51739985999:
            # 14 prev clicks landed Oct 2025); watch month label.
            for step in range(14):
                mon = pg.locator("button.dp__month_year_select").first.inner_text().strip()
                print("cal step", step, "month", mon, flush=True)
                if mon.startswith("Jul"):
                    break
                prev = pg.locator("button[aria-label='Previous month']").first
                prev.click(); pg.wait_for_timeout(700)
            # click day 15 cell (not offset/other-month)
            clicked = pg.evaluate("""() => {
              const cells=[...document.querySelectorAll('div,td,button,span')]
                .filter(e=>e.offsetParent!==null && (e.innerText||'').trim()==='15'
                  && !/offset|disabled/.test((e.className||'').toString()));
              const info=cells.map(e=>{const r=e.getBoundingClientRect();
                return {cls:(e.className||'').toString().slice(0,80),
                  x:Math.round(r.x+r.width/2),y:Math.round(r.y+r.height/2),
                  w:Math.round(r.width),h:Math.round(r.height)}})
                .filter(c=>c.x>850&&c.w<70&&c.h<70);
              return info; }""")
            print("day15 cells", clicked, flush=True)
            if not clicked:
                raise RuntimeError("day 15 cell not found")
            pg.mouse.click(clicked[0]["x"], clicked[0]["y"])
            pg.wait_for_timeout(1200)
            print("date after day click", repr(locs.nth(date_i).input_value()), flush=True)
            dump_dom(pg, tag + "-date-set")
            # --- time via spinner
            cur = locs.nth(time_i).input_value()
            print("time before", repr(cur), flush=True)
            locs.nth(time_i).click(); pg.wait_for_timeout(1200)
            dump_dom(pg, tag + "-timepop")
            btns = [b for b in popup_buttons() if "dp__" in b["cls"] or "dp--" in b["cls"]]
            print("time dp buttons", btns, flush=True)
            def find_btn(*words):
                for b in btns:
                    hay = (b["aria"] + " " + b["cls"]).lower()
                    if all(w in hay for w in words):
                        return b
                return None
            hour_up = find_btn("increment", "hour") or find_btn("hour", "up")
            hour_down = find_btn("decrement", "hour") or find_btn("hour", "down")
            min_up = find_btn("increment", "minute") or find_btn("minute", "up")
            min_down = find_btn("decrement", "minute") or find_btn("minute", "down")
            if not all([hour_up, hour_down, min_up, min_down]):
                ty = locs.nth(time_i).bounding_box()["y"]
                chev = [b for b in btns if b["w"] <= 60 and b["h"] <= 60 and b["y"] > ty + 40]
                chev.sort(key=lambda b: (b["x"], b["y"]))
                print("chevrons fallback", chev, flush=True)
                if len(chev) < 4:
                    raise RuntimeError("spinner chevrons not found " + str(btns))
                hour_up, hour_down = chev[0], chev[1]
                min_up, min_down = chev[-2], chev[-1]
            import re as _re
            def parse_time(v):
                m = _re.match(r"(\d+):(\d+)\s*(AM|PM)?", v or "")
                if not m: return None
                h, mi, ap = int(m.group(1)), int(m.group(2)), m.group(3)
                if ap == "PM" and h < 12: h += 12
                if ap == "AM" and h == 12: h = 0
                return h, mi
            # Minute spinner steps 30min (51<->21, 51739985999): set
            # minute 00 via minutes overlay cell instead.
            now = parse_time(locs.nth(time_i).input_value())
            if now and now[1] != 0:
                ov = pg.locator("button[aria-label*='Open minutes overlay']").first
                ov.click(); pg.wait_for_timeout(1000)
                dump_dom(pg, tag + "-min-overlay")
                cells = pg.evaluate("""() => [...document.querySelectorAll('div,button,span')]
                  .filter(e=>e.offsetParent!==null && (e.innerText||'').trim()==='00')
                  .map(e=>{const r=e.getBoundingClientRect();
                    return {cls:(e.className||'').toString().slice(0,80),
                      x:Math.round(r.x+r.width/2),y:Math.round(r.y+r.height/2),
                      w:Math.round(r.width),h:Math.round(r.height)}})
                  .filter(c=>c.x>850&&c.w<80&&c.h<80)""")
                print("minute 00 cells", cells, flush=True)
                if cells:
                    pg.mouse.click(cells[0]["x"], cells[0]["y"])
                    pg.wait_for_timeout(1000)
                print("after minute overlay", repr(locs.nth(time_i).input_value()), flush=True)
            for guard in range(80):
                now = parse_time(locs.nth(time_i).input_value())
                print("spinner", now, "target", target_hour, flush=True)
                if now == (target_hour, 0):
                    break
                h, mi = now
                if mi != 0:
                    raise RuntimeError(f"minute not 00 after overlay: {now}")
                b = hour_up if (target_hour - h) % 24 <= 12 else hour_down
                pg.mouse.click(b["x"], b["y"]); pg.wait_for_timeout(250)
            print("time after spinner", repr(locs.nth(time_i).input_value()), flush=True)
            # commit checkmark at right of row
            row_y = texts_in[0]["y"] + 17 if texts_in else 137
            pg.mouse.click(1215, row_y); pg.wait_for_timeout(2500)
            pg.mouse.click(1050, 700); pg.wait_for_timeout(2000)
            dump_dom(pg, tag + "-filled"); inputs(pg, tag + "-filled")

        set_datetime_row("Set start date", 19, "start")
        # Status -> Completed, then look for completion-date row
        pg.locator("input[placeholder='Select a status']").first.click()
        pg.wait_for_timeout(2000); dump_dom(pg, "status-open")
        inputs(pg, "status-open")
        pg.get_by_text("Completed", exact=True).last.click()
        pg.wait_for_timeout(3000); dump_dom(pg, "status-set")
        inputs(pg, "status-set")
        body = pg.inner_text("body")
        print("BODY after status tail", body[-1800:], flush=True)
        # Blue "Completed today at ..." row opens completion editor
        pg.locator("text=/Completed today at/").last.click()
        pg.wait_for_timeout(2500); dump_dom(pg, "completed-open")
        inputs(pg, "completed-open")
        set_datetime_row("Completed", 20, "completed")
        dump_dom(pg, "before-save"); inputs(pg, "before-save")
        pg.mouse.click(500, 400); pg.wait_for_timeout(4000)
        dump_dom(pg, "after-save")
    b.close()
after = get(); write_result(before, after)
