"""Korak 2b: parsiranje stenograma u pasuse sa govornikom, vremenom, tipom.

Izlaz: data/interim/paragraphs.csv  (jedan red = jedan pasus tela stenograma)
       data/interim/corrections_log.csv  (sve ispravke imena/oznaka/vremena)
"""
import json, re, os, csv
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UP = r'(?:Lj|Nj|Dž|[A-ZČĆŽŠĐ])'
LABEL = re.compile(rf'^({UP}(?:{UP}|[\-\. ])+?)\s*(?:\(([^)]*)\))?\s*:\s*(?:\(([^)]*)\)\s*:\s*)?(.*)$')
TAPE = re.compile(r'^(\d+)/(\d+)\s+[A-ZČĆŽŠĐ][A-Za-zČĆŽŠĐčćžšđ]*/[A-Za-zČĆŽŠĐčćžšđ]+(?:\s+(.*))?$')
INTERJ = re.compile(r'^\(([A-ZČĆŽŠĐ][^():]{2,60}?):\s*(.*)\)\s*$')
STAGE = re.compile(r'^\((.*)\)\.?\s*$')
ROLL = re.compile(r'^(?:SRĐAN SMILjANIĆ:\s*)?[A-ZČĆŽŠĐ][a-zčćžšđ]+(?:\s+[A-Za-zČĆŽŠĐčćžšđ\.]+){1,4}\s+[–-]\s+(?:Aleksandar Čupić|Stojan Radenović|[Oo]dsutan|[Oo]dsutna|[Uu]zdržan|[Uu]zdržana|ne želi|dr Marija|Miloš Vučević|Marija Bjelobrk|.*(?:Bjelobrk|Vučević|Valentik|Raguš|Gujon)).*$')

# --- ispravke imena (svaka se beleži u log) ---
NAME_FIX = {
    'Jova Bakić': ('Jovo Bakić', 'oznaka "JOVA BAKIĆ" (dan 3); u prozivci i ostalim oznakama "Jovo Bakić"'),
    'Petar Mitev': ('Petar Mitov', 'oznaka "PETAR MITEV" (dan 2); prozivka: "Mitov Petar"; ista formula obraćanja kao ostale oznake PETAR MITOV'),
    'Aleksandar Neškoivić': ('Aleksandar Nešković', 'oznaka "ALEKSANDAR NEŠKOIVIĆ"; prozivka: "Nešković Aleksandar"'),
    'Ana Brbanić': ('Ana Brnabić', 'upadica "(Ana Brbanić: ...)"; nema poslanika tog imena u prozivci; Ana Brnabić jeste'),
}

def title(s):
    out = []
    for w in s.split():
        out.append('-'.join(x[:1] + x[1:].lower() for x in w.split('-')))
    return ' '.join(out)

def parse_time(s):
    """'14.10–14.20' -> (850, 860) u minutama."""
    if not s: return None
    s0 = s
    s = s.replace('. ', '.').replace('12-15', '12.15')
    m = re.findall(r'(\d{1,2})\.(\d{2})', s)
    if len(m) < 2: return None
    (h1, m1), (h2, m2) = m[0], m[1]
    a, b = int(h1) * 60 + int(m1), int(h2) * 60 + int(m2)
    if b < a and int(h2) == 0: b += 24 * 60
    return a, b

