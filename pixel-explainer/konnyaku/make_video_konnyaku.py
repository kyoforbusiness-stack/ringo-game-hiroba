#!/usr/bin/env python3
"""ドット絵解説ショート「こんにゃくは何で固まる？」生成スクリプト
使い方:  python3 make_video_konnyaku.py --font NotoSansJP_700Bold.ttf [--out DIR] [--stills 秒,秒]
"""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
from engine import *
PAL.update(imo=(140, 98, 72), dimo=(100, 66, 50), kon=(138, 138, 146), dkon=(100, 100, 112), konw=(232, 230, 222), leaf=(70, 140, 72))
MID = 212                                                     # 上段と下段の境目

def tuber(f, x, y, r):
    f.d.ellipse([round(x - r), round(y - r * .72), round(x + r), round(y + r * .72)], PAL['imo'], PAL['dark'])
    if r > 7:
        f.d.ellipse([round(x - r * .42), round(y - r * .72), round(x + r * .42), round(y - r * .36)], PAL['dimo'], PAL['dark'])
        [f.rect(x + a * r, y + b * r, x + a * r + 1, y + b * r + 1, 'dimo') for a, b in ((-.6, 0), (-.3, .3), (.1, .1), (.4, .35), (.65, -.05), (-.05, .5))]
    f.poly([(x - r * .16, y - r * .5), (x + r * .16, y - r * .5), (x, y - r * 1.05)], 'pink', 'dark')

def plant(f, x, y, h):
    """こんにゃくの葉（一本の茎から傘のように開く）"""
    if h < 4: return
    f.line([(x, y), (x, y - h * .62)], 'leaf', max(2, h * .07))
    for a, dx, dy in ((-1, .56, .74), (1, .56, .74), (0, .06, .9)):
        J, tip = (x, y - h * .62), (x + (a or 1) * dx * h, y - h * dy); f.line([J, tip], 'leaf', 2)
        for k in (.4, .7, 1.):                                # 小葉は左右に垂れる
            px, py = lerp(J[0], tip[0], k), lerp(J[1], tip[1], k); q = h * (.17 - .03 * k)
            for e in (-1, 1): f.poly([(px, py - q * .35), (px + e * q * .9, py - q * .1), (px + e * q * 1.25, py + q * .65), (px + e * q * .3, py + q * .3)], 'green', 'leaf')

def block(f, x, y, w, h, c='kon', specks=True, wob=0., outline='dark'):
    """こんにゃくの板"""
    d = h * .32; f.poly([(x + wob, y), (x + d + wob, y - d), (x + w + d + wob, y - d), (x + w + wob, y)], c, outline); f.poly([(x + w + wob, y), (x + w + d + wob, y - d), (x + w + d, y - d + h), (x + w, y + h)], 'dkon' if c == 'kon' else 'beige', outline)
    f.poly([(x + wob, y), (x + w + wob, y), (x + w, y + h), (x, y + h)], c, outline)
    if specks:
        rng = np.random.RandomState(4); n = int(w * h / 34 * specks)
        for a, b in rng.rand(max(n, 1), 2)[:n]: f.rect(x + 3 + a * (w - 6), y + 3 + b * (h - 6), x + 4 + a * (w - 6), y + 4 + b * (h - 6), 'dark')

