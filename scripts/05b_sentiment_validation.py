"""Korak 4b: poređenje modela sa ručnim (slepim) oznakama na 400 rečenica + bootstrap intervali."""
import os, json
import numpy as np, pandas as pd
from sklearn.metrics import accuracy_score, f1_score, confusion_matrix

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = pd.read_csv(f'{ROOT}/data/processed/sentences_sentiment_raw.csv')
V = pd.read_csv(f'{ROOT}/data/validation/sentiment_sample_400_manual.csv')
V = V.merge(S[['sent_id', 'xlmr_score', 'xlmr_label', 'bertic_label']], on='sent_id')
L = ['negative', 'neutral', 'positive']
res = {}
for mcol in ['xlmr_label', 'bertic_label']:
    res[mcol] = dict(accuracy=accuracy_score(V.manual, V[mcol]), macro_f1=f1_score(V.manual, V[mcol], average='macro', labels=L),
                     per_class_f1=dict(zip(L, f1_score(V.manual, V[mcol], average=None, labels=L).round(3))),
                     confusion=confusion_matrix(V.manual, V[mcol], labels=L).tolist())
    # ponderisana tačnost (težine stratuma -> procena za ceo korpus)
    res[mcol]['accuracy_weighted'] = float(np.average(V.manual == V[mcol], weights=V.weight))
best = max(res, key=lambda k: res[k]['macro_f1'])
res['chosen'] = best
print(json.dumps(res, indent=1, ensure_ascii=False))

# udeli: model vs ručno, ukupno (ponderisano), po danu, po bloku
def shares(df, col, w=None):
    if w is None: return df[col].value_counts(normalize=True).reindex(L, fill_value=0)
    return df.groupby(col)[w].sum().reindex(L, fill_value=0) / df[w].sum()
rows = []
rows.append(dict(group='ukupno (ponderisano)', n=len(V), **{f'man_{k}': v for k, v in shares(V, 'manual', 'weight').items()},
                 **{f'mod_{k}': v for k, v in shares(V, best, 'weight').items()}))
for g in ['day', 'bloc']:
    for key, d in V.groupby(g):
        rows.append(dict(group=f'{g}={key}', n=len(d), **{f'man_{k}': v for k, v in shares(d, 'manual').items()},
                         **{f'mod_{k}': v for k, v in shares(d, best).items()},
                         acc=accuracy_score(d.manual, d[best])))
C = pd.DataFrame(rows)
C.to_csv(f'{ROOT}/data/validation/sentiment_model_vs_manual_shares.csv', index=False)
print(C.round(3).to_string())
V.to_csv(f'{ROOT}/data/validation/sentiment_sample_400_with_models.csv', index=False)
json.dump(res, open(f'{ROOT}/data/validation/sentiment_validation_metrics.json', 'w'), indent=1, ensure_ascii=False, default=float)

# ---- finalni sentiment za sve rečenice + bootstrap IZ po grupama ----
S['sentiment'] = S[best]
S.to_csv(f'{ROOT}/data/processed/sentences_sentiment.csv', index=False)
rng = np.random.default_rng(42)
def boot(d, B=2000):
    x = d.sentiment.values; n = len(x)
    out = {}
    for k in L:
        v = (x == k).astype(float)
        bs = v[rng.integers(0, n, (B, n))].mean(1)
        out[k] = (v.mean(), *np.percentile(bs, [2.5, 97.5]))
    return out
rows = []
for g in ['day', 'bloc', 'speaker']:
    for key, d in S.groupby(g):
        b = boot(d)
        rows.append(dict(dim=g, group=key, n=len(d), **{f'{k}_{s}': b[k][i] for k in L for i, s in enumerate(['share', 'lo', 'hi'])}))
for (dd, bb), d in S.groupby(['day', 'bloc']):
    b = boot(d)
    rows.append(dict(dim='day×bloc', group=f'{dd}|{bb}', n=len(d), **{f'{k}_{s}': b[k][i] for k in L for i, s in enumerate(['share', 'lo', 'hi'])}))
b = boot(S); rows.append(dict(dim='all', group='all', n=len(S), **{f'{k}_{s}': b[k][i] for k in L for i, s in enumerate(['share', 'lo', 'hi'])}))
pd.DataFrame(rows).to_csv(f'{ROOT}/data/processed/sentiment_shares_bootstrap.csv', index=False)
