#!/usr/bin/env python3
"""ドット絵科学解説ショート「フォームが崩れる瞬間」生成スクリプト
使い方:  python3 make_video_form.py --font NotoSansJP_700Bold.ttf [--out DIR] [--stills 秒,秒]
"""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
from engine import *

POP = dict(title=1.6, hook=2.7)          # グラッとする時刻（場面内）

def side(f, ax, fy, p, q=0., s=1., quad=None, glute=None, flat=None):
    """横から見たスクワット。p=0 立つ / 1 しゃがむ、q=股関節に頼る度合い、flat=単色の影絵"""
    C = lambda c: flat or c; O = flat or 'dark'
    r = math.radians; A = (ax, fy - 9 * s); a, b, c = r(lerp(3, 34 - 14 * q, p)), r(lerp(3, 88 - 6 * q, p)), r(lerp(5, 40 + 20 * q, p))
    K = (A[0] + math.sin(a) * 54 * s, A[1] - math.cos(a) * 54 * s); Hp = (K[0] - math.sin(b) * 54 * s, K[1] - math.cos(b) * 54 * s)
    N = (Hp[0] + math.sin(c) * 60 * s, Hp[1] - math.cos(c) * 60 * s); hd = (N[0] + math.sin(c * .5) * 21 * s, N[1] - math.cos(c * .5) * 21 * s); o = 9 * s
    mid = lambda P, Q, k: (lerp(P[0], Q[0], k), lerp(P[1], Q[1], k))
    f.limb([(Hp[0] + o, Hp[1]), (K[0] + o, K[1]), (A[0] + o, A[1])], C('dskin'), 15 * s, O)
    for k, col in ((o, 'gray'), (0, 'white')):
        x, y = A[0] + k, A[1]; f.poly([(x - 10 * s, y - 5 * s), (x + 7 * s, y - 5 * s), (x + 25 * s, y + 3 * s), (x + 25 * s, y + 9 * s), (x - 10 * s, y + 9 * s)], C(col), O)
    f.limb([K, A], C('skin'), 16 * s, O); f.limb([Hp, K], C('skin'), 19 * s, O); f.limb([Hp, mid(Hp, K, .55)], C('dgray'), 22 * s, O)
    f.limb([Hp, mid(Hp, N, .9)], C('teal'), 27 * s, O); f.limb([Hp, mid(Hp, N, .08)], C('dgray'), 25 * s, O)
    n = (math.cos(b), -math.sin(b))                          # 太ももの前側
    if quad: f.limb([(P[0] + n[0] * 4 * s, P[1] + n[1] * 4 * s) for P in (mid(Hp, K, .25), mid(Hp, K, .85))], quad, 9 * s)
    if glute: f.circ(Hp[0] - 5 * s, Hp[1] + 2 * s, 10 * s, glute, 'dark')
    f.limb([N, mid(N, hd, .6)], C('dskin'), 10 * s, O); f.circ(*hd, 16 * s, C('skin'), O); x, y = map(round, hd); w = round(16 * s)
    if not flat: f.d.chord([x - w, y - w, x + w, y + w], 165, 320, PAL['brown'], PAL['dark']); f.rect(x + 7 * s, y - 2, x + 7 * s + 1, y + 1, 'dark'); f.line([(x + 6 * s, y + 8 * s), (x + 11 * s, y + 8 * s)], 'dred')
    f.rect(x + w, y, x + w + 2, y + 3, C('skin'))
    B = (N[0] - 9 * s, N[1] + 3 * s); E = (B[0] - (2 - 8 * p) * s, B[1] + 30 * s)
    for rr, col, ol in ((23, 'dgray', O), (16, 'gray', None), (14, 'dgray', None), (5, 'gray', O)): f.circ(*B, rr * s, C(col), ol)
    S = (lerp(N[0], Hp[0], .14) + 4 * s, lerp(N[1], Hp[1], .14)); f.limb([S, E, B], C('skin'), 10 * s, O); f.limb([S, mid(S, E, .5)], C('teal'), 13 * s, flat or 'dteal')
    return dict(K=K, Hp=Hp, N=N, T=mid(Hp, K, .55), hd=hd)

