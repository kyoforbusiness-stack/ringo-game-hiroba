#!/usr/bin/env python3
"""ドット絵解説ショート「イエス・キリストの誕生と生涯」生成スクリプト
使い方:  python3 make_video_jesus.py --font NotoSansJP_700Bold.ttf [--out DIR] [--stills 秒,秒]
"""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
from engine import *

def person(f, x, y, s, robe, shade, kind='', hands=(), look=0, bob=0., cut=0.):
    """長い衣の人（正面）。y=足元、hands=手先の座標、look=-1左/1右、cut=下を隠す長さ"""
    y0 = y - 76 * s + bob; hx, hy = x + 2 * look * s, y - 91 * s + bob; r = 13 * s; X = lambda *p: [(x + a * s, b) for a, b in p]
    if kind == 'jesus': f.poly([(hx - 15 * s, hy - 4 * s), (hx + 15 * s, hy - 4 * s), (hx + 16 * s, hy + 21 * s), (hx - 16 * s, hy + 21 * s)], 'brown', 'dark')
    if kind == 'veil': f.poly([(hx - 15 * s, hy - 6 * s), (hx + 15 * s, hy - 6 * s), (x + 22 * s, y0 + 34 * s), (x - 22 * s, y0 + 34 * s)], shade, 'dark')
    if not cut: [f.circ(x + q * 8 * s, y - 1, 5 * s, 'dskin', 'dark') for q in (-1, 1)]
    f.poly(X((-11, y0), (11, y0), (20, y0 + 20 * s), (24, y - 3 - cut), (-24, y - 3 - cut), (-20, y0 + 20 * s)), robe, 'dark')
    for q in (-9, 3, 12): f.line([(x + q * s * .7, y0 + 44 * s), (x + q * s, y - 6 - cut)], shade)
    f.rect(x - 20 * s, y0 + 36 * s, x + 20 * s, y0 + 41 * s, shade)
    if kind == 'jesus': f.poly(X((-13, y0 + 1), (-3, y0), (19, y0 + 37 * s), (11, y0 + 41 * s)), 'dred')
    for q, h in zip((-1, 1), list(hands) + [(x + q * 9 * s, y0 + 37 * s) for q in (-1, 1)][len(hands):]):
        S = (x + q * 14 * s, y0 + 8 * s); M = (lerp(S[0], h[0], .5) + q * 5 * s, lerp(S[1], h[1], .5) + 6 * s)
        f.limb([S, M, h], robe, 11 * s); f.circ(*h, 5 * s, 'skin', 'dark')
    f.circ(hx, hy, r, 'skin', 'dark'); A, B = round(hx), round(hy); w = round(r)
    if kind in ('jesus', 'beard', 'old', 'cloth', 'turban'):
        c = 'gray' if kind == 'old' else 'brown'; f.d.chord([A - w, B - w, A + w, B + w], 25, 155, PAL[c], PAL['dark'])
        f.rect(hx - 3 * s, hy + 6 * s, hx + 3 * s, hy + 7 * s, 'dpink')
    if kind in ('', 'jesus', 'beard', 'old'): f.d.chord([A - w, B - w, A + w, B + w], 195, 345, PAL['gray' if kind == 'old' else 'brown'], PAL['dark'])
    if kind == 'veil': f.d.chord([A - w - 1, B - w - 2, A + w + 1, B + w + 1], 192, 348, PAL[robe], PAL['dark'])
    if kind == 'cloth':
        f.poly([(hx - 14 * s, hy - 6 * s), (hx, hy - 16 * s), (hx + 14 * s, hy - 6 * s), (hx + 15 * s, hy + 12 * s), (hx + 11 * s, hy - 4 * s), (hx - 11 * s, hy - 4 * s), (hx - 15 * s, hy + 12 * s)], 'beige', 'dark'); f.line([(hx - 13 * s, hy - 6 * s), (hx + 13 * s, hy - 6 * s)], shade, 2)
    if kind == 'turban': f.d.ellipse([round(hx - 15 * s), round(hy - 26 * s), round(hx + 15 * s), round(hy - 3 * s)], PAL['beige'], PAL['dark']); [f.line([(hx - 13 * s, hy - (9 + 5 * k) * s), (hx + (12 - 3 * k) * s, hy - (15 + 5 * k) * s)], 'dbone') for k in (0, 1)]; f.circ(hx, hy - 9 * s, 2.5 * s, 'red')
    for q in (-1, 1): f.rect(hx + (q * 5 + 2 * look) * s - 1, hy + s, hx + (q * 5 + 2 * look) * s, hy + 3 * s, 'dark')

