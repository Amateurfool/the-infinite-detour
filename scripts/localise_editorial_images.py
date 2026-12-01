"""Prepare licensed image copies on the review branch only."""
from pathlib import Path
from urllib.parse import urlsplit, unquote
from html import escape, unescape
from html.parser import HTMLParser
from collections import defaultdict
from io import BytesIO
import hashlib,json,os,re,time
import requests
from PIL import Image,ImageOps

ROOT=Path(__file__).resolve().parents[1];os.chdir(ROOT)
OUT=ROOT/"qa-output";OUT.mkdir(exist_ok=True)
ASSETS=ROOT/"assets/images/licensed";ASSETS.mkdir(parents=True,exist_ok=True)
S=requests.Session()
S.headers["User-Agent"]="InfiniteDetourEditorialImages/1.0 (https://github.com/Amateurfool/the-infinite-detour; image attribution)"
API="https://commons.wikimedia.org/w/api.php"
IMG=re.compile(r'<img\b[^>]*>',re.I)
SRC=re.compile(r'\bsrc=(["\'])(.*?)\1',re.I)
ALT=re.compile(r'\balt=(["\'])(.*?)\1',re.I)
FIG=re.compile(r'<figure\b[^>]*>[\s\S]*?</figure>',re.I)
CAP=re.compile(r'(<figcaption\b[^>]*>)([\s\S]*?)(</figcaption>)',re.I)
class Plain(HTMLParser):
    def __init__(self):super().__init__();self.parts=[]
    def handle_data(self,d):self.parts.append(d)
def plain(v):
    p=Plain();p.feed(str(v));return " ".join(" ".join(p.parts).split())
def request(url,**kw):
    for i in range(2):
        try:
            r=S.get(url,timeout=(10,30),**kw);r.raise_for_status();return r
        except requests.RequestException:
            if i:raise
            time.sleep(2)

def candidate(page,url):
    u=urlsplit(url)
    name=unquote(u.path.split("/wiki/Special:FilePath/",1)[1]).replace("_"," ") if u.hostname=="commons.wikimedia.org" and "/wiki/Special:FilePath/" in u.path else ""
    if u.hostname in ("upload.wikimedia.org","thumb.wikimedia.org"):
        parts=u.path.split("/")
        if "/wikipedia/commons/" in u.path:
            name=unquote(parts[-2] if "/thumb/" in u.path else parts[-1]).replace("_"," ")
    # Artist photo refresh: only explicitly reviewed artist files on music pages.
    if page == "explore/music/index.html" or page.startswith("explore/music/artists/"):
        if name in ["QueenPerforming1977.jpg","Magnum Holmfirth 2018.jpg","Bruceandsteve.jpg","Metallica Damaged Justice Tour.jpg","PinkFloyd1973.jpg","Status Quo1978.jpg","Dire straits 22101985 23 800.jpg","Def Leppard 2018.jpg","Bon Jovi live.jpg","Def Leppard Sweden Rock 2008.jpg","Bon Jovi, Cardiff City Stadium 2013 - panoramio.jpg","Metallica Live at The O2, London, England, 22 October 2017.jpg"]:return name,None
    return None,None
    if page.startswith("technology/hardware/computers/"):
        if name=="Atari-520ST.jpg":return "Atari 520 ST (54863064505).jpg","Atari 520 ST computer"
        if name=="IBM PC 5150.jpg":return "IBM PC 5150 (1).jpg","IBM PC 5150 computer"
        if name=="Sinclair ZX80 (RetroMadrid 2018).jpg":return "Sinclair ZX80 (1980) - Computer History Museum.jpg","Sinclair ZX80 computer at the Computer History Museum"
        if name:return name,None
    if page=="technology/hardware/index.html" and name:return name,None
    if page in ("explore/articles/bass-line/index.html","explore/articles/bass-tone/index.html","explore/music/index.html") and name:return name,None
    if page=="explore/places/index.html" and name=="Aspendos.jpg":return name,None
    if page in ("explore/articles/random-places/index.html","explore/places/index.html"):
        if "portmeirion-gettyimages" in url:return "Portmeirion central piazza.jpg","Central piazza and colourful buildings at Portmeirion"
        if "iStock-2148126312" in url:return "Eastgate clock, Chester, Cheshire, England.jpg","Eastgate Clock in Chester"
        if "Smeatons-Tower-Plymouth" in url:return "Smeaton's Tower Plymouth Hoe - geograph.org.uk - 2937004.jpg","Smeaton's Tower on Plymouth Hoe"
    if page=="technology/hardware/games-that-shaped-computing/index.html" and name in ("In-game-view-doom.png","ManicMinerLoadingScreen.gif"):return name,None
    if page=="explore/articles/why-history/index.html":
        if "kentattractions.co.uk" in url:return "Dover Castle, the keep.jpg","The stone keep of Dover Castle"
        if "worldinprint.com/p/191/aerial-view-dramatic-ruins-tintagel-castle" in url:return "Tintagel in north Cornwall - aerial image (29868958812).jpg","Aerial view of Tintagel castle and monastery ruins on the Cornish coast"
        if name=="Aspendos.jpg":return name,None
    if page in ("learning/log/index.html","learning/notebook/index.html") and "images.unsplash.com/photo-1455390582262-044cdead" in url:return "Desk with notebook pens and glasses.jpg","Open notebook, pens and glasses on a desk"
    # Only generic editorial images, never replace a specific musician or venue
    # with an unrelated subject. The Hastings historical photograph is labelled.
    if page in ("explore/articles/crazy-golf/index.html","explore/places/index.html") and "hastingsadventuregolf.com/images/images2021/crazygolf" in url:
        return "Crazy Golf, sea front, Hastings - geograph.org.uk - 1051057.jpg","Archival photograph of crazy golf on Hastings seafront"
    if page.startswith(("learning/","explore/")) and u.hostname=="images.unsplash.com":
        stock={
            "photo-1507842217343-583bb7270b66":("Library books (3553821419).jpg","Bookshelves in a library"),
            "photo-1511379938547-c1f69419868d":("Small Bedroom Studio (31906778417).jpg","Music studio with keyboard, mixing console and computer"),
            "photo-1498050108023-c5249f4df085":("Laptop Programmcode.jpg","Laptop displaying programming code"),
            "photo-1518770660439-4636190af475":("Macro circuit board.JPG","Close-up of a circuit board with electronic components"),
            "photo-1516321318423-f06f85e504b3":("Computer workstation while out of use.jpg","Computer workstation")
        }
        for photo,alternative in stock.items():
            if photo in u.path:return alternative
    return None,None

