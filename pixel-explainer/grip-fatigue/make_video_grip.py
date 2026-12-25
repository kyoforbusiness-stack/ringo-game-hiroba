#!/usr/bin/env python3
"""ドット絵科学解説ショート「握力が先に尽きる理由」生成スクリプト
使い方:  python3 make_video_grip.py --font NotoSansJP_700Bold.ttf [--out DIR] [--stills 秒,秒]
"""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
from engine import *

POP = dict(title=1.9, hook=2.7)          # 手が離れる時刻（場面内）

def pullup(f, cx, by, p, drop=0., fy=322, s=1., hot=False):
    """後ろから見た懸垂。p=0 ぶら下がる / 1 上がる、drop=手が離れてからの秒数"""
    fall = min(150 * s * drop * drop * 2.2, fy - (by + lerp(72, 24, p) * s + 126 * s)) if drop else 0
    sy = by + lerp(72, 24, p) * s + fall; f.line([(cx - 92 * s, by), (cx + 92 * s, by)], 'dark', 8 * s); f.line([(cx - 92 * s, by), (cx + 92 * s, by)], 'gray', 6 * s)
    hipy = sy + 58 * s; land = drop > 0 and fall >= fy - (by + lerp(72, 24, p) * s + 126 * s) - .5
    for q in (-1, 1):                                        # 脚
        K = (cx + q * 13 * s, hipy + 34 * s); F = (cx + q * 12 * s, hipy + (62 if drop else 56) * s)
        f.limb([(cx + q * 9 * s, hipy), K, F], 'skin', 15 * s); f.limb([(cx + q * 9 * s, hipy), (K[0], K[1] - 8 * s)], 'dgray', 19 * s)
        f.poly([(F[0] - 9 * s, F[1] - 1), (F[0] + 9 * s, F[1] - 1), (F[0] + 9 * s, F[1] + 9 * s), (F[0] - 9 * s, F[1] + 9 * s)], 'white', 'dark')
    B = [(-29, -4), (29, -4), (31, 14), (18, 56), (-18, 56), (-31, 14)]
    f.poly([(cx + x * s, sy + y * s) for x, y in B], 'teal', 'dark'); f.rect(cx - 17 * s, hipy - 6 * s, cx + 17 * s, hipy + 5 * s, 'dgray', 'dark')
    for q in (-1, 1):                                        # 背中の筋肉
        f.poly([(cx + q * x * s, sy + y * s) for x, y in ((4, 12), (26, 8), (28, 16), (15, 42), (4, 48))], 'dteal')
    f.line([(cx, sy + 4 * s), (cx, sy + 48 * s)], 'dark')
    f.limb([(cx, sy - 2 * s), (cx, sy - 14 * s)], 'dskin', 11 * s); f.circ(cx, sy - 24 * s, 16 * s, 'brown', 'dark'); f.rect(cx - 9 * s, sy - 13 * s, cx + 9 * s, sy - 9 * s, 'dskin')
    for q in (-1, 1): f.circ(cx + q * 16 * s, sy - 22 * s, 3 * s, 'skin', 'dark')
    hs = []
    for q in (-1, 1):                                        # 腕（肩→ひじ→手）
        S = (cx + q * 26 * s, sy + 2 * s); g = seg(drop, 0, .35)
        Hd = (lerp(cx + q * 40 * s, cx + q * 50 * s, g), lerp(by, sy - 40 * s, g)); d = math.hypot(Hd[0] - S[0], Hd[1] - S[1]); h = math.sqrt(max(0, (38 * s) ** 2 - d * d / 4))
        n = (-(Hd[1] - S[1]) / d, (Hd[0] - S[0]) / d); n = (n[0] * q, n[1] * q) if n[0] * q * q > 0 else (-n[0] * q, -n[1] * q)
        n = (abs(n[0]) * q, abs(n[1])); E = ((S[0] + Hd[0]) / 2 + n[0] * h, (S[1] + Hd[1]) / 2 + n[1] * h)
        f.limb([S, E], 'skin', 13 * s); f.limb([E, Hd], 'skin', 11 * s); f.limb([S, (lerp(S[0], E[0], .45), lerp(S[1], E[1], .45))], 'teal', 16 * s, 'dteal')
        if hot: f.line([(lerp(E[0], Hd[0], .15), lerp(E[1], Hd[1], .15)), (lerp(E[0], Hd[0], .7), lerp(E[1], Hd[1], .7))], 'red', 6 * s)
        if drop:
            for v in (-6, -2, 2, 6): f.line([Hd, (Hd[0] + v * s, Hd[1] - 12 * s)], 'skin', 4 * s)
        f.circ(*Hd, 7 * s, 'skin', 'dark'); hs.append(Hd)
        if not drop: [f.line([(Hd[0] + v * s, Hd[1] - 4 * s), (Hd[0] + v * s, Hd[1] + 3 * s)], 'dskin') for v in (-3, 0, 3)]
    return hs, (cx, sy)

