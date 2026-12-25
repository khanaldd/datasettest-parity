#!/usr/bin/env python3
"""piwigo-166: app upload strips EXIF metadata, web keeps it.
Fix vs 51340184149: login fields re-dumped before each tap (keyboard
shift made stale user-field tap hit Login as guest -> empty Albums).
Seed dummy is a real JPEG; get() filters category images by name and
does not seed. Made-up accounts only."""
import os, sys, time, json, base64, tempfile
sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa
import common as _common
_orig=_common.dismiss_dialogs
def _anr(r,tag,rounds=5):
    for _i in range(6):
        title=" ".join((n.get("text") or "") for n in nodes(r) if (n.get("resource-id") or "").endswith("alertTitle"))
        if "isn't responding" not in title and "keeps stopping" not in title: break
        rid="aerr_close" if ("Launcher" in title or "System UI" in title or "keeps stopping" in title) else "aerr_wait"
        hit=[n for n in nodes(r) if (n.get("resource-id") or "").endswith(rid)]
        if not hit: break
        tap_node(hit[0]); time.sleep(4); r=dump(tag+"-anr")
    try: return _orig(r,tag,rounds=rounds)
    except Exception as e: print("dismiss race",e,flush=True); return r
_common.dismiss_dialogs=_anr
from api import Client, wait_health
PORT,PKG=12916,"com.piwigo.piwigo_ng"
BASE,APP_URL=f"http://127.0.0.1:{PORT}",f"http://10.0.2.2:{PORT}"
FIXTURE_B64="/9j/4AAQSkZJRgABAQAAAQABAAD/4QEMRXhpZgAASUkqAAgAAAAFAA8BAgAKAAAAqgAAABABAgAMAAAAtAAAADIBAgAUAAAAwAAAAGmHBAABAAAASgAAACWIBAABAAAAaAAAAAAAAAACAAOQAgAUAAAAwAAAAASQAgAUAAAAwAAAAAAAAAAFAAAAAQAEAAAAAgMAAAEAAgACAAAATgAAAAIABQADAAAA1AAAAAMAAgACAAAARQAAAAQABQADAAAA7AAAAAAAAABQYXJpdHlDYW0AUGFyaXR5TW9kZWwAMjAyMzowNToxNyAxMjozNDo1NgAzAAAAAQAAAB4AAAABAAAAAAAAAAEAAAAAAAAAAQAAAAcAAAABAAAAHgAAAAEAAAD/2wBDAAgGBgcGBQgHBwcJCQgKDBQNDAsLDBkSEw8UHRofHh0aHBwgJC4nICIsIxwcKDcpLDAxNDQ0Hyc5PTgyPC4zNDL/2wBDAQkJCQwLDBgNDRgyIRwhMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjL/wAARCABAAEADASIAAhEBAxEB/8QAHwAAAQUBAQEBAQEAAAAAAAAAAAECAwQFBgcICQoL/8QAtRAAAgEDAwIEAwUFBAQAAAF9AQIDAAQRBRIhMUEGE1FhByJxFDKBkaEII0KxwRVS0fAkM2JyggkKFhcYGRolJicoKSo0NTY3ODk6Q0RFRkdISUpTVFVWV1hZWmNkZWZnaGlqc3R1dnd4eXqDhIWGh4iJipKTlJWWl5iZmqKjpKWmp6ipqrKztLW2t7i5usLDxMXGx8jJytLT1NXW19jZ2uHi4+Tl5ufo6erx8vP09fb3+Pn6/8QAHwEAAwEBAQEBAQEBAQAAAAAAAAECAwQFBgcICQoL/8QAtREAAgECBAQDBAcFBAQAAQJ3AAECAxEEBSExBhJBUQdhcRMiMoEIFEKRobHBCSMzUvAVYnLRChYkNOEl8RcYGRomJygpKjU2Nzg5OkNERUZHSElKU1RVVldYWVpjZGVmZ2hpanN0dXZ3eHl6goOEhYaHiImKkpOUlZaXmJmaoqOkpaanqKmqsrO0tba3uLm6wsPExcbHyMnK0tPU1dbX2Nna4uPk5ebn6Onq8vP09fb3+Pn6/9oADAMBAAIRAxEAPwDkKKKK8U/TAooooAKKKKACiiigAooooAKKKKACiiigAooooAKKKKACiiigAooooAKKKKACiiigAooooAKKKKACiiigD//Z"
FIXTURE_NAME="parity-piwigo.jpg"
DUMMY_B64="/9j/4AAQSkZJRgABAQAAAQABAAD/2wBDAAgGBgcGBQgHBwcJCQgKDBQNDAsLDBkSEw8UHRofHh0aHBwgJC4nICIsIxwcKDcpLDAxNDQ0Hyc5PTgyPC4zNDL/2wBDAQkJCQwLDBgNDRgyIRwhMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjL/wAARCABAAEADASIAAhEBAxEB/8QAHwAAAQUBAQEBAQEAAAAAAAAAAAECAwQFBgcICQoL/8QAtRAAAgEDAwIEAwUFBAQAAAF9AQIDAAQRBRIhMUEGE1FhByJxFDKBkaEII0KxwRVS0fAkM2JyggkKFhcYGRolJicoKSo0NTY3ODk6Q0RFRkdISUpTVFVWV1hZWmNkZWZnaGlqc3R1dnd4eXqDhIWGh4iJipKTlJWWl5iZmqKjpKWmp6ipqrKztLW2t7i5usLDxMXGx8jJytLT1NXW19jZ2uHi4+Tl5ufo6erx8vP09fb3+Pn6/9oADAMBAAIRAxEAPwDxaiiiv1k4QooooAKKKKACiiigAooooAKKKKACiiigAooooAKKKKACiiigAooooAKKKKACiiigAooooAKKKKACiiigD//Z"  # different md5: app skips duplicates already in Piwigo
_client=None
def _login(c):
    code,out=c.req("POST","/ws.php?format=json",{"method":"pwg.session.login","username":USER,"password":PASS},form=True)
    ok='"stat":"ok"' in out.replace(" ","")
    print("piwigo login",code,"ok" if ok else out[:300],flush=True); return ok
