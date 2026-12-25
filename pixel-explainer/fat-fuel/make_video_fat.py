#!/usr/bin/env python3
"""ドット絵科学解説ショート「脂肪が燃料に変わるまで」生成スクリプト
使い方:  python3 make_video_fat.py --font NotoSansJP_700Bold.ttf [--out DIR] [--stills 秒,秒]
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
from parts import *

def fatcell(f, x, y, r, face=True): f.circ(x, y, r, 'fat', 'dark'); f.circ(x + r * .74, y - r * .6, r * .18, 'purp', 'dark'); face and [f.rect(x + q * r * .3 - 2, y - 4, x + q * r * .3 + 2, y + 3, 'dark') for q in (-1, 1)]

def draw(sc, t, u, fonts):
    id = sc['id']; f = Frame('wall', fonts); br = sway(u)
    if id == 'title':
        track(f, 420, u, b=H); f.rect(0, 420, W, 422, 'dark'); runner(f, 92, 422, 230, u * 8)[3](); fatcell(f, 212, 252, 38); flame(f, 212, 340, 26 + 3 * sway(u, 14)); return title(f, sc, u)
    if id == 'low':
        k = seg(u, .8, 5.4); f.rect(0, TOP, W, BOT, 'night'); liver(f, 76, 128, 1.5); f.text(76, 184, '肝臓', 14, 'white', 'mm', chip=True); [f.circ(34 + 21 * (i % 5), 114 + 16 * (i // 5), 5.5, 'white', 'dark') for i in range(round(10 * (1 - k) + 1))]
        clock(f, 76, 252, 32, k * 8); f.text(76, 306, '食べない時間', 13, 'white', 'mm', chip=True); f.text(205, 78, '糖の残り', 13.5, 'cyan', 'mm', chip=True); tank(f, 205, 290, 60, 186, .92 - .8 * k, 'cyan' if k < .7 else 'red'); f.text(205, 316, '残りわずか' if k > .75 else 'へっていく', 13.5, 'yel', 'mm', chip=True)
    elif id == 'out':
        split(f, 'night'); f.rect(0, MID - 1, W, MID + 1, 'yel'); k = seg(u, 1.4, 6); [fatcell(f, x, 138, 38 - 7 * k + br, True) for x in (60, 135 + 6, 222)]; tag(f, '脂肪の細胞'); vessel(f, 0, W, 286, 24, u, 10, 46, 'red', 'dpink', 6)
        for i in range(9):
            p = (u * .38 + i / 9) % 1; x0 = (60, 141, 222)[i % 3]
            if u < 1.2: break
            x, y = (x0 - 12, lerp(176, 280, p / .45)) if p < .45 else (x0 - 12 + 260 * (p - .45), 280 + 5 * (i % 2)); chain(f, x, y, 4, .75, 'yel', u + i)
        label(f, 262, 238, '脂肪酸', (200, 252), 'yel', 'ra', (212, 240)) if u > 2 else None; cap(f, '血管にのって、出発', y=334) if u > 3 else None
    elif id == 'burn':
        f.rect(0, TOP, W, BOT, 'night'); rrect(f, 14, 96, 256, 312, 24, 'musc'); tag(f, '筋肉の細胞'); on = 1.5 + .25 * math.sin(u * 14); mito(f, 150, 206, 2.6, on if u > 1.4 else 0)
        for i in range(4): p = (u * .4 + i / 4) % 1; chain(f, lerp(-34, 74, p), lerp(258, 214, p), 4, .8, 'yel', u + i)
        for i in range(5): p = (u * .5 + i / 5) % 1; (f.circ(lerp(206, 268, p), lerp(214, 256 - 22 * i, p), 5, 'white', 'dark')) if u > 1.8 else None
        f.text(214, 292, '力のもと', 14, 'yel', 'mm', 'dark') if u > 1.8 else None; f.text(52, 292, '脂肪酸', 13, 'yel', 'mm', chip=True); cap(f, '酸素を使って、ゆっくり燃やす') if u > 3 else None
    elif id == 'ketone':
        f.rect(0, TOP, W, BOT, 'night'); liver(f, 66, 138, 1.35); brain(f, 208, 138, 1.35); vessel(f, 0, W, 240, 16, u, 8, 40, 'red', 'dpink', 7); f.text(66, 74, '肝臓', 13, 'white', 'mm', chip=True); f.text(208, 74, '脳', 13, 'white', 'mm', chip=True)
        for i in range(3): p = (u * .4 + i / 3) % 1; chain(f, lerp(-30, 44, p), 96 + 14 * p, 4, .7, 'yel', u)
        if u > 1.2:
            for i in range(6): p = (u * .3 + i / 6) % 1; x, y = (76, lerp(150, 238, p / .3)) if p < .3 else (lerp(76, 208, (p - .3) / .4), 238) if p < .7 else (208, lerp(238, 158, (p - .7) / .3)); f.circ(x, y, 6, 'org', 'dark'); f.circ(x + 7, y, 4, 'org', 'dark')
            f.text(135, 278, 'ケトン体', 15, 'org', 'mm', chip=True)
        cap(f, 'ふつうの食事では、ごく少しだけ', y=326, c='white', s=12.5) if u > 3 else None
    elif id == 'truth':
        halves(f, 'wall', 'wall'); p = seg(u, 1.4, 4); [f.text(x, 76, s, 13.5, c, 'mm', chip=True) for x, s, c in ((67, '朝食前に運動', 'cyan'), (203, '食後に運動', 'yel'))]; f.rect(0, 200, 133, 206, 'wood', 'dark'); f.rect(137, 200, W, 206, 'wood', 'dark')
        [runner(f, x, 200, 100, u * 7)[3]() for x in (67, 203)]; onigiri(f, 244, 116, .7)
        for i, x in enumerate((67, 203)): f.text(x, 222, '減った脂肪', 12.5, 'white', 'mm'); tank(f, x, 304, 46, 66, .62 * p, 'fat')
        cap(f, '食べる量をそろえた、短い研究では', y=328, s=12.5) if u > 3 else None
    elif id == 'end':
        track(f, 326, u); tips(f, u, [(lambda X, Y: (runner(f, X, Y + 28, 58, u * 7)[3](),), 'こまめに', '動く'), (lambda X, Y: (bowl(f, X, Y, 1, 'red'),), 'ほどほどに', '食べる'), (lambda X, Y: (moon(f, X, Y, 16),), 'しっかり', '眠る')]); runner(f, 135, 328, 138, u * 7.5)[3]()
    return finish(f, sc, u)

def synth(tl, path): score(tl, path, 48, 2, 1.5, 42, [('low', .8, 'up', 67, 4.4, 46), *[('out', 1.4 + .8 * i, 'blip', 60 + 2 * i) for i in range(6)], ('burn', 1.4, 'noise', 4, .6), ('burn', 1.8, 'ding'), ('ketone', 1.2, 'up', 55, 1.4, 74), ('truth', 1.4, 'up', 57, 2.4, 67), *[('end', .3 + i, 'blip', 72 + 3 * i) for i in range(3)]])

if __name__ == '__main__': run(HERE, 'timeline_fat.json', 'fat_fuel', draw, synth)
