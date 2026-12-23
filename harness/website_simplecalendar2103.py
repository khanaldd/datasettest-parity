#!/usr/bin/env python3
"""simplecalendar-2103 website arm = HARD KILL-CHECK (ready-to-prove,
NOT run, NOT PROVEN). Dispatch mode=website FIRST, before any APK arm.

Same sequence as the app journey in Nextcloud Calendar web at pinned
Calendar 6.6.8 (seed enforces pin): create Mon-Fri 14:00 series
'pick up kids from school', Tue occurrence -> 17:00
'Update this occurrence', Wed occurrence -> 'Delete this occurrence',
Mon (first/master) occurrence -> 16:00 'Update this and all future'
(no 'all events' button in NC web; master-anchored this-and-all-future
is the equivalent -- Thu anchor splits the series, leaves Mon 14:00,
and is NOT the right-data). CalDAV GET readback via prove script get().

KILL conditions (screening ledger S1): scope button absent, Tue/Wed
16:00 recreated, EXDATE/RECURRENCE-ID unshifted, series split, or any
final state != RIGHT. On kill: print KILL-CHECK FAILED, write
evidence/kill-check.json + website-result.json, exit nonzero. Do not
run buggy/fixed arms after a kill; no API-oracle substitution.
TZ UTC (browser + NC user + emulator). Locale en-US for exact labels."""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(__file__))
from prove_simplecalendar2103 import (seed, get, BASE, TITLE, RIGHT,
                                      MON, TUE, WED)
from common import USER, PASS
from web_common import *  # noqa: F401,F403  (MODE, EVID, dump_dom, ...)
from nc_cal_b2 import (close_wizard, editor_dump, click_text,
                       try_click_text, click_button, pick_calendar,
                       close_toasts)
from playwright.sync_api import sync_playwright

SCOPE_SEEN = []


class KillCheck(Exception):
    pass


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
    return day.strftime("%m/%d/%Y")  # en-US default


def _fmt_time(hhmm, sample):
    h, m = (int(x) for x in hhmm.split(":"))
    if sample and re.search(r"[AP]M", sample, re.I):
        ap = "PM" if h >= 12 else "AM"
        return f"{h % 12 or 12}:{m:02d} {ap}"
    return hhmm


def set_start_datetime(pg, day, hhmm, tag, date=True):
    """First date input + first time input in the editor = start.
    Format detected from existing values; verified by re-read."""
    info = inputs_info(pg, tag + "-before")
    dates = [e for e in info if e["type"] == "date"
             or "date" in (e.get("aria") or "").lower()
             and e["x"] >= 200
             or re.search(r"\d{1,2}[/.-]\d{1,2}[/.-]\d{2,4}|\d{4}-\d{2}-\d{2}|[A-Z][a-z]{2} \d{1,2}, \d{4}",
                          e["value"] or "")]
    times = [e for e in info if e["type"] == "time"
             or "time" in (e.get("aria") or "").lower() and e["x"] >= 200
             or re.fullmatch(r"\d{1,2}:\d{2}(\s*[AP]M)?",
                             (e["value"] or "").strip())]
    print("datetime fields", tag, "dates", dates, "times", times,
          flush=True)
    if date:
        if not dates:
            raise KillCheck(f"{tag}: no date input in editor "
                            f"(inputs={info})")
        _type_into(pg, dates[0]["i"], _fmt_date(day, dates[0]["value"]),
                   tag + "-date")
    if not times:
        raise KillCheck(f"{tag}: no time input in editor (inputs={info})")
    _type_into(pg, times[0]["i"], _fmt_time(hhmm, times[0]["value"]),
               tag + "-time")
    if len(times) > 1:
        # keep 1h duration: end<start (16:00 start, 15:00 end) hangs
        # NC Calendar all-future save (run 51431414901 stuck 25min)
        eh = (int(hhmm.split(":")[0]) + 1) % 24
        _type_into(pg, times[1]["i"],
                   _fmt_time(f"{eh:02d}:{hhmm.split(':')[1]}",
                             times[1]["value"]), tag + "-endtime")
    after = inputs_info(pg, tag + "-after")
    editor_dump(pg, tag + "-datetime-set")
    if date:
        want = _fmt_date(day, dates[0]["value"])
        got = [e["value"] for e in after if e["i"] == dates[0]["i"]]
        print("date verify", tag, "want", want, "got", got, flush=True)
        if not got or got[0] != want:
            # retry once with ISO format (datepicker may accept it)
            _type_into(pg, dates[0]["i"], day.isoformat(), tag + "-date-iso")
            after = inputs_info(pg, tag + "-after-iso")
            got = [e["value"] for e in after if e["i"] == dates[0]["i"]]
            print("date verify iso", tag, "got", got, flush=True)
            if not got or got[0] not in (want, day.isoformat()):
                raise KillCheck(
                    f"{tag}: harness-route date set failed want={want} "
                    f"got={got} (not a scope kill)")