def _install(c):
    form={"language":"en_UK","dbhost":"db","dbuser":"piwigo","dbpasswd":PASS,"dbname":"piwigo","prefix":"piwigo_","admin_name":USER,"admin_pass1":PASS,"admin_pass2":PASS,"admin_mail":"parity@example.invalid","install":"Start installation"}
    code,out=c.req("POST","/install.php?language=en_UK",form,form=True)
    print("piwigo installer",code,out[:300],flush=True)
def ws_post(c,method,**kw):
    body={"method":method}; body.update(kw)
    code,d=c.json("POST","/ws.php?format=json",body,form=True)
    print("ws POST",method,code,str(d)[:600],flush=True); return d
def ws(c,method,**kw):
    q="&".join([f"method={method}"]+[f"{k}={v}" for k,v in kw.items()])
    code,d=c.json("GET",f"/ws.php?format=json&{q}")
    print("ws",method,code,str(d)[:900],flush=True); return d
def client():
    global _client
    if _client: return _client
    c=Client(BASE); wait_health(c,"/",want=(200,302,401,403))
    for _ in range(6):
        if _login(c): break
        _install(c); time.sleep(5)
    else: raise RuntimeError("seed gate: installer/login failing")
    _client=c; return c
def album_id(c):
    cats=ws(c,"pwg.categories.getList")
    rows=(((cats.get("result") or {}).get("categories")) if isinstance(cats,dict) else None) or []
    for r in rows:
        if isinstance(r,dict) and r.get("name")=="Parity Album": return r.get("id"),rows
    return None,rows
def cat_images(c,cid):
    d=ws(c,"pwg.categories.getImages",cat_id=cid,per_page=100)
    imgs=(((d.get("result") or {}).get("images")) if isinstance(d,dict) else None) or []
    return imgs if isinstance(imgs,list) else []
def add_image(c,cid,name,filename,data):
    b="----parityseed"
    body=(f"--{b}\r\nContent-Disposition: form-data; name=\"method\"\r\n\r\npwg.images.addSimple\r\n--{b}\r\nContent-Disposition: form-data; name=\"category[]\"\r\n\r\n{cid}\r\n--{b}\r\nContent-Disposition: form-data; name=\"name\"\r\n\r\n{name}\r\n--{b}\r\nContent-Disposition: form-data; name=\"image\"; filename=\"{filename}\"\r\nContent-Type: image/jpeg\r\n\r\n").encode()+data+(f"\r\n--{b}--\r\n").encode()
    code,out=c.req("POST","/ws.php?format=json",body,{"Content-Type":f"multipart/form-data; boundary={b}"})
    print("addSimple",name,code,out[:600],flush=True)
    ws_post(c,"pwg.images.emptyLounge")
    return out
