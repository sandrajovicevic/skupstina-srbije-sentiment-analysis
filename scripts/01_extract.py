"""Korak 2a: izvlačenje teksta iz DOCX na dva nezavisna načina + provera delova dokumenta."""
import zipfile, re, json, subprocess, sys, hashlib, os
from lxml import etree
W = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
NS = {'w': W}
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.makedirs(f'{ROOT}/data/interim', exist_ok=True)
out = {}
for d in (1, 2, 3):
    path = f'{ROOT}/data/raw/dan{d}.docx'
    z = zipfile.ZipFile(path)
    doc = etree.fromstring(z.read('word/document.xml'))
    body = doc.find('w:body', NS)
    rep = {}
    rep['tables'] = len(body.findall('.//w:tbl', NS))
    rep['textboxes'] = len(body.findall('.//w:txbxContent', NS))
    rep['ins'] = len(body.findall('.//w:ins', NS))
    rep['del'] = len(body.findall('.//w:del', NS))
    rep['moveFrom'] = len(body.findall('.//w:moveFrom', NS))
    rep['comments_part'] = 'word/comments.xml' in z.namelist()
    # fusnote/endnote/zaglavlja/podnožja: tekst
    for part in [n for n in z.namelist() if re.match(r'word/(footnotes|endnotes|header\d|footer\d)\.xml', n)]:
        x = etree.fromstring(z.read(part))
        txt = ' '.join(t.text or '' for t in x.iter(f'{{{W}}}t')).strip()
        rep[part] = txt[:200]
    # metod A: svi pasusi tela redom (top-level + u tabelama), bez obrisanog teksta
    paras = []
    for p in body.iter(f'{{{W}}}p'):
        # preskoči pasuse unutar txbx (posebno brojani) – njih nema, proveriti
        parts = []
        for el in p.iter():
            if el.tag == f'{{{W}}}t':
                # isključi tekst unutar w:del
                anc = el.getparent()
                skip = False
                while anc is not None and anc is not p:
                    if anc.tag in (f'{{{W}}}del', f'{{{W}}}moveFrom'):
                        skip = True; break
                    anc = anc.getparent()
                if not skip: parts.append(el.text or '')
            elif el.tag == f'{{{W}}}tab': parts.append('\t')
            elif el.tag in (f'{{{W}}}br', f'{{{W}}}cr'): parts.append(' ')
        t = ''.join(parts)
        t = re.sub(r'[ \t ]+', ' ', t).strip()
        if t: paras.append(t)
    rep['paras_xml'] = len(paras)
    rep['words_xml'] = sum(len(p.split()) for p in paras)
    # metod B: pandoc
    pd = subprocess.run(['pandoc', path, '-t', 'plain', '--wrap=none', '--track-changes=accept'], capture_output=True, text=True).stdout
    pparas = [re.sub(r'\s+', ' ', x).strip() for x in re.split(r'\n\s*\n', pd)]
    pparas = [x for x in pparas if x]
    rep['paras_pandoc'] = len(pparas)
    rep['words_pandoc'] = sum(len(p.split()) for p in pparas)
    # poređenje sadržaja (normalizovano)
    norm = lambda s: re.sub(r'\W+', '', s.replace('“','"').replace('”','"'))
    a = [norm(x) for x in paras]; b = [norm(x) for x in pparas]
    rep['identical_paragraph_sequence'] = a == b
    if a != b:
        diffs = [(i, paras[i][:80], pparas[i][:80]) for i in range(min(len(a), len(b))) if a[i] != b[i]][:5]
        rep['first_diffs'] = diffs
    out[f'dan{d}'] = rep
    with open(f'{ROOT}/data/interim/dan{d}_paragraphs.json', 'w', encoding='utf-8') as f:
        json.dump(paras, f, ensure_ascii=False, indent=0)
print(json.dumps(out, ensure_ascii=False, indent=1))
json.dump(out, open(f'{ROOT}/data/interim/extraction_check.json', 'w'), ensure_ascii=False, indent=1)
