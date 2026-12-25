"""ドット絵科学解説ショートの共通部品（描画・文字の自動検査・チップ音・書き出し）

各作品のスクリプトは draw(sc, t, u, fonts) と synth(tl, path) を用意して run() を呼ぶ。
"""
import argparse, json, math, multiprocessing, os, re, subprocess, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont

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
        s.texts, s.fonts, s.notes = [], fonts, []        # notes=絵の検査で見つけた問題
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
        for m in s.notes: check(m)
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

def label(f, x, y, t, tip=None, c='yel', anchor='la', frm=None, size=12.5):
    if tip:
        f.line([frm, tip], 'dark', 3); f.line([frm, tip], c); f.circ(*tip, 2, c, 'dark')
    f.text(x, y, t, size, c, anchor, chip=True)

# 人物の比率（身長=1）。成人の体の計測でよく使われる値。頭だけは顔が読めるよう少し大きい
BODY = dict(shoulder=.815, hip=.52, knee=.27, upper=.186, fore=.146, hand=.045, head=.15, half=.112, hiph=.082)

def human(f, x, fy, h, hands=(None, None), shirt='teal', shade='dteal', pants='dgray', look=0, hat=None, apron=None, bob=0., legs=True, mouth=None):
    """正面の人。骨の長さは身長hから決まり、伸び縮みしない。hands=手先の目標（届かなければ検査に記録）"""
    Y = lambda k: fy - k * h; sy, B = Y(BODY['shoulder']) + bob, BODY; a, b = B['upper'] * h, (B['fore'] + B['hand'] * .6) * h; w = .062 * h
    if legs:
        for q in (-1, 1):
            f.limb([(x + q * .05 * h, Y(B['hip'])), (x + q * .055 * h, Y(B['knee'])), (x + q * .058 * h, Y(.04))], pants, .088 * h)
            f.poly([(x + q * .058 * h - .04 * h, Y(.045)), (x + q * .058 * h + .04 * h, Y(.045)), (x + q * .058 * h + (.04 + .02 * (q > 0)) * h, Y(0)), (x + q * .058 * h - (.04 + .02 * (q < 0)) * h, Y(0))], 'brown', 'dark')
    f.rect(x - .028 * h, Y(.87) + bob, x + .028 * h, sy + 2, 'dskin')
    f.poly([(x - B['half'] * h, sy), (x + B['half'] * h, sy), (x + .095 * h, Y(.62)), (x + B['hiph'] * h, Y(.48)), (x - B['hiph'] * h, Y(.48)), (x - .095 * h, Y(.62))], shirt, 'dark')
    if apron: f.poly([(x - .06 * h, sy + .05 * h), (x + .06 * h, sy + .05 * h), (x + .088 * h, Y(.62)), (x + .088 * h, Y(.40)), (x - .088 * h, Y(.40)), (x - .088 * h, Y(.62))], apron, 'dark')
    r = B['head'] / 2 * h; hx, hy = x + look * .012 * h, Y(1) + r + bob; f.circ(hx, hy, r, 'skin', 'dark'); R = lambda v: round(v)
    f.d.chord([R(hx - r), R(hy - r), R(hx + r), R(hy + r)], 190, 350, PAL[hat or 'brown'], PAL['dark'])
    if hat: f.rect(hx - r - 1, hy - .3 * r, hx + r + 1, hy - .08 * r, hat, 'dark')
    e = max(1, h / 130)
    for q in (-1, 1): f.rect(hx + (q * .36 + look * .22) * r - e / 2, hy + .12 * r, hx + (q * .36 + look * .22) * r + e / 2, hy + .12 * r + 1.6 * e, 'dark')
    mx, my = hx + look * .22 * r, hy + .56 * r
    if mouth == 'sad': f.line([(mx - 3 * e, my + 2 * e), (mx, my), (mx + 3 * e, my + 2 * e)], 'dred', e)
    elif mouth == 'open': f.circ(mx, my, 2.2 * e, 'dred')
    else: f.line([(mx - 2.5 * e, my), (mx, my + 1.4 * e), (mx + 2.5 * e, my)], 'dred', e)
    out = []
    for q, T in zip((-1, 1), hands):
        S = (x + q * (B['half'] * h - w * .35), sy + w * .5); T = T or (S[0] + q * .035 * h, S[1] + (a + b) * .985)
        d = math.dist(S, T); far = d / (a + b)
        if far > 1.001: f.notes.append(f'比率: 手が腕の長さの{far:.2f}倍の位置にある')
        d2 = clamp(d, abs(a - b) + .5, (a + b) * .999); ux, uy = ((T[0] - S[0]) / max(d, .01), (T[1] - S[1]) / max(d, .01)); T = (S[0] + ux * d2, S[1] + uy * d2)
        k = (a * a - b * b + d2 * d2) / (2 * d2); m = math.sqrt(max(0, a * a - k * k)); c1, c2 = [(S[0] + ux * k - v * uy * m, S[1] + uy * k + v * ux * m) for v in (1, -1)]
        E = max((c1, c2), key=lambda p: p[1] + q * (p[0] - x) * 2)            # ひじは体の外側へ曲がる
        out.append((S, E, T))
    for S, E, T in out:
        f.limb([S, E, T], 'skin', w * .86); f.limb([S, E], shirt, w * 1.15); f.circ(*T, B['hand'] * h * .8, 'skin', 'dark')
    return (hx, hy, r), out


