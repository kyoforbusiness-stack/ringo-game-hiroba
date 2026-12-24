#!/usr/bin/env python3
"""ドット絵科学解説ショート「デッドリフトで腰を痛める瞬間」生成スクリプト
使い方:  python3 make_video_deadlift.py --font NotoSansJP_700Bold.ttf [--out DIR] [--stills 秒,秒]
"""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
from engine import *

POP = dict(title=1.5, hook=2.3)          # 痛みが走る時刻（場面内）

def lifter(f, ax, fy, p, rnd=0., far=0., hurt=False, s=1.):
    """横から見たデッドリフト。p=0 床 / 1 立つ、rnd=背中の丸まり、far=バーが前へ離れる量。腰とバーの位置を返す"""
    r = math.radians; A = (ax, fy - 9 * s); a, b, c = r(lerp(20, 2, p)), r(lerp(68, 2, p)), r(lerp(60, 3, p))
    K = (A[0] + math.sin(a) * 46 * s, A[1] - math.cos(a) * 46 * s); Hp = (K[0] - math.sin(b) * 48 * s, K[1] - math.cos(b) * 48 * s)
    N = (Hp[0] + math.sin(c) * 58 * s, Hp[1] - math.cos(c) * 58 * s)
    n = (-math.cos(c), -math.sin(c)); m = 26 * rnd * s                       # 背中側の向き
    C = ((Hp[0] + N[0]) / 2 + n[0] * m, (Hp[1] + N[1]) / 2 + n[1] * m)
    sp = [tuple((1 - q) ** 2 * Hp[i] + 2 * q * (1 - q) * C[i] + q * q * N[i] for i in (0, 1)) for q in [k / 8 for k in range(9)]]
    bx = A[0] + (15 + far) * s; dx = bx - N[0]; By = min(N[1] + math.sqrt(max(0, (74 * s) ** 2 - dx * dx)), fy - 23 * s); B = (bx, By)
    o = 8 * s
    f.limb([(Hp[0] + o, Hp[1]), (K[0] + o, K[1]), (A[0] + o, A[1])], 'dskin', 14 * s)
    for k, col in ((o, 'gray'), (0, 'white')):
        x, y = A[0] + k, A[1]; f.poly([(x - 9 * s, y - 5 * s), (x + 7 * s, y - 5 * s), (x + 24 * s, y + 3 * s), (x + 24 * s, y + 9 * s), (x - 9 * s, y + 9 * s)], col, 'dark')
    f.limb([K, A], 'skin', 15 * s); f.limb([Hp, K], 'skin', 18 * s); f.limb([Hp, (lerp(Hp[0], K[0], .6), lerp(Hp[1], K[1], .6))], 'dgray', 21 * s)
    d = (N[0] - sp[6][0], N[1] - sp[6][1]); L = math.hypot(*d) or 1; d = (d[0] / L, d[1] / L); d = (d[0] * .8 + .1, d[1] * .8 - .45)
    hd = (N[0] + d[0] * 21 * s + 3 * s, N[1] + d[1] * 21 * s); f.limb([N, hd], 'dskin', 10 * s)
    f.limb(sp, 'teal', 25 * s); f.limb(sp[:2], 'dgray', 23 * s)
    f.circ(*hd, 15 * s, 'skin', 'dark'); x, y = map(round, hd); q = round(15 * s)
    f.d.chord([x - q, y - q, x + q, y + q], 165, 320, PAL['brown'], PAL['dark'])
    e = x + round(7 * s)
    if hurt: f.line([(e - 2, y - 3), (e + 2, y - 1)], 'dark'); f.line([(e - 2, y + 1), (e + 2, y - 1)], 'dark')
    else: f.rect(e, y - 2, e + 1, y + 1, 'dark')
    f.rect(x + q, y, x + q + 1, y + 2, 'skin'); f.line([(e - 1, y + round(8 * s)), (e + 4, y + round((9 if hurt else 8) * s))], 'dred', 2 if hurt else 1)
    S = (lerp(N[0], sp[7][0], .8), lerp(N[1], sp[7][1], .8) + 3 * s)
    f.limb([S, B], 'skin', 9 * s); f.limb([S, (lerp(S[0], B[0], .28), lerp(S[1], B[1], .28))], 'teal', 13 * s, 'dteal')
    for rr, col, ol in ((23, 'dgray', 'dark'), (17, 'gray', None), (15, 'dgray', None), (5, 'gray', 'dark')): f.circ(*B, rr * s, col, ol)
    return (sp[1][0] + n[0] * 3 * s, sp[1][1] + n[1] * 3 * s), B

