#!/usr/bin/env python3
"""ドット絵科学解説ショート「ベンチプレスで肩を痛める瞬間」生成スクリプト

使い方:  python3 make_video_bench.py --font NotoSansJP_700Bold.ttf [--out DIR] [--stills]
フォント: npm @expo-google-fonts/noto-sans-jp（SIL OFL）の 700Bold

絵  : 270x480 に固定パレット・アンチエイリアスなしで描き、整数倍で 1080x1920 へ拡大
文字: 2倍細かい 540x960 の格子に 1bit で描く（画数の多い漢字がつぶれないように）
音  : C-G-Am-F のチップチューンと効果音をその場で合成
検査: 全フレームの文字について、はみ出し・文字どうしの重なり・数字の混入を自動検査
"""
import argparse, json, math, os, re, subprocess, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 270, 480
TOP, BOT = 56, 352            # 舞台の上下の黄色線
PAL = dict(
    bg=(38, 50, 100), wall=(54, 70, 128), dark=(26, 22, 43), yel=(255, 200, 64), amb=(214, 152, 28),
    white=(244, 246, 236), beige=(226, 212, 188), pink=(234, 112, 122), dpink=(186, 78, 94),
    red=(226, 48, 48), dred=(140, 34, 52), skin=(242, 200, 146), dskin=(204, 146, 100),
    teal=(40, 140, 156), dteal=(24, 92, 112), cyan=(140, 210, 238), blue=(66, 122, 182),
    gray=(140, 144, 166), dgray=(78, 82, 108), brown=(74, 46, 34), green=(98, 194, 84),
    bone=(244, 234, 206), dbone=(196, 176, 138), tendon=(248, 184, 178))
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]])
BAY = np.tile(BAYER, (H // 4 + 1, W // 4 + 1))[:H, :W]

lerp = lambda a, b, t: a + (b - a) * t
clamp = lambda x, a=0., b=1.: max(a, min(b, x))
def ease(x): x = clamp(x); return x * x * (3 - 2 * x)
def seg(t, a, b): return ease((t - a) / (b - a))


class Frame:
    def __init__(s, bg, fonts):
        s.im = Image.new('RGB', (W, H), PAL[bg]); s.d = ImageDraw.Draw(s.im)
        s.texts, s.fonts = [], fonts
    def rect(s, x0, y0, x1, y1, c, o=None):
        s.d.rectangle([round(x0), round(y0), round(x1), round(y1)], PAL[c], PAL[o] if o else None)
    def circ(s, x, y, r, c, o=None):
        x, y, r = round(x), round(y), round(r)
        s.d.ellipse([x - r, y - r, x + r, y + r], PAL[c] if c else None, PAL[o] if o else None)
    def poly(s, pts, c, o=None):
        pts = [(round(x), round(y)) for x, y in pts]
        s.d.polygon(pts, PAL[c])
        if o: s.d.line(pts + [pts[0]], PAL[o], 1)
    def line(s, pts, c, w=1):
        """丸い端をもつ太線（1pxは素のブレゼンハム線）"""
        pts = [(round(x), round(y)) for x, y in pts]
        s.d.line(pts, PAL[c], round(w))
        if w > 3:
            for x, y in pts: s.circ(x, y, (w - 1) / 2, c)
    def limb(s, pts, c, w, o='dark'):
        s.line(pts, o, w + 2); s.line(pts, c, w)
    def dither(s, cx, cy, rx, ry, c, level, only=None):
        """楕円の範囲へ網点を重ねる（中心ほど濃い。半透明は使わない）"""
        yy, xx = np.mgrid[0:H, 0:W]
        k = 1 - np.sqrt(((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2)
        m = (k > 0) & (BAY < 16 * level * np.minimum(1, k * 1.8))
        a = np.array(s.im)
        if only: m &= np.any([np.all(a == PAL[q], -1) for q in only], 0)   # 指定した組織だけを染める
        a[m] = PAL[c]
        s.im = Image.fromarray(a); s.d = ImageDraw.Draw(s.im)
    def text(s, x, y, t, size, c, anchor='la', outline=None, chip=False):
        """座標・サイズは270基準。実際の描画は540の格子"""
        s.texts.append((x, y, t, size, c, anchor, outline, chip))
    def render(s, check):
        s.im = s.im.resize((W * 2, H * 2), Image.NEAREST)
        d = ImageDraw.Draw(s.im); d.fontmode = '1'; boxes = []
        for x, y, t, size, c, anc, ol, chip in s.texts:
            f = s.fonts(round(size * 2)); xy = (round(x * 2), round(y * 2)); sw = 4 if ol else 0
            b = d.textbbox(xy, t, font=f, anchor=anc, stroke_width=sw)
            if chip: d.rectangle([b[0] - 6, b[1] - 5, b[2] + 6, b[3] + 5], PAL['dark'])
            if ol: d.text(xy, t, PAL[ol], f, anc, stroke_width=sw, stroke_fill=PAL[ol])
            d.text(xy, t, PAL[c], f, anc)
            if b[0] < 14 or b[2] > W * 2 - 14 or b[1] < 14 or b[3] > H * 2 - 14: check(f'はみ出し: {t} {b}')
            if re.search(r'[0-9０-９°％%]', t): check(f'数字の混入: {t}')
            for t2, b2 in boxes:
                if b[0] < b2[2] and b2[0] < b[2] and b[1] < b2[3] and b2[1] < b[3]: check(f'文字の重なり: {t} × {t2}')
            boxes.append((t, b))
        return s.im.resize((W * 4, H * 4), Image.NEAREST)


# ---------------------------------------------------------------- 部品
def stars(f, t, y0=0, y1=H):
    rng = np.random.RandomState(7)
    for i in range(46):
        x, y, k = rng.randint(4, W - 4), rng.randint(6, H - 6), rng.randint(0, 9)
        if y0 < y < y1 and (int(t * 3) + k) % 9: f.rect(x, y, x + (k > 6), y + (k > 6), 'yel' if k > 6 else 'white')

def spark(f, x, y, c='yel', r=3):
    f.line([(x - r, y), (x + r, y)], c); f.line([(x, y - r), (x, y + r)], c)

def rays(f, cx, cy, k, c='white'):
    rng = np.random.RandomState(int(k * 6))
    for i in range(22):
        a = i / 22 * math.tau + rng.rand() * .2; r0 = 44 + rng.rand() * 20 + k * 40
        p = lambda r: (cx + math.cos(a) * r, clamp(cy + math.sin(a) * r, TOP + 3, BOT - 3))
        f.line([p(r0), p(r0 + 46)], c, 1 + (i % 3 == 0))

def burst(f, x, y, r, c='red', c2='yel'):
    """ギザギザの痛みマーク"""
    p = lambda R: [(x + math.cos(i / 16 * math.tau) * (R if i % 2 else R * .5),
                    y + math.sin(i / 16 * math.tau) * (R if i % 2 else R * .5)) for i in range(16)]
    f.poly(p(r), c, 'dark'); f.poly(p(r * .55), c2)

def ik(a, b, l1, l2, side):
    dx, dy = b[0] - a[0], b[1] - a[1]; d = clamp(math.hypot(dx, dy), 1, l1 + l2 - .1)
    k = (l1 * l1 - l2 * l2 + d * d) / (2 * d); h = math.sqrt(max(0, l1 * l1 - k * k)) * side
    return a[0] + dx / d * k - dy / d * h, a[1] + dy / d * k + dx / d * h

def side_bench(f, p, pain=0, oy=0, shake=0):
    """横から見たベンチプレス。p=0 腕を伸ばす / 1 胸まで下ろす"""
    Y = lambda y: y + oy
    f.rect(0, Y(304), W - 1, BOT - 3 if oy == 0 else Y(312), 'dgray')
    f.line([(0, Y(304)), (W, Y(304))], 'gray')
    f.rect(35, Y(136), 41, Y(303), 'dgray', 'dark'); f.rect(35, Y(150), 54, Y(155), 'dgray', 'dark')  # ラック
    f.rect(26, Y(298), 64, Y(303), 'dgray', 'dark')
    for x in (74, 166): f.rect(x, Y(250), x + 7, Y(303), 'gray', 'dark')
    f.rect(44, Y(238), 188, Y(250), 'dred', 'dark'); f.line([(46, Y(240)), (186, Y(240))], 'red')
    # 脚
    f.limb([(176, Y(222)), (222, Y(206)), (224, Y(290))], 'skin', 17)
    f.limb([(172, Y(222)), (208, Y(210))], 'dgray', 21)
    f.poly([(214, Y(290)), (234, Y(290)), (246, Y(297)), (246, Y(303)), (214, Y(303))], 'white', 'dark')
    # 胴と頭
    f.poly([(84, Y(212)), (98, Y(201)), (122, Y(198)), (150, Y(205)), (178, Y(212)), (182, Y(236)), (84, Y(236))], 'teal', 'dark')
    f.poly([(88, Y(229)), (180, Y(229)), (180, Y(235)), (88, Y(235))], 'dteal')
    f.limb([(74, Y(222)), (86, Y(222))], 'dskin', 11)
    f.circ(62, Y(219), 17, 'skin', 'dark')
    f.d.chord([45, Y(202), 79, Y(236)], 95, 235, PAL['brown'], PAL['dark'])
    f.poly([(66, Y(203)), (70, Y(198)), (73, Y(204))], 'skin', 'dark')
    if pain: f.line([(58, Y(209)), (62, Y(212)), (58, Y(215))], 'dark'); f.rect(74, Y(211), 77, Y(217), 'dred')
    else: f.rect(60, Y(209), 62, Y(212), 'dark'); f.line([(75, Y(212)), (75, Y(216))], 'dred')
    # 腕とバー
    S = (98, Y(214)); hx, hy = lerp(104, 128, p) + shake, Y(lerp(141, 192, p)) + shake
    E = ik(S, (hx, hy), 39, 37, 1)
    f.limb([S, E, (hx, hy)], 'skin', 13); f.limb([S, (lerp(S[0], E[0], .35), lerp(S[1], E[1], .35))], 'teal', 16, 'dteal')
    if pain: f.circ(*S, 9, 'red', 'dark'); f.dither(*S, 22, 22, 'red', .8)
    f.circ(hx, hy, 24, 'dark'); f.circ(hx, hy, 23, 'dgray'); f.circ(hx, hy, 17, 'gray'); f.circ(hx, hy, 15, 'dgray')
    f.d.arc([round(hx) - 20, round(hy) - 20, round(hx) + 20, round(hy) + 20], 200, 260, PAL['white'])
    f.circ(hx, hy, 6, 'gray', 'dark'); f.circ(hx, hy, 2, 'white')
    return S

def top_form(f, cx, cy, tuck, p, s=1., bad=None, shoulder=None):
    """真上から見たフォーム。tuck=0 ひじ真横（T字） / 1 ハの字"""
    X, Y = lambda x: cx + x * s, lambda y: cy + y * s
    f.rect(X(-13), Y(-40), X(13), Y(66), 'dred', 'dark')
    for k in (-1, 1): f.limb([(X(9 * k), Y(52)), (X(17 * k), Y(68))], 'dgray', 13 * s)
    f.poly([(X(-22), Y(-13)), (X(22), Y(-13)), (X(25), Y(-6)), (X(17), Y(50)), (X(-17), Y(50)), (X(-25), Y(-6))], 'teal', 'dark')
    f.line([(X(0), Y(-2)), (X(0), Y(26))], 'dteal'); f.line([(X(-13), Y(20)), (X(13), Y(20))], 'dteal')
    f.rect(X(-5), Y(-20), X(5), Y(-11), 'dskin')
    f.circ(X(0), Y(-30), 13 * s, 'skin', 'dark')
    f.d.chord([round(X(-13)), round(Y(-43)), round(X(13)), round(Y(-17))], 180, 360, PAL['brown'], PAL['dark'])
    for k in (-1, 1): f.rect(X(5 * k) - 1, Y(-28), X(5 * k), Y(-26), 'dark')
    f.line([(X(-3), Y(-21)), (X(3), Y(-21))], 'dred')
    a = math.radians(lerp(2, 50, tuck)); L = lerp(20, 42, p); by = Y(-6 + math.sin(a) * L)
    for k in (-1, 1):
        S = (X(24 * k), Y(-6)); E = (X(k * (24 + math.cos(a) * L)), by)
        f.limb([S, E], 'skin', 13 * s); f.limb([S, (lerp(S[0], E[0], .3), lerp(S[1], E[1], .3))], 'teal', 15 * s)
        if shoulder: f.circ(*S, 6 * s, shoulder, 'dark')
    f.rect(X(-98), by - 1, X(98), by + 2, 'gray', 'dark')
    for k in (-1, 1):
        f.circ(X(k * (24 + math.cos(a) * L)), by, 6 * s, 'skin', 'dark')
        a0, a1 = sorted((X(80 * k), X(87 * k))); f.rect(a0, by - 22 * s, a1, by + 23 * s, 'dgray', 'dark')
        a0, a1 = sorted((X(88 * k), X(92 * k))); f.rect(a0, by - 15 * s, a1, by + 16 * s, 'gray', 'dark')

def shoulder(f, ox, oy, s=1.2, up=0., ang=122, swell=0., inflame=0., wear=0., hl=None, blink=False, clip=None):
    """肩の断面（正面・模式図）。up=骨頭が屋根側へ寄る量, ang=腕の向き"""
    P = lambda x, y: (ox + x * s, oy + y * s)
    ux, uy = 0, -up                                   # 骨頭のズレ
    a = math.radians(ang); dx, dy = math.cos(a), math.sin(a)
    far = P(ux + dx * 190, uy + dy * 190); c0 = P(ux - 6, uy - 4)
    body = [P(-8, -76), P(40, -84), P(78, -104), P(170, -112), P(170, 180), P(34, 180), P(22, 58)]
    # 皮膚 → 筋肉
    for g, col in ((2, 'dark'), (0, 'dskin')):
        f.circ(*c0, 68 * s + g, col); f.line([c0, far], col, 100 * s + 2 * g)
        f.poly([(x + (g if x > ox else -g), y - g) for x, y in body], col)
    f.circ(*c0, 60 * s, 'dpink'); f.line([c0, far], 'dpink', 86 * s)
    f.poly([P(-6, -69), P(44, -77), P(82, -96), P(170, -102), P(170, 180), P(42, 180), P(30, 52)], 'dpink')
    px, py = -dy, dx                                   # 筋の流れ
    for k in (-34, -26, 26, 34):
        b0 = (ux + dx * 34 + px * k, uy + dy * 34 + py * k)
        f.line([P(*b0), P(b0[0] + dx * 150, b0[1] + dy * 150)], 'pink')
    for k in range(4): f.line([P(112, -40 + 22 * k), P(170, -58 + 22 * k)], 'pink')
    f.circ(*P(4, -10), 47 * s, 'dred')                 # 関節まわりのすき間
    # 肩甲骨（受け皿と体）
    f.poly([P(34, -30), P(60, -22), P(98, -26), P(108, 0), P(98, 180), P(66, 180), P(60, 30), P(36, 32)], 'bone', 'dark')
    f.poly([P(90, -20), P(104, 0), P(95, 178), P(84, 178)], 'dbone')
    f.circ(*P(0, 0), 40 * s, 'dred')
    # 腱板の筋肉の部分
    f.d.ellipse([*map(round, P(44, -60)), *map(round, P(116, -30))], PAL['pink'], PAL['dark'])
    for k in (-3, 3): f.line([P(56, -45 + k), P(106, -45 + k)], 'dpink')
    # 滑液包
    R = 34; arc = lambda r, a0, a1, n=14: [(ux + math.cos(math.radians(lerp(a0, a1, i / n))) * r,
                                           uy + math.sin(math.radians(lerp(a0, a1, i / n))) * r) for i in range(n + 1)]
    th = 5 + swell * 6 - min(up, 9) * .22
    roof = -50
    bp = [(x, max(y, roof + th / 2) if x > -32 else y) for x, y in arc(R + 13, -62, -152)]
    bc = 'white' if hl == 'bursa' and blink else ('red' if inflame > .5 and blink else 'cyan')
    f.line([P(*q) for q in bp], 'dark', th * s + 3); f.line([P(*q) for q in bp], bc, th * s)
    # 上腕骨
    f.line([P(ux, uy), far], 'dark', 25 * s + 2); f.line([P(ux, uy), far], 'bone', 25 * s)
    e = (ux + px * -8, uy + py * -8); f.line([P(*e), P(e[0] + dx * 190, e[1] + dy * 190)], 'dbone', 5 * s)
    f.circ(*P(ux - 25, uy - 14), 14 * s + 1, 'dark'); f.circ(*P(ux, uy), R * s + 1, 'dark')
    f.circ(*P(ux - 25, uy - 14), 14 * s, 'bone'); f.circ(*P(ux, uy), R * s, 'dbone')
    f.circ(*P(ux - 3, uy - 3), (R - 4) * s, 'bone')
    f.line([P(ux, uy), P(ux + dx * 60, uy + dy * 60)], 'bone', 17 * s)
    f.d.arc([*map(round, P(ux - 24, uy - 24)), *map(round, P(ux + 24, uy + 24))], 200, 265, PAL['white'], 2)
    # 腱（骨頭の上を通って外側につく）
    tp = arc(R + 5, -68, -152); tp = [(60, -45), (38, -42 - up * .5)] + tp
    tc = 'white' if hl == 'tendon' and blink else 'tendon'
    f.line([P(*q) for q in tp], 'dark', 9 * s + 2); f.line([P(*q) for q in tp], tc, 9 * s)
    f.line([P(*q) for q in arc(R + 6, -68, -148)], 'pink')
    if wear:                                           # ほつれ
        for i, q in enumerate((-78, -92, -104, -116, -128)):
            if wear * 5 < i: break
            w0, w1 = arc(R + 1, q, q, 1)[0], arc(R + 9, q - 5, q - 5, 1)[0]
            f.line([P(*w0), P(*w1)], 'dred', 2 + (wear > .6))
            if i % 2: f.line([P(*w1), P(w1[0] - 5, w1[1] - 2)], 'tendon')
    # 骨の屋根
    acr = [(-31, -63), (-36, -57), (-30, -50), (22, -50), (50, -56), (84, -70), (128, -78), (128, -90), (80, -84), (44, -72), (0, -67)]
    f.poly([P(*q) for q in acr], 'white' if hl == 'roof' and blink else 'bone', 'dark')
    f.line([P(-28, -52), P(22, -52), P(50, -58), P(84, -72)], 'dbone', 2)
    if inflame: f.dither(*P(-8, -42), 48 * s, 30 * s, 'red', inflame * (.9 if blink else .6),
                           ('cyan', 'tendon', 'pink', 'dpink', 'dred'))
    if clip:                                           # 舞台の上段との仕切り
        f.rect(0, TOP, W, clip, 'bg'); f.rect(0, clip - 1, W, clip, 'yel')
    return P

def label(f, x, y, t, tip=None, c='yel', anchor='la', frm=None, size=12.5):
    if tip:
        f.line([frm, tip], 'dark', 3); f.line([frm, tip], c); f.circ(*tip, 2, c, 'dark')
    f.text(x, y, t, size, c, anchor, chip=True)

def bands(f, sc, u):
    f.rect(0, 0, W, TOP - 1, 'dark'); f.rect(0, BOT, W, H, 'dark')
    f.rect(0, TOP - 1, W, TOP + 1, 'yel'); f.rect(0, BOT - 1, W, BOT + 1, 'yel')
    for i, l in enumerate(sc['top']):
        if u > .1 + .25 * i: f.text(14, 11 + 22 * i, l, 14, 'beige')
    k = 3 if u < .08 else 0
    f.text(14, 366 + k, sc['term'], 20, 'yel')
    if u > .3: f.text(14, 398, sc['desc'], 13.5, 'white')

def rep(u, per, down=.45):
    """1往復 0→1→0。下ろしは速め、上げはゆっくり"""
    k = (u / per) % 1
    return ease(k / down) if k < down else 1 - ease((k - down - .12) / (1 - down - .12))


# ---------------------------------------------------------------- 場面
HIT = 5.0          # 冒頭で痛みが走る時刻（場面内）
def draw(sc, t, u, fonts):
    D = sc['end'] - sc['start']; id = sc['id']; bl = int(u * 6) % 2 == 0
    if id == 'card':
        f = Frame('dark', fonts)
        for y in (168, 292):
            for i, x in enumerate((83, 135, 187)): f.circ(x, y, 4, 'yel' if int(u * 5) % 3 == i else 'amb')
        if u > .06: f.text(W / 2, 230, sc['text'], 24, 'white', 'mm')
        return f
    f = Frame('bg', fonts)
    if id == 'title':
        stars(f, t, 0, 74); side_bench(f, rep(u, 1.6), oy=112)
        f.rect(0, 424, W, H, 'dgray')
        f.text(W / 2, 92 - 8 * (1 - seg(u, 0, .25)), sc['lines'][0], 27, 'white', 'mm', 'dark')
        f.text(W / 2, 130 - 8 * (1 - seg(u, .1, .35)), sc['lines'][1], 31, 'yel', 'mm', 'dark')
        if u > .5: f.text(W / 2, 166, sc['sub'], 14.5, 'beige', 'mm')
        return f
    if id == 'end':
        stars(f, t, 0, 56); stars(f, t, 232, H)
        for i, l in enumerate(sc['lines']):
            if u > .15 + .3 * i: f.text(W / 2, 74 + 35 * i, l, 26, 'white', 'mm', 'dark')
        if u > 1.05: f.text(W / 2, 184, sc['accent'], 32, 'yel', 'mm', 'dark')
        if u > 1.5: f.text(W / 2, 218, sc['sub'], 14, 'beige', 'mm')
        top_form(f, W / 2, 298, 1, .5 - .5 * math.cos(u / 2.4 * math.tau), 1.1, shoulder='green')
        spark(f, 46, 250, 'yel' if bl else 'white'); spark(f, 226, 256, 'white' if bl else 'yel')
        return f
    if id == 'hook':
        f.rect(0, TOP, W, BOT, 'wall')
        for x in range(18, W, 58): f.rect(x, 78, x + 42, 118, 'bg', 'dgray')
        hit = u > 4.55
        p = rep(u, 2.1, .5) if u < 4.2 else seg(u, 4.2, 4.55) if u < 5.3 else 1 - .12 * seg(u, 5.3, 6)
        sh = (1 if int(u * 24) % 2 else -1) * (1 if 4.55 < u < 5.4 else 0)
        S = side_bench(f, p, pain=hit, shake=sh)
        if hit:
            k = u - 4.55
            if k < .5: rays(f, *S, k)
            burst(f, S[0] - 4, S[1] - 2, 12 + (3 if bl else 0))
            f.text(192, 146 - 6 * (1 - seg(k, 0, .12)), 'ズキッ！', 30, 'yel', 'mm', 'dark')
    elif id == 'anatomy':
        P = shoulder(f, 116, 196, 1.35, ang=118 + 3 * math.sin(u * 2.2), hl='tendon', blink=bl and .8 < u < 2.6)
        if u > .5: label(f, 14, 86, '骨の屋根（肩峰・けんぽう）', P(-14, -58), frm=(66, 103))
        if u > 1.0: label(f, 18, 322, '腕の骨', P(-6, 14), frm=(48, 319))
        if u > 1.6: label(f, 160, 322, '腱板（けんばん）', P(22, -34), 'white', frm=(206, 319))
    elif id == 'bursa':
        g = math.sin(u * 2.6)
        P = shoulder(f, 116, 226, 1.75, up=1 + g * .8, ang=116 + 9 * g, hl='bursa', blink=bl and .4 < u < 2.2)
        if u > .5: label(f, 14, 71, '滑液包（かつえきほう）', P(-16, -47), 'cyan', frm=(58, 88))
        if u > 1.3: label(f, 194, 71, '骨の屋根', P(44, -62), 'yel', frm=(218, 88))
        if u > 1.3:
            for i in range(3): spark(f, 60 + 26 * i, 131 + (i % 2) * 5 + 2 * g, 'white' if (i + int(u * 6)) % 3 else 'cyan', 2)
    elif id == 'pinch':
        p = rep(u, 2.4, .5)
        P = shoulder(f, 112, 292, 1.25, up=1 + 8 * p, ang=122 + 22 * p, inflame=.35 * p, blink=bl, clip=186)
        top_form(f, 135, 110, 0, p, .92, shoulder='red' if p > .6 else None)
        label(f, 12, 67, '真横に張る'); label(f, 258, 172, '上から見た図', None, 'white', 'rm', size=11.5)
        if p > .85:
            q = P(-8, -48); burst(f, *q, 9); f.text(222, 214, 'ギュッ', 21, 'yel', 'mm', 'dark')
        label(f, 200, 334, '断面', None, 'white', 'lm', size=11.5)
    elif id == 'wear':
        w = clamp(u / 5.6); p = rep(u, lerp(1.6, 1.0, w), .5)
        P = shoulder(f, 116, 214, 1.55, up=1 + 6.5 * p, ang=122 + 12 * p, swell=w, inflame=.25 + .65 * w, wear=w, blink=bl)
        if u > .8: label(f, 14, 69, '袋が腫（は）れる', P(-20, -46), 'cyan', frm=(48, 86))
        if u > 2.6: label(f, 150, 322, '腱がほつれる', P(-2, -39 - 6.5 * p), 'white', frm=(188, 319))
    elif id == 'pain':
        k = u - .5; sh = 0 if k < 0 or k > .8 else (2 if int(u * 24) % 2 else -2)
        p = seg(u, 0, .5) if k < .9 else 1 - .3 * seg(k, .9, 1.6)
        P = shoulder(f, 116 + sh, 222, 1.55, up=1 + 6.5 * p, ang=122 + 14 * p, swell=1, inflame=.9, wear=1, blink=bl)
        if k > 0:
            q = P(-8, -45)
            if k < .6: rays(f, *q, k)
            burst(f, *q, 20 + (4 if bl else 0))
            f.text(190, 290 - 8 * (1 - seg(k, 0, .12)), 'ズキッ！', 34, 'yel', 'mm', 'dark')
    elif id == 'causes':
        stars(f, t, TOP + 4, BOT - 4)
        pos = [(66, 104), (204, 104), (66, 268), (204, 268)]; c = (135, 196)
        n = sum(u > .4 + .9 * i for i in range(4))
        for i in range(n):
            x, y = pos[i]; f.line([(x, y + (18 if i < 2 else -18)), c], 'yel')
            k = (u * .8 + i * .25) % 1; f.circ(lerp(x, c[0], k), lerp(y + (18 if i < 2 else -18), c[1], k), 2, 'red')
        r = 15 + n * 2.5 + (1.5 if bl else 0); burst(f, *c, r + 8, 'red' if n > 2 else 'amb')
        f.text(c[0], c[1], '痛み', 15, 'white', 'mm', 'dark')
        for i, nm in enumerate(('重さ・回数', 'フォーム', '肩甲骨の動き', '体の個人差')[:n]):
            x, y = pos[i]; f.rect(x - 46, y - 32, x + 46, y + 22, 'dark', 'yel')
            if i == 0:
                f.rect(x - 34, y - 7, x + 34, y - 4, 'gray')
                for k in (-1, 1): f.circ(x + 27 * k, y - 6, 14, 'dgray', 'gray'); f.circ(x + 27 * k, y - 6, 4, 'gray')
            elif i == 1: # 棒人形の上面
                f.rect(x - 30, y - 6, x + 30, y - 4, 'gray'); f.circ(x, y - 19, 6, 'skin'); f.rect(x - 7, y - 11, x + 7, y + 15, 'teal')
                f.line([(x - 8, y - 8), (x - 24, y - 5)], 'skin', 5); f.line([(x + 8, y - 8), (x + 24, y - 5)], 'skin', 5)
            elif i == 2: # 肩甲骨の対
                m = 2 * math.sin(u * 4)
                for k in (-1, 1):
                    f.poly([(x + k * (7 + m), y - 20), (x + k * (27 + m), y - 24), (x + k * (31 + m), y - 15), (x + k * (13 + m), y + 14)], 'bone', 'dbone')
                    f.line([(x + k * (9 + m), y - 13), (x + k * (30 + m), y - 20)], 'dbone', 2)
                for k in range(5): f.rect(x - 2, y - 22 + 8 * k, x + 2, y - 18 + 8 * k, 'gray')
            else:
                for k, (h, cc) in enumerate(((26, 'teal'), (34, 'pink'), (21, 'cyan'))):
                    xx = x - 26 + 26 * k; f.circ(xx, y + 15 - h, 6, 'skin'); f.rect(xx - 7, y + 22 - h, xx + 7, y + 17, cc)
            f.text(x, y + 36, nm, 13, 'white', 'mm', chip=True)
            if i == 2: f.text(x, y + 55, '（けんこうこつ）', 11.5, 'beige', 'mm', chip=True)
    elif id == 'fix':
        k = seg(u, 1.4, 2.6); p = rep(u, 2.4, .5)
        P = shoulder(f, 112, 292, 1.25, up=1 + 7 * p * (1 - k), ang=lerp(122 + 20 * p, 112 + 6 * p, k),
                     inflame=.35 * (1 - k), swell=.4 * (1 - k), blink=bl and k < .5, clip=186)
        top_form(f, 135, 118, k, p, .84, shoulder='green' if k > .5 else 'red')
        if k < .5: label(f, 12, 67, '負担が増えやすい', size=11.5); label(f, 258, 67, '真横', None, 'yel', 'ra')
        else: label(f, 12, 67, '負担をおさえやすい', None, 'cyan', size=11.5); label(f, 258, 67, 'ハの字', None, 'cyan', 'ra')
        label(f, 258, 172, '上から見た図', None, 'white', 'rm', size=11.5)
        if u > 3.0:
            label(f, 178, 216, 'すき間にゆとり', None, 'cyan', 'lm', size=11.5); q = P(-14, -46); spark(f, q[0], q[1], 'white' if bl else 'yel', 4)
        label(f, 200, 334, '断面', None, 'white', 'lm', size=11.5)
    bands(f, sc, u)
    return f


# ---------------------------------------------------------------- 音
def synth(tl, path):
    sr = 44100; n = int(sr * tl['duration']); mix = np.zeros(n + sr); rng = np.random.RandomState(3)
    hz = lambda m: 440 * 2 ** ((m - 69) / 12)
    def add(t, s, v):
        i = int(t * sr)
        if 0 <= i < n: mix[i:i + len(s)] += (s * v)[:len(mix) - i]
    def tone(m, d, duty=.25, kind='sq', dec=4., end=None):
        x = np.arange(int(d * sr)) / sr; fr = hz(m) if end is None else hz(m) * (hz(end) / hz(m)) ** (x / d)
        ph = np.cumsum(np.broadcast_to(fr, x.shape)) / sr % 1
        w = np.where(ph < duty, 1., -1.) + (1 - 2 * duty) if kind == 'sq' else 4 * np.abs(ph - .5) - 1
        return w * np.exp(-dec * x) * np.minimum(1, x / .003) * np.minimum(1, (d - x) / .008)
    def noise(d, dec, hold=1):
        k = int(d * sr); s = np.repeat(rng.uniform(-1, 1, k // hold + 1), hold)[:k]
        return s * np.exp(-dec * np.arange(k) / sr)
    # 拍 0.4秒。C-G-Am-F、負担の場面だけ Am-F-Am-E で暗くする
    bright = [(48, (60, 64, 67)), (43, (59, 62, 67)), (45, (60, 64, 69)), (41, (57, 60, 65))]
    dim = [(45, (57, 60, 64)), (41, (57, 60, 65)), (45, (57, 60, 64)), (40, (56, 59, 64))]
    mel = [[79, 0, 76, 79, 0, 84, 83, 79], [74, 0, 79, 0, 83, 79, 74, 0], [76, 0, 81, 0, 84, 81, 76, 72], [77, 0, 81, 77, 0, 72, 74, 76]]
    mel2 = [[69, 0, 0, 72, 0, 0, 71, 0], [69, 0, 0, 65, 0, 0, 0, 0], [69, 0, 0, 76, 0, 0, 74, 0], [71, 0, 0, 68, 0, 0, 0, 0]]
    S = {}; [S.setdefault(s['id'], s['start']) for s in tl['scenes']]
    hit1, hit2 = S['hook'] + 4.55, S['pain'] + .5
    for b in range(int(tl['duration'] / 1.6) + 1):
        t0 = b * 1.6; dark = S['pinch'] <= t0 < S['causes'] - 1
        root, ch = (dim if dark else bright)[b % 4]
        for i in range(8):
            t = t0 + i * .2
            if any(h - .05 <= t < h + .8 for h in (hit1, hit2)) or t > 58.4: continue
            if i % 2 == 0: add(t, tone(root - (0 if i % 4 else 0), .34, kind='tri', dec=3), .30)
            else: add(t, tone(root + 12, .14, kind='tri', dec=8), .17)
            for j in range(2): add(t + j * .1, tone(ch[(i * 2 + j) % 3], .09, .125, dec=16), .055)
            m = (mel2 if dark else mel)[b % 4][i]
            if m and t0 >= 1.6: add(t, tone(m, .26, .25, dec=6), .085)
            add(t, noise(.04, 90), .05 if i % 2 else .03)
            if i % 4 == 0: add(t, tone(45, .13, kind='tri', dec=16, end=26), .42)
            if i % 4 == 2: add(t, noise(.12, 32, 3), .11)
    for s in tl['scenes']:
        t0 = s['start']
        if s['id'] == 'card': add(t0, tone(60, .28, .5, dec=5, end=79), .12); add(t0 + .28, tone(84, .3, .125, dec=8), .10)
        elif t0 > 0: [add(t0 + .07 * k, tone(m, .12, .25, dec=14), .09) for k, m in enumerate((72, 76, 79))]
    for t in (hit1, hit2):                              # 痛み
        add(t, noise(.6, 7, 5), 1.0); add(t, tone(88, .45, .5, dec=5, end=40), .55); add(t, tone(40, .7, kind='tri', dec=5, end=22), 1.3)
    for k in range(2): add(S['hook'] + 1.0 + 2.1 * k, tone(50, .12, kind='tri', dec=18, end=36), .3)
    for k in range(2): add(S['pinch'] + 1.2 + 2.4 * k, tone(64, .25, .5, dec=7, end=52), .15)
    for k in range(5): add(S['wear'] + .8 + 1.1 * k, noise(.12, 26, 6), .10 + .02 * k)
    for k in range(4): add(S['causes'] + .4 + .9 * k, tone(67 + 2 * k, .16, .25, dec=12), .14)
    for k, m in enumerate((72, 76, 79, 84)): add(S['fix'] + 2.6 + .08 * k, tone(m, .3, .25, dec=8), .12)
    for k, m in enumerate((60, 64, 67, 72, 76, 84)): add(58.4 + .05 * k, tone(m, 1.4, .25, dec=2.6), .07)
    mix = mix[:n]; mix[-int(.25 * sr):] *= np.linspace(1, 0, int(.25 * sr))
    # 過去作に合わせ RMS -20.8dB。0.55を超えた山だけを丸め、-1dB付近に収める
    g = 10 ** (-20.8 / 20)
    for _ in range(6): 
        mix = mix * g / np.sqrt(np.mean(mix ** 2)); over = np.maximum(np.abs(mix) - .55, 0)
        mix = np.sign(mix) * (np.minimum(np.abs(mix), .55) + .33 * np.tanh(over / .33))
    with wave.open(path, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((mix * 32767).astype('<i2').tobytes())


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--font', required=True); ap.add_argument('--out', default=HERE)
    ap.add_argument('--stills', help='秒をカンマ区切りで。静止画だけを書き出す'); a = ap.parse_args()
    tl = json.load(open(os.path.join(HERE, 'timeline_bench.json'), encoding='utf-8')); cache = {}
    fonts = lambda z: cache.setdefault(z, ImageFont.truetype(a.font, z))
    os.makedirs(a.out, exist_ok=True); fps = tl['fps']; issues = {}
    flash = [s['start'] + (4.55 if s['id'] == 'hook' else .5) for s in tl['scenes'] if s['id'] in ('hook', 'pain')]
    def frame(i):
        t = i / fps; sc = next(s for s in tl['scenes'] if s['start'] <= t + 1e-6 < s['end'])
        f = draw(sc, t, t - sc['start'], fonts)
        im = f.render(lambda m: issues.setdefault(re.sub(r'\(.*?\)', '', m), round(t, 2)))
        if any(0 <= t - h < 1.5 / fps for h in flash):   # 一瞬だけ白く（連続点滅はさせない）
            im = Image.new('RGB', im.size, PAL['white'])
        return im
    if a.stills:
        for x in a.stills.split(','): frame(round(float(x) * fps)).save(f'{a.out}/frame_{float(x):05.1f}.png')
    else:
        wav, mp4 = f'{a.out}/bench_bgm.wav', f'{a.out}/bench_shoulder.mp4'; synth(tl, wav)
        p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W*4}x{H*4}', '-r', str(fps), '-i', '-',
            '-i', wav, '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-c:v', 'libx264', '-preset', 'medium', '-crf', '16', '-pix_fmt', 'yuv420p',
            '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart',
            '-t', str(tl['duration']), mp4], stdin=subprocess.PIPE)
        for i in range(round(tl['duration'] * fps)): p.stdin.write(frame(i).tobytes())
        p.stdin.close(); assert p.wait() == 0; os.remove(wav); print(mp4)
    print('文字の自動検査:', '問題なし' if not issues else ''); [print('  ', m, f'({t}秒)') for m, t in issues.items()]

if __name__ == '__main__': main()
