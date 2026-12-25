#!/usr/bin/env python3
"""nextcloud-deck-644 CONTINUE-3F. Labels duplicated per save (SSO retry).
NC18.0.7 + Deck server 1.0.5 tarball. Seed board/stack/labels via API;
card created in app (report: web-created not affected), labels Parity+
Urgent, save, reopen, edit description, save again. Check label counts.
Second route: card+labels seeded via API (web-created equivalent), app
reopen+edit+save."""
import os,sys,time,subprocess
sys.path.insert(0,os.path.dirname(__file__))
from common import *  # noqa
from nc_common import nc_client,ensure_user,companion_login,deck_choose_account,occ
PORT,PKG=13101,"it.niedermann.nextcloud.deck"
BASE,APP_URL=f"http://127.0.0.1:{PORT}",f"http://10.0.2.2:{PORT}"
BOARD="Parity Deck 644"; CARD="Parity Deck Card 644"
def install_deck_server():
    code,out=occ(PORT,"app:list")
    if "deck:" in out and "1.0.5" in out:
        print("deck server 1.0.5 already",flush=True); return
    # download+extract tarball inside container, enable
    ps=subprocess.run(["docker","ps","--filter",f"publish={PORT}","--format","{{.Names}}"],capture_output=True,text=True)
    names=[n for n in ps.stdout.split() if n]; print("containers",names,flush=True)
    if not names: raise RuntimeError("SEED GATE no NC container")
    script=("cd /tmp && (curl -fsSL -o deck.tar.gz https://github.com/nextcloud/deck/releases/download/v1.0.5/deck.tar.gz "
            "|| wget -q -O deck.tar.gz https://github.com/nextcloud/deck/releases/download/v1.0.5/deck.tar.gz) "
            "&& mkdir -p /var/www/html/custom_apps && tar -xzf deck.tar.gz -C /var/www/html/custom_apps "
            "&& ls /var/www/html/custom_apps/deck/appinfo/info.xml && grep -m1 '<version>' /var/www/html/custom_apps/deck/appinfo/info.xml")
    r=subprocess.run(["docker","exec",names[0],"sh","-c",script],capture_output=True,text=True,timeout=300)
    print("deck tarball",r.returncode,(r.stdout+r.stderr)[-1000:],flush=True)
    subprocess.run(["docker","exec",names[0],"chown","-R","www-data:www-data","/var/www/html/custom_apps/deck"],capture_output=True,text=True)
    print(occ(PORT,"app:enable","deck"),flush=True)
    print(occ(PORT,"app:list"),flush=True)
def boards(cu):
    code,data=cu.json("GET","/index.php/apps/deck/api/v1.0/boards")
    print("boards",code,str(data)[:500],flush=True)
    return data if isinstance(data,list) else []
def seed(second=False):
    c=nc_client(PORT,"parityadmin"); ensure_user(c,USER)
    occ(PORT,"config:system:set","trusted_domains","2","--value=10.0.2.2")
    occ(PORT,"config:system:set","trusted_domains","3","--value=127.0.0.1")
    install_deck_server()
    cu=nc_client(PORT)
    for b in boards(cu):
        if isinstance(b,dict) and b.get("title")==BOARD:
            print("delete board",b.get("id"),cu.req("DELETE",f"/index.php/apps/deck/api/v1.0/boards/{b.get('id')}")[0],flush=True)
    code,board=cu.json("POST","/index.php/apps/deck/api/v1.0/boards",{"title":BOARD,"color":"0082c9"})
    print("board",code,str(board)[:600],flush=True); bid=board.get("id") if isinstance(board,dict) else None
    if not bid: raise RuntimeError("SEED GATE board create (deck server?)")
    code,st=cu.json("POST",f"/index.php/apps/deck/api/v1.0/boards/{bid}/stacks",{"title":"To do","order":1})
    print("stack",code,str(st)[:400],flush=True); sid=st.get("id") if isinstance(st,dict) else None
    # labels: board may have defaults; create Parity/Urgent if absent
    code,detail=cu.json("GET",f"/index.php/apps/deck/api/v1.0/boards/{bid}")
    print("board detail labels",str(detail.get("labels") if isinstance(detail,dict) else detail)[:800],flush=True)
    existing={l.get("title"):l.get("id") for l in (detail.get("labels") or [])} if isinstance(detail,dict) else {}
    for title,color in [("Parity","31CC7C"),("Urgent","FF7A66")]:
        if title not in existing:
            code,lab=cu.json("POST",f"/index.php/apps/deck/api/v1.0/boards/{bid}/labels",{"title":title,"color":color})
            print("label",title,code,str(lab)[:300],flush=True)
    if second and sid:
        # web-created equivalent: card + label assignment via API
        code,card=cu.json("POST",f"/index.php/apps/deck/api/v1.0/boards/{bid}/stacks/{sid}/cards",
            {"title":CARD,"type":"plain","order":1,"description":"First line for parity check"})
        print("seed card (second)",code,str(card)[:500],flush=True)
        cid=card.get("id") if isinstance(card,dict) else None
        code,detail=cu.json("GET",f"/index.php/apps/deck/api/v1.0/boards/{bid}")
        for l in (detail.get("labels") or []) if isinstance(detail,dict) else []:
            if l.get("title") in ("Parity","Urgent") and cid:
                print("assign",l.get("title"),cu.json("PUT",f"/index.php/apps/deck/api/v1.0/boards/{bid}/stacks/{sid}/cards/{cid}/assignLabel",{"labelId":l.get("id")}),flush=True)
    return get()