def metadata(names):
    result={}
    for i in range(0,len(names),20):
        batch=names[i:i+20]
        try:
            q=request(API,params={"action":"query","format":"json","formatversion":2,"redirects":1,"titles":"|".join("File:"+n for n in batch),"prop":"imageinfo","iiprop":"url|size|mime|sha1|extmetadata","iiurlwidth":1920}).json().get("query",{})
            aliases={x["from"]:x["to"] for k in ("normalized","redirects") for x in q.get(k,[])}
            pages={p["title"]:p for p in q.get("pages",[])}
            for n in batch:
                title="File:"+n
                for _ in range(4):
                    if title not in aliases:break
                    title=aliases[title]
                info=pages.get(title,{}).get("imageinfo")
                result[n]=info[0] if info else {"error":"No Commons metadata"}
        except Exception as ex:
            for n in batch:result[n]={"error":str(ex)[:180]}
        time.sleep(1)
    return result

def acquire(name,info,uses):
    if info.get("error"):raise ValueError(info["error"])
    m=info.get("extmetadata",{})
    v=lambda k:plain(m.get(k,{}).get("value",""))
    lic=v("LicenseShortName");lu=v("LicenseUrl");author=v("Attribution") or v("Artist")
    if not author or author.lower() in ("unknown","unknown author","not provided"):raise ValueError("Creator missing")
    if v("Restrictions") and v("Restrictions").lower() not in ("none","no"):raise ValueError("Additional restrictions: "+v("Restrictions"))
    if re.fullmatch(r"CC BY(?:-SA)? (?:1\.0|2\.0|2\.5|3\.0|4\.0)(?: fr)?",lic,re.I):
        if not re.match(r"^https?://creativecommons\.org/licenses/by(?:-sa)?/",lu):raise ValueError("Licence link not confirmed")
    elif lic.lower() in ("cc0","cc0 1.0","public domain","public domain mark"):
        if lic.lower()=="public domain" and name not in ("ManicMinerLoadingScreen.gif","Status Quo1978.jpg") and "public domain" not in v("UsageTerms").lower():raise ValueError("Public-domain basis requires review")
        lu=lu or ("https://creativecommons.org/publicdomain/zero/1.0/" if lic.lower().startswith("cc0") else "https://creativecommons.org/publicdomain/mark/1.0/")
    else:raise ValueError("Licence requires manual review: "+(lic or "unspecified"))
    if urlsplit(lu).hostname!="creativecommons.org":raise ValueError("Licence host not recognised")
    source=info.get("descriptionurl","")
    if urlsplit(source).hostname!="commons.wikimedia.org":raise ValueError("Source host not recognised")
    animated=name.lower().endswith(".gif")
    width=1920 if any(x["page"].startswith(("explore/","learning/")) for x in uses) else 1200
    urls=[info.get("url")] if animated else [info.get("thumburl"),info.get("url") if info.get("size",0)<=25_000_000 else None]
    last="No allowed download URL"
    for url in dict.fromkeys(x for x in urls if x):
        if urlsplit(url).hostname not in ("upload.wikimedia.org","thumb.wikimedia.org"):continue
        try:
            with request(url,stream=True) as r:
                if urlsplit(r.url).hostname not in ("upload.wikimedia.org","thumb.wikimedia.org"):raise ValueError("Unexpected redirect")
                if not r.headers.get("Content-Type","").lower().startswith("image/"):raise ValueError("Not an image response")
                raw=BytesIO()
                for chunk in r.iter_content(65536):
                    raw.write(chunk)
                    if raw.tell()>25_000_000:raise ValueError("Image too large")
            raw.seek(0)
            with Image.open(raw) as im:im.verify()
            raw.seek(0)
            with Image.open(raw) as im:
                if min(im.size)<100:raise ValueError("Image too small")
                slug=re.sub(r"[^a-z0-9]+","-",name.rsplit(".",1)[0].lower()).strip("-")[:65]+"-"+hashlib.sha256(name.encode()).hexdigest()[:8]
                if animated:
                    if im.format!="GIF":raise ValueError("Expected original GIF")
                    dest=ASSETS/(slug+".gif");dest.write_bytes(raw.getvalue());w,h=im.size;mod="Original animated GIF preserved"
                else:
                    im=ImageOps.exif_transpose(im)
                    im.thumbnail((width,width*2),Image.Resampling.LANCZOS)
                    im=im.convert("RGBA" if "A" in im.getbands() else "RGB")
                    dest=ASSETS/(slug+".webp");im.save(dest,"WEBP",quality=86,method=5);w,h=im.size;mod="Resized if needed and converted to WebP; no crop"
            with Image.open(dest) as test:test.verify()
            return {"file":name,"creator":author,"source":source,"licence":lic,"licence_url":lu,"local":dest.relative_to(ROOT).as_posix(),"width":w,"height":h,"bytes":dest.stat().st_size,"sha256":hashlib.sha256(dest.read_bytes()).hexdigest(),"modifications":mod,"uses":uses}
        except Exception as ex:last=str(ex)[:180]
    raise ValueError(last)