def buttons_exact(pg, label):
    return pg.evaluate("""(label) => [...document.querySelectorAll(
      'button,[role=button],[role=menuitem],a')]
      .filter(e=>e.textContent.trim()===label ||
        (e.getAttribute('aria-label')||'')===label)
      .map(e=>{const r=e.getBoundingClientRect();
        return {x:r.x+r.width/2, y:r.y+r.height/2, rx:r.x, ry:r.y,
          w:r.width, h:r.height,
          cls:(e.className||'').toString().slice(0,80)};})
      .filter(c=>c.w>0 && c.h>0)""", label)


def click_scope(pg, label, tag):
    """Exact scope button or KILL. This is the kill-check core."""
    editor_dump(pg, tag + "-scope-probe")
    cands = buttons_exact(pg, label)
    if not cands and label == "Update this and all future":
        # NC32/Calendar6.6.8 master full editor: "Update entire series"
        alt = buttons_exact(pg, "Update entire series")
        if alt:
            print("SCOPE alias", tag, label, "-> Update entire series",
                  alt, flush=True)
            label = "Update entire series"; cands = alt
    print("SCOPE", tag, repr(label), cands, flush=True)
    if not cands:
        raise KillCheck(f"scope button absent: {label!r} at {tag} "
                        f"(Calendar 6.6.8 pin; see DOM/editor dumps)")
    SCOPE_SEEN.append(label)
    c = [x for x in cands if x["rx"] >= 320] or cands
    print("SCOPE clicking", tag, label, c[-1], flush=True)
    if "all future" in label or "entire series" in label:
        # mouse.click itself hangs on this button (page busy-loops in
        # handler). Async JS click returns before handler runs.
        pg.evaluate("""(label) => {
          const b=[...document.querySelectorAll('button')]
            .find(e=>e.textContent.trim()===label);
          if(!b) return false;
          setTimeout(()=>b.click(), 50); return true; }""", label)
        print("SCOPE async-click dispatched", tag, label, flush=True)
    else:
        pg.mouse.click(c[-1]["x"], c[-1]["y"])
        print("SCOPE clicked", tag, label, flush=True)
    if "all future" in label or "entire series" in label:
        # NC Calendar 6.6.8 page main thread hangs after this click
        # (runs 51431414901/51438796523 stuck >20min in dump_dom
        # evaluate). Do not touch page again; CalDAV poll decides.
        import time as _t; _t.sleep(8)
        print("SCOPE all-future: skipping page dumps (hang), "
              "server poll decides", flush=True)
        return
    pg.wait_for_timeout(3500)
    dump_dom(pg, tag + "-scope-clicked")
    close_wizard(pg, tag + "-wizard")


def goto_week(pg, tag):
    for url in (f"{BASE}/apps/calendar/timeGridWeek/{MON.isoformat()}",
                f"{BASE}/apps/calendar/dayGridMonth/{MON.isoformat()}",
                f"{BASE}/apps/calendar/"):
        pg.goto(url, wait_until="networkidle", timeout=90000)
        pg.wait_for_timeout(4000)
        close_wizard(pg, tag + "-wizard")
        dump_dom(pg, tag + "-week")
        print("goto_week", tag, url, "landed", pg.url, flush=True)
        if "timeGridWeek" in pg.url or url.endswith("/apps/calendar/"):
            return url
    return None


