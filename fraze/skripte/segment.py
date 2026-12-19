"""Split the three transcripts into speaker-attributed sentences.
Usage: python3 -I segment.py <txtdir> <out.jsonl>
Units: each speaker turn ("NAME:" label) and each interjection "(Name: ...)" inside a turn.
Stage notes in parentheses without a speaker are dropped. Tape markers give clock time.
"""
import sys, re, json

UP = 'A-ZČĆŽŠĐ'
LABEL = re.compile(r'^\s*((?:[' + UP + r'][' + UP + r'jJ\.\-]*\s*){1,6}(?:\([^)]{0,80}\))?)\s*:')
MARK = re.compile(r'^\s*(\d{1,3})/(\d{1,2})\s+([A-ZČĆŽŠĐ][A-ZČĆŽŠĐj]{0,3}/[A-ZČĆŽŠĐ][A-ZČĆŽŠĐj]{0,3})(.*)$')
TIME = re.compile(r'(\d{1,2})[.,:](\d{2})')
ABBR = re.compile(r'(?:\b(?:tj|npr|dr|mr|prof|gđa|gđ|g|br|str|čl|st|tzv|itd|sl|god|min|v|vs|ul|bul|pok|sv|sr|prim|red|ing|dipl|mil|mlrd|kn|din|tačk)\.|\b\d+\.|\b[A-ZČĆŽŠĐ]\.)$')

def canon(raw):
    raw = re.sub(r'\s+', ' ', raw.strip())
    m = re.match(r'(PREDSEDNIK|PREDSEDAVAJUĆ\w*)(?: \((.+)\))?$', raw)
    if m:
        return m.group(1), True
    fix = {'JOVA BAKIĆ': 'JOVO BAKIĆ', 'PETAR MITEV': 'PETAR MITOV', 'ALEKSANDAR NEŠKOIVIĆ': 'ALEKSANDAR NEŠKOVIĆ'}
    return fix.get(raw, raw), False

def title(name):
    return ' '.join(w[:1] + w[1:].lower() for w in name.split())

def sentences(text):
    text = re.sub(r'\s+', ' ', text).strip()
    if not text:
        return []
    parts, cur = [], ''
    for tok in re.split(r'(?<=[.!?…])\s+', text):
        cur = (cur + ' ' + tok).strip() if cur else tok
        # merge when the current chunk ends in an abbreviation/ordinal number
        if ABBR.search(cur):
            continue
        parts.append(cur)
        cur = ''
    if cur:
        parts.append(cur)
    return [p for p in parts if re.search(r'[A-Za-zČĆŽŠĐčćžšđ]{2,}', p)]

def chair_name(day, para, raw_label):
    if day == '19' and raw_label.startswith('PREDSEDNIK'):
        return 'Aleksandar Čupić (predsednik NS)'
    if raw_label.startswith('PREDSEDAVAJUĆA'):
        return 'Nada Macura (predsedavajuća)'
    if day == '19' and para >= 752:
        return 'Aleksandar Čupić (predsednik NS)'
    return 'Stojan Radenović (predsedavajući)'

def main(txtdir, out):
    rows = []
    sid = 0
    for day in ['17', '18', '19']:
        P = open(f'{txtdir}/d{day}.txt', encoding='utf-8').read().split('\n')
        speaker, is_chair, raw_lab = None, False, None
        tape, clock = None, None
        for i, par in enumerate(P, 1):
            mk = MARK.match(par)
            if mk:
                tape = f"{mk.group(1)}/{mk.group(2)}"
                t = TIME.search(mk.group(4))
                if t:
                    clock = int(t.group(1)) * 60 + int(t.group(2))
                continue
            m = LABEL.match(par)
            body = par
            if m:
                raw_lab = re.sub(r'\s+', ' ', m.group(1).strip())
                speaker, is_chair = canon(raw_lab)
                body = par[m.end():]
                if speaker == 'PREDSEDNIK' or speaker.startswith('PREDSEDAVAJUĆ'):
                    is_chair = True
            if speaker is None or not body.strip():
                continue
            name = chair_name(day, i, raw_lab) if is_chair else title(speaker)
            # interjections attributed to their author
            for im in re.finditer(r'\(([^()]*)\)', body):
                mm = re.match(r'\s*([A-ZČĆŽŠĐ][\wčćžšđ]+(?:\s+[A-ZČĆŽŠĐ][\wčćžšđ\-]+){0,3})\s*:\s*(.+)$', im.group(1))
                if mm and not re.match(r'(Sa mesta|Iz sale|Neko|Poslanic|Narodn|Glasovi|Žamor)', mm.group(1)):
                    who = mm.group(1).replace('Jova Bakić', 'Jovo Bakić').replace('Ana Brbanić', 'Ana Brnabić')
                    if re.sub(r'(?<=[LN])j', '', who).isupper():
                        who = title(who)
                    if who in ('Predsedavajući', 'Predsednik', 'Predsedavajuća'):
                        who = chair_name(day, i, who.upper())
                    for s in sentences(mm.group(2)):
                        sid += 1
                        rows.append(dict(id=sid, day=day, para=i, tape=tape, clock=clock, speaker=who, chair='(predsed' in who, kind='upadica', text=s))
            clean = re.sub(r'\([^()]*\)', ' ', body)
            for s in sentences(clean):
                sid += 1
                rows.append(dict(id=sid, day=day, para=i, tape=tape, clock=clock, speaker=name, chair=is_chair, kind='govor', text=s))
    with open(out, 'w', encoding='utf-8') as f:
        for r in rows:
            r['words'] = len(re.findall(r'[\wčćžšđČĆŽŠĐ]+', r['text']))
            f.write(json.dumps(r, ensure_ascii=False) + '\n')
    print('sentences:', len(rows))

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
