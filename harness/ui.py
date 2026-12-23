import subprocess, time, re, shlex, xml.etree.ElementTree as ET, os
EVID=os.environ.get("EVIDENCE_DIR","evidence"); os.makedirs(EVID,exist_ok=True)
def sh(*a,check=False):
    r=subprocess.run(a,capture_output=True,text=True)
    if check and r.returncode: raise RuntimeError(f"{a} -> {r.returncode} {r.stdout} {r.stderr}")
    return r
def adb(*a): return sh("adb",*a)
def dump(name="ui"):
    adb("shell","uiautomator","dump","/sdcard/w.xml"); time.sleep(0.5)
    xml=adb("shell","cat","/sdcard/w.xml").stdout
    open(f"{EVID}/{name}.xml","w").write(xml)
    with open(f"{EVID}/{name}.png","wb") as f: f.write(subprocess.run(["adb","exec-out","screencap","-p"],capture_output=True).stdout)
    try: return ET.fromstring(xml)
    except Exception: return ET.fromstring("<hierarchy/>")
def nodes(root): return list(root.iter("node"))
def find(root,substr=None,rid=None,desc=None,cls=None):
    out=[]
    for n in nodes(root):
        if substr and substr.lower() not in (n.get("text","")+" "+n.get("content-desc","")).lower(): continue
        if rid and rid.lower() not in n.get("resource-id","").lower(): continue
        if desc and desc.lower() not in n.get("content-desc","").lower(): continue
        if cls and cls not in n.get("class",""): continue
        out.append(n)
    return out
def center(n):
    m=re.match(r"\[(\d+),(\d+)\]\[(\d+),(\d+)\]",n.get("bounds",""))
    x1,y1,x2,y2=map(int,m.groups()); return (x1+x2)//2,(y1+y2)//2
def tap_node(n): x,y=center(n); adb("shell","input","tap",str(x),str(y)); time.sleep(1.2); return x,y
def tap_text(substr,name="tap",timeout=20):
    t=time.time()
    while time.time()-t<timeout:
        r=dump(name); f=find(r,substr=substr)
        # prefer exact text
        exact=[n for n in f if n.get("text","").strip().lower()==substr.lower()]
        if exact or f: return tap_node((exact or f)[0])
        time.sleep(1)
    raise RuntimeError(f"text not found: {substr}")
def tap_desc(substr,name="tapd",timeout=15):
    t=time.time()
    while time.time()-t<timeout:
        r=dump(name); f=find(r,desc=substr)
        if f: return tap_node(f[0])
        time.sleep(1)
    raise RuntimeError(f"desc not found: {substr}")
def texts(root): return [(n.get("text"),n.get("content-desc"),n.get("resource-id"),n.get("class"),n.get("bounds")) for n in nodes(root) if n.get("text") or n.get("content-desc")]
def clear_field():
    """Clear the focused field completely (round5 splice fix).

    Old code sent KEYCODE_CTRL_A (not a real keycode: no select-all
    happened) then only 12-16 KEYCODE_DEL, so typing the username
    into the still-focused server-URL field spliced it into the URL
    (immich-26280 51284043751: 'http://parity@example.invalid04';
    talk-2280/4248: 'http://10parity', then the password spliced in
    turn). Real select-all is keycombination CTRL_LEFT(113)+A(29);
    belt-and-braces: MOVE_END + 120 DEL + MOVE_HOME + 40 FWD_DEL in
    ONE device-shell call, so cursor position cannot matter."""
    adb("shell","input","keycombination","113","29"); time.sleep(0.3)
    dels="; ".join(["input keyevent 67"]*120)
    fwds="; ".join(["input keyevent 112"]*40)
    adb("shell",f"input keyevent 67; input keyevent 123; {dels}; "
                 f"input keyevent 122; {fwds}")
    time.sleep(0.5)
def type_value(value):
    """adb input text with device-shell quoting + %s space escape."""
    v=str(value).replace("%","%%").replace(" ","%s")
    adb("shell",f"input text {shlex.quote(v)}"); time.sleep(0.8)
def set_field_by_label(label,value,name):
    """Find EditText near label text (same row-ish / following in doc order), tap, select-all, type."""
    r=dump(name); ns=nodes(r)
    print("UI",name,texts(r),flush=True)
    edits=[n for n in ns if "EditText" in n.get("class","")]
    # label node
    lab=[n for n in ns if label.lower() in (n.get("text","")+" "+n.get("content-desc","")).lower()]
    target=None
    if lab:
        lx,ly=center(lab[0])
        # nearest edit by vertical distance, prefer below/right
        target=min(edits,key=lambda e: abs(center(e)[1]-ly)+ (0 if center(e)[1]>=ly-10 else 500)) if edits else None
    if target is None and edits: target=edits[0]
    if target is None: raise RuntimeError(f"no EditText for {label}")
    tap_node(target); time.sleep(0.8)
    clear_field(); type_value(value)
    dump(name+"-after")
def back(): adb("shell","input","keyevent","KEYCODE_BACK"); time.sleep(1.2)
def hide_kb(): adb("shell","input","keyevent","KEYCODE_BACK"); time.sleep(0.8)
def tap_rid(rid,name="taprid",timeout=20):
    t=time.time()
    while time.time()-t<timeout:
        r=dump(name); f=find(r,rid=rid)
        if f: return tap_node(f[0])
        time.sleep(1)
    raise RuntimeError(f"rid not found: {rid}")
def set_field_by_rid(rid,value,name):
    r=dump(name); f=find(r,rid=rid)
    if not f: raise RuntimeError(f"field rid not found {rid} ui={texts(r)}")
    tap_node(f[0]); time.sleep(0.8)
    clear_field(); type_value(value); dump(name+"-after")
