"""ドット絵科学解説ショートの部品集（人物の姿勢・体の中・食べ物・図・場面の型・音の型）。engine.py の上に載せて使う"""
from engine import *
PAL.update(night=(30, 40, 84), musc=(206, 66, 70), lmus=(232, 118, 112), fat=(250, 214, 120), liver=(150, 66, 56), stom=(236, 150, 140),
           kid=(176, 70, 72), wood=(150, 98, 56), sand=(228, 196, 140), leaf=(70, 140, 72), org=(240, 140, 60), purp=(150, 110, 200), track=(176, 84, 62), beer=(240, 180, 60))
MID = 212
beat = lambda t: max(0, math.sin(t * math.tau)) ** 3
osc = lambda u, w=2.4, p=0: .5 - .5 * math.cos(u * w + p)
sway = lambda u, w=2.4, p=0: math.sin(u * w + p)
rnd = lambda seed, n, m=2: np.random.RandomState(seed).rand(n, m)

# ------------------------------------------------ 人物
def figure(f, x, y, h, torso=0., legs=((0, 0), (0, 0)), arms=((0, .2), (0, .2)), neck=0., ground=None, flip=False, shirt='teal', pants='dgray', skin='skin',
           shoe='white', mouth=None, foot=1.45, eyes='open', far=True, near_arm=True):
    """横向きの人。(x,y)=腰。角度は真下が0・前が正（ラジアン）、torso は前への傾き。骨の長さは BODY で固定。legs/arms=(奥,手前)"""
    B, w, s = BODY, .062 * h, -1 if flip else 1; V = lambda p, a, L: (p[0] + math.sin(a) * L * h, p[1] + math.cos(a) * L * h)
    H = (0., 0.); L = []; A = []
    for a, b in legs: k = V(H, a, B['hip'] - B['knee']); n = V(k, b, B['knee'] - .04); L.append([H, k, n, V(n, b + foot, .075)])
    S = V(H, math.pi - torso, B['shoulder'] - B['hip'] - .02)
    for a, b in arms: e = V(S, a, B['upper']); A.append([S, e, V(e, b, B['fore'] + B['hand'] * .6)])
    dy = y if ground is None else ground - .03 * h - max(p[1] for P in L for p in P); M = lambda p: (x + s * p[0], dy + p[1])
    L = [[M(p) for p in P] for P in L]; A = [[M(p) for p in P] for P in A]; c, z = math.cos(torso), math.sin(torso); T = lambda a, b: M((a * h * c + b * h * z, a * h * z - b * h * c))
    def leg(P): f.limb(P[1:3], skin, .06 * h); f.limb(P[:2], pants, .088 * h); f.limb(P[2:], shoe, .035 * h)
    def arm(P): f.limb(P, skin, w * .86); f.limb(P[:2], shirt, w * 1.1); f.circ(*P[2], B['hand'] * h * .8, skin, 'dark')
    if far: leg(L[0]); arm(A[0])
    q = torso + neck; r = B['head'] / 2 * h; nb = T(.012, .3); hc = (nb[0] + s * (math.sin(q) * .105 + math.cos(q) * .012) * h, nb[1] + (-math.cos(q) * .105 + math.sin(q) * .012) * h)
    f.limb([T(.01, .26), (lerp(nb[0], hc[0], .5), lerp(nb[1], hc[1], .5))], 'dskin', .05 * h)
    f.poly([T(-.07, -.03), T(.065, -.03), T(.075, .12), T(.085, .22), T(.045, .29), T(-.05, .29), T(-.085, .2)], shirt, 'dark')
    f.circ(*hc, r, skin, 'dark'); d = math.degrees(q); a0, a1 = 150 + d, 335 + d; a0, a1 = (180 - a1, 180 - a0) if flip else (a0, a1)
    f.d.chord([round(hc[0] - r), round(hc[1] - r), round(hc[0] + r), round(hc[1] + r)], a0, a1, PAL['brown'], PAL['dark'])
    P = lambda a, b: (hc[0] + s * (a * math.cos(q) + b * math.sin(q)) * r, hc[1] + (a * math.sin(q) - b * math.cos(q)) * r); e = max(1, h / 130); ex, ey = P(.5, -.05)
    if eyes == 'open': f.rect(ex - e / 2, ey - e * .8, ex + e / 2, ey + e * .8, 'dark')
    else: f.line([P(.35, -.05), P(.65, -.05)], 'dark')
    f.line([P(.5, -.55), P(.8, -.5 if mouth != 'sad' else -.66)], 'dred', 2 * e if mouth == 'open' else e)
    leg(L[1])
    if near_arm: arm(A[1])
    return dict(head=hc, chest=T(.03, .2), belly=T(.02, .06), sh=T(0, .275), legs=L, arms=A, hand=A[1][2], hand2=A[0][2], T=T)

