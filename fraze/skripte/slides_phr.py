"""Four 1920x1080 HTML slides on repeated phrases, from phrase_count.py results.
Usage: python3 -I slides_phr.py <res_v1.json> <res_v2.json> <res_o.json> <outdir>
"""
import sys, json, os, html
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from blocs import bloc, AVSP, SL, MIN, CHAIR

v1, v2, oth = (json.load(open(p, encoding='utf-8')) for p in sys.argv[1:4])
OUT = sys.argv[4]; os.makedirs(OUT, exist_ok=True)
D17, D18, D19 = '#2a78d6', '#eb6834', '#1baf7a'
INK, INK2, MUTED, GRID, BASE, SURF = '#0b0b0b', '#52514e', '#898781', '#e1e0d9', '#c3c2b7', '#fcfcfb'
esc = lambda s: html.escape(s, quote=True)
num = lambda x: f'{x:,}'.replace(',', '.')

CSS = f"""
*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{width:1920px;height:1080px;background:{SURF};font-family:Inter,system-ui,sans-serif;color:{INK};-webkit-font-smoothing:antialiased}}
.slide{{position:relative;width:1920px;height:1080px;padding:72px 104px 0 104px;overflow:hidden}}
.kicker{{font-size:21px;font-weight:500;color:{INK2}}}
h1{{font-size:44px;font-weight:600;line-height:1.14;letter-spacing:-.7px;margin-top:12px;max-width:1712px}}
.legend{{display:flex;gap:26px;font-size:18px;color:{INK2};align-items:center}}
.legend i{{display:inline-block;width:15px;height:15px;border-radius:4px;margin-right:8px;vertical-align:-2px}}
.foot{{position:absolute;left:104px;right:104px;bottom:34px;font-size:16px;color:{MUTED};line-height:1.45;display:flex;justify-content:space-between;gap:40px}}
.tab{{font-variant-numeric:tabular-nums}}
.row{{display:grid;align-items:center}}
.bar{{display:flex;gap:2px;height:100%}}
.bar span{{display:block;height:100%}}
.hdr{{font-size:15px;color:{MUTED};font-weight:500}}
.card{{border-top:1px solid {GRID};padding-top:14px}}
.card .nm{{font-size:23px;font-weight:600}}
.card .tg{{font-size:15px;color:{MUTED};margin-left:8px;font-weight:500}}
.crow{{display:grid;grid-template-columns:1fr 200px 34px;gap:12px;align-items:center;margin-top:11px}}
.crow .lb{{font-size:18px;line-height:1.25;color:{INK}}}
.crow .tt{{font-size:19px;font-weight:600;text-align:right}}
"""

def page(name, body):
    open(os.path.join(OUT, name), 'w', encoding='utf-8').write(
        f'<!DOCTYPE html><html lang="sr-Latn"><head><meta charset="utf-8"><style>{CSS}</style></head><body><div class="slide">{body}</div></body></html>')

def legend_days():
    return (f'<div class="legend"><span><i style="background:{D17}"></i>17. novembar</span>'
            f'<span><i style="background:{D18}"></i>18. novembar</span><span><i style="background:{D19}"></i>19. novembar</span></div>')

def stack(r, maxv, width):
    """Stacked bar 17/18/19 as divs; 4px rounding only on the outer (right) end."""
    segs = [(r['d17'], D17), (r['d18'], D18), (r['d19'], D19)]
    segs = [(v, c) for v, c in segs if v > 0]
    w = width * r['total'] / maxv
    parts = []
    for i, (v, c) in enumerate(segs):
        sw = (w - 2 * (len(segs) - 1)) * v / r['total']
        rad = '0 4px 4px 0' if i == len(segs) - 1 else '0'
        parts.append(f'<span style="width:{max(sw, 2):.1f}px;background:{c};border-radius:{rad}"></span>')
    return f'<div class="bar" style="width:{w:.1f}px">{"".join(parts)}</div>'

def ranked(rows, label_w, bar_w, row_h, bar_h, fs, show_others=True):
    maxv = max(r['total'] for r in rows)
    cols = f'{label_w}px {bar_w + 70}px 150px' + (' 120px' if show_others else '')
    out = [f'<div class="row hdr" style="grid-template-columns:{cols};height:26px">'
           f'<div></div><div></div><div class="tab">17 · 18 · 19. nov.</div>' + ('<div>drugi govornici</div>' if show_others else '') + '</div>']
    for r in rows:
        out.append(f'<div class="row" style="grid-template-columns:{cols};height:{row_h}px">'
                   f'<div style="font-size:{fs}px;text-align:right;padding-right:22px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis">{esc(r["label"])}</div>'
                   f'<div style="display:flex;align-items:center;gap:10px;height:{bar_h}px">{stack(r, maxv, bar_w)}'
                   f'<span class="tab" style="font-size:{fs}px;font-weight:600">{r["total"]}</span></div>'
                   f'<div class="tab" style="font-size:{fs - 2}px;color:{INK2}">{r["d17"]} · {r["d18"]} · {r["d19"]}</div>'
                   + (f'<div class="tab" style="font-size:{fs - 2}px;color:{MUTED}">{r["others"]}</div>' if show_others else '') + '</div>')
    return '\n'.join(out)

SRC = '<span style="white-space:nowrap">Izvor: stenografske beleške NSRS, 17–19. 11. 2026.</span>'
KICK = 'Prva (konstitutivna) sednica NSRS, 15. saziv · 17–19. novembar 2026.'

