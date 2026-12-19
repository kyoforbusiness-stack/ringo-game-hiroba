"""python test_sengoku.py (Playwright and Chromium)"""

import json
import xml.etree.ElementTree as ET
from pathlib import Path
from shutil import which
from playwright.sync_api import sync_playwright


def check_index(browser):
    root = Path(__file__).parent
    title = "落ち武者ノ灯｜戦国アクションRPG"
    games = json.loads((root / "games.json").read_text())["games"]
    assert [g["title"] for g in games if g["path"] == "sengoku.html"] == [title]
    urls = ET.parse(root / "sitemap.xml").findall(".//{*}loc")
    assert sum(u.text == "https://digilog-jp.com/sengoku.html" for u in urls) == 1
    page = browser.new_page(viewport=dict(width=360, height=640))
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.route(
        "**/*",
        lambda route: route.fulfill(body="", content_type="application/javascript"),
    )
    page.route(
        "http://localhost/", lambda route: route.fulfill(path=root / "index.html")
    )
    page.goto("http://localhost/")
    card = page.locator('a[href="sengoku.html"]')
    assert card.count() == 1 and card.is_visible() and title in card.inner_text()
    for genre in ("intuition", "puzzle", "maze", "all"):
        page.locator(f'.genre-tab[data-genre="{genre}"]').click(timeout=3000)
        assert (
            page.locator(".genre-tab[aria-selected=true]").get_attribute("data-genre")
            == genre
        )
        assert card.is_visible() == (genre == "all")
        for name in ("maze", "puzzle"):
            assert page.locator(f".portal-{name}").is_visible() == (
                genre in ("all", name)
            )
    assert not errors, errors
    page.close()


