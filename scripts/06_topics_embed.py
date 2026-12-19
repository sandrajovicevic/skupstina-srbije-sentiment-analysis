"""Korak 5a: vektori segmenata (BAAI/bge-m3) i izbor broja tema (k-means) po stabilnosti."""
import os, json
import numpy as np, pandas as pd
from sentence_transformers import SentenceTransformer
from sklearn.cluster import KMeans
from model_utils import model_path
from sklearn.metrics import adjusted_rand_score, silhouette_score

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.makedirs(f'{ROOT}/data/interim', exist_ok=True)
REV = json.load(open(f'{ROOT}/data/models_revisions.json'))
G = pd.read_csv(f'{ROOT}/data/processed/segments.csv')
emb_path = f'{ROOT}/data/interim/segment_emb_bge_m3.npy'
if not os.path.exists(emb_path):
    m = SentenceTransformer(model_path('BAAI/bge-m3'), device='cpu')
    m.max_seq_length = 512
    E = m.encode(G.text.astype(str).tolist(), batch_size=16, show_progress_bar=False, normalize_embeddings=True)
    np.save(emb_path, E)
E = np.load(emb_path)
rows = []
rng = np.random.default_rng(1)
for k in range(8, 21):
    labs = [KMeans(k, n_init=10, random_state=s).fit_predict(E) for s in range(5)]
    ari_seed = np.mean([adjusted_rand_score(labs[0], l) for l in labs[1:]])
    # bootstrap stabilnost: 80% poduzorak, poređenje sa punim rešenjem na istim tačkama
    aris = []
    for b in range(5):
        idx = rng.choice(len(E), int(0.8 * len(E)), replace=False)
        lb = KMeans(k, n_init=10, random_state=100 + b).fit_predict(E[idx])
        aris.append(adjusted_rand_score(labs[0][idx], lb))
    sil = silhouette_score(E, labs[0], metric='cosine')
    rows.append(dict(k=k, ari_seed=ari_seed, ari_boot=np.mean(aris), silhouette=sil))
    print(rows[-1], flush=True)
pd.DataFrame(rows).to_csv(f'{ROOT}/data/interim/topic_k_selection.csv', index=False)