def occurrence_rects(pg, tag):
    rects = pg.evaluate("""(title) => {
      const out=[];
      for (const e of document.querySelectorAll('*')) {
        const t=(e.textContent||'').trim();
        const aria=e.getAttribute && (e.getAttribute('aria-label')||'');
        if (t!==title && !aria.startsWith(title)) continue;
        const r=e.getBoundingClientRect();
        if (r.width>0 && r.height>0 && r.x>=300)
          out.push({x:r.x+r.width/2, y:r.y+r.height/2, rx:r.x, ry:r.y,
            w:r.width, h:r.height, tag:e.tagName,
            cls:(e.className||'').toString().slice(0,80), aria});
      }
      return out; }""", TITLE)
    # dedupe nested matches at (nearly) same position, keep smallest
    rects.sort(key=lambda c: (round(c["rx"]), round(c["ry"]),
                              c["w"] * c["h"]))
    dedup = []
    for c in rects:
        if any(abs(c["x"] - d["x"]) < 30 and abs(c["y"] - d["y"]) < 30
               for d in dedup):
            continue
        dedup.append(c)
    dedup.sort(key=lambda c: (c["rx"], c["ry"]))  # Mon..Fri left->right
    print("OCCURRENCES", tag, json.dumps(dedup)[:3000], flush=True)
    return dedup


def open_occurrence(pg, nth, tag, expect_min=1):
    goto_week(pg, tag)
    rects = occurrence_rects(pg, tag)
    if len(rects) < expect_min or nth >= len(rects):
        raise KillCheck(f"{tag}: occurrence nth={nth} not visible, "
                        f"{len(rects)} rects (week view/date route; "
                        f"see dumps) rects={rects}")
    c = rects[nth]
    pg.mouse.click(c["x"], c["y"])
    pg.wait_for_timeout(3000)
    editor_dump(pg, tag + "-popover")
    close_toasts(pg)


def poll_state(want, tag, tries=6):
    state = None
    for i in range(tries):
        state = get()
        print("poll", tag, i, state, "want", want, flush=True)
        if state == want:
            return state
        pg_wait(3000)
    raise KillCheck(f"{tag}: CalDAV state {state} != expected {want} "
                    f"(raw ICS in simplecalendar2103-state.json)")


_PG = [None]


def pg_wait(ms):
    if _PG[0] is not None:
        _PG[0].wait_for_timeout(ms)


