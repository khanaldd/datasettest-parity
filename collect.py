import json,os,subprocess,sys
GH=["python3",os.path.expanduser("~/workspace/custom-connectors/custom.github-parity/bin/gh.py")]
def call(p):
    r=subprocess.run(GH+["GET",p],capture_output=True,text=True); return json.loads(r.stdout)["body"]
for run in sys.argv[1:]:
    arts=call(f"/repos/khanaldd/datasettest-parity/actions/runs/{run}/artifacts")["artifacts"]
    name=arts[0]["name"] if arts else run
    job=call(f"/repos/khanaldd/datasettest-parity/actions/runs/{run}/jobs")["jobs"][0]
    steps=[(s["name"],s.get("conclusion")) for s in job["steps"] if s.get("conclusion") not in ("success","skipped",None)]
    out=f"results/{name}"; os.makedirs(out,exist_ok=True)
    subprocess.run(["python3","dl.py",f"/repos/khanaldd/datasettest-parity/actions/jobs/{job['id']}/logs",f"{out}/log.txt"],capture_output=True)
    log=open(f"{out}/log.txt",errors="ignore").read()
    import re
    keys=[l[28:][:220] for l in log.splitlines() if re.search(r"explore-buggy|before \{|after \{|RuntimeError|Traceback|Error:|not found|connection|CONNECTION|UI \[|MAIN|SETUP",l)]
    print("\n===",name,steps)
    for k in keys[-8:]: print(k)