def front(f, cx, fy, p, kin=0., tilt=0., s=1., pain=False):
    """正面から見たスクワット。kin=膝の内入り、tilt=体の傾き"""
    hx = cx + tilt * 10 * s; hy = fy - lerp(108, 62, p) * s; sy = hy - lerp(58, 50, p) * s; sx = hx + tilt * 14 * s; ks = []
    for q in (-1, 1):
        F = (cx + q * 27 * s, fy - 7 * s); K = (cx + q * (lerp(21, 38, p) - 26 * kin * (1 if q > 0 else .55)) * s, fy - lerp(57, 47, p) * s); Hp = (hx + q * 12 * s, hy)
        f.limb([K, (F[0], F[1] - 8 * s)], 'skin', 15 * s)
        f.poly([(F[0] - 9 * s, F[1] - 7 * s), (F[0] + 9 * s, F[1] - 7 * s), (F[0] + (9 + 5 * (q > 0)) * s, F[1] + 7 * s), (F[0] - (9 + 5 * (q < 0)) * s, F[1] + 7 * s)], 'white', 'dark')
        f.limb([Hp, K], 'skin', 20 * s); f.limb([Hp, (lerp(Hp[0], K[0], .6), lerp(Hp[1], K[1], .6))], 'dgray', 23 * s); f.circ(K[0], K[1], 7 * s, 'skin', 'dskin'); ks.append(K)
    ang = tilt * .2; R = lambda v, y=0: (sx + math.cos(ang) * v * s - math.sin(ang) * y * s, sy + math.sin(ang) * v * s + math.cos(ang) * y * s)
    f.line([R(-104, -2), R(104, -2)], 'dark', 7 * s); f.line([R(-104, -2), R(104, -2)], 'gray', 5 * s)
    f.poly([R(-28, -3), R(28, -3), R(27, 18), (hx + 19 * s, hy + 3 * s), (hx - 19 * s, hy + 3 * s), R(-27, 18)], 'teal', 'dark'); f.poly([(hx - 20 * s, hy - 7 * s), (hx + 20 * s, hy - 7 * s), (hx + 21 * s, hy + 9 * s), (hx - 21 * s, hy + 9 * s)], 'dgray', 'dark')
    for q in (-1, 1):
        f.limb([R(q * 26, 3), R(q * 42, 25), R(q * 45, -2)], 'skin', 10 * s); f.limb([R(q * 26, 3), R(q * 35, 16)], 'teal', 13 * s, 'dteal')
        for v, h, col in ((82, 25, 'dgray'), (91, 21, 'gray')): f.poly([R(q * (v - 4), -2 - h), R(q * (v + 4), -2 - h), R(q * (v + 4), -2 + h), R(q * (v - 4), -2 + h)], col, 'dark')
    H_ = R(tilt * 4, -23); f.limb([R(0, -2), H_], 'dskin', 11 * s); f.circ(*H_, 16 * s, 'skin', 'dark'); x, y = map(round, H_); w = round(16 * s)
    f.d.chord([x - w, y - w, x + w, y + w], 188, 352, PAL['brown'], PAL['dark'])
    for q in (-1, 1):
        e = x + q * 6 * s
        if pain: f.line([(e - 2 * q, y - 1), (e + 2 * q, y + 1)], 'dark'); f.line([(e - 2 * q, y + 3), (e + 2 * q, y + 1)], 'dark')
        else: f.rect(e, y, e + 1, y + 3, 'dark')
    f.line([(x - 4 * s, y + 9 * s), (x + 4 * s, y + 9 * s)], 'dred', 2 if pain else 1)
    return ks

def floor(f, y):
    f.rect(0, y, W, H if y > BOT else BOT, 'dgray'); f.line([(0, y), (W, y)], 'gray')

