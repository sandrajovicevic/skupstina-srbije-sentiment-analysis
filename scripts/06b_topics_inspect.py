"""Korak 5b: k-means k=12 (seed 0), karakteristične reči (c-TF-IDF na skraćenim oblicima) i 10 reprezentativnih segmenata."""
import os, re, sys
import numpy as np, pandas as pd
from sklearn.cluster import KMeans
from sklearn.feature_extraction.text import CountVectorizer
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.makedirs(f'{ROOT}/data/interim', exist_ok=True)
K = int(sys.argv[1]) if len(sys.argv) > 1 else 12
G = pd.read_csv(f'{ROOT}/data/processed/segments.csv')
E = np.load(f'{ROOT}/data/interim/segment_emb_bge_m3.npy')
km = KMeans(K, n_init=10, random_state=0).fit(E)
G['cluster'] = km.labels_
G['dist'] = 1 - (E * km.cluster_centers_[km.labels_] / np.linalg.norm(km.cluster_centers_[km.labels_], axis=1, keepdims=True)).sum(1)
STOP = set('i u je da se na za su ne od to što a sa koji koja koje kao ali ili sam smo ste ste mi vi on ona oni ja ti ovo ovaj ova taj ta te tu li bi će ću ćemo ćete nije nisu nisam jer kada kad kako samo još već bilo biti bio bila bili mogu može ima imam imamo imate ovde onda tako sve svi sada sad nego zato pa ga ih im mu joj nas vas njih me mene vama nama koje kojima kojoj koju kojeg čemu šta zašto gde ko iz do po o pre posle kroz između prema dakle evo eto znači da li ni niti ništa nešto neko nekoga ovim tim tom toga ovog ove ovih tih neki neke'.split())
def norm(t):
    toks = re.findall(r'[a-zčćžšđ]+', t.lower())
    return ' '.join(w[:7] for w in toks if w not in STOP and len(w) > 2)
G['norm'] = G.text.astype(str).map(norm)
cv = CountVectorizer(min_df=3)
X = cv.fit_transform(G.norm)
voc = np.array(cv.get_feature_names_out())
tf = np.vstack([np.asarray(X[G.cluster.values == c].sum(0)).ravel() for c in range(K)]).astype(float)
ctf = (tf / tf.sum(1, keepdims=True)) * np.log(1 + tf.sum(1).mean() / tf.sum(0))
G.to_csv(f'{ROOT}/data/interim/segments_k{K}.csv', index=False)
for c in range(K):
    g = G[G.cluster == c]
    print(f'\n######## C{c}: n={len(g)} words={g.n_words.sum()} ({g.n_words.sum()/G.n_words.sum():.1%}) blocs={g.bloc.value_counts().head(3).to_dict()}')
    print('TOP:', ', '.join(voc[np.argsort(-ctf[c])[:25]]))
    for t in g.sort_values('dist').text.head(10): print('  -', t[:220])