def set_repeat_mon_fri(pg, tag):
    """Repeat select -> Custom... -> Mon-Fri checkboxes -> confirm.
    Absent custom/weekday route = kill (website cannot do same task
    as specified; parent decides re-pin, no silent substitute)."""
    # NC Calendar 6.6.8 full editor: "Does not repeat" + pencil icon,
    # no <select> until the repeat editor opens. Click the row/pencil.
    opened = pg.evaluate("""() => {
      const els=[...document.querySelectorAll('*')].filter(e=>
        e.children.length===0 &&
        /^(Does not repeat|Never|No repeat)$/.test(e.textContent.trim()));
      if(!els.length) return null;
      const e=els[els.length-1]; const r=e.getBoundingClientRect();
      let row=e; for(let k=0;k<4&&row.parentElement;k++) row=row.parentElement;
      const btns=[...row.querySelectorAll('button')].map(b=>{
        const br=b.getBoundingClientRect();
        return {x:br.x+br.width/2,y:br.y+br.height/2,w:br.width,
          aria:b.getAttribute('aria-label')||'',t:b.textContent.trim()};})
        .filter(b=>b.w>0);
      return {x:r.x+r.width/2,y:r.y+r.height/2,btns}; }""")
    print("repeat opener", tag, opened, flush=True)
    if opened:
        tgt = next((b for b in opened["btns"] if b["aria"]=="Edit"), opened["btns"][0] if opened["btns"] else opened)
        pg.mouse.click(tgt["x"], tgt["y"])
        pg.wait_for_timeout(2500)
        editor_dump(pg, tag + "-repeat-editor-open")
    selects = pg.evaluate("""() => [...document.querySelectorAll('select')]
      .map((s,i)=>({i, value:s.value,
        opts:[...s.options].map(o=>o.text.trim())}))""")
    print("SELECTS", tag, json.dumps(selects)[:3000], flush=True)
    chosen = None
    for s in selects:
        for opt in s["opts"]:
            if re.search(r"custom", opt, re.I):
                chosen = (s["i"], opt)
                break
        if chosen:
            break
    if not chosen:
        for s in selects:
            for opt in s["opts"]:
                if re.search(r"weekly", opt, re.I):
                    chosen = (s["i"], opt)
                    break
            if chosen:
                break
    if not chosen:
        # repeat editor may be button/menu based: click Custom/Weekly
        # NC32: repeat modal dropdown closed showing "never"
        nv = pg.evaluate("""() => {
          const els=[...document.querySelectorAll('button,div,span,input')]
            .filter(e=>e.children.length<=2 &&
              (e.textContent.trim()==='never' || e.value==='never'))
            .map(e=>{const r=e.getBoundingClientRect();
              return {x:r.x+r.width/2,y:r.y+r.height/2,w:r.width,ry:r.y};})
            .filter(c=>c.w>100&&c.ry>200);
          return els.length?els[els.length-1]:null; }""")
        print("repeat never dropdown", tag, nv, flush=True)
        if nv:
            pg.mouse.click(nv["x"], nv["y"]); pg.wait_for_timeout(2000)
            editor_dump(pg, tag + "-repeat-dropdown-open")
        for lab in ("week", "Custom", "Custom...", "Weekly", "Every week"):
            pt = pg.evaluate("""(lab) => {
              const els=[...document.querySelectorAll(
                'button,[role=button],[role=menuitem],[role=option],li,span,div')]
                .filter(e=>e.children.length<=2 &&
                  e.textContent.trim()===lab)
                .map(e=>{const r=e.getBoundingClientRect();
                  return {x:r.x+r.width/2,y:r.y+r.height/2,
                    w:r.width,h:r.height,ry:r.y};})
                .filter(c=>c.w>0&&c.h>0&&c.ry>150);
              return els.length?els[els.length-1]:null; }""", lab)
            print("repeat text cand", tag, lab, pt, flush=True)
            if pt:
                pg.mouse.click(pt["x"], pt["y"])
                pg.wait_for_timeout(2500)
                editor_dump(pg, tag + "-repeat-btn-open")
                break
        selects = pg.evaluate("""() => [...document.querySelectorAll('select')]
          .map((s,i)=>({i, value:s.value,
            opts:[...s.options].map(o=>o.text.trim())}))""")
        print("SELECTS2", tag, json.dumps(selects)[:3000], flush=True)
        for s in selects:
            for opt in s["opts"]:
                if re.search(r"custom|weekly", opt, re.I):
                    chosen = (s["i"], opt); break
            if chosen: break
    if not chosen:
        # weekday checkboxes may already be visible without a select;
        # fall through to weekday step only if Mon selector exists,
        # else this is a genuine absent-route kill.
        has_mon = pg.evaluate("""() => [...document.querySelectorAll(
          'label,button,span,div')].some(e=>e.children.length<=2 &&
          ['Mon','Mo'].includes(e.textContent.trim()))""")
        print("repeat no-select has_mon", tag, has_mon, flush=True)
        if not has_mon:
            raise KillCheck(f"{tag}: no Custom/Weekly repeat route "
                            f"(selects={selects})")
    print("repeat select", tag, chosen, flush=True)
    if chosen:
        pg.locator("select").nth(chosen[0]).select_option(label=chosen[1])
        pg.wait_for_timeout(2500)
    editor_dump(pg, tag + "-repeat-open")
    # weekday checkboxes (modal or inline): click labels Mon-Fri if
    # their checkbox is unchecked; Sat/Sun must stay unchecked.
    for day in ("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"):
        variants = {"Mon": ["Mon","Monday","Mo"], "Tue": ["Tue","Tuesday","Tu"],
          "Wed": ["Wed","Wednesday","We"], "Thu": ["Thu","Thursday","Th"],
          "Fri": ["Fri","Friday","Fr"], "Sat": ["Sat","Saturday","Sa"],
          "Sun": ["Sun","Sunday","Su"]}[day]
        info = pg.evaluate("""(day) => {
          const els=[...document.querySelectorAll(
            'label,button,[role=checkbox],[role=option],li,span,div')];
          const cands=els.filter(e=>e.children.length<=2 &&
            day.includes(e.textContent.trim())).map(e=>{
              const r=e.getBoundingClientRect();
              const box=e.querySelector('input[type=checkbox]') ||
                (e.htmlFor && document.getElementById(e.htmlFor));
              return {x:r.x+r.width/2, y:r.y+r.height/2, rx:r.x,
                ry:r.y, w:r.width, h:r.height,
                checked: box ? box.checked :
                  e.getAttribute('aria-checked'),
                pressed: e.getAttribute('aria-pressed'),
                cls: (e.className||'').toString(),
                bg: getComputedStyle(e).backgroundColor};})
            .filter(c=>c.w>0 && c.h>0 && c.rx>=320 && c.ry>120);
          return cands; }""", variants)
        print("weekday", tag, day, info, flush=True)
        want = day not in ("Sat", "Sun")
        if not info:
            if want:
                raise KillCheck(f"{tag}: weekday selector {day!r} absent "
                                f"in repeat UI (see editor dump)")
            continue
        c = info[-1]
        bg = c.get("bg") or ""
        dark_bg = bg.startswith("rgb(") and sum(
            int(x) for x in bg[4:].split(")")[0].split(",")[:3]) < 300
        is_checked = (c["checked"] is True or c["checked"] == "true"
                      or c.get("pressed") == "true"
                      or bool(__import__("re").search(
                          r"active|selected|primary", c.get("cls") or "", __import__("re").I))
                      or dark_bg)
        print("weekday state", tag, day, "checked", is_checked, c, flush=True)
        if is_checked != want:
            pg.mouse.click(c["x"], c["y"])
            pg.wait_for_timeout(900)
            editor_dump(pg, f"{tag}-weekday-{day}")
    if buttons_exact(pg, "Set repetition"):
        click_button(pg, ["Set repetition"], tag + "-set-repetition")
        pg.wait_for_timeout(2500)
        editor_dump(pg, tag + "-repeat-set")
    # NC repeat modal has no Done: close X applies. Try that first.
    closed = pg.evaluate("""() => {
      const heads=[...document.querySelectorAll('*')].filter(e=>
        e.children.length===0 && e.textContent.trim()==='Repeat event');
      if(!heads.length) return false;
      let modal=heads[heads.length-1];
      for(let k=0;k<6&&modal.parentElement;k++) modal=modal.parentElement;
      const btns=[...modal.querySelectorAll('button')].map(b=>{
        const r=b.getBoundingClientRect();
        return {x:r.x+r.width/2,y:r.y+r.height/2,w:r.width,
          aria:b.getAttribute('aria-label')||'',t:b.textContent.trim()};})
        .filter(b=>b.w>0);
      window.__repeatClose=btns; return btns; }""")
    print("repeat modal buttons", tag, closed, flush=True)
    if closed:
        cand=[b for b in closed if b["aria"].lower().startswith("close")]
        tgt=cand[-1] if cand else closed[-1]
        pg.mouse.click(tgt["x"], tgt["y"]); pg.wait_for_timeout(2000)
        editor_dump(pg, tag + "-repeat-closed")
    # confirm repeat modal if present (Done/Confirm/OK, not editor Save)
    for lab in ("Done", "Confirm", "OK"):
        if buttons_exact(pg, lab):
            try:
                click_button(pg, [lab], tag + "-repeat-confirm")
                pg.wait_for_timeout(2000)
                break
            except Exception as e:
                print("repeat confirm miss", lab, e, flush=True)
    editor_dump(pg, tag + "-repeat-done")


