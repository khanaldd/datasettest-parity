#!/usr/bin/env python3
"""calendula-248 website kill-check: NC Calendar web, seeded weekly
series Mondays Jan4-Feb8 10:00Z. Delete Jan11 occurrence only, then
edit Jan4 (master) start 10:00->11:00 entire series/all future.
Right = Jan11 absent, rest 11:00. TZ UTC."""
import json, os, re, sys, time
sys.path.insert(0, os.path.dirname(__file__))
from prove_calendula248 import seed, get, PORT, TITLE, RIGHT
from common import USER, PASS
from web_common import *  # noqa: F401,F403
from nc_cal_b2 import close_wizard, editor_dump, click_button, close_toasts
from playwright.sync_api import sync_playwright

BASE = f"http://127.0.0.1:{PORT}"

def inputs_info(pg, tag):
    info = pg.evaluate("""() => [...document.querySelectorAll('input')]
      .map((e,i)=>{const r=e.getBoundingClientRect();
        return {i,type:e.type,value:e.value,ph:e.placeholder||'',
          aria:e.getAttribute('aria-label')||'',
          x:Math.round(r.x),y:Math.round(r.y),
          w:Math.round(r.width),h:Math.round(r.height)};})
      .filter(e=>e.w>0&&e.h>0)""")
    print("INPUTS", tag, json.dumps(info)[:3500], flush=True)
    return info

def buttons_exact(pg, label):
    return pg.evaluate("""(label) => [...document.querySelectorAll(
      'button,[role=button],[role=menuitem],a')]
      .filter(e=>e.textContent.trim()===label ||
        (e.getAttribute('aria-label')||'')===label)
      .map(e=>{const r=e.getBoundingClientRect();
        return {x:r.x+r.width/2,y:r.y+r.height/2,rx:r.x,ry:r.y,
          w:r.width,h:r.height};}).filter(c=>c.w>0&&c.h>0)""", label)

def click_label(pg, labels, tag):
    for lab in labels:
        cands = [c for c in buttons_exact(pg, lab) if c["rx"] >= 200]
        print("CLICK LABEL", tag, lab, cands, flush=True)
        if cands:
            if "all future" in lab or "entire series" in lab:
                pg.evaluate("""(label) => {const b=[...document
                  .querySelectorAll('button')]
                  .find(e=>e.textContent.trim()===label);
                  if(b) setTimeout(()=>b.click(),50); return !!b;}""", lab)
                time.sleep(8)
            else:
                pg.mouse.click(cands[-1]["x"], cands[-1]["y"])
                pg.wait_for_timeout(3000)
            return lab
    return None

def goto_month(pg, tag):
    for url in (f"{BASE}/apps/calendar/dayGridMonth/2027-01-11",
                f"{BASE}/apps/calendar/timeGridWeek/2027-01-11",
                f"{BASE}/apps/calendar/"):
        pg.goto(url, wait_until="networkidle", timeout=90000)
        pg.wait_for_timeout(4000); close_wizard(pg, tag + "-wizard")
        dump_dom(pg, tag + "-month")
        print("goto_month", url, "landed", pg.url, flush=True)
        if "dayGridMonth" in pg.url or "timeGridWeek" in pg.url:
            return
    return

def occurrence_rects(pg, tag):
    rects = pg.evaluate("""(title) => {const out=[];
      for (const e of document.querySelectorAll('*')) {
        const t=(e.textContent||'').trim();
        const aria=e.getAttribute&&(e.getAttribute('aria-label')||'');
        if (t!==title && !aria.startsWith(title) &&
            !t.startsWith('10:00 '+title) && !t.startsWith('11:00 '+title))
          continue;
        const r=e.getBoundingClientRect();
        if (r.width>0&&r.height>0&&r.x>=300)
          out.push({x:r.x+r.width/2,y:r.y+r.height/2,rx:r.x,ry:r.y,
            w:r.width,h:r.height,aria,t:t.slice(0,60)});}
      return out;}""", TITLE)
    rects.sort(key=lambda c: (round(c["rx"]), round(c["ry"]),
                              c["w"] * c["h"]))
    dedup = []
    for c in rects:
        if any(abs(c["x"] - d["x"]) < 30 and abs(c["y"] - d["y"]) < 30
               for d in dedup):
            continue
        dedup.append(c)
    dedup.sort(key=lambda c: (round(c["ry"] / 40), c["rx"]))
    print("OCCURRENCES", tag, json.dumps(dedup)[:3000], flush=True)
    return dedup

def open_nth(pg, nth, tag):
    goto_month(pg, tag)
    rects = occurrence_rects(pg, tag)
    if nth >= len(rects):
        raise RuntimeError(f"{tag}: occurrence nth={nth} not visible "
                           f"rects={rects}")
    pg.mouse.click(rects[nth]["x"], rects[nth]["y"])
    pg.wait_for_timeout(3000); editor_dump(pg, tag + "-popover")
    close_toasts(pg)