def baby(f, x, y, s, u):
    """飼い葉おけの赤ちゃん"""
    f.dither(x, y - 16 * s, 58 * s, 44 * s, 'yel', .5 + .06 * math.sin(u * 3))
    for q in (-1, 1): f.limb([(x + q * 24 * s, y), (x - q * 16 * s, y - 22 * s)], 'brown', 5 * s)
    f.poly([(x - 34 * s, y - 26 * s), (x + 34 * s, y - 26 * s), (x + 24 * s, y - 8 * s), (x - 24 * s, y - 8 * s)], 'brown', 'dark')
    for i in range(11): X = x + (-31 + 6.2 * i) * s; f.line([(X, y - 24 * s), (X + (i % 3 - 1) * 4 * s, y - 33 * s)], 'yel', 2)
    f.d.ellipse([round(x - 18 * s), round(y - 39 * s), round(x + 24 * s), round(y - 24 * s)], PAL['white'], PAL['dark']); f.line([(x + 2 * s, y - 38 * s), (x + 7 * s, y - 25 * s)], 'gray')
    f.circ(x - 17 * s, y - 33 * s, 8 * s, 'skin', 'dark'); f.line([(x - 21 * s, y - 32 * s), (x - 18 * s, y - 32 * s)], 'dark')

def star(f, x, y, r, u):
    k = r * (1 + .12 * math.sin(u * 4)); f.dither(x, y, k * 2.2, k * 2.2, 'yel', .45)
    for a, l in ((0, .7), (math.pi / 2, 1.25), (math.pi, .7), (-math.pi / 2, 1)):
        f.poly([(x + math.cos(a) * k * l * 1.3, y + math.sin(a) * k * l * 1.3), (x + math.cos(a + 1.57) * k * .22, y + math.sin(a + 1.57) * k * .22), (x + math.cos(a - 1.57) * k * .22, y + math.sin(a - 1.57) * k * .22)], 'white')
    f.circ(x, y, k * .3, 'white')

def hills(f, y, c, amp=12, ph=0., bot=BOT):
    f.poly([(0, bot)] + [(x, y + amp * math.sin(x / 42 + ph)) for x in range(0, W + 9, 9)] + [(W, bot)], c)

def sheep(f, x, y, s):
    [f.rect(x + q * s - 1, y - 7 * s, x + q * s + 1, y, 'dark') for q in (-8, 7)]
    for a, b, r in ((-8, -12, 7), (0, -15, 8), (8, -12, 7), (0, -9, 7)): f.circ(x + a * s, y + b * s, r * s, 'white')
    f.circ(x - 15 * s, y - 15 * s, 5 * s, 'dgray')

def house(f, x, y, w, h, lit=False, c='dbone'):
    f.rect(x, y - h, x + w, y, c, 'dark'); f.rect(x - 2, y - h - 3, x + w + 2, y - h, 'beige' if c == 'dbone' else 'dgray', 'dark')
    f.rect(x + w * .35, y - h * .62, x + w * .65, y - h * .28, 'yel' if lit else 'dark', 'dark')

def cross(f, x, y, h, c):
    f.rect(x - h * .045, y - h, x + h * .045, y, c); f.rect(x - h * .3, y - h * .76, x + h * .3, y - h * .67, c)

def stable(f, u, y):
    """屋根と柱、灯り"""
    f.poly([(16, 154), (135, 98), (254, 154), (254, 164), (135, 110), (16, 164)], 'brown', 'dark'); [f.rect(x, 160, x + 8, y, 'brown', 'dark') for x in (24, 238)]
    f.line([(135, 112), (135, 132)], 'gray'); f.dither(135, 140, 40, 34, 'amb', .35 + .05 * math.sin(u * 9)); f.rect(130, 132, 140, 146, 'yel', 'dark')

