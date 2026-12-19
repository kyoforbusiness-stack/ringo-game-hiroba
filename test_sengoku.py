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


def run(browser, w, h, images):
    page = browser.new_page(viewport=dict(width=w, height=h), has_touch=w < 500)
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
    # Drive the real animation callback with a virtual clock.
    page.add_init_script(
        """let seed=321; Math.random=()=>((seed=Math.imul(seed,1664525)+1013904223>>>0)/4294967296);
    window.requestAnimationFrame=fn=>window.nextFrame=fn;
    window.tick=n=>{window.clock??=performance.now();for(let j=0;j<n*6;j++)nextFrame(clock+=1000/60)}"""
    )
    writes = []
    def mock_external(route):
        req = route.request
        if "/games/assets-sengoku/" in req.url:
            if images:
                route.fulfill(path=Path(__file__).parent / "games/assets-sengoku" / req.url.split("/")[-1])
            else:
                route.fulfill(body=b"", content_type="image/png")
        elif "firestore.googleapis.com" in req.url:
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
    assert page.evaluate("sprites.size") == (21 if images else 0)
    if images:
        assert page.evaluate("""()=>{
          const calls = [], original = ctx.drawImage
          ctx.drawImage = function(image, ...args) {
            if (image.src.includes("samurai-"))
              calls.push([image.src.split("/").pop(), Math.sign(ctx.getTransform().a), args[2], ctx.filter])
            original.call(this, image, ...args)
          }
          paint()
          dx = -1
          tick(1)
          dx = 0
          for (let i=0; i<5; i++) {
            b.hit = .43 * (1 - (i + .5)/5)
            paint()
          }
          b.hit = 0
          paint()
          const hero = calls.splice(0)
          const boss = {type:2, x:200, y:250, wind:0, stun:0}
          b.enemies.push(boss)
          for (const stun of [0, .13, .05, 0]) {
            boss.stun = stun
            paint()
          }
          b.enemies.pop()
          ctx.drawImage = original
          return calls.length === 8 && calls[0][3].includes('hue-rotate') &&
            calls.every((call,i)=>i%2 || call[3] === calls[0][3]) &&
            hero.every(call=>call[2] === 96 && call[3].includes('brightness')) &&
            hero[0][0] === 'samurai-front-idle-f01.png' &&
            hero.slice(-6).every(([name, sign], i) =>
              name === 'samurai-angle-' + poses[(i+1)%6] + '.png' && sign === 1)
        }""")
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
        "b.enemies.length>=4 && b.enemies.length<=6 && b.enemies.every(e=>e.hp>2*power())"
    )
    page.keyboard.down("j")
    page.keyboard.down("l")
    page.evaluate("tick(45)")
    page.keyboard.up("j")
    page.keyboard.up("l")
    money, xp = page.evaluate("[p.money,p.xp]")
    page.evaluate("tick(1200)")
    assert page.evaluate("!playing && p.defeated && p.potions===2")
    assert xp > 0 and page.evaluate("[p.money,p.xp]") == [money-money//5,xp]
    assert "討伐" in page.locator("footer").inner_text()
    assert page.evaluate("!b.chest")
    press("再出陣")
    assert page.evaluate("b.chest && boxes[b.box] !== undefined")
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
    resume = page.locator("footer button").first.inner_text()
    assert all(t in resume for t in ["続きから", "Lv.", "金", "大手門"])
    press(resume)
    assert saved == page.evaluate("JSON.stringify(p)")
    press("揺 入")
    press("音 入")
    assert page.evaluate("!p.shake && p.muted && audio !== undefined")
    press("音 切")
    page.evaluate("p.hp-=20")
    press("薬 2")
    assert page.evaluate("p.potions===1 && p.hp===maxHP()")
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
    let seen=new Set(),n=0,types=new Set(),phases=new Set()
    let rooms=new Set(), elite=false, side=false
    for(;n<10000;n++){
      if(!playing){
        if(!p.battle?.pending)break
        $("footer button").click()
      }
      rooms.add(b.room)
      elite ||= b.enemies.some(e=>e.elite)
      side ||= !!b.side
      keys.add('KeyJ')
      keys.add('KeyL')
      seen.add(b.area)
      for(const e of b.enemies){
        types.add(e.type)
        if(e.phase)phases.add(e.phase)
      }
      if(b.enemies.some(e=>e.type===2)&&!seen.has('boss')){
        seen.add('boss')
        paint()
        const pixel=y=>ctx.getImageData(240,y*2,1,1).data[0]
        if(pixel(82)!==240 || pixel(72)!==17)throw Error('Boss HUD')
      }
      const target=cleared() ? (!side && p.lv>=3 ? {x:380,y:370} : {x:200,y:151})
        : b.enemies.find(e=>e.type===3)||b.enemies[0];
      dx=dy=0;
      if(target&&distance(target,b)>(cleared()?5:46)){dx=target.x-b.x;dy=target.y-b.y}
      if(p.hp<maxHP()*.45)$("#heal").click()
      let dodge=b.enemies.some(e=>e.wind>0&&e.wind<.3||e.aoe<.3)
      window.dispatchEvent(new KeyboardEvent(dodge?'keydown':'keyup',{code:'KeyK'}))
      tick(1)
    }
    if(!elite||!side||rooms.size!==3)throw Error("route "+[elite,side,rooms.size,ui.innerText])
    if(!types.has(3)||!types.has(4)||phases.size!==2)throw Error("AI coverage "+[...types,...phases,ui.innerText])
    return [[...seen],n/10,ui.innerText,p.hp,p.lv]
    }""")
    print(w, h, walk, dash, result, errors, flush=True)
    assert writes == ["8"], writes
    assert 180 <= result[1] <= 300
    assert result[0] == [0, 1, 2, "boss"] and "落城" in result[2] and not errors
    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
    press("灯ノ里へ")
    press("依頼板・行商人")
    message = page.locator("footer p")
    assert message.inner_text() == "依頼は出陣ごとに積み上がる。"
    press("売る")
    press("戻る")
    assert message.inner_text() == "依頼は出陣ごとに積み上がる。"
    assert not errors, errors
    if w == 360 and h == 640:
        press("幽将 1/1　受取 金100")
        press("買う　武器・大業物　金 60")
        press("戻る")
        press("装備変更")
        press("武器・防具・お守り")
        page.locator("button.detail").first.tap()
        press("鍛冶　付与を振り直す　金 60")
        assert page.evaluate("p.bag.some(g=>g.on && g.slot===0)")
        page.reload()
        press("記録の書き出し・読み込み")
        press("書き出し")
        code = page.locator("textarea").input_value()
        original = page.evaluate("localStorage[key]")
        for invalid in ["%", "e30=", page.evaluate("btoa(JSON.stringify({...p,name:'x',message:'',bag:[{}]}))")]:
            page.locator("textarea").fill(invalid)
            press("読み込み")
            assert "読めない" in page.locator("#status").inner_text()
            assert original == page.evaluate("localStorage[key]")
        page.locator("textarea").fill(code)
        page.once("dialog", lambda dialog: dialog.accept())
        press("読み込み")
        assert original == page.evaluate("localStorage[key]")

        legacy = dict(name="還り人", lv=4, hp=85, money=73, xp=20,
                      weapon=1, owned=2, forge=2)
        for battle in [None, dict(area=1, wave=1, x=200, y=390, delay=2,
                 hit=-1, roll=-2, art=3, safe=0, flash=0, chest=True,
                 time=4, msg="", notice=-1,
                 enemies=[dict(type=1, hp=41, max=71, x=210, y=350, wait=0, wind=.5)])]:
            page.evaluate("v=>localStorage[key]=JSON.stringify(v)", dict(legacy,battle=battle))
            page.reload()
            page.get_by_role("button", name="続きから").tap()
            assert page.evaluate("power()===22 && p.hp===85 && p.money===73 && p.potions===3")
            assert page.evaluate("playing") == bool(battle)
            if battle:
                assert page.evaluate("b.area===1 && b.enemies[0].hp===41")
                page.evaluate("tick(10)")
        # Isolate timers and economy from the combat bot's positioning.
        assert page.evaluate("""()=>{
          start(2)
          b.wave=7
          spawn()
          const boss=b.enemies[0]
          boss.x=b.x
          boss.y=b.y
          boss.wait=20
          const hp=p.hp
          for(let i=0;i<79;i++)think(boss,.1)
          if(p.hp!==hp||boss.hp!==750)return false
          think(boss,.11)
          if(p.hp!==hp-28||boss.aoe<7.9)return false
          $("#heal").click()
          if(p.hp!==hp-28+Math.round(maxHP()*.35))return false
          p.money=100
          p.battle=null
          town()
          return true
        }""")
        page.get_by_role("button", name="回復 金20").tap()
        assert page.evaluate("p.money===80 && p.hp===maxHP()")
        press("依頼板・行商人")
        press("薬 2個　買う 金40")
        assert page.evaluate("p.money===40 && p.potions===3")
        assert not errors, errors
    page.close()


if __name__ == "__main__":
    with sync_playwright() as pw:
        browser = pw.chromium.launch(
            executable_path=which("chromium"), args=["--no-sandbox"]
        )
        check_index(browser)
        for size in [(360, 640), (360, 740), (390, 844), (430, 932), (1366, 768)]:
            for images in (False, True):
                run(browser, *size, images)
        browser.close()
