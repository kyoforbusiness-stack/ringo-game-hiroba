#!/usr/bin/env python3
"""ドット絵科学解説ショート「スクワットで膝が鳴る理由」生成スクリプト
使い方:  python3 make_video_knee.py --font NotoSansJP_700Bold.ttf [--out DIR] [--stills 秒,秒]
"""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
from engine import *

POP = dict(title=1.5, hook=2.5, bubble=2.9, snap=2.3)     # 音が鳴る時刻（場面内）

def squat(f, p, oy=0, hit=0):
    """横から見たスクワット。p=0 立つ / 1 しゃがむ"""
    r = math.radians; A = (128, 294 + oy); a, b, c = r(lerp(3, 34, p)), r(lerp(3, 88, p)), r(lerp(5, 42, p))
    K = (A[0] + math.sin(a) * 54, A[1] - math.cos(a) * 54); Hp = (K[0] - math.sin(b) * 54, K[1] - math.cos(b) * 54)
    N = (Hp[0] + math.sin(c) * 60, Hp[1] - math.cos(c) * 60); hd = (N[0] + math.sin(c * .5) * 21, N[1] - math.cos(c * .5) * 21)
    o = 9                                                       # 奥の脚
    f.limb([(Hp[0] + o, Hp[1]), (K[0] + o, K[1]), (A[0] + o, A[1])], 'dskin', 15); f.limb([(Hp[0] + o, Hp[1]), (lerp(Hp[0], K[0], .6) + o, lerp(Hp[1], K[1], .6))], 'dark', 17)
    for k, col in ((o, 'gray'), (0, 'white')):
        x, y = A[0] + k, A[1]; f.poly([(x - 10, y - 5), (x + 7, y - 5), (x + 25, y + 3), (x + 25, y + 9), (x - 10, y + 9)], col, 'dark')
    f.limb([K, A], 'skin', 16); f.limb([Hp, K], 'skin', 19)
    f.limb([Hp, (lerp(Hp[0], K[0], .55), lerp(Hp[1], K[1], .55))], 'dgray', 22)
    f.limb([Hp, (lerp(Hp[0], N[0], .9), lerp(Hp[1], N[1], .9))], 'teal', 27)
    f.limb([Hp, (lerp(Hp[0], N[0], .08), lerp(Hp[1], N[1], .08))], 'dgray', 25)
    f.limb([N, (lerp(N[0], hd[0], .6), lerp(N[1], hd[1], .6))], 'dskin', 10)
    f.circ(*hd, 16, 'skin', 'dark'); x, y = map(round, hd)
    f.d.chord([x - 16, y - 16, x + 16, y + 16], 165, 320, PAL['brown'], PAL['dark']); f.rect(x + 7, y - 3, x + 8, y + (0 if not hit else -2), 'dark')
    f.rect(x + 16, y, x + 18, y + 3, 'skin'); f.line([(x + 6, y + 8), (x + 11, y + 8)], 'dred')
    if hit: f.text(x + 34, y - 22, '？', 20, 'white', 'mm', 'dark')
    # バーと腕
    B = (N[0] - 9, N[1] + 3); E = (B[0] - 2 + 8 * p, B[1] + 30)
    f.circ(*B, 23, 'dgray', 'dark'); f.circ(*B, 16, 'gray'); f.circ(*B, 14, 'dgray'); f.circ(*B, 5, 'gray', 'dark')
    S = (lerp(N[0], Hp[0], .14) + 4, lerp(N[1], Hp[1], .14)); f.limb([S, E, B], 'skin', 10); f.limb([S, (lerp(S[0], E[0], .5), lerp(S[1], E[1], .5))], 'teal', 13, 'dteal')
    return K

def floor(f, y):
    f.rect(0, y, W, H if y > BOT else BOT, 'dgray'); f.line([(0, y), (W, y)], 'gray')

def waves(f, x, y, k, c='yel'):
    """音の波紋"""
    for i in range(3):
        r = 14 + 26 * k + 11 * i
        for q in (-50, 130): f.d.arc([round(x - r), round(y - r), round(x + r), round(y + r)], q, q + 80, PAL[c], 2)

def pop(f, x, y, t, k, size=30, c='yel'):
    f.text(x, y - 8 * (1 - seg(k, 0, .12)), t, size, c, 'mm', 'dark')

