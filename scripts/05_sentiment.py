"""Korak 3: sentiment za SVE rečenice sa dva modela.

xlm-r-parlasent: regresor 0–5. Mapiranje po model card-u (dokumentovano):
    3 kategorije = clip(round(x), 0, 5) // 2  -> 0 neg, 1 neu, 2 poz
  (numpy round = zaokruživanje na paran broj; efektivno x<1.5 neg, 1.5<=x<3.5 neu, x>=3.5 poz,
   osim tačnih granica 1.5->2 i 3.5->4, što je u skladu sa snippetom iz model card-a).
bcms-bertic-parlasent-bcs-ter: klasifikator sa 3 klase (id2label iz config-a).
"""
import os, json, time
import numpy as np, pandas as pd, torch
from transformers import AutoTokenizer, AutoModelForSequenceClassification
from model_utils import model_path

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REV = json.load(open(f'{ROOT}/data/models_revisions.json'))
torch.set_num_threads(os.cpu_count())
S = pd.read_csv(f'{ROOT}/data/processed/sentences.csv')
texts = S.text.astype(str).tolist()

def run(model_id, bs=32):
    p = model_path(model_id)
    tok = AutoTokenizer.from_pretrained(p)
    m = AutoModelForSequenceClassification.from_pretrained(p).eval()
    order = np.argsort([len(t) for t in texts])
    out = [None] * len(texts)
    t0 = time.time()
    with torch.inference_mode():
        for i in range(0, len(order), bs):
            idx = order[i:i + bs]
            enc = tok([texts[j] for j in idx], padding=True, truncation=True, max_length=512, return_tensors='pt')
            lo = m(**enc).logits.float().numpy()
            for j, row in zip(idx, lo): out[j] = row
            if i % (bs * 40) == 0: print(model_id, i, f'{time.time() - t0:.0f}s', flush=True)
    return np.vstack(out), m.config

xs, _ = run('classla/xlm-r-parlasent')
x = xs[:, 0]
S['xlmr_score'] = x
lab3 = {0: 'negative', 1: 'neutral', 2: 'positive'}
S['xlmr_label'] = [lab3[int(np.clip(np.round(v), 0, 5) // 2)] for v in x]

lo, cfg = run('classla/bcms-bertic-parlasent-bcs-ter')
id2 = {int(k): v.lower() for k, v in cfg.id2label.items()}
if any(v.startswith('label_') for v in id2.values()):
    # model card: predictions [0,1,2] -> ['Negative','Neutral','Positive']
    id2 = {0: 'negative', 1: 'neutral', 2: 'positive'}
pr = torch.softmax(torch.tensor(lo), -1).numpy()
S['bertic_label'] = [id2[i] for i in pr.argmax(1)]
for k, v in id2.items(): S[f'bertic_p_{v}'] = pr[:, k]
print('id2label bertic:', cfg.id2label)
S.to_csv(f'{ROOT}/data/processed/sentences_sentiment_raw.csv', index=False)
print(S.xlmr_label.value_counts(), S.bertic_label.value_counts())
