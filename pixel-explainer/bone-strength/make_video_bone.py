#!/usr/bin/env python3
"""ドット絵科学解説ショート「筋トレで骨が強くなる理由」生成スクリプト
使い方:  python3 make_video_bone.py --font NotoSansJP_700Bold.ttf [--out DIR] [--stills 秒,秒]
"""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
from engine import *
PAL.update(newb=(255, 250, 232), night=(30, 40, 84))
MID = 212

def cell(f, x, y, r, c, u=0., eyes='open', o='dark'):
    f.circ(x, y, r, c, o); e = max(1, r / 7)
    for q in (-1, 1):
        if eyes == 'open': f.rect(x + q * r * .38 - e / 2, y - r * .2, x + q * r * .38 + e / 2, y - r * .2 + e * 1.6, 'dark')
        else: f.line([(x + q * r * .38 - e * 1.5, y), (x + q * r * .38 + e * 1.5, y)], 'dark')

def clast(f, x, y, u):
    """破骨細胞（大きくて、ふちが波打つ）"""
    pts = [(x + math.cos(a) * (24 + 3 * math.sin(a * 6 + u * 6)), y + math.sin(a) * (17 + 3 * math.sin(a * 5 + u * 7))) for a in np.arange(28) / 28 * math.tau]
    f.poly(pts, 'dpink', 'dark'); [f.circ(x + d, y + 5 - abs(d) * .2, 3, 'dred') for d in (-11, 0, 11)]
    for q in (-1, 1): f.rect(x + 6 * q - 1, y - 8, x + 6 * q + 1, y - 5, 'dark')

def bone(f, x, y0, y1, w, bend=0.):
    """たて長の骨。bend=中央の横ずれ"""
    P = [(x + bend * math.sin(math.pi * k / 16), lerp(y0, y1, k / 16)) for k in range(17)]
    for c, d in (('dark', 2), ('bone', 0)):
        f.poly([(a - (w + d) / 2, b) for a, b in P] + [(a + (w + d) / 2, b) for a, b in P[::-1]], c)
        for y in (y0, y1): [f.circ(x + q * w * .42, y, w * .55 + d / 2, c) for q in (-1, 1)]
    f.line([(a - w * .24, b) for a, b in P[3:-3]], 'white', 2); f.line([(a + w * .3, b) for a, b in P[3:-3]], 'dbone', 2)

def osteocyte(f, x, y, u, r=11, c='teal', on=0., links=()):
    """骨細胞。細い突起を管の中へのばす"""
    for i in range(8):
        a = i / 8 * math.tau + .3; f.line([(x + math.cos(a) * r * k + 2 * math.sin(k * 5 + i), y + math.sin(a) * r * k * .8 + 2 * math.cos(k * 4 + i)) for k in (.8, 1.5, 2.2)], 'dteal', 2)
    f.d.ellipse([round(x - r * 1.35), round(y - r), round(x + r * 1.35), round(y + r)], PAL['cyan'], PAL['dark']); f.d.ellipse([round(x - r * 1.1), round(y - r * .8), round(x + r * 1.1), round(y + r * .8)], PAL['yel' if on > .5 else c], PAL['dark'])
    for q in (-1, 1): f.rect(x + q * 4 - 1, y - 3, x + q * 4, y, 'dark')

def barbell(f, x, y, half, n=2):
    f.line([(x - half, y), (x + half, y)], 'dark', 5); f.line([(x - half, y), (x + half, y)], 'gray', 3)
    for q in (-1, 1): [f.rect(min(x + q * (half - 5 - 7 * i), x + q * (half - 10 - 7 * i)), y - 17 + 4 * i, max(x + q * (half - 5 - 7 * i), x + q * (half - 10 - 7 * i)), y + 17 - 4 * i, 'dgray', 'dark') for i in range(n)]

def press(f, x, fy, h, k, look=0, xray=False, **kw):
    """バーベルを頭の上へ上げる。k=0で肩、1で上"""
    sy = fy - BODY['shoulder'] * h; hy = lerp(sy - .02 * h, sy - .315 * h, k); g = lerp(.165, .15, k) * h
    _, arms = human(f, x, fy, h, ((x - g, hy), (x + g, hy)), 'red', 'dred', 'dgray', look, None, **kw)
    if xray:
        for S, E, T in arms: f.line([S, E], 'bone', 3); f.line([E, T], 'bone', 3)
        for q in (-1, 1): f.line([(x + q * .05 * h, fy - .5 * h), (x + q * .055 * h, fy - .28 * h)], 'bone', 4); f.line([(x + q * .055 * h, fy - .25 * h), (x + q * .058 * h, fy - .06 * h)], 'bone', 4)
    barbell(f, x, hy, .33 * h); [f.circ(x + q * g, hy, h * .036, 'skin', 'dark') for q in (-1, 1)]
    return hy

