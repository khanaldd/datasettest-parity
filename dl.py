import sys,urllib.request
sys.path.insert(0,"/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request
class R(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,req,fp,code,msg,headers,newurl):
        return urllib.request.Request(newurl,method="GET")
path,out=sys.argv[1],sys.argv[2]
req=urllib.request.Request("https://api.github.com"+path,headers={"Accept":"application/vnd.github+json"})
add_surrogate_to_request(req,"custom.github-parity",allowed_hosts=["api.github.com"])
with urllib.request.build_opener(R()).open(req,timeout=120) as r:
    data=r.read(); open(out,"wb").write(data); print(r.status,len(data))
