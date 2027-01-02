#!/usr/bin/env python3
"""games.json(ゲームの一覧表)から、サイトの中の一覧をまとめて書き直す道具。

  python3 tools/build-games.py          書き直す
  python3 tools/build-games.py --check  表とサイトがずれていないかだけ見る(ずれていれば終了コード1)

書き直す所(どれも、公開するHTMLの中に最初から中身が入った形になる)
  index.html         ゲーム一覧のカード、大きなバナー、みんなで回して遊ぶなら、今日の1本、ランキングの名前、本数
  games/no039.html   ゲームの扉とさくいん、絵のファイルの一覧(games/assets39/)
  sitemap.xml        ゲームのアドレス

games.json の書き方は README.md の「ゲームを足す・隠す・入れ替える」を見る。
"""
import argparse
import hashlib
import html
import json
import re
import sys
from pathlib import Path

SITE = 'https://digilog-jp.com/'
COLORS = ['#74d3f7', '#f6b65c', '#ff829c', '#9ee37d', '#c9b8ff', '#ff6a45', '#46ff8b']
DOT_GAME = 'games/no039.html'
# 扉を自動で置く時に避ける、世界の仕掛けが動く所 (x, y, 半径)
KEEP_OUT = {'galaxy': [(.5, .5, .30)], 'fest': [(.5, .7525, .19)], 'harbor': [(.5, .35, .10)]}


class Problem(Exception):
    pass


def number(game):
    m = re.search(r'no(\d{3})\.html$', game['path'])
    return m.group(1) if m else ''


def esc(text):
    return html.escape(str(text), quote=False)


def js(value):
    return json.dumps(value, ensure_ascii=False).replace('</', '<\\/')


def fill(text, name, body, js_mark=False):
    """games:名前 から games:end までの間だけを入れ替える"""
    a, b = (f'/*games:{name}*/', '/*games:end*/') if js_mark else (f'<!--games:{name}-->', '<!--games:end-->')
    if text.count(a) != 1:
        raise Problem(f'目印 {a} が1つだけ見つかるはずが、{text.count(a)}個でした')
    i = text.index(a) + len(a)
    return text[:i] + body + text[text.index(b, i):]


def check_table(root, games):
    seen = set()
    for g in games:
        name = g.get('path') or g.get('title') or '?'
        for key in ('path', 'title', 'status'):
            if not g.get(key):
                raise Problem(f'{name}: 「{key}」がありません')
        if g['path'] in seen:
            raise Problem(f'{name}: 同じ path が2回あります')
        seen.add(g['path'])
        if g['status'] not in ('published', 'hidden'):
            raise Problem(f'{name}: status は published(出す) か hidden(隠す) です')
        if g['status'] == 'published':
            if not (root / g['path']).is_file():
                raise Problem(f'{name}: ファイルがありません')
            if g.get('genre', 'intuition') == 'intuition':
                if not number(g):
                    raise Problem(f'{name}: 直感ゲームは games/noXXX.html の名前にします')
                if not (root / f'assets/thumbs/no{number(g)}.webp').is_file():
                    raise Problem(f'{name}: 一覧の絵 assets/thumbs/no{number(g)}.webp がありません')


def marks(dot_html):
    """No.039 の中の、世界と目印の座標"""
    m = re.search(r'^const A=', dot_html, re.M)
    spots, _ = json.JSONDecoder().raw_decode(dot_html[m.end():])
    block = dot_html[dot_html.index('const W={'):]
    worlds = re.findall(r"^ (\w+):\{.*?name:'", block[:block.index('\n};')], re.M)
    return spots, worlds


def place(game, games, spots, worlds):
    """置き場所の書いていないゲームを、空いている所に置く"""
    used = {w: [] for w in worlds}
    for g in games:
        m = g.get('map')
        if g is not game and m and m.get('world') in used:
            used[m['world']].append(spots[m['world']][m['spot']] if 'spot' in m else m)
    want = (game.get('map') or {}).get('world')
    best = None
    for w in ([want] if want else sorted(worlds, key=lambda w: len(used[w]))[:3]):
        block = [(p['x'], p['y'], max(p['r'], p.get('ry', 0))) for p in list(spots.get(w, {}).values()) + used[w]]
        block += KEEP_OUT.get(w, [])
        for ix in range(10, 91, 2):
            for iy in range(14, 87, 2):
                x, y = ix / 100, iy / 100
                gap = min([((x - a) ** 2 + (y - b) ** 2) ** .5 - r for a, b, r in block] or [1])
                # まん中に近いほど、スマホの縦画面で見つけやすい
                score = min(gap, .09) - abs(x - .5) * .05
                if gap > .035 and (best is None or score > best[0]):
                    best = (score, w, x, y)
    if not best:
        raise Problem(f"{game['path']}: 空いている所がないので、map に world と x, y を書いてください")
    return {'world': best[1], 'x': best[2], 'y': best[3], 'r': .04}


def door_rows(games, spots, worlds):
    rows = []
    for g in games:
        m = g.get('map')
        if not m:
            continue
        if m.get('world') not in worlds:
            raise Problem(f"{g['path']}: 世界「{m.get('world')}」はありません。{', '.join(worlds)} から選びます")
        if 'spot' in m:
            if m['spot'] not in spots[m['world']]:
                raise Problem(f"{g['path']}: 目印「{m['spot']}」は {m['world']} にありません")
            at = m['spot']
        else:
            at = [m['x'], m['y'], m['r']] + ([m['d']] if 'd' in m else [])
        rows.append([number(g) if g.get('genre') != 'rpg' else '', g['title'].split('｜')[0],
                     g.get('door') or g['card'], g['path'], m['world'], at, g['icon']])
    return rows


