"""Korak 2c: blokovi, rečenice (jedinica za sentiment) i segmenti (≤5 rečenica, za teme i emocije)."""
import json, re, os
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.makedirs(f'{ROOT}/data/interim', exist_ok=True)
df = pd.read_csv(f'{ROOT}/data/interim/paragraphs.csv')
votes = json.load(open(f'{ROOT}/data/interim/rollcall_president.json', encoding='utf-8'))

# ---------- ručne ispravke posle pregleda ----------
# NAPOMENA: indeksi pasusa ispod su specifični za ove tri stenograme (utvrđeni ručnim pregledom); za druge sednice se moraju ponovo utvrditi.
# Dan 3, pasusi 2173–2174: posle prozivke nema oznake "PREDSEDNIK:", a tekst ("Molim vas da sačekate rezultate…",
# "Deset minuta pauza.") može izgovoriti samo predsedavajući -> pripisano Aleksandru Čupiću.
fix = (df.day == 3) & (df.para.isin([2173, 2174]))
df.loc[fix, 'speaker'] = 'Aleksandar Čupić'
df.loc[fix, 'turn'] = df.loc[fix, 'turn'] + 0.5
# Prozivke (dan 3: 400–655 izbor predsednika; 1915–2172 izbor potpredsednika): sve što nije oznaka drugog govornika
ROLLLINE = re.compile(r'^(?:SRĐAN SMILjANIĆ:\s*)?[A-ZČĆŽŠĐ][a-zčćžšđ]+(?:\s+[A-Za-zČĆŽŠĐčćžšđ\.]+){1,4}\s*[–-]\s*.+$')
win = (df.day == 3) & (((df.para >= 400) & (df.para <= 655)) | ((df.para >= 1915) & (df.para <= 2172)))
rl = win & df.text.astype(str).str.match(ROLLLINE) & (df.ptype.isin(['speech', 'rollcall']))
df.loc[rl, 'ptype'] = 'rollcall'
df.loc[rl, 'speaker'] = 'Srđan Smiljanić'
corr = pd.read_csv(f'{ROOT}/data/interim/corrections_log.csv')
corr = corr[corr.kind != 'govornik']          # idempotentno: ranije dopisani redovi ove skripte se brišu pre ponovnog dopisivanja
corr = pd.concat([corr, pd.DataFrame([dict(kind='govornik', day=3, para='2173–2174', original='bez oznake (u nastavku prozivke)',
        corrected='Aleksandar Čupić (PREDSEDNIK)', evidence='najava pauze i rezultata – ovlašćenje predsedavajućeg; sledeća oznaka 2177 PREDSEDNIK')])])
corr.to_csv(f'{ROOT}/data/interim/corrections_log.csv', index=False)

# ---------- blokovi ----------
AV, SL, MIN, CH, UNK, SEC = 'AV – Srbija pobeđuje', 'Studentska lista', 'Manjinske liste', 'Predsedavajući', 'Nepoznato', 'Generalni sekretar'
CHAIRS = {'Stojan Radenović', 'Aleksandar Čupić', 'Nada Macura'}
manual = {
    # ime: (blok, dokaz)
    'Balint Pastor': (MIN, 'd1p94: "narodni poslanici Saveza vojvođanskih Mađara podneli…"; d1p17 lista "Savez vojvođanskih Mađara – dr Balint Pastor"; glasao za Čupića'),
    'Usame Zukorlić': (MIN, 'd2p356: "Stranka pravde i pomirenja donela odluku da podrži kandidata Studentske liste"; d2p…: "sa moje liste nije ušla"; glasao za Čupića'),
    'Šaip Kamberi': (MIN, 'potvrdio autor analize: predsednik Partije za demokratsko delovanje (PDD, albanska manjinska stranka); prozivka: uzdržan; d2p488–492 govori o položaju Albanaca u Preševskoj dolini'),
    'Ana Brnabić': (AV, 'odsutna pri prozivci; d1p485–486 govori o "nama" sa liste AV – Ujedinjena Srbija nasuprot "vi sa Studentske liste"; d2p340 "šefa naše poslaničke grupe" (Vučić)'),
    'Milenko Jovanov': (AV, 'odsutan pri prozivci; d1p83 zamenik predsednika poslaničke grupe "Aleksandar Vučić – Srbija pobeđuje"; d1p539 govori u ime te grupe'),
    'Miloš Vučević': (AV, 'odsutan pri prozivci; d2p186 "mi sa liste Aleksandar Vučić – Srbija pobeđuje"; kandidat te liste za potpredsednika (d3p731)'),
    'Petar Mitov': (SL, 'odsutan pri prozivci; d3p23 predsedavajući: "pripadaju ovoj opciji Studenti pobeđuju – Petar Mitov, Zoran Đajić, Dražen Drašković…"'),
    'Adem Mavrić': (SL, 'd3p730 "Adem Mavrić, izabran sa Izborne liste Studentska lista"; glasao za Čupića'),
    'Nataša Tasić Knežević': (AV, 'glasala za Radenovića; d3p1740 brani "1.700.000 ljudi koji su glasali za Aleksandra Vučića"; pripadnica SNS (potvrdio autor analize)'),
    'Samir Tandir': (AV, 'glasao za Radenovića; podrška TV Informer, kritika SL; pripadnik SNS (potvrdio autor analize)'),
    'Sara El Sarag': (SL, 'prozivka 19.11: "El Sarag Sarah – Aleksandar Čupić" (ime u prozivci napisano Sarah)'),
    'Nepoznat poslanik': (UNK, 'upadica "(Narodni poslanik: …)" bez imena'),
}
def vote_of(name):
    parts = name.split()
    for k, v in votes.items():
        ks = k.replace('prof. dr ', '').replace('dr ', '').replace('prim. ', '').replace('doc. ', '').split()
        if ks and ks[0] == parts[-1] and parts[0] in ks: return v
        if ks and ' '.join(ks[:-1]) == ' '.join(parts[1:]) and ks[-1] == parts[0]: return v
    return None