def threads(f, x0, x1, y0, y1, u, open_=1., net=0., off=0., n=5, c='white', shake=0., water=0., seed=2):
    """グルコマンナンの糸。open_=ほどけ具合、net=網目、off=目印の外れ具合"""
    rng = np.random.RandomState(seed); m = 25; gap = (y1 - y0) / n; amp = gap / 2; P = []
    for i in range(n):
        base = y0 + gap * (i + .5); ph, cx = rng.rand() * 6, lerp(x0, x1, (i * .37 + .18) % 1); L = []
        for j in range(m):
            k = j / (m - 1); X = lerp(x0, x1, k); a = k * 15 + ph; rr = min(amp * 1.05, 13) * (.25 + .75 * k)
            coil = (cx + math.cos(a) * rr, base + math.sin(a) * rr)
            loose = (X, base + 5 * math.sin(k * 9 + ph + u * 1.1) + 3 * math.sin(k * 17 - u * .8 + ph))
            mesh = (X, base + amp * math.cos(k * math.pi * 6 + i * math.pi) + shake * math.sin(u * 23 + j + i))
            p = [lerp(coil[q], loose[q], open_) for q in (0, 1)]; L.append(tuple(lerp(p[q], mesh[q], net) for q in (0, 1)))
        P.append(L)
    if water > 0:
        W_ = rng.rand(90, 2)
        for i, (a, b) in enumerate(W_[:int(90 * water)]): f.circ(lerp(x0 + 3, x1 - 3, a) + 2 * math.sin(u * 1.7 + i), lerp(y0 + 3, y1 - 3, b) + 2 * math.cos(u * 1.3 + i), 2, 'cyan')
    for L in P: f.line(L, 'dark', 5); f.line(L, c, 3)
    if net > .85:
        for i in range(n - 1):
            for j in range(m):
                if j % 4 == 0 and (j // 4 + i) % 2 == 0: f.circ(lerp(P[i][j][0], P[i + 1][j][0], .5), lerp(P[i][j][1], P[i + 1][j][1], .5), 4, 'yel' if off >= 0 else 'pink', 'dark')
    if off >= 0 and off < 1:                                  # 目印
        for i, L in enumerate(P):
            for j in range(2 + i % 2, m - 1, 5):
                q = seg(off, .5 * ((i * 3 + j) % 7) / 7, .5 + .5 * ((i * 3 + j) % 7) / 7); X, Y_ = L[j]; X += 26 * q * math.sin(i * 2 + j); Y_ += -5 - 22 * q
                if q < .97 and y0 - 8 < Y_: f.poly([(X, Y_ - 4), (X + 4, Y_), (X, Y_ + 4), (X - 4, Y_)], 'pink', 'dark')

def tank(f, x0, x1, y, c='konw'):
    f.rect(x0 - 4, y - 4, x1 + 4, y + 2, 'gray', 'dark'); f.rect(x0, y + 2, x1, MID, 'gray', 'dark'); [f.rect(x, y + 8, x + 3, MID - 4, 'dgray') for x in (x0 + 8, x1 - 11)]
    f.d.ellipse([round(x0), round(y - 8), round(x1), round(y + 4)], PAL[c], PAL['dark'])

def fire(f, x, y, u, n=5):
    for i in range(n): h = 8 + 4 * math.sin(u * 13 + i * 2); X = x + (i - (n - 1) / 2) * 11; f.poly([(X - 5, y), (X, y - h), (X + 5, y)], 'yel' if i % 2 else 'red')

def split(f, top='wall', bot='bg'):
    f.rect(0, TOP, W, MID, top); f.rect(0, MID, W, BOT, bot)
def seam(f): f.rect(0, MID - 1, W, MID + 1, 'yel')
def arrow(f, x, y): f.poly([(x - 5, y - 7), (x + 5, y), (x - 5, y + 7)], 'yel', 'dark')

def draw(sc, t, u, fonts):
    id = sc['id']; f = Frame('bg', fonts); br = math.sin(u * 2.4)
    if id == 'title':
        f.rect(0, 0, W, H, 'wall'); f.rect(0, 424, W, H, 'dteal'); [plant(f, x, 426, h) for x, h in ((34, 66), (238, 74))]
        hy = 330 + .8 * br; human(f, 135, 462, 250, ((116, hy + 6), (154, hy + 6)), 'teal', 'dteal', 'dgray', 0, 'beige', mouth='sad' if u > 1 else None, bob=.8 * br); tuber(f, 135, hy, 23)
        if u > .8: label(f, 184, 296, 'こんにゃく芋', (152, 326), 'white', frm=(200, 312), size=11.5)
        if u > 1.2: f.text(56, 232, '生はダメ', 15, 'yel', 'mm', chip=True)
        f.text(W / 2, 32, '身近な食べ物の作り方', 14, 'beige', 'mm')
        f.text(W / 2, 74 - 8 * (1 - seg(u, 0, .25)), sc['lines'][0], 32, 'white', 'mm', 'dark')
        f.text(W / 2, 118 - 8 * (1 - seg(u, .1, .35)), sc['lines'][1], 35, 'yel', 'mm', 'dark')
        if u > .5: f.text(W / 2, 164, sc['sub'], 16, 'white', 'mm', chip=True)
        return f
    if id == 'grow':
        split(f, 'cyan', 'dred'); f.circ(28, 100, 11, 'yel'); f.rect(0, 156, W, MID, 'brown'); f.rect(0, 156, W, 160, 'leaf')
        yr = min(2, int(u / 1.7)); p = clamp((u - 1.7 * yr) / 1.7); g = yr + seg(p, .1, .8); lf = seg(p, .05, .4) * (1 - (seg(p, .82, .98) if yr < 2 else 0))
        plant(f, 104, 158, (24 + 16 * yr) * lf); tuber(f, 104, 182, 4 + 3.4 * g)
        human(f, 214, 160, 92, ((192, 116), None), 'blue', 'bg', 'dgray', -1, 'beige', bob=.4 * br); f.line([(191, 98), (191, 159)], 'brown', 3); f.poly([(191, 154), (180, 157), (180, 161), (191, 160)], 'gray', 'dark')
        f.text(12, 122, ('一年目', '二年目', '三年目')[yr], 15, 'yel', chip=True)
        f.circ(135, 282, 62, 'pink', 'dark'); f.circ(135, 282, 56, 'dpink')                         # 細胞の中のトゲ
        for i in range(9): a = -.55 + .03 * i; k = 38 - abs(i - 4) * 3; d = (i - 4) * 5; c, s_ = math.cos(a), math.sin(a); X, Y_ = 135 - s_ * d, 282 + c * d; f.poly([(X - c * k, Y_ - s_ * k), (X, Y_ - 2), (X + c * k, Y_ + s_ * k), (X, Y_ + 2)], 'white', 'dark')
        spark(f, 162 + 2 * br, 260, 'yel', 5)
        f.text(10, 222, '芋の中には', 12.5, 'white', chip=True)
        if u > 1: f.text(135, 338, 'トゲのような結晶が口を刺す', 13, 'yel', 'mm', chip=True)
        if u > 2: f.text(262, 222, 'イメージ図', 10.5, 'white', 'ra', chip=True)
    elif id == 'powder':
        split(f)
        for i, x in enumerate((6, 95, 184)):
            f.rect(x, 64, x + 80, 184, 'bg', 'gray'); on = u > .2 + .9 * i
            if i: arrow(f, x - 5, 122)
            if not on: continue
            if i == 0:
                k = abs(math.sin(u * 4)); f.rect(x + 6, 150, x + 74, 158, 'amb', 'dark'); tuber(f, x + 30, 136, 19); f.rect(x + 41, 118, x + 52, 152, 'bg')
                for q in (0, 1): f.rect(x + 50 + 11 * q, 124, x + 56 + 11 * q, 150, 'beige', 'imo')
                f.poly([(x + 38, 92 + 22 * k), (x + 46, 92 + 22 * k), (x + 46, 126 + 22 * k), (x + 42, 128 + 22 * k)], 'gray', 'white'); f.rect(x + 38, 74 + 22 * k, x + 46, 92 + 22 * k, 'brown', 'dark')
            if i == 1:
                f.circ(x + 62, 82, 9, 'yel'); [f.line([(x + 62 + math.cos(a) * 12, 82 + math.sin(a) * 12), (x + 62 + math.cos(a) * 16, 82 + math.sin(a) * 16)], 'yel') for a in np.arange(8) * .785 + u]
                for r_ in range(2): f.rect(x + 6, 128 + 26 * r_, x + 74, 131 + 26 * r_, 'brown'); [f.d.ellipse([x + 8 + 22 * c, 118 + 26 * r_, x + 28 + 22 * c, 128 + 26 * r_], PAL['beige'], PAL['imo']) for c in range(3)]
                for c in range(3): f.line([(x + 14 + 18 * c + 2 * math.sin(u * 4 + j), 112 - 4 * j) for j in range(4)], 'gray')
            if i == 2:
                a = 10 * math.sin(u * 5); f.poly([(x + 14, 122), (x + 66, 122), (x + 56, 158), (x + 24, 158)], 'gray', 'dark'); f.d.ellipse([x + 14, 115, x + 66, 129], PAL['konw'], PAL['dark']); f.limb([(x + 40 + a, 84), (x + 40 + a * .3, 122)], 'brown', 7)
                for j in range(5): f.rect(x + 24 + 8 * j, 110 - (u * 20 + 7 * j) % 14, x + 25 + 8 * j, 111 - (u * 20 + 7 * j) % 14, 'white')
            f.text(x + 40, 173, ('切る', '乾かす', '粉にする')[i], 14, 'yel', 'mm')
        f.text(8, 222, '粉の粒の中では', 12.5, 'white', chip=True)
        for i, x in enumerate((52, 135, 218)): y = 284 + (6 if i == 1 else 0); f.circ(x, y, 37, 'beige', 'dark'); f.circ(x, y, 33, 'dbone'); threads(f, x - 22, x + 22, y - 25, y + 25, u, 0, n=2, seed=i + 3)
        if u > 1.6: f.text(135, 337, '長い糸が、丸まってつまっている', 13, 'yel', 'mm', chip=True)
    elif id == 'swell':
        split(f); q = seg(u, .8, 4.6); a = u * 3; px = 135 + 20 * math.cos(a)
        human(f, 135, 284, 214, ((px - 2, 150 + 3 * math.sin(a)), (px + 6, 138 + 3 * math.sin(a))), 'white', 'gray', 'dgray', 0, 'white', 'teal', legs=False); tank(f, 72, 198, 184 - 6 * q)
        f.limb([(px + 6, 118 + 3 * math.sin(a)), (px - 4, 184 - 4 * q)], 'amb', 5)
        if u < 2.6: [f.rect(92 + (i * 37) % 84, 140 + (u * 60 + i * 13) % 34, 94 + (i * 37) % 84, 142 + (u * 60 + i * 13) % 34, 'white') for i in range(9)]
        f.text(10, 78, '水と粉を', 13, 'white', chip=True); f.text(10, 100, 'まぜる', 13, 'white', chip=True)
        threads(f, 8, 262, 240, 330, u, q, n=4, water=.15 + .85 * q)
        f.text(8, 220, '糸がほどけて、水を抱える', 12.5, 'yel', chip=True)
        f.poly([(212, 340), (216, 336), (220, 340), (216, 344)], 'pink', 'dark'); f.text(226, 334, '目印', 11.5, 'pink')
        if u > 4.2: f.text(104, 337, 'ほとんど水', 14, 'cyan', 'mm', chip=True)
    elif id == 'lime':
        split(f); q = seg(u, .3, 1.1); fl = 1.1 < u < 4.6; mix = seg(u, 1.4, 5); J = (174, 122)
        human(f, 112, 284, 214, ((92, 156), J), 'white', 'gray', 'dgray', 1, 'white', 'teal', legs=False); tank(f, 104, 230, 180, 'konw' if mix < .5 else 'bone')
        A = -.3 + 1.2 * q if u < 4.6 else .9 - 1.2 * seg(u, 4.6, 5.2); rot = lambda a, b: (J[0] + 12 + a * math.cos(A) - b * math.sin(A), J[1] + a * math.sin(A) + b * math.cos(A))
        f.poly([rot(-10, -16), rot(14, -16), rot(20, -20), rot(14, -8), rot(14, 16), rot(-10, 16)], 'cyan', 'dark'); f.circ(*J, 214 * BODY['hand'] * .8, 'skin', 'dark')
        if fl: sp = rot(20, -18); f.line([sp, (sp[0] + 3, sp[1] + 14), (sp[0] + 4, 178)], 'white', 4)
        label(f, 262, 74, '石灰水', None, 'cyan', 'ra', size=14)
        n_ = seg(u, 3.4, 6.2); off = clamp((u - 1.5) / 3); threads(f, 8, 262, 240, 330, u, 1, n_, off, n=4, water=1)
        f.text(8, 220, '目印が外れて…' if u < 3.6 else '糸どうしがつながる', 12.5, 'yel', chip=True)
        f.text(262, 220, '有力な説', 12.5, 'pink', 'ra', chip=True)
        if u > 6.2: f.text(135, 337, '水を抱えたまま、網目に', 13.5, 'cyan', 'mm', chip=True)
    elif id == 'heat':
        split(f)
        if u < 2.7:
            f.poly([(66, 118), (204, 118), (196, 184), (74, 184)], 'gray', 'dark'); f.d.ellipse([66, 106, 204, 130], PAL['cyan'], PAL['dark']); [f.rect(x, 126, x + 14, 134, 'dgray', 'dark') for x in (50, 206)]
            w = 2.5 * math.sin(u * 8) * (1 - seg(u, 0, 2)); block(f, 106, 104 + 1.5 * br, 48, 18, 'kon', .8, w); fire(f, 135, 206, u, 9)
            [f.circ(84 + (i * 29) % 104, 120 - (u * 22 + i * 7) % 10, 2 + i % 2, 'white') for i in range(9)]; [f.line([(92 + 42 * c + 3 * math.sin(u * 4 + j), 92 - 5 * j) for j in range(5)], 'gray', 2) for c in range(3)]
            f.text(10, 66, '形にして、ゆでる', 13, 'white', chip=True)
            threads(f, 8, 262, 240, 330, u, 1, 1, 1, n=4, shake=.8, water=1); f.text(8, 220, '網目がしっかりする', 12.5, 'yel', chip=True)
        else:
            v = u - 2.7; m = seg(v, .6, 2.8); f.text(135, 72, 'もう一度あたためると…', 13.5, 'white', 'mm', chip=True)
            for i, x in enumerate((67, 203)):
                f.rect(x - 52, 176, x + 52, 182, 'gray', 'dark'); fire(f, x, 200, u, 7)
                if i == 0:
                    h = lerp(40, 7, m); w = lerp(24, 46, m); f.poly([(x - w * .8, 176 - h), (x + w * .8, 176 - h), (x + w, 176), (x - w, 176)], 'red', 'dark')
                    if h > 16: f.line([(x - w * .6, 176 - h + 5), (x - w * .72, 170)], 'pink', 3)
                else: block(f, x - 28, 150, 48, 26, 'kon', 1.)
                f.text(x, 104, ('ゼリー', 'こんにゃく')[i], 15, ('pink', 'yel')[i], 'mm', 'dark')
                threads(f, x - 58, x + 58, 240, 324, u, 1, 1 - .95 * m if i == 0 else 1, -1 if i == 0 else 1, n=4, c=('pink', 'white')[i], shake=.8, water=.45, seed=2 + i)
                if m > .8: f.text(x, 338, ('ほどけて溶ける', 'そのまま')[i], 13.5, ('pink', 'yel')[i], 'mm', chip=True)
            f.text(8, 220, 'ゼラチンの網目', 11.5, 'white', chip=True); f.text(144, 220, 'こんにゃくの網目', 11.5, 'white', chip=True); f.rect(134, 90, 136, BOT, 'yel')
    elif id == 'black':
        split(f); q = seg(u, 1.2, 3.4)
        f.rect(0, 176, W, MID, 'brown'); block(f, 24, 134, 80, 40, 'konw', 0); mixc = 'konw' if q < .45 else 'kon'; block(f, 156, 134, 80, 40, mixc, .25 + 1.1 * q if q > .02 else 0)
        f.text(66, 196, '粉だけだと白い', 13, 'white', 'mm'); 
        if u > 1: f.text(200, 196, '海藻の粉入り', 13, 'yel', 'mm')
        if .8 < u < 3.6: [f.rect(162 + (i * 23) % 80, 82 + (u * 50 + i * 11) % 42, 163 + (i * 23) % 80, 84 + (u * 50 + i * 11) % 42, 'dark') for i in range(16)]
        if u > .6: f.poly([(176, 66), (216, 66), (210, 82), (182, 82)], 'dteal', 'dark'); f.text(262, 90, 'ひじきなど', 11.5, 'white', 'ra', chip=True)
        if u <= 3.6:                                          # 海藻→粉
            for i in range(5): f.line([(30 + 14 * i + 5 * math.sin(u * 2.5 + i + j * .7) * j / 6, 316 - 9 * j) for j in range(8 - i % 2 * 2)], 'dteal' if i % 2 else 'leaf', 5)
            arrow(f, 122, 284); f.poly([(150, 312), (240, 312), (212, 276), (194, 268), (176, 278)], 'dark', 'gray'); [f.rect(166 + (i * 17) % 60, 306 - (i * 11) % 22, 167 + (i * 17) % 60, 307 - (i * 11) % 22, 'gray') for i in range(14)]
            f.text(12, 222, '黒い粒の材料は', 12.5, 'white', chip=True); f.text(62, 334, '海藻', 13, 'white', 'mm', chip=True); f.text(195, 334, '乾かして粉に', 13, 'white', 'mm', chip=True)
        if u > 3.6: f.text(12, 222, '昔のこんにゃくは', 12.5, 'white', chip=True)
        if u > 3.8: tuber(f, 48, 282, 28)
        if u > 4.4: arrow(f, 92, 284); f.d.ellipse([106, 262, 158, 304], PAL['imo'], PAL['dark']); [f.rect(114 + (i * 13) % 36, 270 + (i * 7) % 26, 116 + (i * 13) % 36, 271 + (i * 7) % 26, 'dimo') for i in range(12)]
        if u > 5: arrow(f, 172, 284); block(f, 186, 268, 58, 32, 'kon', 1.2)
        for a, x, s_ in ((3.8, 48, '皮ごと'), (4.4, 132, 'すりおろす'), (5, 218, '黒っぽい')):
            if u > a: f.text(x, 315, s_, 13, 'white', 'mm', chip=True)
        if u > 5.6: f.text(135, 338, '黒い色は、その見た目のなごり', 13, 'yel', 'mm', chip=True)
    elif id == 'end':
        split(f, 'wall', 'dimo')
        for i, x in enumerate((8, 142)):
            if u < .2 + 1.1 * i: continue
            f.rect(x, 64, x + 120, 184, 'bg', 'gray')
            if i: arrow(f, x - 7, 122)
            if i == 0:
                f.rect(x + 14, 132, x + 106, 164, 'gray', 'dark'); f.rect(x + 18, 136, x + 102, 160, 'cyan'); f.limb([(x + 26, 74), (x + 60, 74), (x + 60, 86)], 'gray', 8); f.rect(x + 57, 91, x + 63, 136, 'white'); block(f, x + 36, 128 + br, 42, 18, 'kon', 1)
                [f.circ(x + 60 + 14 * math.cos(j * 1.3 + u * 6), 126 - abs(6 * math.sin(j + u * 8)), 2, 'white') for j in range(5)]
            else: f.rect(x + 22, 88, x + 100, 160, 'cyan', 'white'); f.rect(x + 22, 88, x + 100, 97, 'green', 'white'); f.rect(x + 22, 151, x + 100, 160, 'green', 'white'); block(f, x + 34, 114, 46, 28, 'kon', 1); f.line([(x + 28, 104), (x + 28, 144)], 'white', 2)
            f.text(x + 60, 174, ('水で洗う', '袋につめる')[i], 13.5, 'yel', 'mm')
        k = .5 - .5 * math.cos(clamp((u - 2.6) / 1.1) * math.pi) if u < 5 else 1 - seg(u, 5, 5.6); M = (76, 262)
        hd = (lerp(104, 98, k), lerp(306, 278, k)); (hx, hy, r), _ = human(f, 70, 414, 192, ((44, 318), hd), 'blue', 'bg', 'dgray', 1, bob=.5 * br, legs=False, mouth='open' if .5 < k else None)
        tip = (lerp(128, hx + 14, k), lerp(302, hy + 9, k)); [f.line([(hd[0], hd[1] - 2 + 3 * q), (tip[0], tip[1] + 2 * q)], 'amb', 2) for q in (0, 1)]; f.poly([(tip[0] - 7, tip[1] + 6), (tip[0] + 7, tip[1] + 6), (tip[0], tip[1] - 7)], 'kon', 'dark'); f.circ(*hd, 192 * .036, 'skin', 'dark')
        f.rect(0, 326, W, BOT, 'brown', 'dark'); f.poly([(136, 296), (258, 296), (244, 334), (150, 334)], 'imo', 'dark'); f.d.ellipse([136, 284, 258, 308], PAL['amb'], PAL['dark'])
        f.poly([(150, 300), (176, 300), (163, 280)], 'kon', 'dark'); [f.rect(158 + 3 * j, 293 + j % 2 * 3, 159 + 3 * j, 294 + j % 2 * 3, 'dark') for j in range(4)]; f.d.ellipse([180, 286, 208, 300], PAL['konw'], PAL['dark']); f.d.ellipse([212, 283, 230, 301], PAL['white'], PAL['dark']); f.rect(232, 288, 250, 298, 'dbone', 'dark')
        [f.line([(168 + 28 * c + 3 * math.sin(u * 3 + j), 276 - 5 * j) for j in range(6)], 'gray', 2) for c in range(3)]
        if u > 2.2: f.text(262, 222, 'おでんで、いただきます', 13, 'yel', 'ra', chip=True)
    if id not in ('title',): seam(f)
    bands(f, sc, u)
    if 'warn' in sc and u > .6: f.rect(10, 424, W - 10, 452, 'dred', 'yel'); f.text(W / 2, 438, sc['warn'], 13, 'white', 'mm')
    return f

def synth(tl, path):
    s = Synth(tl['duration'], 9); at = {c['id']: c['start'] for c in tl['scenes']}
    ch = [(53, (60, 65, 69)), (50, (57, 62, 65)), (46, (58, 62, 65)), (48, (58, 60, 64))]                                   # F-Dm-B♭-C7
    me = [[81, 0, 77, 79, 0, 81, 84, 0], [82, 81, 0, 77, 0, 74, 77, 0], [74, 0, 77, 0, 82, 81, 77, 0], [79, 0, 76, 0, 82, 79, 76, 72]]
    s.bgm(lambda t: ch, lambda t: me); s.scene_sfx(tl['scenes'])
    for i in range(3): s.add(at['grow'] + .15 + 1.7 * i, s.tone(65 + 4 * i, .5, .25, dec=4, end=77 + 4 * i), .08)
    for i in range(7): s.add(at['powder'] + .4 + .785 * i, s.noise(.05, 60, 2), .16)
    s.add(at['swell'] + .8, s.tone(53, 3.8, .5, dec=.2, end=72), .05); s.add(at['lime'] + 1.1, s.noise(3.4, .4, 5), .05)
    for i in range(8): s.add(at['lime'] + 1.8 + .33 * i, s.tone(88 - i, .08, .125, dec=24), .07)
    for i, m in enumerate((65, 69, 72, 77)): s.add(at['lime'] + 6.0 + .07 * i, s.tone(m, .6, .25, dec=5), .1)
    s.add(at['heat'], s.noise(6.8, .1, 24), .035); s.add(at['heat'] + 3.3, s.tone(72, 1.8, .5, dec=.8, end=50), .07); s.add(at['heat'] + 5.2, s.tone(77, .4, .25, dec=7), .12)
    for i in range(3): s.add(at['black'] + (3.8, 4.4, 5)[i], s.tone(69 + 4 * i, .22, .25, dec=10), .12)
    for i in range(2): s.add(at['end'] + .2 + 1.1 * i, s.tone(72 + 5 * i, .22, .25, dec=10), .12)
    s.add(at['end'] + 3.8, s.tone(60, .12, kind='tri', dec=12, end=48), .35)
    for i, m in enumerate((65, 69, 72, 77, 81, 84)): s.add(tl['duration'] - 1.6 + .05 * i, s.tone(m, 1.4, .25, dec=2.6), .07)
    s.save(path)

if __name__ == '__main__': run(HERE, 'timeline_konnyaku.json', 'konnyaku', draw, synth)
