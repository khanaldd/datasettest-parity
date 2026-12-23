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
    adb("shell","monkey","-p",PKG,"-c","android.intent.category.LAUNCHER","1"); time.sleep(4); r=dump("launch")
    if find(r,rid="permission_deny_button"): tap_rid("permission_deny_button","deny-notif"); time.sleep(2)
def setup_server(tag):
    r=dump(tag+"-setup0"); print("SETUP UI",texts(r),flush=True)
    set_field_by_rid("id/name_edit","parity",tag+"-name")
    set_field_by_rid("id/address_edit","10.0.2.2",tag+"-addr")
    set_field_by_rid("id/port_edit","12000",tag+"-port")
    back()  # hide keyboard
    dump(tag+"-setup-filled")
    tap_rid("id/save_button",tag+"-save")
    time.sleep(5); r=dump(tag+"-after-setup"); print("AFTER SETUP",texts(r),flush=True)
    t=" ".join([(x[0] or "") for x in texts(r)])
    if "Connection error" in t: raise RuntimeError("connection error after setup: "+t)
def do_task(tag,second=False):
    tap_rid("id/transmission_settings",tag+"-tsettings")
    time.sleep(2); r=dump(tag+"-serversettings"); print("SS",texts(r),flush=True)
    tap_rid("id/server_settings",tag+"-serversettings-tap"); time.sleep(2)
    r=dump(tag+"-serversettings2"); print("SS2",texts(r),flush=True)
    # Speed entry may need scroll
    for i in range(4):
        r=dump(tag+f"-ss{i}"); t=[x[0] for x in texts(r)]
        if any(x and x.strip()=="Speed" for x in t): tap_text("Speed",tag+"-speed"); break
        adb("shell","input","swipe","540","1800","540","700","300"); time.sleep(1)
    else: raise RuntimeError("Speed entry not found "+str(texts(r)))
    time.sleep(2); r=dump(tag+"-speedpage"); print("SPEED",texts(r),flush=True)
    dump(tag+"-before-save")
    # fields by rid if present else label; print rids in SPEED log for iteration
    def setf(labels,rids,val,name):
        r=dump(name+"-probe"); 
        for rid in rids:
            if find(r,rid=rid): set_field_by_rid(rid,val,name); return
        for lab in labels:
            try: set_field_by_label(lab,val,name); return
            except Exception as e: print("setf skip",lab,e,flush=True)
        raise RuntimeError("no field "+name+" ui="+str(texts(r)))
    if not second:
        setf(["Download speed limit","Download"],["alternative_download_speed_limit_edit"],["111"][0],tag+"-dl")
        setf(["Upload speed limit","Upload"],["alternative_upload_speed_limit_edit"],"222",tag+"-ul")
    else:
        setf(["Upload speed limit","Upload"],["alternative_upload_speed_limit_edit"],"222",tag+"-ul2")
        setf(["Download speed limit","Download"],["alternative_download_speed_limit_edit"],"111",tag+"-dl2")
    back(); dump(tag+"-after-save"); time.sleep(2); back(); time.sleep(2)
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
