#!/usr/bin/env python3
"""ドット絵科学解説ショート「クレアチンの働き」生成スクリプト
使い方:  python3 make_video_creatine.py --font NotoSansJP_700Bold.ttf [--out DIR] [--stills 秒,秒]
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
from parts import *

def battery(f, x, y, s, k, c='green'):
    f.rect(x - 6 * s, y - 32 * s, x + 6 * s, y - 27 * s, 'gray', 'dark'); f.rect(x - 15 * s, y - 27 * s, x + 15 * s, y + 27 * s, 'dark', 'white'); n = round(clamp(k) * 5)
    [f.rect(x - 11 * s, y + 22 * s - 9.6 * s * i - 7 * s, x + 11 * s, y + 22 * s - 9.6 * s * i, c if n > 1 else 'red') for i in range(n)]

def atp(f, x, y, s=1., n=3, gap=0.):
    f.rect(x - 24 * s, y - 9 * s, x - 6 * s, y + 9 * s, 'teal', 'dark'); [f.circ(x + 2 * s + 15 * s * i + (gap if i == 2 else 0), y, 7 * s, 'yel', 'dark') for i in range(n)]; f.line([(x - 6 * s, y), (x - 5 * s, y)], 'dark')

def curl(f, x, fy, h, u, w=2.2, **k):
    q = osc(u, w); P = stand(f, x, fy, h, ((.05, .3 + 2 * q), (.08, .3 + 2 * q)), **k); dumbbell(f, *P['hand'], h / 190); f.circ(*P['hand'], h * .034, 'skin', 'dark'); return P

def draw(sc, t, u, fonts):
    id = sc['id']; f = Frame('wall', fonts); br = sway(u); q = osc(u, 2.2)
    if id == 'title':
        floor(f, 420); curl(f, 92, 420, 236, u, 1.9, mouth='open'); battery(f, 205, 290, 1.5, .1 + .4 * osc(u, 3)); f.text(205, 216, 'あと一回！', 17, 'yel', 'mm', 'dark'); return title(f, sc, u)
    if id == 'atp':
        split(f); floor(f, 206); f.rect(0, MID, W, BOT, 'night'); f.rect(0, MID - 1, W, MID + 1, 'yel'); curl(f, 76, 206, 134, u, 3); k = (u % 2.4) / 2.4; f.text(186, 100, '力の出しどころは', 13, 'white', 'mm', chip=True); f.text(186, 124, '筋肉の中', 15, 'yel', 'mm', chip=True)
        muscle(f, 190, 168, 80 - 10 * osc(u, 3), 16); g = 46 * seg(k, .35, .9); atp(f, 104, 276, 1.5, 3, g); 
        if .35 < k < .75: burst(f, 160 + g / 2, 276, 13); f.text(212, 246, '力！', 18, 'yel', 'mm', 'dark')
        tag(f, 'エネルギーの粒', y=220); cap(f, '先っぽが割れると、力が出る') if u > 1.6 else None
    elif id == 'pcr':
        f.rect(0, TOP, W, BOT, 'night'); k = (u % 3.2) / 3.2; a, b, c = seg(k, .05, .3), seg(k, .35, .6), seg(k, .65, .8); tag(f, '割れた粒'); battery(f, 58, 210, 1.7, .9 - .5 * b); f.text(58, 278, '予備の電池', 13, 'green', 'mm', chip=True)
        atp(f, 176, 150, 1.5, 2); px, py = lerp(86, 224, b), lerp(210, 150, b) - 26 * math.sin(b * math.pi); f.circ(px, py, 10.5, 'yel', 'dark') if b > 0 or a > .5 else None
        if c: spark(f, 224, 128); f.text(190, 110, '充電完了', 15, 'yel', 'mm', 'dark')
        else: f.text(190, 110, 'あと一粒たりない', 13, 'pink', 'mm', chip=True)
        f.text(196, 228, 'わずか数秒の', 13, 'white', 'mm', chip=True); f.text(196, 250, '早わざ', 15, 'yel', 'mm', chip=True); cap(f, 'だから、もう一度使える', y=322) if u > 3 else None
    elif id == 'fill':
        split(f); f.rect(0, TOP, W, MID - 2, 'night'); d = seg(u, .6, 5); n = int(d * 20); cal(f, 66, 140, None, 1.5); [f.circ(32 + 17 * (i % 5), 130 + 14 * (i // 5), 5, 'green', 'dark') for i in range(n)]; f.text(66, 107, '毎日少し', 13, 'white', 'mm'); pack(f, 176, 142, 1.5, 'green'); f.limb([(212, 158), (246, 134)], 'gray', 5); ell(f, 212, 158, 12, 7, 'white'); f.text(176, 190, '粉を一さじ', 12.5, 'white', 'mm', chip=True)
        for i in range(4): battery(f, 40 + 62 * i, 272, 1, clamp(.5 + .52 * d - .05 * i)); 
        tag(f, '筋肉の中の予備', y=218); cap(f, 'やめると、数週間でもとに戻る', y=332) if u > 5 else None; f.rect(0, MID - 1, W, MID + 1, 'yel')
    elif id == 'effect':
        halves(f, 'wall', 'wall'); f.rect(0, 262, 134, BOT, 'wood'); f.rect(136, 262, W, BOT, 'track'); curl(f, 60, 262, 160, u, 3.2, mouth='open'); runner(f, 200, 264, 160, u * 6)[3](); f.rect(134, TOP, 136, BOT, 'yel')
        f.text(67, 76, '短く、強く', 14, 'yel', 'mm', chip=True); f.text(203, 76, '長く、ゆっくり', 14, 'white', 'mm', chip=True)
        if u > 1: battery(f, 30, 306, 1, .95); f.text(86, 306, '得意', 18, 'yel', 'mm', 'dark')
        if u > 1.8: battery(f, 166, 306, 1, .2); f.text(222, 306, '苦手', 18, 'white', 'mm', 'dark')
    elif id == 'water':
        f.rect(0, TOP, W, BOT, 'night'); k = seg(u, 1, 3.4); y = 178; r = 32 + 9 * k; [ell(f, 44 + 73 * i, y, r * .88, r, 'lmus') for i in range(2)]
        for i in range(8): p = (u * .4 + i / 8) % 1; a = i * .785; R = lerp(74, 22, p); drop(f, 80 + math.cos(a) * R, y + math.sin(a) * R, 4)
        f.text(80, 96, '筋肉の細胞', 13, 'white', 'mm', chip=True); f.text(80, 252, '水が入る', 14, 'cyan', 'mm', chip=True); rrect(f, 164, 236, 256, 262, 4, 'gray'); a = -1 + 1.1 * k + .05 * br; f.circ(210, 218, 34, 'white', 'dark'); [f.line([(210 + 28 * math.sin(b), 218 - 28 * math.cos(b)), (210 + 32 * math.sin(b), 218 - 32 * math.cos(b))], 'dark') for b in np.linspace(-2, 2, 9)]; f.line([(210, 218), (210 + 26 * math.sin(a), 218 - 26 * math.cos(a))], 'red', 3); f.text(210, 280, '体重計', 13, 'white', 'mm', chip=True)
        if u > 3.4: cap(f, '長く続けた時の変化は、研究で分かれる', y=322, s=12.5)
    elif id == 'end':
        floor(f, 326); tips(f, u, [(lambda X, Y: (pack(f, X, Y, 1.2, 'green'),), '少しずつ', '毎日'), (lambda X, Y: (dumbbell(f, X, Y, 1.4),), '筋トレと', 'セットで'), (lambda X, Y: (bowl(f, X, Y, 1, 'red'),), '食事を', '土台に')]); curl(f, 118, 326, 138, u, 2.2); battery(f, 208, 270, 1.1, .95)
    return finish(f, sc, u)

def synth(tl, path): score(tl, path, 45, 1, 1.5, 33, [('title', .3, 'up', 45, 1.4, 60), *[('atp', .85 + 2.4 * i, 'thud') for i in range(3)], *[('pcr', 2.1 + 3.2 * i, 'ding') for i in range(2)], ('fill', .6, 'up', 52, 4.2, 74), ('effect', 1, 'ding'), ('effect', 1.8, 'blip', 57), ('water', 1, 'up', 50, 2.4, 62), *[('end', .3 + i, 'blip', 69 + 3 * i) for i in range(3)]])

if __name__ == '__main__': run(HERE, 'timeline_creatine.json', 'creatine', draw, synth)