def card(g):
    n = number(g)
    return (f'<a class="game" data-genre="intuition" href="{g["path"]}"><img class="thumb" src="assets/thumbs/no{n}.webp" '
            f'alt="" width="320" height="200" loading="lazy" decoding="async"><i class="num" data-n="{n}" '
            f'style="--c:{g["color"]}" aria-hidden="true"></i><b>{esc(g["title"])}</b><span>{esc(g["card"])}</span></a>\n')


def banner(g):
    b = g['banner']
    genre = {'pachinko': 'adult', 'slot': 'adult'}.get(g.get('genre'), g.get('genre', 'intuition'))
    home = '' if b.get('home', True) else ' data-home="no"'
    label = f'<small>{esc(b["label"])}</small>' if b.get('label') else ''
    return (f'      <a class="portal portal-{b["style"]}" data-genre="{genre}"{home} href="{g["path"]}">{label}'
            f'<b>{esc(b.get("title") or g["title"])}</b><span>{esc(b["text"])}</span></a>\n')


def build(root):
    table = json.loads((root / 'games.json').read_text(encoding='utf-8'))
    games = table['games']
    check_table(root, games)
    show = [g for g in games if g['status'] == 'published']
    top = (root / 'index.html').read_text(encoding='utf-8')
    dot = (root / DOT_GAME).read_text(encoding='utf-8')
    spots, worlds = marks(dot)
    notes = []

    # 書いていない所をうめる(うめた中身は games.json にも残す)
    for i, g in enumerate(show):
        g.setdefault('genre', 'intuition')
        g.setdefault('card', g.get('description', ''))
        g.setdefault('color', COLORS[i % len(COLORS)])
        g.setdefault('icon', '🎮')
        m = g.get('map', {})
        if g['path'] != DOT_GAME and m is not None and not ('spot' in m or 'x' in m):
            g['map'] = place(g, show, spots, worlds)
            notes.append(f"{g['path']}: 扉を {g['map']['world']} の ({g['map']['x']}, {g['map']['y']}) に置きました")

    quick = sorted((g for g in show if g['genre'] == 'intuition'), key=number)
    by_no = {number(g): g for g in quick}
    pick = lambda key: [by_no[n] for n in table.get(key, []) if n in by_no]
    today = {number(g): [g['path'], g['title'], g['card'], g['color']] for g in pick('today')}
    if not today:
        raise Problem('today(今日の1本)に、出しているゲームが1本もありません')

    top = fill(top, 'party', '\n' + ''.join(map(card, pick('party'))))
    top = fill(top, 'banners', '\n' + ''.join(banner(g) for g in sorted((g for g in show if g.get('banner')), key=lambda g: g['banner']['order'])))
    top = fill(top, 'cards', '\n' + ''.join(map(card, quick)))
    top = fill(top, 'names', js({'no' + number(g): f"{g['icon']} No.{number(g)} {g['title']}" for g in quick}), True)
    top = fill(top, 'today', js(today), True)
    lines = top.split('\n')
    for i, line in enumerate(lines):
        if re.search(r'<meta (name="description"|property="og:description")|<p class="lead">直感ゲーム|デジログは、デジタルなのに', line):
            lines[i] = re.sub(r'(直感(?:ゲーム)?)\d+本', rf'\g<1>{len(quick)}本', line)
    top = '\n'.join(lines)

    dot = fill(dot, 'doors', '\n' + ''.join(js(r).replace('", ', '",').replace(', "', ',"') + ',\n' for r in door_rows(show, spots, worlds)), True)
    pictures = {p.stem: f'assets39/{p.name}?v={hashlib.sha256(p.read_bytes()).hexdigest()[:8]}'
                for p in sorted((root / 'games/assets39').glob('*.webp'))}
    dot = fill(dot, 'img', f'window.DOTIMG={js(pictures)};', True)

    site = (root / 'sitemap.xml').read_text(encoding='utf-8').split('\n')
    row = lambda path: f'  <url><loc>{SITE}{path}</loc></url>'
    gone = {row(g['path']) for g in games if g['status'] == 'hidden'}
    site = [x for x in site if x not in gone]
    for g in show:
        if row(g['path']) not in site:
            before = [i for i, x in enumerate(site) if f'{SITE}games/' in x and x < row(g['path'])]
            site.insert(before[-1] + 1 if before else len(site) - 2, row(g['path']))

    for g in games:
        if g['status'] == 'hidden' and g['path'] in top:
            n = next(i for i, x in enumerate(top.split('\n'), 1) if g['path'] in x)
            notes.append(f"{g['path']}: 隠しましたが、index.html の{n}行目の文章にまだリンクがあります。手で直してください")
    return {'games.json': json.dumps(table, ensure_ascii=False, indent=2) + '\n', 'index.html': top,
            DOT_GAME: dot, 'sitemap.xml': '\n'.join(site)}, notes, quick


def main():
    ap = argparse.ArgumentParser(description='games.json からサイトの一覧を書き直す')
    ap.add_argument('--check', action='store_true', help='書き直さずに、ずれがないかだけ見る')
    ap.add_argument('--root', type=Path, default=Path(__file__).resolve().parent.parent)
    a = ap.parse_args()
    try:
        files, notes, quick = build(a.root)
    except Problem as e:
        sys.exit(f'止めました: {e}')
    changed = [n for n, t in files.items() if (a.root / n).read_text(encoding='utf-8') != t]
    if not a.check:
        for n in changed:
            (a.root / n).write_text(files[n], encoding='utf-8')
    for n in notes:
        print(n)
    print(f'直感ゲーム {len(quick)}本。', ('ずれている: ' if a.check else '書き直した: ') + ', '.join(changed) if changed else 'ずれはありません')
    if a.check and changed:
        sys.exit(1)


if __name__ == '__main__':
    main()