# Preserve all existing verified entries and discover their actual page references.
seed_path=ROOT/"docs/image-register-data.json"
previous=json.loads(seed_path.read_text(encoding="utf-8")) if seed_path.exists() else []
by_local={e["local"]:e for e in previous}
for e in previous:
    e["uses"]=[]
    if hashlib.sha256((ROOT/e["local"]).read_bytes()).hexdigest()!=e["sha256"]:raise ValueError("Existing image checksum changed: "+e["local"])
pages={};candidates=defaultdict(list);deferred=[]
for section in ("technology","explore","learning"):
    for path in sorted((ROOT/section).rglob("*.html")):
        page=path.relative_to(ROOT).as_posix()
        if "template.html" in page:continue
        s=path.read_text(encoding="utf-8");pages[page]=s
        for im in IMG.finditer(s):
            sm=SRC.search(im.group())
            if not sm:continue
            url=unescape(sm.group(2))
            if not url.startswith(("https://","http://")):
                local=os.path.normpath(os.path.join(os.path.dirname(page),url)).replace(os.sep,"/")
                if local in by_local:by_local[local]["uses"].append({"page":page,"original":url,"replacement_alt":None})
                continue
            name,alt=candidate(page,url)
            record={"page":page,"original":url,"replacement_alt":alt}
            if name:candidates[name].append(record)
            else:deferred.append(dict(record,reason="Rights or source-specific review pending"))
print("Candidates",len(candidates),"other external references",len(deferred),flush=True)
existing={e["file"]:e for e in previous}
infos=metadata([n for n in candidates if n not in existing]);entries=list(previous)
for name,uses in candidates.items():
    try:
        if name in existing:
            entry=existing[name];entry["uses"].extend(uses)
        else:
            entry=acquire(name,infos.get(name,{"error":"No metadata"}),uses);entries.append(entry)
        print("ACQUIRED",name,entry["licence"],entry["bytes"],flush=True)
    except Exception as ex:
        print("DEFERRED",name,str(ex)[:200],flush=True)
        deferred.extend(dict(u,reason=str(ex)[:250]) for u in uses)
    time.sleep(.3)

def relative(page,target):
    return os.path.relpath(ROOT/target,(ROOT/page).parent).replace(os.sep,"/")
def attribution(e):
    return '<small class="local-image-attribution">Image: '+escape(e["creator"])+' · <a href="'+escape(e["source"],quote=True)+'">original source</a> · <a href="'+escape(e["licence_url"],quote=True)+'">'+escape(e["licence"])+'</a> · '+escape(e["modifications"])+'</small>'
by_page=defaultdict(dict)
for e in entries:
    for u in e["uses"]:
        if u["original"].startswith(("https://","http://")):by_page[u["page"]][u["original"]]=(e,u)
