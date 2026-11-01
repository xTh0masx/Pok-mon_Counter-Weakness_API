"""Prepare one-month-ahead forecasting tables from cached Smogon reports."""
import csv
import hashlib
import json
import re
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
FIELDS = ['month','pokemon','usage_pct','usage_lag1','usage_lag2','usage_lag3',
          'usage_mean3','rank_lag1','battles_lag1','calendar_month']

def write(name, rows, fields):
    with (ROOT/name).open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore')
        w.writeheader()
        w.writerows(rows)

def main():
    source=ROOT/'sources'
    source.mkdir(parents=True,exist_ok=True)
    months=[f'{y}-{m:02d}' for y in range(2023,2027) for m in range(1,13) if (y,m)<=(2026,9)]
    raw=[]
    manifest=[]
    for month in months:
        dest=source/(month+'.txt')
        if not dest.exists():
            url=f'https://www.smogon.com/stats/{month}/gen9ou-0.txt'
            dest.write_bytes(urllib.request.urlopen(url, timeout=60).read())
        data=dest.read_bytes()
        text=data.decode('utf-8')
        battles=int(re.search(r'Total battles:\s*(\d+)',text)[1])
        found={}
        for line in text.splitlines():
            c=[x.strip() for x in line.split('|')]
            if len(c)>7 and c[1].isdigit():
                assert c[2] not in found
                found[c[2]]=dict(month=month+'-01',pokemon=c[2],usage_pct=float(c[3].rstrip('%')),
                                rank=int(c[1]),raw_count=int(c[4]),total_battles=battles)
        assert found, month
        for r in found.values():
            assert 0<=r['usage_pct']<=100
            assert abs(r['usage_pct']-100*r['raw_count']/(2*battles))<0.00002
        raw.extend(found[n] for n in sorted(found))
        manifest.append(dict(month=month,url=f'https://www.smogon.com/stats/{month}/gen9ou-0.txt',
                             sha256=hashlib.sha256(data).hexdigest()))
    lookup={(r['month'][:7],r['pokemon']):r for r in raw}
    pokemon=sorted({r['pokemon'] for r in raw})
    rows=[]
    def features(month,name,history):
        return dict(month=month+'-01',pokemon=name,
                    usage_lag1=history[0]['usage_pct'],usage_lag2=history[1]['usage_pct'],
                    usage_lag3=history[2]['usage_pct'],
                    usage_mean3=round(sum(r['usage_pct'] for r in history)/3,8),
                    rank_lag1=history[0]['rank'],battles_lag1=history[0]['total_battles'],
                    calendar_month=int(month[5:]))
    for i in range(3,len(months)):
        for name in pokemon:
            if not all((months[i-j],name) in lookup for j in (0,1,2,3)):
                continue
            history=[lookup[(months[i-j],name)] for j in (1,2,3)]
            rows.append({**features(months[i],name,history),'usage_pct':lookup[(months[i],name)]['usage_pct']})
    # Upload subset: latest contiguous segment through August, >=12 prepared months.
    # Selection uses training months only, never September observations.
    prepared={(r['month'][:7],r['pokemon']):r for r in rows}
    train=[]
    coverage=[]
    eligible=set()
    for name in pokemon:
        segment=[]
        for m in reversed(months[:-1]):
            if (m,name) not in prepared:
                break
            segment.append(prepared[(m,name)])
        accepted=len(segment)>=12
        if accepted:
            eligible.add(name)
            train.extend(reversed(segment))
        observed=[m for m in months if (m,name) in lookup]
        coverage.append(dict(pokemon=name,first_month=observed[0],last_month=observed[-1],
            observed_months=len(observed),missing_months=45-len(observed),
            prepared_rows=sum((m,name) in prepared for m in months),
            contiguous_train_months=len(segment),azure_eligible=int(accepted),
            reason='eligible' if accepted else 'fewer_than_12_contiguous_prepared_months_ending_august'))
    train.sort(key=lambda r:(r['month'],r['pokemon']))
    test=[r for r in rows if r['month']=='2026-09-01' and r['pokemon'] in eligible]
    forecast=[features('2026-10',n,[lookup[(m,n)] for m in ['2026-09','2026-08','2026-07']])
              for n in pokemon if n in eligible and all((m,n) in lookup for m in ['2026-09','2026-08','2026-07'])]
    final=train+test
    write('pokemon_usage_all_observed_features.csv',rows,FIELDS)
    write('pokemon_coverage.csv',coverage,list(coverage[0]))
    assert len({(r['month'],r['pokemon']) for r in rows})==len(rows)
    assert max(r['month'] for r in train)<min(r['month'] for r in test)
    write('pokemon_usage_train.csv',train,FIELDS)
    write('pokemon_usage_test.csv',test,FIELDS)
    write('pokemon_usage_all.csv',final,FIELDS)
    write('pokemon_usage_october_inputs.csv',forecast,[f for f in FIELDS if f!='usage_pct'])
    write('source_observations.csv',raw,list(raw[0]))
    report=dict(source_months=45,source_rows=len(raw),all_pokemon_count=len(pokemon),
                all_prepared_rows=len(rows),azure_pokemon_count=len(eligible),
                excluded_from_upload_count=len(pokemon)-len(eligible),
                train_rows=len(train),test_rows=len(test),final_rows=len(final),
                train_period=['2023-04-01','2026-08-01'],test_period=['2026-09-01'],
                checks=['all reported Pokemon retained in source observations','no missing values or imputed zeros',
                        'unique month/Pokemon keys','chronological partition',
                        'lag features computed exclusively from earlier months',
                        'usage matches raw_count / (2 * battles) within rounding tolerance'],
                persistence_baseline_test_mae=round(sum(abs(r['usage_pct']-r['usage_lag1']) for r in test)/len(test),6))
    for name in ['pokemon_usage_train.csv','pokemon_usage_test.csv']:
        with (ROOT/name).open(encoding='utf-8') as f:
            back=list(csv.DictReader(f))
            assert all(all(r[k]!='' for k in FIELDS) for r in back)
    (ROOT/'quality_report.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    (source/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf-8')
    for name in eligible:
        dates=[r['month'][:7] for r in train if r['pokemon']==name]
        assert len(dates)>=12 and dates==months[months.index(dates[0]):-1]
    print(json.dumps(report,indent=2))

if __name__=='__main__':
    main()
