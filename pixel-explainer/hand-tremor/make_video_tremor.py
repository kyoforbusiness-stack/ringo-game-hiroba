#!/usr/bin/env python3
"""ドット絵科学解説ショート「追い込んだ後に手が震える理由」生成スクリプト
使い方:  python3 make_video_tremor.py --font NotoSansJP_700Bold.ttf [--out DIR] [--stills 秒,秒]
"""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
from engine import *

def shake(u, a):
    """震えのずれ。a=大きさ（px）"""
    return a * (.7 * math.sin(u * 41) + .3 * math.sin(u * 67 + 1)), a * (.7 * math.sin(u * 47 + 2) + .3 * math.sin(u * 29))

def phone(f, x, y, s, a, u, msg=None):
    """スマホを持つ手。a=震えの大きさ"""
    dx, dy = shake(u, a); x += dx; y += dy; w, h = 38 * s, 70 * s
    P = lambda *q: [(x + p * s, y + r * s) for p, r in q]
    f.limb(P((16, 62), (30, 150)), 'skin', 44 * s)                                            # 腕
    f.poly(P((-34, 20), (-46, 44), (-34, 76), (-4, 100), (40, 100), (50, 66), (46, 10)), 'skin', 'dark')   # 手のひら
    f.rect(x - w, y - h, x + w, y + h, 'dark', 'gray'); f.rect(x - w + 4 * s, y - h + 9 * s, x + w - 4 * s, y + h - 9 * s, 'beige')
    f.rect(x - w + 4 * s, y + 18 * s, x + w - 4 * s, y + h - 9 * s, 'gray')
    for r in range(3):
        for c in range(4): f.rect(x + (-31 + 16 * c) * s, y + (22 + 13 * r) * s, x + (-19 + 16 * c) * s, y + (31 + 13 * r) * s, 'white')
    for i in range(4): f.limb(P((48, -14 + 19 * i), (34, -12 + 19 * i)), 'skin', 14 * s)       # 指
    f.limb(P((-36, 58), (-34, 34), (-14, 26 + 5 * math.sin(u * 7))), 'skin', 16 * s)           # 親指
    if msg:
        f.rect(x - 30 * s, y - 40 * s, x + 30 * s, y - 14 * s, 'green', 'dark'); f.text(x, y - 27 * s, msg, 14, 'dark', 'mm')
    if a > 1.5:
        for q in (-1, 1):
            for k in (0, 1): X = x + q * (62 + 9 * k) * s; f.line([(X, y - 44 * s), (X + q * 4 * s, y - 34 * s), (X, y - 24 * s), (X + q * 4 * s, y - 14 * s)], 'yel', 2)

def hand(f, x, y, s, a, u):
    """前に伸ばした手（横向き）。指先ほど大きく揺れる"""
    dy = shake(u, a)[1]; f.limb([(x - 110 * s, y + 8 * s), (x, y)], 'skin', 34 * s)
    f.poly([(x - 8 * s, y - 17 * s), (x + 34 * s, y - 15 * s + dy * .3), (x + 48 * s, y - 6 * s + dy * .4), (x + 44 * s, y + 12 * s + dy * .4), (x + 4 * s, y + 17 * s)], 'skin', 'dark')
    f.limb([(x + 14 * s, y + 10 * s), (x + 36 * s, y + 26 * s + dy * .4), (x + 52 * s, y + 28 * s + dy * .5)], 'dskin', 11 * s)
    for i, L in enumerate((82, 90, 92)): f.limb([(x + 42 * s, y + (7 - 5 * i) * s + dy * .4), (x + L * s, y + (9 - 6 * i) * s + dy)], ('dskin', 'dskin', 'skin')[i], 11 * s)
    return x + 92 * s, y - 3 * s + dy

