"""Preuzimanje modela sa fiksiranom revizijom (commit hash).

Ako je model već u data/models_revisions.json, preuzima se TAČNO ta revizija (ponovljivost).
Ako nije, uzima se trenutna revizija i upisuje se u JSON.
"""
import json, os
from huggingface_hub import HfApi
from model_utils import PATTERNS, REV_FILE, model_path

rev = json.load(open(REV_FILE, encoding='utf-8')) if os.path.exists(REV_FILE) else {}
api = HfApi()
for name in PATTERNS:
    if name not in rev:
        rev[name] = dict(sha=api.model_info(name).sha)
        json.dump(rev, open(REV_FILE, 'w', encoding='utf-8'), indent=1)
    print(name, rev[name]['sha'], '->', model_path(name), flush=True)