def create_series(pg):
    goto_week(pg, "create")
    clicked = None
    for sel in ("[aria-label='Create new event']",
                "button:has-text('New event')",
                "[aria-label*='New event' i]"):
        try:
            pg.click(sel, timeout=5000)
            clicked = sel
            break
        except Exception as e:
            print("new-event click miss", sel, str(e)[:160], flush=True)
    if not clicked:
        raise KillCheck("create: New event button not found (see dumps)")
    pg.wait_for_timeout(3000)
    editor_dump(pg, "create-form")
    close_toasts(pg)
    try:
        fill_by_label(pg, "title", TITLE, "title")
    except Exception as e:
        print("title fill_by_label miss", e, flush=True)
        fill_any(pg, ["input[placeholder*='title' i]",
                      "input[aria-label*='title' i]"], TITLE, "title2")
    pg.wait_for_timeout(1000)
    editor_dump(pg, "create-titled")
    # calendar must be Personal (get() reads personal collection)
    body = pg.evaluate("() => document.body.innerText")
    if "Personal" not in body:
        print("WARN Personal not visible in editor; trying pick",
              flush=True)
        try:
            pick_calendar(pg, "Calendar", "Personal", "cal")
        except Exception as e:
            print("calendar pick miss (default may still be Personal; "
                  "intermediate poll decides)", e, flush=True)
    # full editor holds repeat + scope buttons
    try:
        click_button(pg, ["More details"], "more-details")
        pg.wait_for_timeout(3000)
        editor_dump(pg, "create-full-editor")
    except Exception as e:
        print("more details miss (simple editor may suffice)", e,
              flush=True)
    set_start_datetime(pg, MON, "14:00", "create")
    set_repeat_mon_fri(pg, "create")
    editor_dump(pg, "before-save-create")
    click_button(pg, ["Save", "Create", "Update"], "save-create")
    pg.wait_for_timeout(5000)
    dump_dom(pg, "after-save-create")
    poll_state({"occurrences":
                "Mon 14:00 Tue 14:00 Wed 14:00 Thu 14:00 Fri 14:00"},
               "after-create")


