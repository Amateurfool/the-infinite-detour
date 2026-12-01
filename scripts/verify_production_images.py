"""Check published licensed assets and credits on both production hosts."""
import hashlib,json,urllib.request,concurrent.futures
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
entries=json.loads((ROOT/"docs/image-register-data.json").read_text())
hosts=["https://amateurfool.github.io/the-infinite-detour/","https://the-infinite-detour.pages.dev/"]
targets=[(base,e["local"],e["sha256"],e["local"].rsplit(".",1)[-1]) for base in hosts for e in entries]
targets.extend((base,path,None,"html") for base in hosts for path in ["assets/images/licensed/credits.html","explore/articles/crazy-golf/","technology/hardware/computers/sinclair/","learning/notebook/"])
def probe(target):
    base,path,digest,ext=target
    url=base+path
    try:
        with urllib.request.urlopen(urllib.request.Request(url,headers={"User-Agent":"InfiniteDetour-ProductionVerification/1.0"}),timeout=25) as response:
            content=response.read()
            ct=response.headers.get_content_type()
            good=response.status==200 and (ct.startswith("image/") if digest else ct=="text/html") and (not digest or hashlib.sha256(content).hexdigest()==digest)
            if path.endswith("credits.html"):good=good and b"Image credits" in content
            return {"url":url,"status":response.status,"type":ct,"ok":good}
    except Exception as exc:return {"url":url,"ok":False,"error":str(exc)}
with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool: results=list(pool.map(probe,targets))
summary={base:{"checked":sum(x["url"].startswith(base) for x in results),"passed":sum(x["url"].startswith(base) and x["ok"] for x in results)} for base in hosts}
report={"summary":summary,"failures":[x for x in results if not x["ok"]]}
print(json.dumps(report,indent=2))
out=ROOT/"qa-output";out.mkdir(exist_ok=True)
(out/"production-image-verification.json").write_text(json.dumps({"summary":summary,"results":results},indent=2))
if report["failures"]:raise SystemExit(1)