def knee(f, cx, cy, s, th, puff=0, red=0, frag=False, bubble=0, blink=False):
    """膝の断面（横・模式図）。th=曲げ具合 0..1、右が前"""
    a = math.radians(lerp(6, 62, th)); up = (-math.sin(a), -math.cos(a)); fw = (math.cos(a), -math.sin(a))
    P = lambda x, y: (cx + x * s, cy + y * s); q = lambda u, v: P(up[0] * u + fw[0] * v, up[1] * u + fw[1] * v)
    for g, col in ((2, 'dark'), (0, 'dskin')):
        f.line([P(0, 0), q(190, 2)], col, 88 * s + 2 * g); f.line([P(0, 20), P(-6, 200)], col, 72 * s + 2 * g)
        f.circ(*P(6, 8), (50 + 9 * puff) * s + g, col)
    f.line([P(0, 0), q(190, 2)], 'dpink', 74 * s); f.line([P(-4, 40), P(-10, 200)], 'dpink', 58 * s); f.circ(*P(4, 8), (43 + 8 * puff) * s, 'dpink')
    for v in (-28, -22, 24, 30): f.line([q(52, v), q(190, v)], 'pink')
    # 関節の袋と滑液
    f.circ(*P(7, 12), (39 + 7 * puff) * s + 1, 'dark'); f.circ(*P(7, 12), (39 + 7 * puff) * s, 'red' if red and blink else 'cyan')
    # 太ももの骨
    f.line([q(8, -4), q(190, 0)], 'dark', 25 * s + 2); f.line([q(8, -4), q(190, 0)], 'bone', 25 * s); f.line([q(40, -9), q(190, -8)], 'dbone', 5 * s)
    f.circ(*P(0, -2), 28 * s + 1, 'dark'); f.circ(*P(0, -2), 28 * s, 'white'); f.circ(*P(0, -3), 24 * s, 'dbone'); f.circ(*P(-2, -5), 21 * s, 'bone')
    f.line([q(0, -4), q(60, -2)], 'bone', 19 * s)
    # すねの骨
    f.poly([P(-31, 35), P(-20, 32), P(0, 35), P(20, 32), P(31, 36), P(27, 52), P(12, 74), P(10, 200), P(-18, 200), P(-16, 74), P(-29, 52)], 'bone', 'dark')
    f.poly([P(-30, 36), P(-20, 33), P(0, 36), P(20, 33), P(30, 37), P(29, 41), P(-29, 41)], 'white'); f.poly([P(-15, 78), P(-10, 78), P(-10, 200), P(-17, 200)], 'dbone')
    # お皿の骨と腱
    b = a * .62; pc = (math.cos(b) * 41, -math.sin(b) * 41 - 2)
    f.line([q(120, 20), q(60, 26), P(*pc), P(25, 58)], 'dark', 7 * s + 2); f.line([q(120, 20), q(60, 26), P(*pc), P(25, 58)], 'tendon', 7 * s)
    ang = -b; pts = [(pc[0] + math.cos(t) * 8 * math.cos(ang) - math.sin(t) * 15 * math.sin(ang), pc[1] + math.cos(t) * 8 * math.sin(ang) + math.sin(t) * 15 * math.cos(ang)) for t in [i / 14 * math.tau for i in range(14)]]
    f.poly([P(*z) for z in pts], 'bone', 'dark')
    if frag: f.poly([P(-26, 25), P(-20, 21), P(-15, 27), P(-21, 31)], 'red', 'dark')
    if red: f.dither(*P(6, 14), 62 * s, 50 * s, 'red', .9 if blink else .6, ('cyan', 'dpink', 'pink', 'dskin', 'tendon'))
    if bubble:
        for x, y, r in ((8, 29.5, 2.6), (-9, 30, 2), (20, 26, 2)): f.circ(*P(x, y), r * s * bubble, 'white', 'blue')
    return P