def stand(f, x, fy, h, arms=((-.1, .15), (.05, .3)), **k): return figure(f, x, 0, h, 0., ((.03, -.03), (-.03, -.05)), arms, ground=fy, **k)

def face(f, x, y, r, mood='ok', skin='skin', hair='brown'):
    f.circ(x, y, r, skin, 'dark'); f.d.chord([round(x - r), round(y - r), round(x + r), round(y + r)], 190, 350, PAL[hair], PAL['dark']); e = max(1, r / 9)
    for q in (-1, 1):
        if mood in ('ok', 'wow'): f.rect(x + q * r * .38 - e, y + r * .02, x + q * r * .38 + e, y + r * .02 + e * 2.4, 'dark')
        else: f.line([(x + q * r * .38 - 2.4 * e, y + r * .12), (x + q * r * .38 + 2.4 * e, y + r * .12)], 'dark', e)
    m = y + r * .56
    if mood == 'wow': f.circ(x, m, r * .16, 'dred')
    elif mood in ('bad', 'tired'): f.line([(x - 3 * e, m), (x + 3 * e, m)], 'dred', e)
    else: f.line([(x - 3 * e, m - e), (x, m + e), (x + 3 * e, m - e)], 'dred', e)

# ------------------------------------------------ 体の中
def cell(f, x, y, r, c='teal', eyes='open', o='dark'):
    f.circ(x, y, r, c, o); e = max(1, r / 7)
    for q in (-1, 1):
        if eyes == 'open': f.rect(x + q * r * .38 - e / 2, y - r * .2, x + q * r * .38 + e / 2, y - r * .2 + e * 1.8, 'dark')
        else: f.line([(x + q * r * .38 - e * 1.5, y), (x + q * r * .38 + e * 1.5, y)], 'dark')

def icon(f, x, y, r, c='red'):
    P = [(x + r * 1.05 * math.sin(a) ** 3, y - r * (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)) / 16) for a in np.arange(40) / 40 * math.tau]
    f.poly(P, c, 'dark'); f.rect(x - r * .55, y - r * .45, x - r * .3, y - r * .2, 'white')

def ell(f, x, y, a, b, c, o='dark'): f.d.ellipse([round(x - a), round(y - b), round(x + a), round(y + b)], PAL[c] if c else None, PAL[o] if o else None)

def rrect(f, x0, y0, x1, y1, r, c, o='dark'): f.d.rounded_rectangle([round(x0), round(y0), round(x1), round(y1)], r, PAL[c], PAL[o] if o else None)

def muscle(f, x, y, w, h, c='musc', n=5, bulge=0.):
    """横に長い筋肉（両端が腱）"""
    P = [(x + w * k / 20 - w / 2, h * (.32 + (.68 + bulge) * math.sin(math.pi * k / 20) ** .8)) for k in range(21)]
    f.limb([(x - w / 2 - 14, y), (x + w / 2 + 14, y)], 'tendon', max(4, h * .4)); f.poly([(a, y - b) for a, b in P] + [(a, y + b) for a, b in P[::-1]], c, 'dark')
    for j in range(1, n): q = j / n * 2 - 1; f.line([(a, y + b * q) for a, b in P[1:-1]], 'dred' if c == 'musc' else 'dpink')

