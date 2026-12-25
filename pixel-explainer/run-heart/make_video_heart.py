#!/usr/bin/env python3
"""ドット絵科学解説ショート「走ると心臓が大きくなる理由」生成スクリプト
使い方:  python3 make_video_heart.py --font NotoSansJP_700Bold.ttf [--out DIR] [--stills 秒,秒]
"""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
from engine import *
PAL.update(night=(30, 40, 84), musc=(206, 66, 70), stiff=(150, 126, 134), track=(176, 84, 62))
MID = 212
beat = lambda t: max(0, math.sin(t * math.tau)) ** 3              # 1周期に一回の拍（0〜1）

def icon(f, x, y, r, c='red'):
    """ハート形の小さな心臓"""
    P = [(x + r * 1.05 * math.sin(a) ** 3, y - r * (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)) / 16) for a in np.arange(40) / 40 * math.tau]
    f.poly(P, c, 'dark'); f.rect(x - r * .55, y - r * .45, x - r * .3, y - r * .2, 'white')

def drop(x, y, w, h):
    """下がすぼまった部屋の形"""
    return [(x + w * math.cos(a) * (1 - .42 * max(0, math.sin(a)) ** 1.6), y + h * math.sin(a)) for a in np.arange(36) / 36 * math.tau]

def lv(f, x, y, w, h, wall, c='musc', blood='dred', tube=1.):
    """左心室の断面。w,h=部屋の半径、wall=壁の厚さ"""
    k = 9 * tube; top = y - h - wall
    for q, col in ((-1, 'red'), (1, 'pink')): f.limb([(x + q * w * .5, y - h * .5), (x + q * w * .62, top - 6 * tube), (x + q * (w * .62 + 7 * tube), top - 20 * tube)], col, k)
    f.poly(drop(x, y, w + wall, h + wall), c, 'dark'); f.poly(drop(x, y, w, h), blood, 'dark')
    for q in (-1, 1): f.line([(x + q * w * .5, y - h * .62), (x + q * w * .58, top)], 'red' if q < 0 else 'pink', k * .8)

def cells(f, x, y, w, h, n, u, r=2, seed=1):
    rng = np.random.RandomState(seed)
    for a, b in rng.rand(n, 2): q = a * math.tau + u * .5; k = math.sqrt(b) * .82; f.circ(x + w * k * math.cos(q) * .85, y + h * k * math.sin(q) * .85, r, 'red')

def ground(f, y, u, c='track'):
    f.rect(0, y, W, BOT, c); [f.rect((i * 54 - u * 120) % 324 - 40, y + 10, (i * 54 - u * 120) % 324 - 14, y + 12, 'white') for i in range(6)]

def arrow(f, x, y): f.poly([(x - 5, y - 7), (x + 5, y), (x - 5, y + 7)], 'yel', 'dark')

def pulse(f, x0, x1, y, t, per, c):
    """脈の線。per=一拍の幅（px）"""
    P = []
    for x in range(int(x0), int(x1) + 1, 2): k = ((x - x0) / per) % 1; P.append((x, y - (18 * max(0, 1 - abs(k - .5) / .07) - 7 * max(0, 1 - abs(k - .62) / .05))))
    n = max(2, int(len(P) * clamp(t))); f.line(P[:n], 'dark', 5); f.line(P[:n], c, 3); f.circ(*P[n - 1], 4, 'white', 'dark')

