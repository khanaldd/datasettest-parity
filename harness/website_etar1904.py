#!/usr/bin/env python3
"""etar-1904 website: NC Calendar web create 'Dentist' 2026-08-20
10:00-11:00 in Personal; expect DTSTART_date 2026-08-20.

Fix after full runs 51362591012/51373499153/51384627105/51395499050:
buggy wrong 3/3, fixed right 3/3, second-route wrong, but website
null every time -- the old script went straight to /apps/calendar/,
never closed the first-run wizard, and clicked a non-existent
'New event' button, so no event was ever created. This follows the
proven kashcal-292/363 NC Calendar pattern: /login, calendar,
verified close_wizard, [aria-label='Create new event'], editor-scoped
clicks, More details, date/time inputs set with format detection
(simplecalendar-2103 set_start_datetime) and verified by re-read,
Save via click_button. Made-up account only."""
import json, os, re, sys, time
sys.path.insert(0, os.path.dirname(__file__))
from prove_etar1904 import seed, get, PORT, CHOSEN
from common import USER, PASS
from web_common import *  # noqa: F401,F403
from nc_cal_b2 import close_wizard, editor_dump, click_button, close_toasts
from playwright.sync_api import sync_playwright

BASE = f'http://127.0.0.1:{PORT}'


def inputs_info(pg, tag):
    info = pg.evaluate("""() => [...document.querySelectorAll('input')]
      .map((e,i)=>{const r=e.getBoundingClientRect();
        return {i, type:e.type, value:e.value, ph:e.placeholder||'',
          aria:e.getAttribute('aria-label')||'', name:e.name||'',
          x:Math.round(r.x), y:Math.round(r.y),
          w:Math.round(r.width), h:Math.round(r.height)};})
      .filter(e=>e.w>0 && e.h>0)""")
    print("INPUTS", tag, json.dumps(info)[:4000], flush=True)
    return info


def _type_into(pg, idx, val, tag):
    loc = pg.locator("input").nth(idx)
    loc.click(timeout=5000)
    pg.keyboard.press("Control+A")
    try:
        loc.fill(val, timeout=5000)
    except Exception as e:
        print("fill miss, typing", tag, e, flush=True)
        pg.keyboard.type(val, delay=40)
    pg.keyboard.press("Tab")
    pg.wait_for_timeout(800)
    print("typed", tag, idx, repr(val), flush=True)


def _fmt_date(day, sample):
    if re.match(r"\d{4}-\d{2}-\d{2}", sample or ""):
        return day.isoformat()
    if re.match(r"\d{1,2}\.\d{1,2}\.\d{4}", sample or ""):
        return day.strftime("%d.%m.%Y")
    if re.match(r"[A-Z][a-z]{2} \d{1,2}, \d{4}", sample or ""):
        return day.strftime("%b %-d, %Y")
    return day.strftime("%m/%d/%Y")


def _fmt_time(hhmm, sample):
    h, m = (int(x) for x in hhmm.split(":"))
    if sample and re.search(r"[AP]M", sample, re.I):
        ap = "PM" if h >= 12 else "AM"
        return f"{h % 12 or 12}:{m:02d} {ap}"
    return hhmm


def set_datetime(pg, day, start, end, tag):
    info = inputs_info(pg, tag + "-before")
    dates = [e for e in info if e["x"] >= 200 and (
        e["type"] == "date"
        or "date" in (e.get("aria") or "").lower()
        or re.search(r"\d{1,2}[/.-]\d{1,2}[/.-]\d{2,4}|\d{4}-\d{2}-\d{2}"
                     r"|[A-Z][a-z]{2} \d{1,2}, \d{4}", e["value"] or ""))]
    times = [e for e in info if e["x"] >= 200 and (
        e["type"] == "time"
        or "time" in (e.get("aria") or "").lower()
        or re.fullmatch(r"\d{1,2}:\d{2}(\s*[AP]M)?",
                        (e["value"] or "").strip()))]
    print("datetime fields", tag, "dates", dates, "times", times,
          flush=True)
    if not dates:
        raise RuntimeError(f"website gate: no date input (inputs={info})")
    if not times:
        raise RuntimeError(f"website gate: no time input (inputs={info})")
    want_date = _fmt_date(day, dates[0]["value"])
    _type_into(pg, dates[0]["i"], want_date, tag + "-start-date")
    _type_into(pg, times[0]["i"], _fmt_time(start, times[0]["value"]),
               tag + "-start-time")
    if len(dates) > 1:
        _type_into(pg, dates[1]["i"],
                   _fmt_date(day, dates[1]["value"]), tag + "-end-date")
    if len(times) > 1:
        _type_into(pg, times[1]["i"], _fmt_time(end, times[1]["value"]),
                   tag + "-end-time")
    after = inputs_info(pg, tag + "-after")
    editor_dump(pg, tag + "-datetime-set")
    got = [e["value"] for e in after if e["i"] == dates[0]["i"]]
    print("date verify", tag, "want", want_date, "got", got, flush=True)
    if not got or got[0] not in (want_date, day.isoformat()):
        _type_into(pg, dates[0]["i"], day.isoformat(), tag + "-date-iso")
        after = inputs_info(pg, tag + "-after-iso")
        got = [e["value"] for e in after if e["i"] == dates[0]["i"]]
        print("date verify iso", tag, "got", got, flush=True)
        if not got or got[0] not in (want_date, day.isoformat()):
            raise RuntimeError(
                f"website gate: date set failed want={want_date} got={got}")


before = seed(); print("website before", before, flush=True)
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    pg.goto(BASE + "/login", wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(3000); login_generic(pg, USER, PASS, "web-login")
    pg.goto(BASE + "/apps/calendar/", wait_until="networkidle",
            timeout=90000)
    pg.wait_for_timeout(6000); dump_dom(pg, "calendar")
    close_wizard(pg)
    dump_dom(pg, "calendar2")
    if MODE != "explore":
        click_any(pg, ["[aria-label='Create new event']",
                       "button:has-text('New event')",
                       "[aria-label*='New event' i]"], "new-event")
        pg.wait_for_timeout(3000); editor_dump(pg, "event-form")
        close_toasts(pg)
        try:
            fill_by_label(pg, "title", "Dentist", "title")
        except Exception as e:
            print("title fill_by_label miss", e, flush=True)
            fill_any(pg, ["input[placeholder*='title' i]",
                          "input[aria-label*='title' i]"],
                     "Dentist", "title2")
        pg.wait_for_timeout(1000); editor_dump(pg, "event-titled")
        try:
            click_button(pg, ["More details"], "more-details")
            pg.wait_for_timeout(3000); editor_dump(pg, "full-editor")
        except Exception as e:
            print("more details miss (popover may suffice)", e, flush=True)
        set_datetime(pg, CHOSEN, "10:00", "11:00", "create")
        editor_dump(pg, "before-save")
        click_button(pg, ["Save", "Create", "Update"], "save-create")
        pg.wait_for_timeout(6000); dump_dom(pg, "after-save")
        print("after save get", get(), flush=True)
        close_wizard(pg, "wizard2")
        dump_dom(pg, "after-save2")
    b.close()
after = get()
for _ in range(5):
    if after.get("DTSTART_date"):
        break
    time.sleep(3); after = get()
write_result(before, after)