changed=[]
for page,mapping in by_page.items():
    old=pages[page]
    def change_img(m):
        tag=m.group();sm=SRC.search(tag)
        pair=mapping.get(unescape(sm.group(2))) if sm else None
        if not pair:return tag
        e,u=pair
        tag=SRC.sub(lambda x:'src="'+escape(relative(page,e["local"]),quote=True)+'"',tag,count=1)
        if u["replacement_alt"]:tag=ALT.sub(lambda x:'alt="'+escape(u["replacement_alt"],quote=True)+'"',tag,count=1)
        return tag
    def change_figure(m):
        figure=m.group();found=[]
        for im in IMG.finditer(figure):
            sm=SRC.search(im.group())
            if sm and unescape(sm.group(2)) in mapping:found.append(mapping[unescape(sm.group(2))])
        if not found:return figure
        e,u=found[0]
        def caption(c):
            body=c.group(2)
            if page.startswith("technology/hardware/computers/"):body=re.sub(r'Photograph by[\s\S]*$','',body,flags=re.I)
            elif u["replacement_alt"]:
                body=re.sub(r'<span>\s*IMAGE:[\s\S]*?</span>','',body,flags=re.I)
                if "Hastings seafront" in u["replacement_alt"]:
                    body=re.sub(r'<span>[^<]*</span>', '<span>ARCHIVAL PHOTOGRAPH / HASTINGS SEAFRONT</span>',body,count=1)
            return c.group(1)+body+attribution(e)+c.group(3)
        figure=IMG.sub(change_img,figure)
        return CAP.sub(caption,figure,count=1)
    updated=IMG.sub(change_img,FIG.sub(change_figure,old))
    if updated==old:continue
    link='<p class="image-credit-links"><a href="'+relative(page,"assets/images/licensed/credits.html")+'">Image sources, creators and licences</a></p>'
    if "image-credit-links" not in updated:updated=updated.replace("</main>",link+"</main>",1) if "</main>" in updated else updated.replace("</body>",link+"</body>",1)
    (ROOT/page).write_text(updated,encoding="utf-8");changed.append(page)

md=["# Image register","", "Approved standard: local copies only when reuse rights are confirmed; WebP preferred; preserve aspect ratio and GIF animation; maximum hardware width 1200px, editorial hero width 1920px; original alt text and explicit credit. Existing local artwork is not re-licensed by this register.","","## Acquired images",""]
credits=['<!doctype html><html lang="en" data-theme="dark"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Image credits · The Infinite Detour</title><link rel="stylesheet" href="../../site.css"></head><body><main style="max-width:76ch;margin:auto;padding:32px 20px"><a href="../../../">← The Infinite Detour</a><h1>Image credits</h1><p>Original creators retain their respective rights. Resizing and format conversion are disclosed below.</p>']
for e in sorted(entries,key=lambda e:e["file"]):
    md.extend(["### "+e["file"],"",f"- Local: {e['local']} ({e['width']} × {e['height']}, {e['bytes']} bytes)",f"- Creator: {e['creator']}",f"- Source: {e['source']}",f"- Licence: [{e['licence']}]({e['licence_url']})",f"- Modifications: {e['modifications']}",f"- SHA-256: {e['sha256']}", "- Used on: "+", ".join(sorted(set(u["page"] for u in e["uses"]))),""])
    credits.append('<section style="margin:32px 0"><h2>'+escape(e["file"])+'</h2><p>'+attribution(e)+'</p><p><a href="'+escape(Path(e["local"]).name,quote=True)+'">Local image</a></p></section>')
credits.append('</main><script src="../../site.js" defer></script></body></html>')
(ASSETS/"credits.html").write_text("\n".join(credits),encoding="utf-8")
md.extend(["## Deferred / still external","","Original references retained; no redistribution implied. Proprietary OS screenshots, GPL/Apache notices, third-party commercial photography and uncertain sources need individual review.",""])
for u in sorted(deferred,key=lambda x:(x["page"],x["original"])):md.append(f"- {u['page']} — {u['original']} — {u['reason']}")
(ROOT/"docs/image-register-data.json").write_text(json.dumps(entries,indent=2,ensure_ascii=False),encoding="utf-8")
(ROOT/"docs/IMAGE-REGISTER.md").write_text("\n".join(md)+"\n",encoding="utf-8")
report={"candidates":len(candidates),"acquired":len(entries),"changed_pages":sorted(set(u["page"] for e in entries for u in e["uses"])),"acquired_files":entries,"remaining_external_references":len(deferred),"remaining_external_unique":len(set(x["original"] for x in deferred)),"deferred":deferred}
(OUT/"image-migration.json").write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding="utf-8")
print(json.dumps({k:v for k,v in report.items() if k not in ("acquired_files","deferred")},indent=2),flush=True)
