"""UI-driven regression tests for the four approved standalone game repairs."""
from pathlib import Path
import json, sys, os, hashlib, urllib.request, time
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"qa-output";OUT.mkdir(exist_ok=True)
BASE=os.environ["TID_GAME_BASE"].rstrip("/")+"/create/games/"
HOST=os.environ["TID_HOST"]
FILES=["cartographers_procedural_exploration_engine","cartographers_ship_management","magnificently_inconvenient_rpg","orbital_dead_station"]
for name in FILES:
    path=name+".html"
    expected=hashlib.sha256((ROOT/"create/games"/path).read_bytes()).hexdigest()
    for attempt in range(8):
        try:
            req=urllib.request.Request(BASE+path,headers={"Cache-Control":"no-cache","User-Agent":"InfiniteDetourReleaseVerification/1.3"})
            with urllib.request.urlopen(req,timeout=12) as response:
                actual=hashlib.sha256(response.read()).hexdigest()
                if actual==expected:break
                raise ValueError("Content checksum differs")
        except Exception as exc:
            if attempt==7:raise RuntimeError(f"{HOST}: {path}: {exc}")
            time.sleep(10)
    print(f"{HOST}: {path}: verified SHA-256",flush=True)
results=[]
def require(value,reason):
    if not value:raise AssertionError(reason)
def play(browser,name,viewport,actions):
    ctx=browser.new_context(viewport=viewport,reduced_motion="reduce")
    page=ctx.new_page();errors=[]
    page.on("pageerror",lambda e:errors.append(str(e)))
    page.on("dialog",lambda d:d.accept("2") if d.type=="prompt" else d.accept())
    label=name+" @ "+str(viewport["width"])+"px"
    def check(description,fn):
        try:
            fn()
            require(not errors,"JavaScript exception: "+"; ".join(errors))
            results.append({"test":label+" / "+description,"status":"pass"})
        except Exception as e:
            results.append({"test":label+" / "+description,"status":"fail","detail":str(e)[:600]})
            raise
    def click(text):
        page.get_by_role("button",name=text,exact=True).first.click(timeout=4000)
    def read(expr):return page.evaluate(expr)
    def open_game():
        response=page.goto(BASE+name+".html",wait_until="domcontentloaded",timeout=12000)
        require(response and response.ok,"HTTP load failure")
    try:
        check("launch",open_game)
        actions(page,click,read,check)
    except Exception:pass
    finally:ctx.close()

def procedural(p,click,read,check):
    def seed():
        click("Generator");p.locator("#seed").fill("424242");click("Apply Seed")
        require(read("G.seed===424242 && G.x===0 && G.y===0"),"Seed not applied")
        require(p.locator("#main .node").count()==25,"Sector grid missing")
        click("System")
        first=read("JSON.stringify(cur())")
        click("Generator");p.locator("#seed").fill("424242");click("Apply Seed");click("System")
        require(first==read("JSON.stringify(cur())"),"Same seed produces different system")
    check("deterministic generation and 25-sector grid",seed)
    def survey():
        click("Sector");click("East")
        require(read("G.x===1 && G.day===2 && G.fuel===94 && G.power===96"),"Jump resources or position incorrect")
        p.locator("#main .node").first.click()
        require(p.get_by_role("button",name="Survey",exact=True).is_visible(),"Planet inspection failed")
        old=read("G.science");click("Survey")
        require(read("G.discoveries.length===1 && G.power===84") and read("G.science")>old,"Survey rewards or power incorrect")
        click("Database");require(p.locator("#main table tr").count()==2,"Discovery not recorded")
    check("jump, planet inspection, survey and database",survey)
    def scan():
        click("System");p.locator("#main .node").first.click();old=read("G.power");click("Launch Probe")
        require(read("G.power")==old-5,"Probe power cost incorrect")
        click("Scanner");old=read("G.power");click("Deep Scan")
        require(read("G.power")==old-20,"Scan power cost incorrect")
        click("Events");click("Generate Encounter")
        require(read("G.events.length===1"),"Encounter not recorded")
    check("probe, scanner and encounters",scan)
    def save():
        click("Save");before=read("JSON.parse(localStorage.getItem('proc_engine'))")
        click("Sector");click("North");click("Load")
        require(read("G.x")==before["x"] and read("G.y")==before["y"] and read("G.discoveries.length")==len(before["discoveries"]),"Load did not restore state")
        p.reload(wait_until="domcontentloaded")
        require(read("G.seed")==424242 and read("G.x")==before["x"],"Saved state not retained on reload")
    check("save, load and reload",save)

