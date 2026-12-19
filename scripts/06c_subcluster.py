"""Korak 5 (istraživanje): podela velikih klastera (k-means, k=12) na podklastere i provera njihove stabilnosti (ARI između semena).

Izlaz je samo ispis (ključne reči i reprezentativni segmenti), na osnovu kojeg su odabrane podele koje 06d_topics_final.py primenjuje.
"""
import os,sys,re,numpy as np,pandas as pd
from sklearn.cluster import KMeans
from sklearn.metrics import adjusted_rand_score
from sklearn.feature_extraction.text import CountVectorizer
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.makedirs(f'{ROOT}/data/interim', exist_ok=True)
G=pd.read_csv(f'{ROOT}/data/interim/segments_k12.csv'); E=np.load(f'{ROOT}/data/interim/segment_emb_bge_m3.npy')
for c,k in [(8,2),(9,2),(10,3),(11,3),(1,2),(4,2)]:
    idx=np.where(G.cluster==c)[0]; X=E[idx]
    labs=[KMeans(k,n_init=10,random_state=s).fit_predict(X) for s in range(5)]
    ari=np.mean([adjusted_rand_score(labs[0],l) for l in labs[1:]])
    g=G.iloc[idx].copy(); g['sub']=labs[0]
    cv=CountVectorizer(min_df=3); M=cv.fit_transform(g.norm.fillna('')); voc=np.array(cv.get_feature_names_out())
    tf=np.vstack([np.asarray(M[g['sub'].values==s].sum(0)).ravel() for s in range(k)]).astype(float)
    ctf=(tf/tf.sum(1,keepdims=True))*np.log(1+tf.sum(1).mean()/tf.sum(0))
    print(f'\n==== C{c} k={k} ARI(seeds)={ari:.2f}')
    for s in range(k):
        gs=g[g['sub']==s]; cen=X[labs[0]==s].mean(0); d=1-X[labs[0]==s]@cen/np.linalg.norm(cen)
        print(f' -- C{c}.{s} n={len(gs)} w={gs.n_words.sum()} TOP:',', '.join(voc[np.argsort(-ctf[s])[:18]]))
        for t in gs.text.values[np.argsort(d)][:6]: print('     *',t[:170])