def mesh(f, x, y, r, th, seed=3):
    """骨の中の網目。th=柱の太さ"""
    f.circ(x, y, r + 5, 'dark'); f.circ(x, y, r + 4, 'bone'); f.circ(x, y, r, 'dred'); s = 15
    pts = {}
    rng = np.random.RandomState(seed)
    for i in range(-3, 4):
        for j in range(-3, 4): pts[i, j] = (x + i * s + (j % 2) * s / 2 + rng.uniform(-2, 2), y + j * s * .88 + rng.uniform(-2, 2))
    ins = lambda p: math.dist(p, (x, y)) < r + 1
    for (i, j), p in pts.items():
        for q in ((i + 1, j), (i - (j + 1) % 2, j + 1), (i + j % 2, j + 1)):
            if q in pts and (ins(p) or ins(pts[q])):
                a, b = p, pts[q]
                clipt = lambda v: v if ins(v) else (x + (v[0] - x) * r / math.dist(v, (x, y)), y + (v[1] - y) * r / math.dist(v, (x, y)))
                f.line([clipt(a), clipt(b)], 'bone', th)

def ring(f, x, y, ro, ri, new=0.):
    f.circ(x, y, ro + new + 1, 'dark'); f.circ(x, y, ro + new, 'yel'); f.circ(x, y, ro, 'bone'); f.circ(x, y, ri, 'dpink', 'dark')

def dumbbell(f, x, y, s=1.):
    f.rect(x - 14 * s, y - 2 * s, x + 14 * s, y + 2 * s, 'gray', 'dark')
    for q in (-1, 1): f.rect(x + q * 17 * s - 4 * s, y - 11 * s, x + q * 17 * s + 4 * s, y + 11 * s, 'dgray', 'dark')

def cal(f, x, y, txt, flip=0.):
    f.rect(x - 32, y - 28, x + 32, y + 28, 'white', 'dark'); f.rect(x - 32, y - 28, x + 32, y - 17, 'red', 'dark'); [f.rect(x + q * 16 - 2, y - 33, x + q * 16 + 2, y - 23, 'gray', 'dark') for q in (-1, 1)]
    if flip > 0: f.poly([(x - 32, y - 17), (x + 32, y - 17), (x + 32, lerp(y + 28, y - 14, flip)), (x - 32, lerp(y + 28, y - 14, flip))], 'beige', 'dark')
    elif txt: f.text(x, y + 6, txt, 17, 'dark', 'mm')

