"""全作品の台本で使う文字だけを GNU Unifont JP（SIL OFL 1.1 / GPLv2+フォント例外）の16x16ドットから glyphs.json へ書き出す。
使い方: python3 glyphs.build.py /path/to/unifont_jp.otf   (要 Pillow, node)"""
import json, subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
here = Path(__file__).parent
chars = json.loads(subprocess.check_output(['node', '-p', "const S=require('fs').readdirSync('episodes').map(d=>require('./episodes/'+d+'/script.js'));JSON.stringify([...new Set(S.flatMap(s=>s.CALLOUTS.flatMap(c=>c.lines).concat(s.HUDS.map(h=>h.text))).join('')+' 0123456789')])"], cwd=here))
font = ImageFont.truetype(sys.argv[1], 16)
out = {}
for c in chars:
    im = Image.new('1', (20, 18)); d = ImageDraw.Draw(im); d.fontmode = '1'
    d.text((0, 14), c, fill=1, font=font, anchor='ls')
    out[c] = {'w': round(font.getlength(c)), 'r': [sum(1 << i for i in range(20) if im.getpixel((i, j))) for j in range(18)]}
(here / 'glyphs.json').write_text(json.dumps(out, ensure_ascii=False, separators=(',', ':')))
print(len(chars), 'glyphs')
