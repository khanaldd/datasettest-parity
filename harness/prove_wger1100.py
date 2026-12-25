#!/usr/bin/env python3
"""wger-1100 CONTINUE-3F attempt. Bug: weight-unit option reverts lb->kg,
log saved weight=100 unit=kg. Right: unit=lb. Profile lbs seeded.
Seed routine+1 exercise via API (1084 pattern). Check workoutlog API."""
import os, sys, time, datetime
sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa: F401,F403
from api import Client, wait_health
PORT = 13100
BASE, APP_URL = f"http://127.0.0.1:{PORT}", f"http://10.0.2.2:{PORT}"
TODAY = datetime.date.today().isoformat()
_token = None
def client():
    c = Client(BASE); wait_health(c, "/", want=(200,302,401,403)); return c
def token():
    global _token
    c = client()
    print("register", c.json("POST","/api/v2/register/",{"username":USER,"password":PASS,"email":f"{USER}@example.com"})[0], flush=True)
    code,out = c.json("POST","/api/v2/token",{"username":USER,"password":PASS})
    print("token",code,flush=True)
    _token = out.get("access") if isinstance(out,dict) else None
    if not _token: raise RuntimeError("SEED GATE wger token")
    return _token
def auth():
    c=client(); c.headers["Authorization"]=f"Bearer {token()}"; return c
def units(c):
    code,out=c.json("GET","/api/v2/weightunit/?limit=50")
    print("weightunits",code,out,flush=True)
    res=out.get("results",[]) if isinstance(out,dict) else out if isinstance(out,list) else []
    m={}
    for u in res:
        name=str(u.get("name","")).lower()
        if "lb" in name or "pound" in name: m["lb"]=u["id"]
        if name.strip()=="kg" or "kilo" in name: m["kg"]=u["id"]
    print("unit map",m,flush=True); return m
def set_profile_lb_web():
    """Profile API read-only (405, 51735091573). Set via web preferences
    form session, generic field parse."""
    import re
    w=Client(BASE)
    code,html=w.req("GET","/en/user/login")
    csrf=re.search(r'name="csrfmiddlewaretoken" value="([^"]+)"',html)
    code,html=w.req("POST","/en/user/login",{"csrfmiddlewaretoken":csrf.group(1) if csrf else "","username":USER,"password":PASS},form=True,headers={"Referer":BASE+"/en/user/login"})
    print("web login",code,flush=True)
    code,html=w.req("GET","/en/user/preferences")
    print("preferences page",code,len(html),flush=True)
    # only the form containing weight_unit (page has other forms)
    forms=re.findall(r"<form.*?</form>",html,re.S)
    print("pref forms",len(forms),[("weight_unit" in f) for f in forms],flush=True)
    html=next((f for f in forms if "weight_unit" in f),html)
    fields={}
    for m in re.finditer(r'<input[^>]*name="([^"]+)"[^>]*>',html):
        tag=m.group(0); val=re.search(r'value="([^"]*)"',tag)
        if 'type="checkbox"' in tag:
            if "checked" in tag: fields[m.group(1)]="on"
            continue
        fields[m.group(1)]=val.group(1) if val else ""
    for m in re.finditer(r'<select[^>]*name="([^"]+)"[^>]*>(.*?)</select>',html,re.S):
        opts=re.findall(r'<option[^>]*value="([^"]*)"[^>]*>([^<]*)</option>',m.group(2))
        sel=re.search(r'<option[^>]*value="([^"]*)"[^>]*selected',m.group(2))
        fields[m.group(1)]=sel.group(1) if sel else (opts[0][0] if opts else "")
        print("pref select",m.group(1),opts,flush=True)
        if "weight" in m.group(1):
            for v,t in opts:
                if "lb" in t.lower() or "pound" in t.lower() or v=="lb": fields[m.group(1)]=v
    if not fields.get("height"): fields["height"]="180"  # required in 2.4 (51745533815)
    print("pref fields",{k:v for k,v in fields.items() if "weight" in k or "unit" in k},flush=True)
    code,html=w.req("POST","/en/user/preferences",fields,form=True,headers={"Referer":BASE+"/en/user/preferences"})
    txt=re.sub(r"<[^>]+>"," ",html); txt=" ".join(txt.split())
    i=txt.find("Please correct")
    print("preferences POST",code,txt[max(0,i-100):i+700] if i>=0 else txt[:700],flush=True)
    print("pref submitted",{k:v for k,v in fields.items() if k!="csrfmiddlewaretoken"},flush=True)
