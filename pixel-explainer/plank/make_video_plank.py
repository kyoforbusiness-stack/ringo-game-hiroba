#!/usr/bin/env python3
"""ドット絵科学解説ショート「プランクで体が板になる仕組み」生成スクリプト
使い方:  python3 make_video_plank.py --font NotoSansJP_700Bold.ttf [--out DIR] [--stills 秒,秒]
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
from parts import *

def plank(f, x, g, h, sag=0., **k):
    """ひじをつく姿勢。sag=腰の落ち具合。(x,g)=腰のx・床のy"""
    B = BODY; a = 1.42 - .34 * sag; y = g + (math.cos(a) * (B['shoulder'] - B['hip'] - .02) - B['upper'] - .03) * h             # ひじとつま先が床につく高さと角度を解く
    q = -math.acos(clamp((g - .062 * h - y) / ((B['hip'] - .04) * h), -.5, .5)); return figure(f, x, y, h, a, ((q, q),) * 2, ((.02, 1.5),) * 2, neck=-.45 + .2 * sag, **k)

def draw(sc, t, u, fonts):
    id = sc['id']; f = Frame('wall', fonts); br = sway(u)
    if id == 'title':
        floor(f, 380); f.rect(8, 376, 262, 384, 'purp', 'dark'); plank(f, 136, 372 + .6 * br, 262, 0)
        if u > 1: f.line([(20, 300), (232, 268)], 'yel', 3); f.text(120, 250, 'ピーン', 18, 'yel', 'mm', 'dark')
        return title(f, sc, u)
    if id == 'sag':
        floor(f, 246); f.rect(8, 242, 262, 250, 'purp', 'dark'); s = seg(u, 1, 2) * (1 - seg(u, 4, 4.6)); plank(f, 136, 238, 250, s, mouth='sad' if s > .5 else None)
        if 1 < u < 4: arrow(f, 130, 146 + 4 * osc(u, 5), 1, 2); big(f, 'だらん', 196, 122, 'pink')
        if u >= 4.6: big(f, 'グッ！', 196, 122)
        cap(f, '体の真ん中が、いちばん曲がりやすい', y=300, s=12.5) if u > 1.6 else None
    elif id == 'ring':
        q = seg(u, 1.4, 3) * (.9 + .1 * osc(u, 6)); f.rect(0, TOP, W, BOT, 'night'); x, y = 135, 200; a, b = 94 - 12 * q, 70 - 9 * q; th = 14 + 7 * q; c = 'red' if q > .5 else 'musc'
        ell(f, x, y, a + 8, b + 8, 'skin'); ell(f, x, y, a, b, c); ell(f, x, y, a - th, b - th, 'stom')                                        # おなかの輪切り
        for i in range(24): p = i / 24 * math.tau; f.line([(x + math.cos(p) * (a - 2), y + math.sin(p) * (b - 2)), (x + math.cos(p) * (a - th + 2), y + math.sin(p) * (b - th + 2))], 'dred')
        f.circ(x, y + b - th - 6, 15, 'bone', 'dark'); f.circ(x, y + b - th - 6, 5, 'dbone'); f.rect(x - 3, y + b - th + 6, x + 3, y + b - 2, 'bone', 'dark')
        f.text(x, y - 14, 'おなかの中', 12.5, 'dark', 'mm')
        if q > .3: [arrow(f, x + math.cos(p) * (a + 18), y + math.sin(p) * (b + 18), d) for p, d in ((0, 2), (math.pi, 0), (-math.pi / 2, 1), (math.pi / 2, 3))]
        tag(f, 'おなかの輪切り図'); [f.text(X, Y, s, 13, 'yel', 'mm', chip=True) for w_, X, Y, s in ((2.2, 135, 104, '前'), (2.7, 24, 172, '横'), (2.7, 246, 172, '横'), (3.2, 135, 306, '後ろ')) if u > w_]
        if u > 4: cap(f, 'ぐるりと一周、同時に')
    elif id == 'iap':
        f.rect(0, TOP, W, BOT, 'night'); q = seg(u, 1.2, 3); x, y0, y1 = 104, 110, 296; w = 58 - 6 * q
        f.poly([(x - w, y0), (x + w, y0), (x + w - 4 + 6 * q, 203), (x + w, y1), (x - w, y1), (x - w + 4 - 6 * q, 203)], 'stom' if q < .5 else 'lmus', 'dark'); [f.line([(x + s * w, y0), (x + s * (w - 4 + 6 * q), 203), (x + s * w, y1)], 'red', 4 + 4 * q) for s in (-1, 1)]
        ell(f, x, y0, w, 12, 'musc'); ell(f, x, y1, w, 12, 'musc'); bend = 7 * (1 - q) * math.sin(u * 3)
        for i in range(7): Y = 124 + 26 * i; X = x + 30 + bend * math.sin(i / 6 * math.pi); rrect(f, X - 11, Y - 9, X + 11, Y + 9, 3, 'bone')
        if q > .4: [arrow(f, x - 14 + 22 * dx, 203 + 46 * dy, d, 1 + .2 * osc(u, 5)) for dx, dy, d in ((-1, 0, 2), (0, -1, 3), (0, 1, 1), (.6, 0, 0))]
        tag(f, '横から見た、おなかの筒'); label(f, 178, 150, '背骨', (x + 42, 170), 'white', frm=(186, 162)); label(f, 178, 236, '中の圧力', (x + 8, 206), 'yel', frm=(190, 236)) if u > 1.6 else None
        if u > 3.4: cap(f, '押し合って、ぐらつかない')
    elif id == 'shake':
        floor(f, 246); f.rect(8, 242, 262, 250, 'purp', 'dark'); k = seg(u, .5, 5); j = (1 + 2 * k) * math.sin(u * 47) * k; plank(f, 124 + j * .6, 238 + j * .5, 236, .5 * seg(u, 4.6, 5.4), mouth='sad' if k > .5 else None)
        [drop(f, 206 + 9 * i, 170 + (u * 40 + i * 13) % 40, 3) for i in range(3)] if k > .4 else None
        if u > 1.2: big(f, 'ぷるぷる', 80, 130, 'white')
        f.text(135, 276, '出せる力', 12.5, 'white', 'mm', chip=True); f.rect(40, 292, 230, 308, 'dark', 'white'); f.rect(42, 294, 42 + 186 * (1 - .75 * k), 306, 'yel' if k < .7 else 'red')
        if u > 5: cap(f, '腰が落ちてきたら、休む合図')
    elif id == 'breath':
        halves(f); q = osc(u, 2.2)
        for i, x in enumerate((67, 203)):
            face(f, x, 132, 32, ('bad', 'ok')[i]); f.text(x, 78, ('息を止める', '息を続ける')[i], 14, ('pink', 'yel')[i], 'mm', chip=True); r = (.25 + .6 * seg(u, .8, 3)) if i == 0 else .35 + .05 * q
            f.text(x, 194, '血圧', 12.5, 'white', 'mm'); globals()['tank'](f, x, 306, 34, 94, r, 'red' if i == 0 and r > .6 else 'teal')
        [f.circ(67 + s * 19, 148, 7 + 1.5 * q, 'pink') for s in (-1, 1)]; [f.line([(222 + 12 * k + 10 * q, 150 + 4 * j), (232 + 12 * k + 10 * q, 150 + 5 * j)], 'cyan', 2) for j in (-1, 0, 1) for k in (0, 1)]
        if u > 3: cap(f, '高さはイメージ', y=334, c='white', s=11.5)
    elif id == 'end':
        tips(f, u, [(lambda X, Y: f.line([(X - 28, Y + 8), (X + 28, Y - 6)], 'yel', 6), '頭から足まで', 'まっすぐ'), (lambda X, Y: (face(f, X - 8, Y, 17), [f.line([(X + 13 + 4 * br, Y + 6 + 5 * j), (X + 24 + 4 * br, Y + 6 + 7 * j)], 'cyan', 2) for j in (-1, 0, 1)]), '息を', '続ける'),
            (lambda X, Y: clock(f, X, Y, 20, u * .1), '崩れる前に', '休む')]); floor(f, 322); f.rect(8, 318, 262, 326, 'purp', 'dark'); plank(f, 130, 314 + .5 * br, 232, 0); f.text(135, 200, 'きれいな形で', 15, 'white', 'mm', 'dark') if u > 3.4 else None
    return finish(f, sc, u)

def synth(tl, path): score(tl, path, 45, 1, 1.6, 22, [('title', 1, 'ding'), ('sag', 1, 'up', 64, 1, 48), ('sag', 4.2, 'thud'), ('ring', 1.4, 'up', 52, 1.6, 69), *[('ring', 2.2 + .5 * i, 'blip', 69 + 3 * i) for i in range(3)], ('iap', 1.2, 'up', 48, 1.8, 64), ('shake', .8, 'noise', 4, .4), ('breath', .8, 'up', 57, 2.2, 72), *[('end', .3 + i, 'blip', 69 + 3 * i) for i in range(3)]])

if __name__ == '__main__': run(HERE, 'timeline_plank.json', 'plank', draw, synth)