def vessel(f, x0, x1, y, w, u, n=8, v=40, c='red', bg='dpink', seed=1):
    f.rect(x0, y - w - 2, x1, y + w + 2, 'dark'); f.rect(x0, y - w, x1, y + w, bg)
    for a, b in rnd(seed, n): f.circ(x0 + 3 + (a * (x1 - x0) + u * v) % max(1, x1 - x0 - 6), y + (b * 2 - 1) * max(0, w - 4), 3, c, 'dred' if c == 'red' else 'dark')

def mito(f, x, y, s=1., on=0.):
    """ミトコンドリア（燃やす工場）"""
    ell(f, x, y, 26 * s, 14 * s, 'org'); f.line([(x - 18 * s + 4 * s * i, y + (6 if i % 2 else -6) * s) for i in range(10)], 'dred', 2)
    if on: flame(f, x, y - 15 * s, 9 * s * on)

def flame(f, x, y, r):
    f.poly([(x - r * .7, y), (x - r * .5, y - r), (x - r * .1, y - r * .7), (x + r * .1, y - r * 1.7), (x + r * .6, y - r * .8), (x + r * .7, y)], 'red', 'dark'); f.poly([(x - r * .35, y), (x, y - r), (x + r * .35, y)], 'yel')

def stomach(f, x, y, s=1., c='stom'):
    f.limb([(x - 10 * s, y - 40 * s), (x - 8 * s, y - 22 * s)], c, 10 * s); ell(f, x, y, 30 * s, 24 * s, c); f.limb([(x + 26 * s, y + 8 * s), (x + 40 * s, y + 18 * s)], c, 9 * s); ell(f, x, y, 28 * s, 22 * s, c, None)

def gut(f, x, y, s=1., n=4, c='lmus'):
    P = []
    for i in range(n): q = 1 if i % 2 == 0 else -1; P += [(x - q * 30 * s, y + i * 13 * s), (x + q * 30 * s, y + i * 13 * s)]
    f.limb(P, c, 9 * s)

def liver(f, x, y, s=1.): f.poly([(x - 38 * s, y - 14 * s), (x - 10 * s, y - 24 * s), (x + 36 * s, y - 18 * s), (x + 40 * s, y - 6 * s), (x + 8 * s, y + 6 * s), (x - 16 * s, y + 22 * s), (x - 36 * s, y + 16 * s)], 'liver', 'dark')

def kidney(f, x, y, s=1., q=1): ell(f, x, y, 15 * s, 23 * s, 'kid'); ell(f, x + q * 13 * s, y, 8 * s, 9 * s, 'stom')

def brain(f, x, y, s=1., c='stom'):
    for a, b, r in ((-16, 2, 13), (-6, -9, 14), (9, -9, 14), (18, 2, 12), (6, 7, 13), (-6, 8, 12)): f.circ(x + a * s, y + b * s, r * s + 1, 'dark')
    for a, b, r in ((-16, 2, 13), (-6, -9, 14), (9, -9, 14), (18, 2, 12), (6, 7, 13), (-6, 8, 12)): f.circ(x + a * s, y + b * s, r * s, c)
    for P in (((-20, 0), (-12, -4), (-8, 3)), ((-6, -16), (0, -8), (-2, 0)), ((8, -14), (10, -4), (18, -4)), ((2, 8), (10, 4), (16, 9))): f.line([(x + a * s, y + b * s) for a, b in P], 'dpink', 2)

def chain(f, x, y, n, s=1., c='yel', u=0., wave=3): f.line([(x + 9 * s * i, y + wave * s * math.sin(i * 1.3 + u * 2)) for i in range(n)], 'dark', 2); [f.circ(x + 9 * s * i, y + wave * s * math.sin(i * 1.3 + u * 2), 4.5 * s, c if isinstance(c, str) else c[i % len(c)], 'dark') for i in range(n)]