def seed():
    c=auth(); um=units(c)
    # profile lbs: server 2.4 profile weight_unit is string "kg"
    # (51734269400), no id. PATCH singleton with "lb".
    code,out=c.json("GET","/api/v2/userprofile/"); print("profile",code,str(out)[:500],flush=True)
    for meth,body in [("PATCH",{"weight_unit":"lb"}),("PUT",dict(out,weight_unit="lb") if isinstance(out,dict) else {"weight_unit":"lb"})]:
        code2,out2=c.json(meth,"/api/v2/userprofile/",body)
        print("profile set lb",meth,code2,str(out2)[:500],flush=True)
        if code2<300 and isinstance(out2,dict) and out2.get("weight_unit")=="lb": break
    code,out=c.json("GET","/api/v2/userprofile/"); print("profile after",code,out.get("weight_unit") if isinstance(out,dict) else out,flush=True)
    if not (isinstance(out,dict) and out.get("weight_unit")=="lb"):
        set_profile_lb_web()
        code,out=c.json("GET","/api/v2/userprofile/"); print("profile after web",code,out.get("weight_unit") if isinstance(out,dict) else out,flush=True)
    code,out=c.json("GET","/api/v2/exerciseinfo/?limit=5")
    results=out.get("results",[]) if isinstance(out,dict) else []
    if not results: raise RuntimeError("SEED GATE no exercises")
    ex=results[0]["id"]; print("exercise",ex,results[0].get("name"),flush=True)
    code,out=c.json("GET","/api/v2/workoutlog/?limit=200")
    for log in out.get("results",[]) if isinstance(out,dict) else []:
        if str(log.get("date",""))[:10]==TODAY:
            print("delete log",log.get("id"),c.req("DELETE",f"/api/v2/workoutlog/{log['id']}/")[0],flush=True)
    code,out=c.json("GET","/api/v2/routine/?limit=50")
    for r in out.get("results",[]) if isinstance(out,dict) else []:
        if r.get("name")=="Parity Routine 1100":
            print("delete routine",r["id"],c.req("DELETE",f"/api/v2/routine/{r['id']}/")[0],flush=True)
    start=(datetime.date.today()-datetime.timedelta(days=7)).isoformat()
    end=(datetime.date.today()+datetime.timedelta(days=7)).isoformat()
    code,out=c.json("POST","/api/v2/routine/",{"name":"Parity Routine 1100","start":start,"end":end})
    print("routine",code,out,flush=True); rid=out.get("id")
    code,day=c.json("POST","/api/v2/day/",{"routine":rid,"order":1,"name":"Day 1","description":"","is_rest":False,"need_logs_to_advance":False})
    print("day",code,day,flush=True); did=day.get("id")
    code,slot=c.json("POST","/api/v2/slot/",{"day":did,"order":1,"comment":""})
    sid=slot.get("id"); print("slot",code,slot,flush=True)
    code,entry=c.json("POST","/api/v2/slot-entry/",{"slot":sid,"exercise":ex,"order":1,"type":"normal","comment":"","weight_unit":2,"repetition_unit":1})
    eid=entry.get("id"); print("entry",code,entry,flush=True)
    for route,val in [("sets-config",1),("repetitions-config",5),("weight-config",100)]:
        print(route,c.json("POST",f"/api/v2/{route}/",{"slot_entry":eid,"iteration":1,"value":val}),flush=True)
    return get()
def get():
    c=auth(); um=units(c); inv={v:k for k,v in um.items()}
    inv.setdefault(1,"kg"); inv.setdefault(2,"lb")  # 51734269400 kg=1
    code,out=c.json("GET","/api/v2/workoutlog/?limit=200")
    logs=[l for l in out.get("results",[]) if str(l.get("date",""))[:10]==TODAY] if isinstance(out,dict) else []
    print("today logs",logs,flush=True)
    cand=[l for l in logs if str(l.get("weight")) in ("100","100.00","100.0")]
    if not cand: return {"weight":None,"weight_unit":None}
    l=cand[-1]
    return {"weight":"100.00","weight_unit":inv.get(l.get("weight_unit"),str(l.get("weight_unit")))}