def get():
    cu=nc_client(PORT); counts={"Parity":0,"Urgent":0}; found=False
    for b in boards(cu):
        if not isinstance(b,dict) or b.get("title")!=BOARD: continue
        code,stacks=cu.json("GET",f"/index.php/apps/deck/api/v1.0/boards/{b.get('id')}/stacks")
        print("stacks",code,str(stacks)[:2000],flush=True)
        for s in stacks if isinstance(stacks,list) else []:
            for card in (s.get("cards") or []) if isinstance(s,dict) else []:
                if card.get("title")==CARD:
                    found=True
                    for l in card.get("labels") or []:
                        t=l.get("title") if isinstance(l,dict) else str(l)
                        if t in counts: counts[t]+=1
                    print("card labels raw",card.get("labels"),flush=True)
    print("label counts",counts,"found",found,flush=True)
    return {"labels":counts}
def create_card(tag):
    # pull-refresh + wait for label sync
    adb("shell","input","swipe","540","600","540","1400","600"); time.sleep(8)
    r=dump(tag+"-board-open"); print("BOARD",texts(r),flush=True)
    if not exact_nodes(r,BOARD):
        tap_any([], [BOARD], tag+"-board"); time.sleep(3); r=dump(tag+"-board-open2"); print("BOARD2",texts(r),flush=True)
    if not try_tap(["fab"],["Add new card","Add card"],tag+"-add-card"):
        # tap + icon top/bottom right area probe
        r=dump(tag+"-add-probe"); print("ADD PROBE",texts(r),flush=True)
        adb("shell","input","tap","980","2200"); time.sleep(2)
    time.sleep(2); r=dump(tag+"-card-form"); print("CARD FORM",texts(r),flush=True)
    set_field(["title"],["Card title","Title"],CARD,tag+"-title")
    # description if present
    try: set_field(["description"],["Description"],"First line for parity check",tag+"-desc")
    except Exception as e: print("desc miss",e,flush=True)
    dump(tag+"-before-save-card")
    # labels before first save (report order: create, pick labels, save)
    pick_labels(tag)
    dump(tag+"-before-save")
    tap_any(["action_card_save"],["Save"],tag+"-save1"); time.sleep(6); dump(tag+"-after-save")
    r=dump(tag+"-board-after-save1"); print("BOARD AFTER SAVE1",texts(r),flush=True)
    if exact_nodes(r,CARD):
        tap_any([],[CARD],tag+"-reopen-for-labels"); time.sleep(3)
        r=dump(tag+"-detail-for-labels"); print("DETAIL LABELS",texts(r),flush=True)
        pick_labels(tag+"-retry")
        dump(tag+"-before-save-retry")
        tap_any(["action_card_save"],["Save"],tag+"-save-retry"); time.sleep(6); dump(tag+"-after-save-retry")
