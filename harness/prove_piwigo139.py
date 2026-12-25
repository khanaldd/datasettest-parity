#!/usr/bin/env python3
"""piwigo-139: upload with 3 tags saves only one tag (LOCAL PREP ONLY, not run, NOT PROVEN). Tier B.
Arms: MODE=explore one buggy arm; full buggy x3/fixed x3/second-route.
Every step dumps UI+screenshot; before-save/after-save around saves.
Made-up accounts only; tokens in memory, never printed."""
import os, sys, time, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa: F401,F403

# TeamD: ANR dialog ("X isn't responding", aerr_wait) ate qbit108 full
# 51299026755 / opentasks829 51299088243. Patch common.dismiss_dialogs
# (used by launch/tap_any/set_field/setup) to tap Wait first.
import common as _common
_orig_dismiss_dialogs = _common.dismiss_dialogs
def _dismiss_anr(r, tag, rounds=5):
    for _i in range(6):
        title = " ".join((n.get("text") or "") for n in nodes(r)
                         if (n.get("resource-id") or "").endswith("alertTitle"))
        if "isn't responding" not in title and "keeps stopping" not in title:
            break
        # Launcher/SystemUI ANR: Close app is safe and unblocks the app.
        # App ANR: Wait (never Close, that kills the arm).
        rid = "aerr_close" if ("Launcher" in title or "System UI" in title
                               or "keeps stopping" in title) else "aerr_wait"
        hit = [n for n in nodes(r) if (n.get("resource-id") or "").endswith(rid)]
        if not hit:
            break
        print("dismissing ANR dialog", title, "via", rid, "at", tag, flush=True)
        tap_node(hit[0]); time.sleep(4); r = dump(tag + "-anr-wait")
    try:
        return _orig_dismiss_dialogs(r, tag, rounds=rounds)
    except Exception as e:
        print("dismiss race ignored", e, flush=True)
        return r
_common.dismiss_dialogs = _dismiss_anr
from api import Client, wait_health
PORT, PKG = 12915, "com.piwigo.piwigo_ng"
BASE, APP_URL = f"http://127.0.0.1:{PORT}", "http://10.0.2.2:12917"

