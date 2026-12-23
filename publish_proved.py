#!/usr/bin/env python3
"""Publish a completed case into proved_dataset/<case>/ (PROVEN/ROUTE-DEPENDENT)
or not_proven/<case>/ (NOT PROVEN, clearly separate). Usage:
publish_proved.py <case> <verdict.json> <run_url> [evidence_dir]
Secret-scans before writing; refuses on hits."""
import json, os, re, shutil, sys, datetime
case, verdict_path, run_url = sys.argv[1], sys.argv[2], sys.argv[3]
evidence_dir = sys.argv[4] if len(sys.argv) > 4 else None
root = os.path.dirname(os.path.abspath(__file__))
verdict = json.load(open(verdict_path))
status = verdict["status"]
base = "proved_dataset" if status in ("PROVEN", "ROUTE-DEPENDENT") else "not_proven"
dest = os.path.join(root, base, case)
os.makedirs(dest, exist_ok=True)
src = os.path.join(root, "cases", case)
for name in os.listdir(src):
    s = os.path.join(src, name)
    if os.path.isdir(s):
        shutil.copytree(s, os.path.join(dest, name), dirs_exist_ok=True)
    else:
        shutil.copy2(s, os.path.join(dest, name))
# validation.md with table
rows = []
for r in verdict["runs"]:
    rows.append(f"| {r['tag']} | {json.dumps(r['before'])} | {json.dumps(r['after'])} |")
val = f"""# Validation — {status}

- Case: {case}
- Run: {run_url}
- Date (UTC): {datetime.datetime.now(datetime.timezone.utc).isoformat()}
- Counts: {json.dumps(verdict.get('counts', {}))}

| run | before (API) | after (API) |
|---|---|---|
""" + "\n".join(rows) + "\n\nEvidence: verdict.json in this folder; full screenshots/UI dumps in the workflow artifact linked from the run.\n"
open(os.path.join(dest, "validation.md"), "w").write(val)
shutil.copy2(verdict_path, os.path.join(dest, "verdict.json"))
if evidence_dir and os.path.isdir(evidence_dir):
    ed = os.path.join(dest, "evidence"); os.makedirs(ed, exist_ok=True)
    for name in os.listdir(evidence_dir):
        if name.endswith((".json", ".txt")) and os.path.getsize(os.path.join(evidence_dir, name)) < 200000:
            shutil.copy2(os.path.join(evidence_dir, name), os.path.join(ed, name))
    shots=os.path.join(ed,"screenshots"); os.makedirs(shots,exist_ok=True)
    for name in sorted(os.listdir(evidence_dir)):
        if name.endswith(".png") and ("before-save" in name or "after-save" in name or name.startswith("web-")):
            shutil.copy2(os.path.join(evidence_dir,name),os.path.join(shots,name))
# INDEX
idx_path = os.path.join(root, base, "INDEX.md")
entries = {}
if os.path.exists(idx_path):
    for line in open(idx_path):
        m = re.match(r"\| (\S+) \| (\S+) \|", line)
        if m: entries[m.group(1)] = line.rstrip("\n")
entries[case] = f"| {case} | {status} | {verdict.get('counts',{}).get('buggy_wrong','?')} | {verdict.get('counts',{}).get('fixed_right','?')} | {verdict.get('counts',{}).get('website_right','?')} | {run_url} |"
title = "# Proved dataset\n\nOnly PROVEN / ROUTE-DEPENDENT cases. NOT PROVEN cases live in ../not_proven/ and are not counted here.\n" if base == "proved_dataset" else "# Not proven\n\nCompleted proof attempts that did NOT prove. Not counted as proved.\n"
with open(idx_path, "w") as f:
    f.write(title + "\n| case | status | buggy wrong | fixed right | website right | run |\n|---|---|---|---|---|---|\n")
    for k in sorted(entries): f.write(entries[k] + "\n")
# secret scan
pat = re.compile(r"ghp_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|AKIA[0-9A-Z]{16}|BEGIN [A-Z ]*PRIVATE KEY|Bearer [A-Za-z0-9._-]{20,}")
hits = []
for dp, dn, fn in os.walk(os.path.join(root, base)):
    for name in fn:
        p = os.path.join(dp, name)
        try: t = open(p, errors="ignore").read()
        except Exception: continue
        if pat.search(t): hits.append(p)
print("published", base, case, status, "secret_hits", hits)
if hits: sys.exit(2)
