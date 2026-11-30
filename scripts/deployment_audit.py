"""Read-only checks of published hosts and local preview fonts/contrast."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import json

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"qa-output";OUT.mkdir(exist_ok=True)
HOSTS=["https://the-infinite-detour.pages.dev/","https://amateurfool.github.io/the-infinite-detour/"]
LOCAL="http://127.0.0.1:8000/the-infinite-detour/"
PATHS=["","create/","explore/","technology/","learning/","adhd/","faith/","journal/","about/","create/wildernet/story/wildernet-story.html","explore/music/artists/iron-maiden/"]
result={"published":[],"preview_fonts":[],"preview_contrast":[]}
with sync_playwright() as p:
    browser=p.chromium.launch()
    page=browser.new_page(viewport={"width":1440,"height":900})
    for host in HOSTS:
        for path in PATHS:
            row={"url":host+path}
            try:
                response=page.goto(host+path,wait_until="domcontentloaded",timeout=12000)
                row.update(status=response.status if response else None,final_url=page.url,title=page.title())
                row["shared_css"]=page.evaluate("Array.from(document.styleSheets).some(s=>s.href && s.href.includes('/assets/site.css'))")
                row["shared_background"]=page.evaluate("getComputedStyle(document.documentElement).getPropertyValue('--bg').trim()")
            except Exception as exc:row["error"]=str(exc)[:250]
            result["published"].append(row)
    for theme in ("dark","light"):
        for path in PATHS[:9]:
            row={"path":path or "home","theme":theme}
            try:
                page.goto(LOCAL+path,wait_until="domcontentloaded",timeout=12000)
                page.evaluate("(t)=>{document.documentElement.dataset.theme=t;localStorage.setItem('tid-theme',t)}",theme)
                page.evaluate("Promise.race([document.fonts.ready,new Promise(r=>setTimeout(r,3000))])")
                row["declared"]=page.evaluate("""() => {const s=getComputedStyle(document.documentElement);return Object.fromEntries(['--font-body','--font-editorial','--font-meta'].map(k=>[k,s.getPropertyValue(k).trim()]))}""")
                row["faces"]=page.evaluate("""() => [...document.fonts].filter(f=>f.status==='loaded').map(f=>f.family).filter((f,i,a)=>a.indexOf(f)===i)""")
                row["body_font"]=page.locator("body").evaluate("e=>getComputedStyle(e).fontFamily")
                result["preview_fonts"].append(row)
                pairs=page.evaluate("""() => {
                    const s=getComputedStyle(document.documentElement);
                    function luminance(hex){if(!/^#[0-9a-f]{6}$/i.test(hex))return null;const a=hex.slice(1).match(/../g).map(x=>parseInt(x,16)/255).map(v=>v<=.04045?v/12.92:((v+.055)/1.055)**2.4);return a[0]*.2126+a[1]*.7152+a[2]*.0722}
                    const out=[];
                    for(const fg of ['--text','--muted','--faint','--accent','--accent-2'])for(const bg of ['--bg','--bg-soft','--panel']){
                        const a=luminance(s.getPropertyValue(fg).trim()),b=luminance(s.getPropertyValue(bg).trim());
                        if(a!==null&&b!==null){const ratio=(Math.max(a,b)+.05)/(Math.min(a,b)+.05);out.push({foreground:fg,background:bg,ratio:Math.round(ratio*100)/100,normal_text_aa:ratio>=4.5})}
                    }return out
                }""")
                if path=="":result["preview_contrast"].append({"theme":theme,"pairs":pairs})
            except Exception as exc:row["error"]=str(exc)[:250];result["preview_fonts"].append(row)
    browser.close()
(OUT/"deployment-audit.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
print(json.dumps(result,indent=2))