def floor(f, y):
    f.rect(0, y, W, H if y > BOT else BOT, 'dgray'); f.line([(0, y), (W, y)], 'gray')

def gym(f, y):
    f.rect(0, TOP, W, BOT, 'wall'); [f.rect(x, 74, x + 42, 108, 'bg', 'dgray') for x in range(18, W, 58)]; floor(f, y)

def forearm(f, c):
    """前腕の断面（横・模式図）。c=0 開く / 1 握る"""
    f.poly([(-4, 128), (90, 132), (150, 146), (150, 192), (90, 236), (-4, 246)], 'skin', 'dark'); f.poly([(-4, 234), (88, 225), (150, 184), (150, 192), (90, 236), (-4, 246)], 'dskin')
    f.limb([(150, 168), (196, 164)], 'skin', 44); f.rect(140, 148, 170, 187, 'skin')
    f.line([(-4, 152), (140, 160)], 'dark', 14); f.line([(-4, 152), (140, 160)], 'bone', 12); f.line([(140, 160), (206, 156)], 'dark', 11); f.line([(140, 160), (206, 156)], 'bone', 9)
    f.circ(140, 160, 9, 'bone', 'dark'); f.line([(10, 156), (130, 163)], 'dbone', 2)
    C = (197, 212); a0, a1 = -62, lerp(28, 172, c); n = 10
    arc = lambda r, m=1.: [(C[0] + math.cos(math.radians(lerp(a0, a1 * m + a0 * (1 - m), i / n))) * r, C[1] + math.sin(math.radians(lerp(a0, a1 * m + a0 * (1 - m), i / n))) * r) for i in range(n + 1)]
    f.circ(*C, 21, 'dgray', 'dark'); f.circ(*C, 16, 'gray'); f.circ(C[0] - 5, C[1] - 5, 4, 'white')
    f.limb([(206, 160)] + arc(37), 'skin', 25); f.line([(206, 158)] + arc(41, .96), 'bone', 7)
    sh = 13 * c; T = [(104 - sh, 206 + sh * .3), (150, 184), (186, 179)] + arc(28.5, .95)      # 腱
    f.line(T, 'dark', 7); f.line(T, 'tendon', 5)
    w = lerp(17, 24, c); xs = [i / 16 for i in range(17)]; L, R = 4, 116 - sh
    up = [(lerp(L, R, q), 206 - math.sin(q * math.pi) ** .7 * w) for q in xs]; dn = [(lerp(L, R, q), 206 + math.sin(q * math.pi) ** .7 * w) for q in reversed(xs)]
    f.poly(up + dn, 'pink' if c > .5 else 'dpink', 'dark')
    for v in (-.6, -.2, .2, .6): f.line([(lerp(L, R, q), 206 + v * math.sin(q * math.pi) ** .7 * w) for q in xs[2:15]], 'dred' if c > .5 else 'pink')
    return C

SQ = lambda u: seg(u, 1.2, 3.2)                              # 血管が押される度合い
def phase(u): return sum(lerp(1, .13, SQ(i / 24)) for i in range(int(u * 24))) / 24