# ------------------------------------------------ 物
def sun(f, x, y, r, u=0.): f.circ(x, y, r, 'yel'); [f.line([(x + math.cos(a) * (r + 3), y + math.sin(a) * (r + 3)), (x + math.cos(a) * (r + 8), y + math.sin(a) * (r + 8))], 'yel', 2) for a in np.arange(8) * .785 + u * .5]
def moon(f, x, y, r, sky='night'): f.circ(x, y, r, 'yel'); f.circ(x + r * .45, y - r * .25, r * .85, sky)
def cup(f, x, y, s=1., c='brown', u=0.):
    f.d.arc([round(x + 10 * s), round(y - 9 * s), round(x + 28 * s), round(y + 9 * s)], 270, 90, PAL['white'], max(2, round(4 * s))); f.poly([(x - 18 * s, y - 14 * s), (x + 18 * s, y - 14 * s), (x + 13 * s, y + 16 * s), (x - 13 * s, y + 16 * s)], 'white', 'dark'); ell(f, x, y - 14 * s, 18 * s, 4 * s, c)
    [f.line([(x - 7 * s + 14 * s * i + 2 * math.sin(u * 4 + j), y - 22 * s - 4 * s * j) for j in range(4)], 'gray') for i in (0, 1)]
def shaker(f, x, y, s=1., level=.7, c='beige'): f.poly([(x - 11 * s, y - 20 * s), (x + 11 * s, y - 20 * s), (x + 9 * s, y + 20 * s), (x - 9 * s, y + 20 * s)], 'white', 'dark'); t = 38 * s * level; f.rect(x - 8 * s, y + 18 * s - t, x + 8 * s, y + 18 * s, c); f.rect(x - 12 * s, y - 27 * s, x + 12 * s, y - 20 * s, 'red', 'dark')
def bottle(f, x, y, s=1., level=.8): f.rect(x - 4 * s, y - 26 * s, x + 4 * s, y - 20 * s, 'blue', 'dark'); rrect(f, x - 9 * s, y - 20 * s, x + 9 * s, y + 20 * s, 3, 'white'); f.rect(x - 7 * s, y + 18 * s - 34 * s * level, x + 7 * s, y + 18 * s, 'cyan')
def beer(f, x, y, s=1., level=1., u=0.):
    f.d.arc([round(x + 8 * s), round(y - 12 * s), round(x + 26 * s), round(y + 12 * s)], 270, 90, PAL['white'], max(2, round(4 * s))); f.rect(x - 14 * s, y - 20 * s, x + 14 * s, y + 20 * s, 'gray', 'dark'); t = 36 * s * level; f.rect(x - 11 * s, y + 18 * s - t, x + 11 * s, y + 18 * s, 'beer')
    if level > .2: f.rect(x - 13 * s, y + 13 * s - t, x + 13 * s, y + 20 * s - t, 'white'); [f.circ(x - 7 * s + 7 * s * i, y + 14 * s - (u * 14 + i * 9) % max(1, t - 8 * s), 1, 'white') for i in range(3)]
def chicken(f, x, y, s=1.): f.poly([(x - 30 * s, y + 2 * s), (x - 20 * s, y - 13 * s), (x + 4 * s, y - 16 * s), (x + 26 * s, y - 6 * s), (x + 30 * s, y + 8 * s), (x + 6 * s, y + 13 * s), (x - 20 * s, y + 12 * s)], 'sand', 'dark'); [f.line([(x - 14 * s + 13 * s * i, y - 9 * s), (x - 20 * s + 13 * s * i, y + 6 * s)], 'wood', 2) for i in range(4)]
def bowl(f, x, y, s=1., c='white', food='white'): ell(f, x, y - 3 * s, 21 * s, 13 * s, food); f.poly([(x - 23 * s, y), (x + 23 * s, y), (x + 13 * s, y + 18 * s), (x - 13 * s, y + 18 * s)], c, 'dark')
def fish(f, x, y, s=1., c='org'): ell(f, x, y, 20 * s, 9 * s, c); f.poly([(x + 17 * s, y), (x + 29 * s, y - 9 * s), (x + 29 * s, y + 9 * s)], c, 'dark'); f.circ(x - 11 * s, y - 2 * s, max(1, 1.6 * s), 'dark')
def mushroom(f, x, y, s=1.): f.rect(x - 5 * s, y, x + 5 * s, y + 14 * s, 'beige', 'dark'); f.d.chord([round(x - 16 * s), round(y - 14 * s), round(x + 16 * s), round(y + 12 * s)], 180, 360, PAL['wood'], PAL['dark'])
def onigiri(f, x, y, s=1.): f.poly([(x, y - 17 * s), (x + 18 * s, y + 13 * s), (x - 18 * s, y + 13 * s)], 'white', 'dark'); f.rect(x - 7 * s, y + 1 * s, x + 7 * s, y + 13 * s, 'dark')
def banana(f, x, y, s=1.): f.limb([(x - 18 * s, y - 8 * s), (x - 9 * s, y + 5 * s), (x + 6 * s, y + 8 * s), (x + 19 * s, y - 1 * s)], 'yel', 8 * s); f.rect(x - 21 * s, y - 13 * s, x - 17 * s, y - 8 * s, 'brown')
def salt(f, x, y, s=1., u=0., pour=True):
    f.poly([(x - 9 * s, y - 14 * s), (x + 9 * s, y - 14 * s), (x + 11 * s, y + 14 * s), (x - 11 * s, y + 14 * s)], 'white', 'dark'); f.rect(x - 9 * s, y - 20 * s, x + 9 * s, y - 14 * s, 'gray', 'dark'); f.text(x, y, '塩', 11 * s, 'dark', 'mm')