def floor(f, y):
    f.rect(0, y, W, H if y > BOT else BOT, 'dgray'); f.line([(0, y), (W, y)], 'gray')

def spine(f, bend):
    """腰の断面（横・模式図）。左が背中、右がお腹。各部の位置を返す"""
    f.rect(0, TOP, W, BOT, 'dskin'); pts, x, y, a = [], 158., 372., math.radians(-4)
    for i in range(8):
        pts.append((x, y, a)); x += math.sin(a) * 49; y -= math.cos(a) * 49; a += math.radians(bend * 5)
    at = lambda i, u, v: (pts[i][0] + math.cos(pts[i][2]) * u + math.sin(pts[i][2]) * v, pts[i][1] + math.sin(pts[i][2]) * u - math.cos(pts[i][2]) * v)
    f.poly([at(i, -126, 0) for i in range(8)] + [at(i, 200, 0) for i in range(7, -1, -1)], 'dpink', 'dark')
    for u in range(-118, -62, 9): f.line([at(i, u, 0) for i in range(8)], 'pink', 2 if u % 2 else 1)
    f.line([at(i, -30, 0) for i in range(8)], 'dark', 15); f.line([at(i, -30, 0) for i in range(8)], 'yel', 9); f.line([at(i, -32, 0) for i in range(8)], 'white')
    f.line([at(i, 32, 0) for i in range(8)], 'tendon', 9)
    for i in range(7):
        f.poly([at(i, -40, 10), at(i, -40, -10), at(i, -64, -19), at(i, -76, -12), at(i, -72, 3)], 'bone', 'dark'); f.line([at(i, -45, -6), at(i, -68, -12)], 'dbone', 3)
        f.poly([at(i, u, v) for u, v in ((-20, 17), (-10, 15), (18, 15), (29, 18), (26, 0), (29, -18), (18, -15), (-10, -15), (-20, -17), (-17, 0))], 'bone', 'dark')
        f.poly([at(i, u, v) for u, v in ((-18, -11), (24, -11), (27, -17), (18, -14), (-10, -14), (-19, -16))], 'dbone')
        k = 5 * bend / 2                                    # 前かがみで前側がつぶれる
        f.poly([at(i, u, v) for u, v in ((-20, 18), (28, 19), (32, 25), (28, 32), (-20, 32), (-24, 25))], 'cyan', 'dark')
        f.poly([at(i, u - k, v) for u, v in ((-6, 21), (14, 21), (17, 25), (14, 29), (-6, 29), (-9, 25))], 'white', 'blue')
    return at

def two(f, fonts, fn):
    """左右2枚を仕切って並べる"""
    for i, x in enumerate((0, 135)):
        g = Frame('wall', fonts); fn(g, i); f.im.paste(g.im.crop((0, 0, 135, H)), (x, 0))
        for q in g.texts: f.texts.append((q[0] + x,) + q[1:])
    f.d = ImageDraw.Draw(f.im); f.rect(134, TOP, 136, BOT, 'yel')

def walker(f, x, y, t):
    """ゆっくり歩く人"""
    w = math.sin(t * 4); bob = abs(w) * 2; Hp = (x, y - 92 + bob); N = (x + 5, Hp[1] - 58)
    def leg(q, col, sh):
        K = (Hp[0] + 6 + 15 * q, Hp[1] + 44); F = (Hp[0] + 24 * q - (5 if q < 0 else 0), y - 7 - max(0, -q) * 5)
        f.limb([Hp, K, F], col, 16); f.poly([(F[0] - 8, F[1] - 4), (F[0] + 6, F[1] - 4), (F[0] + 21, F[1] + 2), (F[0] + 21, F[1] + 7), (F[0] - 8, F[1] + 7)], sh, 'dark')
    leg(-w, 'dgray', 'gray'); leg(w, 'blue', 'white')
    f.limb([N, (N[0] + 16 * w + 4, N[1] + 26), (N[0] + 24 * w + 14, N[1] + 46)], 'dskin', 9)
    f.limb([(N[0], N[1] - 2), (N[0] + 3, N[1] - 20)], 'dskin', 10); f.limb([Hp, N], 'green', 26)
    hx, hy = round(N[0] + 5), round(N[1] - 27); f.circ(hx, hy, 16, 'skin', 'dark'); f.d.chord([hx - 16, hy - 16, hx + 16, hy + 16], 165, 320, PAL['brown'], PAL['dark'])
    f.rect(hx + 7, hy - 2, hx + 8, hy + 1, 'dark'); f.line([(hx + 6, hy + 8), (hx + 11, hy + 7)], 'dred')
    f.limb([(N[0] - 3, N[1] + 5), (N[0] - 22, N[1] + 28), (Hp[0] - 9, Hp[1] - 9)], 'skin', 10); f.limb([(N[0] - 3, N[1] + 5), (N[0] - 13, N[1] + 17)], 'green', 13)