def set_times(pg, start, end, tag):
    info = inputs_info(pg, tag + "-before")
    times = [e for e in info if e["x"] >= 200 and (
        e["type"] == "time" or "time" in (e.get("aria") or "").lower()
        or re.fullmatch(r"\d{1,2}:\d{2}(\s*[AP]M)?",
                        (e["value"] or "").strip()))]
    print("time fields", tag, times, flush=True)
    if not times:
        raise RuntimeError(f"website gate: no time input {info}")
    def fmt(hhmm, sample):
        h, m = (int(x) for x in hhmm.split(":"))
        if sample and re.search(r"[AP]M", sample, re.I):
            return f"{h % 12 or 12}:{m:02d} {'PM' if h >= 12 else 'AM'}"
        return hhmm
    for idx, val in [(times[0]["i"], fmt(start, times[0]["value"]))] + \
            ([(times[1]["i"], fmt(end, times[1]["value"]))]
             if len(times) > 1 else []):
        loc = pg.locator("input").nth(idx)
        loc.click(timeout=5000); pg.keyboard.press("Control+A")
        try:
            loc.fill(val, timeout=5000)
        except Exception as e:
            print("fill miss typing", e, flush=True)
            pg.keyboard.type(val, delay=40)
        pg.keyboard.press("Tab"); pg.wait_for_timeout(800)
    inputs_info(pg, tag + "-after")
    editor_dump(pg, tag + "-times-set")

before = seed(); print("website before", before, flush=True)
after = None
try:
    with sync_playwright() as p:
        b = p.chromium.launch(headless=True)
        ctx = b.new_context(viewport={"width": 1280, "height": 900},
                            timezone_id="UTC", locale="en-US")
        pg = ctx.new_page()
        pg.goto(BASE + "/login", wait_until="networkidle", timeout=90000)
        pg.wait_for_timeout(3000); login_generic(pg, USER, PASS, "web-login")
        pg.goto(BASE + "/apps/calendar/", wait_until="networkidle",
                timeout=90000)
        pg.wait_for_timeout(6000); dump_dom(pg, "calendar")
        close_wizard(pg); dump_dom(pg, "calendar2")
        if MODE != "explore":
            # delete Jan 11 (nth=1 in Jan month view: Jan4, Jan11, ...)
            open_nth(pg, 1, "del11")
            lab = click_label(pg, ["Delete this occurrence"], "del-scope")
            if not lab:
                click_label(pg, ["Actions", "More actions",
                                 "More options"], "del-menu")
                editor_dump(pg, "del-menu-open")
                lab = click_label(pg, ["Delete this occurrence",
                                       "Delete"], "del2")
            if lab == "Delete":
                editor_dump(pg, "del-after")
                click_label(pg, ["Delete this occurrence",
                                 "This occurrence only"], "del-scope2")
            click_label(pg, ["Delete", "OK", "Confirm"], "del-confirm")
            pg.wait_for_timeout(3000); dump_dom(pg, "after-delete")
            print("after delete state", get(), flush=True)
            # edit master Jan4 nth=0, 10:00 -> 11:00 entire series
            open_nth(pg, 0, "edit-series")
            info = inputs_info(pg, "edit-popover")
            if not [e for e in info if e["type"] in ("time", "date")]:
                click_button(pg, ["Edit"], "edit-open")
                pg.wait_for_timeout(3000); editor_dump(pg, "editor")
            try:
                click_button(pg, ["More details"], "more-details")
                pg.wait_for_timeout(3000); editor_dump(pg, "full-editor")
            except Exception as e:
                print("more details miss", e, flush=True)
            set_times(pg, "11:00", "12:00", "retime")
            lab = click_label(pg, ["Update entire series",
                                   "Update this and all future",
                                   "Update all occurrences"], "scope")
            if not lab:
                click_button(pg, ["Save", "Update"], "save")
                pg.wait_for_timeout(3000); editor_dump(pg, "after-save")
                lab = click_label(pg, ["Update entire series",
                                       "Update this and all future",
                                       "Update all occurrences",
                                       "All occurrences"], "scope2")
            print("scope clicked", lab, flush=True)
            time.sleep(5)
        try:
            b.close()
        except Exception as e:
            print("browser close miss", e, flush=True)
    after = get()
    for _ in range(5):
        if after == RIGHT:
            break
        time.sleep(3); after = get()
    print("website after", after, "right", RIGHT, flush=True)
    if MODE != "explore" and after != RIGHT:
        raise RuntimeError(f"KILL-CHECK FAILED website {after} != {RIGHT}")
except Exception as e:
    after = get()
    print("KILL-CHECK FAILED:", e, "after", after, flush=True)
    json.dump({"status": "KILL-CHECK FAILED", "reason": str(e),
               "before": before, "after": after, "right": RIGHT},
              open(f"{EVID}/kill-check.json", "w"), indent=2)
    write_result(before, after)
    sys.exit(1)
write_result(before, after)
print("KILL-CHECK PASSED", after, flush=True)
