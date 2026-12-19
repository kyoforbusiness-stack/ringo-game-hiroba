"""python test_sengoku.py (Playwright and Chromium)"""

from pathlib import Path
from shutil import which
from playwright.sync_api import sync_playwright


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
    page.route(
        "http://localhost/",
        lambda route: route.fulfill(path=Path(__file__).with_name("sengoku.html")),
    )
    page.goto("http://localhost/")
    page.evaluate(
        "const paint=draw;let frames=0;draw=()=>{if(frames++%60===0)paint()};0"
    )

    def press(name):
        el = page.get_by_role("button", name=name, exact=True)
        el.wait_for(timeout=2000)
        if w < 500:
            el.tap(timeout=2000)
        else:
            el.click(timeout=2000)

    page.locator("input").fill("灯太")
    press("はじめから")
    press("出陣　幽城へ")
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
    page.keyboard.down("j")
    page.evaluate("tick(155)")
    page.keyboard.up("j")
    page.evaluate("tick(1200)")
    assert page.evaluate("!playing && p.money>=50 && p.owned===1 && p.xp>0")
    press("装備変更")
    press("業物　攻撃 15")
    press("鍛冶　金 40")
    press("再出陣")
    page.evaluate("tick(36)")
    saved = page.evaluate("JSON.stringify(p)")
    page.reload()
    page.evaluate(
        "const paint=draw;let frames=0;draw=()=>{if(frames++%60===0)paint()};0"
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
      if(b.enemies.some(e=>e.type===2))seen.add('boss')
      let dodge=b.enemies.some(e=>e.wind>0&&e.wind<.27)
      window.dispatchEvent(new KeyboardEvent(dodge?'keydown':'keyup',{code:'KeyK'}))
      tick(1)
    }
    return [[...seen],n/10,ui.innerText,p.hp,p.lv]
    }""")
    print(w, result, errors, flush=True)
    assert 180 <= result[1] <= 300
    assert result[0] == [0, 1, 2, "boss"] and "落城" in result[2] and not errors
    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
    page.close()


if __name__ == "__main__":
    with sync_playwright() as pw:
        browser = pw.chromium.launch(
            executable_path=which("chromium"), args=["--no-sandbox"]
        )
        for size in [(360, 740), (390, 844), (430, 932), (1366, 768)]:
            run(browser, *size)
        browser.close()
