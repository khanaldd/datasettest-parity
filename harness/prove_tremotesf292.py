#!/usr/bin/env python3
import os,sys,json,time,urllib.request,urllib.error,subprocess
sys.path.insert(0,os.path.dirname(__file__))
from ui import *
RPC="http://127.0.0.1:12000/transmission/rpc"
SID=None
def rpc(method,args=None):
    global SID
    for _ in range(3):
        req=urllib.request.Request(RPC,data=json.dumps({"method":method,"arguments":args or {}}).encode(),headers={"Content-Type":"application/json",**({"X-Transmission-Session-Id":SID} if SID else {})})
        try:
            with urllib.request.urlopen(req,timeout=15) as r: return json.loads(r.read())
        except urllib.error.HTTPError as e:
            if e.code==409: SID=e.headers.get("X-Transmission-Session-Id"); continue
            raise
    raise RuntimeError("rpc session")
def seed():
    rpc("session-set",{"alt-speed-enabled":True,"alt-speed-down":50,"alt-speed-up":60}); time.sleep(0.5)
    return get()
def get():
    a=rpc("session-get")["arguments"]; return {"down":a.get("alt-speed-down"),"up":a.get("alt-speed-up"),"enabled":a.get("alt-speed-enabled")}
PKG="org.equeim.tremotesf"
def install(apk):
    adb("uninstall",PKG); r=adb("install","-r",apk); print("install",apk,r.stdout,r.stderr,flush=True)
    if "Success" not in r.stdout: raise RuntimeError("install failed "+r.stdout+r.stderr)
    adb("shell","pm","clear",PKG)
def launch():
    adb("shell","monkey","-p",PKG,"-c","android.intent.category.LAUNCHER","1"); time.sleep(4); dump("launch")
def setup_server(tag):
    # First-run / add-server flow: dump and fill by labels; iterate from evidence if labels differ
    r=dump(tag+"-setup0"); print("SETUP UI",texts(r),flush=True)
    # If already connected (torrent list / menu), return
    t=" ".join([x[0] or "" for x in texts(r)]).lower()
    if "add server" in t or "new server" in t:
        try: tap_text("Add server",tag+"-add")
        except Exception: tap_desc("Add",tag+"-addd")
        r=dump(tag+"-setup1"); print("SETUP1",texts(r),flush=True)
    # Fill fields: try labels in order
    for label,val in [("Address","10.0.2.2"),("Host","10.0.2.2"),("Server","10.0.2.2"),("Port","12000"),("Name","parity")]:
        try: set_field_by_label(label,val,tag+"-field-"+label)
        except Exception as e: print("field skip",label,e,flush=True)
    dump(tag+"-setup-filled")
    for btn in ["Save","Connect","Add","OK","Done"]:
        try: tap_text(btn,tag+"-save",timeout=4); break
        except Exception: pass
    time.sleep(4); r=dump(tag+"-after-setup"); print("AFTER SETUP",texts(r),flush=True)
def do_task(tag,second=False):
    # Server settings > Speed ; may be in overflow menu
    for attempt in range(3):
        r=dump(tag+"-main"); print("MAIN",texts(r),flush=True)
        t=" ".join([(x[0] or "")+" "+(x[1] or "") for x in texts(r)]).lower()
        if "server settings" in t: tap_text("Server settings",tag+"-ss"); break
        # overflow
        try: tap_desc("More options",tag+"-overflow",timeout=5)
        except Exception:
            # tap top-right
            adb("shell","input","tap","1020","120"); time.sleep(1)
        r=dump(tag+"-menu"); print("MENU",texts(r),flush=True)
        t=" ".join([(x[0] or "")+" "+(x[1] or "") for x in texts(r)]).lower()
        if "server settings" in t: tap_text("Server settings",tag+"-ss2"); break
        if "settings" in t: tap_text("Settings",tag+"-set"); 
        else: back()
    time.sleep(2); r=dump(tag+"-serversettings"); print("SS",texts(r),flush=True)
    tap_text("Speed",tag+"-speed")
    time.sleep(2); r=dump(tag+"-speedpage"); print("SPEED",texts(r),flush=True)
    dump(tag+"-before-save")
    if not second:
        set_field_by_label("Download","111",tag+"-dl")
        set_field_by_label("Upload","222",tag+"-ul")
    else:
        # second route: upload first then download (field order reversed)
        set_field_by_label("Upload","222",tag+"-ul2")
        set_field_by_label("Download","111",tag+"-dl2")
    dump(tag+"-after-save"); time.sleep(2); back(); time.sleep(2)
def arm(apk,tag,second=False):
    before=seed(); print(tag,"before",before,flush=True)
    install(apk); launch(); setup_server(tag); do_task(tag,second=second)
    time.sleep(2); after=get(); print(tag,"after",after,flush=True)
    return {"tag":tag,"before":before,"after":after}
def main():
    mode=os.environ.get("MODE","full")
    buggy=os.environ["BUGGY_APK"]; fixed=os.environ["FIXED_APK"]
    results=[]
    if mode=="explore":
        results.append(arm(buggy,"explore-buggy"))
    else:
        for i in range(1,4): results.append(arm(buggy,f"buggy-{i}"))
        for i in range(1,4): results.append(arm(fixed,f"fixed-{i}"))
        results.append(arm(buggy,"second-route",second=True))
    json.dump(results,open(os.path.join(os.environ.get("EVIDENCE_DIR","evidence"),"app-results.json"),"w"),indent=2)
    print(json.dumps(results,indent=2))
if __name__=="__main__": main()
