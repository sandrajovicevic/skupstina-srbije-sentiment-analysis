"""Preuzimanje modela sa fiksiranom revizijom (commit hash) – beleži revizije u models_revisions.json."""
import json, os
from huggingface_hub import snapshot_download, HfApi
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODELS = {
 'classla/xlm-r-parlasent': ['*.json', 'model.safetensors', 'sentencepiece.bpe.model', 'README.md'],
 'classla/bcms-bertic-parlasent-bcs-ter': ['*.json', 'model.safetensors', 'vocab.txt', 'README.md'],
 'classla/ParlaCAP-Topic-Classifier': ['*.json', 'model.safetensors', 'sentencepiece.bpe.model', 'README.md'],
 'BAAI/bge-m3': ['*.json', 'pytorch_model.bin', 'sentencepiece.bpe.model', 'README.md', '1_Pooling/*', 'modules.json'],
}
api = HfApi(); rev = {}
for m, pats in MODELS.items():
    info = api.model_info(m)
    p = snapshot_download(m, revision=info.sha, allow_patterns=pats)
    rev[m] = dict(sha=info.sha, path=p)
    print(m, info.sha, flush=True)
json.dump(rev, open(f'{ROOT}/data/models_revisions.json', 'w'), indent=1)
