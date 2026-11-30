"""Read-only smoke checks for shared navigation, reader controls, redirects and game launches."""
from pathlib import Path
from urllib.parse import quote
import json
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"qa-output";OUT.mkdir(exist_ok=True)
BASE="http://127.0.0.1:8000/the-infinite-detour/"
results=[]
def test(label,fn):
    try:
        fn()
        results.append({"test":label,"status":"pass"})
    except Exception as exc:
        results.append({"test":label,"status":"fail","detail":str(exc)[:500]})
def require(value,message):
    if not value:raise AssertionError(message)

with sync_playwright() as p:
    browser=p.chromium.launch()
    context=browser.new_context(viewport={"width":390,"height":900},reduced_motion="reduce")
    page=context.new_page()
    # Third-party embeds are not part of this local functionality check.
    page.route("**/*",lambda route: route.continue_() if route.request.url.startswith(BASE) or route.request.url.startswith("data:") else route.abort())
    def go(path):
        response=page.goto(BASE+path,wait_until="domcontentloaded",timeout=15000)
        require(response and response.ok,"Page request failed")
    def mobile():
        go("create/wildernet/characters/arthur/")
        menu=page.locator(".menu-toggle")
        nav=page.locator("#mobile-nav")
        require(nav.count()==1 and not nav.is_visible(),"Menu not initially closed")
        menu.click()
        require(nav.is_visible() and menu.get_attribute("aria-expanded")=="true","Menu failed to open")
        require(nav.get_by_role("link",name="Faith",exact=True).count()==1,"Duplicate/missing Faith link")
        page.keyboard.press("Escape")
        require(not nav.is_visible() and menu.get_attribute("aria-expanded")=="false","Escape failed to close menu")
        menu.click()
        nav.get_by_role("link",name="Faith",exact=True).click()
        page.wait_for_url(BASE+"faith/")
        require(page.locator(".desktop-nav a.active").inner_text()=="Faith","Wrong active section")
    test("Mobile menu open, Escape, deep-page navigation",mobile)
    def theme():
        go("")
        page.evaluate("localStorage.setItem('tid-theme','dark')")
        page.reload(wait_until="domcontentloaded")
        page.locator(".theme-toggle").click()
        require(page.locator("html").get_attribute("data-theme")=="light","Theme toggle failed")
        go("technology/")
        require(page.locator("html").get_attribute("data-theme")=="light","Theme not persisted")
        page.locator(".theme-toggle").click()
        require(page.locator("html").get_attribute("data-theme")=="dark","Return to dark failed")
    test("Theme toggle and persistence",theme)
    def reader():
        go("create/wildernet/story/")
        page.wait_for_url("**/wildernet-story.html")
        page.evaluate("localStorage.removeItem('wildernet-chapter')")
        page.reload(wait_until="domcontentloaded")
        require(page.locator("#chap option").count()==54,"Expected prologue and 53 chapters")
        page.locator("#chap").select_option("ch7")
        page.wait_for_timeout(120)
        require(page.evaluate("localStorage.getItem('wildernet-chapter')")=="7","Bookmark not saved after scroll settled")
        page.locator("#next").click()
        page.wait_for_timeout(120)
        require(page.locator("#chap").input_value()=="ch8","Next chapter failed")
        page.locator("#prev").click()
        page.wait_for_timeout(120)
        require(page.locator("#chap").input_value()=="ch7","Previous chapter failed")
        before=page.locator(".chapter").first.evaluate("(e)=>getComputedStyle(e).fontSize")
        page.locator("#larger").click()
        after=page.locator(".chapter").first.evaluate("(e)=>getComputedStyle(e).fontSize")
        require(float(after[:-2])>float(before[:-2]),"Reader text size did not increase")
        page.reload(wait_until="domcontentloaded")
        page.wait_for_function("document.querySelector('#chap').value==='ch7'")
        page.wait_for_timeout(120)
        require(page.locator("#chap").input_value()=="ch7","Bookmark not stable after reload")
    test("Wildernet redirect, chapter navigation, reading size and bookmark",reader)
    for f in sorted(ROOT.rglob("index.html")):
        path=f.relative_to(ROOT).as_posix()
        if not path.startswith(("learning/","technology/","explore/")):continue
        s=f.read_text(encoding="utf-8",errors="replace")
        if "location.replace(root+target)" not in s and 'http-equiv="refresh"' not in s:continue
        def redirect(path=path):
            route=path[:-10]
            go(route)
            page.wait_for_function("(old)=>!location.pathname.endsWith(old)",arg=route,timeout=5000)
            require(page.url.startswith(BASE),"Redirect left the local site")
            require(page.locator("main").count()>0,"Redirect target has no main content")
        test("Redirect "+path,redirect)
    for f in sorted((ROOT/"create/games").glob("*.html")):
        if f.name=="index.html":continue
        def game(f=f):
            # Launch only. Never play or change the underlying game.
            game_context=browser.new_context(viewport={"width":1440,"height":900},reduced_motion="reduce")
            game_page=game_context.new_page()
            errors=[]
            game_page.on("pageerror",lambda err:errors.append(str(err)))
            try:
                response=game_page.goto(BASE+quote(f.relative_to(ROOT).as_posix(),safe="/"),wait_until="domcontentloaded",timeout=15000)
                require(response and response.ok,"Game failed to open")
                game_page.wait_for_timeout(150)
                require(game_page.locator("body").count()==1,"No game body")
                require(not errors,"Game launch exception: "+"; ".join(errors))
            finally:
                game_context.close()
        test("Game launch "+f.name,game)
    context.close()
    browser.close()
report={"checks":len(results),"passed":sum(x["status"]=="pass" for x in results),"failed":sum(x["status"]=="fail" for x in results),"results":results}
(OUT/"interaction-audit.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
print(json.dumps(report,indent=2))
