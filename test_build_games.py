"""python3 test_build_games.py (追加のインストールは不要)
games.json を直すだけで、トップと No.039 の両方に足す・隠す・差し替えが反映されるかを、写しの上で確かめる。"""
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TOOL = ROOT / 'tools/build-games.py'


def run(root, *args):
    return subprocess.run([sys.executable, '-I', str(TOOL), '--root', str(root), *args], capture_output=True, text=True)


assert run(ROOT, '--check').returncode == 0, 'games.json とサイトがずれています。python3 tools/build-games.py を動かしてください'
with tempfile.TemporaryDirectory() as tmp:
    t = Path(tmp)
    for name in ('index.html', 'sitemap.xml', 'games.json', 'sengoku.html', 'pachinko.html'):
        shutil.copy(ROOT / name, t)
    shutil.copytree(ROOT / 'games', t / 'games')
    shutil.copytree(ROOT / 'assets/thumbs', t / 'assets/thumbs')
    before = {n: (t / n).read_text() for n in ('index.html', 'games/no039.html', 'sitemap.xml')}
    table = json.loads((t / 'games.json').read_text())
    original = (t / 'games.json').read_text()
    quick = len([g for g in table['games'] if g['status'] == 'published' and g['genre'] == 'intuition'])
    games = {g['path']: g for g in table['games']}
    games['games/no010.html']['status'] = 'hidden'      # 隠す
    games['games/no014.html']['title'] = '新しい旗揚げ'   # 差し替え
    for n in range(40, 60):                              # 足す(20本)
        shutil.copy(t / 'games/no001.html', t / f'games/no0{n}.html')
        shutil.copy(t / 'assets/thumbs/no001.webp', t / f'assets/thumbs/no0{n}.webp')
        table['games'].append({'path': f'games/no0{n}.html', 'title': f'新作{n}</script>', 'card': 'ひと"こと\'', 'status': 'published'})
    (t / 'games.json').write_text(json.dumps(table, ensure_ascii=False))
    r = run(t)
    assert r.returncode == 0, r.stderr
    top, dot, site = ((t / n).read_text() for n in before)
    part = lambda s, name: s[s.index(f'games:{name}'):].split('games:end')[0]
    for page in (part(top, 'cards'), part(dot, 'doors'), site):
        assert 'no010.html' not in page and page.count('no059.html') == 1
    for name in ('today', 'party', 'names'):
        assert 'no010' not in part(top, name) and '"010"' not in part(top, name)
    assert '新しい旗揚げ' in part(top, 'cards') and '新しい旗揚げ' in part(dot, 'doors')
    assert '新作59</script>' not in dot + top
    assert len(re.findall(rf'直感(?:ゲーム)?{quick + 19}本', top)) == 4
    places = [(g['map']['world'], g['map']['x'], g['map']['y']) for g in json.loads((t / 'games.json').read_text())['games'] if re.search(r'no0[45]\d\.html', g['path'])]
    assert len(places) == len(set(places)) == 20
    assert run(t, '--check').returncode == 0
    (t / 'games.json').write_text(original)              # 元に戻せば、サイトも元に戻る
    (t / 'sitemap.xml').write_text(before['sitemap.xml'])
    assert run(t).returncode == 0
    assert all((t / n).read_text() == s for n, s in before.items())
print('ok')
