#!/usr/bin/env python3
"""ドット絵科学解説ショート「筋トレ直後は風邪を引きやすい？」生成スクリプト
使い方:  python3 make_video_cold.py --font NotoSansJP_700Bold.ttf [--out DIR] [--stills 秒,秒]
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
from parts import *

def draw(sc, t, u, fonts):
    id = sc['id']; f = Frame('wall', fonts); br = sway(u)
    if id == 'title':
        floor(f, 420); k = seg(u, 1.3, 1.5) * (1 - seg(u, 2, 2.4)); P = stand(f, 96, 420, 236, ((-.1, .2), (.3 + .5 * k, .6 + 1.9 * k)), neck=.35 * k, eyes='shut' if k > .3 else 'open')
        [virus(f, 205 + 30 * math.sin(u + i * 2.1), 220 + 58 * i + 8 * math.sin(u * 2 + i), 12, u) for i in range(3)]
        if k > .3: f.text(190, 184, 'ハクション！', 17, 'yel', 'mm', 'dark'); [f.line([(138, 214 + 9 * j), (152 + 4 * br, 212 + 14 * j)], 'cyan', 2) for j in (-1, 0, 1)]
        return title(f, sc, u)
    if id == 'old':
        k = seg(u, 1, 2.4); floor(f, 326); stand(f, 60, 326, 190, mouth='sad' if k > .6 else None); f.rect(126, 96, 246, 262, 'wood', 'dark'); f.rect(132, 102, 240, 256, 'cyan', 'dark')
        for s in (0, 1): w = 54 * (1 - .8 * k); x = 132 if s == 0 else 240 - w; f.rect(x, 102, x + w, 256, 'white', 'wood'); f.rect(x + 4, 106, x + w - 4, 252, 'cyan') if w > 14 else None
        if k > .3: [virus(f, 186 - 52 * k * ((i % 3) / 2) + 6 * br, 130 + 44 * i, 11, u) for i in range(3)]
        f.text(186, 84, '免疫の窓', 13, 'white', 'mm', chip=True); cap(f, 'ウイルスが入り放題？', x=178, y=300) if u > 2.6 else None
    elif id == 'count':
        split(f); r = .63 * seg(u, .5, 3) + .37 * seg(u, 5.6, 7); g = lambda k: .4 + .5 * math.exp(-((k - .32) / .13) ** 2) - .26 * math.exp(-((k - .62) / .12) ** 2)
        lv = g(r); f.rect(0, TOP, W, MID - 2, 'night'); vessel(f, 0, W, 136, 36, u, int(max(3, 34 * lv - 5)), 46, 'white', 'dpink', 3); tag(f, '血管の中の免疫細胞'); f.rect(0, MID - 1, W, MID + 1, 'yel')
        f.rect(70, 226, 140, 318, 'wall'); graph(f, 24, 232, 240, 318, [g], r); f.text(105, 334, '運動中', 12.5, 'cyan', 'mm', chip=True); f.text(196, 334, '終わったあと', 12.5, 'white', 'mm', chip=True) if r > .5 else None
        if r > .61: label(f, 206, 238, 'へった！', (157, 300), 'pink', 'mm', (196, 246))
    elif id == 'move':
        f.rect(0, TOP, W, BOT, 'night'); k = seg(u, 1.4, 4.4); f.rect(124, TOP, 146, BOT, 'dark'); f.rect(126, TOP, 144, BOT, 'dpink'); tag(f, '血管', 135, 76, 'white', 'mm')
        for s in (-1, 1): ell(f, 58 + s * 23, 150, 20, 42, 'stom'); f.line([(58, 104), (58 + s * 12, 130)], 'tendon', 4)
        gut(f, 212, 236, 1); f.text(58, 210, '肺', 14, 'white', 'mm', chip=True); f.text(212, 296, '腸', 14, 'white', 'mm', chip=True)
        for i, (a, b) in enumerate(rnd(4, 12)):
            sx, sy = 135, TOP + 20 + (b * 280 + u * 30) % 270; L = i % 2; tx, ty = (36 + 44 * (a > .5), 124 + 52 * b) if L else (188 + 48 * a, 238 + 13 * int(b * 4)); q = seg(k, .05 * i, .4 + .05 * i); cell(f, lerp(sx, tx, q), lerp(sy, ty, q) + br, 7, 'teal')
        if u > 4.4: cap(f, '持ち場を見回っている？')
    elif id == 'mix':
        f.rect(0, TOP, W, BOT, 'night')
        for i, (n, w_) in enumerate((('運動', '少し休めば平気？'), ('寝不足', ''), ('疲れ・ストレス', ''), ('人ごみ', ''))):
            if u < .3 + .9 * i: continue
            x, y = 8 + 130 * (i % 2), 64 + 112 * (i // 2); f.rect(x, y, x + 124, y + 106, 'wall', 'gray'); c = x + 62; f.text(c, y + 94, n, 13.5, 'yel', 'mm')
            if i == 0: runner(f, c, y + 82, 70, u * 7)[3]()
            elif i == 1: moon(f, x + 24, y + 22, 9, 'wall'); face(f, c + 8, y + 46, 22, 'tired'); f.line([(c - 5, y + 54), (c + 3, y + 56)], 'purp', 2); f.line([(c + 12, y + 56), (c + 20, y + 54)], 'purp', 2)
            elif i == 2: face(f, c, y + 48, 22, 'bad'); [f.line([(c + 30 + 5 * j, y + 24 + 3 * j), (c + 34 + 5 * j, y + 16 + 3 * j)], 'red', 2) for j in range(3)]
            else: [face(f, x + 24 + 25 * j, y + 36 + 26 * q + (6 if j % 2 else 0), 10, 'ok') for q in range(2) for j in range(4)]; virus(f, x + 62 + 22 * br, y + 18, 6, u)
        if u > 4.2: f.text(135, 320, '運動だけのせい、とは言い切れない', 13, 'white', 'mm', chip=True)
    elif id == 'habit':
        halves(f, 'wall', 'night'); f.rect(0, 280, 134, BOT, 'leaf'); sun(f, 108, 88, 11, u); runner(f, 64, 282, 158, u * 6)[3](); moon(f, 240, 88, 11); bed(f, 146, 262, 236); [f.text(180 + 14 * j, 200 - 14 * j - 3 * br, 'z', 12 + 2 * j, 'white', 'mm') for j in range(3)]
        f.text(67, 306, 'ほどよく動く', 14, 'yel', 'mm', chip=True); f.text(203, 306, 'しっかり眠る', 14, 'yel', 'mm', chip=True)
        if u > 2.4: cap(f, '寝不足の人は、風邪を引きやすかった', c='white', s=12.5)
    elif id == 'end':
        floor(f, 326); tips(f, u, [(lambda X, Y: ([drop(f, X - 10 + 10 * j, Y - 12 + (u * 24 + 7 * j) % 16, 3) for j in range(3)], f.circ(X - 9, Y + 14, 9, 'skin', 'dark'), f.circ(X + 9, Y + 14, 9, 'skin', 'dark'), f.rect(X - 14, Y - 26, X + 14, Y - 20, 'gray', 'dark')), '手を', '洗う'), (lambda X, Y: (moon(f, X, Y, 17),), 'よく', '眠る'), (lambda X, Y: (bowl(f, X, Y, 1, 'red'),), 'しっかり', '食べる')])
        stand(f, 135, 326, 138, ((-.1, .15), (.4, 2.5 + .15 * br))); f.text(206, 230, 'またあした', 14, 'yel', 'mm', 'dark') if u > 3.4 else None
    return finish(f, sc, u)

def synth(tl, path): score(tl, path, 48, 3, 1.6, 31, [('title', 1.35, 'noise', 5, .5), ('old', 1, 'up', 60, 1.4, 48), ('count', .5, 'up', 57, 1.8, 72), ('count', 2.4, 'up', 72, 1.6, 52), ('move', 1.4, 'up', 60, 3, 76), *[('mix', .3 + .9 * i, 'blip', 69 + 2 * i) for i in range(4)], ('habit', .4, 'ding'), *[('end', .3 + i, 'blip', 72 + 3 * i) for i in range(3)]])

if __name__ == '__main__': run(HERE, 'timeline_cold.json', 'cold_immunity', draw, synth)
