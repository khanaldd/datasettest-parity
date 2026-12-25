#!/usr/bin/env python3
"""woocommerce-12138 app arm (prove attempt despite REJECT audit).
Journey per report: Orders -> Add New -> select same $16 tax-inclusive
product twice -> Create. Saved total read via WC REST. Explore first:
every screen dumped. Login: site address http://10.0.2.2:12938 +
made-up admin credentials (application-password flow, local env)."""
import os, sys, time
sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa: F401,F403
from woocommerce_common import seed, get, APP_URL, USER, PASS
PKG = "com.woocommerce.android"


def setup_mitm(tag):
    """Fake public-api.wordpress.com connect/site-info locally: release app
    asks Automattic server whether site exists; local IP never exists there.
    System CA + hosts + adb reverse, all inside disposable emulator."""
    import subprocess, ssl, threading, json as _json
    from http.server import BaseHTTPRequestHandler, HTTPServer
    d = "/tmp/woo-mitm"; subprocess.run(["mkdir","-p",d])
    def run(*a): 
        r=subprocess.run(a,capture_output=True,text=True); print("MITM",a[0],r.returncode,(r.stdout+r.stderr)[:300],flush=True); return r
    run("openssl","req","-x509","-newkey","rsa:2048","-keyout",f"{d}/ca.key","-out",f"{d}/ca.crt","-days","2","-nodes","-subj","/CN=Parity Test CA")
    run("openssl","req","-newkey","rsa:2048","-keyout",f"{d}/srv.key","-out",f"{d}/srv.csr","-nodes","-subj","/CN=public-api.wordpress.com")
    open(f"{d}/ext.cnf","w").write("subjectAltName=DNS:public-api.wordpress.com\n")
    run("openssl","x509","-req","-in",f"{d}/srv.csr","-CA",f"{d}/ca.crt","-CAkey",f"{d}/ca.key","-CAcreateserial","-out",f"{d}/srv.crt","-days","2","-extfile",f"{d}/ext.cnf")
    h=run("openssl","x509","-inform","PEM","-subject_hash_old","-in",f"{d}/ca.crt","-noout").stdout.strip()
    print("MITM ca hash",h,flush=True)
    adb("root"); time.sleep(3); adb("wait-for-device")
    print("MITM remount",adb("remount").stdout,adb("remount").stderr,flush=True)
    adb("push",f"{d}/ca.crt",f"/system/etc/security/cacerts/{h}.0")
    adb("shell",f"chmod 644 /system/etc/security/cacerts/{h}.0; ls -l /system/etc/security/cacerts/{h}.0")
    adb("shell","echo '127.0.0.1 public-api.wordpress.com' >> /system/etc/hosts; cat /system/etc/hosts")
    print("MITM reverse",adb("reverse","tcp:443","tcp:18443").stdout,flush=True)
    class H(BaseHTTPRequestHandler):
        def do_GET(self):
            print("MITM REQ",self.path,flush=True)
            body=_json.dumps({"exists":True,"isWordPress":True,"is_wordpress":True,
              "hasJetpack":False,"has_jetpack":False,"isJetpackActive":False,
              "is_jetpack_active":False,"isJetpackConnected":False,
              "is_jetpack_connected":False,"isWordPressDotCom":False,
              "is_wordpress_dot_com":False,
              "urlAfterRedirects":"http://10.0.2.2:12938",
              "url_after_redirects":"http://10.0.2.2:12938"}).encode()
            self.send_response(200); self.send_header("Content-Type","application/json")
            self.send_header("Content-Length",str(len(body))); self.end_headers(); self.wfile.write(body)
        def log_message(self,*a): pass
    srv=HTTPServer(("127.0.0.1",18443),H)
    ctx=ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER); ctx.load_cert_chain(f"{d}/srv.crt",f"{d}/srv.key")
    srv.socket=ctx.wrap_socket(srv.socket,server_side=True)
    threading.Thread(target=srv.serve_forever,daemon=True).start()
    print("MITM server up",flush=True)