# ---------- 1: Vučić phrases ----------
drop = {'„Mi iz opozicije“', '„Je l’ tako?“'}
P = sorted([r for r in v1 if r['label'] not in drop and r['total'] >= 10], key=lambda r: (-r['total'], r['label']))
zero = sum(1 for r in P if r['others'] == 0)
s1 = f"""
<div class="kicker">Ponavljane fraze · Aleksandar Vučić · {KICK}</div>
<h1>Vučić je {len(P)} fraze ponovio 10 i više puta; {zero} nije izgovorio niko drugi</h1>
<div style="margin-top:18px">{legend_days()}</div>
<div style="margin-top:14px">{ranked(P, 600, 640, 31.5, 18, 19)}</div>
<div class="foot"><span>Broji se svako pojavljivanje u Vučićevim izlaganjima i upadicama, sa varijantama (npr. „šta vam je tu smešno“, „smešno vam je“). „Drugi govornici“ = isti izraz kod svih ostalih zajedno.</span>{SRC}</div>
"""
page('p1.html', s1)

# ---------- 2: Vučić motifs ----------
M = sorted([r for r in v2 if r['total'] >= 8], key=lambda r: (-r['total'], r['label']))
top3 = M[:3]
s2 = f"""
<div class="kicker">Ponavljani motivi i slike · Aleksandar Vučić · {KICK}</div>
<h1>Najčešći Vučićev motiv je laž ({top3[0]['total']}), zatim smeh u sali ({top3[1]['total']})</h1>
<div style="margin-top:18px">{legend_days()}</div>
<div style="margin-top:14px">{ranked(M, 600, 640, 33, 18, 19)}</div>
<div class="foot"><span>Motiv obuhvata sve oblike reči (npr. laž, laži, lažete, lagali, lažov). Motivi i fraze se delimično preklapaju („lagali ste“ je i fraza i deo motiva „laž“).</span>{SRC}</div>
"""
page('p2.html', s2)

# ---------- 3 & 4: other speakers as cards ----------
O = [r for r in oth if r['total'] >= 4 and r['label'] != '„Poštovani građani (Srbije)“']
by = {}
for r in O:
    by.setdefault(r['speaker'], []).append(r)
for k in by:
    by[k].sort(key=lambda r: -r['total'])
maxo = max(r['total'] for r in O)
TAG = {AVSP: 'Aleksandar Vučić – SP', SL: 'Studentska lista', MIN: 'manjinska lista', CHAIR: 'predsedava'}

def card(name, rows, maxs):
    disp = name.replace(' (predsedavajući)', '').replace(' (predsednik NS)', '')
    out = [f'<div class="card"><div><span class="nm">{esc(disp)}</span><span class="tg">{TAG.get(bloc(name), "")}</span></div>']
    for r in rows:
        out.append(f'<div class="crow"><div class="lb">{esc(r["label"])}</div>'
                   f'<div style="height:18px">{stack(r, maxs, 200)}</div><div class="tt tab">{r["total"]}</div></div>')
    out.append('</div>')
    return ''.join(out)

def grid(names, cols):
    names = sorted(names, key=lambda n: -max(r['total'] for r in by[n]))
    maxs = max(r['total'] for n in names for r in by[n])
    return (f'<div style="display:grid;grid-template-columns:repeat({cols},1fr);column-gap:40px;row-gap:30px;margin-top:24px">'
            + ''.join(card(n, by[n], maxs) for n in names) + '</div>')

opp = [n for n in by if bloc(n) == AVSP]
rest = [n for n in by if bloc(n) != AVSP]
max_opp = max(r['total'] for n in opp for r in by[n])
s3 = f"""
<div class="kicker">Ponavljane fraze · ostali poslanici opozicionog bloka (Aleksandar Vučić – Srbija pobeđuje) · {KICK}</div>
<h1>Kod ostalih opozicionih poslanika nijedna fraza nema više od {max_opp} ponavljanja</h1>
<div style="margin-top:16px">{legend_days()}</div>
{grid(opp, 4)}
<div class="foot"><span>Prikazane su fraze sa najmanje 4 ponavljanja. Boje pokazuju dan; dužina trake je na skali ovog slajda.</span>{SRC}</div>
"""
page('p3.html', s3)

chairs = [n for n in rest if bloc(n) == CHAIR]
cm = {n: by[n][0] for n in chairs}
s4 = f"""
<div class="kicker">Ponavljane fraze · Studentska lista, manjinske liste i predsedavajući · {KICK}</div>
<h1>Predsedavajući ponavljaju najviše: „molim vas“ ({cm['Aleksandar Čupić (predsednik NS)']['total']}) i „idemo dalje“ ({cm['Stojan Radenović (predsedavajući)']['total']})</h1>
<div style="margin-top:16px">{legend_days()}</div>
{grid(rest, 4)}
<div class="foot"><span>Fraze sa najmanje 4 ponavljanja; dužina trake je na skali ovog slajda. Fraze predsedavajućih su formule za vođenje sednice; Čupić je predsedavao samo 19. novembra.</span>{SRC}</div>
"""
page('p4.html', s4)
print('opp', len(opp), 'rest', len(rest), 'maxo', maxo, 'P', len(P), 'zero', zero, 'M', len(M))