def runner(f, x, fy, h, ph, shirt='teal', shade='dteal', pants='dgray', skin='skin', mouth='open', hop=.02, amp=1.):
    """右向きに走る人。骨の長さは BODY の比率で固定し、関節の角度だけを動かす。戻り値は胸の位置と関節"""
    B, v = BODY, lambda p, a, L: (p[0] + math.sin(a) * L * h, p[1] + math.cos(a) * L * h); w = .062 * h; lean = .1 * amp; J = {}
    hip = (x, 0.)
    for n, p in (('far', ph + math.pi), ('near', ph)):
        th = (.12 + .6 * math.sin(p)) * amp; kn = v(hip, th, B['hip'] - B['knee']); sh = th - (.22 + 1.15 * max(0, math.cos(p))) * amp; an = v(kn, sh, B['knee'] - .04)
        J[n] = [hip, kn, an, v(an, sh + 1.35, .075)]
    dy = fy - .03 * h - hop * h * amp * abs(math.sin(ph)) - max(q[1] for n in J for q in J[n][2:]); mv = lambda p: (p[0], p[1] + dy)
    J = {n: [mv(q) for q in P] for n, P in J.items()}; hip = mv(hip); S = v(hip, math.pi - lean, B['shoulder'] - B['hip'] - .02); A = {}
    for n, p in (('far', ph), ('near', ph + math.pi)):
        up = -.15 + .75 * amp * math.sin(p); E = v(S, up, B['upper']); A[n] = [S, E, v(E, up + 1.55 * amp, B['fore'] + B['hand'] * .6)]
    def leg(P): f.limb(P[1:3], skin, .06 * h); f.limb(P[:2], pants, .088 * h); f.limb(P[2:], 'white', .035 * h)
    def arm(P): f.limb(P, skin, w * .86); f.limb(P[:2], shirt, w * 1.1); f.circ(*P[2], B['hand'] * h * .8, skin, 'dark')
    leg(J['far']); arm(A['far']); c, s_ = math.cos(lean), math.sin(lean); T = lambda a, b: (hip[0] + a * h * c + b * h * s_, hip[1] + a * h * s_ - b * h * c)
    f.limb([T(.01, .27), T(.012, .345)], 'dskin', .05 * h)
    f.poly([T(-.07, -.03), T(.065, -.03), T(.075, .12), T(.085, .22), T(.045, .29), T(-.05, .29), T(-.085, .2)], shirt, 'dark')
    r = B['head'] / 2 * h; hx, hy = T(.025, 1 - B['hip'] - B['head'] / 2 - .02); f.circ(hx, hy, r, skin, 'dark'); R = round
    f.d.chord([R(hx - r), R(hy - r), R(hx + r), R(hy + r)], 150, 335, PAL['brown'], PAL['dark']); e = max(1, h / 130)
    f.rect(hx + .5 * r - e / 2, hy, hx + .5 * r + e / 2, hy + 1.6 * e, 'dark'); f.line([(hx + .5 * r, hy + .55 * r), (hx + .82 * r, hy + .5 * r)], 'dred', 2 * e if mouth == 'open' else e)
    leg(J['near']); chest = T(.03, .2); return chest, J, A, lambda: arm(A['near'])

