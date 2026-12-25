#!/usr/bin/env python3
"""ドット絵科学解説ショート「脱水で力が落ちる理由」生成スクリプト
使い方:  python3 make_video_dehydration.py --font NotoSansJP_700Bold.ttf [--out DIR] [--stills 秒,秒]
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
from parts import *

def sweat(f, x, y, r, u, n=4): [drop(f, x + (r + 4 * (i % 2)) * (1 if i % 2 else -1), y + (u * 34 + 13 * i) % 40 - 8, 3.2) for i in range(n)]

def draw(sc, t, u, fonts):
    id = sc['id']; f = Frame('wall', fonts); br = sway(u)
    if id == 'title':
        f.rect(0, 0, W, H, 'wall'); f.rect(0, 420, W, H, 'sand'); sun(f, 226, 196, 20, u); q = .5 + .5 * osc(u, 1.4); P = figure(f, 100, 0, 236, .12 + .25 * (1 - q), ((.6 * (1 - q), -.4 * (1 - q)),) * 2, ((.25, .5 + 1.1 * q),) * 2, ground=420, mouth='sad'); dumbbell(f, *P['hand'], 1.5); f.circ(*P['hand'], 8, 'skin', 'dark'); sweat(f, P['head'][0], P['head'][1], 26, u); f.text(206, 352, 'お、重い…', 17, 'yel', 'mm', 'dark'); return title(f, sc, u)
    if id == 'blood':
        split(f); k = seg(u, .8, 5); sun(f, 238, 84, 11, u); floor(f, 206); f.rect(0, MID, W, BOT, 'night'); f.rect(0, MID - 1, W, MID + 1, 'yel'); P = runner(f, 92, 206, 132, u * 7, mouth='sad' if k > .5 else None); P[3](); sweat(f, 96, 86, 20, u, 6); f.text(190, 130, '汗がどんどん出る', 13, 'cyan', 'mm', chip=True)
        w = 40 - 17 * k; vessel(f, 0, W, 276, w, u, 22, 60 - 22 * k, 'red', 'dpink', 4); [drop(f, (u * 40 + 60 * i) % 280, 276 + (i % 3 - 1) * w * .5, 4) for i in range(round(6 - 5 * k))]; tag(f, '血管の中', y=218); cap(f, '水分がへって、量もへる', y=334) if u > 3 else None
    elif id == 'heart':
        halves(f); b = (beat(u * 1), beat(u * 1.9)); 
        for i, x in enumerate((67, 203)):
            f.text(x, 76, ('水が足りている', '脱水のとき')[i], 14, ('cyan', 'pink')[i], 'mm', chip=True); icon(f, x, 138, 34 + 5 * b[i]); f.text(x, 196, '一回で送る血', 12.5, 'white', 'mm'); n = (10, 5)[i]; f.rect(x - 48, 206, x + 48, 246, 'wall', 'gray'); [f.circ(x - 36 + 18 * (j % 5), 217 + 18 * (j // 5), 5, 'red', 'dark') for j in range(n)]
            p = (u * .7) % 1; P = [(x - 50 + 100 * z, 286 - 24 * max(0, 1 - abs(((z * (2, 4)[i]) % 1) - .5) * 9)) for z in np.linspace(0, p, max(2, int(70 * p)))]; f.line(P, ('cyan', 'pink')[i], 2); f.circ(*P[-1], 3, 'white')
        f.text(67, 316, 'ゆったり', 14, 'cyan', 'mm', chip=True); f.text(203, 316, 'バクバク', 14, 'pink', 'mm', chip=True)
    elif id == 'heat':
        k = seg(u, .6, 5); f.rect(0, 326, W, BOT, 'sand'); sun(f, 34, 92, 14, u); P = stand(f, 104, 326, 210, ((-.1, .3), (.1, .35)), neck=.2 * k, mouth='sad' if k > .4 else None); [f.line([(104 + s * (46 + 10 * j) + 3 * math.sin(u * 5 + z), 150 + 24 * z + 12 * q) for q in range(3)], 'red', 2) for s in (-1, 1) for j in range(1 + int(k > .5)) for z in range(4)] if k > .2 else None
        X, y0, y1 = 220, 110, 264; f.circ(X, 280, 18, 'white', 'dark'); rrect(f, X - 9, y0, X + 9, 276, 8, 'white'); f.circ(X, 280, 13, 'red'); f.rect(X - 4, lerp(228, 124, k), X + 4, 280, 'red'); [f.line([(X + 10, y), (X + 16, y)], 'white', 2) for y in range(124, 250, 18)]; f.text(X, 90, '体の中の熱', 13, 'white', 'mm', chip=True); f.text(X, 312, '上がっていく', 13, 'yel', 'mm', chip=True) if k > .4 else None
    elif id == 'perf':
        halves(f, 'wall', 'wall'); p = seg(u, .8, 3); [f.rect(a, 206, b, 212, 'wood', 'dark') for a, b in ((0, 133), (137, W))]; runner(f, 67, 206, 106, u * (7 - 2 * p), mouth='sad')[3](); q = osc(u, 2.4); P = stand(f, 196, 206, 106, ((.05, .3 + 2 * q), (.08, .3 + 2 * q))); dumbbell(f, *P['hand'], .6); f.circ(*P['hand'], 4, 'skin', 'dark')
        for i, x in enumerate((67, 203)): f.text(x, 76, ('長く続ける', '短い全力')[i], 14, 'yel', 'mm', chip=True); f.rect(x - 52, 236, x + 52, 254, 'dark', 'white'); v = (.95 - .5 * p, .95 - .1 * p)[i]; f.rect(x - 50, 238, x - 50 + 100 * v, 252, 'red' if v < .6 else 'yel'); f.text(x, 276, ('落ちやすい', '差は小さめ')[i], 14, ('pink', 'white')[i], 'mm', 'dark') if u > 2.6 else None
        cap(f, '長さはイメージ。研究でも結果に幅がある', y=318, c='white', s=12)
    elif id == 'over':
        halves(f); k = seg(u, 1, 4)
        for i, x in enumerate((67, 203)):
            f.text(x, 76, ('ちょうどいい', '飲みすぎ')[i], 14, ('yel', 'pink')[i], 'mm', chip=True); h = (90, 90 + 66 * k)[i]; f.rect(x - 38, 112, x + 38, 286, 'dark', 'white'); f.rect(x - 36, 284 - h, x + 36, 284, 'cyan')
            for j, (a, b) in enumerate(rnd(6, 10)): f.rect(x - 28 + 54 * a - 3, 278 - (h - 14) * b - 3, x - 28 + 54 * a + 3, 278 - (h - 14) * b + 3, 'white', 'dark')
            f.text(x, 299, ('血の塩分', 'うすまる')[i], 13.5, 'white', 'mm', chip=True)
        bottle(f, 246, 116 + 3 * br, .7, .9) if k < 1 else None; f.text(135, 319, '白い粒が塩分', 11.5, 'cyan', 'mm', chip=True); cap(f, '長い運動で、水だけ飲み続けた時など', y=338, s=12.5) if u > 3 else None
    elif id == 'end':
        f.rect(0, 326, W, BOT, 'leaf'); tips(f, u, [(lambda X, Y: (bottle(f, X, Y, 1.1, .5 + .3 * osc(u)),), 'かわいたら', '飲む'), (lambda X, Y: (salt(f, X, Y + 2, 1.1),), '塩分も', 'わすれずに'), (lambda X, Y: (f.poly([(X - 28, Y - 6), (X, Y - 24), (X + 28, Y - 6)], 'teal', 'dark'), f.rect(X - 2, Y - 6, X + 2, Y + 24, 'wood', 'dark'), f.rect(X - 14, Y + 10, X + 14, Y + 15, 'wood', 'dark')), '日かげで', '休む')])
        k = seg(u % 4, .6, 1.4) * (1 - seg(u % 4, 2.8, 3.6)); P = stand(f, 128, 326, 138, ((-.1, .15), (.35 + .6 * k, .8 + 1.85 * k)), neck=-.15 * k); bottle(f, P['hand'][0] + 5, P['hand'][1] - 4, .55, .6); f.circ(*P['hand'], 5, 'skin', 'dark'); f.text(206, 236, 'ごくごく', 14, 'cyan', 'mm', 'dark') if k > .6 else None
    return finish(f, sc, u)

def synth(tl, path): score(tl, path, 45, 2, 1.55, 36, [('title', .5, 'thud'), ('blood', .8, 'up', 67, 4, 48), ('heart', .1, 'beat', 7.2, .53), ('heat', .6, 'up', 48, 4.2, 72), ('perf', .8, 'up', 64, 2, 50), ('over', 1, 'up', 55, 2.8, 70), *[('end', .3 + i, 'blip', 72 + 3 * i) for i in range(3)]])

if __name__ == '__main__': run(HERE, 'timeline_dehydration.json', 'dehydration', draw, synth)
