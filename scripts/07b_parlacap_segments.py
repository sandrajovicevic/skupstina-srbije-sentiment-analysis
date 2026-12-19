"""Korak 6b (provera robusnosti): ParlaCAP na segmentima (≤5 rečenica) jer 84% reči leži u izlaganjima > 512 tokena."""
import os, json, numpy as np, pandas as pd, torch
from transformers import AutoTokenizer, AutoModelForSequenceClassification
from model_utils import model_path
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REV = json.load(open(f'{ROOT}/data/models_revisions.json'))
G = pd.read_csv(f'{ROOT}/data/processed/segments_topics.csv')
p = model_path('classla/ParlaCAP-Topic-Classifier')
tok = AutoTokenizer.from_pretrained(p); m = AutoModelForSequenceClassification.from_pretrained(p).eval()
torch.set_num_threads(os.cpu_count())
texts = G.text.astype(str).tolist(); order = np.argsort([len(t) for t in texts]); out = [None] * len(texts)
with torch.inference_mode():
    for i in range(0, len(order), 16):
        idx = order[i:i + 16]
        enc = tok([texts[j] for j in idx], padding=True, truncation=True, max_length=512, return_tensors='pt')
        for j, r in zip(idx, torch.softmax(m(**enc).logits, -1).numpy()): out[j] = r
P = np.vstack(out)
G['cap_seg'] = [m.config.id2label[i] for i in P.argmax(1)]; G['cap_seg_conf'] = P.max(1)
G['cap_seg_final'] = np.where(G.cap_seg_conf < 0.60, 'Mix', G.cap_seg)
G[['seg_id', 'cap_seg', 'cap_seg_conf', 'cap_seg_final']].to_csv(f'{ROOT}/data/processed/segments_parlacap.csv', index=False)
w = G.groupby('cap_seg_final').n_words.sum().sort_values(ascending=False); print((w / w.sum()).round(3))
