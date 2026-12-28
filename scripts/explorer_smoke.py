"""Browser-check the offline evidence explorer; no keys/network/model downloads."""
from pathlib import Path
import os, json
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=os.getenv('CHROMIUM_PATH') or None,args=["--no-sandbox","--disable-dev-shm-usage"])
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
    page.locator("#stress").click()
    assert page.locator("#scope").inner_text()=="Local stress capture only · 64 trace rows"
    assert page.locator("#cases button").count()==32
    assert page.locator("#token-kpi").inner_text()=="2,601 → 2,601"
    assert page.locator("#correct-kpi").inner_text()=="32 / 32"
    assert page.locator("#wrong-kpi").inner_text()=="8 → 0"
    assert page.locator("#detail .variant").count()==2
    assert page.locator("#stress-proof").is_visible() and not page.locator("#proofs").is_visible()
    page.locator("#case-search").fill("membership fee")
    assert page.locator("#cases button").count()==1
    assert "S07" in page.locator("#detail h2").inner_text()
    assert "membership fee" in page.locator("#detail blockquote").inner_text()
    page.locator("#case-search").fill("")
    page.locator("#outcome").select_option("improved")
    assert page.locator("#cases button").count()==15
    page.locator("#outcome").select_option("verified-miss")
    assert page.locator("#cases button").count()==0
    page.locator("#outcome").select_option("")
    page.locator("#case-search").fill("S13")
    assert "not about my refund" in page.locator("#detail blockquote").inner_text()
    assert page.locator("#detail .trace-id").count()==2
    page.locator("#followup").click()
    assert page.locator("#scope").inner_text()=="Verified follow-up cloud receipt · 12 trace rows"
    assert page.locator("#cases button").count()==6
    assert page.locator("#correct-kpi").inner_text()=="6 / 6"
    assert page.locator("#token-kpi").inner_text()=="493 → 493"
    assert page.locator("#wrong-kpi").inner_text()=="2 → 0"
    assert page.locator("#followup-proof").is_visible()
    assert page.locator("#followup-proof .proofs a").count()==3
    page.locator("#outcome").select_option("improved")
    assert page.locator("#cases button").count()==5
    page.locator("#outcome").select_option("")
    page.locator("#case-search").fill("S13")
    assert "billing_review" in page.locator(".case-shift").inner_text()
    assert "human_review" in page.locator(".case-shift").inner_text()
    assert "f831a94333774501af2a59cd4aa23c6a" in page.locator("#detail").inner_text()
    assert "d475fbcb2b944471bb65215dfec664a0" in page.locator("#detail").inner_text()
    assert page.locator(".token-delta").count()==2
    assert page.locator(".trace-lane").count()==2
    assert page.locator(".trace-images img").count()==2
    assert page.locator(".trace-images img").evaluate_all("(imgs)=>imgs.every(i=>i.complete && i.naturalWidth > 0)")
    assert page.locator(".risk-grid").count()==2
    with page.expect_download() as download:
        page.locator("#export-case").click()
    exported=json.loads(Path(download.value.path()).read_text())
    assert exported["selection"]=="S13" and len(exported["rows"])==2
    assert "dashboard-matched" in exported["provenance"]
    page.locator("#tour-next").click()
    assert "A01" in page.locator("#detail h2").inner_text()
    page.locator("#tour-next").click()
    assert "S13" in page.locator("#detail h2").inner_text()
    page.locator("#tour-next").click()
    assert "M01" in page.locator("#detail h2").inner_text()
    if (root/"holdout-evidence.json").exists():
        report=json.loads((root/"holdout-evidence.json").read_text())
        page.locator("#tour-next").click()
        assert "H01" in page.locator("#detail h2").inner_text()
        assert page.locator("#cases button").count()==1
        page.locator("#case-search").fill("")
        assert page.locator("#cases button").count()==report["case_count"]
        assert page.locator("#correct-kpi").inner_text()==f'{report["summary"]["hardened_v2"]["correct"]} / {report["case_count"]}'
        assert "local SDK capture only" in page.locator("#scope").inner_text()
    else:
        assert not page.locator("#holdout").is_visible()
    page.locator("#followup").click()
    page.locator("#case-search").fill("S13")
    assert page.locator("#tour-next").inner_text()=="Start walkthrough →"
    if os.getenv("RELAYGUARD_SCREENSHOT"):page.screenshot(path=os.environ["RELAYGUARD_SCREENSHOT"],full_page=True)
    page.set_viewport_size({"width":390,"height":844})
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    assert not requests, requests
    assert not errors, errors
    print("Evidence explorer: all four separate actual datasets, case search and filters, trace links, empty state, no external requests, mobile layout PASS")
    browser.close()