def wger_setup(tag):
    r=dump(tag+"-setup0"); print("WGER SETUP",texts(r),flush=True); r=dismiss_dialogs(r,tag)
    if exact_nodes(r,"Use custom server"):
        tap_any([],["Use custom server"],tag+"-custom"); time.sleep(2)
    for attempt in range(4):
        r=dump(tag+f"-form{attempt}"); print("WGER FORM",texts(r),flush=True)
        edits=[n for n in nodes(r) if "EditText" in n.get("class","")]
        vals=[(n.get("text") or "") for n in edits]; print("edits",vals,flush=True)
        server_i=next((i for i,v in enumerate(vals) if "wger.de" in v or v.startswith("http")),None)
        if server_i is not None and vals[server_i]!=APP_URL:
            tap_node(edits[server_i]); time.sleep(.8); clear_field(); type_value(APP_URL); hide_kb(); continue
        others=[i for i in range(len(edits)) if i!=server_i]
        if not any(v==USER for v in vals) and others:
            tap_node(edits[others[0]]); time.sleep(.8); clear_field(); type_value(USER); hide_kb(); continue
        if not any(v and set(v)<={"\u2022","*"} for v in vals) and len(others)>1:
            tap_node(edits[others[1]]); time.sleep(.8); clear_field(); type_value(PASS); hide_kb(); continue
        break
    hide_kb(); r=dump(tag+"-filled"); print("FILLED",texts(r),flush=True)
    cands=[n for n in nodes(r) if (n.get("content-desc") or "").strip()=="Log in"]
    if not cands: raise RuntimeError(f"no Log in {texts(r)}")
    cands.sort(key=lambda n:center(n)[1]); tap_node(cands[-1]); time.sleep(7)
    r=dump(tag+"-after-setup"); print("AFTER SETUP",texts(r),flush=True); r=dismiss_dialogs(r,tag)
    if find(r,substr="Couldn't connect to server"):
        try_tap([],["OK"],tag+"-conn-ok"); time.sleep(4); r=dump(tag+"-after-ok")
    if find(r,substr="Use custom server"):
        raise RuntimeError(f"still login {texts(r)}")
def set_unit_lb(tag):
    """Tap 'Set units and RiR' switch (51738430525), then weight-unit
    selector, choose lb, close popup."""
    r=dump(tag+"-unit-probe"); print("UNIT PROBE",texts(r),flush=True)
    if exact_nodes(r,"Set units and RiR"):
        tap_any([],["Set units and RiR"],tag+"-units-switch"); time.sleep(2.5)
    r=dump(tag+"-unit-screen"); print("UNIT SCREEN",texts(r),flush=True)
    # selector rows now visible; tap weight unit value (kg/lb) node
    tapped=False
    for n in nodes(r):
        if "Weight unit" in (n.get("content-desc") or ""):
            tap_node(n); tapped=True; break
    if not tapped:
        for lab in ["kg","lbs","lb"]:
            if exact_nodes(r,lab) and try_tap([],[lab],tag+"-unit-selector"):
                tapped=True; break
    print("unit selector tapped",tapped,flush=True)
    time.sleep(2); r=dump(tag+"-unit-popup"); print("UNIT POPUP",texts(r),flush=True)
    if not any("lb" in str(t).lower() for t in texts(r)):
        # selector tap collapsed options (51745542699): re-expand, retry
        if exact_nodes(r,"Set units and RiR"):
            tap_any([],["Set units and RiR"],tag+"-units-switch2"); time.sleep(2.5)
            r=dump(tag+"-unit-screen2"); print("UNIT SCREEN2",texts(r),flush=True)
            for n in nodes(r):
                if "Weight unit" in (n.get("content-desc") or ""):
                    tap_node(n); break
            time.sleep(2); r=dump(tag+"-unit-popup2"); print("UNIT POPUP2",texts(r),flush=True)
    for lab in ["kg"]:
        if exact_nodes(r,lab) and try_tap([],[lab],tag+"-pick-kg"): break
    time.sleep(2); r=dump(tag+"-unit-kg-picked"); print("UNIT KG PICKED",texts(r),flush=True)
    # re-expand and pick lb back
    if exact_nodes(r,"Set units and RiR"):
        tap_any([],["Set units and RiR"],tag+"-units-switch3"); time.sleep(2.5)
        r=dump(tag+"-unit-screen3"); print("UNIT SCREEN3",texts(r),flush=True)
        for n in nodes(r):
            if "Weight unit" in (n.get("content-desc") or ""):
                tap_node(n); break
        time.sleep(2); r=dump(tag+"-unit-popup3"); print("UNIT POPUP3",texts(r),flush=True)
        if not exact_nodes(r,"lb"):
            if exact_nodes(r,"Set units and RiR"):
                tap_any([],["Set units and RiR"],tag+"-units-switch4"); time.sleep(2.5)
                r=dump(tag+"-unit-screen4"); print("UNIT SCREEN4",texts(r),flush=True)
                for n in nodes(r):
                    if "Weight unit" in (n.get("content-desc") or ""):
                        tap_node(n); break
                time.sleep(2); r=dump(tag+"-unit-popup4"); print("UNIT POPUP4",texts(r),flush=True)
    for lab in ["lbs","lb","Pounds","Imperial (pound)","LB"]:
        if exact_nodes(r,lab) and try_tap([],[lab],tag+"-pick-lb"): break
    time.sleep(2); r=dump(tag+"-unit-picked"); print("UNIT PICKED",texts(r),flush=True)
    for lab in ["Close","Done","OK"]:
        if exact_nodes(r,lab): try_tap([],[lab],tag+"-unit-close"); time.sleep(1.5); break
    r=dump(tag+"-unit-after-close"); print("UNIT AFTER CLOSE (revert check)",texts(r),flush=True)
