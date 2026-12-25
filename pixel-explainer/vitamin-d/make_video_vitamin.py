#!/usr/bin/env python3
"""ドット絵科学解説ショート「日光と筋力、ビタミンDの仕事」生成スクリプト
使い方:  python3 make_video_vitamin.py --font NotoSansJP_700Bold.ttf [--out DIR] [--stills 秒,秒]
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
from parts import *

def vd(f, x, y, r=9, c='yel'): f.circ(x, y, r, c, 'dark'); a = r * .42; f.line([(x - a, y - a - 1), (x, y - a - 1), (x + a, y - a / 2), (x + a, y + a / 2), (x, y + a + 1), (x - a, y + a + 1), (x - a, y - a - 1)], 'dark', 2)

def draw(sc, t, u, fonts):
    id = sc['id']; f = Frame('wall', fonts); br = sway(u)
    if id == 'title':
        f.rect(0, 420, W, H, 'leaf'); f.rect(0, 420, W, 422, 'dark'); sun(f, 218, 200, 26, u); q = osc(u, 2.6); P = stand(f, 96, 422, 236, ((.05, .3 + 2.2 * q), (.08, .3 + 2.2 * q))); dumbbell(f, *P['hand'], 1.2); f.circ(*P['hand'], 8, 'skin', 'dark'); f.text(214, 268, 'ピカーッ', 16, 'yel', 'mm', 'dark'); return title(f, sc, u)
    if id == 'skin':
        f.rect(0, TOP, W, BOT, 'wall'); sun(f, 226, 92, 18, u); f.rect(0, 200, W, 226, 'skin', 'dark'); f.rect(0, 226, W, 290, 'stom', 'dark'); vessel(f, 0, W, 314, 15, u, 8, 40, 'red', 'dpink', 8)
        for i in range(5): p = (u * .8 + i * .2) % 1; x0, y0 = 208 - 14 * i, 104 + 6 * i; x1, y1 = 30 + 38 * i, 208; a = lerp(x0, x1, p); b = lerp(y0, y1, p); f.line([(a, b), (a - (x0 - x1) * .1, b + (y1 - y0) * .1)], 'yel', 3)
        for i in range(5): p = seg(u, 1.4 + .5 * i, 3.4 + .5 * i); (vd(f, 30 + 38 * i + 12 * max(0, u - 3.4 - .5 * i) % 300, lerp(214, 312, p), 8)) if p > 0 else None
        tag(f, '肌の断面'); f.text(262, 206, '表面', 12, 'dark', 'ra'); f.text(262, 250, '肌の中', 12, 'dark', 'ra'); f.text(262, 306, '血管', 12, 'white', 'ra')
    elif id == 'body':
        f.rect(0, TOP, W, BOT, 'night'); liver(f, 74, 148, 1.5); kidney(f, 186, 146, 1.1, 1); kidney(f, 244, 146, 1.1, -1); f.text(74, 96, '肝臓', 14, 'white', 'mm', chip=True); f.text(214, 96, '腎臓', 14, 'white', 'mm', chip=True); vessel(f, 0, W, 256, 18, u, 7, 40, 'red', 'dpink', 9)
        for i in range(4):
            p = (u * .22 + i / 4) % 1; K = ((0, -12, 256), (.15, 70, 256), (.27, 70, 156), (.4, 70, 156), (.5, 78, 256), (.65, 186, 256), (.76, 186, 152), (.86, 186, 152), (.94, 200, 256), (1.001, 284, 256)); j = next(z for z in range(9) if K[z][0] <= p < K[z + 1][0]); q = (p - K[j][0]) / (K[j + 1][0] - K[j][0]); vd(f, lerp(K[j][1], K[j + 1][1], q), lerp(K[j][2], K[j + 1][2], q), 9, 'white' if p < .33 else 'cyan' if p < .8 else 'yel')
        [f.text(x, 73, s, 12.5, c, 'mm', chip=True) for x, s, c in ((74, '一つ目の工場', 'cyan'), (214, '二つ目の工場', 'yel'))]; cap(f, '黄色になったら、働ける形', y=310) if u > 2.6 else None
    elif id == 'job':
        split(f, 'night'); f.rect(0, MID - 1, W, MID + 1, 'yel'); f.rect(0, 150, W, 176, 'stom', 'dark'); [f.rect(x, 146, x + 22, 180, 'night') for x in (64, 194)]; tag(f, '腸の壁'); [vd(f, x + 11, 140 + 2 * br, 9) for x in (64, 194)]
        for i in range(8): p = (u * .35 + i / 8) % 1; x = (75, 205)[i % 2]; f.circ(lerp(24 + 30 * i, x, seg(p, 0, .5)), lerp(100, 204, p) if p < .5 else lerp(152, 206, (p - .5) * 2), 6, 'white', 'dark')
        label(f, 135, 102, 'カルシウム', (100, 122), 'white', 'mm', (118, 110)); k = seg(u, 1, 5); f.limb([(48, 282), (116, 282)], 'bone', 18); [f.circ(x, y, 12, 'bone', 'dark') for x in (42, 122) for y in (273, 291)]; f.rect(46, 275, 118, 289, 'bone'); [f.circ(56 + 11 * i, 282 + 4 * (i % 2), 3.4, 'white', 'dark') for i in range(int(6 * k))]; muscle(f, 208, 282, 60 - 10 * osc(u, 3), 18); f.text(82, 320, '骨を支える', 13, 'yel', 'mm', chip=True); f.text(208, 320, '筋肉が動く', 13, 'yel', 'mm', chip=True)
    elif id == 'power':
        halves(f); p = seg(u, 1.6, 4)
        for i, x in enumerate((67, 203)):
            f.text(x, 76, ('足りている人', 'とても足りない人')[i], (14, 13)[i], ('cyan', 'pink')[i], 'mm', chip=True); vd(f, x - 42, 116, 12); f.text(x + 14, 116, 'を足すと…', 13, 'white', 'mm'); f.text(x, 146, '筋力', 13, 'white', 'mm'); b = (.6, .34)[i]; tank(f, x, 288, 50, 126, b + (.02, .2)[i] * p, 'teal'); y = 288 - 126 * b; f.line([(x - 32, y), (x + 32, y)], 'yel', 2)
            if u > 3.8: f.text(x, 308, ('ほぼ同じ', '上がる可能性')[i], 13.5, ('white', 'yel')[i], 'mm', chip=True)
        cap(f, '効果なし、という分析もある', y=334, c='white', s=12.5) if u > 5 else None
    elif id == 'food':
        f.rect(0, TOP, W, BOT, 'night'); P = ((8, 64, '夏の日光', 0), (138, 64, '冬の日光', .8), (8, 178, '魚', 1.6), (138, 178, 'きのこ', 2.4))
        for i, (x, y, s, w_) in enumerate(P):
            if u < .3 + w_: continue
            f.rect(x, y, x + 124, y + 108, 'wall', 'gray'); c = x + 62; f.text(c, y + 95, s, 14, 'yel', 'mm')
            if i == 0: sun(f, c, y + 42, 18, u); f.text(c, y + 77, '作りやすい', 12, 'white', 'mm')
            elif i == 1: sun(f, c, y + 40, 9, u); [f.circ(x + 12 + 20 * j, y + 10 + (u * 12 + 17 * j) % 52, 2, 'white') for j in range(6)]; f.text(c, y + 77, '作りにくい', 12, 'white', 'mm')
            elif i == 2: fish(f, c - 4, y + 46, 1.7)
            else: mushroom(f, c - 14, y + 44, 1.3); mushroom(f, c + 22, y + 52, .9)
        f.text(135, 320, '食事と日光の、合わせわざ', 14, 'white', 'mm', chip=True) if u > 3.4 else None
    elif id == 'end':
        f.rect(0, 326, W, BOT, 'leaf'); tips(f, u, [(lambda X, Y: (sun(f, X, Y, 15, u),), '焼けない', 'くらいに'), (lambda X, Y: (fish(f, X - 4, Y, 1.2),), '魚を', '食卓に'), (lambda X, Y: (dumbbell(f, X, Y, 1.4),), '筋トレは', '続ける')]); runner(f, 135, 328, 138, u * 5.5)[3]()
    return finish(f, sc, u)

def synth(tl, path): score(tl, path, 50, 3, 1.5, 43, [*[('skin', 1.4 + .5 * i, 'blip', 69 + 3 * i) for i in range(5)], ('body', 1.4, 'blip', 67), ('body', 2.8, 'ding'), ('job', 1, 'up', 52, 2, 71), ('power', 1.6, 'up', 57, 2.2, 69), *[('food', .3 + .8 * i, 'blip', 67 + 3 * i) for i in range(4)], *[('end', .3 + i, 'blip', 72 + 3 * i) for i in range(3)]])

if __name__ == '__main__': run(HERE, 'timeline_vitamin.json', 'vitamin_d', draw, synth)
