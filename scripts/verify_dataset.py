"""Offline integrity and leakage checks for the committed forecasting snapshot."""
import csv
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / 'datasets' / 'pokemon_usage'

def read(name):
    with (ROOT / name).open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))

def previous(month, lag):
    year, mon = map(int, month[:7].split('-'))
    year, mon = divmod(year * 12 + mon - 1 - lag, 12)
    return f'{year:04d}-{mon+1:02d}-01'

def verify():
    manifest = json.loads((ROOT/'sources/manifest.json').read_text())
    for source in manifest:
        path = ROOT/'sources'/(source['month']+'.txt')
        assert hashlib.sha256(path.read_bytes()).hexdigest() == source['sha256'], path
    raw = read('source_observations.csv')
    lookup = {(r['month'],r['pokemon']):r for r in raw}
    assert len(lookup) == len(raw)
    partitions = {p:read(f'pokemon_usage_{p}.csv') for p in ('train','test')}
    keys = {}
    for part, rows in partitions.items():
        keys[part] = {(r['month'],r['pokemon']) for r in rows}
        assert len(keys[part]) == len(rows)
        for r in rows:
            assert all(v != '' for v in r.values())
            assert float(r['usage_pct']) == float(lookup[(r['month'],r['pokemon'])]['usage_pct'])
            history = [lookup[(previous(r['month'],lag),r['pokemon'])] for lag in (1,2,3)]
            for lag, h in enumerate(history,1):
                assert float(r[f'usage_lag{lag}']) == float(h['usage_pct'])
            assert abs(float(r['usage_mean3']) - sum(float(h['usage_pct']) for h in history)/3) < 1e-7
            assert int(r['rank_lag1']) == int(history[0]['rank'])
            assert int(r['battles_lag1']) == int(history[0]['total_battles'])
            assert int(r['calendar_month']) == int(r['month'][5:7])
    assert not keys['train'] & keys['test']
    assert max(r['month'] for r in partitions['train']) < min(r['month'] for r in partitions['test'])
    assert {r['pokemon'] for r in partitions['test']} <= {r['pokemon'] for r in partitions['train']}
    print(f"Verified {len(manifest)} source hashes, {len(raw)} observations, "
          f"{len(keys['train'])} training and {len(keys['test'])} test rows; no future feature leakage.")

if __name__ == '__main__':
    verify()
