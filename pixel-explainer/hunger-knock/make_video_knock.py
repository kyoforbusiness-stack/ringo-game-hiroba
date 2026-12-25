#!/usr/bin/env python3
"""ドット絵科学解説ショート「エネルギーが枯れる瞬間、ハンガーノック」生成スクリプト
使い方:  python3 make_video_knock.py --font NotoSansJP_700Bold.ttf [--out DIR] [--stills 秒,秒]
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
from parts import *

def draw(sc, t, u, fonts):
    id = sc['id']; f = Frame('wall', fonts); br = sway(u)
    if id == 'title':
        track(f, 420, min(u, 1.7), b=H); f.rect(0, 420, W, 422, 'dark')
        if u < 1.7: runner(f, 120, 422, 236, u * 9)[3]()
        else: k = seg(u, 1.7, 2.1); figure(f, 118, 0, 236, .2 + .55 * k, ((.45 * k, -.35 * k), (.4 * k, -.4 * k)), ((.35, .1), (.3, .05)), ground=420, mouth='sad'); f.text(212, 194, 'ガクッ', 20, 'yel', 'mm', 'dark')
        return title(f, sc, u)
    if id == 'tank':
        f.rect(0, TOP, W, BOT, 'night'); halves(f); f.text(67, 76, '糖のタンク', 14, 'cyan', 'mm', chip=True); f.text(203, 76, '脂肪のタンク', 14, 'yel', 'mm', chip=True); k = seg(u, .4, 1.6); tank(f, 67, 184, 38, 62, k * .95, 'cyan'); tank(f, 203, 300, 100, 200, k * .95, 'fat')
        liver(f, 34, 232, .7); muscle(f, 100, 234, 28, 9, n=3); f.text(34, 262, '肝臓', 12.5, 'white', 'mm', chip=True); f.text(100, 262, '筋肉', 12.5, 'white', 'mm', chip=True)
        if u > 2.4: f.text(67, 298, '小さい', 17, 'cyan', 'mm', 'dark'); f.text(203, 200, '大きい', 17, 'dark', 'mm')
        if u > 3.4: cap(f, '大きさはイメージ', c='white', s=11.5, y=336)
    elif id == 'drain':
        k = seg(u, .6, 6.2); track(f, 322, u - .35 * k * k * 3); runner(f, 84, 324, 184, u * (8.5 - 1.9 * k), mouth='sad' if k > .6 else None)[3](); f.rect(172, 72, 262, 300, 'night', 'gray'); f.text(217, 86, '糖の残り', 13.5, 'white', 'mm'); tank(f, 217, 262, 44, 158, .95 - .88 * k, 'cyan' if k < .65 else 'red'); f.text(217, 282, 'よゆう' if k < .4 else 'へってきた' if k < .75 else '空に近い', 13.5, 'yel' if k < .75 else 'red', 'mm'); f.text(66, 86, 'まだまだ！' if k < .4 else 'ハァ、ハァ…', 14, 'white', 'mm', 'dark')
    elif id == 'sugar':
        split(f, 'night'); f.rect(0, MID - 1, W, MID + 1, 'yel'); k = seg(u, 1, 4); brain(f, 214, 138, 1.4, 'stom' if k < .6 else 'gray'); vessel(f, 0, 160, 138, 18, u, 6, 44, 'red', 'dpink', 2); n = round(9 - 7 * k)
        for i in range(n): x = (u * 44 + 18 * i) % 160; f.rect(x - 4, 131 + 10 * (i % 2) - 3, x + 4, 131 + 10 * (i % 2) + 5, 'white', 'dark')
        tag(f, '血の中の糖'); f.text(214, 188, '燃料がたりない' if k > .6 else '脳', 13, 'pink' if k > .6 else 'white', 'mm', chip=True)
        for i, (x, s) in enumerate(((46, 'ふらつく'), (135, '冷や汗'), (224, '力が出ない'))):
            if u < 2.2 + 1.1 * i: continue
            face(f, x + (4 * math.sin(u * 5) if i == 0 else 0), 268, 24, 'bad'); f.text(x, 318, s, 13.5, 'yel', 'mm', chip=True)
            if i == 1: [drop(f, x + 27 * q, 262 + (u * 18 + 6 * q) % 16, 3.5) for q in (-1, 1)]
            if i == 0: [spark(f, x + 24 * math.cos(u * 3 + j * 2.1), 238 + 6 * math.sin(u * 3 + j * 2.1)) for j in range(3)]
            if i == 2: arrow(f, x + 32, 250 + 4 * br, 1, .9, 'cyan')
    elif id == 'fat':
        halves(f); [f.text(x, 76, s, 14, c, 'mm', chip=True) for x, s, c in ((67, '糖で走る', 'cyan'), (203, '脂肪で走る', 'yel'))]
        for i, x in enumerate((67, 203)):
            mito(f, x, 176, 1.5, (1.7 + .25 * math.sin(u * 14), .7 + .1 * math.sin(u * 6))[i]); v = (60, 18)[i]
            for j in range(3): y = 236 - (u * v + 22 * j) % 40; X = x - 24 + 24 * j; f.rect(X - 4, y - 4, X + 4, y + 4, 'white', 'dark') if i == 0 else chain(f, X - 6, y, 3, .7, 'fat', u)
            f.rect(x - 58, 258, x + 58, 300, 'track', 'dark'); 
        runner(f, 67 , 300, 46, u * 10)[3](); runner(f, 203, 300, 46, u * 4, amp=.6)[3]()
        f.text(67, 318, '速い力が出る', 13, 'cyan', 'mm', chip=True); f.text(203, 318, 'ゆっくりなら長く', 12.5, 'yel', 'mm', chip=True)
    elif id == 'many':
        f.rect(0, TOP, W, BOT, 'night')
        for i, n in enumerate(('糖が足りない', '暑さ', '水分不足', 'とばしすぎ')):
            if u < .3 + .8 * i: continue
            x, y = 8 + 130 * (i % 2), 64 + 112 * (i // 2); f.rect(x, y, x + 124, y + 106, 'wall', 'gray'); c = x + 62; f.text(c, y + 93, n, 13.5, 'yel', 'mm')
            if i == 0: tank(f, c, y + 78, 34, 62, .1, 'red')
            elif i == 1: sun(f, c, y + 44, 18, u)
            elif i == 2: bottle(f, c, y + 48, 1.15, .1)
            else: runner(f, c, y + 82, 70, u * 13)[3](); [f.line([(x + 8, y + 30 + 14 * j), (x + 26, y + 30 + 14 * j)], 'white', 2) for j in range(3)]
        if u > 3.8: f.text(135, 320, 'いくつも重なって、脚が止まる', 13.5, 'white', 'mm', chip=True)
    elif id == 'end':
        track(f, 322, u); tips(f, u, [(lambda X, Y: (onigiri(f, X, Y, 1.2),), '走る前に', '食べておく'), (lambda X, Y: (banana(f, X, Y, 1.2),), '走りながら', '補給する'), (lambda X, Y: (clock(f, X, Y, 20, u * .08),), 'はじめは', 'おさえめに')])
        q = seg(u % 4, 2, 2.6) * (1 - seg(u % 4, 3.2, 3.8)); f.text(210, 220, 'もぐもぐ', 14, 'yel', 'mm', 'dark') if q > .5 else None; runner(f, 130, 324, 138, u * 7.5)[3]()
    return finish(f, sc, u)

def synth(tl, path): score(tl, path, 48, 2, 1.45, 35, [('title', 1.7, 'thud'), ('title', 1.7, 'up', 64, .8, 40), ('tank', .4, 'up', 50, 1.2, 67), ('drain', .6, 'up', 69, 5, 45), ('sugar', 1, 'up', 64, 2.8, 48), *[('sugar', 2.2 + 1.1 * i, 'blip', 57 - 2 * i) for i in range(3)], ('fat', .4, 'noise', 5, .4), *[('many', .3 + .8 * i, 'blip', 67 + 2 * i) for i in range(4)], *[('end', .3 + i, 'blip', 72 + 3 * i) for i in range(3)]])

if __name__ == '__main__': run(HERE, 'timeline_knock.json', 'hunger_knock', draw, synth)
