#!/usr/bin/env python3
"""トップの「今週よく遊ばれてるゲーム」のために、週の始まりの回数を控える道具。

  python3 tools/play-week.py week.json

Firestore の plays には、ゲームが開かれた回数の「合計」だけがある。
月曜0時(日本時間)を過ぎて最初に動いた時の合計を week.json に控えておくと、
トップのページが「今の合計 - 控えた合計」で今週の回数を出せる。

  from   今週の数え始めの日
  base   その時の合計
  last   1つ前の週の、数え始めの日・終わりの日・回数

週が変わっていなければ何も書かない。毎日動かしておけば、1日止まっても次の日に追いつく。
合計の回数は読むだけで、書き換えない。
"""
import json
import sys
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

URL = 'https://firestore.googleapis.com/v1/projects/digilog-jp/databases/(default)/documents/plays?pageSize=300'
JST = timezone(timedelta(hours=9))


def totals():
    counts, token = {}, ''
    while True:
        page = URL + ('&pageToken=' + urllib.parse.quote(token) if token else '')
        with urllib.request.urlopen(page, timeout=30) as r:
            data = json.load(r)
        for d in data.get('documents', []):
            n = d.get('fields', {}).get('count', {}).get('integerValue')
            if n is not None:
                counts[d['name'].rsplit('/', 1)[1]] = int(n)
        token = data.get('nextPageToken', '')
        if not token:
            break
    if not counts:
        sys.exit('回数が1つも読めませんでした。控えは変えていません')
    return counts


def roll(state, today, read):
    """週が変わっていれば新しい控えを返す。変わっていなければ None"""
    monday = today - timedelta(days=today.weekday())
    if state and state['from'] >= monday.isoformat():
        return None
    now = read()
    new = {'from': today.isoformat(), 'base': now}
    if state:
        played = {k: n - state['base'].get(k, 0) for k, n in now.items()}
        new['last'] = {'from': state['from'], 'to': (today - timedelta(days=1)).isoformat(),
                       'counts': {k: n for k, n in played.items() if n > 0}}
    return new


def main():
    path = Path(sys.argv[1])
    state = json.loads(path.read_text(encoding='utf-8')) if path.exists() else None
    new = roll(state, datetime.now(JST).date(), totals)
    if new is None:
        print(f"{state['from']} からの週のままです")
        return
    path.write_text(json.dumps(new, ensure_ascii=False, indent=1, sort_keys=True) + '\n', encoding='utf-8')
    print(f"{new['from']} から新しく数え始めました")


if __name__ == '__main__':
    main()
