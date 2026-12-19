"""Korak 5d: izlazi po temi – udeo, blokovi, dani, sentiment, govornici, ko otvara temu, citati."""
import os, numpy as np, pandas as pd
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.makedirs(f'{ROOT}/data/interim', exist_ok=True)
G = pd.read_csv(f'{ROOT}/data/processed/segments_topics.csv')
S = pd.read_csv(f'{ROOT}/data/processed/sentences_sentiment.csv')
E = np.load(f'{ROOT}/data/interim/segment_emb_bge_m3.npy')
S = S.merge(G[['seg_id', 'topic']], on='seg_id', how='left')
S.to_csv(f'{ROOT}/data/processed/sentences_sentiment_topics.csv', index=False)
tot = G.n_words.sum(); rows = []
for t, g in G.groupby('topic'):
    s = S[S.topic == t]
    first = g.sort_values(['day', 'para_first']).iloc[0]
    # "ko otvara": blok prvog segmenta teme (hronološki) i blok koji prvi dosegne 10% reči teme
    gg = g.sort_values(['day', 'para_first']); cum = gg.n_words.cumsum() / g.n_words.sum()
    bw = g.groupby('bloc').n_words.sum() / g.n_words.sum()
    sp = g.groupby('speaker').n_words.sum().sort_values(ascending=False)
    rows.append(dict(topic=t, n_segments=len(g), n_words=g.n_words.sum(), share_words=g.n_words.sum() / tot,
                     first_bloc=first.bloc, first_speaker=first.speaker, first_day=first.day, first_clock=first.clock,
                     **{f'bloc_{b}': bw.get(b, 0) for b in ['AV – Srbija pobeđuje', 'Studentska lista', 'Manjinske liste', 'Predsedavajući']},
                     **{f'day{d}_share': g[g.day == d].n_words.sum() / g.n_words.sum() for d in (1, 2, 3)},
                     neg=(s.sentiment == 'negative').mean(), neu=(s.sentiment == 'neutral').mean(), pos=(s.sentiment == 'positive').mean(),
                     n_sent=len(s), top_speakers='; '.join(f'{k} ({v/g.n_words.sum():.0%})' for k, v in sp.head(4).items())))
R = pd.DataFrame(rows).sort_values('share_words', ascending=False)
R.to_csv(f'{ROOT}/data/processed/topics_summary.csv', index=False)
# teme × blok × ton (udeo negativnih rečenica) sa brojem rečenica
TB = S[S.bloc.isin(['AV – Srbija pobeđuje', 'Studentska lista', 'Manjinske liste', 'Predsedavajući'])].groupby(['topic', 'bloc']).agg(
    n=('sent_id', 'count'), neg=('sentiment', lambda x: (x == 'negative').mean())).reset_index()
TB.to_csv(f'{ROOT}/data/processed/topics_by_bloc_sentiment.csv', index=False)
# citati: 3 kratke rečenice iz segmenata najbližih centroidu, različiti govornici
Q = []
for t, g in G.groupby('topic'):
    idx = g.index.values; c = E[idx].mean(0); d = 1 - E[idx] @ c / np.linalg.norm(c)
    seen = set()
    for i in idx[np.argsort(d)]:
        if G.speaker[i] in seen: continue
        sents = S[(S.seg_id == G.seg_id[i]) & (S.n_words.between(6, 28))]
        if sents.empty: continue
        sx = sents.iloc[0]
        Q.append(dict(topic=t, speaker=sx.speaker, bloc=sx.bloc, day=sx.day, clock=sx.clock, quote=sx.text)); seen.add(sx.speaker)
        if len(seen) == 3: break
pd.DataFrame(Q).to_csv(f'{ROOT}/data/processed/topics_quotes.csv', index=False)
print(R[['topic', 'share_words', 'first_bloc', 'first_speaker', 'bloc_AV – Srbija pobeđuje', 'bloc_Studentska lista', 'neg', 'top_speakers']].round(2).to_string())
print(pd.DataFrame(Q).to_string())