def edit_occurrence(pg, nth, hhmm, scope_label, tag, want, full_editor=False):
    open_occurrence(pg, nth, tag, expect_min=nth + 1)
    # popover -> Edit (full/simple editor); may already be editor
    _pin = inputs_info(pg, tag + "-popover-inputs")
    if not [e for e in _pin if "time" in (e.get("aria") or "").lower()
            or e["type"] in ("time", "date")]:
        click_button(pg, ["Edit"], tag + "-edit")
        pg.wait_for_timeout(3000)
        editor_dump(pg, tag + "-editor")
    if full_editor:
        # popover all-future handler hangs before PUT in 6.6.8
        # (51445780351); try full-editor save route, same scope label
        try:
            click_button(pg, ["More details"], tag + "-more-details")
            pg.wait_for_timeout(3000)
            editor_dump(pg, tag + "-full-editor")
        except Exception as e:
            print("more details miss", tag, e, flush=True)
    set_start_datetime(pg, MON, hhmm, tag, date=False)
    if buttons_exact(pg, scope_label):
        click_scope(pg, scope_label, tag)
    else:
        # Save first, scope dialog may follow; else kill in click_scope
        print("scope not in editor, trying Save then scope", tag,
              flush=True)
        try:
            click_button(pg, ["Save", "Update"], tag + "-save")
            pg.wait_for_timeout(3000)
            editor_dump(pg, tag + "-after-save")
        except Exception as e:
            print("save miss before scope", tag, e, flush=True)
        click_scope(pg, scope_label, tag)
    poll_state(want, tag)