def dumbbell(f, x, y, s=1.):
    f.rect(x - 14 * s, y - 2 * s, x + 14 * s, y + 2 * s, 'gray', 'dark')
    for q in (-1, 1): f.rect(x + q * 17 * s - 4 * s, y - 11 * s, x + q * 17 * s + 4 * s, y + 11 * s, 'dgray', 'dark')
def plate(f, x, y, r=17): f.circ(x, y, r, 'dgray', 'dark'); f.circ(x, y, r * .72, None, 'gray'); f.circ(x, y, 3, 'gray', 'dark')
def bed(f, x0, x1, y, blanket='blue', eyes='shut'):
    f.rect(x0, y, x1, y + 8, 'wood', 'dark'); [f.rect(x, y + 8, x + 5, y + 20, 'brown') for x in (x0 + 2, x1 - 7)]; f.rect(x0 + 2, y - 10, x1 - 2, y, 'white', 'dark'); rrect(f, x0 + 4, y - 19, x0 + 26, y - 9, 3, 'beige')
    f.circ(x0 + 18, y - 23, 10, 'skin', 'dark'); f.d.chord([x0 + 8, y - 33, x0 + 28, y - 13], 110, 260, PAL['brown'], PAL['dark']); f.line([(x0 + 19, y - 25), (x0 + 23, y - 25)], 'dark'); f.poly([(x0 + 29, y - 10), (x0 + 32, y - 24), (x1 - 8, y - 21), (x1 - 2, y - 9)], blanket, 'dark')
def drop(f, x, y, r, c='cyan'): f.poly([(x, y - r * 1.7), (x + r * .85, y - r * .2), (x, y), (x - r * .85, y - r * .2)], c); f.circ(x, y, r, c)
def virus(f, x, y, r, u=0., c='purp'): [f.line([(x, y), (x + math.cos(a) * r * 1.5, y + math.sin(a) * r * 1.5)], 'dark', 2) or f.circ(x + math.cos(a) * r * 1.5, y + math.sin(a) * r * 1.5, max(1, r * .2), 'pink') for a in np.arange(8) * .785 + u]; cell(f, x, y, r, c)
def pack(f, x, y, s=1., c='purp'): rrect(f, x - 13 * s, y - 18 * s, x + 13 * s, y + 18 * s, 3, c); f.rect(x - 13 * s, y - 18 * s, x + 13 * s, y - 13 * s, 'white', 'dark'); f.rect(x - 9 * s, y - 6 * s, x + 9 * s, y + 8 * s, 'white')
def clock(f, x, y, r, k): f.circ(x, y, r, 'white', 'dark'); [f.line([(x + math.sin(a) * r * .8, y - math.cos(a) * r * .8), (x + math.sin(a) * r * .92, y - math.cos(a) * r * .92)], 'dark') for a in np.arange(12) / 12 * math.tau]; [f.line([(x, y), (x + math.sin(q) * r * l, y - math.cos(q) * r * l)], c, 2) for q, l, c in ((k * math.tau, .72, 'dark'), (k * math.tau / 12, .48, 'red'))]
def cal(f, x, y, txt, s=1.): f.rect(x - 32 * s, y - 28 * s, x + 32 * s, y + 28 * s, 'white', 'dark'); f.rect(x - 32 * s, y - 28 * s, x + 32 * s, y - 17 * s, 'red', 'dark'); txt and f.text(x, y + 6 * s, txt, 17 * s, 'dark', 'mm')