def vessel(f, u):
    f.rect(0, TOP, W, BOT, 'dpink'); q = SQ(u); cy = 206; j = math.sin(u * 30) * (q > .9)
    hw = lambda x: 37 - 27 * q * math.exp(-((x - 135) / 92) ** 4)
    xs = list(range(-6, W + 8, 6))
    for k in range(7):                                       # 筋線維の束
        for sg in (-1, 1):
            o = 17 + k * 20
            pts = [(x, cy + sg * (hw(x) + o + j)) for x in xs]; f.line(pts, 'dark', 19); f.line(pts, 'pink' if k % 2 else 'dpink', 17); f.line([(x, y - 4) for x, y in pts], 'dpink' if k % 2 else 'pink')
    for d, col in ((7, 'dark'), (6, 'red'), (0, 'dred')): f.poly([(x, cy - hw(x) - d) for x in xs] + [(x, cy + hw(x) + d) for x in reversed(xs)], col)
    ph = phase(u) * 62; rng = np.random.RandomState(4)
    for i in range(16):
        x = (i * 19.5 + ph + rng.randint(0, 7)) % 312 - 20; v = rng.uniform(-.62, .62); h = hw(x); r = min(8, h * .62); y = cy + v * (h - r)
        f.circ(x, y, r, 'red', 'dark'); f.circ(x, y, max(1, r * .4), 'dred')
        if i % 2 == 0: f.circ(x + r, y - r, 3, 'cyan', 'dark')
    if q > .05:
        for x in (75, 135, 195):
            for sg in (-1, 1):
                b = cy + sg * (62 - 10 * q); a = b + sg * 30; f.line([(x, a), (x, b)], 'dark', 7); f.line([(x, a), (x, b)], 'yel', 4); f.poly([(x, b - sg * 11), (x - 8, b), (x + 8, b)], 'yel', 'dark')

def fibers(f, u, bl):
    """疲れの物質がたまる筋肉と、落ちていく力の目盛り（数値なし）"""
    f.rect(0, TOP, W, BOT, 'bg'); k = seg(u, .5, 4.6); rng = np.random.RandomState(11); sh = (1 if bl else -1) * (.3 < k < .97)
    for i in range(4):
        y = 122 + i * 52 + sh; w = 21 + 2 * k; f.rect(12, y - w, 186, y + w, 'dpink', 'dark')
        for x in range(20, 184, 12): f.rect(x, y - w + 2, x + 3, y + w - 2, 'pink' if k < .6 else 'dred')
    for i in range(92):
        x, y, t0 = rng.randint(20, 178), 122 + 52 * (i % 4) + rng.randint(-16, 17), rng.rand()
        if t0 < k: r = 2 + i % 3; f.circ(x + math.sin(u * 2 + i) * 2, y, r, 'amb', 'dark'); f.rect(x - 1, y - 1, x, y - 1, 'yel')
    p = 1 - .78 * k; f.rect(212, 96, 242, 292, 'dark', 'white'); y0 = lerp(288, 100, p); f.rect(216, y0, 238, 288, 'cyan' if p > .6 else ('yel' if p > .38 else 'red'))
    for y in range(124, 288, 24): f.line([(212, y), (218, y)], 'white')

def hand(f, x, y, op=1., c='skin', s=1., m=1):
    """手のひら。m=1 親指が左 / -1 親指が右"""
    X = lambda v: x + v * s * m
    for dx, l in ((-13, 21), (-4, 26), (5, 25), (14, 19)): f.limb([(X(dx), y), (X(dx * (1 + .25 * op)), y - (12 + l * op) * s)], c, 7 * s)
    f.limb([(X(-14), y + 10 * s), (X(-17 - 11 * op), y - (2 + 6 * op) * s)], c, 8 * s); f.limb([(x, y + 10 * s), (x, y + 30 * s)], c, 17 * s)
    f.poly([(X(-17), y - 5 * s), (X(18), y - 5 * s), (X(16), y + 17 * s), (X(-14), y + 17 * s)], c, 'dark'); f.rect(x - 7 * s, y + 14 * s, x + 7 * s, y + 20 * s, c)