log = []
rows = []
for d in (1, 2, 3):
    P = json.load(open(f'{ROOT}/data/interim/dan{d}_paragraphs.json', encoding='utf-8'))
    # telo počinje posle "* *"
    start = next(i for i, p in enumerate(P) if p.strip() == '* *') + 1
    chair = 'Stojan Radenović'
    speaker, raw_label, turn = None, None, 0
    tape, tape_iv = '1/1', (10 * 60 + 5, 10 * 60 + 15)  # sednica počinje u 10.05; prva traka bez oznake
    prev_start = tape_iv[0]
    tape_parts = {}
    for i in range(start, len(P)):
        p = P[i]
        rec = dict(day=d, para=i, text=p, ptype='speech', speaker=None, raw_label=None, turn=None,
                   tape=None, chair=chair, interj_author=None)
        mt = TAPE.match(p)
        if mt:
            tape = f'{mt.group(1)}/{mt.group(2)}'
            iv = parse_time(mt.group(3)) if mt.group(3) else None
            if iv:
                fixed = None
                if d == 1 and tape == '6/1':  # "12.20 – 14.30" između 5/1 (14.10–14.20) i 7/1 (14.30–14.40)
                    fixed = (14 * 60 + 20, 14 * 60 + 30)
                    log.append(dict(kind='vreme', day=d, para=i, original=p, corrected='6/1 14.20 – 14.30',
                                    evidence='prethodna traka 5/1 14.10–14.20, sledeća 7/1 14.30–14.40; "12.20" je skok unazad'))
                if '12-15' in (mt.group(3) or ''):
                    log.append(dict(kind='vreme', day=d, para=i, original=p, corrected='14/1 12.15 – 12.25',
                                    evidence='format "12-15" umesto "12.15"; prethodna 13/1 12.05–12.15'))
                if fixed: iv = fixed
                if iv[0] < prev_start - 5:
                    log.append(dict(kind='vreme-UPOZORENJE', day=d, para=i, original=p, corrected='', evidence='skok unazad, nije ispravljeno'))
                tape_iv = iv; prev_start = iv[0]
            rec['ptype'] = 'tape'; rec['tape'] = tape
            rows.append(rec); continue
        rec['tape'] = tape; rec['tape_start'], rec['tape_end'] = tape_iv
        if re.match(r'^\*[\s\*]*$', p):
            rec['ptype'] = 'separator'; rows.append(rec); continue
        mi = INTERJ.match(p)
        if mi:
            a = mi.group(1).strip()
            if re.fullmatch(r'[A-ZČĆŽŠĐj\s\-]+', a): a = title(a)
            if a in NAME_FIX:
                log.append(dict(kind='ime', day=d, para=i, original=a, corrected=NAME_FIX[a][0], evidence=NAME_FIX[a][1]))
                a = NAME_FIX[a][0]
            if a in ('Predsedavajući', 'Predsednik', 'Predsedavajuća'):
                a = chair
            if a.startswith('Narodni poslanici') or a.startswith('Poslanici') or a.startswith('Narodni poslanik') or a.startswith('Narodna poslanica'):
                # kolektivna ili anonimna upadica: scenska napomena + nepoznat autor
                rec['ptype'] = 'interjection'; rec['interj_author'] = 'Nepoznat poslanik'
                if a.startswith('Narodni poslanici') or a.startswith('Poslanici'):
                    rec['ptype'] = 'stage'
            else:
                rec['ptype'] = 'interjection'; rec['interj_author'] = a
            rec['speaker'] = speaker; rec['turn'] = turn; rec['interj_text'] = mi.group(2)
            rows.append(rec); continue
        ms = STAGE.match(p)
        if ms and ':' not in ms.group(1)[:40]:
            rec['ptype'] = 'stage'; rec['speaker'] = speaker; rec['turn'] = turn
            rows.append(rec); continue
        ml = LABEL.match(p)
        if ml and len(ml.group(1).split()) <= 4:
            lab = ml.group(1).strip(); paren = ml.group(2) or ml.group(3)
            raw_label = lab + (f' ({paren})' if paren else '')
            if lab in ('PREDSEDAVAJUĆI', 'PREDSEDAVAJUĆA', 'PREDSEDNIK'):
                if paren and paren.strip() not in ('Stojan Radenović',):
                    chair = paren.strip()
                if lab == 'PREDSEDNIK' and chair == 'Stojan Radenović':
                    log.append(dict(kind='oznaka', day=d, para=i, original='PREDSEDNIK', corrected='PREDSEDAVAJUĆI (Stojan Radenović)',
                                    evidence='predsednik Skupštine još nije izabran (izabran tek 19.11, pasus 660 dana 3); sednicom predsedava Radenović'))
                sp = chair; role = 'chair'
            else:
                sp = title(lab)
                if sp in NAME_FIX:
                    log.append(dict(kind='ime', day=d, para=i, original=lab, corrected=NAME_FIX[sp][0], evidence=NAME_FIX[sp][1]))
                    sp = NAME_FIX[sp][0]
                role = 'secretary' if sp == 'Srđan Smiljanić' else 'mp'
            speaker = sp; turn += 1
            rec['text'] = ml.group(4); rec['raw_label'] = raw_label; rec['label_para'] = True
            rec['chair'] = chair
        rec['speaker'] = speaker; rec['turn'] = turn; rec['raw_label'] = raw_label
        rec['chair'] = chair
        if ROLL.match(p) or ROLL.match(rec['text'] or ''):
            rec['ptype'] = 'rollcall'
        if re.match(r'^\(Sednica je', p): rec['ptype'] = 'stage'
        rows.append(rec)
    # interpolacija vremena unutar traka
df = pd.DataFrame(rows)
df['tape_no'] = df['tape'].fillna('1/1').str.split('/').str[0].astype(int)
# vreme: unutar iste trake (svih podtraka x/1, x/2, x/3) linearno između početka i kraja
out = []
for (d, t), g in df.groupby(['day', 'tape_no'], sort=False):
    n = len(g)
    a = g['tape_start'].dropna().iloc[0] if g['tape_start'].notna().any() else None
    b = g['tape_end'].dropna().iloc[0] if g['tape_end'].notna().any() else None
    for k, idx in enumerate(g.index):
        df.loc[idx, 'minute'] = (a + (b - a) * k / max(n, 1)) if a is not None else None
df['clock'] = df['minute'].apply(lambda m: '' if pd.isna(m) else f'{int(m // 60) % 24:02d}:{int(m % 60):02d}')
os.makedirs(f'{ROOT}/data/interim', exist_ok=True)
df.to_csv(f'{ROOT}/data/interim/paragraphs.csv', index=False)
pd.DataFrame(log).drop_duplicates().to_csv(f'{ROOT}/data/interim/corrections_log.csv', index=False)
print(df.ptype.value_counts())
print(df[df.ptype == 'speech'].groupby('speaker').size().sort_values(ascending=False).head(60))
print(pd.DataFrame(log).drop_duplicates()[['kind', 'day', 'para', 'original', 'corrected']])
