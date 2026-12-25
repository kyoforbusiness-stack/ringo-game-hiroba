#!/usr/bin/env python3
"""ドット絵科学解説ショート「体が柔らかいとケガは減る？」生成スクリプト
使い方:  python3 make_video_flex.py --font NotoSansJP_700Bold.ttf [--out DIR] [--stills 秒,秒]
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
from parts import *

mix = lambda A, B, k: tuple(mix(a, b, k) if isinstance(a, tuple) else lerp(a, b, k) for a, b in zip(A, B))
RUN = (.1, ((-.4, -.9), (.5, .2)), ((.6, 1.9), (-.6, .7)))                                           # 胴, 脚(奥,手前), 腕
TRIP = (.7, ((-.7, -1.8), (1.05, .1)), ((1., 1.6), (.5, 1.2)))
SAFE = (.05, ((-.15, -.25), (.2, .05)), ((.3, 1.2), (.1, .9)))

def draw(sc, t, u, fonts):
    id = sc['id']; f = Frame('wall', fonts); br = sway(u)
    if id == 'title':
        floor(f, 420); k = osc(u, 2.6); a = .25 + .55 * k; f.rect(20, 416, 250, 422, 'purp', 'dark')
        P = figure(f, 96, 398, 250, a, ((1.5, 1.54), (1.5, 1.54)), ((1.2, 1.3), (1.2, 1.3)), foot=1.6, eyes='shut' if k > .6 else 'open', mouth='sad' if k > .6 else None)
        if k > .6: f.text(188, 226, 'いたた…', 16, 'yel', 'mm', 'dark')
        return title(f, sc, u)
    if id == 'trip':
        track(f, 322, min(u, 1.2) * .8 + .2 * max(0, min(u - 1.2, .8))); f.poly([(104, 324), (110, 312), (122, 311), (128, 324)], 'gray', 'dark')
        k1, k2 = seg(u, .9, 1.4), seg(u, 2.6, 3.4); p = mix(mix(RUN, TRIP, k1), SAFE, k2); figure(f, 64 + 8 * k1, 0, 166, *p, ground=322, mouth='open' if u > .9 and u < 3 else None)
        if .9 < u < 2.6: burst(f, 116, 304, 9); big(f, 'おっと！', 70, 92)
        if u > 3.4: big(f, 'セーフ', 70, 92)
        f.rect(164, 100, 262, 236, 'night', 'yel'); f.text(213, 113, '関節の動き', 12.5, 'white', 'mm'); X, Y = 180, 214; g = .45 + .2 * osc(u, 5) * (1 - k1) + .5 * k1 - .45 * k2     # 扇の目盛り
        for i in range(25): a = i / 24 * 1.45; f.line([(X + 46 * math.cos(a), Y - 62 * math.sin(a)), (X + 56 * math.cos(a), Y - 74 * math.sin(a))], 'red' if i > 19 else 'teal', 3)
        f.line([(X, Y), (X + 52 * math.cos(g * 1.45), Y - 69 * math.sin(g * 1.45))], 'yel', 4); f.circ(X, Y, 5, 'yel', 'dark'); f.text(258, 150, '限界', 11, 'red', 'ra')
        if 1.4 < u < 3: f.text(213, 252, 'いつもの範囲をこえる', 9.5, 'yel', 'mm', chip=True)
    elif id == 'why':
        split(f); k = seg(u, 1.6, 5); q = osc(u, 2.2); a = .5 + (.35 + .4 * k) * q                                     # 上：前屈が深くなる
        floor(f, 200); f.rect(0, MID, W, BOT, 'night'); figure(f, 92, 190, 130, a, ((1.5, 1.54), (1.5, 1.54)), ((1.2, 1.3), (1.2, 1.3)), foot=1.6)
        tag(f, '伸ばす練習を続けると'); f.rect(0, MID - 1, W, MID + 1, 'yel')
        w = 90 + (14 + 30 * k) * q; muscle(f, 30 + w / 2, 292, w, 17 - 3 * q); L = 146 + 32 * k; f.line([(L, 258), (L, 318)], 'red', 3); f.text(L, 246, '「もう限界」の線', 11.5, 'red', 'mm', chip=True)
        brain(f, 232, 292, .8); f.line([(L + 6, 292), (208, 292)], 'yel', 2)
        if u > 3.6: cap(f, '脳が「まだ平気」と感じやすくなる')
        tag(f, '有力な説', 262, 220, 'pink', 'ra')
    elif id == 'study':
        halves(f); f.text(67, 74, 'ストレッチだけ', 14, 'white', 'mm', chip=True); f.text(203, 74, '筋トレ', 14, 'yel', 'mm', chip=True); p = seg(u, 1, 3.4)
        for i, x in enumerate((67, 203)):
            n = (11.6, 4)[i]; hurt = 12 - (12 - n) * p
            for j in range(12):
                X, Y = x - 42 + 28 * (j % 4), 118 + 42 * (j // 4); bad = j < hurt; face(f, X, Y, 11, 'bad' if bad else 'ok')
                if bad: f.line([(X - 6, Y - 5), (X + 6, Y - 2)], 'white', 3)
        if u > 3.4: f.text(67, 246, 'ほとんど変わらず', 13.5, 'pink', 'mm', chip=True); f.text(203, 246, '大きくへった', 14, 'yel', 'mm', chip=True)
        if u > .6: f.text(135, 276, 'ケガをした人（人数はイメージ）', 12, 'white', 'mm', chip=True)
        if u > 5: f.text(135, 306, 'スポーツをする人の研究が中心', 12.5, 'cyan', 'mm', chip=True)
    elif id == 'brake':
        split(f); floor(f, 206); f.rect(0, MID, W, BOT, 'night'); f.rect(0, MID - 1, W, MID + 1, 'yel'); q = osc(u, 1.8)                          # しゃがみながらこらえる
        P = figure(f, 86, 0, 134, .1 + .5 * q, ((1.25 * q, -.55 * q), (1.25 * q, -.55 * q)), ((.7, 1.7), (.7, 1.7)), ground=206); dumbbell(f, P['hand'][0] + 2, P['hand'][1], .7); f.circ(*P['hand'], 5, 'skin', 'dark')
        arrow(f, 184, 128 + 8 * q, 1, 1.4); f.text(200, 114, 'ゆっくり', 14, 'yel'); f.text(200, 134, '下ろす', 14, 'yel')
        w = 110 + 60 * q; muscle(f, 135, 284, w, 21 - 4 * q); [arrow(f, 135 + s * (w / 2 + 26 + 4 * q), 284, 0 if s > 0 else 2) for s in (-1, 1)]
        tag(f, '伸ばされる太もも', y=220); cap(f, 'それでも、力を出し続ける') if u > 2 else None
    elif id == 'balance':
        floor(f, 318); f.rect(60, 310, 150, 319, 'teal', 'dark'); w = .09 * sway(u, 5) * (1 - .7 * seg(u, 1, 4))
        figure(f, 100, 0, 214, w, ((1.1, -.5), (-.02 - w, -.02 - w)), ((-1.3 + w * 3, -1.5), (1.35 + w * 3, 1.5)), ground=310)
        f.line([(100, 96), (100, 306)], 'cyan', 1); f.text(214, 130, 'ゆれを', 15, 'white', 'mm', 'dark'); f.text(214, 152, '感じて', 15, 'white', 'mm', 'dark')
        if u > 1.8: f.text(214, 192, 'すぐ直す', 17, 'yel', 'mm', 'dark')
        if u > 3.4: f.text(214, 232, 'ケガがへった', 12.5, 'cyan', 'mm', chip=True); f.text(214, 250, '研究がある', 12.5, 'cyan', 'mm', chip=True)
    elif id == 'end':
        floor(f, 326); tips(f, u, [(lambda X, Y: dumbbell(f, X, Y + 2 * br, 1.3), '筋トレで', '強くする'), (lambda X, Y: stand(f, X, 134, 62), 'バランスを', '練習する'),
            (lambda X, Y: figure(f, X - 14, Y + 14, 60, .5 + .2 * br, ((1.5, 1.54), (1.5, 1.54)), ((1.2, 1.3), (1.2, 1.3))), '柔らかさは', '必要な分')])
        track(f, 326, u * .8); f.rect(0, BOT, W, H, 'dark'); runner(f, 135, 332, 138, u * 8)[3]()
    return finish(f, sc, u)

def synth(tl, path): score(tl, path, 50, 0, 1.5, 21, [('trip', .9, 'thud'), ('trip', 3.4, 'ding'), ('why', 1.6, 'up', 57, 3.2, 69), ('study', 3.4, 'ding'), ('brake', .4, 'up', 62, 1.6, 50), ('brake', 3.8, 'up', 62, 1.6, 50), ('balance', 1.8, 'blip', 76), *[('end', .3 + i, 'blip', 72 + 3 * i) for i in range(3)]])

if __name__ == '__main__': run(HERE, 'timeline_flex.json', 'flexibility', draw, synth)