def delete_wednesday(pg):
    tag = "wed-delete"
    open_occurrence(pg, 2, tag, expect_min=5)
    label = "Delete this occurrence"
    if not buttons_exact(pg, label):
        # actions/overflow menu in popover or full editor
        for aria in ("Actions", "More actions", "More options",
                     "Open actions menu"):
            try:
                click_button(pg, [aria], tag + "-menu")
                pg.wait_for_timeout(2000)
                editor_dump(pg, tag + "-menu-open")
                break
            except Exception:
                continue
    if not buttons_exact(pg, label):
        # Delete button first, scope dialog after
        try:
            click_button(pg, ["Delete"], tag + "-delete")
            pg.wait_for_timeout(2500)
            editor_dump(pg, tag + "-after-delete")
        except Exception as e:
            print("delete button miss", e, flush=True)
    click_scope(pg, label, tag)
    # confirm dialog if any (exact Delete/OK, not the scope label)
    for lab in ("Delete", "OK", "Confirm"):
        cands = [c for c in buttons_exact(pg, lab) if c["rx"] >= 320]
        if cands:
            print("delete confirm", lab, cands, flush=True)
            pg.mouse.click(cands[-1]["x"], cands[-1]["y"])
            pg.wait_for_timeout(3000)
            break
    dump_dom(pg, "after-wed-delete")
    poll_state({"occurrences":
                "Mon 14:00 Tue 17:00 Thu 14:00 Fri 14:00"}, tag)


def main():
    print('website main start', flush=True)
    before = seed()
    print("website before", before, "target Mon", MON, flush=True)
    after = None
    try:
        with sync_playwright() as p:
            b = p.chromium.launch(headless=True)
            ctx = b.new_context(viewport={"width": 1280, "height": 900},
                                timezone_id="UTC", locale="en-US")
            pg = ctx.new_page()
            pg.set_default_timeout(45000)
            pg.set_default_navigation_timeout(90000)
            _PG[0] = pg
            pg.goto(BASE + "/login", wait_until="networkidle",
                    timeout=90000)
            pg.wait_for_timeout(3000)
            login_generic(pg, USER, PASS, "web-login")
            pg.goto(BASE + "/apps/calendar/", wait_until="networkidle",
                    timeout=90000)
            pg.wait_for_timeout(6000)
            dump_dom(pg, "calendar")
            close_wizard(pg)
            dump_dom(pg, "calendar2")
            if MODE == "explore":
                goto_week(pg, "explore")
                print("explore only: dumps done, no kill-check",
                      flush=True)
            else:
                create_series(pg)
                # Tue nth=1 (Mon Tue Wed Thu Fri at 14:00)
                edit_occurrence(
                    pg, 1, "17:00", "Update this occurrence", "tue-edit",
                    {"occurrences":
                     "Mon 14:00 Tue 17:00 Wed 14:00 Thu 14:00 Fri 14:00"})
                delete_wednesday(pg)
                # Mon nth=0, master-anchored all/future (critical)
                edit_occurrence(
                    pg, 0, "16:00", "Update this and all future",
                    "mon-series-edit", RIGHT, full_editor=True)
            try:
                b.close()
            except Exception as e:
                print('browser close miss (busy page)', e, flush=True)
        after = get()
        print("website after", after, "right", RIGHT, flush=True)
        if MODE != "explore" and after != RIGHT:
            raise KillCheck(f"final CalDAV state {after} != right "
                            f"{RIGHT}")
    except KillCheck as e:
        after = get()
        print("KILL-CHECK FAILED:", e, flush=True)
        print("KILL-CHECK FAILED after-state", after,
              "scope buttons seen", SCOPE_SEEN, flush=True)
        os.makedirs(EVID, exist_ok=True)
        json.dump({"status": "KILL-CHECK FAILED", "reason": str(e),
                   "before": before, "after": after, "right": RIGHT,
                   "scope_buttons_seen": SCOPE_SEEN,
                   "target_monday": str(MON)},
                  open(f"{EVID}/kill-check.json", "w"), indent=2)
        write_result(before, after)
        sys.exit(1)
    write_result(before, after)
    if MODE != "explore":
        print("KILL-CHECK PASSED: website state == right", after,
              flush=True)


if __name__ == "__main__":
    main()