def ship(p,click,read,check):
    def turn():
        p.evaluate("Math.random=()=>0.9")
        click("Deep Scan");click("Execute current order")
        require(read("G.day===2 && G.credits===515 && G.fuel===95 && G.power===77"),"Scan turn values incorrect")
    check("bridge orders and turn execution",turn)
    def upgrades():
        click("Systems");p.locator("#main button").first.click()
        require(read("G.sys.engine===3 && G.credits===335"),"Upgrade cost or level incorrect")
        click("Deck Plan");p.locator("#main .room").nth(3).get_by_role("button").click()
        require(read("G.crew[1].room===3"),"Crew assignment failed")
        click("Crew");p.get_by_role("button",name="Crew briefing").first.click()
        require(read("G.crew[0].morale===97 && G.morale===83"),"Briefing morale incorrect")
        p.get_by_role("button",name="Medical treatment").first.click()
        require(read("G.cargo[1].qty===2"),"Medkit not consumed")
    check("systems, crew assignment and medical actions",upgrades)
    def travel():
        click("Galaxy");p.locator("#main .node").nth(2).click()
        require(read("G.location===2 && G.fuel===85"),"Jump failed")
        click("Cargo");click("Buy 20 fuel — 40 credits")
        require(read("G.fuel===100 && G.credits===295"),"Fuel purchase failed")
        click("Log");require("Purchased fuel" in p.locator("#main").inner_text(),"Log not updated")
    check("galaxy travel, cargo purchase and log",travel)
    def save():
        click("Save Game");before=read("JSON.parse(localStorage.getItem('cartographers_ship'))")
        click("Galaxy");p.locator("#main .node").nth(1).click();click("Load Game")
        require(read("G.location")==before["location"] and read("G.credits")==before["credits"],"Load did not restore state")
    check("save and load",save)

def rpg(p,click,read,check):
    def setup():
        require(p.locator("#raceChoices button").count()==10,"Race choices missing")
        require(p.locator("#classChoices button").count()==3,"Class choices missing")
        p.locator("#heroName").fill("QA Adventurer");p.locator("[data-race='orc']").click();p.locator("[data-class='fighter']").click()
        click("Begin Ridiculous Adventure")
        require(read("game.name==='QA Adventurer' && game.raceId==='orc' && game.classId==='fighter'"),"Character creation failed")
        require(p.locator("#locationGrid button").count()==51,"World map incomplete")
    check("character creation and world map",setup)
    def inventory():
        click("Character");p.locator("#characterPanel button").first.click()
        require(read("game.stats.str===15 && game.skill===2"),"Stat allocation failed")
        click("Equipment");p.locator("#equipmentPanel").get_by_role("button",name="Change").first.click()
        require(p.locator("#modalBody").get_by_role("heading",name="Choose weapon").is_visible(),"Equipment modal failed")
        click("Equip");require(read("game.equipment.weapon==='ironSword'"),"Equip failed")
        p.locator("#equipmentPanel").get_by_role("button",name="Upgrade (35g) — +2 power").click()
        require(read("game.gold===85 && itemTemplates.ironSword.power===10"),"Upgrade calculation failed")
        click("Inventory");require("Questionable Bomb" in p.locator("#inventoryPanel").inner_text(),"Inventory missing")
    check("stats, inventory, equipment modal and upgrade",inventory)
    def combat():
        click("World");click("Visit shop");p.locator("#modalBody button").first.click();click("Close")
        require(read("game.gold===73 && game.inventory.potion===4"),"Shop purchase incorrect")
        p.evaluate("Math.random=()=>0")
        click("Explore");require(read("enemy!==null"),"Encounter missing")
        for _ in range(8):
            if not read("enemy!==null"):break
            click("Attack")
        require(read("enemy===null && game.quests.goblin===1 && game.xp>0"),"Combat victory failed")
        click("Drink potion");require(read("game.inventory.potion>=3"),"Potion did not work")
        p.evaluate("Math.random=()=>0.99")
        p.locator("#locationGrid button").nth(1).click();require(read("game.location===1"),"Travel failed")
    check("shop, combat victory, potion and travel",combat)
    def save():
        click("Save");before=read("JSON.parse(localStorage.getItem('magnificentlyInconvenientRPG')).game")
        click("Rest (5g)");click("Load")
        require(read("game.gold")==before["gold"] and read("game.location")==before["location"],"Load did not restore state")
        click("Adventure Log");require("Game loaded" in p.locator("#fullLog").inner_text(),"Load not logged")
    check("save, load and adventure log",save)

