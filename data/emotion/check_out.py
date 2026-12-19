"""Provera izlaza označavanja emocija za jednu seriju: python3 data/emotion/check_out.py <k>

Proverava broj redova, jedinstvenost i pripadnost ID-jeva seriji, ispravnost šifara emocija i
poravnanje oznaka sa tekstom (proceduralni segmenti moraju biti "none").
"""
import json, os, re, sys, collections

HERE = os.path.dirname(os.path.abspath(__file__))
k = sys.argv[1]
b = {x['id']: x for x in json.load(open(f'{HERE}/batches/batch_{k}.json', encoding='utf-8'))}
rows = [json.loads(l) for l in open(f'{HERE}/out/out_batch_{k}.jsonl', encoding='utf-8') if l.strip()]
C = {'anger', 'contempt', 'fear', 'sadness', 'pride', 'hope', 'gratitude', 'none'}
ids = [r['id'] for r in rows]
print('redova', len(rows), 'jedinstvenih', len(set(ids)), 'tuđih', sum(i not in b for i in ids), 'nedostaje', len(set(b) - set(ids)))
print('nevalidne šifre', [r['id'] for r in rows if r.get('emotion') not in C][:5])
proc = re.compile(r'^(Reč ima|Izvolite|Hvala\.?$|Zahvaljujem\.?$|Ima reč|Dajem reč|Stavljam na glasanje|Konstatujem|Nastavljamo|Prelazimo)', re.I)
P = [r for r in rows if r['id'] in b and proc.match(b[r['id']]['text'].strip()) and len(b[r['id']]['text']) < 160]
print('proceduralni segmenti:', len(P), 'od toga none:', sum(r['emotion'] == 'none' for r in P),
      '(treba da bude gotovo svi; ako nije, oznake su pomerene u odnosu na id-jeve)')
for r in P:
    if r['emotion'] != 'none':
        print('  proveri', r['id'], r['emotion'], b[r['id']]['text'][:80])
print(collections.Counter(r['emotion'] for r in rows))
