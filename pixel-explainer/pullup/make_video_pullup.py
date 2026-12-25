#!/usr/bin/env python3
"""ドット絵科学解説ショート「懸垂で背中が育つ理由」生成スクリプト
使い方:  python3 make_video_pullup.py --font NotoSansJP_700Bold.ttf [--out DIR] [--stills 秒,秒]
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
from parts import *

def hang(f, x, bar, h, k, lat=0., arm=0., trap=0., posts=True):
    """後ろから見た懸垂。k=0でぶら下がり、1で引き上げ。骨の長さは human() が固定する"""
    g = .19 * h; dy = lerp(.335, .03, k) * h; fy = bar + dy + BODY['shoulder'] * h - .031 * h
    if posts: [f.rect(x + s * 118 - 4, bar - 6, x + s * 118 + 4, H, 'dgray', 'dark') for s in (-1, 1)]
    f.rect(x - 122, bar - 3, x + 122, bar + 3, 'gray', 'dark'); (hx, hy, r), A = human(f, x, fy, h, ((x - g, bar), (x + g, bar)), 'white', 'gray', 'dgray')
    f.circ(hx, hy, r, 'brown', 'dark'); f.rect(hx - .3 * r, hy + .75 * r, hx + .3 * r, hy + 1.25 * r, 'dskin'); Y = lambda q: fy - q * h
    for s, (S, E, T) in zip((-1, 1), A):
        if lat: f.poly([(lerp(S[0], E[0], .3), lerp(S[1], E[1], .3)), (x + s * .1 * h, Y(.74)), (x + s * (.088 + .012 * lat) * h, Y(.66)), (x + s * .03 * h, Y(.53)), (x + s * .008 * h, Y(.55)), (x + s * .012 * h, Y(.72))], 'red' if lat > .6 else 'musc', 'dark'); [f.line([(x + s * .025 * h, Y(.56 + .04 * j)), (x + s * .085 * h, Y(.68 + .03 * j))], 'dred') for j in range(3)]
        if trap: f.poly([(x, Y(.79)), (x + s * .055 * h, Y(.77)), (x, Y(.62))], 'org', 'dark')
        if arm: f.limb([(lerp(S[0], E[0], .25), lerp(S[1], E[1], .25)), (lerp(S[0], E[0], .85), lerp(S[1], E[1], .85))], 'cyan', .035 * h)
        f.circ(*T, h * .036, 'skin', 'dark')
    return A, fy

def draw(sc, t, u, fonts):
    id = sc['id']; f = Frame('wall', fonts); br = sway(u); k = osc(u, 2.2)
    if id == 'title':
        hang(f, 135, 206, 236, k, 1 if u > .8 else 0); return title(f, sc, u)
    if id == 'lat':
        f.rect(0, TOP, W, BOT, 'night'); hang(f, 135, 100, 290, .0, .5 + .6 * osc(u, 4), posts=False)
        label(f, 262, 248, '広背筋', (158, 230), 'yel', 'ra', (218, 250), 14); label(f, 10, 186, '腕の骨から', (103, 168), 'white', frm=(70, 186)) if u > 1.4 else None; label(f, 10, 294, '腰まで', (126, 274), 'white', frm=(56, 296)) if u > 2.2 else None
        f.rect(0, BOT, W, H, 'dark'); tag(f, '後ろから見た図')
    elif id == 'pull':
        A, fy = hang(f, 135, 108, 178, k, .3 + .9 * k); S, E, T = A[1]
        for s, (S, E, T) in zip((-1, 1), A): arrow(f, E[0] + s * 18, E[1] + 8, 1, 1.3)
        cap(f, 'ひじが下がるほど、体は上がる', y=332, s=13) if u > 1.4 else None
        f.rect(0, BOT, W, H, 'dark')
    elif id == 'help':
        A, fy = hang(f, 104, 108, 190, k, .4 + .6 * k, 1, 1, posts=False); f.rect(0, BOT, W, H, 'dark'); f.rect(226, 105, W, 111, 'gray', 'dark'); f.rect(258, 104, 266, BOT, 'dgray', 'dark')
        for i, (c, s, d) in enumerate((('red', '広背筋', '引き下ろす'), ('cyan', '力こぶ', 'ひじを曲げる'), ('org', '僧帽筋の下', '肩甲骨を下げる'))):
            if u > .5 + 1.2 * i: y = 150 + 58 * i; f.rect(166, y, 252, y + 48, 'night', 'gray'); f.rect(171, y + 6, 180, y + 15, c, 'dark'); f.text(185, y + 5, s, 11.5, 'yel'); f.text(209, y + 34, d, 11, 'white', 'mm')
    elif id == 'grow':
        split(f, 'night'); p = seg(u, 2, 6); ten = osc(u, 3.4)
        muscle(f, 135, 134, 150 - 10 * ten, 30, bulge=.1 * ten); [arrow(f, 135 + s * (104 + 6 * ten), 134, 0 if s > 0 else 2, 1.3) for s in (-1, 1)]; tag(f, '背中の筋肉に、強い力'); 
        for i, x in enumerate((62, 200)):
            r = 34 + (10 * p if i else 0); f.circ(x, 284, r, 'lmus', 'dark'); [f.circ(x + a * (r - 7), 284 + b * (r - 7), 3.4, 'musc', 'dred') for a, b in ((math.cos(j * 2.4) * math.sqrt(j / (26 + 18 * p * i)), math.sin(j * 2.4) * math.sqrt(j / (26 + 18 * p * i))) for j in range(int(26 + 18 * p * i)))]
        arrow(f, 128, 284, 0, 1.4); tag(f, '筋線維の断面', y=220); f.text(62, 336, 'はじめ', 13, 'white', 'mm', chip=True); f.text(200, 338, 'くり返した後', 13, 'yel', 'mm', chip=True) if u > 1 else None
        if u > 3: [chain(f, 118 + 26 * ((u * .5 + j * .33) % 1), 248 + 8 * j, 3, .7, 'yel', u) for j in range(3)]; tag(f, 'たんぱく質を足す', 262, 220, 'yel', 'ra', 11.5)
    elif id == 'limit':
        halves(f); p = seg(u, 1, 4)
        for i, x in enumerate((67, 203)):
            f.text(x, 74, ('限界まで', '少し余力を残す')[i], 13.5, ('white', 'yel')[i], 'mm', chip=True); face(f, x, 122, 24, ('tired', 'ok')[i]); [drop(f, x + 28 * s, 118 + (u * 20 + 9 * s) % 18, 3) for s in (-1, 1)] if i == 0 else None
            f.text(x, 168, '筋肉の育ち', 12.5, 'white', 'mm'); globals()['tank'](f, x, 306, 44, 118, (.8, .74)[i] * p, 'yel')
        cap(f, '高さはイメージ', c='white', s=11.5)
    elif id == 'end':
        tips(f, u, [(lambda X, Y: (f.rect(X - 26, Y - 26, X + 26, Y - 22, 'gray', 'dark'), arrow(f, X, Y - 6 + 3 * br, 1, 1.4), f.rect(X - 16, Y + 14, X + 16, Y + 26, 'wood', 'dark')), '台を使って', 'ゆっくり下ろす'), (lambda X, Y: (f.rect(X - 26, Y - 22, X + 26, Y - 18, 'gray', 'dark'), f.d.arc([X - 13, Y - 34, X + 13, Y + 24], 0, 180, PAL['green'], 4), f.line([(X - 12, Y - 18), (X - 12, Y - 5)], 'green', 4), f.line([(X + 12, Y - 18), (X + 12, Y - 5)], 'green', 4)), 'ゴムで', '軽くする'),
            (lambda X, Y: clock(f, X, Y, 20, u * .12), '休みを', 'はさむ')]); A, fy = hang(f, 135, 196, 150, .75 + .25 * osc(u, 1.6) - .7 * osc(u, .8), .8, posts=False); f.rect(0, BOT, W, H, 'dark')
    return finish(f, sc, u)

def synth(tl, path): score(tl, path, 48, 2, 1.55, 23, [('title', .4, 'up', 48, .9, 60), ('lat', .4, 'ding'), *[('pull', .1 + 2.85 * i, 'up', 50, 1.3, 65) for i in range(2)], *[('help', .5 + 1.2 * i, 'blip', 69 + 3 * i) for i in range(3)], ('grow', 2, 'up', 53, 3.8, 72), ('limit', 1, 'up', 57, 2.6, 69), *[('end', .3 + i, 'blip', 72 + 2 * i) for i in range(3)]])

if __name__ == '__main__': run(HERE, 'timeline_pullup.json', 'pullup', draw, synth)
