#!/usr/bin/env python3
"""ドット絵科学解説ショート「トレ後の飲酒は筋肉作りに響く？」生成スクリプト
使い方:  python3 make_video_alcohol.py --font NotoSansJP_700Bold.ttf [--out DIR] [--stills 秒,秒]
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
from parts import *

def worker(f, x, y, u, c='teal', on=True):
    """筋肉をつくる係（まるい細胞）。on=Falseで居眠り"""
    cell(f, x, y + (2 * abs(math.sin(u * 6 + x)) if on else 3), 13, c, 'open' if on else 'shut'); f.d.chord([x - 14, y - 17, x + 14, y + 7], 180, 360, PAL['yel'], PAL['dark']) if on else f.line([(x + 14, y - 14), (x + 20, y - 14), (x + 14, y - 8), (x + 20, y - 8)], 'white')

def draw(sc, t, u, fonts):
    id = sc['id']; f = Frame('wall', fonts); br = sway(u)
    if id == 'title':
        floor(f, 420); k = osc(u, 2.6); P = stand(f, 74, 420, 236, ((-.1, .15), (.8 + .12 * k, 1.9 + .2 * k)), mouth='open'); beer(f, P['hand'][0] + 12, P['hand'][1] - 10, 1, 1, u); f.circ(*P['hand'], 8, 'skin', 'dark'); dumbbell(f, 214, 404, 1.3); f.text(206, 188, 'かんぱーい！', 17, 'yel', 'mm', 'dark'); muscle(f, 210, 320, 60, 18 + 2 * k); f.text(210, 352, 'えっ…', 14, 'white', 'mm', 'dark') if u > 1.4 else None; return title(f, sc, u)
    if id == 'build':
        f.rect(0, TOP, W, BOT, 'night'); k = seg(u, .4, 6.2); tag(f, '筋肉の工事現場')
        for r in range(4): f.line([(24, 128 + 34 * r), (246, 128 + 34 * r)], 'dred', 2); [rrect(f, 26 + 27 * j, 119 + 34 * r, 50 + 27 * j, 137 + 34 * r, 4, 'musc' if r < 2 else 'yel') for j in range(8 if r < 2 else int(clamp(k * 2 - (r - 2)) * 8))]
        j = (k * 2 % 1) * 8; X = min(238, 34 + 27 * j); [worker(f, x, 274, u) for x in (54, 108, 162, 216)]; f.rect(0, 292, W, 296, 'wood'); f.text(135, 316, 'トンテンカン！', 15, 'yel', 'mm', 'dark')
    elif id == 'drop':
        f.rect(0, TOP, W, BOT, 'night'); p = seg(u, .6, 2.4); f.text(135, 76, '筋肉をつくる働き', 14, 'white', 'mm', chip=True); f.line([(24, 270), (250, 270)], 'white', 2)
        for i, (x, v, c, s1, s2) in enumerate(((74, .9, 'yel', 'プロテイン', 'だけ'), (196, .68, 'pink', 'お酒と', 'プロテイン'))):
            q = p if i == 0 else seg(u, 1.6, 3.4); f.rect(x - 28, 270 - 166 * v * q - 1, x + 28, 270, c, 'dark'); f.text(x, 286, s1, 13, 'white', 'mm'); f.text(x, 302, s2, 13, 'white', 'mm')
        shaker(f, 74, 236, .9); shaker(f, 184, 236, .8); beer(f, 206, 238, .7, 1, u); f.line([(104, 270 - 166 * .9), (236, 270 - 166 * .9)], 'yel', 1) if u > 3 else None; arrow(f, 196, 136, 1, 1.3, 'red') if u > 3.4 else None; cap(f, 'お酒の量は、かなり多めの実験', y=334, s=13) if u > 4.4 else None
    elif id == 'signal':
        halves(f); [f.text(x, 76, s, 13.5, c, 'mm', chip=True) for x, s, c in ((67, 'お酒なし', 'yel'), (203, 'たくさん飲酒', 'pink'))]
        for i, x in enumerate((67, 203)):
            f.poly([(x - 34, 122), (x - 6, 108), (x - 6, 156), (x - 34, 142)], 'org', 'dark'); f.rect(x - 44, 124, x - 34, 140, 'dgray', 'dark'); n = (3, 1)[i]; [f.d.arc([round(x - 16 - 11 * j - 4), round(132 - 11 * j - 9), round(x + 8 + 11 * j), round(132 + 11 * j + 9)], -50, 50, PAL[('yel', 'gray')[i]], 3) for j in range(n) if (u * 3) % 4 > j or i == 1]
            f.text(x + 10, 178, ('つくれー！', 'つくれ…')[i], (17, 12)[i], ('yel', 'white')[i], 'mm', 'dark'); [worker(f, x - 36 + 36 * j, 236, u, on=(i == 0 or j == 0)) for j in range(3)]; f.rect(x - 58, 254, x + 58, 258, 'wood')
            rows = (10, 4)[i]; [rrect(f, x - 52 + 21 * (j % 5), 268 + 20 * (j // 5), x - 33 + 21 * (j % 5), 285 + 20 * (j // 5), 3, 'yel') for j in range(int(rows * seg(u, .5, 5)))]
        cap(f, '一つのスイッチだけでは決まらない', y=332, c='white', s=12.5) if u > 3 else None
    elif id == 'sleep':
        split(f, 'night', 'night'); f.rect(0, MID - 1, W, MID + 1, 'yel'); bed(f, 24, 168, 164, 'blue', 'shut'); k = seg(u, .6, 5.6); moon(f, 222, 92, 13); 
        if (k > .5 and u % 1.6 < .8): face(f, 42, 141, 11, 'wow'); f.text(96, 98, 'パチッ', 15, 'yel', 'mm', 'dark')
        else: [f.line([(66 + 16 * j, 118 - 14 * j), (74 + 16 * j, 118 - 14 * j), (66 + 16 * j, 126 - 14 * j), (74 + 16 * j, 126 - 14 * j)], 'white') for j in range(3)]
        tag(f, '眠りの浅さ', y=219); f.rect(140, 244, 252, 312, 'wall'); g = lambda z: .85 - .75 * seg(z, 0, .12) if z < .5 else .12 + .62 * max(0, math.sin((z - .5) * 50)) ** 1.0
        graph(f, 24, 248, 252, 312, [g], k, ('cyan',)); f.text(82, 330, '夜の前半', 12.5, 'white', 'mm', chip=True); f.text(200, 330, '後半は、こま切れ', 12.5, 'yel', 'mm', chip=True) if k > .5 else None
        f.text(210, 128, '山の所で', 12, 'white', 'mm', chip=True) if k > .6 else None; f.text(210, 148, '目がさめる', 12, 'cyan', 'mm', chip=True) if k > .6 else None
    elif id == 'amount':
        halves(f); f.text(67, 76, '少しだけ', 14, 'yel', 'mm', chip=True); f.text(203, 76, '実験での量', 14, 'pink', 'mm', chip=True); beer(f, 62, 180, 1.4, 1, u)
        [beer(f, 162 + 38 * (i % 3), 122 + 46 * (i // 3), .8, 1, u + i) for i in range(9) if u > .4 + .2 * i]; f.text(67, 258, '？', 40, 'white', 'mm', 'dark') if u > 1.6 else None; f.text(203, 260, '下がった', 17, 'pink', 'mm', 'dark') if u > 2.4 else None; f.text(67, 298, 'まだ分からない', 13.5, 'white', 'mm', chip=True) if u > 2 else None; f.text(203, 298, '本数はイメージ', 12, 'white', 'mm', chip=True)
    elif id == 'end':
        floor(f, 326); tips(f, u, [(lambda X, Y: (bowl(f, X - 10, Y, .9, 'red'), bottle(f, X + 22, Y - 2, .8, .8)), '食事と水を', '先に'), (lambda X, Y: beer(f, X - 4, Y, 1.1, .4, u), '飲むなら', '少なめに'), (lambda X, Y: (moon(f, X, Y, 16),), '早めに', '眠る')]); k = seg(u % 4, .6, 1.4) * (1 - seg(u % 4, 2.8, 3.6)); P = stand(f, 118, 326, 138, ((-.1, .15), (.35 + .6 * k, .8 + 1.85 * k)), neck=-.15 * k); bottle(f, P['hand'][0] + 5, P['hand'][1] - 4, .55, .6); f.circ(*P['hand'], 5, 'skin', 'dark'); f.text(206, 236, '今日は水で！', 14, 'cyan', 'mm', 'dark')
    return finish(f, sc, u)

def synth(tl, path): score(tl, path, 46, 1, 1.55, 45, [('title', .3, 'ding'), *[('build', .4 + .45 * i, 'thud') for i in range(12)], ('drop', .6, 'up', 50, 1.6, 69), ('drop', 3.4, 'up', 64, 1, 45), ('signal', .3, 'ding'), ('sleep', .6, 'up', 69, 1.6, 45), ('sleep', 3.4, 'blip', 76), ('sleep', 5, 'blip', 76), *[('amount', .4 + .2 * i, 'blip', 60 + i) for i in range(9)], *[('end', .3 + i, 'blip', 70 + 3 * i) for i in range(3)]])

if __name__ == '__main__': run(HERE, 'timeline_alcohol.json', 'alcohol_muscle', draw, synth)
