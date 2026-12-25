#!/usr/bin/env python3
"""ドット絵科学解説ショート「塩分で顔が浮腫む理由」生成スクリプト
使い方:  python3 make_video_salt.py --font NotoSansJP_700Bold.ttf [--out DIR] [--stills 秒,秒]
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
from parts import *

def ramen(f, x, y, s=1., u=0.):
    ell(f, x, y - 2 * s, 30 * s, 9 * s, 'org'); [f.line([(x - 20 * s + 6 * s * i, y - 3 * s), (x - 17 * s + 6 * s * i, y + 1 * s)], 'yel', 2) for i in range(6)]; f.circ(x + 14 * s, y - 5 * s, 5 * s, 'white', 'dark'); f.circ(x + 14 * s, y - 5 * s, 2 * s, 'yel')
    f.poly([(x - 31 * s, y), (x + 31 * s, y), (x + 17 * s, y + 24 * s), (x - 17 * s, y + 24 * s)], 'red', 'dark'); [f.line([(x - 9 * s + 18 * s * i + 2 * math.sin(u * 4 + j), y - 15 * s - 4 * s * j) for j in range(4)], 'gray') for i in (0, 1)]
def puff(f, x, y, r, k, wow=False):
    """むくんだ顔。k=0でふだん、1でパンパン"""
    a = r * (1 + .26 * k); ell(f, x, y, a, r, 'skin'); f.d.chord([round(x - a), round(y - r), round(x + a), round(y + r)], 195, 345, PAL['brown'], PAL['dark'])
    for q in (-1, 1): ell(f, x + q * r * .42, y + r * .06, r * .22, r * (.08 + .14 * k), 'stom' if k > .3 else 'skin', None); f.rect(x + q * r * .42 - r * .1, y + r * (.02 + .1 * k), x + q * r * .42 + r * .1, y + r * (.2 - .02 * k), 'dark'); k > .4 and f.circ(x + q * r * .72, y + r * .42, r * .2, 'pink')
    f.circ(x, y + r * .62, r * .1, 'dred') if wow else f.line([(x - r * .16, y + r * .6), (x + r * .16, y + r * .6)], 'dred', 2)

def draw(sc, t, u, fonts):
    id = sc['id']; f = Frame('wall', fonts); br = sway(u)
    if id == 'title':
        f.rect(50, 176, 220, 400, 'cyan', 'wood'); f.rect(56, 182, 214, 394, 'white', 'dark'); puff(f, 135, 288, 58, 1 + .1 * sway(u, 3), True); f.line([(68, 196), (92, 220)], 'cyan', 3); f.text(135, 424, 'えっ、だれ？', 19, 'yel', 'mm', 'dark') if u > 1 else None; f.text(135, 210, '鏡', 14, 'dark', 'mm'); return title(f, sc, u)
    if id == 'salt':
        split(f); f.rect(0, MID, W, BOT, 'night'); f.rect(0, 196, W, MID - 1, 'wood', 'dark'); k = seg(u, 1.2, 5); moon(f, 30, 88, 11, 'wall'); f.rect(60, 176, 92, 196, 'purp', 'dark'); figure(f, 76, 168, 128, .12, ((1.4, .1), (1.4, .1)), ((.5, 1.7 + .5 * osc(u, 4)), (.6, 1.8 + .5 * osc(u, 4))), mouth='open'); f.rect(0, 196, W, MID - 1, 'wood', 'dark'); f.rect(0, MID - 1, W, MID + 1, 'yel'); ramen(f, 166, 170, 1, u); f.text(222, 92, 'ズルズル', 14, 'yel', 'mm', 'dark')
        vessel(f, 0, W, 280, 28, u, 9, 40, 'red', 'dpink', 10); [f.rect((u * 40 + 61 * i * 1.7) % 284 - 10, 260 + (i * 13) % 36, (u * 40 + 61 * i * 1.7) % 284 - 4, 266 + (i * 13) % 36, 'white', 'dark') for i in range(3 + int(15 * k))]; tag(f, '血管の中', y=220); f.text(262, 220, '白い粒が塩分', 11.5, 'cyan', 'ra', chip=True); cap(f, 'こくなった！') if u > 4 else None
    elif id == 'water':
        f.rect(0, TOP, W, BOT, 'night'); k = seg(u, 1, 5.5); cd = ((8, 'のどがかわく'), (138, 'おしっこをへらす'))
        for i, (x, s) in enumerate(cd):
            if u < .3 + 1.2 * i: continue
            f.rect(x, 64, x + 124, 170, 'wall', 'gray'); f.text(x + 62, 158, s, 13, 'yel', 'mm')
            if i == 0: face(f, x + 40, 108, 24, 'wow'); bottle(f, x + 92, 108 + 3 * br, 1.1, 1 - .7 * k)
            else: kidney(f, x + 34, 106, 1.1, 1); kidney(f, x + 90, 106, 1.1, -1); [f.line([(x + 51 + 22 * q, 106), (x + 57 + 10 * q, 142)], 'yel', 2) for q in (0, 1)]; f.line([(x + 50, 124), (x + 74, 134)], 'red', 4)
        w = 18 + 20 * k; vessel(f, 0, W, 256, w, u, 9, 36, 'red', 'dpink', 10); [f.rect((u * 36 + 61 * i * 1.7) % 284 - 10, 256 - w + 4 + ((i * 13) % 36) / 36 * (2 * w - 10), (u * 36 + 61 * i * 1.7) % 284 - 4, 262 - w + 4 + ((i * 13) % 36) / 36 * (2 * w - 10), 'white', 'dark') for i in range(16)]
        [drop(f, (u * 36 + 37 * i) % 284 - 8, 256 + ((i * 17) % 40 - 18) / 20 * (w - 5), 4) for i in range(int(12 * k))]; tag(f, '血管の中', y=190); cap(f, '濃さは戻るが、水の量がふえる', y=322) if u > 4 else None
    elif id == 'lie':
        split(f, 'wall', 'night'); floor(f, 204); f.rect(0, MID, W, BOT, 'night'); f.rect(0, MID - 1, W, MID + 1, 'yel'); stand(f, 78, 204, 138); [drop(f, 60 + 36 * (i % 2), 150 + 14 * (i // 2) + 2 * br, 3.5) for i in range(8)]; f.text(186, 100, '起きている時', 14, 'white', 'mm', chip=True); f.text(186, 126, '水は脚のほうへ', 14, 'cyan', 'mm', chip=True); arrow(f, 186, 156 + 3 * br, 1, 1.3, 'cyan')
        k = seg(u, 1.4, 4.6); bed(f, 104, 262, 300); f.line([(82, 262), (112, 274)], 'yel', 2); f.circ(46, 262, 41, 'yel', 'dark'); f.circ(46, 262, 38, 'wall'); puff(f, 46, 264, 26, k); [drop(f, lerp(252 - 16 * i, 112 + 10 * i, k), 256 + 5 * (i % 2), 3.5) for i in range(7)] if u > .8 else None; f.text(262, 226, '寝ている時', 14, 'white', 'ra', chip=True); arrow(f, 170 - 6 * osc(u, 4), 246, 2, 1.2, 'cyan'); cap(f, 'まぶたやほおが、ぷっくり', y=336) if u > 3.6 else None
    elif id == 'gone':
        k = seg(u, 1, 5.4); f.rect(0, 318, W, BOT, 'leaf'); sun(f, 34, 94, 15, u); runner(f, 82, 320, 184, u * 5.5)[3](); f.rect(152, 72, 262, 300, 'night', 'gray'); puff(f, 207, 138, 34, 1 - k); f.text(207, 88, '顔', 13, 'white', 'mm'); f.text(207, 192, 'むくみ', 13, 'white', 'mm'); f.rect(166, 206, 248, 220, 'dark', 'white'); f.rect(168, 208, 168 + 78 * max(.06, 1 - k), 218, 'cyan'); 
        [drop(f, 190 + 17 * i, 236 + (u * 26 + 11 * i) % 30, 4) for i in range(3)]; f.text(207, 284, 'すっきり' if k > .8 else '少しずつ', 14, 'yel', 'mm')
    elif id == 'other':
        f.rect(0, TOP, W, BOT, 'night')
        for i, n in enumerate(('塩分', 'お酒', '寝る前の飲みすぎ', '腎臓などの病気')):
            if u < .3 + .8 * i: continue
            x, y = 8 + 130 * (i % 2), 64 + 112 * (i // 2); f.rect(x, y, x + 124, y + 106, 'wall', 'gray'); c = x + 62; f.text(c, y + 93, n, 13, 'yel' if i < 3 else 'pink', 'mm')
            if i == 0: salt(f, c, y + 46, 1.4)
            elif i == 1: beer(f, c - 4, y + 44, 1.3, .9, u)
            elif i == 2: bottle(f, c - 14, y + 46, 1.2, .3); moon(f, c + 26, y + 26, 10, 'wall')
            else: kidney(f, c - 22, y + 44, 1.1, 1); kidney(f, c + 22, y + 44, 1.1, -1)
        f.text(135, 320, '感じ方には、個人差もある', 13.5, 'white', 'mm', chip=True) if u > 3.8 else None
    elif id == 'end':
        f.rect(0, 326, W, BOT, 'leaf'); tips(f, u, [(lambda X, Y: ramen(f, X, Y, .9, u), 'めんの汁は', '残す'), (lambda X, Y: beer(f, X - 4, Y, 1, .25, u), 'お酒と夜食は', 'ほどほど'), (lambda X, Y: runner(f, X, Y + 28, 58, u * 7)[3](), '朝は軽く', '動く')]); stand(f, 112, 326, 138, ((-.1, .15), (.45, 2.4 + .2 * br))); sun(f, 228, 210, 11, u); f.text(206, 256, 'おはよう！', 14, 'yel', 'mm', 'dark')
    return finish(f, sc, u)

def synth(tl, path): score(tl, path, 50, 0, 1.4, 44, [('title', 1, 'thud'), ('salt', 1.2, 'up', 55, 3.4, 70), ('water', .3, 'blip', 69), ('water', 1.5, 'blip', 72), ('water', 2, 'up', 48, 3, 62), ('lie', 1.4, 'up', 64, 3, 50), ('gone', 1, 'up', 53, 4, 74), *[('other', .3 + .8 * i, 'blip', 67 + 2 * i) for i in range(4)], *[('end', .3 + i, 'blip', 72 + 3 * i) for i in range(3)]])

if __name__ == '__main__': run(HERE, 'timeline_salt.json', 'salt_face', draw, synth)
