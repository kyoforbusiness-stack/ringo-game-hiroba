#!/usr/bin/env python3
"""ドット絵科学解説ショート「鶏むね肉が筋肉になるまで」生成スクリプト
使い方:  python3 make_video_chicken.py --font NotoSansJP_700Bold.ttf [--out DIR] [--stills 秒,秒]
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
from parts import *

def scissors(f, x, y, s, k):
    for q in (-1, 1): a = q * (.15 + .5 * k); f.line([(x - 14 * s * math.cos(a), y - 14 * s * math.sin(a)), (x + 16 * s * math.cos(a), y + 16 * s * math.sin(a))], 'white', 3); f.circ(x - 17 * s * math.cos(a), y - 17 * s * math.sin(a), 5 * s, None, 'white')

def draw(sc, t, u, fonts):
    id = sc['id']; f = Frame('wall', fonts); br = sway(u); COL = ('yel', 'teal', 'org', 'purp')
    if id == 'title':
        floor(f, 420); k = osc(u, 3); P = stand(f, 84, 420, 236, ((-.1, .2), (.55 + .3 * k, 1.9 + .55 * k)), mouth='open' if k > .5 else None); f.line([P['hand'], (P['hand'][0] + 22, P['hand'][1] - 12)], 'gray', 3); chicken(f, P['hand'][0] + 30, P['hand'][1] - 16, .5); f.circ(*P['hand'], 8, 'skin', 'dark')
        f.rect(150, 352, 262, 362, 'wood', 'dark'); f.rect(156, 362, 164, 420, 'brown'); f.rect(248, 362, 256, 420, 'brown'); ell(f, 206, 348, 44, 9, 'white'); chicken(f, 206, 338, 1.1); return title(f, sc, u)
    if id == 'cut':
        split(f, 'night'); f.rect(0, MID - 1, W, MID + 1, 'yel'); stomach(f, 68, 150, 1.25); chicken(f, 68, 150, .7); gut(f, 196, 118, 1.1); arrow(f, 136, 146, 0); f.text(196, 190, '小腸', 13, 'white', 'mm', chip=True); f.text(28, 190, '胃', 13, 'white', 'mm', chip=True)
        k = seg(u, 1, 5); n = (2, 3, 4, 6, 8, 12, 24)[int(6.01 * k)]; L = 24 // n; 
        for j in range(n): chain(f, 18 + j * (240 / n) + 2, 270 + 16 * k * k * math.sin(j * 2.3 + u) + br, L, .95 if L > 1 else 1.1, [COL[(j * L + z) % 4] for z in range(L)], u)
        c = (u * 1.5) % 1; scissors(f, 60 + 150 * ((int(u * 1.5) * .37) % 1), 306, 1, 1 - c) if u < 5.2 else None; tag(f, 'たんぱく質のくさり', y=220); cap(f, 'アミノ酸の粒になった') if u > 5.2 else None
    elif id == 'in':
        f.rect(0, TOP, W, BOT, 'night'); f.rect(0, 262, W, 340, 'dpink'); f.line([(0, 262), (W, 262)], 'dark', 2)
        for i in range(5): x = 26 + 55 * i; f.limb([(x, 262), (x, 178)], 'stom', 24); f.line([(x, 256), (x, 182)], 'red', 3)
        for i in range(16): p = (u * .3 + i * .137) % 1; a = 26 + 55 * (i % 5); x = lerp(12 + 58 * ((i * 7) % 5), a, seg(p, .2, .5)); y = lerp(96, 176, seg(p, 0, .5)) if p < .5 else lerp(176, 300, seg(p, .5, .85)); x += 60 * seg(p, .85, 1); f.circ(x, y, 5, COL[i % 4], 'dark')
        for i in range(8): f.circ((u * 40 + 38 * i) % 290 - 8, 312 + 10 * (i % 2), 4, 'red', 'dred')
        tag(f, '小腸の内側'); f.text(262, 238, '腸の壁', 13, 'white', 'ra', chip=True); cap(f, '血液', y=334, c='white')
    elif id == 'share':
        f.rect(0, TOP, W, BOT, 'night'); f.circ(135, 88, 20, 'dpink', 'dark'); f.text(135, 88, '食べた分', 11, 'white', 'mm', 'dark'); D = ((44, 236), (135, 256), (226, 236)); [f.line([(135, 108), (135, 140), (x, 180), (x, y - 40)], 'dpink', 8) for x, y in D]
        gut(f, 44, 214, .8); liver(f, 44, 280, .6); muscle(f, 226, 240, 52, 16); 
        for q in (-1, 1): f.rect(135 + q * 14 - 8, 226, 135 + q * 14 + 8, 252, 'skin', 'dark')
        f.circ(135, 276, 13, 'skin', 'dark')
        for i in range(20): p = ((u - .4 - .16 * i) / 3.2) % 1 if u > .4 + .16 * i else 0; d = (0, 1, 0, 2, 0, 1, 0, 1, 2, 0)[i % 10]; x, y = D[d]; f.circ(*((135, lerp(88, 140, p * 3)) if p < .33 else (lerp(135, x, (p - .33) * 3), lerp(140, 180, (p - .33) * 3)) if p < .66 else (x, lerp(180, y - 34, (p - .66) * 3))), 4.5, 'yel', 'dark') if 0 < p < 1 else None
        [f.text(x, 314, s, 13, c, 'mm', chip=True) for x, s, c in ((46, '腸と肝臓', 'white'), (135, '肌など', 'white'), (226, '筋肉', 'yel'))]; cap(f, '粒の数はイメージ', y=338, c='white', s=11.5); f.text(226, 196, '一部だけ', 13, 'yel', 'mm', chip=True) if u > 3.6 else None
    elif id == 'hours':
        split(f, 'night'); f.rect(0, MID - 1, W, MID + 1, 'yel'); g = lambda k: .06 + 2.1 * k * math.exp(-k * 2.6); p = seg(u, .5, 5); graph(f, 34, 96, 250, 190, [g], p); f.text(142, 76, '血の中のアミノ酸', 13, 'white', 'mm', chip=True); f.text(48, 202, '食べた時', 11, 'white', 'mm'); f.text(226, 202, '数時間後', 11, 'yel', 'mm')
        lv = g(p); vessel(f, 0, W, 272, 24, u, 8, 40, 'red', 'dpink', 5); [f.circ((u * 40 + 31 * i) % 290 - 8, 258 + 28 * ((i * 3) % 4) / 3, 5, COL[i % 4], 'dark') for i in range(round(16 * lv))]; tag(f, '血管の中', y=220); cap(f, 'すぐに全部は、使い切らない', y=326) if u > 3 else None
    elif id == 'build':
        f.rect(0, TOP, W, BOT, 'night'); k = seg(u, .6, 5.6); tag(f, '筋肉の線維'); n = 9
        for r in range(4):
            y = 118 + 34 * r; f.line([(20, y), (250, y)], 'dred', 2); m = n if r < 3 else int(n * k)
            [rrect(f, 22 + 25 * j, y - 9, 44 + 25 * j, y + 9, 4, 'musc' if r < 3 else 'yel') for j in range(m)]
        for i in range(8): p = (u * .5 + i / 8) % 1; f.circ(lerp(10 + 32 * i, 34 + 25 * int(n * k), p), lerp(300, 222, p), 5, COL[i % 4], 'dark') if k < 1 else None
        f.text(135, 256, '新しい部品', 14, 'yel', 'mm', chip=True) if u > 1.4 else None; dumbbell(f, 60, 306, 1.5); f.text(170, 306, '鍛えた後は、効率アップ', 12.5, 'white', 'mm', chip=True) if u > 2.6 else None
    elif id == 'end':
        floor(f, 326); tips(f, u, [(lambda X, Y: (sun(f, X - 16, Y - 22, 5, u), moon(f, X + 18, Y - 22, 6), chicken(f, X, Y + 8, .9)), '毎日の', '食事で'), (lambda X, Y: (bowl(f, X - 12, Y - 4, .8, 'red'), f.circ(X + 18, Y + 6, 10, 'leaf', 'dark'), f.circ(X + 24, Y - 4, 7, 'green', 'dark')), 'ごはんや', '野菜も'), (lambda X, Y: (dumbbell(f, X, Y, 1.4),), '筋トレと', 'いっしょに')])
        k = osc(u, 3); P = stand(f, 112, 326, 138, ((-.1, .2), (.55 + .3 * k, 1.9 + .55 * k)), mouth='open' if k > .5 else None); f.line([P['hand'], (P['hand'][0] + 13, P['hand'][1] - 7)], 'gray', 2); chicken(f, P['hand'][0] + 18, P['hand'][1] - 9, .32); f.text(206, 236, 'もぐもぐ', 14, 'yel', 'mm', 'dark')
    return finish(f, sc, u)

def synth(tl, path): score(tl, path, 50, 0, 1.5, 41, [*[('cut', .7 + .67 * i, 'noise', 14, .15) for i in range(7)], ('cut', 5.2, 'ding'), *[('in', .4 + .7 * i, 'blip', 69 + (i * 5) % 12) for i in range(8)], ('share', .4, 'up', 67, 1.6, 52), ('hours', .5, 'up', 50, 1.6, 72), *[('build', .8 + .55 * i, 'blip', 60 + 2 * i) for i in range(9)], *[('end', .3 + i, 'blip', 72 + 3 * i) for i in range(3)]])

if __name__ == '__main__': run(HERE, 'timeline_chicken.json', 'chicken_breast', draw, synth)
