"""Korak 2b: glasanje prozivkom za predsednika Skupštine (3. dan) -> data/interim/rollcall_president.json.

Prozivka počinje prvim pasusom koji počinje oznakom generalnog sekretara ("SRĐAN SMILjANIĆ:") i traje do pasusa
u kojem predsedavajuća saopštava rezultate ("Dozvolite mi da saopštim rezultate glasanja"). Svaki red je
"Prezime Ime – Kandidat;". Izlaz služi za određivanje pripadnosti govornika blokovima (03_units.py).
"""
import json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.makedirs(f'{ROOT}/data/interim', exist_ok=True)
P = json.load(open(f'{ROOT}/data/interim/dan3_paragraphs.json', encoding='utf-8'))
start = next(i for i, p in enumerate(P) if p.startswith('SRĐAN SMILjANIĆ:'))
end = next(i for i in range(start, len(P)) if 'saopštim rezultate glasanja' in P[i])
LINE = re.compile(r'^(?:SRĐAN SMILjANIĆ:\s*)?(.+?)\s+[–-]\s+(.+?)[;.]?$')
votes = {}
for p in P[start:end]:
    m = LINE.match(p)
    if m and not re.match(r'^\d+/\d', p):
        votes[m.group(1)] = m.group(2)
json.dump(votes, open(f'{ROOT}/data/interim/rollcall_president.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print(f'prozivka: {len(votes)} poslanika (pasusi {start}–{end})')