# ------------------------------------------------ 図
def arrow(f, x, y, d=0, s=1., c='yel'):
    """d: 0右 1下 2左 3上"""
    a = d * math.pi / 2; R = lambda p, q: (x + (p * math.cos(a) - q * math.sin(a)) * s, y + (p * math.sin(a) + q * math.cos(a)) * s); f.poly([R(-6, -7), R(6, 0), R(-6, 7)], c, 'dark')
def tank(f, x, y, w, h, k, c='yel', o='white'):
    """たての目盛り。(x,y)=下の中央、k=0〜1"""
    f.rect(x - w / 2 - 2, y - h - 2, x + w / 2 + 2, y + 2, 'dark', o); t = h * clamp(k)
    if t > 1: f.rect(x - w / 2, y - t, x + w / 2, y, c)
    [f.line([(x - w / 2, y - h * i / 4), (x - w / 2 + 5, y - h * i / 4)], o) for i in (1, 2, 3)]
def graph(f, x0, y0, x1, y1, fns, p, cs=('yel', 'white', 'cyan'), w=3):
    """軸つきのグラフ。fns=[k→0〜1]、p=どこまで描くか"""
    for fn, c in zip(fns, cs):
        P = [(lerp(x0, x1, k), lerp(y1, y0, clamp(fn(k)))) for k in np.linspace(0, max(.02, clamp(p)), max(2, int(60 * p)))]; f.line(P, 'dark', w + 2); f.line(P, c, w); f.circ(*P[-1], 4, c, 'dark')
    f.line([(x0, y0 - 6), (x0, y1), (x1 + 4, y1)], 'white', 2)
def split(f, top='wall', bot='night'): f.rect(0, TOP, W, MID, top); f.rect(0, MID, W, BOT, bot); f.rect(0, MID - 1, W, MID + 1, 'yel')
def halves(f, l='night', r='night', y1=BOT): f.rect(0, TOP, 134, y1, l); f.rect(136, TOP, W, y1, r); f.rect(134, TOP, 136, y1, 'yel')
def tag(f, t, x=10, y=68, c='white', a='la', s=12.5): f.text(x, y, t, s, c, a, chip=True)
def cap(f, t, x=135, y=334, c='yel', s=13.5): f.text(x, y, t, s, c, 'mm', chip=True)
def big(f, t, x, y, c='yel', s=16): f.text(x, y, t, s, c, 'mm', 'dark')
def floor(f, y, c='wood'): f.rect(0, y, W, BOT if y < BOT else H, c); f.line([(0, y), (W, y)], 'dark')
def track(f, y, u, c='track', b=BOT): f.rect(0, y, W, b, c); [f.rect((i * 54 - u * 120) % 324 - 40, y + 10, (i * 54 - u * 120) % 324 - 14, y + 12, 'white') for i in range(6)]

# ------------------------------------------------ 場面の型
def title(f, sc, u):
    a, b = sc['lines']; za, zb = min(32, 250 / len(a)), min(35, 250 / len(b))
    f.text(W / 2, 52 - 8 * (1 - seg(u, 0, .25)), a, za, 'white', 'mm', 'dark'); f.text(W / 2, 96 - 8 * (1 - seg(u, .1, .35)), b, zb, 'yel', 'mm', 'dark')
    if u > .5: f.text(W / 2, 144, sc['sub'], min(16, 230 / len(sc['sub'])), 'white', 'mm', chip=True)
    return f
