#!/usr/bin/env python3
"""ドット絵科学解説ショート「休憩中に筋肉で起きること」生成スクリプト
使い方:  python3 make_video_rest.py --font NotoSansJP_700Bold.ttf [--out DIR] [--stills 秒,秒]
"""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
from engine import *

SIT = dict(title=.7, hook=.9)            # ベンチに腰を下ろす時刻（場面内）

def seated(f, x, fy, u, s=1., drop=0., calm=0.):
    """ベンチで息を整える人（右向き）。drop=腰を下ろす前の高さ、calm=落ち着き具合"""
    br = .5 - .5 * math.cos(u * lerp(5.5, 2.6, calm)); y0 = fy - 56 * s
    f.rect(x - 42 * s, fy - 40 * s, x + 34 * s, fy - 30 * s, 'dred', 'dark'); [f.rect(x + v * s - 3 * s, fy - 29 * s, x + v * s + 3 * s, fy, 'dgray', 'dark') for v in (-32, 22)]
    H0 = (x, y0 - drop); K = (x + 47 * s, fy - 52 * s - drop * .4); A = (x + 49 * s, fy - 9 * s); c = math.radians(20 - 5 * br); N = (H0[0] + math.sin(c) * 60 * s, H0[1] - math.cos(c) * 60 * s - 2 * br * s)
    for o, col, sh in ((9 * s, 'dskin', 'gray'), (0, 'skin', 'white')):
        f.poly([(A[0] + o - 9 * s, A[1] - 5 * s), (A[0] + o + 7 * s, A[1] - 5 * s), (A[0] + o + 24 * s, A[1] + 3 * s), (A[0] + o + 24 * s, A[1] + 9 * s), (A[0] + o - 9 * s, A[1] + 9 * s)], sh, 'dark')
        f.limb([(K[0] + o, K[1]), (A[0] + o, A[1])], col, 15 * s); f.limb([(H0[0] + o, H0[1]), (K[0] + o, K[1])], col, 18 * s)
    f.limb([H0, (lerp(H0[0], K[0], .6), lerp(H0[1], K[1], .6))], 'dgray', 21 * s)
    f.limb([H0, (lerp(H0[0], N[0], .92), lerp(H0[1], N[1], .92))], 'teal', (25 + 4 * br) * s); f.limb([H0, (lerp(H0[0], N[0], .08), lerp(H0[1], N[1], .08))], 'dgray', 24 * s)
    hd = (N[0] + 10 * s, N[1] - 20 * s); f.limb([N, hd], 'dskin', 10 * s); f.circ(*hd, 16 * s, 'skin', 'dark'); X, Y = map(round, hd); w = round(16 * s)
    f.d.chord([X - w, Y - w, X + w, Y + w], 165, 320, PAL['brown'], PAL['dark']); e = X + round(7 * s)
    if calm > .6: f.rect(e, Y - 2, e + 1, Y + 1, 'dark')
    else: f.line([(e - 2, Y), (e + 3, Y)], 'dark', 2)
    f.rect(X + w, Y, X + w + 1, Y + 2, 'skin'); f.circ(X + 10 * s, Y + 9 * s, max(1, (1 + 2 * br) * s), 'dred')
    E = (N[0] + 15 * s, N[1] + 34 * s); f.limb([(N[0], N[1] + 5 * s), E, (K[0] - 6 * s, K[1] - 10 * s)], 'skin', 10 * s); f.limb([(N[0], N[1] + 5 * s), (lerp(N[0], E[0], .5), lerp(N[1] + 5 * s, E[1], .5))], 'teal', 13 * s, 'dteal')
    k = (u * lerp(5.5, 2.6, calm) / math.tau) % 1             # 吐く息
    if k > .5 and s > .8:
        for i in range(3): f.circ(X + w + (10 + 30 * (k - .5) * 2 + 9 * i) * s, Y + (8 - 4 * i) * s, (4 - i * .6) * s, 'white')
    if calm < .6 and s > .8:
        for i, (dx, dy) in enumerate(((-22, -8), (-19, 6))): f.poly([(X + dx * s, Y + dy * s), (X + (dx - 3) * s, Y + (dy + 7) * s), (X + (dx + 3) * s, Y + (dy + 7) * s)], 'cyan', 'dark')
    return hd, N

def floor(f, y):
    f.rect(0, y, W, H if y > BOT else BOT, 'dgray'); f.line([(0, y), (W, y)], 'gray')