def two(f, fonts, fn):
    """左右2枚を仕切って並べる"""
    for i, x in enumerate((0, 135)):
        g = Frame('bg', fonts); fn(g, i); f.im.paste(g.im.crop((0, 0, 135, H)), (x, 0))
        for q in g.texts: f.texts.append((q[0] + x,) + q[1:])
    f.d = ImageDraw.Draw(f.im); f.rect(134, TOP, 136, BOT, 'yel')

def draw(sc, t, u, fonts):
    id = sc['id']; f = Frame('bg', fonts); bob = math.sin(u * 2.2)
    if id == 'title':
        stars(f, t, 0, 330); star(f, 135, 218, 22 * seg(u, .1, .9) + .1, u); hills(f, 382, 'wall', 10, 1, H); hills(f, 412, 'dteal', 8, 3, H)
        for x, w, h in ((40, 34, 26), (78, 28, 38), (110, 44, 30), (158, 30, 42), (192, 38, 28)): house(f, x, 424, w, h, int(x) % 4 < 3, 'dgray')
        f.text(W / 2, 74 - 8 * (1 - seg(u, 0, .25)), sc['lines'][0], 25, 'white', 'mm', 'dark')
        f.text(W / 2, 114 - 8 * (1 - seg(u, .1, .35)), sc['lines'][1], 36, 'yel', 'mm', 'dark')
        if u > .5: f.text(W / 2, 154, sc['sub'], 14.5, 'beige', 'mm')
        return f
    if id == 'end':
        stars(f, t, 0, 300); star(f, 135, 246, 20, u); hills(f, 390, 'wall', 10, 1, H); hills(f, 420, 'dteal', 8, 3, H); baby(f, 137, 416, 1.15, u)
        for i, l in enumerate(sc['lines']):
            if u > .15 + .3 * i: f.text(W / 2, 70 + 34 * i, l, 21, 'white', 'mm', 'dark')
        if u > .9: f.text(W / 2, 148, sc['accent'], 26, 'yel', 'mm', 'dark')
        if u > 1.4: f.text(W / 2, 184, sc['sub'], 13.5, 'beige', 'mm')
        return f
    if id == 'birth':
        stars(f, t, TOP, 200); hills(f, 214, 'wall', 8, 2); f.rect(0, 318, W, BOT, 'brown'); stable(f, u, 322); star(f, 206, 84, 9, u)
        person(f, 72, 326, 1.2, 'blue', 'dteal', 'veil', [(84, 278), (94, 284)], 1, bob); person(f, 204, 328, 1.3, 'dbone', 'brown', 'beard', [(186, 280), (212, 276)], -1, -bob); baby(f, 138, 334, 1.05, u)
        if u > .8: label(f, 34, 176, 'マリア', None, 'white')
        if u > 1.2: label(f, 184, 176, 'ヨセフ', None, 'white')
        if u > 2.2: f.text(138, 338, '寝床は、家畜のえさ入れ', 12, 'yel', 'mm', chip=True)
    elif id == 'visit':
        def pan(g, i):
            stars(g, t, TOP, 190); hills(g, 236, 'wall', 8, 2 * i); hills(g, 276, 'dteal' if i == 0 else 'dgray', 6, 1 + i)
            if i == 0:
                g.dither(72, 104, 46, 34, 'yel', .4 + .08 * math.sin(u * 3)); y = 126 + 2 * bob; [g.poly([(72 + q * 4, y - 26), (72 + q * 27, y - 36), (72 + q * 24, y - 14), (72 + q * 6, y - 14)], 'white', 'gray') for q in (-1, 1)]; person(g, 72, y, .45, 'white', 'beige', '', [(60, y - 28), (84, y - 28)]); person(g, 88, 318, 1.05, 'beige', 'brown', 'cloth', [(70, 262), (110, 268)], -1, bob); g.line([(112, 226), (112, 318)], 'brown', 3)
                sheep(g, 38, 316, 1.1); sheep(g, 60, 300, .8)
            else:
                star(g, 98, 108, 13, u); dx = 8 * (1 - seg(u, .2, 2.4))
                person(g, 38 - dx, 312, .92, 'dpink', 'dred', 'turban', [(34 - dx, 270), (50 - dx, 264)], 1, bob); person(g, 88 - dx, 320, 1., 'teal', 'dteal', 'turban', [(82 - dx, 272), (102 - dx, 268)], 1, -bob)
                for x, y in ((51 - dx, 260), (103 - dx, 264)): g.rect(x - 6, y - 8, x + 6, y, 'amb', 'dark'); g.rect(x - 7, y - 11, x + 7, y - 8, 'yel', 'dark')
            if u > .4: g.text(67, 332, ('羊飼い', '東方の学者')[i], 14, 'yel', 'mm', chip=True)
            if u > 1.6: g.text(67, 146 if i == 0 else 154, ('ルカの福音書', 'マタイの福音書')[i], 12, 'white', 'mm', chip=True)
        two(f, fonts, pan)
    elif id == 'date':
        f.rect(0, TOP, W, BOT, 'wall'); f.rect(48, 104, 222, 300, 'beige', 'dark'); f.rect(48, 104, 222, 138, 'dred', 'dark'); [f.circ(x, 104, 6, 'gray', 'dark') for x in (84, 135, 186)]
        for r in range(4):
            for c in range(6): f.rect(60 + 26 * c, 150 + 36 * r, 80 + 26 * c, 178 + 36 * r, 'white', 'dbone')
        k = int(u * 5) % 24 if u < 2.4 else None
        if k is not None: f.rect(60 + 26 * (k * 7 % 6), 150 + 36 * (k * 5 % 4), 80 + 26 * (k * 7 % 6), 178 + 36 * (k * 5 % 4), 'yel', 'dark')
        f.text(135, 122, '誕生日', 17, 'white', 'mm')
        if u > 2.4: f.text(135, 222, '？', 88 * (.8 + .2 * seg(u, 2.4, 2.7)), 'red', 'mm', 'dark')
        if u > 3.2: f.text(135, 324, '日付が選ばれた理由は諸説ある', 13, 'yel', 'mm', chip=True)
    elif id == 'youth':
        f.rect(0, TOP, W, BOT, 'cyan'); hills(f, 200, 'dbone', 12, 1); hills(f, 236, 'bone', 6, 3); [house(f, x, 242, w, h) for x, w, h in ((8, 40, 32), (54, 32, 44), (206, 50, 38))]
        f.rect(0, 318, W, BOT, 'dbone'); a = math.sin(u * 5); hx = 132 + 18 * a
        person(f, 96, 322, 1.35, 'white', 'dbone', '', [(114, 266), (hx, 262)], 1, .5 * a)
        f.rect(100, 274, 252, 284, 'brown', 'dark'); [f.rect(x, 284, x + 8, 324, 'brown', 'dark') for x in (112, 232)]; f.rect(116, 266, 244, 274, 'amb', 'dark')
        f.rect(hx - 8, 258, hx + 14, 266, 'gray', 'dark'); f.circ(hx, 256, 6, 'skin', 'dark')
        for i in range(4): z = (u * .9 + i / 4) % 1; f.rect(hx + 16 + 16 * z, 262 - 14 * math.sin(z * 3.1) + 50 * z * z, hx + 20 + 16 * z, 264 - 14 * math.sin(z * 3.1) + 50 * z * z, 'yel')
        if u > .8: label(f, 172, 100, 'ナザレの村', (228, 206), 'white', frm=(214, 118))
    elif id == 'baptism':
        f.rect(0, TOP, W, BOT, 'cyan'); f.circ(218, 98, 18, 'yel'); hills(f, 186, 'dbone', 14, 1); hills(f, 216, 'green', 6, 4)
        q = seg(u, 1.2, 2.4); H1 = (120, lerp(238, 178, q)); person(f, 82, 336, 1.35, 'amb', 'brown', 'beard', [(66, 270), H1], 1, bob); person(f, 160, 344, 1.35, 'white', 'dbone', 'jesus', [(154, 286), (166, 286)], -1, 5 * q + bob)
        if q > .9:
            for i in range(9): z = (u * 1.3 + i / 9) % 1; f.rect(130 + 22 * z + i % 3 * 3, 184 + 60 * z * z, 132 + 22 * z + i % 3 * 3, 189 + 60 * z * z, 'white')
        f.rect(0, 292, W, BOT, 'blue')
        for r in range(5): [f.line([(x + 8 * math.sin(u * 2 + r), 296 + 12 * r), (x + 16 + 8 * math.sin(u * 2 + r), 296 + 12 * r)], 'cyan', 2) for x in range(-10 + r % 2 * 20, W, 42)]
        if u > .6: label(f, 16, 150, 'ヨハネ', None, 'white')
        if u > 1: label(f, 200, 170, 'イエス', None, 'yel')
        if u > 1.4: label(f, 200, 332, 'ヨルダン川', None, 'white', 'ma')
    elif id == 'teach':
        f.rect(0, TOP, W, BOT, 'cyan'); f.circ(44, 118, 17, 'yel'); [(f.circ(x + u * 3, y, 9, 'white'), f.circ(x + 11 + u * 3, y - 4, 11, 'white'), f.circ(x + 23 + u * 3, y, 9, 'white')) for x, y in ((92, 100), (196, 116))]
        f.rect(0, 214, W, 238, 'blue'); hills(f, 212, 'dbone', 5, 2, 220); f.poly([(0, 262), (70, 236), (135, 226), (200, 236), (W, 262), (W, BOT), (0, BOT)], 'green'); q = 6 * math.sin(u * 1.8)
        person(f, 135, 280, 1.12, 'white', 'dbone', 'jesus', [(92, 210 + q), (178, 210 - q)], 0, bob)
        P = (('blue', 'dteal', 'veil'), ('dbone', 'brown', 'cloth'), ('dpink', 'dred', ''), ('teal', 'dteal', 'beard'), ('beige', 'brown', 'old'), ('blue', 'dteal', 'cloth'), ('dred', 'dark', 'veil'))
        for i, (a, b, k) in enumerate(P):
            if u > .3 + .16 * i: x = 22 + 38 * i; person(f, x, 352 - (12 if i in (2, 4) else 0) + (0 if i != 3 else 6), .72, a, b, k, (), 1 if i < 3 else -1 if i > 3 else 0, .7 * math.sin(u * 2 + i))
        if u > 2: f.text(135, 146, '隣人を愛しなさい', 16, 'yel', 'mm', chip=True)
    elif id == 'supper':
        f.rect(0, TOP, W, BOT, 'brown'); [f.rect(x, 92, x + 44, 156, 'bg', 'dark') for x in (24, 113, 202)]; stars(f, t, 94, 154); [f.rect(x, TOP, x + 45, 190, 'brown') for x in (-20, 68, 157, 247)]
        f.dither(135, 200, 130, 90, 'amb', .3 + .03 * math.sin(u * 8))
        P = (('teal', 'dteal', 'beard'), ('beige', 'brown', 'old'), ('dpink', 'dred', ''), None, ('blue', 'dteal', ''), ('dbone', 'brown', 'beard'), ('amb', 'brown', 'beard'))
        for i, p in enumerate(P):
            if p: person(f, 21 + 38 * i, 306, .92, p[0], p[1], p[2], (), 1 if i < 3 else -1, .8 * math.sin(u * 2 + i * 1.7))
        q = seg(u, 1, 2); person(f, 135, 306, 1.08, 'white', 'dbone', 'jesus', [(122, 250 - 8 * q), (148, 250 - 8 * q)], 0, 0)
        f.rect(0, 262, W, 276, 'white', 'dark'); f.rect(0, 276, W, 318, 'beige'); [f.line([(x, 278), (x, 318)], 'dbone') for x in range(12, W, 24)]; f.rect(0, 318, W, BOT, 'dark')
        g = 8 * q; f.d.ellipse([121, round(238 - g), 149, round(251 - g)], PAL['amb'], PAL['dark']); f.line([(135, 239 - g), (135, 249 - g)], 'brown')
        for x in (30, 74, 196, 240): f.d.ellipse([x - 9, 257, x + 9, 266], PAL['amb'], PAL['dark'])
        for x in (52, 100, 172, 218): f.poly([(x - 5, 252), (x + 5, 252), (x + 2, 260), (x - 2, 260)], 'gray', 'dark'); f.rect(x - 4, 260, x + 4, 263, 'gray')
        if u > 1.8: label(f, 135, 326, 'パンとぶどう酒を分け合う', None, 'yel', 'ma')
    elif id == 'cross':
        f.rect(0, TOP, W, BOT, 'dred'); f.rect(0, TOP, W, 130, 'bg'); f.dither(135, 130, 260, 60, 'dpink', .4); f.dither(135, 256, 200, 90, 'amb', .7); f.circ(135, 262, 40, 'yel')
        for i in range(4): x = (30 + 80 * i + u * 5) % 330 - 30; f.rect(x, 104 + 16 * (i % 3), x + 58, 109 + 16 * (i % 3), 'dgray')
        f.poly([(0, 318), (60, 296), (108, 264), (165, 262), (214, 292), (W, 314), (W, BOT), (0, BOT)], 'dark'); cross(f, 136, 268, 118, 'dark'); cross(f, 74, 294, 82, 'dark'); cross(f, 202, 290, 82, 'dark')
        if u > 1.6: f.text(135, 332, 'エルサレムの郊外', 13, 'white', 'mm', chip=True)
    elif id == 'tomb':
        q = seg(u, .5, 2.2); f.rect(0, TOP, W, BOT, 'dpink'); f.rect(0, TOP, W, 104, 'wall'); f.dither(230, 190, 150, 110, 'yel', .75); f.circ(244, 214 - 16 * seg(u, .3, 5), 22, 'yel')
        f.poly([(0, 104), (60, 92), (128, 102), (178, 146), (204, 214), (226, 318), (0, 318)], 'dgray', 'dark'); [f.line(p, 'gray') for p in ([(20, 130), (52, 118), (70, 124)], [(146, 150), (168, 184)], [(10, 210), (30, 200)])]
        f.rect(0, 312, W, BOT, 'green'); f.circ(98, 262, 47, 'dark', 'gray'); f.rect(50, 312, 148, 316, 'green')
        if q > 0: f.dither(98, 262, 46 * q + 1, 46 * q + 1, 'yel', 1.2 * q, only=('dark',))
        x = 98 + 66 * q; f.circ(x, 264, 46, 'dbone', 'dark'); [f.line([(x + 40 * math.cos(q * 1.4 + a), 264 + 40 * math.sin(q * 1.4 + a)), (x + 22 * math.cos(q * 1.4 + a), 264 + 22 * math.sin(q * 1.4 + a))], 'brown', 2) for a in (0, 2.1, 4.2)]
        if q > .95:
            for i in range(6): a = -2.5 + .32 * i; k = 56 + 5 * math.sin(u * 4 + i); f.line([(98 + math.cos(a) * k, 262 + math.sin(a) * k), (98 + math.cos(a) * (k + 16), 262 + math.sin(a) * (k + 16))], 'yel', 2)
        person(f, 240, 340, .9, 'blue', 'dteal', 'veil', [(228, 280), (250, 294)], -1, bob); person(f, 30, 340, .9, 'dpink', 'dred', 'veil', [(24, 292), (42, 280)], 1, -bob)
        if u > 2.4: f.text(110, 334, '空になっていた墓', 13, 'yel', 'mm', chip=True)
    elif id == 'spread':
        stars(f, t, TOP, 150); hills(f, 160, 'wall', 8, 1); hills(f, 214, 'dteal', 8, 3); hills(f, 276, 'dgray', 6, 5); C = (135, 300)
        for i, (x, y, w, h) in enumerate(((20, 178, 16, 13), (62, 172, 18, 16), (108, 180, 16, 12), (150, 172, 18, 16), (196, 180, 17, 13), (236, 174, 16, 14), (10, 236, 26, 22), (58, 242, 28, 26), (110, 236, 26, 22), (158, 242, 30, 28), (214, 236, 28, 22), (22, 322, 38, 32), (76, 332, 34, 28), (118, 320, 38, 44), (170, 332, 36, 30), (218, 322, 38, 34))):
            on = u > .4 + math.dist((x + w / 2, y), C) / 52
            if on: f.dither(x + w / 2, y - h / 2, w * 1.3, h * 1.5, 'amb', .5)
            house(f, x, y, w, h, on, 'dbone' if on else 'dark')
        cross(f, 137, 274, 26, 'yel')
    if 'tag' in sc and u > .2:
        a, c = (('聖書の話', 'yel'), ('歴史の見方', 'cyan'))[sc['tag'] == 'hist']; f.text(10, 65, a, 12.5, c, chip=True)
    bands(f, sc, u)
    return f

