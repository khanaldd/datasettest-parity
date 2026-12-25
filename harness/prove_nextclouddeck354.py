#!/usr/bin/env python3
"""nextcloud-deck-354 CONTINUE-3A attempt despite server-label gate.
Report: Deck Android 0.5.2 create card with DueDate, save, sync ->
duedate gone; editing afterwards works. Maintainer closed as server
bug nextcloud/deck#1430, fixed server PR #1648 merged 2020-03-31,
first in Deck server 1.0.0. No app fix exists. Technical attempt:
era server NC17.0.10 + Deck server 0.8.3 (pre-fix) tarball, buggy APK
0.5.2 (vc5002) vs next APK 0.6.0 (vc6000) on same server, website
same task (create + set due in detail = update path). Honest verdict
from CI: if fixed arm also loses duedate, NOT_PROVEN with evidence.
Journey incl login: Files SSO server+user+pass+login, Deck choose
account, open board, FAB, title, due date pick day+OK, due time
09:30+OK, save, sync wait. Second route: Stack B, time before date.
Check Deck API duedate_time."""
import os,sys,time,re,subprocess
sys.path.insert(0,os.path.dirname(__file__))
from common import *  # noqa
from nc_common import nc_client,ensure_user,companion_login,deck_choose_account,occ
PORT,PKG=13354,"it.niedermann.nextcloud.deck"
BOARD,CARD="Parity Deck 354","Parity card 354"
def install_deck_server():
    code,out=occ(PORT,"app:list")
    if "deck:" in out and "0.8.3" in out:
        print("deck server 0.8.3 already",flush=True); return
    ps=subprocess.run(["docker","ps","--filter",f"publish={PORT}","--format","{{.Names}}"],capture_output=True,text=True)
    names=[n for n in ps.stdout.split() if n]; print("containers",names,flush=True)
    if not names: raise RuntimeError("SEED GATE no NC container")
    script=("cd /tmp && (curl -fsSL -o deck.tar.gz https://github.com/nextcloud/deck/releases/download/v0.8.3/deck.tar.gz "
            "|| wget -q -O deck.tar.gz https://github.com/nextcloud/deck/releases/download/v0.8.3/deck.tar.gz) "
            "&& mkdir -p /var/www/html/custom_apps && tar -xzf deck.tar.gz -C /var/www/html/custom_apps "
            "&& grep -m1 '<version>' /var/www/html/custom_apps/deck/appinfo/info.xml")
    r=subprocess.run(["docker","exec",names[0],"sh","-c",script],capture_output=True,text=True,timeout=300)
    print("deck tarball",r.returncode,(r.stdout+r.stderr)[-1000:],flush=True)
    subprocess.run(["docker","exec",names[0],"chown","-R","www-data:www-data","/var/www/html/custom_apps/deck"],capture_output=True,text=True)
    print(occ(PORT,"app:enable","deck"),flush=True)
    print(occ(PORT,"app:list"),flush=True)
def boards(cu):
    code,data=cu.json("GET","/index.php/apps/deck/api/v1.0/boards")
    print("boards",code,str(data)[:400],flush=True)
    return data if isinstance(data,list) else []
def seed():
    c=nc_client(PORT,"parityadmin"); ensure_user(c,USER)
    occ(PORT,"config:system:set","trusted_domains","2","--value=10.0.2.2")
    occ(PORT,"config:system:set","trusted_domains","3","--value=127.0.0.1")
    install_deck_server()
    cu=nc_client(PORT)
    for b in boards(cu):
        if isinstance(b,dict) and b.get("title")==BOARD and not b.get("deletedAt"):
            print("delete board",b.get("id"),cu.req("DELETE",f"/index.php/apps/deck/api/v1.0/boards/{b.get('id')}")[0],flush=True)
    code,board=cu.json("POST","/index.php/apps/deck/api/v1.0/boards",{"title":BOARD,"color":"0082c9"})
    print("board",code,str(board)[:400],flush=True); bid=board.get("id") if isinstance(board,dict) else None
    if not bid: raise RuntimeError("SEED GATE board create (deck server?)")
    for i,title in enumerate(["Stack A","Stack B"]):
        code,st=cu.json("POST",f"/index.php/apps/deck/api/v1.0/boards/{bid}/stacks",{"title":title,"order":i})
        print("stack",title,code,str(st)[:200],flush=True)
    return get()
def get():
    cu=nc_client(PORT); cand=[]
    for b in boards(cu):
        if not isinstance(b,dict) or b.get("title")!=BOARD or b.get("deletedAt"): continue
        code,stacks=cu.json("GET",f"/index.php/apps/deck/api/v1.0/boards/{b.get('id')}/stacks")
        print("stacks",code,str(stacks)[:1500],flush=True)
        for s in stacks if isinstance(stacks,list) else []:
            for card in (s.get("cards") or []) if isinstance(s,dict) else []:
                if card.get("title")==CARD and not card.get("deletedAt"):
                    cand.append(card)
                    print("card raw duedate",card.get("duedate"),flush=True)
    due=str(cand[-1].get("duedate")) if cand else ""
    m=re.search(r"T(\d{2}):(\d{2})",due)
    return {"duedate_time":f"{m.group(1)}:{m.group(2)}" if m else None}
