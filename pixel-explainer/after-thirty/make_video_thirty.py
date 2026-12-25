#!/usr/bin/env python3
"""ドット絵科学解説ショート「トレーニング後三十分の真実」生成スクリプト
使い方:  python3 make_video_thirty.py --font NotoSansJP_700Bold.ttf [--out DIR] [--stills 秒,秒]
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
from parts import *

def draw(sc, t, u, fonts):
    id = sc['id']; f = Frame('wall', fonts); br = sway(u)
    if id == 'title':
        floor(f, 420); sh = sway(u, 22); P = stand(f, 76, 420, 236, ((.5 + .1 * sh, 1.9 + .3 * sh), (.55 + .1 * sh, 2 + .3 * sh)), mouth='open'); shaker(f, P['hand'][0] + 6, P['hand'][1] - 4, 1.1); f.circ(*P['hand'], 8, 'skin', 'dark')
        clock(f, 214, 230, 36, u * .5); f.text(214, 288, '急げ！', 18, 'yel', 'mm', 'dark'); return title(f, sc, u)
    if id == 'window':
        k = seg(u, .8, 4.2); floor(f, 326); f.rect(110, 84, 250, 326, 'dgray', 'dark'); f.rect(118, 92, 242, 326, 'yel'); h = 92 + 224 * k; h < 188 and f.text(180, 200, '入口', 18, 'dark', 'mm')                      # シャッター
        f.rect(118, 92, 242, h, 'gray', 'dark'); [f.line([(118, y), (242, y)], 'dgray') for y in range(100, int(h), 10)]; clock(f, 180, 112, 16, k * .5)
        runner(f, 46 + 10 * k, 326, 148, u * 9, mouth='open')[3]() if u < 4.2 else stand(f, 56, 326, 148, mouth='sad'); big(f, 'ガシャン！', 180, 250, 'red', 18) if u > 4.2 else None
    elif id == 'long':
        f.rect(0, TOP, W, BOT, 'night'); p = seg(u, .8, 5.6); X0, X1 = 24, 252; f.rect(X0, 108, X0 + 9, 290, 'red'); g = lambda k: .12 + .76 * min(1, k * 14) * math.exp(-max(0, k - .1) * 1.7)
        graph(f, X0, 112, X1, 290, [g], p, w=4); f.text(135, 74, '筋肉をつくる働きの高まり', 13.5, 'white', 'mm', chip=True); label(f, 58, 100, '三十分', (30, 118), 'pink', frm=(60, 102), size=13)
        for i, x in enumerate((52, 138, 224)): (moon if i == 1 else sun)(f, x, 314, 9, *(() if i == 1 else (u,))); 
        f.text(138, 338, '夜', 12.5, 'white', 'mm'); f.text(52, 338, 'トレの日', 12.5, 'white', 'mm'); f.text(224, 338, '次の日', 12.5, 'white', 'mm')
        if p > .8: f.text(176, 150, 'まだ続いている', 14, 'yel', 'mm', chip=True)
    elif id == 'total':
        halves(f); p = seg(u, .8, 4.4)
        for i, x in enumerate((67, 203)):
            f.text(x, 74, ('直後だけ', '一日で何回か')[i], 13.5, ('white', 'yel')[i], 'mm', chip=True); tank(f, (67, 184)[i], 262, 50, 148, (.3 * min(1, p * 4), .85 * (min(1, int(p * 4 + .3) / 4)))[i], ('pink', 'yel')[i])
        shaker(f, 24, 150, .8); [fn(f, 240, 120 + 48 * i, .8) for i, fn in enumerate((bowl, chicken, fish)) if p > .22 * i] ; f.text(135, 296, '一日の合計（量はイメージ）', 12.5, 'white', 'mm', chip=True); cap(f, '合計がたりれば、時間の差は小さい', y=326, s=13) if u > 4.4 else None
    elif id == 'pre':
        split(f); f.rect(0, TOP, W, MID - 2, 'night'); stomach(f, 60, 142, 1); gut(f, 150, 116, .9); [cell(f, 48 + 9 * i + 2 * br, 140 + 6 * (i % 2), 5, 'sand') for i in range(3)]; tag(f, 'トレ前に食べた物'); clock(f, 232, 134, 24, u * .5); f.text(232, 176, '数時間', 13, 'yel', 'mm', chip=True)
        vessel(f, 0, W, 270, 20, u, 10, 44, 'red', 'dpink', 2); [chain(f, -30 + (u * 44 + 78 * i) % 330, 262 + 14 * (i % 2), 3, .8, 'yel', u) for i in range(4)]; f.rect(0, MID - 1, W, MID + 1, 'yel'); tag(f, '血管の中', y=220); label(f, 262, 306, 'アミノ酸', (200, 276), 'yel', 'ra', (222, 306)); cap(f, 'トレ中も、材料が流れている') if u > 2 else None
    elif id == 'except':
        halves(f); [f.text(x, 76, s, 13.5, c, 'mm', chip=True) for x, s, c in ((67, 'すきっ腹で朝トレ', 'pink'), (203, '食べてからトレ', 'yel'))]; [stomach(f, x, 178, 1.15) for x in (62, 198)]
        [cell(f, 178 + 13 * i, 178 + 8 * (i % 2) + br, 7, ('sand', 'white', 'org')[i % 3]) for i in range(4)]; f.text(62, 180, 'からっぽ', 13, 'dark', 'mm'); [f.line([(20 - 4 * j, 160 + 5 * j), (14 - 4 * j, 170 + 5 * j)], 'yel', 2) for j in range(2)] if u % 1 < .5 else None
        f.text(67, 258, '早めにとろう', 15, 'pink', 'mm', 'dark') if u > 1.4 else None; f.text(203, 258, 'あわてなくてOK', 14, 'yel', 'mm', 'dark') if u > 2.2 else None; shaker(f, 67, 304, .8); chicken(f, 203, 304, .9)
    elif id == 'end':
        floor(f, 326); tips(f, u, [(lambda X, Y: (sun(f, X + 24, Y - 26, 5, u), bowl(f, X, Y, 1)), '朝の', '一品'), (lambda X, Y: (chicken(f, X, Y, 1),), '昼の', '一品'), (lambda X, Y: (moon(f, X + 24, Y - 28, 7), fish(f, X - 3, Y + 2, 1.2)), '夜の', '一品')]); P = stand(f, 118, 326, 138, ((-.1, .15), (.5, 2 + .1 * br))); shaker(f, P['hand'][0] + 5, P['hand'][1] - 4, .7); f.text(212, 236, 'のんびりで', 14, 'yel', 'mm', 'dark'); f.text(212, 256, 'いいんだ', 14, 'yel', 'mm', 'dark')
    return finish(f, sc, u)

def synth(tl, path): score(tl, path, 50, 0, 1.45, 32, [*[('title', .2 + .35 * i, 'blip', 72) for i in range(7)], ('window', .8, 'up', 64, 3.2, 45), ('window', 4.2, 'thud'), ('long', .8, 'up', 52, 1.2, 74), ('total', 4.4, 'ding'), ('pre', 1, 'blip', 72), ('except', 1.4, 'blip', 60), ('except', 2.2, 'ding'), *[('end', .3 + i, 'blip', 71 + 3 * i) for i in range(3)]])

if __name__ == '__main__': run(HERE, 'timeline_thirty.json', 'after_thirty', draw, synth)