def type_entry(tag):
    r=dump(tag+"-entryform"); edits=[n for n in nodes(r) if "EditText" in n.get("class","")]
    print("entry edits",[(n.get("text"),n.get("bounds")) for n in edits],flush=True)
    for idx,val in [(0,"5"),(1,"100")]:
        for attempt in range(3):
            r=dump(tag+f"-entry-{idx}-{attempt}")
            if find(r,substr="An Error Occurred"):
                try_tap([],["OK"],tag+"-err-ok"); time.sleep(2); continue
            edits=[n for n in nodes(r) if "EditText" in n.get("class","")]
            if idx>=len(edits): break
            if (edits[idx].get("text") or "")==val: break
            tap_node(edits[idx]); time.sleep(.8)
            adb("shell","input","keycombination","113","29"); time.sleep(.4)
            for ch in val:
                type_value(ch); time.sleep(.6)
                r=dump(tag+f"-entry-{idx}-ch")
                edits2=[n for n in nodes(r) if "EditText" in n.get("class","")]
                if idx<len(edits2): tap_node(edits2[idx]); time.sleep(.6)
    hide_kb(); dump(tag+"-before-save")
def do_task(tag,second=False):
    r=dump(tag+"-dashboard"); print("DASH",texts(r),flush=True)
    if exact_nodes(r,"Go to detail page"): tap_any([],["Go to detail page"],tag+"-routine")
    else: tap_any([],["Parity Routine 1100","Workout","Routines","Training"],tag+"-routine")
    time.sleep(3); r=dump(tag+"-routine-detail"); print("ROUTINE",texts(r),flush=True)
    if exact_nodes(r,"Day 1"):
        tap_any([],["Day 1"],tag+"-day1"); time.sleep(3); r=dump(tag+"-day-open"); print("DAY",texts(r),flush=True)
        if exact_nodes(r,"Start"):
            tap_any([],["Start"],tag+"-start"); time.sleep(3); r=dump(tag+"-workout"); print("WORKOUT",texts(r),flush=True)
    for pg in range(4):
        r=dump(tag+f"-gym{pg}"); print("GYM",texts(r),flush=True)
        if any(k in str(texts(r)) for k in ("New entry","Weight","Repetitions")): break
        adb("shell","input","tap","1010","2280"); time.sleep(2)
    if second:
        type_entry(tag); set_unit_lb(tag)
    else:
        set_unit_lb(tag); type_entry(tag)
    dump(tag+"-before-save2")
    tap_any(["save","done"],["Save","Done","Add"],tag+"-save"); time.sleep(3); dump(tag+"-after-save")
    for pg in range(3):
        if try_tap([],["Finish","Finish workout","Complete","Done"],tag+"-finish"): break
        adb("shell","input","tap","1010","2280"); time.sleep(2); dump(tag+f"-finish-adv{pg}")
    time.sleep(4); dump(tag+"-after-finish")
def arm(apk,tag,second=False):
    before=seed(); print(tag,"before",before,flush=True)
    pkg=install_discover(apk,tag,"de.wger.flutter"); launch(pkg,tag)
    wger_setup(tag); time.sleep(6); dump(tag+"-ready")
    do_task(tag,second=second); time.sleep(5)
    after=get(); print(tag,"after",after,flush=True)
    return {"tag":tag,"before":before,"after":after}
if __name__=="__main__": run_main(arm)