def battery(f, x, y, w, h, lv, bl=False):
    """横向きの電池。lv=残り 0..1"""
    f.rect(x + w, y + h * .3, x + w + 5, y + h * .7, 'white', 'dark'); f.rect(x, y, x + w, y + h, 'dark', 'white'); c = 'green' if lv > .55 else ('yel' if lv > .28 else 'red')
    n = 6; g = (w - 6) / n
    for i in range(n):
        q = clamp(lv * n - i)
        if q > .02: f.rect(x + 4 + i * g, y + 4, x + 4 + i * g + (g - 3) * q, y + h - 4, 'white' if bl and i == int(lv * n) else c)

def curl(f, x, y, a, s=1.):
    """腕を曲げる動き。a=0 伸ばす / 1 曲げる。力こぶの筋肉が透けて見える"""
    S = (x, y); E = (x + 6 * s, y + 74 * s); r = math.radians(lerp(12, 132, a)); Hd = (E[0] + math.sin(r) * 66 * s, E[1] + math.cos(r) * 66 * s)
    f.poly([(x - 60 * s, y - 34 * s), (x + 4 * s, y - 28 * s), (x + 22 * s, y - 6 * s), (x + 2 * s, BOT + 4), (x - 60 * s, BOT + 4)], 'teal', 'dark')
    f.limb([S, E], 'skin', 34 * s); f.limb([E, Hd], 'skin', 24 * s); f.circ(*S, 23 * s, 'teal', 'dteal')
    m = (lerp(S[0], E[0], .5) + (5 + 5 * a) * s, lerp(S[1], E[1], .56)); w = lerp(9, 16, a) * s; h = lerp(29, 22, a) * s
    f.d.ellipse([round(m[0] - w), round(m[1] - h), round(m[0] + w), round(m[1] + h)], PAL['red'], PAL['dark'])
    for v in (-.45, 0, .45): f.line([(m[0] + v * w, m[1] - h * .65), (m[0] + v * w * 1.2, m[1]), (m[0] + v * w, m[1] + h * .65)], 'pink')
    n = (math.cos(r), -math.sin(r))
    f.line([(Hd[0] - n[0] * 24 * s, Hd[1] - n[1] * 24 * s), (Hd[0] + n[0] * 24 * s, Hd[1] + n[1] * 24 * s)], 'gray', 6 * s)
    for q in (-1, 1): f.circ(Hd[0] + n[0] * 24 * s * q, Hd[1] + n[1] * 24 * s * q, 13 * s, 'dgray', 'dark')
    f.circ(*Hd, 11 * s, 'skin', 'dark')

LV = lambda x: 1 - .88 * (.62 * math.exp(-x / .1) + .38 * math.exp(-x / .62))   # 予備の戻り方（模式）

def two(f, fonts, fn):
    """左右2枚を仕切って並べる"""
    for i, x in enumerate((0, 135)):
        g = Frame('wall', fonts); fn(g, i); f.im.paste(g.im.crop((0, 0, 135, H)), (x, 0))
        for q in g.texts: f.texts.append((q[0] + x,) + q[1:])
    f.d = ImageDraw.Draw(f.im); f.rect(134, TOP, 136, BOT, 'yel')

