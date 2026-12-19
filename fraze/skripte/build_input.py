"""Ulaz za analizu fraza: rečenice iz glavne analize (data/processed/sentences.csv) u JSONL formatu.

Isti tekst, ista segmentacija i isti govornici kao u ostatku repozitorijuma (8.494 rečenice), da se brojke
iz oba dela mogu direktno upoređivati.
Upotreba (iz korena repozitorijuma): python3 fraze/skripte/build_input.py
"""
import json, os, re, sys
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from blocs import ROOT, CHAIR_NAMES

S = pd.read_csv(f'{ROOT}/data/processed/sentences.csv')
out = f'{ROOT}/fraze/podaci/sentences_fraze.jsonl'
with open(out, 'w', encoding='utf-8') as f:
    for i, r in enumerate(S.itertuples(), 1):
        f.write(json.dumps(dict(id=i, day=str(int(r.day) + 16), para=int(r.para), speaker=CHAIR_NAMES.get(r.speaker, r.speaker),
                                chair=r.speaker in CHAIR_NAMES, kind=('upadica' if r.kind == 'upadica' else 'govor'), text=r.text,
                                words=len(re.findall(r'[\wčćžšđČĆŽŠĐ]+', r.text))), ensure_ascii=False) + '\n')
print(f'{len(S)} rečenica -> {out}')
