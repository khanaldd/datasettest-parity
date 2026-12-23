import json,sys
case,mode=sys.argv[1],sys.argv[2]
cfg=json.load(open(f"cases/{case}/case.json")); wrong,right=cfg["wrong"],cfg["right"]
ev="evidence"; verdict={"case":case,"mode":mode,"status":"NOT_PROVEN","runs":[]}
for f in ["app-results.json","website-result.json"]:
    try:
        d=json.load(open(f"{ev}/{f}")); verdict["runs"]+=d if isinstance(d,list) else [d]
    except Exception as e: verdict[f+"_error"]=str(e)
buggy=[r for r in verdict["runs"] if r["tag"].startswith("buggy-")]
fixed=[r for r in verdict["runs"] if r["tag"].startswith("fixed-")]
web=[r for r in verdict["runs"] if r["tag"]=="website"]
second=[r for r in verdict["runs"] if r["tag"]=="second-route"]
def eq(a,b): return a==b
verdict["counts"]={"buggy_wrong":f"{sum(eq(r['after'],wrong) for r in buggy)}/{len(buggy)}","fixed_right":f"{sum(eq(r['after'],right) for r in fixed)}/{len(fixed)}","website_right":bool(web and eq(web[0]["after"],right)),"second_route_after":second[0]["after"] if second else None}
if len(buggy)==3 and all(eq(r["after"],wrong) for r in buggy) and len(fixed)==3 and all(eq(r["after"],right) for r in fixed) and web and eq(web[0]["after"],right):
    verdict["status"]="PROVEN" if second and second[0]["after"]!=right else "ROUTE-DEPENDENT"
json.dump(verdict,open(f"{ev}/verdict.json","w"),indent=2); print(json.dumps(verdict,indent=2))
