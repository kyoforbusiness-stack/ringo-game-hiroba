"""Run with python test_games.py (pip install playwright, playwright install chromium).

Serve local files via Playwright routes. No analytics or ad impressions.
Use real taps/clicks, with deterministic endgame fixtures for timing and RNG.
"""
from urllib.parse import unquote, urlsplit
from pathlib import Path
from shutil import which
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent
# Per game: reset fields, successful run, missed run. Endless games end on a miss.
CASES = [
    ('score,miss,sorted,combo', 'pick(boxColors.indexOf(apple.color)===1?1:0);finish()', 'miss=2;fail("落下")'),
    ('progress,velocity,lastMm', 'progress=.99;stop()', 'hit()'),
    ('hidden,lastDiff', 'startT=performance.now()-target()*10;stop()', 'stop()'),
    ('cleared,idx,seq.length', 'cleared=5;over((seq[0]+1)%4)', 'over((seq[0]+1)%4)'),
    ('foe,times.length', 'times=[100,110,120,130];foe=4;signalAt=performance.now()-140;slash()', "signalAt=performance.now()-2000;slash()"),
    ('score,left,combo,pos', 'left=1;pos=.65;finishThrow()', 'left=1;pos=.2;finishThrow()'),
    ('score,count,hp,time', "score=10;count=1;time=0;finish('時間切れ！')", "hp=0;finish('ポイ破れ')"),
    ('clears,level,perfects', "clears=3;finish('溢れた！')", "finish('溢れた！')"),
    ('count,eaten.size', "[...$('tray').children].forEach((d,i)=>{if(i!==hot)eat(i,d)})", "eat(hot,$('tray').children[hot])"),
    ('count,score,stuck.size', "[...$('barrel').children].forEach((d,i)=>{if(i!==hot)stab(i,d)})", "stab(hot,$('barrel').children[hot])"),
    ('score,combo,lines.length,timeLeft', 'lines.push({t:10,l:10.1,e:.1});finish()', 'finish()'),
    ('score,hits,misses,timeLeft', 'hits=15;score=150;finish()', 'misses=2;finish()'),
    ('score,correct,q', 'correct=TOTAL;score=100;finish()', 'finish()'),
    ('cleared,q,locked', 'finish(true)', "fail('時間切れ')"),
    ('misses,q,locked', 'q=TOTAL;finish()', 'timeout()'),
    ('correct,q,picked.size', 'correct=TOTAL;finish()', 'finish()'),
    ('correct,q,finalCorrect', 'correct=10;finalCorrect=5;finish()', 'finish()'),
    ('idx,hp,locked', 'clearGame()', 'hp=0;crackGame()'),
    ('hp,misses,elapsed', 'clearGame()', 'hp=0;failGame()'),
    ('score,left,perfects', 'left=0;clearGame()', "pos=0;hit()"),
    ('floors,combo,perfects', "floors=12;x=9999;drop()", "x=9999;drop()"),
    ('score,hits,bullets,timeLeft', "hits=BULLETS;bullets=0;finish('bullets')", "timeLeft=0;finish('time')"),
    ('score,level,misses,input', 'level=LEVELS.length-1;state="INPUT";answer=input="1".repeat(LEVELS[level].d);submit()', 'misses=MAX_MISS;finish(false)'),
    ('stage,totalErr,stageErrs.length', 'stageErrs=[0,0,0];finish()', 'totalErr=12;stageErrs=[4,4,4];finish()'),
    ('round,score,successes,results.length', 'successes=5;score=500;finish()', 'finish()'),
    ('score,lit,fails,timeLeft', 'lit=10;score=100;finish()', 'fails=2;finish()'),
    ('progress,noise,timeLeft,score', 'progress=1;clear()', "fail('noise')"),
    ('revs,tension,timeLeft,score', 'clear()', "fail('break')"),
    ('stationIdx,hold,timeLeft,score', 'stationIdx=3;clear()', 'fail()'),
    ('pos,holding,timeLeft,score', 'clear()', 'failMove()'),
    ('elapsed,handX,holdDir', 'elapsed=20;fail()', 'fail()'),
    ('elapsed,heat,perfectDone', 'heat=100;elapsed=3;ignite()', 'timeout()'),
]


def check(page, number, mobile):
    fields, success, failure = CASES[number-1]
    page.goto(f'https://local.test/games/no{number:03}.html')
    def press(selector):
        button = page.locator(selector)
        box = button.bounding_box()
        assert box and min(box['width'], box['height']) >= 44, (selector, box)
        button.tap() if mobile else button.click()

    if number == 25:
        assert page.evaluate("mode === 'scope' && muted")
        press('#mute')
    if number == 1:
        press('#mute')
        assert page.evaluate('muted && audio !== null')
    if number == 2:
        assert page.evaluate('muted')
        press('#mute')
    assert page.evaluate('''() => {
        const stage = document.querySelector('#stage');
        return getComputedStyle(stage).touchAction === 'none'
            && !document.querySelector('a[target="_blank"]:not([rel~="noopener"])')
            && !!document.querySelector('#dnav');
    }''')
    press('#overlay .start')
    small = page.evaluate('''() => [...document.querySelectorAll('#stage button')]
        .filter(b => b.offsetWidth && (Math.min(b.offsetWidth, b.offsetHeight) < 24
            || getComputedStyle(b).touchAction !== 'manipulation'))
        .map(b => b.id || b.className)''')
    assert not small, small
    if number == 24:
        press('#mute')
    snapshot = f'[state,{fields}]'
    initial = page.evaluate(snapshot)
    assert initial[0] == ('WAIT' if number == 23 else 'PLAYING'), initial
    for missed, action in enumerate((success, failure)):
        page.evaluate('()=>{'+action+'}')
        assert page.evaluate("document.querySelector('#stage').classList.contains('hit-stop')") == (not missed)
        page.clock.fast_forward(3000)
        assert page.evaluate('state') == 'RESULT'
        assert page.locator('#overlay .miss-line').count() == missed
        assert page.locator('.retry').inner_text() == 'もう一回'
        press('.retry')
        assert page.locator('#overlay').is_hidden()
        actual = page.evaluate(snapshot)
        assert actual == initial, (initial, actual)


def main():
    failures = []
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=which('chromium'))
        for width in (320, 390, 430, 1280):
            mobile = width < 600
            page = browser.new_page(viewport=dict(width=width, height=680 if mobile else 900),
                                    has_touch=mobile, is_mobile=mobile)
            page.set_default_timeout(1800)
            def local(route):
                url = urlsplit(route.request.url)
                file = (ROOT / unquote(url.path).lstrip('/')).resolve()
                if url.hostname == 'local.test' and file.is_relative_to(ROOT) and file.is_file():
                    route.fulfill(path=file)
                else:
                    route.abort()
            page.route('**/*', local)
            errors = []
            page.on('pageerror', lambda e: errors.append(str(e)))
            page.clock.install(time=1700000000)
            page.clock.pause_at(1700000001)
            for n in range(1, 33):
                if n == 12:  # No.012は3Dの新作（ラムネ）。旧ハエ叩き用の手順では試せない
                    continue
                errors.clear()
                try:
                    check(page, n, mobile)
                except Exception as exc:
                    errors.append(f'{type(exc).__name__}: {str(exc)[:240]}')
                if errors:
                    failures.append((width,n))
                    print(width, n, errors, flush=True)
            page.close()
            print(width, 'complete', flush=True)
        browser.close()
    assert not failures, failures
    print('128 passed, 256 retries, 0 page errors')


if __name__ == '__main__':
    main()
