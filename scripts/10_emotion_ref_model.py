"""Korak 7 (referenca): te-sla/serbian-emotion-teslaxlm (Plutchik, multi-label, max 128 tokena, treniran na Reddit/Twitter srpskom).
Rečenice se ocenjuju pojedinačno (da stanu u 128 tokena); segment dobija oznaku ako je ijedna rečenica iznad praga te oznake.
Prag po oznaci iz thresholds.json (izabran na validaciji autora modela). Ovo je SAMO referenca, ne ground truth."""
import os, json
import numpy as np, pandas as pd, torch
from transformers import AutoTokenizer, AutoModelForSequenceClassification
from model_utils import model_path
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REV = json.load(open(f'{ROOT}/data/models_revisions.json'))['te-sla/serbian-emotion-teslaxlm']
p = model_path('te-sla/serbian-emotion-teslaxlm'); thr = json.load(open(f'{p}/thresholds.json')); L = thr['labels']; T = np.array(thr['thresholds'])
S = pd.read_csv(f'{ROOT}/data/processed/sentences.csv')
tok = AutoTokenizer.from_pretrained(p); m = AutoModelForSequenceClassification.from_pretrained(p).eval()
torch.set_num_threads(os.cpu_count())
texts = S.text.astype(str).tolist(); order = np.argsort([len(t) for t in texts]); P = np.zeros((len(texts), len(L)), dtype=np.float32)
with torch.inference_mode():
    for i in range(0, len(order), 32):
        idx = order[i:i + 32]
        enc = tok([texts[j] for j in idx], padding=True, truncation=True, max_length=128, return_tensors='pt')
        P[idx] = torch.sigmoid(m(**enc).logits.float()).numpy()
        if i % 1280 == 0: print(i, flush=True)
S2 = S[['sent_id', 'seg_id']].copy()
for k, l in enumerate(L): S2[l] = P[:, k]
S2.to_csv(f'{ROOT}/data/emotion/ref_model_sentence_probs.csv', index=False)
seg = S2.groupby('seg_id')[L].max()
rel = seg.values / T                      # >=1 znači iznad praga
seg['ref_primary'] = [L[i] if r.max() >= 1 else 'none' for i, r in zip(range(len(seg)), rel) for i in [int(np.argmax(r))]]
for l in L: seg[f'ref_{l}'] = seg[l] >= T[L.index(l)]
seg.reset_index().to_csv(f'{ROOT}/data/emotion/ref_model_segments.csv', index=False)
print(seg.ref_primary.value_counts())
