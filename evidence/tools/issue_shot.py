import sys, json
from playwright.sync_api import sync_playwright
out, created = sys.argv[1], json.load(open(sys.argv[2]))
base = "https://github.com/UngDuong125/hw06-eshop-api/issues"
with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome", headless=True)
    pg = b.new_page(viewport={"width": 1440, "height": 1000})
    pg.goto(base + "?q=is%3Aissue", wait_until="domcontentloaded", timeout=60000); pg.wait_for_timeout(6000)
    pg.screenshot(path=f"{out}/issues_list.png", full_page=True); print("issues_list.png")
    for bid, url in created.items():
        pg.goto(url, wait_until="domcontentloaded", timeout=60000)
        try: pg.wait_for_selector("img[alt='%s']" % bid, timeout=15000)
        except Exception: print("  (image selector not found)", bid)
        pg.wait_for_timeout(2500)
        pg.screenshot(path=f"{out}/{bid}_issue.png", full_page=True); print(bid)
    b.close()
