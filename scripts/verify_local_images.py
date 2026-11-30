"""Validate migrated images on both hosting path shapes."""
from pathlib import Path
from urllib.parse import quote
import json
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/"qa-output"
r=json.loads((OUT/"image-migration.json").read_text());errors=[];checks=0
with sync_playwright() as p:
    browser=p.chromium.launch()
    for base in ("http://127.0.0.1:8000/the-infinite-detour/","http://127.0.0.1:8001/"):
        for theme in ("dark","light"):
            ctx=browser.new_context(viewport={"width":390,"height":900},reduced_motion="reduce")
            ctx.route("**/*",lambda route:route.continue_() if route.request.url.startswith(base) or route.request.url.startswith("data:") else route.abort())
            page=ctx.new_page()
            for path in r["changed_pages"]:
                url=base+quote(path,safe="/")
                try:
                    res=page.goto(url,wait_until="domcontentloaded",timeout=15000)
                    if not res or not res.ok:raise ValueError("Page failed")
                    page.evaluate("(t)=>document.documentElement.dataset.theme=t",theme)
                    images=page.evaluate("""async () => {const imgs=[...document.images].filter(i=>i.src.includes('/assets/images/licensed/'));await Promise.all(imgs.map(i=>{i.loading='eager';return i.decode().catch(()=>{})}));return imgs.map(i=>({src:i.src,w:i.naturalWidth,h:i.naturalHeight,alt:i.alt}))}""")
                    expected=sum(1 for e in r["acquired_files"] for u in e["uses"] if u["page"]==path)
                    if len(images)!=expected:raise ValueError(f"Expected {expected} migrated images, found {len(images)}")
                    for im in images:
                        checks+=1
                        if not im["w"] or not im["h"] or not im["alt"]:errors.append({"url":url,"theme":theme,"image":im})
                except Exception as ex:errors.append({"url":url,"theme":theme,"error":str(ex)[:250]})
            ctx.close()
    browser.close()
result={"local_image_checks":checks,"errors":errors}
(OUT/"image-verification.json").write_text(json.dumps(result,indent=2))
print(json.dumps(result,indent=2))
if errors:raise SystemExit(1)
