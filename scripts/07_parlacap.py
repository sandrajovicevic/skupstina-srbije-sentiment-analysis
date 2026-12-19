"""Korak 6: ParlaCAP (CAP glavne teme) na nivou IZLAGANJA (jedinica na kojoj je model treniran: govor).
Prema model card-u: predviđanja sa pouzdanošću < 0.60 označavaju se kao "Mix". Ulaz se seče na 512 tokena."""
import os, json
import numpy as np, pandas as pd, torch
from transformers import AutoTokenizer, AutoModelForSequenceClassification
from model_utils import model_path

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REV = json.load(open(f'{ROOT}/data/models_revisions.json'))
S = pd.read_csv(f'{ROOT}/data/processed/sentences.csv')
S = S[S.kind == 'govor']
T = S.groupby(['day', 'turn']).agg(speaker=('speaker', 'first'), bloc=('bloc', 'first'), para=('para', 'first'),
                                    n_words=('n_words', 'sum'), text=('text', ' '.join)).reset_index()
p = model_path('classla/ParlaCAP-Topic-Classifier')
tok = AutoTokenizer.from_pretrained(p); m = AutoModelForSequenceClassification.from_pretrained(p).eval()
torch.set_num_threads(os.cpu_count())
probs = []
order = np.argsort(T.text.str.len().values)
out = [None] * len(T)
with torch.inference_mode():
    for i in range(0, len(order), 8):
        idx = order[i:i + 8]
        enc = tok([T.text.iloc[j] for j in idx], padding=True, truncation=True, max_length=512, return_tensors='pt')
        pr = torch.softmax(m(**enc).logits, -1).numpy()
        for j, r in zip(idx, pr): out[j] = r
P = np.vstack(out)
lab = [m.config.id2label[i] for i in P.argmax(1)]
T['cap_label'] = lab; T['cap_conf'] = P.max(1)
T['cap_label_final'] = np.where(T.cap_conf < 0.60, 'Mix', T.cap_label)
T['n_tokens_truncated'] = [len(tok(t, truncation=False)['input_ids']) > 512 for t in T.text]
T.drop(columns='text').to_csv(f'{ROOT}/data/processed/turns_parlacap.csv', index=False)
w = T.groupby('cap_label_final').n_words.sum().sort_values(ascending=False)
print((w / w.sum()).round(3)); print(T.cap_label_final.value_counts())