def synth(tl, path):
    """打楽器なしの三拍子。十字架の場面だけ短調にし、復活で明るく戻す"""
    s = Synth(tl['duration'], 25); at = {c['id']: c['start'] for c in tl['scenes']}; bar = 1.8; b3 = bar / 3
    ma = [(48, (60, 64, 67)), (45, (60, 64, 69)), (41, (60, 65, 69)), (43, (59, 62, 67))]; mi = [(45, (57, 60, 64)), (41, (57, 60, 65)), (38, (57, 62, 65)), (40, (56, 59, 64))]
    A = [[76, 0, 79, 84, 0, 79], [81, 0, 79, 76, 0, 72], [77, 0, 81, 84, 0, 81], [79, 0, 77, 74, 0, 71]]; B = [[72, 0, 0, 76, 0, 0], [77, 0, 0, 72, 0, 0], [74, 0, 0, 69, 0, 0], [71, 0, 0, 68, 0, 0]]
    for b in range(int(tl['duration'] / bar) + 1):
        t0 = b * bar; dark = at['supper'] + 3 <= t0 < at['tomb'] + .3; root, ch = (mi if dark else ma)[b % 4]; me = (B if dark else A)[b % 4]
        if t0 > tl['duration'] - 2.2: break
        s.add(t0, s.tone(root, 1.7, kind='tri', dec=1.1), .3); s.add(t0, s.tone(root + 7, 1.7, kind='tri', dec=1.4), .12)
        for i in range(6):
            t = t0 + i * b3 / 2; s.add(t, s.tone((ch + ch[1:2])[(0, 1, 2, 1, 2, 1)[i]], .5, .5, dec=5), .05)
            if me[i] and t0 >= 1.8: s.add(t, s.tone(me[i], .9, kind='tri', dec=2.6), .16); s.add(t + .012, s.tone(me[i], .7, .125, dec=5), .025)
    for c in tl['scenes'][1:]: [s.add(c['start'] + .09 * k, s.tone(m, .5, kind='tri', dec=6), .1) for k, m in enumerate((72, 76, 79))]
    for k, m in enumerate((84, 88, 91, 96)): s.add(.15 + .1 * k, s.tone(m, .9, kind='tri', dec=4), .12)       # 星
    s.add(at['date'] + 2.4, s.tone(67, .5, .5, dec=5, end=74), .08)
    for i in range(7): s.add(at['youth'] + .5 + .628 * 2 * i / 1.4, s.noise(.16, 16, 3), .05)                      # かんな
    s.add(at['baptism'] + 2.3, s.noise(1.6, 1.5, 4), .05)
    s.add(at['cross'] + .1, s.tone(36, 2.4, kind='tri', dec=1.2), .35)
    s.add(at['tomb'] + .5, s.noise(1.7, .8, 40), .1); [s.add(at['tomb'] + 2.2 + .08 * k, s.tone(m, 1.2, kind='tri', dec=3), .12) for k, m in enumerate((72, 76, 79, 84, 88))]
    for i, m in enumerate((60, 67, 72, 76, 79, 84)): s.add(tl['duration'] - 2.2 + .07 * i, s.tone(m, 2., kind='tri', dec=1.6), .13)
    s.save(path)

if __name__ == '__main__': run(HERE, 'timeline_jesus.json', 'jesus_life', draw, synth)