def seed():
    c=client(); cid,rows=album_id(c)
    if not cid:
        ws_post(c,"pwg.categories.add",name="Parity Album",status="public")
        cid,rows=album_id(c)
    tags=ws(c,"pwg.tags.getList")
    have={r.get("name") for r in ((((tags.get("result") or {}).get("tags")) if isinstance(tags,dict) else None) or []) if isinstance(r,dict)}
    for t in ("parity-tag-1","parity-tag-2","parity-tag-3"):
        if t not in have: ws_post(c,"pwg.tags.add",name=t)
    imgs=cat_images(c,cid)
    for im in imgs:
        if isinstance(im,dict) and ("Parity Piwigo" in (im.get("name") or "") or "parity-piwigo" in (im.get("name") or "") or (im.get("file") or "")=="parity-piwigo.jpg"):
            ws_post(c,"pwg.images.delete",image_id=im["id"])
    imgs=cat_images(c,cid)
    if not any(isinstance(im,dict) and (im.get("name") or "")=="Seed Dummy" for im in imgs):
        add_image(c,cid,"Seed Dummy","seed-dummy.jpg",base64.b64decode(DUMMY_B64))
    cid,rows=album_id(c); print("seed album rows",rows,flush=True)
    print("seed cat images",[(i.get("id"),i.get("name")) for i in cat_images(c,cid) if isinstance(i,dict)],flush=True)
    return get()
def get():
    c=client(); ws_post(c,"pwg.images.emptyLounge"); cid,_=album_id(c)
    imgs=[im for im in cat_images(c,cid) if isinstance(im,dict) and ("Parity Piwigo" in (im.get("name") or "") or "parity-piwigo" in (im.get("name") or "") or (im.get("file") or "")=="parity-piwigo.jpg")]
    print("parity images",[(i.get("id"),i.get("name"),i.get("date_creation"),i.get("latitude"),i.get("longitude")) for i in imgs],flush=True)
    if not imgs: return {"metadata":"missing/default"}
    info=ws(c,"pwg.images.getInfo",image_id=max(imgs,key=lambda i:int(i["id"]))["id"])
    s=str(info); print("getInfo full",s[:2500],flush=True)
    ok=("2023-05-17" in s or "2023:05:17" in s)
    gps=("51.5" in s)
    print("metadata check date_ok",ok,"gps_ok",gps,flush=True)
    return {"metadata":"seeded EXIF DateTimeOriginal+GPS" if (ok and gps) else "missing/default"}

def fill_idx(idx,val,tag):
    for attempt in range(4):
        r=dump(tag+f"-fill{idx}-{attempt}")
        edits=[n for n in nodes(r) if "EditText" in n.get("class","")]
        edits.sort(key=lambda n:center(n)[1])
        print("fill_idx",idx,attempt,len(edits),[n.get("text") for n in edits],flush=True)
        if len(edits)<=idx: raise RuntimeError(f"fill_idx {idx} edits {len(edits)}")
        tap_node(edits[idx]); time.sleep(0.8)
        adb("shell","input","keyevent","KEYCODE_CTRL_A"); time.sleep(0.4)
        adb("shell","input","keyevent","KEYCODE_DEL"); time.sleep(0.4)
        clear_field(); type_value(val); time.sleep(0.8)
        r=dump(tag+f"-filled{idx}-{attempt}")
        edits=[n for n in nodes(r) if "EditText" in n.get("class","")]
        edits.sort(key=lambda n:center(n)[1])
        got=(edits[idx].get("text") or "") if len(edits)>idx else ""
        ok=(got==val) or (set(got)=={"\u2022"} and len(got)==len(val))
        print("fill check",idx,repr(got)[:60],"ok",ok,flush=True)
        hide_kb(); time.sleep(0.8)
        if ok: return
    raise RuntimeError(f"field {idx} typing garbled want {val!r}")