def login(tag):
    for step in range(14):
        r = dump(f"{tag}-login{step}"); r = dismiss_dialogs(r, tag)
        print("LOGIN UI", step, texts(r), flush=True)
        ts = " ".join((n.get("text") or "") + " " + (n.get("content-desc") or "") for n in nodes(r)).lower()
        edits = [n for n in nodes(r) if "EditText" in n.get("class", "")]
        if "orders" in ts and ("add" in ts or "create" in ts) and not edits:
            print("login done (orders visible)", flush=True); return
        if edits:
            # first field: site address / username / password by hint text
            labels = [(n.get("text") or "") for n in edits]
            print("edit fields", labels, flush=True)
            filled = False
            for n in edits:
                hint = ((n.get("text") or "") + (n.get("content-desc") or "")).lower()
                if any(k in hint for k in ("site", "store", "url", "address", "example")) and "10.0.2.2" not in hint:
                    tap_node(n); clear_field(); type_value(APP_URL); filled = True
                elif any(k in hint for k in ("user", "email")) and USER not in hint:
                    tap_node(n); clear_field(); type_value(USER); filled = True
                elif "password" in hint and "•" not in hint and len(hint) < 30:
                    tap_node(n); clear_field(); type_value(PASS); filled = True
            hide_kb()
            if try_tap([], ["Continue", "Log in", "Login", "Sign in", "Next", "Connect"], f"{tag}-login-go{step}"):
                time.sleep(5); continue
            if not filled:
                time.sleep(3); continue
        else:
            acted = False
            for lab in ["Log in", "Login", "Enter your store address",
                        "Log in with your store address", "Continue", "Get started",
                        "Sign in", "Use your store address"]:
                if exact_nodes(r, lab):
                    try_tap([], [lab], f"{tag}-entry{step}"); time.sleep(3); acted = True; break
            if not acted:
                time.sleep(3)
    dump(tag + "-login-final")

def do_task(tag, second=False):
    r = dump(tag + "-home"); print("HOME UI", texts(r), flush=True)
    try_tap([], ["Orders"], tag + "-orders"); time.sleep(4)
    r = dump(tag + "-orders"); print("ORDERS UI", texts(r), flush=True)
    # Add new order: FAB / + / Create order
    if not try_tap([], ["Create order", "Add order", "New order"], tag + "-add"):
        adb("shell", "input", "tap", "955", "2225"); time.sleep(3)  # FAB guess
    r = dump(tag + "-neworder"); print("NEW ORDER UI", texts(r), flush=True)
    try_tap([], ["Add products", "Add product", "Products"], tag + "-addproducts")
    time.sleep(4)
    r = dump(tag + "-products"); print("PRODUCTS UI", texts(r), flush=True)
    # select product twice (report step 4)
    for i in (1, 2):
        try_tap([], ["Parity Tax Product"], f"{tag}-pick{i}"); time.sleep(2)
        r = dump(f"{tag}-picked{i}"); print(f"PICKED{i} UI", texts(r), flush=True)
    if second:
        # second route: quantity stepper instead of second selection is the
        # alt route; here second=True means re-open product and set qty via
        # +/- if present, else same locked route (recorded in evidence).
        try_tap([], ["+"], tag + "-qtyplus"); time.sleep(2)
    dump(tag + "-before-save")
    for lab in ["Done", "Add", "Continue"]:
        if try_tap([], [lab], tag + "-done"):
            time.sleep(3); break
    r = dump(tag + "-review"); print("REVIEW UI", texts(r), flush=True)
    dump(tag + "-before-save2")
    for lab in ["Create order", "Create", "Save", "Collect payment"]:
        if try_tap([], [lab], tag + "-create"):
            time.sleep(6); break
    r = dump(tag + "-after-save"); print("AFTER SAVE UI", texts(r), flush=True)

def arm(apk, tag, second=False):
    before = seed(); print(tag, "before", before, flush=True)
    pkg = install_discover(apk, tag, PKG)
    setup_mitm(tag)
    launch(pkg, tag); time.sleep(5)
    login(tag)
    do_task(tag, second=second); time.sleep(4)
    after = get(); print(tag, "after", after, flush=True)
    return {"tag": tag, "before": before, "after": after}

if __name__ == "__main__":
    run_main(arm)
