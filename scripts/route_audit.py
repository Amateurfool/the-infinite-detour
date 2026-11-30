"""Read-only production route diagnostics. Never changes deployment settings."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import json
OUT=Path(__file__).resolve().parents[1]/"qa-output";OUT.mkdir(exist_ok=True)
hosts=["https://the-infinite-detour.pages.dev/","https://amateurfool.github.io/the-infinite-detour/"]
result=[]
with sync_playwright() as p:
    browser=p.chromium.launch()
    page=browser.new_page()
    for host in hosts:
        paths=["","faith/","faith/index.html","faith/journey/","faith/foundations/","faith/tradition/","faith/questions/","faith/living/","faith/faith.css"]
        if "pages.dev" in host:
            paths += ["the-infinite-detour/"+path for path in paths if path]
        for path in paths:
            row={"requested":host+path}
            try:
                res=page.goto(host+path,wait_until="domcontentloaded",timeout=10000)
                row.update(status=res.status if res else None,final=page.url,title=page.title())
                if not path:
                    row["actual_faith_links"]=page.locator("a").evaluate_all("(links)=>links.filter(a=>a.textContent.trim()==='Faith').map(a=>a.href)")
                if path.endswith(".css") and res:
                    row["content_type"]=res.headers.get("content-type")
                if path.endswith("/") and res:
                    row["shared_bg"]=page.evaluate("getComputedStyle(document.documentElement).getPropertyValue('--bg').trim()")
            except Exception as exc:row["error"]=str(exc)[:250]
            result.append(row)
    browser.close()
(OUT/"route-audit.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
print(json.dumps(result,indent=2))