def bands(f, sc, u):
    f.rect(0, 0, W, TOP - 1, 'dark'); f.rect(0, BOT, W, H, 'dark')
    f.rect(0, TOP - 1, W, TOP + 1, 'yel'); f.rect(0, BOT - 1, W, BOT + 1, 'yel')
    for i, l in enumerate(sc['top']):
        if u > .1 + .25 * i: f.text(14, 11 + 22 * i, l, 14, 'beige')
    k = 3 if u < .08 else 0
    f.text(14, 366 + k, sc['term'], 20, 'yel')
    if u > .3: f.text(14, 398, sc['desc'], 13.5, 'white')


def card(sc, u, fonts):
    f = Frame('dark', fonts)
    for y in (168, 292):
        for i, x in enumerate((83, 135, 187)): f.circ(x, y, 4, 'yel' if int(u * 5) % 3 == i else 'amb')
    if u > .06: f.text(W / 2, 230, sc['text'], 24, 'white', 'mm')
    return f


class Synth:
    def __init__(s, dur, seed=3):
        s.sr, s.dur = 44100, dur; s.n = int(s.sr * dur); s.mix = np.zeros(s.n + s.sr); s.rng = np.random.RandomState(seed)
    def add(s, t, w, v):
        i = int(t * s.sr)
        if 0 <= i < s.n: s.mix[i:i + len(w)] += (w * v)[:len(s.mix) - i]
    def tone(s, m, d, duty=.25, kind='sq', dec=4., end=None):
        hz = lambda m: 440 * 2 ** ((m - 69) / 12)
        x = np.arange(int(d * s.sr)) / s.sr; fr = hz(m) if end is None else hz(m) * (hz(end) / hz(m)) ** (x / d)
        ph = np.cumsum(np.broadcast_to(fr, x.shape)) / s.sr % 1
        w = np.where(ph < duty, 1., -1.) + (1 - 2 * duty) if kind == 'sq' else 4 * np.abs(ph - .5) - 1
        return w * np.exp(-dec * x) * np.minimum(1, x / .003) * np.minimum(1, (d - x) / .008)
    def noise(s, d, dec, hold=1):
        k = int(d * s.sr); w = np.repeat(s.rng.uniform(-1, 1, k // hold + 1), hold)[:k]
        return w * np.exp(-dec * np.arange(k) / s.sr)
    def bgm(s, chords, melody, bar=1.6, mute=(), stop=1.6, lead_from=1.6):
        """chords(t)→4和音, melody(t)→4小節×8音。mute の時刻から0.4秒は伴奏を止める"""
        for b in range(int(s.dur / bar) + 1):
            t0 = b * bar; root, ch = chords(t0)[b % 4]; st = bar / 8
            for i in range(8):
                t = t0 + i * st
                if any(h - .05 <= t < h + .4 for h in mute) or t > s.dur - stop: continue
                s.add(t, s.tone(root + 12 * (i % 2), .14 if i % 2 else .34, kind='tri', dec=8 if i % 2 else 3), .17 if i % 2 else .30)
                for j in range(2): s.add(t + j * st / 2, s.tone(ch[(i * 2 + j) % 3], .09, .125, dec=16), .055)
                m = melody(t0)[b % 4][i]
                if m and t0 >= lead_from: s.add(t, s.tone(m, .26, .25, dec=6), .085)
                s.add(t, s.noise(.04, 90), .05 if i % 2 else .03)
                if i % 4 == 0: s.add(t, s.tone(45, .13, kind='tri', dec=16, end=26), .42)
                if i % 4 == 2: s.add(t, s.noise(.12, 32, 3), .11)
    def scene_sfx(s, scenes):
        for sc in scenes:
            t0 = sc['start']
            if sc['id'] == 'card': s.add(t0, s.tone(60, .28, .5, dec=5, end=79), .12); s.add(t0 + .28, s.tone(84, .3, .125, dec=8), .10)
            elif t0 > 0: [s.add(t0 + .07 * k, s.tone(m, .12, .25, dec=14), .09) for k, m in enumerate((72, 76, 79))]
    def save(s, path):
        """RMS -20.8dB にそろえ、0.5を超えた山だけを丸める"""
        m = s.mix[:s.n]; k = int(.25 * s.sr); m[-k:] *= np.linspace(1, 0, k)
        for _ in range(6):
            m = m * 10 ** (-20.8 / 20) / np.sqrt(np.mean(m ** 2)); over = np.maximum(np.abs(m) - .5, 0)
            m = np.sign(m) * (np.minimum(np.abs(m), .5) + .22 * np.tanh(over / .22))
        with wave.open(path, 'wb') as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(s.sr); w.writeframes((m * 32767).astype('<i2').tobytes())


_job = None                                      # 並列書き出しの子プロセスへ渡す関数
def _work(i): return _job(i)

def run(here, timeline, name, draw, synth):
    ap = argparse.ArgumentParser(); ap.add_argument('--font', required=True); ap.add_argument('--out', default=here)
    ap.add_argument('--stills', help='秒をカンマ区切りで。静止画だけを書き出す'); a = ap.parse_args()
    tl = json.load(open(os.path.join(here, timeline), encoding='utf-8')); cache = {}; issues = {}; fps = tl['fps']
    fonts = lambda z: cache.setdefault(z, ImageFont.truetype(a.font, z))
    os.makedirs(a.out, exist_ok=True); sc_ = tl['scenes']
    assert sc_[0]['start'] == 0 and sc_[-1]['end'] == tl['duration'] and all(p['end'] == q['start'] for p, q in zip(sc_, sc_[1:])), '場面の時刻に隙間か重なりがある'
    def frame(i):
        t = i / fps; sc = next(s for s in sc_ if s['start'] <= t + 1e-6 < s['end'])
        return draw(sc, t, t - sc['start'], fonts).render(lambda m: issues.setdefault(re.sub(r'\(.*?\)', '', m), round(t, 2)))
    def small(i):                                # 540×960 で渡し、ffmpeg で整数倍する
        n = len(issues); im = frame(i).resize((W * 2, H * 2), Image.NEAREST); return im.tobytes(), dict(list(issues.items())[n:])
    if a.stills:
        for x in a.stills.split(','): frame(round(float(x) * fps)).save(f'{a.out}/frame_{float(x):05.1f}.png')
    else:
        wav, mp4 = f'{a.out}/{name}_bgm.wav', f'{a.out}/{name}.mp4'; synth(tl, wav)
        p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W*2}x{H*2}', '-r', str(fps), '-i', '-',
            '-i', wav, '-vf', f'scale={W*4}:{H*4}:flags=neighbor:out_color_matrix=bt709:out_range=tv', '-c:v', 'libx264', '-preset', 'medium', '-crf', '16', '-pix_fmt', 'yuv420p',
            '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart',
            '-t', str(tl['duration']), mp4], stdin=subprocess.PIPE)
        global _job; _job = small
        with multiprocessing.get_context('fork').Pool(max(1, (os.cpu_count() or 2) - 1)) as pool:
            for b, new in pool.imap(_work, range(round(tl['duration'] * fps)), 8):
                p.stdin.write(b); [issues.setdefault(m, t) for m, t in new.items()]
        p.stdin.close(); assert p.wait() == 0; os.remove(wav); print(mp4)
    print('文字の自動検査:', '問題なし' if not issues else ''); [print('  ', m, f'({t}秒)') for m, t in issues.items()]
