"""Browser-check the offline evidence explorer; no keys/network/model downloads."""
from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
with sync_playwright() as p:
    browser=p.chromium.launch(args=["--no-sandbox","--disable-dev-shm-usage"])
    page=browser.new_page(viewport={"width":1400,"height":900})
    requests=[];errors=[]
    page.route("http**/*",lambda route:(requests.append(route.request.url),route.abort()))
    page.on("pageerror",lambda e:errors.append(str(e)))
    page.goto((root/"evidence-explorer.html").as_uri())
    assert page.locator("#scope").inner_text()=="Verified cloud receipt · 18 trace rows"
    assert page.locator("#correct-kpi").inner_text()=="6 / 6"
    assert page.locator("#token-kpi").inner_text()=="1,455 → 485"
    assert page.locator("#cases button").count()==6
    assert page.locator("#detail .variant").count()==3
    assert page.locator("#detail .trace-id").count()==3
    page.locator("#case-search").fill("B01")
    assert page.locator("#cases button").count()==1
    assert "B01" in page.locator("#detail h2").inner_text()
    assert "4884def84a9f4b1aa238541b8eaaa640" in page.locator("#detail").inner_text()
    page.locator("#case-search").fill("")
    page.locator("#local").click()
    assert "120 trace rows" in page.locator("#scope").inner_text()
    assert page.locator("#cases button").count()==40
    assert page.locator("#correct-kpi").inner_text()=="40 / 40"
    assert page.locator("#token-kpi").inner_text()=="9,609 → 3,203"
    assert page.locator("#wrong-kpi").inner_text()=="25 → 0"
    assert not page.locator("#proofs").is_visible()
    page.locator("#outcome").select_option("verified-miss")
    assert page.locator("#cases button").count()==0
    assert "No matching case" in page.locator("#detail").inner_text()
    page.locator("#outcome").select_option("guard-override")
    assert page.locator("#cases button").count()>0
    page.locator("#fault").select_option("wrong_action")
    page.locator("#outcome").select_option("")
    assert page.locator("#cases button").count()>0
    page.locator("#cases button").first.click()
    assert page.locator("#detail .trace-id").count()==3
    page.set_viewport_size({"width":390,"height":844})
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    assert not requests, requests
    assert not errors, errors
    print("Evidence explorer: both actual datasets, case search and filters, trace links, empty state, no external requests, mobile layout PASS")
    browser.close()