def gap_zoom(f, gap, bub, u):
    """骨と骨のすき間の拡大図"""
    f.rect(0, TOP, W, BOT, 'cyan'); rng = np.random.RandomState(5)
    for i in range(34):
        x, y = rng.randint(0, W), rng.randint(150, 300); x = (x + u * (3 + i % 5)) % W; f.rect(x, y, x + 3 + i % 4, y, 'white' if i % 3 else 'blue')
    yb = 206 - gap / 2
    f.circ(135, yb - 260, 261, 'dark'); f.circ(135, yb - 260, 260, 'white'); f.circ(135, yb - 274, 258, 'dbone'); f.circ(135, yb - 280, 258, 'bone')
    yt = 212 + gap / 2; q = [(x, yt - ((x - 135) / 34) ** 2) for x in range(-4, W + 5, 6)]
    for dy, col in ((-1, 'dark'), (0, 'white'), (13, 'dbone'), (19, 'bone')): f.poly([(x, y + dy) for x, y in q] + [(W + 4, BOT + 4), (-4, BOT + 4)], col)
    rng = np.random.RandomState(9)
    for i in range(46):                                        # 骨の中のすかすか模様
        x, y = rng.randint(0, W), rng.choice([rng.randint(TOP, max(TOP + 1, int(yb) - 46)), rng.randint(int(yt) + 34, BOT - 4)]); f.circ(x, y, 1 + i % 3, 'dbone')
    if bub:
        w = bub; f.d.ellipse([135 - 46 * w - 1, 209 - gap * .33 * w - 1, 135 + 46 * w + 1, 209 + gap * .33 * w + 1], PAL['blue'])
        f.d.ellipse([135 - 46 * w, 209 - gap * .33 * w, 135 + 46 * w, 209 + gap * .33 * w], PAL['white'])
        f.line([(135 - 30 * w, 209 - gap * .16 * w), (135 - 12 * w, 209 - gap * .22 * w)], 'cyan', 2)
        for x, y, r in ((62, 212, 4), (212, 210, 5), (196, 204, 3), (76, 203, 2)): f.circ(x, y, r * w, 'white', 'blue')

def mini_leg(f, x, y, kind, bl):
    """サインの絵。曲げた膝（右が前）"""
    x -= 6; K = (x + 12, y - 16)
    f.limb([(x - 30, y - 22), K], 'skin', 21); f.limb([(x - 30, y - 22), (x - 14, y - 19)], 'dgray', 24)
    f.limb([K, (x + 2, y + 25)], 'skin', 18)
    if kind == 0: burst(f, *K, 15 + 3 * bl)
    if kind == 1: f.circ(*K, 19 + bl, 'dark'); f.circ(*K, 18 + bl, 'dskin'); f.circ(*K, 13 + bl, 'red'); f.circ(K[0] - 5, K[1] - 5, 4, 'pink')
    if kind == 2:
        f.circ(*K, 13, 'cyan', 'dark'); f.rect(K[0] - 9, K[1] - 9, K[0] + 9, K[1] - 3, 'bone'); f.rect(K[0] - 9, K[1] + 4, K[0] + 9, K[1] + 9, 'bone')
        f.poly([(K[0] - 6, K[1] + 4), (K[0], K[1] - 4), (K[0] + 6, K[1] + 3)], 'red', 'dark')
        for q in (-8, 8): spark(f, x + 38, y - 14 + q, 'yel' if bl else 'amb', 3)
    if kind == 3:
        f.d.arc([x - 10, y - 14, x + 38, y + 34], -50, 75, PAL['gray'], 3); X = (x + 38, y + 8)
        f.line([(X[0] - 7, X[1] - 7), (X[0] + 7, X[1] + 7)], 'red', 4); f.line([(X[0] + 7, X[1] - 7), (X[0] - 7, X[1] + 7)], 'red', 4)

