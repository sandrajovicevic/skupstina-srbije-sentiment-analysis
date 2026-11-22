"""Korak 7: spajanje oznaka agenata, validacija formata, kappa (prolaz 1 vs. nezavisni prolaz 2), poređenje sa referentnim modelom."""
import os, json, glob
import numpy as np, pandas as pd
from sklearn.metrics import cohen_kappa_score, confusion_matrix

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
E = f'{ROOT}/data/emotion'
CODES = ['anger', 'contempt', 'fear', 'sadness', 'pride', 'hope', 'gratitude', 'none']
SR = dict(anger='ljutnja / bes', contempt='prezir / podsmeh', fear='strah / zabrinutost', sadness='tuga / žaljenje', pride='ponos / samohvala',
          hope='nada / optimizam', gratitude='zahvalnost / poštovanje', none='bez izražene emocije')

def load(path):
    rows = []
    for line in open(path, encoding='utf-8'):
        line = line.strip()
        if line: rows.append(json.loads(line))
    return pd.DataFrame(rows)

G = pd.read_csv(f'{ROOT}/data/processed/segments_topics.csv')
A = pd.concat([load(f) for f in sorted(glob.glob(f'{E}/out/out_batch_[1-6].jsonl'))], ignore_index=True)
problems = []
if A.id.duplicated().any(): problems.append(f'duplikati: {A.id[A.id.duplicated()].tolist()[:5]}'); A = A.drop_duplicates('id', keep='last')
bad = A[~A.emotion.isin(CODES)]
if len(bad): problems.append(f'nevalidne šifre: {bad.emotion.value_counts().to_dict()}')
missing = sorted(set(G.seg_id) - set(A.id)); extra = sorted(set(A.id) - set(G.seg_id))
if missing: problems.append(f'neoznačeno: {len(missing)} ({missing[:5]})')
if extra: problems.append(f'višak id: {extra[:5]}')
print('problemi:', problems or 'nema')
A = A[A.emotion.isin(CODES)].rename(columns={'id': 'seg_id'})
for c in ['sarcasm', 'insult', 'direct_address']: A[c] = A[c].astype(bool)
M = G[['seg_id', 'day', 'clock', 'speaker', 'bloc', 'kind', 'n_words', 'topic', 'text']].merge(A, on='seg_id', how='left')
M['emotion_sr'] = M.emotion.map(SR)
M.to_csv(f'{ROOT}/data/processed/segments_emotions.csv', index=False)

# --- kappa prolaz 1 vs. prolaz 2 (nezavisni agent, 100 segmenata) ---
out = {}
f2 = f'{E}/out/out_relabel100.jsonl'
if os.path.exists(f2):
    B = load(f2).rename(columns={'id': 'seg_id', 'emotion': 'emotion2', 'sarcasm': 'sarcasm2', 'insult': 'insult2', 'direct_address': 'direct2'})
    J = M.merge(B, on='seg_id')
    out['n_relabel'] = len(J)
    out['kappa_primary'] = cohen_kappa_score(J.emotion, J.emotion2)
    out['agreement_primary'] = float((J.emotion == J.emotion2).mean())
    out['kappa_sarcasm'] = cohen_kappa_score(J.sarcasm, J.sarcasm2); out['kappa_insult'] = cohen_kappa_score(J.insult, J.insult2)
    out['kappa_direct'] = cohen_kappa_score(J.direct_address, J.direct2)
    out['confusion_labels'] = CODES
    out['confusion'] = confusion_matrix(J.emotion, J.emotion2, labels=CODES).tolist()
    # kappa i u grubljoj podeli: negativna emocija / pozitivna / bez
    NEGSET = {'anger', 'contempt', 'fear', 'sadness'}; POSSET = {'pride', 'hope', 'gratitude'}
    g = lambda e: 'neg' if e in NEGSET else ('poz' if e in POSSET else 'none')
    out['kappa_coarse_valence'] = cohen_kappa_score(J.emotion.map(g), J.emotion2.map(g))
    J.to_csv(f'{ROOT}/data/validation/emotion_relabel_pass1_vs_pass2.csv', index=False)

# --- poređenje sa referentnim modelom (Plutchik -> naša šema, približno) ---
f3 = f'{E}/ref_model_segments.csv'
if os.path.exists(f3):
    R = pd.read_csv(f3)
    MAP = {'anger': 'anger', 'disgust': 'contempt', 'fear': 'fear', 'sadness': 'sadness', 'joy': 'pride', 'trust': 'gratitude', 'anticipation': 'hope', 'surprise': 'none', 'none': 'none'}
    # joy -> pride/hope i trust -> gratitude su gruba preslikavanja: poredi se zato i na nivou valence
    R['ref_mapped'] = R.ref_primary.map(MAP)
    X = M.merge(R[['seg_id', 'ref_primary', 'ref_mapped']], on='seg_id')
    NEG = {'anger', 'contempt', 'fear', 'sadness'}; POS = {'pride', 'hope', 'gratitude'}
    val = lambda e: 'neg' if e in NEG else ('poz' if e in POS else 'none')
    out['ref_n'] = len(X)
    out['ref_agreement_mapped'] = float((X.emotion == X.ref_mapped).mean())
    out['ref_kappa_mapped'] = cohen_kappa_score(X.emotion, X.ref_mapped)
    out['ref_kappa_valence'] = cohen_kappa_score(X.emotion.map(val), X.ref_mapped.map(val))
    out['ref_agreement_valence'] = float((X.emotion.map(val) == X.ref_mapped.map(val)).mean())
    X.to_csv(f'{ROOT}/data/processed/segments_emotions_with_ref.csv', index=False)
json.dump(out, open(f'{ROOT}/data/validation/emotion_validation_metrics.json', 'w'), indent=1, ensure_ascii=False, default=float)
print(json.dumps({k: v for k, v in out.items() if k not in ('confusion', 'confusion_labels')}, indent=1, ensure_ascii=False))

# --- raspodele po bloku ---
M = M[M.emotion.notna()]
core = M[M.bloc.isin(['AV – Srbija pobeđuje', 'Studentska lista', 'Manjinske liste', 'Predsedavajući'])]
tw = core.groupby(['bloc', 'emotion']).n_words.sum().unstack(fill_value=0)
print((tw.div(tw.sum(1), axis=0) * 100).round(1).to_string())
fl = core.groupby('bloc').agg(n=('seg_id', 'count'), sarcasm=('sarcasm', 'mean'), insult=('insult', 'mean'), direct=('direct_address', 'mean'))
print(fl.round(3).to_string())
