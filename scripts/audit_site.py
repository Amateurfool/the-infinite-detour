"""Read-only source audit of local HTML, CSS and assets (no external requests)."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote
import posixpath, re, json, sys

ROOT = Path(__file__).resolve().parents[1]
PREFIX = "/the-infinite-detour"
NAV = ["Home","Create","Explore","Technology","Learning","ADHD & Me","Faith","Journal","About"]
FILES = {p.relative_to(ROOT).as_posix() for p in ROOT.rglob("*") if p.is_file() and not any(x in p.relative_to(ROOT).parts for x in (".git","node_modules","qa-output","__pycache__"))}
HTML = sorted(p for p in FILES if p.endswith(".html"))
issues, notes = [], []
def report(collection, path, message):
    collection.append({"path":path,"message":message})
def resolve(path, value):
    value = value.strip()
    if not value or value.startswith(("#","//")): return None
    try: url = urlsplit(value)
    except ValueError: return None
    if url.scheme or url.netloc: return None
    raw = unquote(url.path)
    if not raw: return None
    if raw == PREFIX or raw.startswith(PREFIX + "/"): raw = raw[len(PREFIX):]
    if raw.startswith("/"): target = posixpath.normpath(raw.lstrip("/"))
    else: target = posixpath.normpath(posixpath.join(posixpath.dirname(path),raw))
    if target == ".": target = ""
    if target in FILES: return target
    index = (target.rstrip("/") + "/index.html").lstrip("/")
    if index in FILES: return index
    return False

class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.refs=[];self.images=[];self.ids=[];self.navs=[];self.nav=None;self.link=None;self.h1=0;self.title=False;self.viewport=False;self.redirect=False
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if "id" in a:self.ids.append(a["id"])
        if tag=="h1":self.h1+=1
        if tag=="title":self.title=True
        if tag=="meta" and a.get("name")=="viewport":self.viewport=True
        if tag=="meta" and a.get("http-equiv","").lower()=="refresh":
            self.redirect=True
            m=re.search(r"url\s*=\s*(.+)",a.get("content",""),re.I)
            if m:self.refs.append(m.group(1).strip("'\""))
        if tag=="img":self.images.append(a)
        if tag=="nav" and set(a.get("class","").split()) & {"desktop-nav","mobile-nav"}:self.nav=[];self.navs.append(self.nav)
        if tag=="a" and self.nav is not None:self.link=""
        for key in ("href","src","poster"):
            if a.get(key):self.refs.append(a[key])
    def handle_data(self,data):
        if self.link is not None:self.link+=data
    def handle_endtag(self,tag):
        if tag=="a" and self.link is not None:
            self.nav.append(" ".join(self.link.split()));self.link=None
        if tag=="nav":self.nav=None;self.link=None

counts={"html":len(HTML),"editorial":0,"redirects":0,"standalone_games":0,"other":0}
for path in HTML:
    s=(ROOT/path).read_text(encoding="utf-8",errors="replace")
    p=Page()
    try:p.feed(s)
    except Exception as ex:report(issues,path,f"HTML parser: {ex}");continue
    if p.redirect or "location.replace(root+target)" in s:kind="redirects"
    elif path.startswith("create/games/") and not path.endswith("/index.html"):kind="standalone_games"
    elif p.navs:kind="editorial"
    else:kind="other"
    counts[kind]+=1
    if not s.strip():
        report(notes,path,"Empty file (asset directory placeholder or unimplemented index)")
        continue
    if kind=="editorial":
        if p.h1!=1:report(issues,path,f"Expected one h1, found {p.h1}")
        if not p.title or not p.viewport:report(issues,path,"Missing title or viewport")
        if len(p.navs)!=2 or any(n!=NAV for n in p.navs):report(issues,path,"Static menu order or labels differ")
        if any("alt" not in a for a in p.images):report(issues,path,"Image missing alt attribute")
    for ref in sorted(set(p.refs)):
        if resolve(path,ref) is False:report(issues,path,f"Unresolved local reference: {ref}")
    dup={i for i in p.ids if p.ids.count(i)>1}
    for i in sorted(dup):report(notes,path,f"Repeated id: {i}")
for path in sorted(p for p in FILES if p.endswith(".css")):
    s=(ROOT/path).read_text(encoding="utf-8",errors="replace")
    s=re.sub(r"/\*.*?\*/","",s,flags=re.S)
    for ref in re.findall(r"url\(\s*['\"]?([^)'\"\n]+)['\"]?\s*\)",s):
        if resolve(path,ref) is False:report(issues,path,f"Unresolved stylesheet asset: {ref}")
out={"counts":counts,"issues":issues,"notes":notes}
output=ROOT/"qa-output";output.mkdir(exist_ok=True)
(output/"source-audit.json").write_text(json.dumps(out,indent=2),encoding="utf-8")
print(json.dumps(out,indent=2))
# Report all findings rather than stopping before browser QA. --strict makes this a gate.
if "--strict" in sys.argv and issues:sys.exit(1)