def _set_time(tag):
    r=dump(tag+"-time-picker"); print("TIME PICKER",texts(r),flush=True)
    toggles=[n for n in nodes(r) if "text input" in (n.get("content-desc") or "").lower()
             or "keyboard" in (n.get("content-desc") or "").lower()
             or (n.get("resource-id") or "").endswith("material_timepicker_mode_button")
             or (n.get("resource-id") or "").endswith("toggle_mode")]
    if toggles:
        tap_node(toggles[0]); time.sleep(1.5); r=dump(tag+"-time-text"); print("TIME TEXT",texts(r),flush=True)
    edits=[n for n in nodes(r) if "EditText" in n.get("class","")]
    print("time edits",[(n.get("text"),n.get("resource-id")) for n in edits],flush=True)
    if len(edits)>=2:
        for node,val in [(edits[0],"09"),(edits[1],"30")]:
            tap_node(node); time.sleep(0.8)
            adb("shell","input","keyevent","KEYCODE_CTRL_A"); type_value(val); time.sleep(0.8)
    elif edits:
        tap_node(edits[0]); time.sleep(0.8); clear_field(); type_value("0930"); time.sleep(0.8)
    else:
        # spinner/clock: tap 9 then 30 labels if present
        try_tap([],["9","09"],tag+"-hour"); time.sleep(1.5); dump(tag+"-minute")
        try_tap([],["30"],tag+"-minute-tap"); time.sleep(1)
    dump(tag+"-before-save-due")
    tap_any([],["OK","Done","Set"],tag+"-time-ok"); time.sleep(2)
def _set_date(tag):
    tap_any(["dueDateDate"],["Due date"],tag+"-due-date"); time.sleep(2)
    r=dump(tag+"-date-picker"); print("DATE PICKER",texts(r),flush=True)
    # Dec 2026 -> Jan 2027 to match website 2027-01-15
    try_tap(["next"],["Next month"],tag+"-next-month"); time.sleep(1)
    r=dump(tag+"-date-picker2"); print("DATE PICKER2",texts(r)[:8],flush=True)
    try_tap([],["15"],tag+"-pick-day"); time.sleep(1)
    tap_any([],["OK","Done"],tag+"-date-ok"); time.sleep(2)
def _set_due_time_field(tag):
    tap_any(["dueDateTime"],["Due time"],tag+"-due-time"); time.sleep(2)
    _set_time(tag)
def do_task(tag,second=False):
    r=dump(tag+"-board-ready"); print("BOARD READY",texts(r),flush=True)
    if not find(r,rid="fab") and exact_nodes(r,BOARD):
        tap_any([],[BOARD],tag+"-open-board"); time.sleep(3); r=dump(tag+"-board-open"); print("BOARD OPEN",texts(r),flush=True)
    adb("shell","input","swipe","540","600","540","1400","600"); time.sleep(6)
    r=dump(tag+"-after-refresh"); print("REFRESH",texts(r),flush=True)
    if second:
        try_tap([],["STACK B","Stack B"],tag+"-tab-b"); time.sleep(2)
    tap_any(["fab"],["Add card","New card","Add new card"],tag+"-fab"); time.sleep(2)
    r=dump(tag+"-card-form"); print("CARD FORM",texts(r),flush=True)
    set_field(["title"],["Card title","Title"],CARD,tag+"-title")
    hide_kb(); time.sleep(1)
    if second:
        _set_due_time_field(tag); _set_date(tag)
    else:
        _set_date(tag); _set_due_time_field(tag)
    r=dump(tag+"-form-filled"); print("FORM FILLED",texts(r),flush=True)
    dump(tag+"-before-save")
    tap_any(["action_card_save"],["Save"],tag+"-save"); time.sleep(6)
    dump(tag+"-after-save"); time.sleep(6); dump(tag+"-after-sync")
    print(tag,"api after save",get(),flush=True)
def arm(apk,tag,second=False):
    before=seed(); print(tag,"before",before,flush=True)
    adb("shell","setprop","persist.sys.timezone","UTC")
    adb("shell","settings","put","global","time_zone","UTC")
    pkg=install_discover(apk,tag,PKG); launch(pkg,tag)
    if not companion_login(tag,PORT):
        raise RuntimeError("companion gate Files SSO missing")
    for attempt in range(3):
        adb("shell","am","force-stop",pkg); time.sleep(1); launch(pkg,tag+"-deck")
        deck_choose_account(tag,PORT); time.sleep(5); r=dump(tag+"-ready")
        t=" ".join((x[0] or "") for x in texts(r)); print(tag,"ready",attempt,t[:250],flush=True)
        if BOARD in t or "STACK A" in t or "Stack A" in t: break
    else:
        raise RuntimeError("deck board never showed after SSO retries")
    do_task(tag,second=second); time.sleep(4)
    after=get(); print(tag,"after",after,flush=True)
    return {"tag":tag,"before":before,"after":after}
if __name__=="__main__": run_main(arm)
