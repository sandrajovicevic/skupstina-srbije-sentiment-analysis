"""Pomoćne funkcije: lokacija modela sa fiksiranom revizijom (commit hash) iz data/models_revisions.json.

U JSON-u se čuva samo revizija (sha); putanja do lokalnog keša se određuje u trenutku pokretanja,
pa repozitorijum ne zavisi od mašine na kojoj je analiza prvi put pokrenuta.
"""
import json, os
from huggingface_hub import snapshot_download

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REV_FILE = f'{ROOT}/data/models_revisions.json'

# koji fajlovi su potrebni za svaki model (da se ne preuzimaju optimizator, TF/ONNX težine i sl.)
PATTERNS = {
    'classla/xlm-r-parlasent': ['*.json', 'model.safetensors', 'sentencepiece.bpe.model', 'README.md'],
    'classla/bcms-bertic-parlasent-bcs-ter': ['*.json', 'model.safetensors', 'vocab.txt', 'README.md'],
    'classla/ParlaCAP-Topic-Classifier': ['*.json', 'model.safetensors', 'sentencepiece.bpe.model', 'README.md'],
    'BAAI/bge-m3': ['*.json', 'pytorch_model.bin', 'sentencepiece.bpe.model', 'README.md', '1_Pooling/*', 'modules.json'],
    'te-sla/serbian-emotion-teslaxlm': ['*.json', 'model.safetensors', 'README.md'],
}


def revisions():
    return json.load(open(REV_FILE, encoding='utf-8'))


def model_path(name):
    """Putanja do lokalne kopije modela `name` na fiksiranoj reviziji (preuzima se samo ako nije u kešu)."""
    kw = dict(repo_id=name, revision=revisions()[name]['sha'], allow_patterns=PATTERNS[name])
    try:
        return snapshot_download(local_files_only=True, **kw)
    except Exception:
        return snapshot_download(**kw)