names = set(df.loc[df.ptype == 'speech', 'speaker'].dropna()) | set(df.loc[df.ptype == 'interjection', 'interj_author'].dropna())
srows = []
for n in sorted(names):
    v = vote_of(n)
    if n in CHAIRS: b, ev = CH, f'predsedava sednicom u ovim delovima; glas pri izboru predsednika: {v}'
    elif n == 'Srđan Smiljanić': b, ev = SEC, 'čita prozivku (generalni sekretar / zamenik) – izostavljen iz analize'
    elif n in manual: b, ev = manual[n]
    elif v and 'Čupić' in v: b, ev = SL, f'prozivka 19.11: glasao/la za Aleksandra Čupića'
    elif v and 'Radenović' in v: b, ev = AV, f'prozivka 19.11: glasao/la za Stojana Radenovića'
    else: b, ev = UNK, f'prozivka: {v}'
    srows.append(dict(speaker=n, bloc=b, rollcall_vote=v, evidence=ev))
spk = pd.DataFrame(srows)
bloc = dict(zip(spk.speaker, spk.bloc))

# ---------- rečenice ----------
ABBR = {'dr', 'mr', 'prof', 'tzv', 'npr', 'tj', 'br', 'sl', 'st', 'čl', 'gosp', 'g', 'ul', 'doc', 'prim', 'mil', 'mlrd', 'odn', 'sv', 'tač', 'red', 'str', 'gđa', 'gđe', 'gđo', 'inž', 'dipl', 'akad', 'mn', 'oko', 'vs', 'up'}
ORD_NEXT = {'Poslovnika', 'Poslovnik', 'Ustava', 'Zakona', 'Kodeksa', 'Pravilnika', 'Ustavom', 'Poslovnikom', 'stav', 'tačka', 'tačke'}
INLINE_STAGE = re.compile(r'\s*\((Ne\.|Da\.|Isključen mikrofon\.|Narodna poslanica se obraća na \w+ jeziku\.|Pokazuje snimak\.)\)\s*')

def split_sentences(t):
    t = re.sub(r'\s+', ' ', t).strip()
    toks = re.finditer(r'([.!?…]+)(["“”»\)]*)\s+(?=["„“«\(]?[A-ZČĆŽŠĐ0-9])', t)
    out, last = [], 0
    for m in toks:
        pre = t[last:m.start()]
        w = re.findall(r'(\S+)$', pre)
        word = w[0].lower().strip('("„') if w else ''
        nxt = re.match(r'["„“«\(]?(\S+)', t[m.end():])
        nxtw = nxt.group(1).strip('.,;:()') if nxt else ''
        if m.group(1) == '.':
            if word in ABBR: continue
            if re.fullmatch(r'[a-zčćžšđ]', word) or re.fullmatch(r'[A-ZČĆŽŠĐ]', w[0] if w else ''): continue  # inicijal
            if re.fullmatch(r'\d+', word) and (nxtw in ORD_NEXT or nxtw[:1].islower()): continue
        out.append(t[last:m.end()].strip()); last = m.end()
    if t[last:].strip(): out.append(t[last:].strip())
    # redni broj stavke dnevnog reda ("1.") spaja se sa tekstom stavke
    merged = []
    for s in out:
        if merged and re.fullmatch(r'\d+\.', merged[-1]): merged[-1] += ' ' + s
        else: merged.append(s)
    return [s for s in merged if re.search(r'\w', s)]