def tips(f, u, items, gap=1.):
    """締めの3枚。items=[(描く関数(X,Y), 一行目, 二行目)]"""
    for i, (fn, a, b) in enumerate(items):
        if u < .3 + gap * i: continue
        x = (6, 95, 184)[i]; f.rect(x, 64, x + 80, 172, 'night', 'gray'); fn(x + 40, 104); f.text(x + 40, 147, a, min(12.5, 74 / len(a)), 'white', 'mm'); f.text(x + 40, 163, b, min(13, 74 / len(b)), 'yel', 'mm')
def finish(f, sc, u):
    bands(f, sc, u)
    if 'warn' in sc and u > .6: f.rect(10, 424, W - 10, 452, 'dred', 'yel'); f.text(W / 2, 438, sc['warn'], min(13, 236 / len(sc['warn'])), 'white', 'mm')
    return f

# ------------------------------------------------ 音の型
CH = [[(0, (12, 16, 19)), (-3, (9, 12, 16)), (5, (9, 12, 17)), (7, (11, 14, 19))], [(0, (12, 15, 19)), (-4, (8, 12, 15)), (3, (10, 15, 19)), (-2, (10, 14, 17))],
      [(5, (9, 12, 17)), (7, (11, 14, 19)), (4, (11, 14, 16)), (-3, (9, 12, 16))], [(0, (12, 16, 19)), (4, (11, 16, 19)), (5, (12, 17, 21)), (5, (12, 17, 20))]]
ME = [[[28, 0, 31, 28, 0, 24, 28, 0], [28, 0, 24, 0, 21, 24, 28, 0], [29, 0, 28, 24, 0, 21, 24, 0], [26, 0, 23, 26, 0, 31, 29, 26]], [[27, 0, 31, 0, 34, 31, 27, 0], [27, 24, 0, 27, 0, 32, 31, 0], [31, 0, 27, 31, 0, 34, 0, 31], [29, 0, 26, 29, 0, 26, 22, 0]],
      [[24, 29, 0, 33, 0, 31, 29, 0], [26, 31, 0, 35, 0, 33, 31, 0], [28, 0, 31, 35, 0, 31, 28, 0], [28, 0, 24, 0, 21, 24, 28, 0]], [[31, 0, 28, 0, 24, 28, 31, 0], [31, 28, 0, 23, 0, 28, 31, 0], [33, 0, 29, 33, 0, 36, 33, 0], [32, 0, 29, 32, 0, 36, 32, 29]]]
def score(tl, path, root=48, prog=0, bar=1.6, seed=5, ev=()):
    """曲と効果音。ev=[(場面id, 秒, 種類, ...)]  種類: up(音,長さ,終わり) blip(音) ding thud noise(長さ,速さ) beat(終わり,間隔)"""
    s = Synth(tl['duration'], seed); at = {c['id']: c['start'] for c in tl['scenes']}
    s.bgm(lambda t: [(root + r, tuple(root + c for c in C)) for r, C in CH[prog]], lambda t: [[root + 2 + m - 2 if m else 0 for m in b] for b in ME[prog]], bar=bar); s.scene_sfx(tl['scenes'])
    for id, t, k, *a in ev:
        t += at[id]
        if k == 'up': s.add(t, s.tone(a[0], a[1], .5, dec=.8 / a[1], end=a[2]), .07)
        elif k == 'blip': s.add(t, s.tone(a[0], .2, .25, dec=11), .11)
        elif k == 'ding': s.add(t, s.tone(84, .3, .125, dec=8), .1); s.add(t + .12, s.tone(88, .4, .125, dec=7), .1)
        elif k == 'thud': s.add(t, s.tone(43, .35, kind='tri', dec=8, end=28), .4)
        elif k == 'noise': s.add(t, s.noise(a[0], a[1], 5), .07)
        elif k == 'beat':
            q = t
            while q < at[id] + a[0]: s.add(q, s.tone(38, .13, kind='tri', dec=16, end=28), .3); s.add(q + .14, s.tone(42, .1, kind='tri', dec=20, end=32), .2); q += a[1]
    for i, m in enumerate((0, 4 if prog != 1 else 3, 7, 12, 16 if prog != 1 else 15, 19)): s.add(tl['duration'] - 1.6 + .05 * i, s.tone(root + 12 + m, 1.4, .25, dec=2.6), .07)
    s.save(path)