def piwigo_setup(tag):
    r=dump(tag+"-login-probe"); print("LOGIN UI",texts(r),flush=True)
    proto=[n for n in nodes(r) if "https://" in (n.get("content-desc") or "")]
    if proto:
        tap_node(proto[0]); time.sleep(1.5); r=dump(tag+"-proto"); print("PROTO",texts(r),flush=True)
        hit=[n for n in nodes(r) if (n.get("text") or "") in ("http://","http") or (n.get("content-desc") or "") in ("http://","http")]
        if hit: tap_node(hit[0]); time.sleep(1.5)
    vals=[APP_URL.replace("http://",""),USER,PASS]
    for idx,val in enumerate(vals): fill_idx(idx,val,tag+"-login")
    hide_kb(); time.sleep(1); r=dump(tag+"-before-save-login"); print("BEFORE LOGIN TAP",texts(r),flush=True)
    hit=[n for n in nodes(r) if (n.get("text") or "").strip()=="Login" or (n.get("content-desc") or "").strip()=="Login"]
    if not hit: raise RuntimeError("exact Login button not found "+str(texts(r)))
    tap_node(hit[0]); time.sleep(6)
    for i in range(4):
        r=dump(tag+f"-after-setup{i}"); print("AFTER SETUP",texts(r),flush=True)
        allow=[n for n in nodes(r) if (n.get("resource-id") or "").endswith("permission_allow_button")]
        if allow and any("photos" in (n.get("text") or "") for n in nodes(r)):
            print("allowing photos permission",flush=True); tap_node(allow[0]); time.sleep(2); continue
        r2=_common.dismiss_dialogs(r,tag)
        if r2 is not r: time.sleep(2); continue
        break
    r=dump(tag+"-setup-assert")
    if not any("Albums" in ((n.get("text") or "")+(n.get("content-desc") or "")) for n in nodes(r)):
        raise RuntimeError("login failed, not on Albums: "+str(texts(r)))
