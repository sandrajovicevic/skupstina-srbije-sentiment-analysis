"""Korak 8: pokazatelji sukoba direktno iz stenograma (bez modela)."""
import os, re
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.makedirs(f'{ROOT}/data/interim', exist_ok=True)
P = pd.read_csv(f'{ROOT}/data/interim/paragraphs.csv')
S = pd.read_csv(f'{ROOT}/data/processed/sentences.csv')
spk = pd.read_csv(f'{ROOT}/data/processed/speakers_blocs.csv')
bloc = dict(zip(spk.speaker, spk.bloc))
CHAIRS = {'Stojan Radenović', 'Aleksandar Čupić', 'Nada Macura'}
out = f'{ROOT}/data/processed/conflict'
os.makedirs(out, exist_ok=True)

# ---- 1. Upadice: autor -> govornik koji je imao reč ----
I = S[S.kind == 'upadica'].groupby(['day', 'para']).agg(author=('speaker', 'first'), interrupted=('interrupted_speaker', 'first'),
                                                        clock=('clock', 'first'), minute=('minute', 'first'), text=('text', ' '.join)).reset_index()
I['author_bloc'] = I.author.map(bloc).fillna('Nepoznato')
# odgovor na pitanje predsedavajućeg ("Da li želite da se Skupština izjasni?" -> "(Ana Brnabić: Ne.)") nije prekid
P3 = {d: P[P.day == d].set_index('para') for d in (1, 2, 3)}
def is_answer(r):
    prev = P3[r.day].loc[:r.para - 1]
    prev = prev[prev.ptype.isin(['speech'])].tail(1)
    q = (not prev.empty) and str(prev.text.iloc[0]).strip().endswith('?') and prev.speaker.iloc[0] in CHAIRS
    return bool(q and len(str(r.text)) < 40)
I['is_answer_to_chair'] = I.apply(is_answer, axis=1)
I['is_interruption'] = ~I.is_answer_to_chair
I['interrupted_bloc'] = I.interrupted.map(bloc).fillna('Nepoznato')
I.to_csv(f'{out}/interjections.csv', index=False)
pd.crosstab(I[I.is_interruption].author_bloc, I[I.is_interruption].interrupted_bloc, margins=True).to_csv(f'{out}/interjection_matrix_bloc.csv')
I.groupby(['author', 'interrupted']).size().sort_values(ascending=False).rename('n').to_csv(f'{out}/interjection_pairs.csv')

# ---- 2. Opomene i upozorenja koje izriče predsedavajući ----
C = S[S.speaker.isin(CHAIRS) & (S.kind == 'govor')].copy()
OPOM = re.compile(r'(izričem\w*\s+(?:vam\s+)?(?:\w+\s+)?opomen|izreći\w*\s+(?:vam\s+)?opomen|dobijate\s+(?:\w+\s+)?opomen|dajem\s+(?:vam\s+)?(?:\w+\s+)?opomen|opomena\s+(?:za|poslanik|narodn)|(?:prvu|drugu|treću)\s+opomenu)', re.I)
UPOZ = re.compile(r'(upozoravam|izričem\w*\s+(?:vam\s+)?upozorenj|dobijate\s+upozorenj|dajem\s+(?:vam\s+)?upozorenj)', re.I)
C['opomena'] = C.text.str.contains(OPOM)
C['upozorenje'] = C.text.str.contains(UPOZ) & ~C['opomena']
C[C.opomena | C.upozorenje][['sent_id', 'day', 'para', 'clock', 'speaker', 'opomena', 'upozorenje', 'text']].to_csv(f'{out}/chair_sanctions_candidates.csv', index=False)

# ---- 3. Povreda Poslovnika, replike ----
# (a) prijava povrede: izlaganje (turn) poslanika čije prve 3 rečenice pozivaju na povredu Poslovnika / član Poslovnika
M = S[(S.kind == 'govor') & ~S.speaker.isin(CHAIRS)].copy()
M['k'] = M.groupby(['day', 'turn']).cumcount()
POV = re.compile(r'(povred\w*\s+Poslovnik|reklamiram\s+(?:član|povred)|ukaž\w*\s+na\s+povredu|povreda\s+člana|javljam se po (?:povredi|povedi)|po povredi Poslovnika)', re.I)
REP = re.compile(r'(replik)', re.I)
first = M[M.k < 3].groupby(['day', 'turn']).agg(speaker=('speaker', 'first'), clock=('clock', 'first'), minute=('minute', 'first'),
                                                 head=('text', ' '.join)).reset_index()
first['povreda'] = first['head'].str.contains(POV)
first['replika'] = first['head'].str.contains(r'(?:pravo na repliku|replik\w* (?:gospod|poslanik|koleg|na)|javio sam se za repliku|u replici)', case=False) & ~first.povreda
first['bloc'] = first.speaker.map(bloc)
first.to_csv(f'{out}/turn_types.csv', index=False)
# (b) zahtevi iz klupa (upadice "Povreda Poslovnika", "Replika")
I['zahtev_povreda'] = I.text.str.contains(r'povred\w* poslovnik|po kom članu|koji član', case=False)
I['zahtev_replika'] = I.text.str.contains(r'replik', case=False)
I.to_csv(f'{out}/interjections.csv', index=False)

# ---- 4. Scenske napomene po vremenu ----
st = pd.read_csv(f'{ROOT}/data/processed/stage_notes.csv')
def cat(n):
    n = str(n).lower()
    if 'dobacuj' in n or 'u glas' in n: return 'dobacivanje'
    if 'kašlj' in n: return 'kašljanje'
    if 'aplaud' in n or 'aplauz' in n: return 'aplauz'
    if 'smeje' in n: return 'smeh'
    if 'ustali' in n: return 'protest (ustajanje)'
    if 'mikrofon' in n: return 'isključen mikrofon'
    if 'pauz' in n or 'sednica je' in n or 'himn' in n or 'ćutanj' in n or 'dan rada' in n: return 'proceduralno'
    return 'ostalo'
st['category'] = st.note.apply(cat)
st.to_csv(f'{out}/stage_notes_categorized.csv', index=False)

print('upadica:', len(I)); print(pd.crosstab(I.author_bloc, I.interrupted_bloc, margins=True))
print('opomena kandidata:', C.opomena.sum(), 'upozorenja kandidata:', C.upozorenje.sum())
print('izlaganja-povreda:', first.povreda.sum(), 'replike:', first.replika.sum())
print(first[first.povreda].groupby(['bloc']).size())
print(st.category.value_counts())
