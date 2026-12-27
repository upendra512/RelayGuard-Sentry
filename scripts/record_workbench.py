"""Record an offline, actual browser inspection of the sanitized evidence workbench."""
from pathlib import Path
import os
from playwright.sync_api import sync_playwright, expect
root=Path(__file__).resolve().parents[1]
out=Path(os.environ.get("RELAYGUARD_VIDEO_DIR","visual-review"))
out.mkdir(parents=True,exist_ok=True)
with sync_playwright() as p:
    browser=p.chromium.launch(args=["--no-sandbox","--disable-dev-shm-usage"])
    ctx=browser.new_context(viewport={"width":1440,"height":1000},record_video_dir=str(out),record_video_size={"width":1440,"height":1000})
    page=ctx.new_page();errors=[];requests=[]
    page.on("pageerror",lambda e:errors.append(str(e)))
    page.route("http**/*",lambda route:(requests.append(route.request.url),route.abort()))
    page.goto((root/"evidence-explorer.html").as_uri())
    def caption(s,ms=2400):
        page.evaluate("""s=>{let n=document.getElementById('record-caption');if(!n){n=document.createElement('div');n.id='record-caption';n.style.cssText='position:fixed;bottom:12px;left:50%;transform:translateX(-50%);max-width:94vw;background:#071523ee;color:white;border:1px solid #76dfce;padding:12px 20px;border-radius:6px;z-index:99999;font:600 20px system-ui;text-align:center;pointer-events:none';document.body.append(n)}n.textContent='RECORDED EVIDENCE  |  '+s}""",s)
        page.wait_for_timeout(ms)
    caption("Compare actual agent runs, no live inference or external requests.")
    page.locator("#tour-next").click()
    expect(page.locator("#detail h2")).to_contain_text("A01")
    caption("The stale status contract caused redundant retries.")
    page.locator(".trace-overview").scroll_into_view_if_needed()
    caption("Compare measured total execution time and actual call inventory.")
    page.locator("#tour-next").click()
    expect(page.locator("#detail h2")).to_contain_text("S13")
    caption("Same fictional support ticket, expanded guard corrects the route.")
    page.locator(".screenshot-pair").scroll_into_view_if_needed()
    assert page.locator(".trace-images img").evaluate_all("(imgs)=>imgs.every(i=>i.complete&&i.naturalWidth>0)")
    caption("Actual matched and redacted Sentry dashboard screenshots.",3200)
    page.locator("#tour-next").click()
    expect(page.locator("#detail h2")).to_contain_text("M01")
    caption("Correctness matters alongside token consumption.")
    if page.locator("#holdout").is_visible():
        page.locator("#tour-next").click()
        expect(page.locator("#detail h2")).to_contain_text("H01")
        caption("Frozen synthetic holdout: actual local CPU and SDK capture, not cloud.")
    else:
        page.locator("#stress").click()
        caption("32 designed stress cases, evaluated separately with local SDK traces.")
    page.locator("#export-cohort").scroll_into_view_if_needed()
    caption("Download the sanitized records and measured totals.",1800)
    assert not errors,errors
    assert not requests,requests
    video=page.video;ctx.close()
    video.save_as(str(out/"RelayGuard_Evidence_Walkthrough.webm"))
    original=Path(video.path())
    if original.exists() and original.name!="RelayGuard_Evidence_Walkthrough.webm":original.unlink()
    browser.close()
    print("Recorded actual local browser evidence inspection.")
