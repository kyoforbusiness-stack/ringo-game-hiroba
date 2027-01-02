"""tools/play-week.py の週の切り替わりを確かめる: python3 test_play_week.py"""
import importlib.util
from datetime import date
from pathlib import Path

spec = importlib.util.spec_from_file_location('play_week', Path(__file__).parent / 'tools/play-week.py')
pw = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pw)


def never():
    raise AssertionError('週が同じなのに読みに行った')


# 始まりは土曜。日曜までは同じ週、月曜で切り替わる
first = pw.roll(None, date(2027, 1, 2), lambda: {'no001': 20, 'no002': 5})
assert first == {'from': '2027-01-02', 'base': {'no001': 20, 'no002': 5}}
assert pw.roll(first, date(2027, 1, 3), never) is None

# 週の途中で増えた新しいゲームも数え、0回のゲームは入れない
second = pw.roll(first, date(2027, 1, 4), lambda: {'no001': 23, 'no002': 5, 'no040': 7})
assert second['from'] == '2027-01-04' and second['base']['no040'] == 7
assert second['last'] == {'from': '2027-01-02', 'to': '2027-01-03', 'counts': {'no001': 3, 'no040': 7}}
assert pw.roll(second, date(2027, 1, 10), never) is None

# 月曜に動けなくても、次に動いた日に切り替わる
late = pw.roll(second, date(2027, 1, 13), lambda: {'no001': 30})
assert late['from'] == '2027-01-13' and late['last']['to'] == '2027-01-12'
print('PASS')