def sign(f, x, y, kind, bl):
    if kind < 2:                                            # すねから足先
        dr = 1 if kind == 0 else 0
        f.limb([(x - 30, y - 28), (x - 2, y - 22)], 'dgray', 20); f.limb([(x - 2, y - 22), (x - 6, y + 20)], 'skin', 17)
        f.limb([(x - 6, y + 21), (x + 18, y + (28 if dr else 22))], 'skin', 11)
        if dr: f.line([(x + 34, y - 12), (x + 34, y + 10)], 'red', 4); f.poly([(x + 26, y + 8), (x + 42, y + 8), (x + 34, y + 19)], 'red')
        else:
            for i, (px, py) in enumerate(((x + 14, y - 18), (x + 20, y + 2), (x - 26, y + 4))):
                k = 2 if bl ^ (i % 2) else 0; f.line([(px, py - 8 - k), (px + 6, py - 2), (px, py + 1), (px + 6, py + 8 + k)], 'yel', 2)
    elif kind == 2:                                         # 洋式トイレ
        f.rect(x - 26, y - 30, x - 10, y + 2, 'white', 'dark'); f.rect(x - 22, y - 25, x - 18, y - 23, 'gray')
        f.poly([(x - 14, y), (x + 28, y), (x + 20, y + 16), (x + 6, y + 20), (x + 8, y + 30), (x - 14, y + 30)], 'white', 'dark'); f.rect(x - 12, y - 4, x + 28, y, 'gray', 'dark')
        f.poly([(x + 10, y - 30), (x + 16, y - 19), (x + 10, y - 13), (x + 4, y - 19)], 'cyan', 'blue')
        f.line([(x + 20, y - 28), (x + 34, y - 14)], 'red', 4); f.line([(x + 34, y - 28), (x + 20, y - 14)], 'red', 4)
    else:                                                   # 体温計
        f.line([(x - 4, y - 26), (x - 4, y + 16)], 'dark', 15); f.line([(x - 4, y - 26), (x - 4, y + 16)], 'white', 13); f.circ(x - 4, y + 18, 11, 'red', 'dark')
        f.line([(x - 4, y - (18 if bl else 14)), (x - 4, y + 16)], 'red', 5)
        for i in range(4): f.line([(x + 8, y - 22 + 9 * i), (x + 14, y - 22 + 9 * i)], 'gray')

