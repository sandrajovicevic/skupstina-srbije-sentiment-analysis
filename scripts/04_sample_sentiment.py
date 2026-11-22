"""Korak 4a: stratifikovani uzorak 400 rečenica (dan × blok) PRE pokretanja modela."""
import pandas as pd, numpy as np, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = pd.read_csv(f'{ROOT}/data/processed/sentences.csv')
# raspodela po blokovima (nadreprezentacija malih blokova da bi poređenje po bloku bilo moguće); unutar bloka proporcionalno po danu
alloc = {'AV – Srbija pobeđuje': 160, 'Studentska lista': 110, 'Predsedavajući': 80, 'Manjinske liste': 43, 'Nepoznato': 7}
rng = np.random.default_rng(20261122)
parts = []
for b, n in alloc.items():
    sb = S[S.bloc == b]
    n = min(n, len(sb))
    by_day = (sb.day.value_counts(normalize=True) * n).round().astype(int)
    diff = n - by_day.sum(); by_day.iloc[0] += diff
    for d, k in by_day.items():
        pool = sb[sb.day == d]
        parts.append(pool.sample(n=min(k, len(pool)), random_state=int(rng.integers(1e9))))
V = pd.concat(parts)
V['weight'] = V.apply(lambda r: ((S.bloc == r.bloc) & (S.day == r.day)).sum() / ((V.bloc == r.bloc) & (V.day == r.day)).sum(), axis=1)
V = V.sample(frac=1, random_state=7)  # izmešan redosled za označavanje
V[['sent_id', 'day', 'bloc', 'speaker', 'weight', 'text']].to_csv(f'{ROOT}/data/validation/sentiment_sample_400.csv', index=False)
print(len(V)); print(V.groupby(['bloc', 'day']).size())
