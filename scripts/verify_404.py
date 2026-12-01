"""Read-only production verification of the Unexpected Detour page."""
from pathlib import Path
from hashlib import sha256
from urllib.request import urlopen, Request
from urllib.error import HTTPError
from urllib.parse import urljoin
import json, time
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
HOSTS = ["https://amateurfool.github.io/the-infinite-detour/", "https://the-infinite-detour.pages.dev/"]
ROUTES = ["unexpected-detour-test-missing-20261201/", "create/this-page-does-not-exist-20261201/"]
ASSET = "assets/images/unexpected-detour.webp"
expected = sha256((ROOT / ASSET).read_bytes()).hexdigest()
inventory = json.loads((ROOT / "assets/404-destinations.json").read_text())
paths = {urljoin(host, row["path"].replace(" ", "%20")) for host in HOSTS for row in inventory}

def fetch(url):
    try:
        with urlopen(Request(url, headers={"User-Agent":"TheInfiniteDetourQA/1.0","Cache-Control":"no-cache"}), timeout=15) as r:
            return r.status, r.headers.get_content_type(), r.read()
    except HTTPError as r:
        return r.code, r.headers.get_content_type(), r.read()

def verify_host(browser, host):
    status, typ, payload = fetch(host + ASSET)
    assert status == 200 and typ == "image/webp" and sha256(payload).hexdigest() == expected, f"image: {status} {typ} {sha256(payload).hexdigest()}"
    for name in ["assets/site.css","assets/site.js","assets/404.css","assets/404.js","assets/404-destinations.json"]:
        status, typ, payload = fetch(host + name)
        assert status == 200 and payload == (ROOT / name).read_bytes(), f"asset differs: {name} ({status})"
    context = browser.new_context(viewport={"width": 1440,"height":900}, reduced_motion="reduce")
    try:
        page = context.new_page()
        for route in ROUTES:
            response = page.goto(host + route, wait_until="domcontentloaded", timeout=20000)
            assert response and response.status == 404, f"unexpected status {response.status if response else None}"
            assert "Unexpected Detour" in page.title(), page.title()
            page.locator("#detour-shuffle").wait_for(state="visible", timeout=10000)
            page.wait_for_function("document.getElementById('detour-art').naturalWidth > 0", timeout=10000)
            def selected():
                return (page.locator("#detour-message").inner_text(), page.locator("#detour-link").evaluate("a=>a.href"))
            prev = selected()
            for _ in range(12):
                page.locator("#detour-shuffle").click()
                cur = selected()
                assert cur[0] != prev[0] and cur[1] != prev[1] and cur[1] in paths, f"invalid repeat or link: {cur}"
                prev = cur
            response = page.reload(wait_until="domcontentloaded")
            assert response.status == 404
            page.locator("#detour-shuffle").wait_for(state="visible")
            cur = selected()
            assert cur[0] != prev[0] and cur[1] != prev[1], "reload repeated selection"
            page.locator(".theme-toggle").click()
            assert page.locator("html").get_attribute("data-theme") == "light"
            page.locator(".theme-toggle").click()
            assert page.locator("html").get_attribute("data-theme") == "dark"
            page.set_viewport_size({"width":390,"height":844})
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), "mobile overflow"
            page.locator(".menu-toggle").click()
            assert page.locator("#mobile-nav").is_visible(), "mobile nav"
            page.locator(".menu-toggle").click()
            page.set_viewport_size({"width":1440,"height":900})
            print(f"PASS {host + route}: 404, image, shuffle, reload, theme, mobile navigation", flush=True)
        for row in inventory:
            status, _, _ = fetch(urljoin(host, row["path"].replace(" ", "%20")))
            assert status == 200, f"destination {row['path']} returned {status}"
        print(f"PASS {host}: exact image hash and {len(inventory)} live destinations", flush=True)
    finally:
        context.close()

errors = {}
with sync_playwright() as p:
    browser = p.chromium.launch()
    for host in HOSTS:
        try:
            verify_host(browser, host)
        except Exception as exc:
            errors[host] = str(exc)
            print(f"FAIL {host}: {exc}", flush=True)
    browser.close()
if errors:
    raise SystemExit(json.dumps(errors))