def two(f, fonts, fn):
    """左右2枚を仕切って並べる"""
    for i, x in enumerate((0, 135)):
        g = Frame('wall', fonts); fn(g, i); f.im.paste(g.im.crop((0, 0, 135, H)), (x, 0))
        for q in g.texts: f.texts.append((q[0] + x,) + q[1:])
    f.d = ImageDraw.Draw(f.im); f.rect(134, TOP, 136, BOT, 'yel')

REPS = [(.2, .9), (1.2, 1.1), (2.4, 1.35), (3.8, 1.8)]       # 回数ごとの開始と長さ（だんだん遅く）
def rep(u):
    for i, (a, d) in enumerate(REPS):
        if a <= u < a + d: k = (u - a) / d; return i, 1 - abs(1 - 2 * k) ** 1.5
    return sum(u >= a for a, _ in REPS) - 1, 0

def draw(sc, t, u, fonts):
    id = sc['id']; bl = int(u * 6) % 2 == 0
    if id == 'card': return card(sc, u, fonts)
    f = Frame('bg', fonts); k = u - POP.get(id, 99)
    if id == 'title':
        stars(f, t, 0, 60); floor(f, 432); p = seg(u, .3, 1.1) - .35 * seg(u, 1.2, 1.7); g = seg(k, 0, .2) if k > 0 else 0
        front(f, 135 - 20 * g, 428, p, .8 * g, g * (.75 + .2 * math.sin(u * 22)), 1.05, k > 0)
        f.text(W / 2, 72 - 8 * (1 - seg(u, 0, .25)), sc['lines'][0], 29, 'white', 'mm', 'dark')
        f.text(W / 2, 119 - 8 * (1 - seg(u, .1, .35)), sc['lines'][1], 40, 'yel', 'mm', 'dark')
        if u > .5: f.text(W / 2, 156, sc['sub'], 14.5, 'beige', 'mm')
        return f
    if id == 'end':
        stars(f, t, 0, 56)
        for i, l in enumerate(sc['lines']):
            if u > .15 + .3 * i: f.text(W / 2, 78 + 37 * i, l, 29, 'white', 'mm', 'dark')
        if u > .8: f.text(W / 2, 160, sc['accent'], 25, 'yel', 'mm', 'dark')
        if u > 1.3: f.text(W / 2, 194, sc['sub'], 14, 'beige', 'mm')
        floor(f, 432); g = 1 - seg(u, .5, 1.3); front(f, 135, 428, .5 - .5 * math.cos(max(0, u - 1.2) / 1.7 * math.tau) if u > 1.2 else 0, .6 * g, .8 * g)
        return f
    if id == 'hook':
        f.rect(0, TOP, W, BOT, 'wall'); [f.rect(x, 74, x + 42, 108, 'bg', 'dgray') for x in range(18, W, 58)]; floor(f, 322)
        p = seg(u, .2, 1.1) - .4 * seg(u, 1.2, 2.7); g = seg(k, 0, .2) if k > 0 else 0; j = math.sin(u * 40) * (1.7 < u < 2.7)
        ks = front(f, 135 + j - 20 * g, 318, p, .85 * g, g * (.75 + .25 * math.sin(u * 20) * math.exp(-k) if k > 0 else 0), 1.03, k > 0)
        if k > 0: f.text(135, 88 - 8 * (1 - seg(k, 0, .12)), 'グラッ', 30, 'yel', 'mm', 'dark')
    elif id == 'tired':
        f.rect(0, TOP, W, BOT, 'wall'); floor(f, 306); i, p = rep(u); hot = ('yel', 'yel', 'amb', 'red')[max(0, i)]
        J = side(f, 62 + (math.sin(u * 45) if i == 3 and p > .2 else 0), 306, p, 0, .95, hot)
        f.rect(152, 118, 258, 258, 'dark', 'gray')
        for n in range(4):
            x = 161 + n * 24
            if n <= i: h = (118, 96, 70, 42)[n] * seg(u - REPS[n][0], 0, .35); f.rect(x, 254 - h, x + 17, 254, ('cyan', 'cyan', 'yel', 'red')[n])
        f.text(205, 100, '出せる力', 14, 'white', 'mm', chip=True); f.text(205, 274, 'くり返すたびに', 11.5, 'white', 'mm', chip=True)
        if u > .6: label(f, 14, 71, '太ももの筋肉', None, 'yel')
        if i == 3 and u > 4.2: f.text(205, 330, 'だんだん遅く', 14, 'yel', 'mm', chip=True)
        elif u > .6: f.text(66, 330, 'イメージ図', 11, 'white', 'mm', chip=True)
    elif id == 'shift':
        def pan(g, i):
            floor(g, 306); q = i * seg(u, .8, 1.8); p = .62 + .16 * math.sin(u * 2.2)
            J = side(g, 58, 306, p, q, .88, ('yel', 'dred')[i] if i == 0 or u > 1 else 'yel', ('dteal', 'yel')[i] if u > 1 else 'dteal')
            g.text(67, 78, ('元気なとき', '疲れたとき')[i], 17, ('cyan', 'yel')[i], 'mm', 'dark')
            if u > 1.8:
                if i == 0: label(g, 40, 324, '太もも中心', J['T'], 'yel', frm=(76, 321))
                else: label(g, 14, 324, 'お尻・股関節', (J['Hp'][0] - 4, J['Hp'][1] + 2), 'yel', frm=(36, 321))
        two(f, fonts, pan)
    elif id == 'sense':
        f.rect(0, TOP, W, BOT, 'wall'); floor(f, 306); g = seg(u, .8, 2.); p = .66 + .1 * math.sin(u * 2)
        A = side(f, 112, 306, p, -.35 * g, 1.05, flat='cyan'); J = side(f, 112, 306, p - .08 * g, 1.7 * g, 1.05)
        if g > .3:                                            # ずれを点線で見せる
            for a, b in ((A['hd'], J['hd']),): f.line([a, b], 'yel', 2)
        if u > .9: label(f, 14, 84, '思っている姿勢', (A['hd'][0] - 11, A['hd'][1] - 6), 'cyan', frm=(62, 101))
        if u > 2.0: label(f, 186, 100, '実際の姿勢', (J['hd'][0] + 12, J['hd'][1] - 6), 'yel', frm=(218, 117))
        f.text(135, 332, 'ちがいを大きく描いた図', 12, 'white', 'mm', chip=True)
    elif id == 'truth':
        f.rect(0, TOP, W, BOT, 'wall'); floor(f, 318); g = .5 - .5 * math.cos(u * 1.9); ks = front(f, 135, 314, .8, .9 * g, 0)
        for K, q in zip(ks, (-1, 1)):
            x0 = 135 + q * 74; x1 = K[0] + q * 15; f.line([(x0, K[1]), (x1, K[1])], 'dark', 7); f.line([(x0, K[1]), (x1, K[1])], 'yel', 4); f.poly([(x1 - q * 7, K[1]), (x1 + q * 4, K[1] - 8), (x1 + q * 4, K[1] + 8)], 'yel', 'dark')
        if u > .8: label(f, 14, 330, '膝の内入り', None, 'yel')
        if u > 1.6: f.text(135, 92 + 3 * math.sin(u * 4), '＝ケガ？', 27, 'white', 'mm', 'dark')
    elif id == 'tips':
        stars(f, t, TOP + 4, BOT - 4); n = sum(u > .3 + 1.7 * i for i in range(3))
        for i, (a, b) in enumerate((('余力を残す', '限界まで毎回でなくてよい'), ('重さを下げる', '動きを整えやすくする'), ('安全バーを使う', 'つぶれたときの備え'))[:n]):
            y = 106 + 98 * i; f.rect(14, y - 42, 84, y + 42, 'dark', 'yel'); v = u - .3 - 1.7 * i
            if i == 0:                                        # 残りの2回分は空けておく
                m = min(4, int(v / .3) + 1)
                for j in range(6): x, z = 30 + (j % 3) * 19, y - 12 + (j // 3) * 24; f.circ(x, z, 7, 'yel' if j < m else None, 'white')
            if i == 1:
                f.line([(22, y), (76, y)], 'gray', 4); off = 12 * seg(v, .5, 1.1)
                for q in (-1, 1): f.rect(49 + q * 13 - 3, y - 19, 49 + q * 13 + 3, y + 19, 'dgray', 'white'); f.rect(49 + q * 22 - 3, y - 25 + off, 49 + q * 22 + 3, y + 25 + off, 'red' if v < 1.1 else 'dred', 'white') if v < 1.3 or int(v * 5) % 2 and v < 2 else None
                f.poly([(43, y + 28), (55, y + 28), (49, y + 37)], 'yel')
            if i == 2:
                for x in (25, 73): f.rect(x - 3, y - 35, x + 3, y + 35, 'dgray', 'white')
                f.rect(22, y + 11, 76, y + 16, 'red', 'dark'); by = y + lerp(-20, 5, seg(v, .3, .6)); f.line([(18, by), (80, by)], 'gray', 4); f.circ(49, y + 25, 6, 'skin', 'dark')
            f.text(96, y - 24, a, 18, 'yel', outline='dark'); f.text(96, y + 6, b, 13, 'white')
    bands(f, sc, u)
    return f

def synth(tl, path):
    s = Synth(tl['duration'], 10); at = {}; [at.setdefault(c['id'], c['start']) for c in tl['scenes']]
    hits = [at[i] + d for i, d in POP.items()]
    # Bm-G-D-A。疲れの場面は Bm-Em-G-F# で重くする
    ch = [(47, (59, 62, 66)), (43, (59, 62, 67)), (50, (57, 62, 66)), (45, (57, 61, 64))]; dk = [(47, (59, 62, 66)), (40, (59, 64, 67)), (43, (59, 62, 67)), (42, (58, 61, 66))]
    me = [[74, 0, 78, 0, 83, 78, 74, 0], [79, 0, 74, 71, 0, 74, 79, 0], [78, 0, 74, 0, 81, 78, 74, 0], [76, 0, 73, 0, 81, 0, 76, 73]]
    md = [[71, 0, 0, 74, 0, 0, 71, 0], [71, 0, 0, 67, 0, 0, 0, 0], [74, 0, 0, 71, 0, 0, 74, 0], [73, 0, 0, 70, 0, 0, 0, 0]]
    dark = lambda t: at['tired'] - .8 <= t < at['sense'] + 5
    s.bgm(lambda t: dk if dark(t) else ch, lambda t: md if dark(t) else me, mute=hits)
    s.scene_sfx(tl['scenes'])
    for i, h in enumerate(hits):                               # ぐらつく音
        v = .7 if i == 0 else 1.; s.add(h, s.tone(52, .4, kind='tri', dec=7, end=31), .85 * v); s.add(h, s.noise(.08, 40, 3), .45 * v)
        for j in range(3): s.add(h + .13 * j, s.tone(76 - 5 * j, .13, .5, dec=9, end=69 - 5 * j), .22 * v)
        s.add(h - .8, s.tone(47, .78, .5, dec=.2, end=54), .06)
    for i, (a, d) in enumerate(REPS): s.add(at['tired'] + a, s.tone(69 - 3 * i, d * .8, .25, dec=2, end=66 - 5 * i), .09)
    s.add(at['shift'] + .8, s.tone(59, .9, .5, dec=.8, end=66), .07); s.add(at['sense'] + .8, s.tone(71, 1.1, .5, dec=.8, end=65), .06)
    for i in range(3): s.add(at['tips'] + .3 + 1.7 * i, s.tone(74 + 3 * i, .22, .25, dec=10), .14)
    for i, m in enumerate((66, 71, 74, 78, 83, 86)): s.add(tl['duration'] - 1.6 + .05 * i, s.tone(m, 1.4, .25, dec=2.6), .07)
    s.save(path)

if __name__ == '__main__': run(HERE, 'timeline_form.json', 'form_break', draw, synth)