def pick_labels(tag):
    for lab in ["Parity","Urgent"]:
        r=dump(tag+f"-labels-{lab}"); print("LABELS",lab,texts(r),flush=True)
        fld=[n for n in nodes(r) if (n.get("resource-id") or "").endswith("/labels")]
        if not fld: print("no labels field",flush=True); return
        tap_node(fld[0]); time.sleep(2.5); r=dump(tag+f"-label-tap-{lab}"); print("LABEL TAP",lab,texts(r),flush=True); type_value(lab); time.sleep(2.5)
        r=dump(tag+f"-label-dropdown-{lab}"); print("DROPDOWN",lab,texts(r),flush=True)
        # dropdown item is a second exact node besides the field itself
        hits=[n for n in exact_nodes(r,lab) if not (n.get("resource-id") or "").endswith("/labels")]
        if hits:
            tap_node(hits[-1]); time.sleep(2)
        else:
            # chip dropdown not in UI dump (screenshot 51756059780): tap chip
            print("dropdown chip tap",lab,flush=True)
            adb("shell","input","tap","250","660"); time.sleep(2)
        r=dump(tag+f"-picked-{lab}"); print("PICKED",lab,texts(r),flush=True)
    hide_kb()
def reopen_edit_save(tag):
    r=dump(tag+"-board-again"); print("BOARD AGAIN",texts(r),flush=True)
    if not exact_nodes(r,CARD):
        # maybe still in editor; back to board
        back(); time.sleep(2); r=dump(tag+"-board-again2"); print("BOARD2",texts(r),flush=True)
    tap_any([],[CARD],tag+"-reopen"); time.sleep(3); r=dump(tag+"-card-detail"); print("DETAIL",texts(r),flush=True)
    # edit description: tap description field, append second line
    try:
        set_field(["description"],["Description","First line for parity check"],
                  "First line for parity check\nUpdated after review",tag+"-desc2")
    except Exception as e:
        print("desc2 miss",e,flush=True)
        if try_tap([],["First line for parity check","Description"],tag+"-desc-tap"):
            time.sleep(1.5); type_value("\nUpdated after review"); hide_kb()
    dump(tag+"-before-save2")
    tap_any(["action_card_save"],["Save"],tag+"-save2"); time.sleep(5); dump(tag+"-after-save2")
    # sync wait: label duplication happens on sync retry
    time.sleep(8); dump(tag+"-after-sync-wait")
def do_task(tag,second=False):
    if second:
        tap_any([],[BOARD],tag+"-board"); time.sleep(3); dump(tag+"-board-open")
        reopen_edit_save(tag)
    else:
        create_card(tag)
        reopen_edit_save(tag)
def choose644(tag):
    for step in range(10):
        r=dump(f"{tag}-sso{step}"); print("SSO644",step,texts(r),flush=True)
        if exact_nodes(r,BOARD) and find(r,rid="fab"): return True
        if find(r,rid="add_button"):
            tap_any(["add_button"],["CHOOSE ACCOUNT"],tag+"-choose"); time.sleep(3); continue
        if exact_nodes(r,"OK") and any("@" in (n.get("text") or "") for n in nodes(r)):
            for n in nodes(r):
                if "@" in (n.get("text") or ""): tap_node(n); time.sleep(1); break
            try_tap([],["OK"],tag+"-ok"); time.sleep(4); continue
        if exact_nodes(r,"Allow"):
            try_tap([],["Allow"],tag+"-allow"); time.sleep(4); continue
        time.sleep(3)
    raise RuntimeError("deck644 SSO gate")
def arm(apk,tag,second=False):
    before=seed(second=second); print(tag,"before",before,flush=True)
    pkg=install_discover(apk,tag,PKG); launch(pkg,tag)
    if not companion_login(tag,PORT):
        raise RuntimeError("companion gate Files SSO missing")
    adb("shell","am","force-stop",pkg); time.sleep(1); launch(pkg,tag+"-deck")
    choose644(tag); time.sleep(5); dump(tag+"-ready")
    do_task(tag,second=second); time.sleep(5)
    after=get(); print(tag,"after",after,flush=True)
    return {"tag":tag,"before":before,"after":after}
if __name__=="__main__": run_main(arm)