def two(f, fonts, fn):
    """左右2枚を仕切って並べる"""
    for i, x in enumerate((0, 135)):
        g = Frame('wall', fonts); fn(g, i); f.im.paste(g.im.crop((0, 0, 135, H)), (x, 0))
        for q in g.texts: f.texts.append((q[0] + x,) + q[1:])
    f.d = ImageDraw.Draw(f.im); f.rect(134, TOP, 136, BOT, 'yel')

def rows(f, sc, t, u, items, icon, gap=1.5):
    stars(f, t, TOP + 4, BOT - 4)
    for i, (a, b) in enumerate(items):
        if u > .3 + gap * i:
            y = 106 + 98 * i; f.rect(14, y - 42, 84, y + 42, 'dark', 'yel'); icon(i, 49, y)
            f.text(94, y - 24, a, 17, 'yel', outline='dark'); f.text(94, y + 6, b, 13, 'white')

FIRE = lambda i, p, u: .5 + .5 * math.sin(u * 7 - (i * math.tau / 6 if p == 0 else .25 * math.sin(i * 2.1)))

def draw(sc, t, u, fonts):
    id = sc['id']
    if id == 'card': return card(sc, u, fonts)
    f = Frame('bg', fonts)
    if id == 'title':
        stars(f, t, 0, 60); phone(f, 128, 300, 1.35, 3, u)
        f.text(W / 2, 72 - 8 * (1 - seg(u, 0, .25)), sc['lines'][0], 27, 'white', 'mm', 'dark')
        f.text(W / 2, 113 - 8 * (1 - seg(u, .1, .35)), sc['lines'][1], 33, 'yel', 'mm', 'dark')
        if u > .5: f.text(W / 2, 150, sc['sub'], 14.5, 'beige', 'mm')
        return f
    if id == 'end':
        stars(f, t, 0, 56); phone(f, 128, 320, 1.25, 2.6 * (1 - seg(u, .3, 2.6)), u, 'おつかれ' if u > 2.4 else None)
        for i, l in enumerate(sc['lines']):
            if u > .15 + .3 * i: f.text(W / 2, 66 + 34 * i, l, (26, 23)[i], 'white', 'mm', 'dark')
        if u > .8: f.text(W / 2, 143, sc['accent'], 27, 'yel', 'mm', 'dark')
        if u > 1.3: f.text(W / 2, 178, sc['sub'], 14, 'beige', 'mm')
        return f
    if id == 'hook':
        f.rect(0, TOP, W, BOT, 'wall'); [f.rect(x, 74, x + 42, 108, 'bg', 'dgray') for x in range(18, W, 58)]
        m = 'おつけぁれ'; n = clamp(int((u - .8) / .45), 0, 5); phone(f, 128, 208, 1.35, 3, u, m[:n] or None)
        if u > .5: f.text(38, 126, 'プル', 19, 'white', 'mm', 'dark')
        if u > .9: f.text(236, 126, 'プル', 19, 'white', 'mm', 'dark')
        if u > 3.3: f.text(48, 318, 'あれれ？', 16, 'yel', 'mm', chip=True)
    elif id == 'truth':
        f.rect(0, TOP, W, BOT, 'bg'); z = seg(u, 1., 1.9); tip = hand(f, 78, 296, .92, .7, u)
        f.text(12, 332, '大きく見せた図', 11, 'white', chip=True)
        if z > 0:
            cx, cy, r = 168, 152, 62 * z; f.line([(tip[0], tip[1] - 6), (cx, cy + r)], 'white'); f.circ(*tip, 13, None, 'white')
            f.circ(cx, cy, r + 4, 'gray', 'dark'); f.circ(cx, cy, r, 'wall', 'white')
            if z > .95:
                d = 5 * math.sin(u * 22)
                for q, c in ((-6, 'dteal'), (6, 'dteal')): f.limb([(cx - 42, cy + 4), (cx + 26, cy + q)], c, 34)
                f.limb([(cx - 42, cy + 4), (cx + 26, cy + d)], 'skin', 32); f.poly([(cx + 22, cy - 15 + d), (cx + 40, cy - 8 + d), (cx + 41, cy + 1 + d), (cx + 24, cy - 4 + d)], 'pink', 'dark')
                f.d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=PAL['white'])
                for q in (-1, 1): f.poly([(cx + 20, cy + q * 46), (cx + 12, cy + q * 36), (cx + 28, cy + q * 36)], 'yel')
        if u > 2.2: label(f, 14, 92, '指先', (128, 140), 'white', frm=(48, 100))
        if u > 3: f.text(62, 226, '目には見えにくい', 12, 'yel', 'mm', chip=True)
    elif id == 'muscle':
        def pan(g, i):
            c = ('cyan', 'yel')[i]; g.text(67, 78, ('元気なとき', '疲れたとき')[i], 18, c, 'mm', 'dark')
            g.d.ellipse([10, 96, 125, 206], PAL['dred'], PAL['dark'])
            for k in range(6):
                y = 111 + 16 * k; w = 52 * math.sqrt(max(.1, 1 - ((y - 151) / 58) ** 2)); v = FIRE(k, i, u)
                g.rect(67 - w, y - 5, 67 + w, y + 5, 'pink' if v > .6 else 'red', 'dark')
            if u > .8: g.text(67, 222, ('交代で働く', 'いっせいに働く')[i], 13, 'white', 'mm', chip=True)
            g.rect(8, 238, 127, 304, 'dark', 'gray'); g.text(12, 242, '出る力', 11, 'white')
            n = int(115 * seg(u, .6, 2.4)); amp = (1.2, 13)[i]
            pts = [(10 + q, 279 - amp * math.sin((u * 7) - (115 - q) * .22) - (0, 3)[i] * math.sin(q * .5 - u * 9)) for q in range(n)]
            if n > 2: g.line(pts, c, 2)
            if u > 3: g.text(67, 318, ('なめらか', '波打つ')[i], 15, c, 'mm', chip=True)
        two(f, fonts, pan); f.text(W - 8, 334, 'イメージ図', 10, 'white', 'ra', chip=True)
    elif id == 'boost':
        def icon(i, x, y):
            if i == 0:
                k = 1 + .1 * max(0, math.sin(u * 9)); [f.circ(x + q * 10 * k, y - 8 * k, 12 * k, 'red') for q in (-1, 1)]; f.poly([(x - 21 * k, y - 3 * k), (x + 21 * k, y - 3 * k), (x, y + 24 * k)], 'red'); f.circ(x - 12, y - 11, 3, 'pink')
            if i == 1:
                f.circ(x + 19, y + 6, 10, None, 'white'); f.circ(x + 19, y + 6, 9, None, 'white'); f.rect(x - 22, y - 8, x + 17, y + 24, 'white', 'dark'); f.rect(x - 19, y - 6, x + 14, y - 1, 'brown')
                for q in (-10, 4): f.line([(x + q + 3 * math.sin(u * 3 + j * .8), y - 14 - 3 * j) for j in range(6)], 'gray', 2)
            if i == 2:
                f.circ(x - 4, y, 23, 'yel'); f.circ(x + 7, y - 7, 20, 'dark'); [f.circ(x + a, y + b, 2, 'white') for a, b in ((14, -16), (22, 4), (8, -2))]
        rows(f, sc, t, u, (('緊張や興奮', '心臓がドキドキするとき'), ('カフェイン', '影響には個人差がある'), ('寝不足', '体の疲れと重なることも')), icon)
    elif id == 'time':
        f.rect(0, TOP, W, BOT, 'bg'); x0, x1, ym = 22, 252, 246; f.rect(x0, 172, x1, 320, 'dark', 'gray'); q = seg(u, .4, 4.6) * .3 + .7 * clamp((u - .4) / 4.2)
        E = lambda v: 5 + 58 * (.55 + .45 * seg(v, 0, .16)) * (1 - seg(v, .2, .92)); n = int(q * (x1 - x0 - 6)); g = lambda i: E(i / (x1 - x0 - 6))
        f.line([(x0 + 1, ym), (x1 - 1, ym)], 'dgray')
        if n > 1: f.line([(x0 + 3 + i, ym + g(i) * math.sin(i * .62)) for i in range(n + 1)], 'yel', 2)
        f.text(x0, 326, '運動の直後', 12, 'white', chip=True); f.text(x1, 326, '時間 →', 12, 'white', 'ra', chip=True)
        hand(f, 112, 118, .95, g(n) * .11, u); f.text(x1, 70, 'イメージ図', 11, 'white', 'ra', chip=True)
        if q > .24: f.text(80, 162, '強まることも', 13, 'yel', 'mm', chip=True)
        if q > .9: f.text(202, 196, 'ふだんの手へ', 13, 'cyan', 'mm', chip=True)
    elif id == 'tips':
        def icon(i, x, y):
            if i == 0:                                        # ひざの上で手を休める
                f.rect(x - 30, y + 14, x + 30, y + 24, 'dred', 'dark'); f.limb([(x - 26, y - 20), (x - 12, y + 4)], 'skin', 13); f.limb([(x - 12, y + 4), (x + 12, y + 6)], 'skin', 13); [f.limb([(x + 12, y + 3 + 4 * k), (x + 25, y + 4 + 3 * k)], 'skin', 5) for k in (0, 1, 2)]
            if i == 1:                                        # 包丁と湯のみ
                f.poly([(x - 28, y - 20), (x + 6, y - 20), (x + 6, y - 4), (x - 18, y - 4)], 'gray', 'white'); f.rect(x + 7, y - 20, x + 28, y - 12, 'brown', 'dark')
                f.rect(x - 14, y + 10, x + 14, y + 32, 'white', 'dark'); [f.line([(x + k + 2 * math.sin(u * 3 + j), y + 7 - 2 * j) for j in range(4)], 'gray', 2) for k in (-6, 6)]
                f.line([(x - 26, y + 32), (x + 26, y - 30)], 'red', 4)
            if i == 2:                                        # おにぎりと水
                f.poly([(x - 14, y - 12), (x - 30, y + 20), (x + 2, y + 20)], 'white', 'dark'); f.rect(x - 20, y + 8, x - 8, y + 20, 'dgray')
                f.rect(x + 10, y - 14, x + 28, y + 22, 'cyan', 'white'); f.rect(x + 14, y - 22, x + 24, y - 14, 'blue', 'white')
        rows(f, sc, t, u, (('手を休める', '力を抜いて少し待つ'), ('刃物や熱い物は後で', '落とすと危ないから'), ('食事と水分も', '空腹で追い込んだ日は特に')), icon, 1.3)
    elif id == 'check':
        def icon(i, x, y):
            if i == 0:                                        # 力を抜いた手の震え
                d = 3 * math.sin(u * 30); f.limb([(x - 28, y - 14), (x + 2, y - 6)], 'skin', 13); [f.limb([(x + 2, y - 6), (x + 10 + 4 * k, y + 12 + d - 3 * k)], 'skin', 6) for k in (0, 1, 2)]; [f.line([(x - 6 + 30 * k, y + 18), (x - 2 + 30 * k, y + 28)], 'yel', 2) for k in (0, 1)]
            if i == 1:                                        # 左右の手。片方だけ震える
                for q in (-1, 1):
                    d = 2.5 * math.sin(u * 30) if q > 0 else 0; X = x + q * 16 + d; f.rect(X - 9, y - 4, X + 9, y + 16, 'skin', 'dark'); [f.limb([(X - 6 + 4 * k, y - 4), (X - 6 + 4 * k, y - 18)], 'skin', 4) for k in range(4)]; f.limb([(X - q * 9, y + 8), (X - q * 13, y - 2)], 'skin', 4)
                f.line([(x + 31, y - 14), (x + 33, y - 6), (x + 31, y + 2)], 'yel', 2)
            if i == 2:                                        # 冷や汗とふらつき
                d = 4 * math.sin(u * 3); f.circ(x + d, y + 4, 18, 'beige', 'dark'); f.d.chord([x + d - 18, y - 14, x + d + 18, y + 22], 180, 360, PAL['brown'], PAL['dark'])
                for q in (-7, 7): f.line([(x + d + q - 3, y + 7), (x + d + q + 3, y + 7)], 'dark', 2)
                f.line([(x + d - 4, y + 15), (x + d + 4, y + 15)], 'dark'); [f.poly([(x + a, y + b), (x + a - 3, y + b + 8), (x + a + 3, y + b + 8)], 'cyan') for a, b in ((-28, 0), (28, 6), (-25, 16))]
        rows(f, sc, t, u, (('力を抜いても震える', '休んでいるときも止まらない'), ('片方だけ、長く続く', '日がたってもおさまらない'), ('冷や汗やふらつき', '震えといっしょに出る')), icon, 1.1)
    bands(f, sc, u)
    return f

