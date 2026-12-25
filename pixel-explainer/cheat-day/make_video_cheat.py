#!/usr/bin/env python3
"""ドット絵科学解説ショート「チートデイで体は変わる？」生成スクリプト
使い方:  python3 make_video_cheat.py --font NotoSansJP_700Bold.ttf [--out DIR] [--stills 秒,秒]
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
from parts import *

def burger(f, x, y, s=1.): f.d.chord([round(x - 22 * s), round(y - 22 * s), round(x + 22 * s), round(y + 14 * s)], 180, 360, PAL['sand'], PAL['dark']); f.rect(x - 23 * s, y - 4 * s, x + 23 * s, y, 'green'); f.rect(x - 21 * s, y, x + 21 * s, y + 6 * s, 'brown', 'dark'); f.rect(x - 22 * s, y + 6 * s, x + 22 * s, y + 13 * s, 'sand', 'dark')
def pizza(f, x, y, s=1.): f.poly([(x - 20 * s, y - 14 * s), (x + 20 * s, y - 14 * s), (x, y + 22 * s)], 'yel', 'dark'); f.rect(x - 22 * s, y - 19 * s, x + 22 * s, y - 12 * s, 'wood', 'dark'); [f.circ(x + a * s, y + b * s, 4 * s, 'red') for a, b in ((-7, -5), (7, -4), (0, 7))]
def cake(f, x, y, s=1.): f.rect(x - 18 * s, y - 8 * s, x + 18 * s, y + 14 * s, 'beige', 'dark'); f.rect(x - 18 * s, y - 13 * s, x + 18 * s, y - 5 * s, 'white', 'dark'); f.rect(x - 17 * s, y + 2 * s, x + 17 * s, y + 5 * s, 'pink'); f.circ(x, y - 17 * s, 5 * s, 'red', 'dark')
def scale(f, x, y, a, r=34): rrect(f, x - r - 12, y + 18, x + r + 12, y + 44, 4, 'gray'); f.circ(x, y, r, 'white', 'dark'); [f.line([(x + (r - 6) * math.sin(b), y - (r - 6) * math.cos(b)), (x + (r - 2) * math.sin(b), y - (r - 2) * math.cos(b))], 'dark') for b in np.linspace(-2, 2, 9)]; f.line([(x, y), (x + (r - 8) * math.sin(a), y - (r - 8) * math.cos(a))], 'red', 3)

def draw(sc, t, u, fonts):
    id = sc['id']; f = Frame('wall', fonts); br = sway(u)
    if id == 'title':
        floor(f, 420); k = osc(u, 5); P = stand(f, 72, 420, 236, ((.5, 2.1 + .3 * k), (.55, 2.2 - .3 * k)), mouth='open'); f.rect(136, 352, 266, 362, 'white', 'dark'); f.rect(144, 362, 152, 420, 'brown'); f.rect(250, 362, 258, 420, 'brown'); burger(f, 166, 338, 1.05); pizza(f, 232, 330, 1.05); cake(f, 200, 292, 1.1); f.text(206, 226, 'いただきます！', 15, 'yel', 'mm', 'dark'); return title(f, sc, u)
    if id == 'eco':
        k = seg(u, 1, 5); floor(f, 326); stand(f, 66, 326, 196, mouth='sad' if k > .4 else None); f.rect(126, 72, 262, 300, 'night', 'gray'); f.text(194, 88, '使うエネルギー', 13.5, 'white', 'mm'); tank(f, 166, 270, 46, 160, .92 - .3 * k, 'org' if k < .6 else 'teal'); flame(f, 226, 236, 22 - 9 * k + 1.5 * sway(u, 12)); f.text(226, 262, '小さめ' if k > .5 else '元気', 13, 'yel', 'mm'); f.text(194, 286, '下がり方はイメージ', 11, 'white', 'mm'); f.text(66, 86, '省エネモード', 14, 'cyan', 'mm', 'dark') if k > .6 else None
    elif id == 'leptin':
        split(f, 'night'); f.rect(0, MID - 1, W, MID + 1, 'yel'); k = seg(u, .8, 5.4); q = seg(k, .25, .45) * (1 - seg(k, .6, .85)); brain(f, 214, 136, 1.3); [ell(f, 44 + 34 * i, 142 + 8 * (i % 2), 19 + 3 * q, 19 + 3 * q, 'fat') for i in range(2)]; f.text(60, 188, '脂肪の細胞', 12.5, 'white', 'mm', chip=True); f.text(214, 188, '脳', 13, 'white', 'mm', chip=True); tag(f, '満腹の合図')
        n = 2 + round(6 * q); [f.circ(lerp(92, 180, (u * .5 + i / n) % 1), 138 + 8 * math.sin(i * 2.4), 5, 'purp', 'dark') for i in range(n)]
        f.rect(82, 232, 140, 312, 'wall'); g = lambda z: .22 + .6 * seg(z, .25, .45) * (1 - seg(z, .6, .85)); graph(f, 24, 234, 252, 312, [g], k); f.text(111, 330, '食べた日', 12.5, 'yel', 'mm', chip=True); f.text(206, 330, 'その後', 12.5, 'white', 'mm', chip=True) if k > .7 else None
    elif id == 'weight':
        f.rect(0, TOP, W, BOT, 'night'); k = seg(u, .8, 2.6); scale(f, 72, 132, -1.2 + 1.7 * k + .05 * br, 42); f.text(72, 194, '次の日の体重計', 13, 'white', 'mm', chip=True); big(f, 'ドーン', 72, 74, 'pink', 16) if k > .8 else None; f.text(204, 74, 'ふえた中身', 13.5, 'yel', 'mm', chip=True)
        for i, (h, c, s) in enumerate(((78, 'cyan', '水'), (44, 'white', '糖'), (30, 'sand', '食べ物の残り'), (22, 'fat', '脂肪'))):
            if u > 2 + .7 * i: y = 264 - sum((78, 44, 30, 22)[:i]); f.rect(166, y - h, 242, y, c, 'dark'); f.text(204, y - h / 2, s, 12, 'dark', 'mm')
        muscle(f, 72, 252, 78, 20 + 4 * k); f.text(72, 288, '筋肉に糖と水が入る', 12.5, 'white', 'mm', chip=True); f.text(204, 284, '割合はイメージ', 11.5, 'white', 'mm', chip=True) if u > 2 else None; cap(f, '一日の数字で、あわてない', y=326) if u > 5 else None
    elif id == 'truth':
        halves(f); f.text(67, 76, '好きなだけの日', 13.5, 'pink', 'mm', chip=True); f.text(203, 76, '計画した糖質の日', 13, 'yel', 'mm', chip=True); burger(f, 40, 130, .95); pizza(f, 96, 130, .9); cake(f, 67, 180, .95); onigiri(f, 178, 132, 1.1); bowl(f, 230, 130, .95, 'red'); cal(f, 203, 190, '計画', .85)
        if u > 1.4: f.text(67, 250, '？', 40, 'white', 'mm', 'dark')
        if u > 2.2: f.text(203, 246, '△', 34, 'yel', 'mm', 'dark')
        f.text(67, 296, '結果はまちまち', 13, 'white', 'mm', chip=True) if u > 1.8 else None; f.text(203, 296, '小さな研究で', 12.5, 'white', 'mm', chip=True) if u > 2.6 else None; f.text(203, 316, '代謝を保てた例', 12.5, 'yel', 'mm', chip=True) if u > 2.6 else None
    elif id == 'mind':
        halves(f, 'wall', 'night'); face(f, 67, 134, 34, 'ok'); face(f, 203, 134, 34, 'bad'); f.text(67, 76, '息ぬき', 14, 'yel', 'mm', chip=True); f.text(203, 76, '止まらない', 14, 'pink', 'mm', chip=True); cake(f, 67, 220, 1.3); [(burger, pizza, cake)[i % 3](f, 162 + 41 * (i % 3), 206 + 38 * (i // 3), .72) for i in range(min(6, int(1 + u * 1.3)))]; [f.line([(35 + 60 * q, 104), (29 + 72 * q, 96)], 'yel', 2) for q in (0, 1)]
        f.text(67, 280, 'また続けられる', 13.5, 'yel', 'mm', 'dark') if u > 1.6 else None; f.text(203, 296, '次の日も…', 13.5, 'pink', 'mm', 'dark') if u > 2.6 else None; cap(f, '自分に合うかは、人によってちがう', y=332, c='white', s=12.5) if u > 3.4 else None
    elif id == 'end':
        floor(f, 326); tips(f, u, [(lambda X, Y: cal(f, X, Y, '計画', .85), '日を決めて', 'おく'), (lambda X, Y: (onigiri(f, X - 14, Y, .9), bowl(f, X + 17, Y + 2, .7, 'red')), 'ごはん中心に', 'ふやす'), (lambda X, Y: arrow(f, X, Y, 0, 2.6), '次の食事で', 'もとに戻す')]); q = osc(u, 2.4); P = stand(f, 118, 326, 138, ((.05, .3 + 2 * q), (.08, .3 + 2 * q))); dumbbell(f, *P['hand'], .75); f.circ(*P['hand'], 5, 'skin', 'dark'); f.text(210, 236, 'さあ再開！', 14, 'yel', 'mm', 'dark')
    return finish(f, sc, u)

def synth(tl, path): score(tl, path, 48, 3, 1.4, 46, [('title', .3, 'ding'), ('eco', 1, 'up', 67, 3.6, 48), ('leptin', 1.9, 'up', 57, 1, 74), ('leptin', 3.6, 'up', 74, 1.2, 55), ('weight', .8, 'up', 45, 1.6, 65), ('weight', 2.4, 'thud'), ('truth', 1.4, 'blip', 62), ('truth', 2.2, 'blip', 69), ('mind', 1.6, 'ding'), ('mind', 2.6, 'blip', 55), *[('end', .3 + i, 'blip', 72 + 3 * i) for i in range(3)]])

if __name__ == '__main__': run(HERE, 'timeline_cheat.json', 'cheat_day', draw, synth)