def run(browser, w, h):
    page = browser.new_page(viewport=dict(width=w, height=h), has_touch=w < 500)
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
    # Drive the real animation callback with a virtual clock.
    page.add_init_script(
        """window.requestAnimationFrame=fn=>window.nextFrame=fn;
    window.tick=n=>{window.clock??=performance.now();for(let j=0;j<n*6;j++)nextFrame(clock+=1000/60)}"""
    )
    writes = []

    def mock_external(route):
        req = route.request
        if "firestore.googleapis.com" in req.url:
            assert "/plays/sengoku?" in req.url
            if req.method == "PATCH":
                writes.append(req.post_data_json["fields"]["count"]["integerValue"])
            route.fulfill(
                json={"fields": {"count": {"integerValue": "7"}}},
                headers={"Access-Control-Allow-Origin": "*"},
            )
        else:
            route.fulfill(body="", content_type="application/javascript")

    page.route("**/*", mock_external)
    page.route(
        "http://localhost/",
        lambda route: route.fulfill(path=Path(__file__).with_name("sengoku.html")),
    )
    page.goto("http://localhost/")
    assert not errors, errors
    page.evaluate(
        "window.paint=draw;let frames=0;draw=()=>{if(frames++%60===0)paint()};0"
    )

    def check_buttons():
        assert page.evaluate(
            """[...document.querySelectorAll('button')]
          .filter(el=>el.offsetHeight).every(el=>el.getBoundingClientRect().height>=44)"""
        )
        assert page.evaluate("""()=>{
          const a=document.querySelector('main').getBoundingClientRect()
          const b=document.querySelector('#dnav').getBoundingClientRect()
          return a.bottom<=b.top || a.right<=b.left
        }""")

    def press(name):
        check_buttons()
        el = page.get_by_role("button", name=name, exact=True)
        el.wait_for(timeout=2000)
        if w < 500:
            el.tap(timeout=2000)
        else:
            el.click(timeout=2000)

    assert page.evaluate(
        """[...document.scripts].filter(s=>s.src).map(s=>new URL(s.src).hostname)"""
    ) == ["www.googletagmanager.com", "pagead2.googlesyndication.com"]
    page.locator("#dnavShare").click()
    check_buttons()
    page.keyboard.press("Escape")
    page.locator("input").fill("灯太")
    press("はじめから")
    press("出陣　幽城へ")
    check_buttons()
    page.evaluate("tick(1)")
    if w < 500:
        client = page.context.new_cdp_session(page)
        r = page.locator("#stick").bounding_box()
        for x, y, ticks in [(0.15, 0.5, 9), (0.5, 0.15, 6)]:
            client.send(
                "Input.dispatchTouchEvent",
                dict(
                    type="touchStart",
                    touchPoints=[
                        dict(x=r["x"] + r["width"] * x, y=r["y"] + r["height"] * y)
                    ],
                ),
            )
            page.evaluate(f"tick({ticks})")
            client.send(
                "Input.dispatchTouchEvent", dict(type="touchEnd", touchPoints=[])
            )
    else:
        page.keyboard.down("a")
        page.evaluate("tick(9)")
        page.keyboard.up("a")
        page.keyboard.down("w")
        page.evaluate("tick(6)")
        page.keyboard.up("w")
    assert page.evaluate(
        "b.enemies.map(e=>Math.ceil(e.hp/power())).every(n=>n>=5&&n<=7)"
    )
    page.keyboard.down("j")
    page.evaluate("tick(155)")
    page.keyboard.up("j")
    page.evaluate("tick(1200)")
    assert page.evaluate("!playing && p.money>=50 && p.owned===1 && p.xp>0")
    press("装備変更")
    press("業物　攻撃 15")
    press("鍛冶　金 40")
    press("再出陣")
    page.keyboard.down("d")
    x = page.evaluate("b.x")
    walk = page.evaluate("tick(1);b.x") - x
    page.keyboard.down("k")
    dash = page.evaluate("tick(1);b.x") - x - walk
    assert dash > walk * 2
    page.keyboard.up("k")
    page.keyboard.up("d")
    page.evaluate("tick(34)")
    saved = page.evaluate("JSON.stringify(p)")
    page.reload()
    page.evaluate(
        "window.paint=draw;let frames=0;draw=()=>{if(frames++%60===0)paint()};0"
    )
    press("続きから")
    assert saved == page.evaluate("JSON.stringify(p)")
    if w < 500:
        points = []
        for selector in ["#hit", "#art"]:
            r = page.locator(selector).bounding_box()
            points.append(dict(x=r["x"] + r["width"] / 2, y=r["y"] + r["height"] / 2))
        client.send(
            "Input.dispatchTouchEvent", dict(type="touchStart", touchPoints=points)
        )
    else:
        page.keyboard.down("j")
        page.keyboard.down("l")
    result = page.evaluate("""()=>{
    let seen=new Set(),n=0
    for(;playing&&n<3500;n++){
      seen.add(b.area)
      if(b.enemies.some(e=>e.type===2)&&!seen.has('boss')){
        seen.add('boss')
        paint()
        const pixel=y=>ctx.getImageData(240,y*2,1,1).data[0]
        if(pixel(82)!==240 || pixel(72)!==17)throw Error('Boss HUD')
      }
      let dodge=b.enemies.some(e=>e.wind>0&&e.wind<.27)
      window.dispatchEvent(new KeyboardEvent(dodge?'keydown':'keyup',{code:'KeyK'}))
      tick(1)
    }
    return [[...seen],n/10,ui.innerText,p.hp,p.lv]
    }""")
    print(w, h, walk, dash, result, errors, flush=True)
    assert writes == ["8"], writes
    assert 180 <= result[1] <= 300
    assert result[0] == [0, 1, 2, "boss"] and "落城" in result[2] and not errors
    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
    page.close()


if __name__ == "__main__":
    with sync_playwright() as pw:
        browser = pw.chromium.launch(
            executable_path=which("chromium"), args=["--no-sandbox"]
        )
        check_index(browser)
        for size in [(360, 640), (360, 740), (390, 844), (430, 932), (1366, 768)]:
            run(browser, *size)
        browser.close()
