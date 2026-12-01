"""Browser smoke test on a local copy; not a substitute for deployment or visual review."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import json, re, sys
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"qa-output";OUT.mkdir(exist_ok=True)
SAMPLE=["","create/","explore/","technology/","learning/","adhd/","faith/","journal/","about/",
"create/writing/","create/games/","create/music/","create/other/","create/workbench/",
"create/wildernet/","create/wildernet/characters/arthur/","create/wildernet/ship-management/",
"create/wildernet/story/wildernet-story.html","create/writing/CHANGE.html",
"explore/film-books/","explore/film-books/science-fiction/","explore/music/",
"explore/music/soundtrack-of-my-life/","explore/music/artists/iron-maiden/",
"technology/hardware/","technology/hardware/computers/sinclair/","technology/operating-systems/",
"learning/computing-studies/","learning/notebook/bass-guitar-sound/","faith/journey/","adhd/the-trouble-with-diagnosis/"]
NAV=["Home","Create","Explore","Technology","Learning","ADHD & Me","Faith","Journal","About"]
widths=[320,390,768,1100,1440]
base="http://127.0.0.1:8000/the-infinite-detour/"
issues=[];external_images=[];checked=0;screen_count=0
def issue(path,theme,width,message):
    issues.append(dict(path=path,theme=theme,width=width,message=message))
with sync_playwright() as p:
    browser=p.chromium.launch()
    context=browser.new_context(viewport={"width":1440,"height":900},reduced_motion="reduce")
    page=context.new_page()
    page.goto(base,wait_until="domcontentloaded")
    # Check every regular site page once at desktop and once at mobile, and key
    # layouts at the additional breakpoints. Avoid auto-running standalone games.
    editorial=[]
    for f in ROOT.rglob("*.html"):
        rel=f.relative_to(ROOT).as_posix()
        if any(part in f.relative_to(ROOT).parts for part in (".git","node_modules","qa-output")):continue
        s=f.read_text(encoding="utf-8",errors="replace")
        if "desktop-nav" in s and "<nav" in s and "site.css" in s and "template.html" not in rel:
            editorial.append(rel[:-10] if rel.endswith("index.html") else rel)
    jobs={(x,w) for x in editorial for w in (390,1440)} | {(x,w) for x in SAMPLE for w in widths}
    for path,width in sorted(jobs):
        page.set_viewport_size({"width":width,"height":900})
        for theme in ("dark","light"):
            try:
                # Set theme before navigation, retaining actual site.js handling.
                page.evaluate("(t)=>localStorage.setItem('tid-theme',t)",theme)
                response=page.goto(base+path,wait_until="domcontentloaded",timeout=15000)
                if not response or not response.ok:issue(path,theme,width,"Page request failed");continue
                if page.evaluate("document.documentElement.dataset.theme") != theme:issue(path,theme,width,"Theme persistence mismatch")
                page.wait_for_timeout(40)
                checked+=1
                if page.evaluate("document.documentElement.scrollWidth > innerWidth + 2"):
                    details=page.evaluate("""() => ({width:innerWidth,scroll:document.documentElement.scrollWidth,elements:[...document.querySelectorAll('body *')].map(e=>({tag:e.tagName,cls:typeof e.className==='string'?e.className:'',left:Math.round(e.getBoundingClientRect().left),right:Math.round(e.getBoundingClientRect().right)})).filter(e=>e.right>innerWidth+2).slice(0,12)})""")
                    issue(path,theme,width,"Horizontal document overflow: "+json.dumps(details))
                for sel in (".desktop-nav","#mobile-nav"):
                    nav=page.locator(sel)
                    if nav.count():
                        labels=nav.locator("a").all_text_contents()
                        if [x.strip() for x in labels]!=NAV:issue(path,theme,width,f"Unexpected {sel} labels/order")
                        # Copyright is a footer-only destination, outside the main menu.
                        expected_active=0 if path in ("404.html","copyright/") else 1
                        if nav.locator("a.active").count()!=expected_active:issue(path,theme,width,f"Expected {expected_active} active {sel} links")
                if page.locator(".menu-toggle").count() and width<=1100:
                    if not page.locator(".menu-toggle").is_visible():issue(path,theme,width,"Mobile menu toggle not visible")
                broken=page.evaluate("Array.from(document.images).filter(i=>i.complete && i.naturalWidth===0 && i.getAttribute('src')).map(i=>i.getAttribute('src'))")
                for image in broken:
                    if image.startswith(("https://","http://","//")):
                        external_images.append(dict(path=path,theme=theme,width=width,source=image))
                    else:issue(path,theme,width,f"Local image did not load: {image}")
                if path in SAMPLE and width in (390,1440):
                    name=(path.strip("/").replace("/","_") or "home").replace(".html","")
                    page.screenshot(path=str(OUT/f"{name}-{theme}-{width}.png"),timeout=10000)
                    screen_count+=1
            except Exception as ex:issue(path,theme,width,str(ex)[:250])
    browser.close()
result={"checks":checked,"screenshots":screen_count,"issues":issues,"external_image_failures":external_images}
(OUT/"browser-audit.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
print(json.dumps(result,indent=2))
if "--strict" in sys.argv and issues:sys.exit(1)
