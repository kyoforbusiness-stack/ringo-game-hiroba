"""python test_maze.py (requires Playwright and Chromium)."""
from collections import deque
from pathlib import Path
from shutil import which

from playwright.sync_api import sync_playwright


def shortest(cells):
    assert len(cells) == 225
    start, = [i for i, c in enumerate(cells) if 'cell--start' in c]
    goal, = [i for i, c in enumerate(cells) if 'cell--goal' in c]
    queue = deque([(start, [])])
    seen = {start}
    while queue:
        pos, route = queue.popleft()
        if pos == goal:
            return route
        for delta, key in [(15, 'Down'), (-15, 'Up'), (1, 'Right'), (-1, 'Left')]:
            nxt = pos + delta
            if not 0 <= nxt < 225 or (abs(delta) == 1 and pos // 15 != nxt // 15):
                continue
            if nxt not in seen and 'cell--wall' not in cells[nxt]:
                seen.add(nxt)
                queue.append((nxt, route + ['Arrow' + key]))
    raise AssertionError('Unreachable goal')


def check(page):
    # Keep analytics, ads and the live play counter offline.
    page.route('**/*', lambda route: route.abort())
    page.set_content(Path(__file__).with_name('maze.html').read_text(encoding='utf8'))
    for width, height in [(320, 568), (360, 640), (375, 667), (390, 844)]:
        page.set_viewport_size(dict(width=width, height=height))
        controls = page.locator('.controls').bounding_box()
        nav = page.locator('#dnav').bounding_box()
        board = page.locator('.board-wrap').bounding_box()
        print(width, height, board['width'], nav['y'] - controls['y'] - controls['height'])
        assert controls['y'] + controls['height'] <= nav['y']
        assert nav['x'] >= 0 and board['width'] >= 245
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')

    page.tap('[data-dir=left]')
    assert page.inner_text('#stat-steps') == '0'
    page.tap('.cell:nth-child(17)')
    assert page.inner_text('#stat-steps') == '1'
    page.tap('#btn-reset-top')
    session = page.context.new_cdp_session(page)

    def touch(kind, x=0, y=0):
        points = [] if kind == 'End' else [dict(x=x, y=y)]
        session.send('Input.dispatchTouchEvent', dict(type='touch' + kind, touchPoints=points))

    grid = page.locator('#maze-grid').bounding_box()
    x, y = grid['x'] + 60, grid['y'] + 60
    unit = grid['width'] / 15
    touch('Start', x, y)
    touch('Move', x, y + unit)
    touch('Move', x + 4 * unit, y + unit)
    touch('End')
    assert page.inner_text('#stat-steps') == '5'
    assert page.locator('.cell--visited').count() == 4
    btn = page.locator('[data-dir=down]').bounding_box()
    touch('Start', btn['x'] + 20, btn['y'] + 20)
    page.wait_for_function("document.querySelector('#stat-steps').textContent === '7'", timeout=2000)
    touch('End')
    page.tap('#btn-reset-top')

    for stage, expected in enumerate([70, 56, 72, 44, 54], 1):
        cells = page.locator('.cell').evaluate_all('els => els.map(e => e.className)')
        route = shortest(cells)
        assert len(route) == expected
        assert page.inner_text('#stat-optimal') == f'{expected}歩'
        for key in route:
            page.keyboard.press(key)
        assert page.is_visible('#clear-overlay')
        assert page.inner_text('#stat-steps') == str(expected)
        assert page.inner_text('#stat-best') == f'{expected}歩'
        page.tap('#btn-retry')
        # Follow the same route in a single touch gesture, including turns.
        pos = next(i for i, c in enumerate(cells) if 'cell--start' in c)

        def point(kind, index):
            row, col = divmod(index, 15)
            touch(kind, grid['x'] + (col + .5) * unit, grid['y'] + (row + .5) * unit)

        point('Start', pos)
        for key in route:
            pos += {'ArrowDown': 15, 'ArrowUp': -15, 'ArrowLeft': -1, 'ArrowRight': 1}[key]
            point('Move', pos)
        touch('End')
        assert page.inner_text('#stat-steps') == str(expected)
        assert page.is_visible('#clear-overlay')
        print(f'Stage {stage}: {expected} steps by keyboard and touch OK')
        if stage == 5:
            assert page.inner_text('#clear-title') == '全5面クリア！'
        btn = page.locator('#btn-next').bounding_box()
        touch('Start', btn['x'] + 20, btn['y'] + 20)
        touch('End')
        page.wait_for_selector('#clear-overlay', state='hidden', timeout=2000)
        assert page.inner_text('#stat-steps') == '0'
    assert page.inner_text('#stage-title').startswith('第1面')


if __name__ == '__main__':
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=which('chromium'))
        check(browser.new_page(is_mobile=True, has_touch=True))
        browser.close()
