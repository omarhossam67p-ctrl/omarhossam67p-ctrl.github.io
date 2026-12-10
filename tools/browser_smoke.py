"""Browser smoke tests against a local checkout, not the deployed domain."""
from playwright.sync_api import sync_playwright, expect
from pathlib import Path
import os
BASE = os.environ.get("PORTFOLIO_URL", "http://127.0.0.1:8000")
def inspect(page, path):
    response = page.goto(BASE + "/" + path, wait_until="domcontentloaded")
    assert response and response.ok, path
    assert page.locator("h1").count() == 1, path
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 2"), f"horizontal overflow {path}"
    page.locator('img[src*="assets/projects/"]').evaluate_all("(imgs) => imgs.forEach(i => i.loading='eager')")
    page.wait_for_function("Array.from(document.querySelectorAll('img[src*=\"assets/projects/\"]')).every(i=>i.complete && i.naturalWidth>0)")
with sync_playwright() as p:
    for name in ("chromium", "firefox", "webkit"):
        browser = getattr(p,name).launch()
        for viewport in ({"width": 1366, "height": 900}, {"width": 390, "height": 844}):
            context = browser.new_context(viewport=viewport, reduced_motion="reduce")
            # Deterministic offline-first checks; third-party fonts and WebGL CDN are not required.
            context.route("**/*", lambda route: route.continue_() if route.request.url.startswith(BASE+"/") else route.abort())
            page = context.new_page()
            inspect(page,"index.html")
            expect(page.locator(".tile")).to_have_count(14)
            page.locator("#search").fill("walking")
            expect(page.locator(".tile:visible")).to_have_count(1)
            page.locator("#search").fill("")
            page.locator("[data-preview='0']").click()
            expect(page.locator("#lightbox")).to_be_visible()
            page.locator("#close-preview").click()
            expect(page.locator("#lightbox")).not_to_be_visible()
            inspect(page,"ar.html")
            assert page.locator("html").get_attribute("dir") == "rtl"
            for i in range(1,11):
                inspect(page,f"project-{i}.html")
                expect(page.locator(".project-credits")).to_be_visible()
                page.locator(".studio-view-trigger").first.click()
                expect(page.locator(".studio-viewer")).to_be_visible()
                page.locator("[data-view-zoom]").click()
                expect(page.locator(".studio-viewer-stage")).to_have_class("studio-viewer-stage is-zoomed")
                page.locator("[data-view-close]").click()
                expect(page.locator(".studio-viewer")).not_to_be_visible()
            print(f"PASS {name} {viewport['width']}px: 12 pages, images, filter, lightbox, project zoom")
            context.close()
        browser.close()