def do_task(tag,second=False):
    jpg=base64.b64decode(FIXTURE_B64)
    _c=("parity-arm-"+tag).encode(); jpg=jpg[:2]+b"\xff\xfe"+(len(_c)+2).to_bytes(2,"big")+_c+jpg[2:]
    tmp=os.path.join(tempfile.gettempdir(),FIXTURE_NAME); open(tmp,"wb").write(jpg)
    print("push fixture",adb("push",tmp,f"/sdcard/DCIM/{FIXTURE_NAME}").stdout,flush=True)
    adb("shell","am","broadcast","-a","android.intent.action.MEDIA_SCANNER_SCAN_FILE","-d",f"file:///sdcard/DCIM/{FIXTURE_NAME}")
    for i in range(3):
        r=dump(tag+f"-albums-probe{i}"); print("ALBUMS UI",texts(r),flush=True)
        if any("Parity Album" in ((n.get("text") or "")+(n.get("content-desc") or "")) for n in nodes(r)): break
        swipe("down",tag+f"-albums-refresh{i}"); time.sleep(4)
    r=dump(tag+"-albums-final"); print("ALBUMS FINAL",texts(r),flush=True)
    # "Strip Private Metadata" must be OFF in both arms (default
    # checked=false in 51749136003; tapping it ON would strip).
    # Gear top-left.
    adb("shell","input","tap","70","200"); time.sleep(3)
    r=dump(tag+"-settings"); print("SETTINGS UI",texts(r),flush=True)
    for _i in range(3):
        hit=[n for n in nodes(r) if "metadata" in ((n.get("text") or "")+(n.get("content-desc") or "")).lower()]
        if hit:
            print("metadata setting node",hit[0].get("bounds"),hit[0].get("checked"),flush=True)
            if str(hit[0].get("checked")).lower() in ("true","1"):
                tap_node(hit[0]); time.sleep(2)
                r=dump(tag+"-settings-after"); print("SETTINGS AFTER",texts(r),flush=True)
            break
        swipe("up",tag+f"-settings-scroll{_i}"); time.sleep(2)
        r=dump(tag+f"-settings{_i}"); print("SETTINGS UI",texts(r),flush=True)
    adb("shell","input","keyevent","KEYCODE_BACK"); time.sleep(3)
    r=dump(tag+"-albums-after-settings"); print("ALBUMS AFTER SETTINGS",texts(r),flush=True)
    if any("Parity Album" in ((n.get("text") or "")+(n.get("content-desc") or "")) for n in nodes(r)):
        tap_any([],["Parity Album"],tag+"-album"); time.sleep(3); dump(tag+"-album-open")
    # overflow menu dump (admin upload entry may live there)
    r=dump(tag+"-pre-upload"); print("PRE UPLOAD",texts(r),flush=True)
    if not try_tap(["add","fab","upload"],["Add photo","Add photos","Upload photos"],tag+"-upload-entry"):
        # FAB icon bottom-right inside album; overflow only has
        # Uploads Queue (51340184149) - never tap that.
        adb("shell","input","tap","950","2150"); time.sleep(2)
        r=dump(tag+"-fab-probe"); print("FAB PROBE",texts(r),flush=True)
    time.sleep(2); r=dump(tag+"-upload-menu"); print("UPLOAD MENU",texts(r),flush=True)
    # permission dialogs for gallery
    r=_common.dismiss_dialogs(r,tag)
    if not try_tap([],["Upload Photos","Upload from gallery","Gallery","Choose photo","From gallery"],tag+"-gallery"):
        print("no gallery entry; assuming picker/menu already",flush=True)
    time.sleep(3); r=dump(tag+"-picker"); print("PICKER",texts(r),flush=True)
    allow=[n for n in nodes(r) if (n.get("resource-id") or "").endswith("permission_allow_button")]
    if allow:
        tap_node(allow[0]); time.sleep(3); r=dump(tag+"-picker2"); print("PICKER2",texts(r),flush=True)
    # photo picker may show thumbnails without filename; tap first image-ish / filename
    if not try_tap([],[FIXTURE_NAME,"parity-piwigo"],tag+"-pick-photo"):
        print("picker filename miss, tapping first thumbnail area",flush=True)
        adb("shell","input","tap","270","600"); time.sleep(3)
    r=dump(tag+"-upload-form"); print("UPLOAD FORM",texts(r),flush=True)
    # album selector if present and not already in album (second route)
    if second and try_tap([],["Select album","Choose album"],tag+"-album-select"):
        time.sleep(2); r=dump(tag+"-album-picker"); print("ALBUM PICKER",texts(r),flush=True)
        try_tap([],["Parity Album"],tag+"-album-pick"); time.sleep(2); dump(tag+"-form-album")
    # Positional form fill (Flutter edits unlabeled; set_field spliced
    # name/author/desc all into Title in 51740790678)
    fields=[("Parity Piwigo 12916","title")] if second else [("Parity Piwigo 12916","title"),("Parity Author","author"),("Parity description","desc")]
    for idx,(val,nm) in enumerate(fields):
        fill_idx(idx,val,tag+"-"+nm)
    hide_kb(); time.sleep(1)
    # Privacy dropdown (main route only; second route minimal form)
    r=dump(tag+"-privacy-probe"); print("PRIVACY PROBE",texts(r),flush=True)
    if not second and try_tap([],["Who can see this photo?\nUnchanged","Unchanged"],tag+"-privacy"):
        time.sleep(2); r=dump(tag+"-privacy-menu"); print("PRIVACY MENU",texts(r),flush=True)
        if not try_tap([],["Everybody","Everyone","Public","All","Visible to everyone"],tag+"-privacy-pick"):
            adb("shell","input","keyevent","KEYCODE_BACK"); time.sleep(1)
    if not second and try_tap([],["Tags","Add tags"],tag+"-tags"):
        time.sleep(2); r=dump(tag+"-tags-picker"); print("TAGS",texts(r),flush=True)
        try_tap([],["parity-tag-1"],tag+"-pick-tag"); time.sleep(1)
        try_tap([],["Confirm","Done","OK"],tag+"-tags-confirm"); time.sleep(2)
    hide_kb(); time.sleep(1)
    r=dump(tag+"-form-filled"); print("FORM FILLED",texts(r),flush=True)
    # Scroll to exact Upload button (title is "Upload Photos")
    for i in range(4):
        r=dump(tag+f"-upload-probe{i}"); print("UPLOAD PROBE",texts(r),flush=True)
        hit=[n for n in nodes(r) if (n.get("text") or "").strip()=="Upload" or (n.get("content-desc") or "").strip()=="Upload"]
        if hit:
            dump(tag+"-before-save"); tap_node(hit[0]); break
        swipe("up",tag+f"-scroll-upload{i}"); time.sleep(1.5)
    else:
        raise RuntimeError("exact Upload button not found")
    time.sleep(12); r=dump(tag+"-after-save"); print("AFTER SAVE",texts(r),flush=True)
    r=_common.dismiss_dialogs(r,tag); time.sleep(8); r=dump(tag+"-after-save2"); print("AFTER SAVE2",texts(r),flush=True)
def arm(apk,tag,second=False):
    before=seed(); print(tag,"before",before,flush=True)
    pkg=install_discover(apk,tag,PKG); launch(pkg,tag)
    piwigo_setup(tag); time.sleep(3); dump(tag+"-ready")
    do_task(tag,second=second); time.sleep(4)
    after=get(); print(tag,"after",after,flush=True)
    return {"tag":tag,"before":before,"after":after}
if __name__=="__main__":
    run_main(arm)
