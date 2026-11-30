"""Read-only live release verification against approved image hashes."""
import concurrent.futures as cf
from pathlib import Path
import hashlib,json,time,urllib.request,urllib.parse,re
from html.parser import HTMLParser

root=Path(__file__).resolve().parents[1]
entries=json.loads((root/"docs/image-register-data.json").read_text())
pages={}
for e in entries:
    for u in e["uses"]:
        pages.setdefault(u["page"],set()).add(e["local"])
hosts={"GitHub Pages":"https://amateurfool.github.io/the-infinite-detour/","Cloudflare Pages":"https://the-infinite-detour.pages.dev/"}
class Page(HTMLParser):
    def __init__(self,base):
        super().__init__();self.base=base;self.images=set();self.links=set()
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=="img" and a.get("src"):self.images.add(urllib.parse.urljoin(self.base,a["src"]))
        if tag=="a" and a.get("href"):self.links.add(urllib.parse.urljoin(self.base,a["href"]))
def get(url):
    req=urllib.request.Request(url,headers={"User-Agent":"InfiniteDetourReleaseVerification/1.2","Cache-Control":"no-cache"})
    with urllib.request.urlopen(req,timeout=12) as r:return r.status,r.headers.get_content_type(),r.read(),r.url
def check(host,base,kind,path,expected):
    url=urllib.parse.urljoin(base,urllib.parse.quote(path,safe="/"))
    row={"host":host,"kind":kind,"path":path}
    try:
        status,ctype,data,final=get(url)
        if status!=200:raise ValueError("HTTP "+str(status))
        if kind=="image":
            if not ctype.startswith("image/"):raise ValueError("Unexpected content type "+ctype)
            if hashlib.sha256(data).hexdigest()!=expected:raise ValueError("Asset checksum differs")
        else:
            p=Page(final);p.feed(data.decode("utf-8",errors="replace"))
            if kind=="page":
                missing=[x for x in expected if urllib.parse.urljoin(base,x) not in p.images]
                if missing:raise ValueError("Missing migrated image references: "+", ".join(missing))
                if urllib.parse.urljoin(base,"assets/images/licensed/credits.html") not in p.links:raise ValueError("Missing credits link")
            elif kind=="credits":
                missing=[x for x in expected if urllib.parse.urljoin(base,x) not in p.links]
                if missing:raise ValueError("Missing credited asset links: "+str(len(missing)))
            elif kind=="faith" and b"Faith" not in data:raise ValueError("Unexpected page content")
        row.update(ok=True,status=status)
    except Exception as ex:row.update(ok=False,error=str(ex)[:300])
    return row
tasks=[]
for host,base in hosts.items():
    for e in entries:tasks.append((host,base,"image",e["local"],e["sha256"]))
    for p,expected in pages.items():tasks.append((host,base,"page",p,expected))
    tasks.append((host,base,"credits","assets/images/licensed/credits.html",[e["local"] for e in entries]))
    tasks.append((host,base,"faith","faith/",None))
results=[]
with cf.ThreadPoolExecutor(max_workers=8) as pool:
    results=list(pool.map(lambda t:check(*t),tasks))
    for attempt in range(3):
        bad=[i for i,r in enumerate(results) if not r["ok"]]
        if not bad:break
        time.sleep(12)
        for i,r in zip(bad,pool.map(lambda i:check(*tasks[i]),bad)):results[i]=r
summary={}
for host in hosts:
    summary[host]={}
    for kind in ("image","page","credits","faith"):
        rs=[r for r in results if r["host"]==host and r["kind"]==kind]
        summary[host][kind]={"passed":sum(r["ok"] for r in rs),"total":len(rs)}
report={"summary":summary,"failures":[r for r in results if not r["ok"]]}
(root/"live-verification.json").write_text(json.dumps(report,indent=2))
print(json.dumps(report,indent=2),flush=True)
if report["failures"]:raise SystemExit(1)
