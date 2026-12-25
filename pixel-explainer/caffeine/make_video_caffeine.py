#!/usr/bin/env python3
"""ドット絵科学解説ショート「カフェインで力が出る理由」生成スクリプト
使い方:  python3 make_video_caffeine.py --font NotoSansJP_700Bold.ttf [--out DIR] [--stills 秒,秒]
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
from parts import *

def seat(f, x, y, s=1.): f.poly([(x - 20 * s, y - 14 * s), (x - 11 * s, y - 14 * s), (x - 11 * s, y - 2 * s), (x + 11 * s, y - 2 * s), (x + 11 * s, y - 14 * s), (x + 20 * s, y - 14 * s), (x + 20 * s, y + 12 * s), (x - 20 * s, y + 12 * s)], 'teal', 'dark')   # 受け皿
def ade(f, x, y, s=1.): f.rect(x - 9 * s, y - 2 * s, x + 9 * s, y + 9 * s, 'purp', 'dark'); f.circ(x, y - 7 * s, 8 * s, 'purp', 'dark'); f.line([(x - 3 * s, y - 10 * s), (x + 3 * s, y - 10 * s), (x - 3 * s, y - 4 * s), (x + 3 * s, y - 4 * s)], 'white')
def caf(f, x, y, s=1.): f.rect(x - 9 * s, y - 2 * s, x + 9 * s, y + 9 * s, 'org', 'dark'); f.rect(x - 8 * s, y - 14 * s, x + 8 * s, y - 2 * s, 'org', 'dark'); f.line([(x - 4 * s, y - 9 * s), (x + 4 * s, y - 9 * s)], 'white', 2)
def membrane(f, y=290): f.rect(0, y, W, BOT, 'stom'); f.line([(0, y), (W, y)], 'dark', 2); [seat(f, 45 + 60 * i, y, 1.1) for i in range(4)]

def draw(sc, t, u, fonts):
    id = sc['id']; f = Frame('wall', fonts); br = sway(u)
    if id == 'title':
        floor(f, 420); k = seg(u, 1, 1.8); P = stand(f, 92, 420, 236, ((-.1, .15), (.7 + .25 * k, 2.1 + .55 * k)), neck=-.1 * k); cup(f, P['hand'][0] + 10, P['hand'][1] - 4, .9, 'brown', u); f.circ(*P['hand'], 8, 'skin', 'dark')
        if u > 1.8: f.text(208, 332, 'シャキッ', 18, 'yel', 'mm', 'dark'); [f.line([(208 + 46 * math.cos(a), 332 + 24 * math.sin(a)), (208 + 56 * math.cos(a), 332 + 32 * math.sin(a))], 'yel', 2) for a in np.arange(10) * .628] if u % .6 < .3 else None
        return title(f, sc, u)
    if id == 'ade':
        f.rect(0, TOP, W, BOT, 'night'); k = seg(u, .6, 5); membrane(f); tag(f, '脳の細胞の表面'); face(f, 220, 112, 24, 'tired' if k > .6 else 'ok'); f.text(218, 150, '起きて、' + ('半日' if k > .5 else 'すぐ'), 12.5, 'white', 'mm', chip=True); sun(f, 186, 86, 7, u) if k < .5 else moon(f, 186, 86, 8)
        for i in range(12):
            s = .08 * i; 
            if k < s: continue
            p = seg(u, .6 + 4.4 * s, 2.2 + 4.4 * s)
            if i < 4: ade(f, lerp(20 + 50 * i, 45 + 60 * i, p), lerp(110, 278, p), 1.1)
            else: ade(f, 26 + 31 * (i - 4) % 170 + 4 * math.sin(u + i), 168 + 36 * ((i * 5) % 3) + 4 * math.sin(u * 1.5 + i * 2), .85)
        cap(f, 'たまるほど、眠くなる') if u > 4.4 else None
    elif id == 'block':
        f.rect(0, TOP, W, BOT, 'night'); membrane(f); cup(f, 230, 100, 1, 'brown', u); tag(f, 'カフェインが届くと')
        for i in range(4): p = seg(u, .8 + .5 * i, 1.7 + .5 * i); caf(f, lerp(212, 45 + 60 * i, p), lerp(104, 278, p), 1.1)
        for i in range(5): d = (u * .5 + i * .23) % 1; b = abs(math.sin(d * math.pi)); ade(f, 32 + 48 * i, 236 - 80 * b if u > 2.2 else 150 + 20 * (i % 2) + 4 * br, .95)
        if u > 3.2: cap(f, '眠気の合図は、すわれない')
    elif id == 'power':
        track(f, 322, u); k = seg(u, 1.2, 3); runner(f, 80, 324, 190, u * (7 + 2 * k), mouth=None if k > .5 else 'sad')[3](); cup(f, 134, 94, .8, 'brown', u) if k > 0 else None; f.rect(168, 84, 262, 300, 'night', 'gray'); f.text(215, 98, 'きつさ', 14, 'white', 'mm'); tank(f, 215, 262, 40, 142, .85 - .27 * k, 'red' if k < .5 else 'org'); f.text(215, 282, '少し下がる' if k > .5 else 'ハァハァ', 13, 'yel' if k > .5 else 'white', 'mm')
    elif id == 'gone':
        f.rect(0, TOP, W, BOT, 'night'); membrane(f); k = seg(u, 2.2, 3.4); tag(f, 'カフェインが減ると'); face(f, 230, 96, 22, 'tired' if k > .7 else 'ok')
        for i in range(4):
            q = seg(u, 1 + .3 * i, 2 + .3 * i); caf(f, 45 + 60 * i, 278 - 110 * q, 1.1) if q < .95 else None
        for i in range(12): x0, y0 = 24 + 32 * (i % 6) + 4 * br, 118 + 34 * (i // 6); q = seg(u, 2.2 + .12 * i, 2.9 + .12 * i); ade(f, lerp(x0, 45 + 60 * (i % 4), q), lerp(y0, 278 - 24 * (i // 4), q), 1.1 if i < 4 else .95)
        big(f, 'ドッ', 226, 146, 'pink', 18) if k > .6 else None; cap(f, '疲れは、休んで取るしかない') if u > 4.4 else None
    elif id == 'sleep':
        split(f, 'night', 'night'); f.rect(0, MID - 1, W, MID + 1, 'yel'); cup(f, 34, 130, 1, 'brown', u); f.text(34, 170, '夕方', 13, 'white', 'mm', chip=True); graph(f, 76, 84, 252, 190, [lambda k: .92 * .5 ** (k * 2.1)], seg(u, .5, 3), ('org',)); f.text(172, 76, '体に残るカフェイン', 12.5, 'org', 'mm', chip=True); moon(f, 226, 100, 9); f.text(232, 202, '夜ふけ', 11.5, 'white', 'mm')
        bed(f, 20, 150, 296, 'blue', 'open'); face(f, 38, 273, 11, 'wow') if u > 1.5 else None; clock(f, 210, 266, 28, u * .3); f.text(210, 308, 'なかなか深く', 12.5, 'white', 'mm', chip=True); f.text(210, 328, '眠れない', 13.5, 'yel', 'mm', chip=True)
    elif id == 'end':
        floor(f, 326); tips(f, u, [(lambda X, Y: (cup(f, X - 3, Y + 4, 1, 'brown', u),), '少なめから', 'ためす'), (lambda X, Y: (clock(f, X, Y, 20, .1 * u),), '運動の', '少し前に'), (lambda X, Y: (moon(f, X, Y, 15), f.line([(X - 22, Y - 20), (X + 22, Y + 20)], 'red', 4)), '夕方からは', 'ひかえる')])
        q = osc(u, 2.4); P = stand(f, 135, 326, 138, ((.05, .3 + 2 * q), (.08, .3 + 2 * q))); dumbbell(f, *P['hand'], .75); f.circ(*P['hand'], 5, 'skin', 'dark')
    return finish(f, sc, u)

def synth(tl, path): score(tl, path, 50, 3, 1.35, 34, [('title', 1.8, 'ding'), *[('ade', .8 + .4 * i, 'blip', 60 - i) for i in range(9)], *[('block', 1.7 + .5 * i, 'blip', 72 + 2 * i) for i in range(4)], ('power', 1.2, 'up', 55, 1.8, 72), ('gone', 1, 'up', 67, 1.6, 50), ('gone', 3, 'thud'), ('sleep', .5, 'up', 69, 2.4, 50), *[('end', .3 + i, 'blip', 72 + 3 * i) for i in range(3)]])

if __name__ == '__main__': run(HERE, 'timeline_caffeine.json', 'caffeine', draw, synth)