def synth(tl, path):
    s = Synth(tl['duration'], 12); at = {}; [at.setdefault(c['id'], c['start']) for c in tl['scenes']]
    # G-Em-C-D。相談の場面だけ Em-Am-C-B で落ち着かせる
    ch = [(43, (59, 62, 67)), (40, (59, 64, 67)), (48, (60, 64, 67)), (50, (57, 62, 66))]; dk = [(40, (59, 64, 67)), (45, (57, 60, 64)), (48, (60, 64, 67)), (47, (59, 63, 66))]
    me = [[74, 0, 79, 78, 0, 74, 71, 0], [76, 0, 79, 0, 83, 79, 76, 0], [79, 76, 0, 72, 0, 76, 79, 0], [78, 0, 74, 0, 81, 78, 74, 0]]
    md = [[71, 0, 0, 76, 0, 0, 71, 0], [72, 0, 0, 69, 0, 0, 0, 0], [76, 0, 0, 72, 0, 0, 76, 0], [75, 0, 0, 71, 0, 0, 0, 0]]
    dark = lambda t: at['check'] - .5 <= t < at['end'] - .3
    s.bgm(lambda t: dk if dark(t) else ch, lambda t: md if dark(t) else me)
    s.scene_sfx(tl['scenes'])
    for b in (at['title'] + .4, at['hook'] + .5, at['hook'] + .9):                       # プルプル
        for i in range(6): s.add(b + .055 * i, s.tone(70 + 3 * (i % 2), .05, .25, dec=20), .08)
    for i in range(5): s.add(at['hook'] + 1.25 + .45 * i, s.tone(86, .05, .25, dec=30), .1)
    s.add(at['hook'] + 3.3, s.tone(64, .4, .5, dec=6, end=57), .12); s.add(at['truth'] + 1, s.tone(67, .5, .25, dec=4, end=84), .1)
    s.add(at['muscle'] + 3, s.tone(50, .5, .5, dec=5), .1); s.add(at['time'] + .4, s.tone(76, 4.2, .5, dec=.3, end=60), .045)
    for id, g in (('boost', 1.5), ('tips', 1.3), ('check', 1.1)):
        for i in range(3): s.add(at[id] + .3 + g * i, s.tone((74, 74, 67)[('boost', 'tips', 'check').index(id)] + 3 * i, .22, .25, dec=10), .13)
    for i, m in enumerate((67, 71, 74, 79, 83, 86)): s.add(tl['duration'] - 1.6 + .05 * i, s.tone(m, 1.4, .25, dec=2.6), .07)
    s.save(path)

if __name__ == '__main__': run(HERE, 'timeline_tremor.json', 'hand_tremor', draw, synth)