_proxy_started = False
def start_proxy():
    # v20 diagnostic: app uploadAsync creates image but name/tags lost
    # and form stays (stat fail/exception), while exact-value API diag
    # saves all 3. Log the app's actual multipart fields + response
    # through a forwarding proxy (password/cookie redacted).
    global _proxy_started
    if _proxy_started: return
    _proxy_started = True
    import threading, http.client
    from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
    class H(BaseHTTPRequestHandler):
        def log_message(self, *a): pass
        def _handle(self):
            n = int(self.headers.get("Content-Length") or 0)
            body = self.rfile.read(n) if n else b""
            if "uploadAsync" in self.path or "pwg.session.login" in body.decode(errors="ignore"):
                print("PROXY REQ", self.command, self.path, flush=True)
                for k, v in self.headers.items():
                    print("PROXY HDR", k, "<redacted>" if k.lower() in ("cookie", "authorization") else v, flush=True)
                txt = body.decode(errors="replace")
                for part in txt.split("\r\n\r\n"):
                    head = part.split("\r\n")[-3:]
                    _val = part.split("\r\n\r\n")[-1][:120].replace("\r", " ")
                    if PASS in _val or 'name="password"' in part: _val = "<redacted>"
                    print("PROXY PART", [h for h in head if "Content-" in h or "name=" in h],
                          "value=", _val, flush=True)
            conn = http.client.HTTPConnection("127.0.0.1", PORT, timeout=60)
            hdrs = {k: v for k, v in self.headers.items() if k.lower() not in ("host", "content-length", "connection")}
            conn.request(self.command, self.path, body=body, headers=hdrs)
            resp = conn.getresponse(); data = resp.read()
            if "uploadAsync" in self.path:
                print("PROXY RESP uploadAsync", resp.status, data[:600], flush=True)
            self.send_response(resp.status)
            for k, v in resp.getheaders():
                if k.lower() not in ("transfer-encoding", "content-length", "connection"):
                    self.send_header(k, v)
            self.send_header("Content-Length", str(len(data))); self.end_headers()
            self.wfile.write(data); conn.close()
        do_GET = _handle
        do_POST = _handle
    srv = ThreadingHTTPServer(("0.0.0.0", 12917), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    print("PROXY listening 12917 ->", PORT, flush=True)

_client = None
def _login(c):
    code, out = c.req("POST", "/ws.php?format=json", {"method": "pwg.session.login", "username": USER, "password": PASS}, form=True)
    ok = '"stat":"ok"' in out.replace(" ", "") or '"stat": "ok"' in out
    print("piwigo login", code, "ok" if ok else str(out)[:300], flush=True)
    return ok
def _install(c):
    # 51294318982/51294326482: server sat on the web installer, every
    # ws.php call returned installer HTML. DB password is PARITY_PASS
    # (compose MYSQL_PASSWORD=${PARITY_PASS:-...}); admin = parity/PASS.
    form = {"language": "en_UK", "dbhost": "db", "dbuser": "piwigo",
            "dbpasswd": PASS, "dbname": "piwigo", "prefix": "piwigo_",
            "admin_name": USER, "admin_pass1": PASS, "admin_pass2": PASS,
            "admin_mail": "parity@example.invalid",
            "install": "Start installation"}
    code, out = c.req("POST", "/install.php?language=en_UK", form, form=True)
    print("piwigo installer", code, str(out)[:400], flush=True)
def ws_post(c, method, **kw):
    body = {"method": method}; body.update(kw)
    code, d = c.json("POST", "/ws.php?format=json", body, form=True)
    print("ws POST", method, code, str(d)[:500], flush=True); return d
def client():
    global _client
    if _client: return _client
    c = Client(BASE); wait_health(c, "/", want=(200,302,401,403))
    for attempt in range(6):
        if _login(c): break
        _install(c); time.sleep(5)
    else:
        raise RuntimeError("seed gate: Piwigo installer/login still failing; do not launch app against uninstalled server")
    _client = c; return c
def ws(c, method, **kw):
    q = "&".join([f"method={method}"] + [f"{k}={v}" for k, v in kw.items()])
    code, d = c.json("GET", f"/ws.php?format=json&{q}")
    print("ws", method, code, str(d)[:700], flush=True); return d

def _pwg_token(c):
    d=ws(c,"pwg.session.getStatus")
    return ((d.get("result") or {}).get("pwg_token")) if isinstance(d,dict) else None
def delete_image(c,image_id):
    tok=_pwg_token(c)
    return ws_post(c,"pwg.images.delete",image_id=image_id,pwg_token=tok)
def seed():
    c = client()
    cats = ws(c, "pwg.categories.getList")
    cat_rows = (((cats.get("result") or {}).get("categories")) if isinstance(cats, dict) else None) or []
    if not any(isinstance(r, dict) and r.get("name") == "Parity Album" for r in cat_rows):
        ws_post(c, "pwg.categories.add", name="Parity Album", status="public")
    tags = ws(c, "pwg.tags.getList")
    tag_rows = (((tags.get("result") or {}).get("tags")) if isinstance(tags, dict) else None) or []
    have = {r.get("name") for r in tag_rows if isinstance(r, dict)}
    for t in ("parity-tag-1", "parity-tag-2", "parity-tag-3", "parity-tag-4-unused"):
        if t not in have:
            ws_post(c, "pwg.tags.add", name=t)
    # Empty album hidden in app (51313936451): seed dummy image in album
    try:
        import base64 as _b64
        _jpg=_b64.b64decode("/9j/4AAQSkZJRgABAQEASABIAAD/2wBDAP//////////////////////////////////////////////////////////////////////////////////////2wBDAf//////////////////////////////////////////////////////////////////////////////////////wAARCAABAAEDASIAAhEBAxEB/8QAFAABAAAAAAAAAAAAAAAAAAAACf/EABQQAQAAAAAAAAAAAAAAAAAAAAD/xAAUAQEAAAAAAAAAAAAAAAAAAAAA/8QAFBEBAAAAAAAAAAAAAAAAAAAAAP/aAAwDAQACEQMRAD8AvwH/2Q==")
        _cats=ws(c,"pwg.categories.getList")
        _rows=((((_cats.get("result") or {}).get("categories")) if isinstance(_cats,dict) else None) or [])
        _cid=next((r.get("id") for r in _rows if isinstance(r,dict) and r.get("name")=="Parity Album"),1)
        _b="----parityseed"
        _body=(f"--{_b}\r\nContent-Disposition: form-data; name=\"method\"\r\n\r\npwg.images.addSimple\r\n--{_b}\r\nContent-Disposition: form-data; name=\"category[]\"\r\n\r\n{_cid}\r\n--{_b}\r\nContent-Disposition: form-data; name=\"name\"\r\n\r\nSeed Dummy\r\n--{_b}\r\nContent-Disposition: form-data; name=\"image\"; filename=\"seed-dummy.jpg\"\r\nContent-Type: image/jpeg\r\n\r\n").encode()+_jpg+(f"\r\n--{_b}--\r\n").encode()
        _code,_out=c.req("POST","/ws.php?format=json",_body,{"Content-Type":f"multipart/form-data; boundary={_b}"}); print("seed dummy image",_code,str(_out)[:600],flush=True); ws_post(c,"pwg.images.emptyLounge")
    except Exception as e: print("seed dummy miss",e,flush=True)
    print("seed categories after dummy", ws(c, "pwg.categories.getList"), flush=True)
    for im in _all_images(c):
        if im.get("name") != "Seed Dummy" and im.get("id"):
            delete_image(c, im["id"])
    ws_post(c,"pwg.images.emptyLounge")
    return get()
def _all_images(c):
    cats=ws(c,"pwg.categories.getList")
    rows=(((cats.get("result") or {}).get("categories")) if isinstance(cats,dict) else None) or []
    out=[]
    for r in rows:
        if not isinstance(r,dict) or not r.get("id"): continue
        d=ws(c,"pwg.categories.getImages",cat_id=r["id"],per_page=100)
        imgs=(((d.get("result") or {}).get("images")) if isinstance(d,dict) else None) or []
        for im in imgs:
            if isinstance(im,dict) and im.get("id") not in [o.get("id") for o in out]: out.append(im)
    if not out:
        d=ws(c,"pwg.images.search",query="Parity")
        out=(((d.get("result") or {}).get("images")) if isinstance(d,dict) else None) or []
    return out

def api_upload_diag():
    # Diagnostic only (not verdict): server uploadAsync variants vs app.
    # omit-level known all3 (51773039539). Test level=0 and app field order.
    import hashlib, zlib, struct
    c=client()
    cats=ws(c,"pwg.categories.getList")
    rows=((((cats.get("result") or {}).get("categories")) if isinstance(cats,dict) else None) or [])
    cid=next((r.get("id") for r in rows if isinstance(r,dict) and r.get("name")=="Parity Album"),1)
    tags=ws(c,"pwg.tags.getAdminList")
    trows=((((tags.get("result") or {}).get("tags")) if isinstance(tags,dict) else None) or [])
    tids=[str(r.get("id")) for r in trows if isinstance(r,dict) and str(r.get("name","")) in ("parity-tag-1","parity-tag-2","parity-tag-3")] or ["1","2","3"]
    print("API DIAG tids",tids,flush=True)
    def _chunk(t,d):
        cc=struct.pack(">I",len(d))+t+d; return cc+struct.pack(">I",zlib.crc32(t+d)&0xffffffff)
    for variant in ("appvalues-octet",):
        rgb=hashlib.md5(("diag139-"+variant).encode()).digest()[:3]
        png=(b"\x89PNG\r\n\x1a\n"+_chunk(b"IHDR",struct.pack(">IIBBBBB",8,1,8,2,0,0,0))
             +_chunk(b"IDAT",zlib.compress(b"\x00"+rgb*8))+_chunk(b"IEND",b""))
        md5=hashlib.md5(png).hexdigest()
        b="----paritydiag"
        fields=[("chunks","1"),("chunk","0"),("chunk_sum",md5),("original_sum",md5),
                ("username",USER),("password",PASS),("filename","parity-piwigo.png"),
                ("category",str(cid)),("name","ParityPiwigo 12915"),("comment","Paritydescription"),
                ("tag_ids",",".join(tids)),("level","0")]
        filepart=(f"--{b}\r\nContent-Disposition: form-data; name=\"file\"; filename=\"parity-piwigo.png\"\r\nContent-Type: application/octet-stream\r\n\r\n").encode()+png+b"\r\n"
        def fieldpart(k,v):
            return (f"--{b}\r\nContent-Disposition: form-data; name=\"{k}\"\r\n\r\n{v}\r\n").encode()
        if True:
            # app ChunkedUploader: chunks/chunk/chunk_sum/original_sum/file/...data
            body=b"".join(fieldpart(k,v) for k,v in fields[:4])+filepart+b"".join(fieldpart(k,v) for k,v in fields[4:])
        else:
            body=b"".join(fieldpart(k,v) for k,v in fields)+filepart
        body+=(f"--{b}--\r\n").encode()
        code,out=c.req("POST","/ws.php?format=json&method=pwg.images.uploadAsync",body,{"Content-Type":f"multipart/form-data; boundary={b}"})
        print("API DIAG",variant,code,str(out)[:500],flush=True)
        ws_post(c,"pwg.images.emptyLounge")
        print("API DIAG get",variant,get(),flush=True)
        for im in _all_images(c):
            if im.get("name")!="Seed Dummy" and im.get("id"):
                delete_image(c,im["id"])
        ws_post(c,"pwg.images.emptyLounge")

def get():
    c = client(); ws_post(c,"pwg.images.emptyLounge")
    imgs = _all_images(c)
    out = []
    for im in imgs if isinstance(imgs, list) else []:
        if not isinstance(im, dict): continue
        info = ws(c, "pwg.images.getInfo", image_id=im.get("id"))
        res = (info.get("result") or {}) if isinstance(info, dict) else {}
        tags = [t.get("name") for t in (res.get("tags") or []) if isinstance(t, dict)]
        out.append({"id": im.get("id"), "name": res.get("name"), "tags": tags})
        print("piwigo getInfo full", {k:res.get(k) for k in ("id","file","name","comment","author","level","width","height","md5sum","date_creation")}, flush=True)
    print("piwigo parity images", out, flush=True)
    # Uploaded image is the one named Parity Piwigo* (dummy is Seed Dummy)
    ups = [o for o in out if o["name"] != "Seed Dummy"]
    if not ups: return {"tags": "none"}
    tags = max(ups,key=lambda o:o["id"] or 0)["tags"]
    n = sum(1 for t in ("parity-tag-1","parity-tag-2","parity-tag-3") if t in tags)
    print("piwigo uploaded tags", tags, flush=True)
    return {"tags": "all 3" if n == 3 else f"only {n} of 3"}
def do_task(tag, second=False):
    import base64, tempfile
    # Unique PNG per arm (md5 dedupe: fixed v2.1.0 skips photos already
    # in Piwigo, 51756208881/51758036960; COM-segment JPEG still dup).
    import zlib, struct, hashlib
    _rgb=hashlib.md5(tag.encode()).digest()[:3]
    def _chunk(t,d):
        c=struct.pack(">I",len(d))+t+d; return c+struct.pack(">I",zlib.crc32(t+d)&0xffffffff)
    _raw=b"\x00"+_rgb*8
    jpg=(b"\x89PNG\r\n\x1a\n"+_chunk(b"IHDR",struct.pack(">IIBBBBB",8,1,8,2,0,0,0))
         +_chunk(b"IDAT",zlib.compress(_raw))+_chunk(b"IEND",b""))
    fn = "parity-piwigo.png"
    tmp = os.path.join(tempfile.gettempdir(), fn); open(tmp, "wb").write(jpg)
    print("push fixture", adb("push", tmp, f"/sdcard/DCIM/{fn}").stdout, flush=True)
    adb("shell","am","broadcast","-a","android.intent.action.MEDIA_SCANNER_SCAN_FILE","-d",f"file:///sdcard/DCIM/{fn}")
    adb("shell","content","call","--uri","content://media","--method","scan_volume","--arg","external_primary")
    print("FIXTURE GATE: plain seeded JPEG", flush=True)
    for _i in range(3):
        r = dump(tag + f"-albums-probe{_i}"); print("ALBUMS UI", texts(r), flush=True)
        if any("Parity Album" in ((n.get("text") or "")+(n.get("content-desc") or "")) for n in nodes(r)):
            break
        swipe("down", tag + f"-albums-refresh{_i}"); time.sleep(4)
    r=dump(tag+"-albums-final"); print("ALBUMS FINAL",texts(r),flush=True)
    if second:
        print("SECOND ROUTE: same album, reverse tag order, top-right upload icon",flush=True)
    if any("Parity Album" in ((n.get("text") or "")+(n.get("content-desc") or "")) for n in nodes(r)):
        tap_any([], ["Parity Album"], tag+"-album"); time.sleep(3); dump(tag+"-album-open")
    # Upload entry inside album (FAB, icon-only). Overflow on Albums
    # only offers Uploads Queue (51340184149) - never tap that.
    r=dump(tag+"-album-screen"); print("ALBUM SCREEN",texts(r),flush=True)
    if not try_tap(["add","fab","upload"], ["Upload photos","Add photos","Add photo"], tag+"-upload-entry"):
        adb("shell","input","tap","950","2150"); time.sleep(2)
        r=dump(tag+"-fab-probe"); print("FAB PROBE",texts(r),flush=True)
    time.sleep(2); dump(tag+"-upload-menu")
    if not try_tap([], ["Upload Photos","Upload from gallery", "Gallery", "Choose photo","From gallery"], tag+"-gallery"):
        r=dump(tag+"-gallery-probe"); print("GALLERY PROBE",texts(r),flush=True)
        # Beta v2.0.1 FAB menu is icon-only (51766074220): gallery icon
        # is middle of three speed-dial buttons.
        adb("shell","input","tap","963","1855"); time.sleep(2)
        print("gallery icon tap",texts(dump(tag+"-gallery-icon")),flush=True)
    # Picker gate (explores 51749901659/51749915593): single blind tap
    # missed (buggy x+350 off-tile) or did not return (fixed); then
    # set_field wandered. Loop verified attempts until the Upload
    # Photos form is actually on screen.
    def _flat(r):
        return " | ".join((n.get("text") or "")+" "+(n.get("content-desc") or "") for n in nodes(r))
    def _form(r):
        f=_flat(r); return "Upload Photos" in f and ("Add Tag" in f or "Edit Photos to Upload" in f)
    def _picker(r):
        return any("documentsui" in (n.get("resource-id") or "") for n in nodes(r)) or "Recent files" in _flat(r) or "Recent images" in _flat(r)
    time.sleep(3)
    for attempt in range(8):
        r=dump(tag+f"-picker-try{attempt}")
        print("PICK TRY",attempt,"form",_form(r),"picker",_picker(r),texts(r)[:14],flush=True)
        if _form(r): break
        # Multi-select toolbar confirm if present
        conf=[n for n in nodes(r) if (n.get("text") or "").strip() in ("Open","OPEN","Select","SELECT")]
        if conf and attempt>0:
            tap_node(conf[0]); time.sleep(4); continue
        title=[n for n in nodes(r) if (n.get("text") or "").strip()==fn]
        tile=[n for n in nodes(r) if fn in (n.get("content-desc") or "") and "Preview" not in (n.get("content-desc") or "")]
        prev=[n for n in nodes(r) if (n.get("resource-id") or "").endswith("preview_icon")]
        lst=[n for n in nodes(r) if (n.get("resource-id") or "").endswith("sub_menu_list")]
        print("pick cands title",[n.get("bounds") for n in title],"tile",[n.get("bounds") for n in tile],"prev",[n.get("bounds") for n in prev],"list",[n.get("bounds") for n in lst],flush=True)
        if attempt==0 and title:
            x,y=center(title[0])
        elif attempt==1 and tile:
            x,y=center(tile[0]); y=max(y-120,300)
        elif attempt==2 and prev:
            m=re.match(r"\[(\d+),(\d+)\]\[(\d+),(\d+)\]",prev[0].get("bounds",""))
            x1,y1,x2,y2=map(int,m.groups()); x,y=max(x1-170,80),(y1+y2)//2
        elif attempt==3 and lst:
            x,y=center(lst[0])  # switch to list view, next loop taps row
        elif attempt==4 and title:
            x,y=center(title[0])
        elif tile:
            x,y=center(tile[0])
        elif title:
            x,y=center(title[0])
        else:
            x,y=215,1014
        print("pick tap",attempt,x,y,flush=True)
        adb("shell","input","tap",str(x),str(y)); time.sleep(5)
    r=dump(tag+"-upload-form"); print("UPLOAD FORM",texts(r),flush=True)
    if not _form(r):
        raise RuntimeError("picker gate: upload form not reached ui="+str(texts(r)))
    if second and try_tap([], ["Select album","Choose album","Album"], tag+"-album-select"):
        time.sleep(2); dump(tag+"-album-picker")
        try_tap([], ["Parity Album"], tag+"-album-pick"); time.sleep(2); dump(tag+"-form-album")
    # Form fields by position (Title, Description, ...). common.set_field
    # exact-verify false-failed 51749901659: Title held the value but
    # verify read the Description placeholder. Verify by substring.
    def _set_pos(idx,val,nm,coord_y=None):
        for a in range(5):
            r=dump(tag+f"-{nm}-probe{a}"); print("FORM",nm,texts(r),flush=True)
            edits=[n for n in nodes(r) if "EditText" in n.get("class","")]
            edits.sort(key=lambda n:center(n)[1])
            print("form edits",nm,[((n.get("text") or "")[:40],n.get("bounds")) for n in edits],flush=True)
            if len(edits)<=idx and coord_y is None:
                adb("shell","input","swipe","540","1800","540","900","300"); time.sleep(2); continue
            if len(edits)>idx:
                m=re.match(r"\[(\d+),(\d+)\]\[(\d+),(\d+)\]",edits[idx].get("bounds",""))
                x1,y1,x2,y2=map(int,m.groups())
                adb("shell","input","tap",str((x1+x2)//2),str(y1+(y2-y1)*7//10))
            else:
                adb("shell","input","tap","540",str(coord_y))
            time.sleep(0.8); clear_field()
            for _wi,_word in enumerate(val.split(" ")):
                if _wi: adb("shell","input","keyevent","62"); time.sleep(0.4)
                type_value(_word); time.sleep(0.4)
            time.sleep(0.8)
            r=dump(tag+f"-{nm}-check")
            _f=_flat(r)
            if val in _f or (nm=="name" and "12915" in _f and "Piwig" in _f) or (nm=="desc" and "descript" in _f.lower()):
                print("form field ok",nm,flush=True); return
            if coord_y is not None and not [n for n in nodes(r) if "EditText" in n.get("class","")]:
                print("form field typed unverified (no semantics)",nm,flush=True); return
            print("form field retry",nm,texts(r),flush=True)
        raise RuntimeError(f"form field gate {nm}={val!r} ui="+str(texts(r)))
    r=dump(tag+"-form-kind"); fixed_form = "Edit Photos to Upload" not in _flat(r)
    print("FORM KIND fixed_form",fixed_form,texts(r),flush=True)
    if fixed_form:
        # v2.1.0 semantics expose no EditText nodes (51752045806);
        # tap field coordinates from that run's screenshot.
        _set_pos(0,"Parity Piwigo 12915","name",coord_y=655); hide_kb()
        try:
            _set_pos(2,"Parity description","desc",coord_y=1330); hide_kb()
        except Exception as e:
            print("desc miss",e,flush=True)
    else:
        _set_pos(0,"Parity Piwigo 12915","name"); hide_kb()
        try:
            _set_pos(1,"Parity description","desc"); hide_kb()
        except Exception as e:
            print("desc miss",e,flush=True)
    hide_kb(); time.sleep(1)
    for i in range(4):
        r=dump(tag+f"-form-scroll{i}"); print("FORM SCROLL",i,texts(r),flush=True)
        if any("select a tag" in ((n.get("text") or "")+(n.get("content-desc") or "")).lower() for n in nodes(r)):
            break
        if fixed_form and any("add tag" in ((n.get("text") or "")+(n.get("content-desc") or "")).lower() for n in nodes(r)):
            break
        adb("shell","input","swipe","540","1900","540","800","300"); time.sleep(2)
    # Tags entry (51753843156: tapping "Add Tag" label did nothing;
    # buggy entry is the "Select a Tag" button, fixed is Add Tag row/+)
    for a in range(4):
        r=dump(tag+f"-tags-entry{a}"); print("TAGS ENTRY",a,texts(r),flush=True)
        if "parity-tag-1" in _flat(r) and ("Not Selected" in _flat(r) or "Tags" in _flat(r)):
            break
        if "Select a Tag" not in _flat(r) and "Add Tag" not in _flat(r):
            hide_kb(); adb("shell","input","swipe","540","1900","540","900","300"); time.sleep(2); continue
        sel=[n for n in nodes(r) if (n.get("content-desc") or "").strip()=="Select a Tag" or (n.get("text") or "").strip()=="Select a Tag"]
        add=[n for n in nodes(r) if (n.get("content-desc") or "").strip()=="Add Tag" or (n.get("text") or "").strip()=="Add Tag"]
        if sel:
            tap_node(sel[0])
        elif add:
            x,y=center(add[0]); adb("shell","input","tap","990",str(y)) if a%2==0 else tap_node(add[0])
        else:
            adb("shell","input","swipe","540","1900","540","900","300")
        time.sleep(2)
    r=dump(tag+"-tags-picker"); print("TAGS PICKER",texts(r),flush=True)
    if "parity-tag-1" not in _flat(r):
        raise RuntimeError("tags gate: picker not reached ui="+str(texts(r)))
    for t in (['parity-tag-3','parity-tag-2','parity-tag-1'] if second else ['parity-tag-1','parity-tag-2','parity-tag-3']):
        for _ta in range(3):
            r=dump(tag+"-pick-"+t+f"-{_ta}")
            cands=[n for n in nodes(r) if (n.get("text") or "").strip()==t or (n.get("content-desc") or "").strip()==t]
            if not cands:
                cands=[n for n in nodes(r) if t in ((n.get("text") or "")+(n.get("content-desc") or ""))]
                cands.sort(key=lambda n: len((n.get("text") or "")+(n.get("content-desc") or "")))
            print("tag pick cands",t,[(n.get("text"),n.get("bounds")) for n in cands],flush=True)
            if not cands: break
            # merged section node (e.g. "Not Selected\nparity-tag-3"): tap lower part where chip is
            n=cands[0]; x,y=center(n)
            if "\n" in (n.get("text") or ""):
                m=re.match(r"\[(\d+),(\d+)\]\[(\d+),(\d+)\]",n.get("bounds",""))
                if m:
                    x1,y1,x2,y2=map(int,m.groups()); x,y=[(x1+150,y2-58),(x1+263,y2-58),(x1+118,y2-85)][min(_ta,2)]
            adb("shell","input","tap",str(x),str(y)); time.sleep(1.5)
            r=dump(tag+"-tag-state-"+t)
            print("tag pick",t,_ta,texts(r),flush=True)
            # selected if t appears in Selected section: check form later; here break if Not Selected no longer lists t alone
            flat=_flat(r)
            if "Not Selected" in flat and t not in flat.split("Not Selected")[-1]:
                break
            if "Not Selected" not in flat:
                break
    # Confirm: buggy = real bottom Button; fixed = full-screen sheet
    # semantics (51753852486 tapping it opened new-tag dialog) -> Back.
    r=dump(tag+"-tags-confirm-probe"); print("TAGS CONFIRM PROBE",texts(r),flush=True)
    conf=[n for n in nodes(r) if (n.get("content-desc") or "").strip()=="Confirm" and "Button" in n.get("class","")]
    if conf:
        tap_node(conf[0])
    else:
        # Fixed modal Confirm button bottom (51760883137 screenshot);
        # Back may discard return value.
        adb("shell","input","tap","540","2225")
    time.sleep(2)
    r=dump(tag+"-tags-closed"); print("TAGS CLOSED",texts(r),flush=True)
    if "Enter a name for this new tag" in _flat(r):
        adb("shell","input","keyevent","KEYCODE_BACK"); time.sleep(2)
        print("new-tag dialog dismissed",texts(dump(tag+"-tags-closed2")),flush=True)
    hide_kb()
    # Privacy: Unchanged => _privacyLevel null => level field invalid/omitted
    # and name/tags lost in every build (51769418013). Set Everyone explicitly.
    for _pa in range(4):
        r=dump(tag+f"-privacy-probe{_pa}"); print("PRIVACY PROBE",_pa,texts(r),flush=True)
        if "Everybody" in _flat(r) and "Unchanged" not in _flat(r):
            break
        dd=[n for n in nodes(r) if "Who can see" in ((n.get("text") or "")+(n.get("content-desc") or "")) or (n.get("text") or "").strip()=="Unchanged" or (n.get("content-desc") or "").strip()=="Unchanged"]
        print("privacy dropdown cands",[(n.get("text"),n.get("content-desc"),n.get("bounds")) for n in dd],flush=True)
        if dd:
            _n=dd[0]; _m=re.match(r"\[(\d+),(\d+)\]\[(\d+),(\d+)\]",_n.get("bounds",""))
            if _m and int(_m.group(4))-int(_m.group(2))<80:
                # label only (buggy form): scroll dropdown into view, tap below label
                adb("shell","input","swipe","540","1900","540","1100","300"); time.sleep(2)
                r=dump(tag+f"-privacy-scrolled{_pa}"); print("PRIVACY SCROLLED",texts(r),flush=True)
                dd2=[n for n in nodes(r) if "Who can see" in ((n.get("text") or "")+(n.get("content-desc") or "")) or (n.get("text") or "").strip()=="Unchanged" or (n.get("content-desc") or "").strip()=="Unchanged"]
                print("privacy dropdown cands2",[(n.get("text"),n.get("content-desc"),n.get("bounds")) for n in dd2],flush=True)
                if dd2:
                    _n=dd2[0]; _m=re.match(r"\[(\d+),(\d+)\]\[(\d+),(\d+)\]",_n.get("bounds",""))
                    if _m and int(_m.group(4))-int(_m.group(2))<80:
                        adb("shell","input","tap","540",str(int(_m.group(4))+70))
                    else:
                        tap_node(_n)
                else:
                    adb("shell","input","tap","540","2050")
                time.sleep(2)
            else:
                tap_node(_n); time.sleep(2)
            r=dump(tag+"-privacy-options"); print("PRIVACY OPTIONS",texts(r),flush=True)
            ev=[n for n in nodes(r) if ((n.get("text") or "").strip().split("\n")[0] in ("Everybody","Everyone")) or ((n.get("content-desc") or "").strip().split("\n")[0] in ("Everybody","Everyone"))]
            if ev:
                tap_node(ev[0]); time.sleep(2)
                print("privacy Everybody tapped",texts(dump(tag+"-privacy-set")),flush=True)
                break
            print("privacy options no Everybody; not backing out",flush=True); break
        adb("shell","input","swipe","540","1900","540","900","300"); time.sleep(2)
    r=dump(tag+"-form-filled"); print("FORM FILLED",texts(r),flush=True)
    print("PRE-UPLOAD server",get(),flush=True)
    dump(tag+"-before-save")
    # Upload: fixed has exact Upload button; buggy v1.2.1 only the
    # top-right orange icon (51752035616: label tap hit the header).
    up=[]
    if second:
        print("second-route upload icon tap 990,200",flush=True)
        adb("shell","input","tap","990","200"); up=["icon"]
    for ui_ in range(5 if not second else 0):
        r=dump(tag+f"-upload-probe{ui_}"); print("UPLOAD PROBE",ui_,texts(r),flush=True)
        up=[n for n in nodes(r) if ((n.get("text") or "").strip()=="Upload" or (n.get("content-desc") or "").strip()=="Upload") and "Button" in n.get("class","")]
        if up: break
        adb("shell","input","swipe","540","1900","540","900","300"); time.sleep(2)
    if up and up[0]!="icon":
        print("upload button",up[0].get("bounds"),flush=True); tap_node(up[0])
    elif up:
        pass
    elif fixed_form:
        print("upload button not in semantics; tap bottom",flush=True)
        adb("shell","input","tap","540","2200")
    else:
        print("upload icon tap 990,200",flush=True)
        adb("shell","input","tap","990","200")
    for wait_i in range(12):
        time.sleep(5); r=dump(tag+f"-after-save{wait_i}"); print("AFTER SAVE",wait_i,texts(r),flush=True)
        if "No Wi-Fi" in _flat(r):
            _up=[n for n in nodes(r) if (n.get("text") or "").strip()=="Upload" or (n.get("content-desc") or "").strip()=="Upload"]
            print("wifi dialog confirm",[n.get("bounds") for n in _up],flush=True)
            if _up: tap_node(_up[-1]); time.sleep(5)
        cur=get(); print("upload poll",wait_i,cur,flush=True)
        if cur.get("tags")=="all 3":
            break
        if cur.get("tags")!="none" and wait_i>=5 and "Upload Photos" not in _flat(r):
            break
        if cur.get("tags")!="none" and wait_i>=11:
            break
    else:
        print("no upload on server; retry upload tap",flush=True)
        adb("shell","input","tap","990","200"); time.sleep(12)
        r=dump(tag+"-after-save-retry"); print("AFTER SAVE RETRY",texts(r),flush=True)

    try:
        _log=adb("logcat","-d","-t","12000").stdout.splitlines()
        _hits=[ln for ln in _log if "I/flutter" in ln or "E/flutter" in ln]
        print("LOGCAT upload hits",len(_hits),flush=True)
        print("\n".join(_hits[-60:])[:6000],flush=True)
    except Exception as e:
        print("logcat miss",e,flush=True)
    try:
        import subprocess as _sp
        _ids=_sp.run(["docker","ps","-q"],capture_output=True,text=True,timeout=20).stdout.split()
        for _cid in _ids:
            _out=_sp.run(["docker","exec",_cid,"sh","-c","tail -n 300 /config/log/nginx/access.log 2>/dev/null; tail -n 100 /config/log/nginx/error.log 2>/dev/null; tail -n 100 /config/log/php/error.log 2>/dev/null"],capture_output=True,text=True,timeout=30).stdout
            _lines=[ln for ln in _out.splitlines() if "uploadAsync" in ln or "PHP" in ln or "error" in ln.lower()]
            print("DOCKER LOG",_cid[:12],len(_lines),flush=True)
            print("\n".join(_lines[-40:])[:6000],flush=True)
    except Exception as e:
        print("docker log miss",e,flush=True)

def piwigo_setup(tag):
    r=dump(tag+"-login-probe"); print("LOGIN UI",texts(r),flush=True)
    proto=[n for n in nodes(r) if "https://" in (n.get("content-desc") or "")]
    if proto:
        tap_node(proto[0]); time.sleep(1.5); r=dump(tag+"-proto"); print("PROTO",texts(r),flush=True)
        hit=[n for n in nodes(r) if (n.get("text") or "") in ("http://","http") or (n.get("content-desc") or "") in ("http://","http")]
        if hit: tap_node(hit[0]); time.sleep(1.5)
    if not proto:
        # v1.2.1: protocol toggle is the prefix inside the focused server
        # field (LoginViewPage prefix InkWell); tap field then prefix.
        edits0=[n for n in nodes(r) if "EditText" in n.get("class","")]
        edits0.sort(key=lambda n:center(n)[1])
        if edits0:
            tap_node(edits0[0]); time.sleep(1.5); r=dump(tag+"-server-focus")
            print("SERVER FOCUS",texts(r),flush=True)
            tog=[n for n in nodes(r) if "https://" in (n.get("content-desc") or "")]
            if tog: tap_node(tog[0])
            else:
                x,y=center(edits0[0]); adb("shell","input","tap","286",str(y))
            time.sleep(1.5)
            r=dump(tag+"-proto-toggle"); print("PROTO TOGGLE",texts(r),flush=True)
    vals=[APP_URL.replace("http://",""),USER,PASS]
    for idx,(val,nm) in enumerate(zip(vals,["server","user","pass"])):
        r=dump(tag+f"-fields{idx}")  # fresh coords: keyboard shifts form
        edits=[n for n in nodes(r) if "EditText" in n.get("class","")]
        edits.sort(key=lambda n:center(n)[1])
        print("edits",nm,len(edits),[n.get("bounds") for n in edits],flush=True)
        if len(edits)<3: raise RuntimeError(f"login fields gone at {nm} ui={texts(r)}")
        for attempt in range(8):
            r=dump(tag+f"-fields{idx}-{attempt}")
            edits=[n for n in nodes(r) if "EditText" in n.get("class","")]
            edits.sort(key=lambda n:center(n)[1])
            tap_node(edits[idx]); time.sleep(0.8); clear_field()
            for _ch in val:
                adb("shell","input","text",_ch); time.sleep(0.12)
            time.sleep(0.8)
            r=dump(tag+"-"+nm+"-positional")
            if nm=="pass": break
            edits=[n for n in nodes(r) if "EditText" in n.get("class","")]
            edits.sort(key=lambda n:center(n)[1])
            got=(edits[idx].get("text") or "") if len(edits)>idx else ""
            print("field verify",nm,repr(got),flush=True)
            if val in got: break
    hide_kb(); time.sleep(1); r=dump(tag+"-before-save-login"); print("BEFORE LOGIN TAP",texts(r),flush=True)
    hit=[n for n in nodes(r) if (n.get("text") or "").strip()=="Login" or (n.get("content-desc") or "").strip()=="Login"]
    if not hit: raise RuntimeError("exact Login button not found "+str(texts(r)))
    tap_node(hit[0]); time.sleep(6)
    for i in range(4):
        r=dump(tag+f"-after-setup{i}"); print("AFTER SETUP",texts(r),flush=True)
        r2=_common.dismiss_dialogs(r,tag)
        if r2 is not r: time.sleep(2); continue
        break

def arm(apk, tag, second=False):
    start_proxy()
    before = seed(); print(tag, "before", str(before)[:900], flush=True)
    try: api_upload_diag()
    except Exception as e: print("API DIAG miss",e,flush=True)
    pkg = install_discover(apk, tag, PKG)
    for perm in ("android.permission.POST_NOTIFICATIONS","android.permission.READ_MEDIA_IMAGES","android.permission.READ_EXTERNAL_STORAGE","android.permission.CAMERA"):
        print("grant",perm,adb("shell","pm","grant",pkg,perm).stdout,adb("shell","pm","grant",pkg,perm).stderr,flush=True)
    adb("logcat","-c")
    print("resolve-activity", adb("shell","cmd","package","resolve-activity","--brief","-a","android.intent.action.MAIN","-c","android.intent.category.LAUNCHER",pkg).stdout, flush=True)
    print("monkey-out", adb("shell","monkey","-p",pkg,"-c","android.intent.category.LAUNCHER","1").stdout[-500:], flush=True)
    time.sleep(5); r=dump(tag+"-launch-direct"); print("LAUNCH DIRECT",texts(r),flush=True)
    def _launcher(rr):
        return any("nexuslauncher" in (n.get("resource-id") or "") or "Gmail" in (n.get("text") or "") for n in nodes(rr))
    if _launcher(r):
        adb("shell","input","keyevent","KEYCODE_BACK"); time.sleep(1)
        # manifest package is com.remi.piwigo_ng, applicationId com.piwigo.piwigo_ng
        out=adb("shell","am","start","-W","-n",pkg+"/com.remi.piwigo_ng.MainActivity")
        print("am start explicit",out.stdout,out.stderr,flush=True); time.sleep(6)
        r=dump(tag+"-launch-explicit"); print("LAUNCH EXPLICIT",texts(r),flush=True)
    if _launcher(r):
        hit=[n for n in nodes(r) if "Piwigo" in ((n.get("text") or "")+(n.get("content-desc") or ""))]
        if hit:
            print("tapping launcher icon",hit[0].get("bounds"),flush=True); tap_node(hit[0]); time.sleep(6)
            r=dump(tag+"-launch-icon"); print("LAUNCH ICON",texts(r),flush=True)
    if _launcher(r) or any("keeps stopping" in (n.get("text") or "") for n in nodes(r)):
        print("pidof",adb("shell","pidof",pkg).stdout,flush=True)
        log=adb("logcat","-d","-t","4000").stdout.splitlines()
        blocks=[]
        for i,ln in enumerate(log):
            if "FATAL EXCEPTION" in ln or "AndroidRuntime: Process: com.piwigo" in ln:
                blocks.append("\n".join(log[i:i+35]))
        print("LAUNCH FAIL logcat blocks",len(blocks),flush=True)
        print("\n---\n".join(blocks[-2:])[:6000],flush=True)
        if not blocks:
            tail=[ln for ln in log if "piwigo" in ln.lower()][-40:]
            print("LAUNCH FAIL tail","\n".join(tail),flush=True)
        raise RuntimeError("launch gate: piwigo beta never foregrounded; see LAUNCH FAIL logcat")
    r = dump(tag + "-post-launch")
    if any("keeps stopping" in (n.get("text") or "") for n in nodes(r)):
        log = adb("logcat", "-d", "-t", "4000").stdout.splitlines()
        blocks=[]
        for i,ln in enumerate(log):
            if "FATAL EXCEPTION" in ln or "AndroidRuntime: Process: com.piwigo" in ln:
                blocks.append("\n".join(log[i:i+35]))
        print("CRASH logcat blocks", len(blocks), flush=True)
        print("\n---\n".join(blocks[-2:])[:6000], flush=True)
        if not blocks:
            tail=[ln for ln in log if "piwigo" in ln.lower()][-40:]
            print("CRASH logcat tail", "\n".join(tail), flush=True)
        raise RuntimeError("piwigo-139 buggy APK crashes on launch (keeps stopping); see CRASH logcat")
    piwigo_setup(tag)
    time.sleep(5); r=dump(tag + "-ready"); print("READY",texts(r),flush=True)
    if any((n.get("content-desc") or "")=="Login" for n in nodes(r)) and any("EditText" in n.get("class","") for n in nodes(r)):
        raise RuntimeError("login gate: still on login screen "+str(texts(r)))
    do_task(tag, second=second); time.sleep(4)
    after = get(); print(tag, "after", str(after)[:900], flush=True)
    return {"tag": tag, "before": before, "after": after}
if __name__ == "__main__":
    run_main(arm)