def orbital(p,click,read,check):
    def locker():
        require(p.locator("#scene h2").inner_text()=="Docking Airlock","Initial room missing")
        click("Search locker")
        require(read("has('screwdriver') && has('fuse')"),"Required starting items unavailable")
        click("Use access card");require(read("S.room==='corridor'"),"Hatch failed")
        click("Enter quarters");click("Enter 4172")
        require(read("has('key') && has('override')"),"Keypad puzzle failed")
        click("Visit medbay");click("Open cabinet");require(read("has('medkit')"),"Medbay cabinet failed")
    check("airlock locker, access card, keypad and medbay",locker)
    def reactor():
        click("← Corridor");click("Enter engineering");click("Search body");click("Search toolbox")
        require(read("has('coolant') && has('wire') && has('code')"),"Engineering items missing")
        click("Install bypass");require(read("flag('bypass') && !has('coolant') && !has('wire')"),"Bypass failed")
        click("Restart reactor");require(read("flag('reactor_on')"),"Reactor failed")
        click("Go to bridge");click("Access computer");click("Send distress signal")
        require(read("flag('computer') && flag('beacon') && has('beacon_key')"),"Bridge puzzle failed")
    check("reactor, bridge and distress signal",reactor)
    def escape():
        click("Go to escape pods");click("Inspect Pod 2");click("Launch")
        require(p.locator("#modalInner").get_by_role("heading",name="ESCAPE ENDING").is_visible(),"Ending missing")
        click("Save this ending");click("Continue exploring");p.reload(wait_until="domcontentloaded")
        require(read("S.room==='escape' && flag('pod_ready') && flag('beacon')"),"Save did not restore ending state")
        click("LOAD");p.locator("#modalInner").get_by_role("button",name="Load",exact=True).click()
        require(read("S.room==='escape'"),"Load failed")
    check("full escape ending and save/load",escape)

with sync_playwright() as p:
    browser=p.chromium.launch()
    for width,height in ((1440,900),(390,844)):
        for name,fn in [("cartographers_procedural_exploration_engine",procedural),("cartographers_ship_management",ship),("magnificently_inconvenient_rpg",rpg),("orbital_dead_station",orbital)]:
            play(browser,name,{"width":width,"height":height},fn)
    browser.close()
report={"checks":len(results),"passed":sum(r["status"]=="pass" for r in results),"failed":sum(r["status"]=="fail" for r in results),"results":results}
(OUT/("game-repair-audit-"+HOST+".json")).write_text(json.dumps(report,indent=2))
print(json.dumps(report,indent=2),flush=True)
if report["failed"]:sys.exit(1)
