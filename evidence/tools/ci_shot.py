import sys
from playwright.sync_api import sync_playwright
jobs = [("https://github.com/UngDuong125/hw06-eshop-api/actions/runs/47636871056", "run_pass.png"),
        ("https://github.com/UngDuong125/hw06-eshop-api/actions/runs/47636936388", "run_fail.png")]
out = sys.argv[1]
with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome", headless=True)
    pg = b.new_page(viewport={"width": 1440, "height": 1000})
    for url, name in jobs:
        pg.goto(url, wait_until="domcontentloaded", timeout=60000)
        pg.wait_for_timeout(5000)
        pg.screenshot(path=f"{out}/{name}", full_page=False)
        print("saved", name, pg.title())
    b.close()