def draw(sc, t, u, fonts):
    id = sc['id']; f = Frame('bg', fonts); br = math.sin(u * 2.4)
    if id == 'title':
        f.rect(0, 0, W, H, 'wall'); f.rect(0, 440, W, H, 'track'); [f.rect((i * 54 - u * 130) % 324 - 40, 456, (i * 54 - u * 130) % 324 - 14, 458, 'white') for i in range(6)]
        c, J, A, near = runner(f, 132, 446, 250, u * 9); b = beat(u * 2.6); near(); icon(f, c[0], c[1], 13 + 6 * b)
        if b > .4: [f.line([(c[0] + math.cos(a) * 26, c[1] + math.sin(a) * 26), (c[0] + math.cos(a) * 33, c[1] + math.sin(a) * 33)], 'yel', 2) for a in np.arange(8) / 8 * math.tau]
        if u > .9: f.text(44, 250, 'ドクッ', 17, 'yel', 'mm', 'dark')
        f.text(W / 2, 52 - 8 * (1 - seg(u, 0, .25)), sc['lines'][0], 32, 'white', 'mm', 'dark')
        f.text(W / 2, 96 - 8 * (1 - seg(u, .1, .35)), sc['lines'][1], 35, 'yel', 'mm', 'dark')
        if u > .5: f.text(W / 2, 144, sc['sub'], 16, 'white', 'mm', chip=True)
        return f
    if id == 'back':
        f.rect(0, TOP, W, BOT, 'wall'); ground(f, 322, u); c, J, A, near = runner(f, 88, 330, 220, u * 9, pants='dgray'); near()
        b = beat(u * 2.6); L = [J['near'][2], J['near'][1], J['near'][0], c]
        for j in range(9):                                                                 # 脚から心臓へ戻る血液
            k = (j / 9 + u * .8) % 1 * 3; i = min(2, int(k)); f.circ(lerp(L[i][0], L[i + 1][0], k - i), lerp(L[i][1], L[i + 1][1], k - i), 3, 'pink', 'dark')
        icon(f, c[0], c[1], 11 + 5 * b)
        f.line([(c[0] + 12, c[1]), (170, 170)], 'dark', 3); f.line([(c[0] + 12, c[1]), (170, 170)], 'yel')
        f.rect(162, 92, 262, 292, 'night', 'yel'); g = seg(u, 1, 5)
        for n, (y, s_, q) in enumerate(((150, '休んでいる時', 0), (248, '走っている時', g))):
            f.text(212, y - 44, s_, 12.5, ('white', 'yel')[n], 'mm'); w = 5 + 9 * q; f.rect(166, y - w - 2, 258, y + w + 2, 'dark'); f.rect(166, y - w, 258, y + w, 'dpink')
            for j in range(4 + int(14 * q)): f.circ(168 + (j * 37 + u * (26 + 60 * q)) % 88, y + (w - 4) * math.sin(j * 2.3), 3, 'red', 'dred')
        f.text(212, 80, '戻ってくる血液', 13, 'white', 'mm', chip=True)
        if u > 3: f.text(212, 308, 'どっとふえる', 14, 'yel', 'mm', chip=True)
        if u > .8: f.text(12, 68, '筋肉がポンプになる', 12.5, 'cyan', chip=True)
    elif id == 'stretch':
        f.rect(0, TOP, W, BOT, 'night'); q = seg(u, 1, 3.4); k = .5 + .5 * math.sin(u * 3.2 - 1.2); w, h = 30 + (6 + 14 * q) * k, 46 + (6 + 16 * q) * k; x, y = 135, 212
        lv(f, x, y, w, h, 17 - 3 * k, tube=1.5); cells(f, x, y, w, h, int(24 + 40 * q), u, 3)
        for j in range(int(3 + 6 * q)):
            z = (j / (3 + 6 * q) + u * .7) % 1
            if k > .3 and math.cos(u * 3.2 - 1.2) > 0: f.circ(x + w * .62 + 14 - 16 * z, y - h - 44 + 62 * z, 3, 'red', 'dark')
        if q > .6:
            for a in (0, .8, math.pi - .8, math.pi): X, Y = x + math.cos(a) * (w + 32), y + math.sin(a) * (h + 20); f.poly([(X + math.cos(a) * 9, Y + math.sin(a) * 9), (X - math.sin(a) * 6, Y + math.cos(a) * 6), (X + math.sin(a) * 6, Y - math.cos(a) * 6)], 'yel', 'dark')
        label(f, 260, 104, '血液が入る', (x + w * .62 + 18, y - h - 34), 'pink', 'ra', (214, 118)); label(f, 10, 104, '全身へ', (x - w * .62 - 18, y - h - 34), 'white', frm=(50, 118))
        f.text(10, 68, '心臓の部屋の断面', 12.5, 'white', chip=True); f.text(260, 68, '模式図', 11, 'white', 'ra', chip=True)
        if u > 3.4: f.text(135, 332, 'この「のび」が、合図の一つ', 14, 'yel', 'mm', chip=True)
    elif id == 'grow':
        f.rect(0, TOP, W, BOT, 'night'); f.rect(0, MID - 1, W, MID + 1, 'yel'); p1, p2 = seg(u, 1, 3), seg(u, 3.6, 6); b = .06 * beat(u * 1.1)
        lv(f, 66, 146, 19 * (1 - b), 27 * (1 - b), 10); f.text(66, 201, 'はじめ', 13, 'white', 'mm', chip=True); arrow(f, 124, 140)
        lv(f, 194, 146, (19 + 8 * p2) * (1 - b), (27 + 6 * p2) * (1 - b), 10 + 3 * p1); f.text(194, 201, '続けた後', 13, 'yel', 'mm', chip=True) if u > .8 else None
        f.text(10, 68, '長く、強く鍛えた場合', 12, 'white', chip=True)
        for r_ in range(3):                                                                    # 心筋の細胞
            g = p1 * .5 + p2 * .5; hh = 9 + 5 * g; y = 254 + 30 * (r_ - .0); L = 62 + 16 * g
            for j in range(-1, 5): x0 = 20 + j * L + (r_ % 2) * L / 2 - 14 * g; f.d.rounded_rectangle([round(x0), round(y - hh), round(x0 + L - 3), round(y + hh)], 5, PAL['musc'], PAL['dark']); [f.line([(x0 + 8 + 8 * m, y - hh + 3), (x0 + 8 + 8 * m, y + hh - 3)], 'dred') for m in range(int((L - 14) / 8))]; f.circ(x0 + L / 2, y, 4, 'pink', 'dark')
        f.text(10, 220, '心臓の筋肉の細胞', 12, 'white', chip=True)
        if u > 1.4: f.text(135, 337, '一つ一つの細胞が、大きくなる', 13.5, 'yel', 'mm', chip=True)
    elif id == 'stroke':
        f.rect(0, TOP, W, BOT, 'night'); f.rect(134, TOP, 136, BOT, 'yel'); cy = (u % 1.75) / 1.75; sq = math.sin(clamp((cy - .25) / .45) * math.pi) ** 1.5
        for i, x in enumerate((67, 203)):
            w, h, wl = ((25, 36, 11), (35, 45, 14))[i]; kk = 1 - .3 * sq; lv(f, x, 184, w * kk, h * kk, wl + 4 * sq); cells(f, x, 184, w * kk, h * kk, (16, 32)[i], u, 3, 2)
            f.text(x, 72, ('ふだんの心臓', '鍛えた心臓')[i], 14, ('white', 'yel')[i], 'mm', chip=True); n = (4, 8)[i]
            if .3 < cy < .75:
                for j in range(n): z = (cy - .3) / .45; f.circ(x - w * .6 - 12 - 10 * z - 6 * math.sin(j * 2), 184 - h - 30 - 26 * z + 5 * (j % 3), 3, 'red', 'dark')
            f.rect(x - 44, 262, x + 44, 318, 'bg', 'gray')                                         # 一拍ぶんの粒
            m = n if cy > .7 or u > 1.75 else 0
            for j in range(m): f.circ(x - 30 + 20 * (j % 4), 278 + 22 * (j // 4), 6, 'red', 'dark')
            f.text(x, 335, '一拍ぶん', 12.5, 'white', 'mm', chip=True)
    elif id == 'slow':
        f.rect(0, TOP, W, BOT, 'night'); f.rect(0, MID - 1, W, MID + 1, 'yel')
        for i, y in enumerate((130, 286)):
            per = (32, 60)[i]; ps = u * 36.4; k = (ps / per) % 1; icon(f, 40, y, (15, 19)[i] + 6 * max(0, 1 - abs(k - .5) / .16))
            pulse(f, 76, 258, y + 8, ps / 182 if ps < 182 else 1, per, ('white', 'yel')[i])
            f.text(10, y - 60, ('ふだんの人', '長く鍛えた人')[i], 13.5, ('white', 'yel')[i], chip=True)
            f.text(262, y - 60, ('こまめに送る', '一回で多く送る')[i], 12.5, 'cyan', 'ra', chip=True) if u > 1 + i else None
        if u > 3: f.text(135, 188, '休んでいる時に、体へ送る量はだいたい同じ', 11, 'white', 'mm', chip=True)
        if u > 4: f.text(135, 337, '神経の働き？　心臓そのものの変化？', 12.5, 'pink', 'mm', chip=True)
    elif id == 'sick':
        f.rect(0, TOP, W, BOT, 'night'); f.rect(134, TOP, 136, 262, 'yel'); f.rect(0, 261, W, 263, 'yel'); b = beat(u * .8)
        lv(f, 67, 176, 31 * (1 - .28 * b), 38 * (1 - .28 * b), 12 + 4 * b); weak = 1 - .06 * b; lv(f, 203, 176, 20 * weak, 31 * weak, 21, 'stiff')
        [f.line([(203 + q * (30 + 2 * (j % 2)) - 5, 158 + 12 * j), (203 + q * (30 + 2 * (j % 2)) + 5, 162 + 12 * j)], 'white', 2) for j in range(4) for q in (-1, 1)]
        f.text(67, 72, '鍛えた心臓', 14, 'yel', 'mm', chip=True); f.text(203, 72, '病気の一例', 14, 'pink', 'mm', chip=True)
        if u > 1: f.text(67, 246, 'よく動く', 13, 'yel', 'mm', chip=True)
        if u > 1.8: f.text(203, 246, 'かたく、動きにくい', 12.5, 'pink', 'mm', chip=True)
        if u > 1.4:
            f.rect(10, 272, 72, 322, 'gray', 'dark'); f.rect(15, 277, 67, 308, 'dark'); P = [(17 + 2 * i, 293 - (12 if (i * 2 + int(u * 24)) % 26 in (12, 13) else 0) + (5 if (i * 2 + int(u * 24)) % 26 in (14, 15) else 0)) for i in range(25)]; f.line(P, 'green'); f.rect(36, 322, 46, 332, 'dgray', 'dark'); f.rect(26, 332, 56, 336, 'dgray', 'dark')
            f.text(84, 276, '見た目だけでは分かりにくい', 13, 'white')
        if u > 3.4: f.text(84, 297, '練習を休むと、', 13, 'cyan'); f.text(84, 317, '戻ることが多いのも手がかり', 13, 'cyan')
    elif id == 'end':
        go = 1 - seg(u, 2.9, 3.7); run_ = min(u, 3.3); f.rect(0, TOP, W, BOT, 'wall'); ground(f, 330, run_ * .6)
        for i, x in enumerate((6, 95, 184)):
            if u < .3 + 1.1 * i: continue
            f.rect(x, 64, x + 80, 172, 'night', 'gray'); X = x + 40; F = lambda y, m: (f.circ(X, y, 17, 'skin', 'dark'), f.d.chord([X - 17, y - 17, X + 17, y + 17], 190, 350, PAL['brown'], PAL['dark']), [f.line([(X + q * 6 - 3, y + 2), (X + q * 6 + 3, y + 2 + (0 if m else 0))], 'dark', 2) for q in (-1, 1)], f.line([(X - 4, y + 11), (X, y + 8), (X + 4, y + 11)], 'dred', 2))
            if i == 0: f.poly([(X - 26, 136), (X - 20, 116), (X + 20, 116), (X + 26, 136)], 'teal', 'dark'); f.rect(X - 5, 108, X + 5, 118, 'dskin'); F(94, 0); burst(f, X + 8, 125, 11 + 2 * br)
            if i == 1:
                F(104, 0)
                for j in range(3): a = u * 3 + j * 2.09; spark(f, X + 26 * math.cos(a), 80 + 6 * math.sin(a), 'yel', 4)
            if i == 2: icon(f, X, 106, 14 + 5 * beat(u * 1.7 + .3 * math.sin(u * 5))); [f.line([(X + q * (26 + 3 * m), 98 - 2 * m), (X + q * (29 + 3 * m), 106), (X + q * (26 + 3 * m), 114 + 2 * m)], 'yel', 2) for q in (-1, 1) for m in (0, 2)]
            f.text(X, 148, ('胸が', '気が', 'ドキドキが')[i], 12, 'white', 'mm'); f.text(X, 163, ('痛む', '遠くなる', '乱れる')[i], 12.5, 'yel', 'mm')
        c, J, A, near = runner(f, 92, 336, 142, run_ * 6, mouth=None, amp=.8 * go); near(); icon(f, c[0], c[1], 7 + 3 * beat(u * 1.6))
        if u > 3.8: f.text(204, 236, '練習は中止', 15, 'yel', 'mm', chip=True); f.text(204, 262, '医師に相談', 15, 'white', 'mm', chip=True)
    bands(f, sc, u)
    if 'warn' in sc and u > .6: f.rect(10, 424, W - 10, 452, 'dred', 'yel'); f.text(W / 2, 438, sc['warn'], 13, 'white', 'mm')
    return f

def synth(tl, path):
    s = Synth(tl['duration'], 17); at = {c['id']: c['start'] for c in tl['scenes']}; en = {c['id']: c['end'] for c in tl['scenes']}
    ch = [(50, (62, 66, 69)), (47, (59, 62, 66)), (43, (59, 62, 67)), (45, (57, 61, 64))]                                 # D-Bm-G-A
    me = [[78, 0, 81, 78, 0, 74, 78, 0], [78, 0, 74, 0, 71, 74, 78, 0], [79, 0, 78, 74, 0, 71, 74, 0], [76, 0, 73, 76, 0, 81, 79, 76]]
    s.bgm(lambda t: ch, lambda t: me, bar=1.5); s.scene_sfx(tl['scenes'])
    def heart(t0, t1, per, v=.3):
        t = t0
        while t < t1 - .3: s.add(t, s.tone(38, .13, kind='tri', dec=16, end=28), v); s.add(t + .14, s.tone(42, .1, kind='tri', dec=20, end=32), v * .7); t += per
    heart(.2, 3, .385); heart(at['back'], en['back'], .385, .22); heart(at['stroke'] + .5, en['stroke'], 1.75, .4); heart(at['slow'] + .44, at['slow'] + 3.3, .88, .3); heart(at['slow'] + 4.12, en['slow'], 1.65, .4); heart(at['sick'] + .3, en['sick'], 1.25, .22)
    s.add(at['stretch'] + 1, s.tone(50, 2.4, .5, dec=.3, end=69), .06); s.add(at['stretch'] + 3.4, s.tone(81, .4, .125, dec=8), .11)
    s.add(at['grow'] + 1, s.tone(57, 2, .5, dec=.6, end=66), .06); s.add(at['grow'] + 3.6, s.tone(62, 2.3, .5, dec=.6, end=74), .06)
    s.add(at['sick'] + 1.8, s.tone(61, .5, .5, dec=4, end=55), .11)
    for i in range(3): s.add(at['end'] + .3 + 1.1 * i, s.tone(69 - 2 * i, .25, .25, dec=9), .13)
    for i, m in enumerate((62, 66, 69, 74, 78, 81)): s.add(tl['duration'] - 1.6 + .05 * i, s.tone(m, 1.4, .25, dec=2.6), .07)
    s.save(path)

if __name__ == '__main__': run(HERE, 'timeline_heart.json', 'run_heart', draw, synth)