def draw(sc, t, u, fonts):
    id = sc['id']; bl = int(u * 6) % 2 == 0
    if id == 'card': return card(sc, u, fonts)
    f = Frame('bg', fonts); k = u - POP.get(id, 99)
    if id == 'title':
        stars(f, t, 0, 60); floor(f, 418); p = seg(u, .5, 1.5) if u < 2 else 1 - seg(u, 2.1, 3)
        K = squat(f, p, 114, 0 < k < 1.2)
        if 0 < k < .7: waves(f, *K, k); pop(f, 212, 318, 'パキッ', k, 25)
        f.text(W / 2, 74 - 8 * (1 - seg(u, 0, .25)), sc['lines'][0], 27, 'white', 'mm', 'dark')
        f.text(W / 2, 112 - 8 * (1 - seg(u, .1, .35)), sc['lines'][1], 33, 'yel', 'mm', 'dark')
        if u > .5: f.text(W / 2, 148, sc['sub'], 14.5, 'beige', 'mm')
        return f
    if id == 'end':
        stars(f, t, 0, 56)
        for i, l in enumerate(sc['lines']):
            if u > .15 + .3 * i: f.text(W / 2, 78 + 37 * i, l, 29, 'white', 'mm', 'dark')
        if u > .8: f.text(W / 2, 160, sc['accent'], 26, 'yel', 'mm', 'dark')
        if u > 1.3: f.text(W / 2, 195, sc['sub'], 14, 'beige', 'mm')
        floor(f, 418); squat(f, .5 - .5 * math.cos(u / 2.2 * math.tau), 114)
        return f
    if id == 'hook':
        f.rect(0, TOP, W, BOT, 'wall'); [f.rect(x, 74, x + 42, 108, 'bg', 'dgray') for x in range(18, W, 58)]; floor(f, 304)
        f.rect(44, 104, 50, 303, 'dgray', 'dark'); f.rect(32, 298, 62, 303, 'dgray', 'dark')
        p = seg(u, .3, 2.5) if u < 3.1 else 1 - seg(u, 3.1, 4.4)
        K = squat(f, p)
        if k > 0:
            if k < 1: waves(f, *K, k)
            pop(f, 196, 138, 'パキッ！', k, 28)
    elif id == 'fluid':
        th = .32 + .25 * math.sin(u * 2 - .8); P = knee(f, 128, 186, 1.5, th)
        if u > .4: label(f, 204, 70, 'お皿の骨', P(math.cos(math.radians(lerp(6, 62, th)) * .62) * 41, -math.sin(math.radians(lerp(6, 62, th)) * .62) * 41 - 2), frm=(228, 87))
        if u > .9: label(f, 14, 322, '滑液（かつえき）', P(-24, 24), 'cyan', frm=(40, 319))
        if u > 1.5: label(f, 192, 322, 'すねの骨', P(2, 66), frm=(214, 319))
    elif id == 'bubble':
        g = lerp(18, 26, seg(u, .4, 2.8)) + (22 * seg(k, 0, .12) if k > 0 else 0)
        gap_zoom(f, g, seg(k, 0, .1) if k > 0 else 0, u)
        if .4 < u < 2.9:                                       # 引き離される向き
            for x in (60, 210):
                d = 3 * math.sin(u * 8); f.line([(x, 172 - d), (x, 146 - d)], 'blue', 4); f.poly([(x - 8, 148 - d), (x + 8, 148 - d), (x, 136 - d)], 'blue')
        if u < 2.9: label(f, 104, 253, '滑液', (135, 211), 'cyan', frm=(120, 250))
        label(f, 14, 71, '太ももの骨'); label(f, 14, 328, 'すねの骨'); label(f, 256, 328, '拡大図', None, 'white', 'ra', size=11.5)
        if k > 0:
            if k < .4: rays(f, 135, 209, k)
            if k < 1.9: pop(f, 135, 118, 'パキッ！', k, 32)
            if k > .7: label(f, 172, 262, '気泡', (158, 214), 'white', frm=(186, 259))
    elif id == 'snap':
        f.rect(0, TOP, W, BOT, 'dpink')
        for x in range(8, W, 17): f.line([(x, TOP), (x - 14, BOT)], 'pink')
        f.poly([(78, TOP), (188, TOP), (180, 150), (196, 205), (180, 262), (192, BOT), (74, BOT), (86, 262), (74, 205), (88, 150)], 'bone', 'dark')
        f.poly([(170, TOP), (187, TOP), (179, 150), (195, 205), (179, 262), (191, BOT), (172, BOT), (164, 262), (178, 205), (164, 150)], 'dbone')
        f.circ(133, 208, 33, 'dark'); f.circ(133, 208, 32, 'dbone'); f.circ(130, 205, 27, 'bone'); f.circ(124, 198, 8, 'white')
        # 端は右へ動くが、中央は出っぱりに引っかかり、最後に飛びこえる
        e = lerp(62, 172, seg(u, .3, 3.0)); wob = 7 * math.exp(-5 * k) * math.sin(k * 60) if k > 0 else 0
        m = min(e, 98) if k < 0 else lerp(98, max(e, 172), seg(k, 0, .08)) + wob
        n = 12; pts = [(lerp(e, m, math.exp(-((y - 208) / 46) ** 2)), y) for y in [TOP + 2 + (BOT - TOP - 4) * i / n for i in range(n + 1)]]
        f.line(pts, 'dark', 16); f.line(pts, 'tendon', 14); f.line([(x - 3, y) for x, y in pts], 'white'); f.line([(x + 3, y) for x, y in pts], 'pink')
        if u > .4 and k < 0: label(f, 14, 71, '腱（けん）', pts[2], 'white', frm=(40, 88))
        if u > .9: label(f, 14, 318, '骨の出っぱり', (126, 222), frm=(70, 315))
        label(f, 256, 328, '拡大図', None, 'white', 'ra', size=11.5)
        if 0 < k < 1.8:
            if k < .4: rays(f, 150, 208, k)
            pop(f, 84, 122, 'パチッ！', k, 30)
    elif id == 'compare':
        th = .3 + .22 * math.sin(u * 2)
        knee(f, 62, 186, .72, th, bubble=1); 
        # 左右を別の枠として仕切る
        g = Frame('bg', fonts); knee(g, 70, 186, .72, th, puff=.7, red=1, blink=bl)
        f.im.paste(g.im.crop((0, 0, 135, H)), (135, 0)); f.d = ImageDraw.Draw(f.im)
        f.rect(134, TOP, 136, BOT, 'yel')
        waves(f, 70, 192, .1 + (u * 1.2) % 1 * .4, 'cyan'); waves(f, 212, 192, .1 + (u * 1.2) % 1 * .4, 'red')
        f.text(67, 78, '音だけ', 19, 'cyan', 'mm', 'dark')
        if u > .9: f.text(203, 78, '音と痛み', 19, 'yel', 'mm', 'dark'); burst(f, 212, 196, 11 + 3 * bl)
        if u > 1.6: f.text(67, 330, '様子を見る', 14, 'cyan', 'mm', chip=True)
        if u > 2.2: f.text(203, 330, '受診を考える', 14, 'yel', 'mm', chip=True)
    elif id == 'signs':
        stars(f, t, TOP + 4, BOT - 4); n = sum(u > .3 + .7 * i for i in range(4))
        for i, nm in enumerate(('痛み', '腫（は）れ', '引っかかる', '動かしにくい')[:n]):
            x, y = (70, 200)[i % 2], (120, 248)[i // 2]
            f.rect(x - 52, y - 42, x + 52, y + 36, 'dark', 'yel'); mini_leg(f, x, y - 2, i, bl); f.text(x, y + 52, nm, 15, 'white', 'mm', chip=True)
    bands(f, sc, u)
    return f

def synth(tl, path):
    s = Synth(tl['duration'], 5); at = {}; [at.setdefault(c['id'], c['start']) for c in tl['scenes']]
    hits = [at[i] + d for i, d in POP.items()]
    # 前作と区別できるよう F-C-Dm-B♭。サイン紹介の場面だけ Dm 系で落ち着かせる
    ch = [(41, (57, 60, 65)), (48, (60, 64, 67)), (50, (57, 62, 65)), (46, (58, 62, 65))]; dk = [(50, (57, 62, 65)), (46, (58, 62, 65)), (43, (58, 62, 67)), (45, (57, 61, 64))]
    me = [[77, 0, 81, 0, 84, 81, 77, 0], [79, 0, 76, 79, 0, 72, 76, 0], [74, 77, 0, 81, 0, 77, 74, 0], [77, 0, 74, 0, 70, 74, 77, 79]]
    md = [[74, 0, 0, 77, 0, 0, 74, 0], [70, 0, 0, 74, 0, 0, 0, 0], [70, 0, 0, 79, 0, 0, 77, 0], [76, 0, 0, 73, 0, 0, 0, 0]]
    dark = lambda t: at['compare'] + 1 <= t < at['end'] - 1
    s.bgm(lambda t: dk if dark(t) else ch, lambda t: md if dark(t) else me, mute=hits[1:])
    s.scene_sfx(tl['scenes'])
    for i, h in enumerate(hits):                               # 乾いた「パキッ」
        v = .6 if i == 0 else 1.; s.add(h, s.noise(.05, 70), 1.1 * v); s.add(h, s.tone(96, .06, .5, dec=45, end=70), .8 * v)
        s.add(h + .035, s.noise(.09, 45, 2), .7 * v); s.add(h, s.tone(52, .22, kind='tri', dec=14, end=34), .8 * v)
    s.add(at['bubble'] + .4, s.tone(45, 2.4, .5, dec=.2, end=57), .05)
    s.add(at['snap'] + .5, s.tone(50, 1.7, .5, dec=.2, end=65), .05)
    for i in range(4): s.add(at['signs'] + .3 + .7 * i, s.tone(69 - i, .16, .25, dec=12), .14)
    for i, m in enumerate((65, 69, 72, 77, 81, 84)): s.add(tl['duration'] - 1.6 + .05 * i, s.tone(m, 1.4, .25, dec=2.6), .07)
    s.save(path)

if __name__ == '__main__': run(HERE, 'timeline_knee.json', 'knee_crack', draw, synth)