def draw(sc, t, u, fonts):
    id = sc['id']; bl = int(u * 6) % 2 == 0
    if id == 'card': return card(sc, u, fonts)
    f = Frame('bg', fonts); k = u - POP.get(id, 99)
    if id == 'title':
        stars(f, t, 0, 60); floor(f, 432); p = .55 * seg(u, .3, 1.2); j = math.sin(u * 40) * (1.2 < u < 1.9)
        pullup(f, 135 + j, 206, p, max(0, k), 432, 1.15, u > 1.1 and k < 0)
        f.text(W / 2, 74 - 8 * (1 - seg(u, 0, .25)), sc['lines'][0], 27, 'white', 'mm', 'dark')
        f.text(W / 2, 112 - 8 * (1 - seg(u, .1, .35)), sc['lines'][1], 33, 'yel', 'mm', 'dark')
        if u > .5: f.text(W / 2, 148, sc['sub'], 14.5, 'beige', 'mm')
        return f
    if id == 'end':
        stars(f, t, 0, 56)
        for i, l in enumerate(sc['lines']):
            if u > .15 + .3 * i: f.text(W / 2, 78 + 37 * i, l, 29, 'white', 'mm', 'dark')
        if u > .8: f.text(W / 2, 160, sc['accent'], 22, 'yel', 'mm', 'dark')
        if u > 1.3: f.text(W / 2, 193, sc['sub'], 14, 'beige', 'mm')
        op = .5 - .5 * math.cos(u / 1.5 * math.tau); f.rect(0, 432, W, H, 'dgray')
        for x, m in ((68, -1), (202, 1)): hand(f, x, 336, op, s=1.9, m=m); f.rect(x - 17, 392, x + 17, 431, 'skin'); f.line([(x - 18, 392), (x - 18, 431)], 'dark'); f.line([(x + 18, 392), (x + 18, 431)], 'dark')
        return f
    if id == 'hook':
        gym(f, 326)
        p = .5 - .5 * math.cos(min(u, 1.95) / 1.3 * math.tau) if u < 1.3 else .55 * seg(u, 1.3, 2.); j = 1.5 * math.sin(u * 42) * (1.9 < u < 2.7)
        hs, S = pullup(f, 135 + j, 128, p, max(0, k), 326, 1., u > 1.6 and k < 0)
        if 1.9 < u < 2.7: [spark(f, hs[i][0] + (14 if i else -14), hs[i][1] - 14, 'yel' if bl else 'red', 4) for i in (0, 1)]
        if k > 0: f.text(135, 88 - 8 * (1 - seg(k, 0, .12)), 'パッ！', 30, 'yel', 'mm', 'dark')
    elif id == 'tendon':
        c = .5 - .5 * math.cos(u / 1.9 * math.tau); f.rect(0, TOP, W, BOT, 'bg'); forearm(f, c)
        if u > .5: label(f, 18, 290, '指を曲げる筋肉', (58, 214), 'white', frm=(66, 287))
        if u > 1.2: label(f, 142, 316, '腱（けん）', (152, 184), frm=(164, 313))
        if u > 1.9: label(f, 226, 262, 'バー', (199, 220), 'white', frm=(236, 259))
        if u > .3: label(f, 14, 84, 'ひじ側', None, 'cyan', size=12); label(f, 256, 84, '手', None, 'cyan', 'ra', size=12)
    elif id == 'hold':
        f.rect(0, TOP, W, BOT, 'wall'); om = math.tau / 2.4; p = .5 - .5 * math.cos(u * om); pullup(f, 72, 96, p, 0, 400, .78, True)
        for i, (nm, col) in enumerate((('指の筋肉', 'red'), ('腕の筋肉', 'cyan'))):
            x0, y0 = 148, 100 + i * 128; f.rect(x0, y0, 258, y0 + 72, 'dark', 'gray'); f.text(x0, y0 - 19, nm, 14, 'white', chip=True)
            n = int(min(1, u / 5) * 106); g = lambda x: (.82 + .04 * math.sin(x * .9)) if i == 0 else (.14 + .7 * max(0, math.sin((x / 106 * 5) * om)) ** 1.5)
            pts = [(x0 + 2 + x, y0 + 68 - 60 * g(x)) for x in range(n + 1)]
            for x, y in pts: f.line([(x, y), (x, y0 + 70)], {'red': 'dred', 'cyan': 'blue'}[col])
            if n > 1: f.line(pts, col, 2)
        f.text(72, 326, 'はたらき方のイメージ', 11, 'white', 'mm', chip=True)
        if u > 1.2: f.text(203, 187, 'ずっと強い', 12.5, 'yel', 'mm', chip=True)
        if u > 2.4: f.text(203, 315, '強い・弱いをくり返す', 10.5, 'cyan', 'mm', chip=True)
    elif id == 'flow':
        vessel(f, u)
        if u > .4: label(f, 14, 71, '筋肉', None, 'white')
        label(f, 14, 328, '血管', (30, 226), 'yel', frm=(26, 325))
        if u > .7: f.circ(200, 337, 4, 'cyan', 'dark'); label(f, 256, 328, '酸素', None, 'cyan', 'ra')
        if u > 3.4: f.text(135, 76, 'ギュッ', 24, 'yel', 'mm', 'dark')
    elif id == 'waste':
        fibers(f, u, bl)
        f.text(227, 78, '握る力', 13.5, 'white', 'mm', chip=True); f.text(98, 326, '筋肉の中（模式図）', 12, 'white', 'mm', chip=True)
        if u > 1.4: label(f, 14, 70, '疲れに関わる物質', None, 'yel', size=12)
    elif id == 'tips':
        stars(f, t, TOP + 4, BOT - 4); n = sum(u > .3 + 1.7 * i for i in range(3))
        for i, (a, b) in enumerate((('手を開いて休む', '血のめぐりが戻る'), ('チョーク', '懸垂で役立った研究あり'), ('ストラップ', '引く種目で握力を助ける'))[:n]):
            y = 106 + 98 * i; f.rect(14, y - 42, 84, y + 42, 'dark', 'yel'); v = u - .3 - 1.7 * i
            if i == 0:
                op = .5 - .5 * math.cos(v / 1.4 * math.tau); hand(f, 50, y + 3, op, s=.95)
            if i == 1:
                hand(f, 50, y + 3, 1, s=.95); f.dither(50, y + 1, 30, 26, 'white', .9, ('skin',)); rng = np.random.RandomState(int(v * 8))
                for _ in range(9): f.rect(*(lambda x, z: (x, z, x + 1, z + 1))(50 + rng.randint(-29, 29), y + rng.randint(-34, 30)), 'white')
            if i == 2:
                f.limb([(50, y + 6), (50, y + 34)], 'skin', 16); f.line([(20, y - 12), (78, y - 12)], 'dark', 11); f.line([(20, y - 12), (78, y - 12)], 'gray', 9)
                f.limb([(39, y - 9), (60, y - 9)], 'skin', 19); [f.line([(x, y - 17), (x, y - 3)], 'dskin') for x in (43, 50, 57)]
                f.limb([(50, y + 17), (68, y - 4)], 'amb', 6); [f.line([(x, y - 18), (x + 3, y - 6)], 'amb', 4) for x in (67, 73)]; f.rect(41, y + 15, 59, y + 23, 'amb', 'dark')
            f.text(96, y - 24, a, 18, 'yel', outline='dark'); f.text(96, y + 6, b, 13.5, 'white')
    bands(f, sc, u)
    return f