def draw(sc, t, u, fonts):
    id = sc['id']; bl = int(u * 6) % 2 == 0
    if id == 'card': return card(sc, u, fonts)
    f = Frame('bg', fonts); k = u - SIT.get(id, 0); drop = 34 * (1 - seg(u, .2, SIT[id])) if id in SIT else 0
    if id == 'title':
        stars(f, t, 0, 60); floor(f, 432); seated(f, 108, 432, u, 1.3, drop * 1.2)
        if u > 1: battery(f, 178, 196, 62, 30, .12 + .5 * seg(u, 1.1, 2.9), bl)
        f.text(W / 2, 74 - 8 * (1 - seg(u, 0, .25)), sc['lines'][0], 27, 'white', 'mm', 'dark')
        f.text(W / 2, 113 - 8 * (1 - seg(u, .1, .35)), sc['lines'][1], 30, 'yel', 'mm', 'dark')
        if u > .5: f.text(W / 2, 148, sc['sub'], 14.5, 'beige', 'mm')
        return f
    if id == 'end':
        stars(f, t, 0, 56)
        for i, l in enumerate(sc['lines']):
            if u > .15 + .3 * i: f.text(W / 2, 78 + 35 * i, l, (29, 24)[i], 'white', 'mm', 'dark')
        if u > .8: f.text(W / 2, 155, sc['accent'], 23, 'yel', 'mm', 'dark')
        if u > 1.3: f.text(W / 2, 188, sc['sub'], 14, 'beige', 'mm')
        floor(f, 432); seated(f, 108, 432, u, 1.3, 0, 1); battery(f, 184, 216, 62, 30, .6 + .4 * seg(u, .4, 3), bl and u < 3)
        return f
    if id == 'hook':
        f.rect(0, TOP, W, BOT, 'wall'); [f.rect(x, 74, x + 42, 108, 'bg', 'dgray') for x in range(18, W, 58)]; floor(f, 318)
        seated(f, 104, 318, u, 1.12, drop)
        f.line([(196, 306), (262, 306)], 'gray', 5); [f.circ(x, 300, 17, 'dgray', 'dark') for x in (212, 246)]; [f.circ(x, 300, 5, 'gray', 'dark') for x in (212, 246)]
        if k > .5: f.text(214, 142, 'ハァ', 22, 'white', 'mm', 'dark')
        if k > 1.3: f.text(228, 178, 'ハァ', 18, 'white', 'mm', 'dark')
    elif id == 'drain':
        f.rect(0, TOP, W, BOT, 'bg'); q = seg(u, .8, 5.6); a = .5 - .5 * math.cos(u * lerp(5.5, 3.4, q)); curl(f, 56, 122, a, 1.05)
        f.text(202, 86, '予備の電池', 14, 'yel', 'mm', chip=True); battery(f, 160, 104, 82, 44, 1 - .86 * q, bl and .02 < q < .98)
        f.text(202, 192, '動く燃料（ATP）', 12, 'cyan', 'mm', chip=True); f.rect(160, 210, 246, 234, 'dark', 'white'); f.rect(164, 214, lerp(164, 242, 1 - .26 * q), 230, 'cyan')
        if .1 < q < .97:                                      # 予備から燃料へ
            for i in range(3): y = 154 + (u * 24 + i * 9) % 24; f.poly([(196, y), (208, y), (202, y + 6)], 'yel')
        if q > .5: f.text(202, 252, '減り方は小さめ', 12.5, 'white', 'mm', chip=True)
        if u > .4: label(f, 14, 326, '筋肉', (66, 168), 'white', frm=(30, 323))
        f.text(202, 332, 'イメージ図', 11, 'white', 'mm', chip=True)
    elif id == 'oxygen':
        f.rect(0, TOP, W, BOT, 'bg'); br = .5 - .5 * math.cos(u * 4)
        f.line([(72, 74), (72, 112)], 'dark', 13); f.line([(72, 74), (72, 112)], 'dskin', 10); [f.line([(66, y), (78, y)], 'beige') for y in range(76, 112, 6)]
        for q in (-1, 1):                                     # 肺
            w = 1 + .1 * br; P = [(5, 6), (17, -14), (31, -2), (41, 30), (42, 62), (26, 58), (8, 66), (7, 30)]
            f.poly([(72 + q * x * w, 114 + y * w) for x, y in P], 'pink', 'dark'); f.line([(72, 110), (72 + q * 18, 130), (72 + q * 28, 158)], 'dpink', 3)
        path = [(72, 176), (72, 214), (112, 240), (150, 246), (182, 262)]
        f.line(path, 'dark', 20); f.line(path, 'red', 18); f.line(path, 'dred', 12); L = [math.dist(a, b) for a, b in zip(path, path[1:])]; tot = sum(L)
        def at(d):
            for a, b, l in zip(path, path[1:], L):
                if d <= l: return lerp(a[0], b[0], d / l), lerp(a[1], b[1], d / l)
                d -= l
            return path[-1]
        for i in range(8):
            d = (u * 46 + i * tot / 8) % tot; x, y = at(d); f.circ(x, y, 5, 'red', 'dark'); f.circ(x + 3, y - 4, 3, 'cyan', 'dark')
        for i in range(4):                                    # 吸いこむ酸素
            z = (u * .8 + i / 4) % 1; f.circ(72 + 9 * math.sin(i * 2 + u), 62 + 46 * z, 3, 'cyan', 'dark')
        f.d.ellipse([158, 232, 262, 300], PAL['red'], PAL['dark']); [f.line([(170, 266 + v), (210, 266 + v * 1.5), (250, 266 + v)], 'pink') for v in (-16, -6, 6, 16)]
        lv = .14 + .74 * seg(u, .8, 5.8); battery(f, 176, 250, 64, 32, lv, bl and lv < .86)
        if u > .4: label(f, 130, 92, '肺（はい）', (100, 128), 'white', frm=(140, 109))
        f.text(256, 330, '心臓は省略した図', 11, 'white', 'ra', chip=True)
        if u > 1.0: label(f, 14, 262, '血管', (78, 214), 'yel', frm=(30, 259)); f.circ(22, 338, 4, 'cyan', 'dark'); label(f, 32, 329, '酸素', None, 'cyan')
        if u > 1.6: f.text(210, 314, '予備が戻る', 14, 'yel', 'mm', chip=True); label(f, 256, 206, '筋肉', None, 'white', 'ra')
    elif id == 'curve':
        f.rect(0, TOP, W, BOT, 'bg'); x0, y0, x1, y1 = 34, 92, 250, 292; f.rect(x0, y0, x1, y1, 'dark', 'gray'); q = seg(u, .5, 4.6) * .4 + .6 * clamp((u - .5) / 4.1); n = int(q * (x1 - x0 - 8))
        Y = lambda v: lerp(y1 - 6, y0 + 18, v); f.line([(x0 + 1, Y(1)), (x1 - 1, Y(1))], 'dgray'); pts = [(x0 + 4 + i, Y(LV(i / (x1 - x0 - 8)))) for i in range(n + 1)]
        for x, y in pts: f.line([(x, y), (x, y1 - 1)], 'dteal')
        if n: f.line(pts, 'yel', 3)
        f.circ(*pts[-1], 5, 'white', 'dark'); battery(f, 150, 236, 78, 38, LV(n / (x1 - x0 - 8)), bl and q < 1)
        f.text(x0, 70, '予備の量', 12.5, 'white', chip=True); f.text(x1, 300, '時間 →', 12.5, 'white', 'ra', chip=True); f.text(x0, 330, 'イメージ図', 11, 'white', chip=True)
        if q > .16: f.text(116, 212, 'はじめは速い', 14, 'yel', 'mm', chip=True)
        if q > .62: f.text(194, 152, 'あとはゆっくり', 13, 'cyan', 'mm', chip=True)
    elif id == 'next':
        def pan(g, i):
            floor(g, 208); c = ('yel', 'cyan')[i]; end = (1.5, 3.2)[i]; q = seg(u, .4, end); lv = .12 + (.36, .78)[i] * q
            seated(g, 46, 208, u, .72, 0, q if i else .2); battery(g, 26, 222, 76, 32, lv, bl and .02 < q < .98)
            g.text(67, 78, ('短い休み', '長めの休み')[i], 18, c, 'mm', 'dark')
            m = clamp(int((u - 3.5) / .22) + 1, 0, (4, 8)[i]) if u > 3.5 else 0
            for j in range(8): X, Z = 28 + (j % 4) * 26, 284 + (j // 4) * 22; g.circ(X, Z, 8, c if j < m else None, 'gray')
            if u > 3.3: g.text(67, 266, '次のセット', 11, 'white', 'mm', chip=True)
            if u > 5.2: g.text(67, 335, ('回数が減りやすい', '回数を保ちやすい')[i], 13, c, 'mm', chip=True)
        two(f, fonts, pan)
    elif id == 'tips':
        stars(f, t, TOP + 4, BOT - 4); n = sum(u > .3 + 1.7 * i for i in range(3))
        for i, (a, b) in enumerate((('重い種目は長めに', '次も力を出しやすい'), ('短すぎに注意', '筋肉づくりで少し不利かも'), ('軽く動くのも一案', '合うかどうかは試しながら'))[:n]):
            y = 106 + 98 * i; f.rect(14, y - 42, 84, y + 42, 'dark', 'yel'); v = u - .3 - 1.7 * i
            if i == 0:
                f.line([(19, y), (79, y)], 'gray', 4); [f.rect(x - 3, y - h, x + 3, y + h, 'dgray', 'white') for x, h in ((26, 20), (34, 27), (64, 27), (72, 20))]
            if i == 1:                                        # 砂時計
                z = (v * .35) % 1; f.poly([(33, y - 26), (65, y - 26), (51, y), (65, y + 26), (33, y + 26), (47, y)], 'cyan', 'white')
                f.poly([(35 + 13 * z, y - 24 + 22 * z), (63 - 13 * z, y - 24 + 22 * z), (49, y - 1)], 'amb'); f.poly([(35, y + 25), (63, y + 25), (49, y + 25 - 18 * z)], 'amb'); f.line([(49, y), (49, y + 22)], 'amb')
                for q in (-29, 29): f.rect(29, y + q - 3, 69, y + q + 3, 'brown', 'white')
            if i == 2:                                        # 歩く人
                w = math.sin(v * 5); Hp = (47, y + 4)
                for q, c in ((-w, 'dgray'), (w, 'blue')): f.limb([Hp, (Hp[0] + 3 + 8 * q, y + 18), (Hp[0] + 14 * q, y + 33)], c, 7)
                f.limb([(49, y - 14), (49 - 11 * w, y + 1)], 'skin', 5); f.limb([Hp, (49, y - 14)], 'teal', 13); f.circ(51, y - 27, 9, 'skin', 'dark'); f.d.chord([42, y - 36, 60, y - 18], 165, 320, PAL['brown'], PAL['dark'])
            f.text(94, y - 24, a, 18, 'yel', outline='dark'); f.text(94, y + 6, b, 13, 'white')
    bands(f, sc, u)
    return f

def synth(tl, path):
    s = Synth(tl['duration'], 11); at = {}; [at.setdefault(c['id'], c['start']) for c in tl['scenes']]
    # Cm-A♭-E♭-B♭。予備が減る場面だけ Cm-Fm-A♭-G で緊張を出す
    ch = [(48, (60, 63, 67)), (44, (60, 63, 68)), (51, (58, 63, 67)), (46, (58, 62, 65))]; dk = [(48, (60, 63, 67)), (41, (60, 65, 68)), (44, (60, 63, 68)), (43, (59, 62, 67))]
    me = [[75, 0, 79, 0, 84, 79, 75, 0], [80, 0, 75, 72, 0, 75, 80, 0], [79, 0, 75, 0, 82, 79, 75, 0], [77, 0, 74, 0, 82, 0, 77, 74]]
    md = [[72, 0, 0, 75, 0, 0, 72, 0], [72, 0, 0, 68, 0, 0, 0, 0], [75, 0, 0, 72, 0, 0, 75, 0], [74, 0, 0, 71, 0, 0, 0, 0]]
    dark = lambda t: at['drain'] - .8 <= t < at['oxygen'] - .8
    s.bgm(lambda t: dk if dark(t) else ch, lambda t: md if dark(t) else me)
    s.scene_sfx(tl['scenes'])
    for id, d in SIT.items(): s.add(at[id] + d, s.tone(48, .25, kind='tri', dec=11, end=30), .7); s.add(at[id] + d, s.noise(.09, 38, 5), .3)
    for i in range(3): s.add(at['hook'] + 1.5 + 1.15 * i, s.noise(.45, 7, 2) * np.linspace(.2, 1, int(.45 * s.sr))[::-1], .1)   # 息
    s.add(at['drain'] + .8, s.tone(76, 4.8, .5, dec=.15, end=55), .045); s.add(at['oxygen'] + .8, s.tone(55, 5., .5, dec=.15, end=74), .045); s.add(at['oxygen'] + 5.8, s.tone(84, .4, .25, dec=7), .14)
    s.add(at['curve'] + .5, s.tone(58, 1.2, .5, dec=.6, end=72), .06); s.add(at['curve'] + 1.7, s.tone(72, 2.9, .5, dec=.4, end=77), .05)
    for i in range(8): s.add(at['next'] + 3.5 + .22 * i, s.tone(72 + i, .12, .25, dec=16), .12 if i < 4 else .08)
    for i in range(3): s.add(at['tips'] + .3 + 1.7 * i, s.tone(75 + 3 * i, .22, .25, dec=10), .14)
    for i, m in enumerate((67, 72, 75, 79, 84, 87)): s.add(tl['duration'] - 1.6 + .05 * i, s.tone(m, 1.4, .25, dec=2.6), .07)
    s.save(path)

if __name__ == '__main__': run(HERE, 'timeline_rest.json', 'rest_interval', draw, synth)