def draw(sc, t, u, fonts):
    id = sc['id']; bl = int(u * 6) % 2 == 0
    if id == 'card': return card(sc, u, fonts)
    f = Frame('bg', fonts); k = u - POP.get(id, 99)
    if id == 'title':
        stars(f, t, 0, 60); floor(f, 418); p = .42 * seg(u, .5, 1.5)
        q = 1.5 * (int(u * 24) % 2) if 0 < k < .4 else 0
        b, _ = lifter(f, 118 + q, 418, p, .75 * seg(u, .7, 1.5), 0, k > 0, 1.2)
        if k > 0: burst(f, *b, 17 + 3 * bl); f.text(58, 236, 'ピキッ', 25, 'red' if bl else 'yel', 'mm', 'dark')
        f.text(W / 2, 74 - 8 * (1 - seg(u, 0, .25)), sc['lines'][0], 27, 'white', 'mm', 'dark')
        f.text(W / 2, 112 - 8 * (1 - seg(u, .1, .35)), sc['lines'][1], 33, 'yel', 'mm', 'dark')
        if u > .5: f.text(W / 2, 148, sc['sub'], 14.5, 'beige', 'mm')
        return f
    if id == 'end':
        stars(f, t, 0, 56)
        for i, l in enumerate(sc['lines']):
            if u > .15 + .3 * i: f.text(W / 2, 78 + 37 * i, l, 29, 'white', 'mm', 'dark')
        if u > .8: f.text(W / 2, 160, sc['accent'], 23, 'yel', 'mm', 'dark')
        if u > 1.3: f.text(W / 2, 193, sc['sub'], 14, 'beige', 'mm')
        floor(f, 418); lifter(f, 124, 418, .5 - .5 * math.cos(u / 2.3 * math.tau))
        return f
    if id == 'hook':
        f.rect(0, TOP, W, BOT, 'wall'); [f.rect(x, 74, x + 42, 108, 'bg', 'dgray') for x in range(18, W, 58)]; floor(f, 312)
        p = .45 * seg(u, .7, 2.3); q = 1.5 * (int(u * 24) % 2) if 0 < k < .5 else 0
        b, _ = lifter(f, 124 + q, 312, p, .75 * seg(u, 1., 2.3), 0, k > 0, 1.2)
        if k > 0:
            if k < .35: rays(f, *b, k)
            burst(f, *b, 17 + 3 * bl); f.text(70, 134 - 8 * (1 - seg(k, 0, .12)), 'ピキッ！', 30, 'red' if bl and k < 1 else 'yel', 'mm', 'dark')
    elif id == 'parts':
        at = spine(f, .7 + .5 * math.sin(u * 1.5 - 1))
        if u > .4: label(f, 218, 76, '背骨', at(5, 14, 0), frm=(226, 92))
        if u > 1.0: label(f, 204, 322, '椎間板', at(1, 24, 25), 'cyan', frm=(222, 319))
        if u > 1.6: label(f, 14, 71, '筋肉', at(4, -100, 0), 'white', frm=(30, 88))
        if u > 2.2: label(f, 14, 322, '神経', at(2, -30, 25), frm=(34, 319))
        if u > 2.8: label(f, 214, 186, 'じん帯', at(3, 33, 0), 'white', frm=(214, 194))
    elif id == 'lever':
        def pan(g, i):
            floor(g, 296); sw = .05 * math.sin(u * 2); far = 0 if i == 0 else 26 * seg(u, .8, 1.8)
            b, B = lifter(g, 52, 296, .28 + sw, .12, far, False, .95); c = ('cyan', 'red')[i]
            if i == 0 or u > .8:
                y = 312
                for x in (b[0], B[0]):
                    for v in range(round(min(b[1], B[1])) + (28 if x == B[0] else 14), y, 6): g.line([(x, v), (x, v + 2)], c)
                g.line([(b[0], y), (B[0], y)], c, 4)
                for x, q in ((b[0], 1), (B[0], -1)): g.poly([(x, y), (x + 8 * q, y - 6), (x + 8 * q, y + 6)], c)
            g.text(67, 78, ('近い', '離れる')[i], 19, ('cyan', 'yel')[i], 'mm', 'dark')
            if u > 1.8:
                if i: burst(g, *b, 13 + 2 * bl)
                else: g.circ(*b, 6, 'cyan', 'dark')
                g.text(67, 335, ('負担は小さめ', '負担は大きめ')[i], 14, ('cyan', 'yel')[i], 'mm', chip=True)
        two(f, fonts, pan)
    elif id == 'round':
        def pan(g, i):
            floor(g, 312); p = .3 - .3 * math.cos(u * 1.8)
            b, _ = lifter(g, 56, 312, p, (.05, .85)[i], 0, False, .95)
            g.text(67, 78, ('まっすぐ', '丸い')[i], 19, 'white', 'mm', 'dark')
            if u > 1.2: g.text(24, 150 + 3 * math.sin(u * 4), '？', 26, 'yel', 'mm', 'dark')
        two(f, fonts, pan)
        if u > 2.2: f.text(W / 2, 334, '腰痛との関係ははっきりしない', 14, 'yel', 'mm', chip=True)
    elif id == 'trigger':
        f.rect(0, TOP, W, BOT, 'wall'); floor(f, 318); n = sum(u > .4 + 1. * i for i in range(3))
        b, _ = lifter(f, 132, 318, .3 + .04 * math.sin(u * 2.4), .3, 0, n > 2)
        for i, nm in enumerate(('重さ', '疲れ', 'よそ見')[:n]):
            x, y = ((44, 92), (134, 92), (222, 92))[i]
            k = seg(u - .4 - 1. * i, 0, .3); d = (b[0] - x, b[1] - y); L = math.hypot(*d); st = 16; en = lerp(st, L - 20, k)
            P = lambda r: (x + d[0] / L * r, y + d[1] / L * r)
            f.line([P(st), P(en)], 'dark', 5); f.line([P(st), P(en)], 'yel', 2)
            h = P(en); w = (-d[1] / L * 5, d[0] / L * 5); z = P(en + 8); f.poly([z, (h[0] + w[0], h[1] + w[1]), (h[0] - w[0], h[1] - w[1])], 'yel', 'dark')
            f.text(x, y, nm, 16, 'white', 'mm', chip=True)
        if n: burst(f, *b, 7 + 4 * n + 2 * bl)
    elif id == 'after':
        f.rect(0, TOP, W, BOT, 'cyan'); f.circ(222, 96, 17, 'yel')
        for i in range(4):
            x = (i * 92 - u * 26) % 368 - 50; f.rect(x - 4, 226, x + 4, 306, 'brown'); f.circ(x, 214, 27, 'green', 'dark'); f.circ(x - 7, 206, 8, 'green')
        for i in range(3): x = (i * 130 - u * 9) % 390 - 50; f.rect(x, 92 + 18 * i, x + 34, 98 + 18 * i, 'white'); f.rect(x + 8, 87 + 18 * i, x + 24, 92 + 18 * i, 'white')
        f.rect(0, 306, W, BOT, 'dbone'); f.line([(0, 306), (W, 306)], 'dark')
        for i in range(7): x = (i * 48 - u * 40) % 336 - 30; f.rect(x, 330, x + 16, 332, 'bone')
        walker(f, 128, 322, u)
    elif id == 'signs':
        stars(f, t, TOP + 4, BOT - 4); n = sum(u > .3 + .7 * i for i in range(4))
        for i, nm in enumerate(('力が入らない', 'しびれが広がる', '尿が出にくい', '熱がある')[:n]):
            x, y = (70, 200)[i % 2], (120, 248)[i // 2]
            f.rect(x - 52, y - 42, x + 52, y + 36, 'dark', 'yel'); sign(f, x, y - 3, i, bl); f.text(x, y + 52, nm, 14.5, 'white', 'mm', chip=True)
    bands(f, sc, u)
    return f

def synth(tl, path):
    s = Synth(tl['duration'], 8); at = {}; [at.setdefault(c['id'], c['start']) for c in tl['scenes']]
    hits = [at[i] + d for i, d in POP.items()]
    # Em-C-G-D。きっかけとサインの場面は Em-C-Am-B で緊張を出す
    ch = [(40, (55, 59, 64)), (48, (60, 64, 67)), (43, (55, 59, 62)), (50, (57, 62, 66))]; dk = [(40, (55, 59, 64)), (48, (55, 60, 64)), (45, (57, 60, 64)), (47, (54, 59, 63))]
    me = [[76, 0, 79, 0, 83, 79, 76, 0], [79, 0, 76, 72, 0, 76, 79, 0], [74, 0, 79, 0, 83, 0, 79, 74], [78, 0, 74, 0, 69, 74, 78, 0]]
    md = [[71, 0, 0, 76, 0, 0, 71, 0], [72, 0, 0, 76, 0, 0, 0, 0], [72, 0, 0, 69, 0, 0, 72, 0], [71, 0, 0, 75, 0, 0, 0, 0]]
    dark = lambda t: at['trigger'] - .5 <= t < at['trigger'] + 5 or at['signs'] - .5 <= t < at['end'] - 1
    s.bgm(lambda t: dk if dark(t) else ch, lambda t: md if dark(t) else me, mute=hits)
    s.scene_sfx(tl['scenes'])
    for i, h in enumerate(hits):                               # 痛みの一撃
        v = .7 if i == 0 else 1.; s.add(h, s.noise(.12, 28), .8 * v); s.add(h, s.tone(91, .3, .5, dec=9, end=67), .3 * v); s.add(h, s.tone(50, .4, kind='tri', dec=8, end=28), .9 * v)
        s.add(h - .9, s.tone(45, .88, .5, dec=.3, end=57), .06)
    s.add(at['lever'] + .8, s.tone(55, 1., .5, dec=.5, end=67), .07)
    for i in range(3): s.add(at['trigger'] + .4 + i, s.tone(52, .2, kind='tri', dec=14, end=36), .5); s.add(at['trigger'] + .4 + i, s.tone(67 + i, .12, .25, dec=14), .1)
    for i in range(4): s.add(at['signs'] + .3 + .7 * i, s.tone(71 - i, .16, .25, dec=12), .14)
    for i, m in enumerate((64, 67, 71, 76, 79, 83)): s.add(tl['duration'] - 1.6 + .05 * i, s.tone(m, 1.4, .25, dec=2.6), .07)
    s.save(path)

if __name__ == '__main__': run(HERE, 'timeline_deadlift.json', 'deadlift_back', draw, synth)