stage_inline = []
sent = []
# spajanje pasusa koje je oznaka trake presekla usred rečenice (sledeći pasus počinje malim slovom)
df = df.reset_index(drop=True)
last_speech = None
drop = []
for i, r in df.iterrows():
    if r.ptype == 'speech' and last_speech is not None:
        L = df.loc[last_speech]
        t = str(r.text)
        if (L.day == r.day and L.turn == r.turn and L.speaker == r.speaker and re.match(r'^[a-zčćžšđ]', t)
                and not re.search(r'[.!?…]["“”»]?$', str(L.text).strip())):
            df.loc[last_speech, 'text'] = str(L.text).rstrip() + ' ' + t
            drop.append(i); continue
    if r.ptype == 'speech': last_speech = i
    elif r.ptype not in ('tape',): last_speech = None if r.ptype != 'separator' else last_speech
df = df.drop(index=drop)
print('spojeno pasusa preko oznake trake:', len(drop))
for _, r in df.iterrows():
    if r.ptype not in ('speech', 'interjection'): continue
    if r.ptype == 'interjection':
        who, txt, kind = r.interj_author, str(r.interj_text), 'upadica'
    else:
        who, txt, kind = r.speaker, str(r.text), 'govor'
    if who == 'Srđan Smiljanić' or not isinstance(who, str): continue
    for m in INLINE_STAGE.finditer(txt):
        stage_inline.append(dict(day=r.day, para=r.para, note=m.group(1), clock=r.clock, minute=r.minute, speaker=r.speaker))
    txt = INLINE_STAGE.sub(' ', txt).strip()
    if not txt or txt in ('nan',): continue
    for k, s in enumerate(split_sentences(txt)):
        sent.append(dict(day=r.day, para=r.para, turn=r.turn, speaker=who, bloc=bloc.get(who, UNK), kind=kind,
                         chair_at_time=r.chair, clock=r.clock, minute=r.minute, interrupted_speaker=(r.speaker if kind == 'upadica' else None),
                         text=s))
S = pd.DataFrame(sent)
S.insert(0, 'sent_id', [f's{i:05d}' for i in range(len(S))])
S['n_words'] = S.text.str.split().str.len()

# ---------- segmenti ----------
seg_ids, cur, prev_key, cnt = [], -1, None, 0
for _, r in S.iterrows():
    key = (r.day, r.turn, r.speaker, r.kind, r.para if r.kind == 'upadica' else None)
    if key != prev_key or cnt == 5:
        cur += 1; cnt = 0
    seg_ids.append(f'g{cur:05d}'); cnt += 1; prev_key = key
S['seg_id'] = seg_ids
G = S.groupby('seg_id').agg(day=('day', 'first'), turn=('turn', 'first'), speaker=('speaker', 'first'), bloc=('bloc', 'first'),
                            kind=('kind', 'first'), clock=('clock', 'first'), minute=('minute', 'first'), para_first=('para', 'first'),
                            n_sent=('sent_id', 'count'), n_words=('n_words', 'sum'), text=('text', ' '.join)).reset_index()
os.makedirs(f'{ROOT}/data/processed', exist_ok=True)
S.to_csv(f'{ROOT}/data/processed/sentences.csv', index=False)
G.to_csv(f'{ROOT}/data/processed/segments.csv', index=False)
spk['n_sentences'] = spk.speaker.map(S.speaker.value_counts()).fillna(0).astype(int)
spk['n_words'] = spk.speaker.map(S.groupby('speaker').n_words.sum()).fillna(0).astype(int)
spk.sort_values('n_words', ascending=False).to_csv(f'{ROOT}/data/processed/speakers_blocs.csv', index=False)
st = df[df.ptype == 'stage'][['day', 'para', 'clock', 'minute', 'speaker', 'text']].rename(columns={'text': 'note'})
st = pd.concat([st, pd.DataFrame(stage_inline)], ignore_index=True).sort_values(['day', 'para'])
st.to_csv(f'{ROOT}/data/processed/stage_notes.csv', index=False)
print('rečenica', len(S), 'segmenata', len(G), 'govornika', S.speaker.nunique())
print(S.groupby('bloc').agg(n=('sent_id', 'count'), w=('n_words', 'sum'), spk=('speaker', 'nunique')))
print(S.groupby('day').size())
print(spk.bloc.value_counts())