def draw(sc, t, u, fonts):
    id = sc['id']; f = Frame('bg', fonts); br = math.sin(u * 2.4)
    if id == 'title':
        f.rect(0, 0, W, H, 'wall'); f.rect(0, 440, W, H, 'dteal'); k = .5 - .5 * math.cos(u * 2.6)
        press(f, 135, 462, 206, k, xray=u > 1 and int(u * 6) % 6 != 0)
        if u > 1.2: f.text(232, 372, '骨', 20, 'yel', 'mm', chip=True); f.line([(218, 374), (152, 388)], 'dark', 3); f.line([(218, 374), (152, 388)], 'yel')
        f.text(W / 2, 52 - 8 * (1 - seg(u, 0, .25)), sc['lines'][0], 32, 'white', 'mm', 'dark')
        f.text(W / 2, 96 - 8 * (1 - seg(u, .1, .35)), sc['lines'][1], 35, 'yel', 'mm', 'dark')
        if u > .5: f.text(W / 2, 144, sc['sub'], 16, 'white', 'mm', chip=True)
        return f
    if id == 'remodel':
        f.rect(0, TOP, W, BOT, 'dred'); S = 226; xc = lerp(-30, 300, clamp((u - .2) / 6.8)); xb = xc - 105
        dep = lambda x: 34 * clamp((xc + 8 - x) / 34)                                          # こわした深さ
        fil = lambda x: 34 * clamp((xb + 22 - x) / 44)                                        # うめた厚さ
        f.rect(0, S, W, BOT, 'bone'); [f.line([(x, S + 52 + 14 * i + 2 * math.sin(x * .04 + i)) for x in range(0, W + 1, 10)], 'dbone', 1) for i in range(6)]
        for x in range(W):
            d, q = dep(x), fil(x)
            if d > 0: f.rect(x, S, x, S + d, 'dred')
            if q > 0: f.rect(x, S + d - min(q, d), x, S + d, 'newb')
        f.line([(x, S + dep(x) - min(fil(x), dep(x))) for x in range(0, W, 2)], 'dark', 1); f.line([(x, S + dep(x)) for x in range(0, W, 2) if dep(x) > 0] or [(0, S), (0, S)], 'dbone', 1)
        clast(f, xc, S + 6 + 2 * br, u)
        for i in range(5):
            x = xb + 16 - i * 17
            if x > -12: cell(f, x, S + dep(x) - min(fil(x), dep(x)) - 9 - abs(2 * math.sin(u * 6 + i)), 8, 'teal')
        if 40 < xc < 300: f.text(clamp(xc, 62, 208), 178, 'こわす細胞', 13.5, 'pink', 'mm', chip=True)
        if xb > 34: f.text(clamp(xb - 14, 50, 150), 148, 'つくる細胞', 13.5, 'cyan', 'mm', chip=True); f.line([(clamp(xb - 14, 50, 150), 158), (xb - 14, S - 14)], 'cyan')
        f.text(10, 66, '骨の表面', 12.5, 'white', chip=True); f.text(260, 66, '大きく見せた図', 10.5, 'white', 'ra', chip=True)
        if u > 3.4: f.text(135, 320, '休まず、続いている', 14.5, 'yel', 'mm', chip=True)
        if u > 1: f.text(262, 96, '破骨（はこつ）細胞', 11.5, 'pink', 'ra', chip=True)
        if u > 2.4: f.text(262, 117, '骨芽（こつが）細胞', 11.5, 'cyan', 'ra', chip=True)
    elif id == 'load':
        f.rect(0, TOP, W, BOT, 'wall'); f.rect(0, 338, W, BOT, 'brown'); k = .5 - .5 * math.cos(u * 2.4); hy = press(f, 74, 344, 214, k)
        ld = .35 + .65 * (.5 + .5 * math.sin(u * 2.4))
        f.line([(86, 262), (160, 214)], 'dark', 3); f.line([(86, 262), (160, 214)], 'yel'); f.circ(86, 262, 5, None, 'yel')
        f.rect(158, 96, 262, 322, 'dred', 'yel'); b = 15 * ld * seg(u, .6, 1.4)
        f.line([(202, 128), (202, 292)], 'dpink', 2); bone(f, 202, 142, 280, 20, b)
        a = 6 * ld; f.poly([(196, 116 + a), (208, 116 + a), (202, 126 + a)], 'yel', 'dark'); f.rect(200, 106 + a, 204, 116 + a, 'yel'); f.poly([(196, 306 - a / 2), (208, 306 - a / 2), (202, 297 - a / 2)], 'yel', 'dark')
        f.text(210, 82, '太ももの骨', 13, 'white', 'mm', chip=True)
        if u > 1.4: f.text(210, 334, '大げさに描いた図', 10.5, 'white', 'mm', chip=True)
        if u > 2.2: f.text(74, 76, 'ずしっ', 16, 'yel', 'mm', 'dark')
    elif id == 'sense':
        q = math.sin(u * 2.4); f.rect(0, TOP, W, BOT, 'dbone')
        for i in range(9): f.line([(x, 66 + 36 * i + 5 * math.sin(x * .012 * math.pi) * q) for x in range(0, W + 1, 15)], 'bone', 2)
        C = [(54, 142), (142, 116), (222, 160), (88, 226), (188, 244), (46, 296), (132, 306), (236, 312)]; C = [(x, y + 5 * math.sin(x * .012 * math.pi) * q) for x, y in C]
        L = [(0, 1), (1, 2), (0, 3), (1, 3), (1, 4), (2, 4), (3, 4), (3, 5), (3, 6), (4, 6), (4, 7), (6, 7), (5, 6)]
        for a, b in L: f.line([C[a], C[b]], 'dark', 7); f.line([C[a], C[b]], 'dteal', 5)
        for n, (a, b) in enumerate(L):
            for j in range(4): k = (j / 4 + .13 * q + .1) % 1; f.circ(lerp(C[a][0], C[b][0], k), lerp(C[a][1], C[b][1], k), 2, 'cyan')
        for i, (x, y) in enumerate(C): osteocyte(f, x, y, u, 12, on=1 if u > 3.6 and abs(q) > .45 else 0)
        f.text(10, 68, '骨の中（大きく見せた図）', 12, 'white', chip=True); f.text(262, 68, '有力な説', 12, 'pink', 'ra', chip=True)
        if u > 1.2: f.text(135, 194, '細い管の中を、液が行き来する', 13, 'cyan', 'mm', chip=True)
        if u > 3.8: f.text(135, 272, '「力がかかった！」', 15, 'yel', 'mm', chip=True)
    elif id == 'signal':
        p = seg(u, 2.8, 4.2); g = 26 * seg(u, 4, 7.4); S = 222; f.rect(0, TOP, W, BOT, 'dred'); f.rect(0, S, W, BOT, 'bone'); f.rect(0, S - g, W, S, 'newb'); f.line([(0, S), (W, S)], 'dbone', 1); f.line([(0, S - g), (W, S - g)], 'dark')
        for i, x in enumerate((62, 135, 208)):
            f.line([(x, 290), (x + 4, 256), (x, S - g)], 'dteal', 3); osteocyte(f, x, 292, u, 13, on=p)
        rng = np.random.RandomState(5)
        for i in range(27):
            if rng.rand() < p * .88: rng.rand(2); continue
            a, b = rng.rand(2); k = (u * .33 + a) % 1; x = (62, 135, 208)[i % 3] + (b - .5) * 60 * k; y = lerp(280, S - g - 12, k); f.rect(x - 4, y - 1.5, x + 4, y + 1.5, 'red', 'dark')
        for i in range(8): x = 22 + 32.3 * i; cell(f, x, S - g - 12 - (abs(4 * math.sin(u * 7 + i)) if p > .6 else 0), 11, 'teal', eyes='open' if p > .6 else 'shut')
        if p < .4: [f.text(60 + 75 * i, 172 - 3 * math.sin(u * 2 + i), 'ｚｚ', 13, 'white', 'mm') for i in range(3)]
        elif p > .6: [spark(f, 38 + 32.3 * i, S - g - 34 - 4 * math.sin(u * 5 + i * 2), 'yel', 3) for i in range(7)]
        f.text(10, 68, 'マウスの研究から', 12, 'pink', chip=True)
        f.text(135, 104, '力が足りないとき' if u < 2.8 else '力がかかると…', 16, 'white' if u < 2.8 else 'yel', 'mm', chip=True)
        if .5 < u < 2.8 or u > 3.4: f.text(135, 130, '止める合図で、お休み中' if u < 2.8 else '合図がへって、骨を足す', 13.5, 'pink' if u < 2.8 else 'cyan', 'mm', chip=True)
        if u < 7.9: f.rect(76, 333, 84, 336, 'red', 'dark'); f.text(92, 328, '止める合図', 12, 'white', chip=True)
    elif id == 'place':
        f.rect(0, TOP, W, MID, 'dteal'); f.rect(0, MID, W, BOT, 'bg'); f.rect(0, 186, W, MID, 'green')
        sw = math.sin(u * 3); hd = (200 + 6 * sw, 118 - 5 * sw); f.line([(0, 178), (W, 178)], 'white', 2)
        A = -1.05 + .35 * sw; tip = lambda r, s=0: (hd[0] + math.cos(A) * r - math.sin(A) * s, hd[1] + math.sin(A) * r + math.cos(A) * s)
        human(f, 128, 284, 214, ((98, 168), hd), 'white', 'gray', 'blue', 1, 'white', legs=False)
        f.limb([hd, tip(18)], 'amb', 4); c = tip(33); f.circ(*c, 17, 'dark'); f.circ(*c, 15, 'yel'); f.circ(*c, 12, 'wall'); [f.line([(c[0] + d, c[1] - 10), (c[0] + d, c[1] + 10)], 'white') or f.line([(c[0] - 10, c[1] + d), (c[0] + 10, c[1] + d)], 'white') for d in (-6, 0, 6)]; f.circ(*hd, 214 * .036, 'skin', 'dark')
        k = (u * .8) % 1; f.circ(lerp(c[0] - 14, 24, k), lerp(c[1], 128, k) - 30 * math.sin(k * math.pi), 4, 'yel', 'dark')
        n = 9 * seg(u, 1.4, 3.6)
        for i, x in enumerate((70, 200)): ring(f, x, 276, 27, 15, n if i else 0); f.text(x, 330, ('使わない腕', '使う腕')[i], 14, ('white', 'yel')[i], 'mm', chip=True)
        f.text(10, 220, '骨の輪切り', 12, 'white', chip=True)
        if u > 3.8: f.text(135, 276, '外へ', 13, 'yel', 'mm', chip=True); f.poly([(156, 270), (164, 276), (156, 282)], 'yel', 'dark')
        if u > 4.4: f.text(262, 220, '子どもの頃からだと差が大きい', 10.5, 'cyan', 'ra', chip=True)
        f.rect(0, MID - 1, W, MID + 1, 'yel')
    elif id == 'time':
        f.rect(0, TOP, W, MID, 'wall'); f.rect(0, MID, W, BOT, 'night'); f.rect(0, MID - 1, W, MID + 1, 'yel'); M = ('一か月', '三か月', '半年', '一年'); st = 1.0; i = min(3, int(u / st)); fl = seg(u - i * st, .8, 1.) if i < 3 else 0
        cal(f, 62, 128, M[i], fl); f.poly([(108, 120), (122, 128), (108, 136)], 'yel', 'dark'); mesh(f, 194, 130, 44, 3 + (u > 2) + (u > 3)); f.text(62, 180, '続けると', 14, 'yel', 'mm', chip=True); f.text(194, 196, '骨の中の網目', 12, 'white', 'mm', chip=True); f.text(10, 68, '変化は大げさに描いた図', 10.5, 'white', chip=True)
        if u <= 4:                                            # 新しい骨は、あとから固くなる
            f.text(10, 220, '新しい骨は、あとから固くなる', 12.5, 'yel', chip=True)
            for i, x in enumerate((50, 135, 220)):
                if u < .4 + .9 * i: continue
                f.rect(x - 30, 248, x + 30, 308, ('dpink', 'dbone', 'bone')[i], 'dark'); rng = np.random.RandomState(8); [f.poly([(x + a, 278 + b - 4), (x + a + 4, 278 + b), (x + a, 278 + b + 4), (x + a - 4, 278 + b)], 'white', 'dgray') for a, b in (rng.rand(26, 2)[:(3, 11, 26)[i]] - .5) * 48]
                if i: f.poly([(x - 48, 271), (x - 38, 278), (x - 48, 285)], 'yel', 'dark')
            f.poly([(56, 325), (60, 329), (56, 333), (52, 329)], 'white', 'dgray'); f.text(68, 321, 'カルシウムなどの結晶', 12, 'white', chip=True)
        if u > 4:
            v = u - 4; z = 4 - (v > 1.2) - (v > 2.2)
            f.rect(14, 292, 108, 300, 'brown', 'dark'); f.rect(16, 300, 21, 312, 'brown'); f.rect(101, 300, 106, 312, 'brown'); f.rect(16, 282, 106, 292, 'white', 'dark'); f.rect(18, 274, 38, 283, 'beige', 'dark')
            f.circ(30, 270, 9, 'skin', 'dark'); f.d.chord([21, 261, 39, 279], 120, 250, PAL['brown'], PAL['dark']); f.line([(31, 268), (34, 268)], 'dark'); f.poly([(40, 283), (42, 270), (98, 272), (106, 283)], 'blue', 'dark')
            f.poly([(120, 276), (134, 284), (120, 292)], 'yel', 'dark'); mesh(f, 194, 278, 42, z)
            f.text(62, 322, '寝たきりが続くと', 12.5, 'pink', 'mm', chip=True)
            if v > 2.2: f.text(194, 336, '網目が細くなる', 12.5, 'pink', 'mm', chip=True)
            f.text(10, 220, '力がかからないと…', 12.5, 'white', chip=True)
    elif id == 'end':
        f.rect(0, TOP, W, BOT, 'wall'); f.rect(0, 326, W, BOT, 'brown')
        for i, x in enumerate((6, 95, 184)):
            if u < .3 + 1.2 * i: continue
            f.rect(x, 66, x + 80, 176, 'bg', 'gray'); X = x + 40
            if i == 0: dumbbell(f, X, 104 + 3 * br, 1.35); f.line([(X - 24, 134), (X + 24, 134)], 'brown', 3)
            if i == 1:
                f.rect(X - 28, 80, X + 28, 134, 'white', 'dark'); f.rect(X - 28, 80, X + 28, 90, 'red', 'dark')
                for j in range(8): a, b = X - 20 + 13.3 * (j % 4), 103 + 18 * (j // 4); f.rect(a - 4, b - 4, a + 4, b + 4, 'yel' if j % 3 == 0 and u > 1.8 + .15 * j else 'beige', 'dark')
            if i == 2:
                f.poly([(X - 28, 88), (X - 20, 80), (X - 10, 80), (X - 2, 88), (X - 2, 130), (X - 28, 130)], 'white', 'dark'); f.rect(X - 28, 102, X - 2, 116, 'cyan'); f.d.ellipse([X + 3, 108, X + 27, 122], PAL['gray'], PAL['dark']); f.poly([(X + 25, 115), (X + 33, 108), (X + 33, 122)], 'gray', 'dark'); f.rect(X + 8, 112, X + 9, 113, 'dark')
            f.text(X, 148, ('重さを', '休みながら', 'カルシウムと')[i], 11.5, 'white', 'mm'); f.text(X, 164, ('かける', '続ける', 'ビタミンＤ')[i], 12, 'yel', 'mm')
        k = .5 - .5 * math.cos(u * 2.2); H_ = 150; s0 = 336 - .815 * H_
        an = lerp(.2, 1.25, k); hh = lambda q: (135 + q * (.0903 * H_ + .3585 * H_ * math.sin(an)), s0 + .031 * H_ + .3585 * H_ * math.cos(an)); human(f, 135, 336, H_, (hh(-1), hh(1)), 'red', 'dred', 'dgray', 0, bob=0); [dumbbell(f, *hh(q), .62) or f.circ(*hh(q), H_ * .036, 'skin', 'dark') for q in (-1, 1)]
        if u > 4: bone(f, 32, 240, 300, 16); spark(f, 54, 234 + 2 * br, 'yel', 5); bone(f, 238, 240, 300, 16); spark(f, 216, 234 - 2 * br, 'yel', 5)
    bands(f, sc, u)
    if 'warn' in sc and u > .6: f.rect(10, 424, W - 10, 452, 'dred', 'yel'); f.text(W / 2, 438, sc['warn'], 13, 'white', 'mm')
    return f

def synth(tl, path):
    s = Synth(tl['duration'], 13); at = {c['id']: c['start'] for c in tl['scenes']}
    ch = [(48, (60, 64, 67)), (52, (59, 64, 67)), (53, (60, 65, 69)), (55, (59, 62, 67))]                                 # C-Em-F-G
    me = [[79, 0, 76, 79, 0, 84, 83, 0], [79, 0, 76, 0, 71, 74, 76, 0], [77, 0, 81, 84, 0, 81, 77, 0], [79, 77, 74, 0, 79, 0, 83, 0]]
    s.bgm(lambda t: ch, lambda t: me, mute=(at['signal'] + 2.8,)); s.scene_sfx(tl['scenes'])
    for i in range(12): s.add(at['remodel'] + .6 + .22 * i, s.noise(.05, 55, 6), .13)
    for i in range(8): s.add(at['remodel'] + 3 + .4 * i, s.tone(76 + 2 * (i % 4), .1, .25, dec=20), .07)
    for i in range(3): s.add(at['load'] + .65 + 2.6 * i, s.tone(43, .4, kind='tri', dec=6, end=30), .4)
    for i in range(6): s.add(at['sense'] + .4 + 1.3 * i, s.noise(.9, 3, 9), .05)
    s.add(at['sense'] + 3.8, s.tone(84, .3, .125, dec=8), .11); s.add(at['sense'] + 3.95, s.tone(88, .4, .125, dec=7), .11)
    s.add(at['signal'] + 2.8, s.tone(60, .9, .5, dec=2, end=84), .09)
    for i in range(9): s.add(at['signal'] + 4 + .36 * i, s.tone(72 + 2 * i, .14, .25, dec=14), .08)
    for i in range(5): s.add(at['place'] + .2 + 1.25 * i, s.noise(.05, 60, 3), .22)
    for i in range(3): s.add(at['time'] + .85 + i, s.noise(.12, 24, 2), .15)
    s.add(at['time'] + 5.2, s.tone(64, 1.6, .5, dec=1.2, end=52), .08)
    for i in range(3): s.add(at['end'] + .3 + 1.2 * i, s.tone(72 + 4 * i, .22, .25, dec=10), .12)
    for i, m in enumerate((60, 64, 67, 72, 76, 79)): s.add(tl['duration'] - 1.6 + .05 * i, s.tone(m, 1.4, .25, dec=2.6), .07)
    s.save(path)

if __name__ == '__main__': run(HERE, 'timeline_bone.json', 'bone_strength', draw, synth)
