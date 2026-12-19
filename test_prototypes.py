"""Smoke/regression checks for the prototype room. Run with Playwright + Chromium.
Serve repository root (python -m http.server 8765) before running.
"""
import os
from playwright.sync_api import sync_playwright

BASE = os.getenv("TEST_BASE", "http://127.0.0.1:8765")
PATHS = ("twilight-mine.html", "mahoroba-lineage.html", "script-arena.html", "sengoku-trial.html")
with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=os.getenv("CHROMIUM", "/usr/bin/chromium"), args=["--no-sandbox"])
    for w, h in [(320, 568), (360, 640), (390, 844), (1366, 768)]:
        ctx = browser.new_context(viewport={"width": w, "height": h}, has_touch=w<600, is_mobile=w<600)
        # Avoid analytics, production play-count requests, and third-party ads during a test.
        ctx.route("**/*", lambda route: route.continue_() if route.request.url.startswith(BASE + "/") else route.fulfill(status=200, body="{}"))
        page = ctx.new_page()
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.goto(BASE + "/index.html")
        assert page.locator(".games .game").count() == 32
        assert page.locator(".portal").count() == 4
        assert page.locator(".portal-sengoku").get_attribute("href") == "sengoku.html"
        assert page.locator(".portal-puzzle").get_attribute("href") == "puzzle.html"
        assert page.locator(".portal-maze").get_attribute("href") == "maze.html"
        page.locator('[data-genre="prototype"].genre-tab').click()
        assert page.locator(".portal-prototype").is_visible()
        assert not page.locator(".portal-sengoku").is_visible()
        assert not page.locator(".games").is_visible()
        assert not page.locator("#gameSearch").is_visible()
        page.reload()
        assert page.locator('[data-genre="prototype"].genre-tab').get_attribute("aria-selected") == "true"
        page.locator(".portal-prototype").click()
        assert page.locator("h1").inner_text() == "新作ゲーム制作中！"
        assert "完成してから出す、はやめました。" in page.locator("body").inner_text()
        assert page.locator(".game").count() == 4
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        if w<600:
            assert page.locator(".game").nth(0).bounding_box()["x"] == page.locator(".game").nth(1).bounding_box()["x"]
        page.evaluate("localStorage.setItem('sengoku.v1','official-sentinel')")
        for i, name in enumerate(PATHS):
            link = page.locator(f'a.game[href="{name}"]')
            assert link.is_visible()
            link.click()
            assert page.title().endswith("試作・デジログ")
            assert page.locator(".trial-nav").is_visible()
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), name
            if i < 3:
                start = page.locator('[data-act="start"]')
                start.click()
                assert start.is_disabled()
            else:
                page.get_by_role("button", name="はじめから", exact=True).click()
                data = page.evaluate("JSON.parse(localStorage.getItem('digilog.prototype.sengoku.v1'))")
                assert data["money"] == 80 and data["potions"] == 3
                page.get_by_role("button", name="出陣　幽城へ", exact=True).click()
                assert page.locator("#hit").is_visible()
                page.locator("#hit").click()
                page.wait_for_timeout(750)
                assert page.evaluate("localStorage.getItem('sengoku.v1')") == "official-sentinel"
            page.locator(".trial-nav a").click()
            assert page.url.endswith("/prototypes/index.html")
        page.get_by_text("← デジログ トップ", exact=True).click()
        assert page.url.endswith("/index.html")
        for genre, selector in [("rpg", ".portal-sengoku"), ("maze", ".portal-maze"), ("puzzle", ".portal-puzzle"), ("intuition", ".games")]:
            page.locator(f'button[data-genre="{genre}"]').click()
            assert page.locator(selector).is_visible()
            assert not page.locator(".portal-prototype").is_visible()
        assert not errors, errors
        print(f"{w}x{h}: 4試作起動、戻る、タブ、正式版セーブ分離、JSエラー0", flush=True)
        ctx.close()
    browser.close()