def synth(tl, path):
    s = Synth(tl['duration'], 9); at = {}; [at.setdefault(c['id'], c['start']) for c in tl['scenes']]
    hits = [at[i] + d for i, d in POP.items()]
    # Gm-E♭-B♭-F。血管と疲れの場面は Gm-Cm-E♭-D で重くする
    ch = [(43, (58, 62, 67)), (51, (58, 63, 67)), (46, (58, 62, 65)), (41, (57, 60, 65))]; dk = [(43, (58, 62, 67)), (48, (60, 63, 67)), (39, (58, 63, 67)), (50, (57, 62, 66))]
    me = [[79, 0, 82, 79, 0, 74, 79, 0], [79, 0, 75, 0, 82, 79, 75, 0], [74, 77, 0, 82, 0, 77, 74, 0], [77, 0, 81, 0, 84, 81, 77, 0]]
    md = [[74, 0, 0, 70, 0, 0, 74, 0], [75, 0, 0, 72, 0, 0, 0, 0], [75, 0, 0, 79, 0, 0, 75, 0], [74, 0, 0, 78, 0, 0, 0, 0]]
    dark = lambda t: at['flow'] - .8 <= t < at['waste'] + 5
    s.bgm(lambda t: dk if dark(t) else ch, lambda t: md if dark(t) else me, mute=hits)
    s.scene_sfx(tl['scenes'])
    for i, h in enumerate(hits):                               # 手が離れて落ちる
        v = .7 if i == 0 else 1.; s.add(h, s.noise(.06, 55), .8 * v); s.add(h, s.tone(88, .36, .5, dec=3, end=55), .22 * v)
        s.add(h + .34, s.tone(48, .25, kind='tri', dec=11, end=28), .8 * v); s.add(h + .34, s.noise(.1, 35, 4), .3 * v); s.add(h - .75, s.tone(57, .72, .5, dec=.2, end=64), .06)
    for i in range(4): s.add(at['flow'] + 1.2 + .5 * i, s.tone(52 - 2 * i, .3, kind='tri', dec=8, end=40 - 2 * i), .4)
    s.add(at['waste'] + .6, s.tone(67, 4., .5, dec=.25, end=48), .05)
    for i in range(3): s.add(at['tips'] + .3 + 1.7 * i, s.tone(74 + 3 * i, .22, .25, dec=10), .14)
    for i, m in enumerate((67, 70, 74, 79, 82, 86)): s.add(tl['duration'] - 1.6 + .05 * i, s.tone(m, 1.4, .25, dec=2.6), .07)
    s.save(path)

if __name__ == '__main__': run(HERE, 'timeline_grip.json', 'grip_fatigue', draw, synth)
