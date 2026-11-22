"""Korak 9: slajdovi 1920×1080 PNG (srpska latinica)."""
import os, json, sys
import numpy as np, pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = f'{ROOT}/deliverables/slajdovi'; os.makedirs(OUT, exist_ok=True)
D = f'{ROOT}/data/processed'
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 15, 'axes.edgecolor': '#c9c7c0', 'axes.labelcolor': '#52514e',
                     'xtick.color': '#52514e', 'ytick.color': '#52514e', 'axes.spines.top': False, 'axes.spines.right': False})
INK, INK2, MUTED, SURF, GRID = '#0b0b0b', '#52514e', '#8a8984', '#fcfcfb', '#e7e5df'
NEG, NEU, POS = '#e34948', '#a9a7a0', '#2a78d6'
BLOC_C = {'AV – Srbija pobeđuje': '#c98500', 'Studentska lista': '#1baf7a', 'Manjinske liste': '#6250d6', 'Predsedavajući': '#d55181'}
BLOC_S = {'AV – Srbija pobeđuje': 'AV – Srbija pobeđuje', 'Studentska lista': 'Studentska lista', 'Manjinske liste': 'Manjinske liste', 'Predsedavajući': 'Predsedavajući'}
SRC = ('Izvor: privremene (neredigovane i neautorizovane) stenografske beleške Prve (konstitutivne) sednice NSRS, 15. saziv, '
       '17–19. 11. 2026, parlament.gov.rs.')

def f2(x): return f'{x:.2f}'.replace('.', ',')
def pct(x, d=0): return f'{x*100:.{d}f}'.replace('.', ',') + ' %'

import textwrap
def frame(title, sub=None, foot=''):
    fig = plt.figure(figsize=(19.2, 10.8), dpi=100, facecolor=SURF)
    tl = textwrap.wrap(title, 74)[:2]
    fig.text(0.04, 0.945, '\n'.join(tl), fontsize=28, fontweight='bold', color=INK, va='top', linespacing=1.15)
    y = 0.945 - 0.052 * len(tl) - 0.012
    if sub:
        sl_ = textwrap.wrap(sub, 160)[:2]
        fig.text(0.04, y, '\n'.join(sl_), fontsize=15.5, color=INK2, va='top', linespacing=1.35)
    ft = SRC + ('\n' + foot if foot else '')
    ft = '\n'.join(w for l in ft.split('\n') for w in (textwrap.wrap(l, 186) or ['']))
    fig.text(0.04, 0.03, ft, fontsize=12, color=MUTED, va='bottom', linespacing=1.45)
    return fig

def save(fig, n):
    p = f'{OUT}/slajd_{n:02d}.png'; fig.savefig(p, dpi=100, facecolor=SURF); plt.close(fig); print(p)

S = pd.read_csv(f'{D}/sentences_sentiment_topics.csv')
B = pd.read_csv(f'{D}/sentiment_shares_bootstrap.csv'); B['group'] = B['group'].astype(str)
VAL = json.load(open(f'{ROOT}/data/validation/sentiment_validation_metrics.json'))
CMP = pd.read_csv(f'{ROOT}/data/validation/sentiment_model_vs_manual_shares.csv')
TS = pd.read_csv(f'{D}/topics_summary.csv')
TB = pd.read_csv(f'{D}/topics_by_bloc_sentiment.csv')
SAN = pd.read_csv(f'{D}/conflict/sanctions_manual.csv')
POV = pd.read_csv(f'{D}/conflict/rules_breach_claims_final.csv')
INT = pd.read_csv(f'{D}/conflict/interjections.csv')
REP = pd.read_csv(f'{D}/conflict/replies_manual.csv')
STG = pd.read_csv(f'{D}/conflict/stage_notes_categorized.csv')
xl = VAL['xlmr_label']
def b(dim, g): return B[(B.dim == dim) & (B.group == g)].iloc[0]
av, sl = b('bloc', 'AV – Srbija pobeđuje'), b('bloc', 'Studentska lista')
words = S.groupby('bloc').n_words.sum(); W = words.sum()
vw = S[S.speaker == 'Aleksandar Vučić'].n_words.sum() / W

# ---------------- slajd 2: divergentni barovi ----------------
def div_rows(ax, rows, labels, ns, cis=None, fs=16):
    y = np.arange(len(rows))[::-1]
    for yi, (neg, neu, pos), lab, n in zip(y, rows, labels, ns):
        if neg is None:
            continue
        ax.barh(yi, -neg, left=-neu / 2, color=NEG, height=0.62, edgecolor=SURF, linewidth=2)
        ax.barh(yi, neu, left=-neu / 2, color=NEU, height=0.62, edgecolor=SURF, linewidth=2)
        ax.barh(yi, pos, left=neu / 2, color=POS, height=0.62, edgecolor=SURF, linewidth=2, alpha=0.55, hatch='//')
        ax.text(-neu / 2 - neg - 0.012, yi, pct(neg), ha='right', va='center', fontsize=fs, color=INK, fontweight='bold')
        ax.text(neu / 2 + pos + 0.012, yi, pct(pos), ha='left', va='center', fontsize=fs - 2, color=INK2)
        if neu > 0.12: ax.text(0, yi, pct(neu), ha='center', va='center', fontsize=fs - 3, color=INK)
    ax.set_yticks(y); ax.set_yticklabels([f'{l}  (n={n:,})'.replace(',', '.') if n else l for l, n in zip(labels, ns)], fontsize=fs)
    ax.axvline(0, color=INK2, lw=1); ax.set_xlim(-0.95, 0.75)
    ax.set_xticks([-0.8, -0.6, -0.4, -0.2, 0, 0.2, 0.4, 0.6]); ax.set_xticklabels(['80', '60', '40', '20', '0', '20', '40', '60'])
    ax.tick_params(axis='y', length=0); ax.spines['left'].set_visible(False)
    ax.grid(axis='x', color=GRID, lw=0.8); ax.set_axisbelow(True)

def shares(dim, g):
    r = b(dim, g); return (r.negative_share, r.neutral_share, r.positive_share), int(r.n), (r.negative_lo, r.negative_hi)

fig = frame(f'Poslanici AV – Srbija pobeđuje izgovaraju {pct(av.negative_share)} negativnih rečenica, Studentska lista {pct(sl.negative_share)}',
            'Udeo rečenica po tonu (XLM-R-ParlaSent). Levo negativno, sredina neutralno, desno pozitivno. Razlika blokova (22 p. p.) je veća od greške modela; razlike među danima nisu.',
            'Metod: classla/xlm-r-parlasent, 3 kategorije po pragovima iz model card-a (round(x)//2). Validacija: 400 rečenica označenih naslepo, tačnost 64 %, macro-F1 0,58.\n'
            'Pozitivno (šrafirano) je nepouzdano: model 21 %, ručno 5 % (ponderisano). 95 % bootstrap intervali: AV 61–64 %, SL 37–44 % negativnih.')
ax = fig.add_axes([0.25, 0.165, 0.71, 0.53])
rows, labels, ns = [], [], []
for lab, dim, g in [('Ukupno', 'all', 'all'), ('1. dan, 17. 11.', 'day', 1), ('2. dan, 18. 11.', 'day', 2), ('3. dan, 19. 11.', 'day', 3), (None, None, None),
                    ('AV – Srbija pobeđuje', 'bloc', 'AV – Srbija pobeđuje'), ('Studentska lista', 'bloc', 'Studentska lista'),
                    ('Manjinske liste', 'bloc', 'Manjinske liste'), ('Predsedavajući', 'bloc', 'Predsedavajući')]:
    if lab is None: rows.append((None, None, None)); labels.append(''); ns.append(0); continue
    sh, n, ci = shares(dim, str(g))
    rows.append(sh); labels.append(lab); ns.append(n)
div_rows(ax, rows, labels, ns)
ax.text(-0.93, 4.0, 'Razlike među danima (50–57 % negativnih) su unutar greške modela na validaciji (±7 p. p. po danu) – ne prikazuju se kao nalaz.',
        fontsize=13.5, color=INK2, va='center', style='italic')
ax.set_xlabel('udeo rečenica, %', fontsize=14)
fig.text(0.25, 0.705, '◀ negativno', color=NEG, fontsize=16, fontweight='bold'); fig.text(0.585, 0.705, 'neutralno', color=INK2, fontsize=16, fontweight='bold', ha='center')
fig.text(0.85, 0.705, 'pozitivno ▶', color=POS, fontsize=16, fontweight='bold')
save(fig, 2)

# ---------------- slajd 3: govornici ≥ 40 rečenica ----------------
sp = B[(B.dim == 'speaker') & (B.n >= 40)].copy().sort_values('negative_share')
blocmap = S.groupby('speaker').bloc.first()
fig = frame(f'Najnegativniji ton imaju Đukanović, Vučević, N. Jovanović i Vučić (≥ 66 % negativnih); Vučić izgovara {pct(vw)} svih reči',
            f'{len(sp)} govornika sa najmanje 40 rečenica, poređano po udelu negativnih rečenica. Broj u zagradi je broj rečenica; boja kvadratića je blok.',
            'Metod kao na slajdu 2. Intervali (95 % bootstrap) su široki za govornike sa < 100 rečenica: npr. Vjerica Radeta 48–75 %, Feđa Dimović 38–68 %.\n'
            'Razlike između susednih govornika manje od ~15 p. p. nisu pouzdane. Pozitivno je precenjeno (vidi slajd 9).')
ax = fig.add_axes([0.27, 0.15, 0.69, 0.59])
y = np.arange(len(sp))
for yi, r in zip(y, sp.itertuples()):
    ax.barh(yi, -r.negative_share, left=-r.neutral_share / 2, color=NEG, height=0.7, edgecolor=SURF, lw=1.5)
    ax.barh(yi, r.neutral_share, left=-r.neutral_share / 2, color=NEU, height=0.7, edgecolor=SURF, lw=1.5)
    ax.barh(yi, r.positive_share, left=r.neutral_share / 2, color=POS, height=0.7, edgecolor=SURF, lw=1.5, alpha=0.55, hatch='//')
    ax.plot([-r.neutral_share / 2 - r.negative_lo, -r.neutral_share / 2 - r.negative_hi], [yi, yi], color=INK, lw=1.2)
    ax.text(-r.neutral_share / 2 - r.negative_hi - 0.012, yi, pct(r.negative_share), ha='right', va='center', fontsize=11.5, color=INK)
ax.set_yticks(y); ax.set_yticklabels([f'{r.group}  ({int(r.n)})' for r in sp.itertuples()], fontsize=12); ax.tick_params(axis='y', pad=34)
for t, r in zip(ax.get_yticklabels(), sp.itertuples()):
    pass
for yi, r in zip(y, sp.itertuples()):
    ax.add_patch(Rectangle((-1.045, yi - 0.3), 0.025, 0.6, color=BLOC_C.get(blocmap[r.group], '#999'), clip_on=False, transform=ax.transData))
ax.axvline(0, color=INK2, lw=1); ax.set_xlim(-1.0, 0.75); ax.set_ylim(-0.7, len(sp) - 0.3)
ax.set_xticks([-0.8, -0.6, -0.4, -0.2, 0, 0.2, 0.4, 0.6]); ax.set_xticklabels(['80', '60', '40', '20', '0', '20', '40', '60'])
ax.tick_params(axis='y', length=0); ax.spines['left'].set_visible(False); ax.grid(axis='x', color=GRID); ax.set_axisbelow(True)
ax.set_xlabel('udeo rečenica, %  (crna linija = 95 % interval za negativno)', fontsize=13)
lx = 0.83
for i, (k, c) in enumerate(BLOC_C.items()):
    fig.patches.append(Rectangle((lx, 0.705 - i * 0.028), 0.012, 0.018, color=c, transform=fig.transFigure, figure=fig))
    fig.text(lx + 0.017, 0.714 - i * 0.028, k, fontsize=13, color=INK2, va='center')
save(fig, 3)

# ---------------- slajd 4: tok kroz vreme ----------------
S['slot'] = (S.minute // 20 * 20)
g = S.groupby(['day', 'slot']).agg(n=('sent_id', 'count'), neg=('sentiment', lambda x: (x == 'negative').mean())).reset_index()
wb = S.groupby(['day', 'slot', 'bloc']).n_words.sum().unstack(fill_value=0)
wb = wb.div(wb.sum(1), axis=0)
EV = {1: [(10*60+5, 'otvaranje'), (11*60+22, 'mandati potvrđeni'), (14*60+6, 'Vučić počinje\n(govor 96 min)'), (15*60+42, 'Vučić završava')],
      2: [(10*60+9, 'zahtev za\nminut ćutanja'), (14*60, 'pauza')],
      3: [(12*60+47, 'glasanje\nprozivkom'), (13*60+27, 'Čupić izabran'), (17*60+6, 'prva opomena'), (17*60+56, 'opomene,\npauza'), (22*60+29, 'prozivka za\npotpredsednike'), (23*60+53, 'izabrani\npotpred.')]}
fig = frame('Ton prati govornika: u intervalima u kojima govori skoro samo AV negativno je u proseku 60 % rečenica, kad vodi predsedavajući 7 %',
            'Udeo negativnih rečenica po 20-minutnim intervalima (≥ 20 rečenica). Ispod: čiji su to govori. Korelacija udela reči AV i udela negativnih: r = 0,77 (35 intervala sa ≥ 80 % reči AV: 35–82 %).',
            'Vreme po oznakama traka (npr. „5/1 MZ/IR 14.10–14.20“), linearno raspoređeno unutar trake. Ispravke: 1. dan traka 6/1 „12.20–14.30“ → 14.20–14.30; 3. dan 14/1 „12-15“ → 12.15.\n'
            'Pauze su izostavljene (prazan prostor). Pošto ton zavisi od toga ko govori, kolebanja kroz vreme uglavnom odražavaju smenu govornika, a ne promenu atmosfere.')
spans = {1: (600, 1090), 2: (600, 1090), 3: (600, 1445)}
widths = np.array([spans[d][1] - spans[d][0] for d in (1, 2, 3)], float); widths /= widths.sum()
x0 = 0.06
for d, wdt in zip((1, 2, 3), widths):
    w = 0.90 * wdt - 0.012
    ax = fig.add_axes([x0, 0.33, w, 0.38]); ax2 = fig.add_axes([x0, 0.20, w, 0.09])
    gd = g[(g.day == d) & (g.n >= 20)].sort_values('slot').copy()
    xs, ys = [], []
    for k, r in enumerate(gd.itertuples()):
        if k and r.slot - prev > 20: xs.append(np.nan); ys.append(np.nan)
        xs.append(r.slot + 10); ys.append(r.neg); prev = r.slot
    ax.plot(xs, ys, color=NEG, lw=2, marker='o', ms=7, mec=SURF, mew=1.5)
    ax.set_ylim(0, 1); ax.set_xlim(*spans[d]); ax.grid(axis='y', color=GRID); ax.set_axisbelow(True)
    ax.set_yticks([0, .25, .5, .75, 1]); ax.set_yticklabels(['0', '25', '50', '75', '100'] if d == 1 else [])
    if d == 1: ax.set_ylabel('% negativnih rečenica', fontsize=13)
    ax.set_title(f'{d}. dan ({16 + d}. 11.)', fontsize=17, color=INK, loc='left', fontweight='bold')
    ticks = list(range(spans[d][0] // 60 * 60 + 60, spans[d][1] + 1, 60 if d < 3 else 120))
    for a in (ax, ax2): a.set_xticks(ticks)
    ax.set_xticklabels([]); ax2.set_xticklabels([f'{(t // 60) % 24}h' for t in ticks], fontsize=12)
    for k, (t, lab) in enumerate(EV[d]):
        ax.axvline(t, color=MUTED, lw=1, ls=':')
        ax.text(t + 3, 0.97 - (k % 2) * 0.13, lab, fontsize=11, color=INK2, va='top')
    wbd = wb.loc[d] if d in wb.index.get_level_values(0) else None
    bottom = np.zeros(len(wbd))
    for k in ['AV – Srbija pobeđuje', 'Studentska lista', 'Manjinske liste', 'Predsedavajući']:
        if k in wbd: ax2.bar(wbd.index + 10, wbd[k], bottom=bottom, width=19, color=BLOC_C[k], edgecolor=SURF, lw=0.6); bottom += wbd[k].values
    ax2.set_ylim(0, 1); ax2.set_xlim(*spans[d]); ax2.set_yticks([]); ax2.spines['left'].set_visible(False)
    if d == 1: ax2.text(spans[1][0] - 8, 0.5, 'ko\ngovori', ha='right', va='center', fontsize=12, color=INK2)
    x0 += 0.90 * wdt
for i, (k, c) in enumerate(BLOC_C.items()):
    fig.patches.append(Rectangle((0.06 + i * 0.16, 0.135), 0.012, 0.018, color=c, transform=fig.transFigure, figure=fig))
    fig.text(0.06 + i * 0.16 + 0.017, 0.144, k, fontsize=13, color=INK2, va='center')
save(fig, 4)

# ---------------- slajd 5: teme – udeo i ko otvara ----------------
ts = TS.sort_values('share_words')
fig = frame('Najviše prostora dobija „demokratija i uloga parlamenta“ (20 % reči); 10 od 12 tema prvi otvara Vučićev uvodni govor',
            'Udeo svake teme u ukupnom broju reči i raspodela po blokovima (boja). Desno: ko je temu prvi otvorio (prvi segment teme u vremenu).',
            'Metod: segmenti (≤ 5 rečenica) → vektori BAAI/bge-m3 → k-means (k=12, odabran po stabilnosti: ARI 0,61 / 0,58) + stabilne podele 3 klastera; 4 proceduralna klastera spojena.\n'
            'Validacija: 150 segmenata dodeljeno naslepo: slaganje 49 %, κ = 0,42 (umereno). Najčešća zamena: T08 ↔ T12. Teme su orijentacione, ne precizne kategorije.')
ax = fig.add_axes([0.30, 0.15, 0.40, 0.57])
y = np.arange(len(ts))
for yi, r in zip(y, ts.itertuples()):
    left = 0
    for k in ['AV – Srbija pobeđuje', 'Studentska lista', 'Manjinske liste', 'Predsedavajući']:
        v = r.share_words * TS.loc[TS.topic == r.topic, f'bloc_{k}'].iloc[0]
        ax.barh(yi, v, left=left, color=BLOC_C[k], height=0.68, edgecolor=SURF, lw=1.5); left += v
    ax.text(r.share_words + 0.004, yi, pct(r.share_words), va='center', fontsize=13, color=INK)
    who = f'{r.first_speaker}, {int(r.first_day)}. dan {r.first_clock}'
    import matplotlib.transforms as mtrans
    ax.text(1.06, yi, who, transform=mtrans.blended_transform_factory(ax.transAxes, ax.transData), fontsize=12.5, color=INK2, va='center', clip_on=False)
ax.set_yticks(y); ax.set_yticklabels([t[4:] if t.startswith('T') else 'Proceduralno / vođenje sednice' for t in ts.topic], fontsize=13)
ax.set_xlim(0, 0.23); ax.set_xticks([0, .05, .1, .15, .2]); ax.set_xticklabels(['0', '5', '10', '15', '20 %'])
ax.tick_params(axis='y', length=0); ax.spines['left'].set_visible(False); ax.grid(axis='x', color=GRID); ax.set_axisbelow(True)
fig.text(0.724, 0.735, 'Prvi otvara', fontsize=14, color=INK, fontweight='bold')
for i, (k, c) in enumerate(BLOC_C.items()):
    lx5 = [0.30, 0.425, 0.53, 0.635][i]
    fig.patches.append(Rectangle((lx5, 0.733), 0.010, 0.016, color=c, transform=fig.transFigure, figure=fig))
    fig.text(lx5 + 0.014, 0.741, k, fontsize=12, color=INK2, va='center')
save(fig, 5)

# ---------------- slajd 6: teme × ton ----------------
order = TS.sort_values('neg', ascending=False).topic.tolist()
cols = ['AV – Srbija pobeđuje', 'Studentska lista', 'Predsedavajući', 'Manjinske liste']
fig = frame('Najnegativnije teme: napadi na SNS (75 %), kriminal i pravosuđe (73 %), mediji (71 %); nosi ih AV',
            'Udeo negativnih rečenica po temi i bloku. Polja sa manje od 30 rečenica nisu prikazana (—). Kolona „sve“ obuhvata sve govornike.',
            'Metod: sentiment rečenica (slajd 2) × tema segmenta (slajd 5). Obe greške se množe: tumačiti samo razlike veće od ~15 p. p.\n'
            'U temi „Mediji“ SL ima sličan udeo negativnih kao AV (73 % prema 70 %), ali na samo 30 rečenica SL. Tumačenje: spor o medijima je negativan s obe strane.')
ax = fig.add_axes([0.33, 0.14, 0.55, 0.57])
M = np.full((len(order), len(cols) + 1), np.nan); N = np.zeros_like(M)
for i, t in enumerate(order):
    M[i, 0] = TS.loc[TS.topic == t, 'neg'].iloc[0]; N[i, 0] = TS.loc[TS.topic == t, 'n_sent'].iloc[0]
    for j, c in enumerate(cols):
        r = TB[(TB.topic == t) & (TB.bloc == c)]
        if len(r) and r.n.iloc[0] >= 30: M[i, j + 1] = r.neg.iloc[0]; N[i, j + 1] = r.n.iloc[0]
from matplotlib.colors import LinearSegmentedColormap
cmap = LinearSegmentedColormap.from_list('neg', ['#fbe3e2', '#f2a19f', NEG, '#a52b2a'])
for i in range(M.shape[0]):
    for j in range(M.shape[1]):
        if np.isnan(M[i, j]):
            ax.add_patch(Rectangle((j, i), 0.96, 0.92, color='#f1f0ec')); ax.text(j + 0.48, i + 0.46, '—', ha='center', va='center', color=MUTED)
        else:
            ax.add_patch(Rectangle((j, i), 0.96, 0.92, color=cmap(np.clip((M[i, j] - 0.1) / 0.7, 0, 1))))
            ax.text(j + 0.48, i + 0.40, pct(M[i, j]), ha='center', va='center', fontsize=14, color='white' if M[i, j] > 0.55 else INK, fontweight='bold')
            ax.text(j + 0.48, i + 0.72, f'n={int(N[i, j])}', ha='center', va='center', fontsize=10, color='white' if M[i, j] > 0.55 else INK2)
ax.set_xlim(0, M.shape[1]); ax.set_ylim(M.shape[0], 0)
ax.set_xticks(np.arange(M.shape[1]) + 0.48); ax.set_xticklabels(['sve'] + ['AV', 'Studentska\nlista', 'Predsedavajući', 'Manjinske\nliste'], fontsize=14)
ax.xaxis.tick_top(); ax.set_yticks(np.arange(len(order)) + 0.46)
ax.set_yticklabels([t[4:] if t.startswith('T') else 'Proceduralno / vođenje sednice' for t in order], fontsize=13)
for s in ax.spines.values(): s.set_visible(False)
ax.tick_params(length=0)
save(fig, 6)

# ---------------- slajd 8: pokazatelji sukoba ----------------
ii = INT[INT.is_interruption]
fig = frame('Sve opomene (8) i upozorenja (14) izrečena su 3. dana, posle izbora Čupića; 7 od 8 opomena dobili su poslanici AV',
            f'Upadice: {len(ii)} (ko prekida koga), prijave povrede Poslovnika: {len(POV)}, zahtevi za repliku: {len(REP)}, scenske napomene o dobacivanju: {(STG.category=="dobacivanje").sum()}. Sve prebrojano direktno iz stenograma.',
            'Opomene, upozorenja, povrede Poslovnika i replike su ručno potvrđene. Regex je propuštao slučajeve: za opomene preciznost 4/6, odziv 4/7; za povrede Poslovnika odziv 22/37; za upadice 20/20 tačno pripisanih.\n'
            'Opomene Brnabić i Jovanovu (3. dan, 17.56) predsednik je proglasio uslovnim (povlače se ako je pauza bila proglašena pre prilaska). Radenović (1. i 2. dan) nije izrekao nijednu.')
# (a) matrica upadica
ax = fig.add_axes([0.06, 0.26, 0.25, 0.40])
bl = ['AV – Srbija pobeđuje', 'Studentska lista', 'Manjinske liste', 'Predsedavajući', 'Nepoznato']
short = {'AV – Srbija pobeđuje': 'AV', 'Studentska lista': 'SL', 'Manjinske liste': 'Manj.', 'Predsedavajući': 'Pred.', 'Nepoznato': 'Nepoz.'}
X = pd.crosstab(ii.author_bloc, ii.interrupted_bloc).reindex(index=bl, columns=bl[:4], fill_value=0)
cm2 = LinearSegmentedColormap.from_list('q', ['#f4f3ef', '#8f7fe0', '#3d2fa0'])
for i, r in enumerate(bl):
    for j, c in enumerate(bl[:4]):
        v = X.loc[r, c]
        ax.add_patch(Rectangle((j, i), 0.95, 0.92, color=cm2(min(v / 40, 1))))
        ax.text(j + 0.47, i + 0.46, str(v), ha='center', va='center', fontsize=17, color='white' if v > 20 else INK, fontweight='bold')
ax.set_xlim(0, 4); ax.set_ylim(5, 0); ax.set_xticks(np.arange(4) + 0.47); ax.set_xticklabels([short[c] for c in bl[:4]], fontsize=14)
ax.set_yticks(np.arange(5) + 0.46); ax.set_yticklabels([short[c] for c in bl], fontsize=14); ax.xaxis.tick_top()
for s in ax.spines.values(): s.set_visible(False)
ax.tick_params(length=0)
ax.set_title('Upadice: autor (red) → koga prekida (kolona)', fontsize=15, color=INK, loc='left', pad=40, fontweight='bold')
top = ii.groupby('author').size().sort_values(ascending=False).head(4)
import textwrap
fig.text(0.06, 0.21, '\n'.join(textwrap.wrap('Najčešći autori: ' + ', '.join(f'{k} {v}' for k, v in top.items()) + '. AV→AV (22) su ručno pregledane: komentari podrške tokom govora Vučića, upućeni SL – nisu sukob unutar bloka.', 64)), fontsize=12, color=INK2, va='top', linespacing=1.35)
# (b) sankcije
ax = fig.add_axes([0.41, 0.27, 0.24, 0.38])
sx = pd.crosstab(SAN.target_bloc, SAN.type).reindex(['AV – Srbija pobeđuje', 'Studentska lista'], fill_value=0)
yb = np.arange(2)[::-1]
ax.barh(yb, sx['opomena'], color='#3d2fa0', height=0.55, edgecolor=SURF, lw=2, label='opomena')
ax.barh(yb, sx['upozorenje'], left=sx['opomena'], color='#8f7fe0', height=0.55, edgecolor=SURF, lw=2, label='upozorenje')
for yi, (o, u) in zip(yb, zip(sx.opomena, sx.upozorenje)):
    ax.text(o / 2, yi, str(o), ha='center', va='center', color='white', fontsize=16, fontweight='bold')
    ax.text(o + u / 2, yi, str(u), ha='center', va='center', color=INK, fontsize=16, fontweight='bold')
ax.set_yticks(yb); ax.set_yticklabels(['AV', 'Studentska\nlista'], fontsize=14); ax.set_xlim(0, 19)
ax.tick_params(axis='y', length=0); ax.spines['left'].set_visible(False); ax.grid(axis='x', color=GRID); ax.set_axisbelow(True)
ax.set_title('Sankcije predsedavajućeg (sve: Čupić, 3. dan)', fontsize=15, color=INK, loc='left', pad=40, fontweight='bold')
ax.legend(frameon=False, fontsize=13, loc='lower right', bbox_to_anchor=(1.0, 1.0), ncol=2)
tgt = SAN[SAN.type == 'opomena'].target.value_counts()
import textwrap
fig.text(0.41, 0.185, '\n'.join(textwrap.wrap('Opomene: ' + ', '.join(f'{k} {v}' for k, v in tgt.items()) + '.', 62)), fontsize=12, color=INK2, va='top', linespacing=1.35)
# (c) povrede Poslovnika po danu i bloku
ax = fig.add_axes([0.72, 0.27, 0.25, 0.38])
pv = pd.crosstab(POV.day, POV.bloc).reindex(columns=['AV – Srbija pobeđuje', 'Studentska lista', 'Manjinske liste'], fill_value=0)
xd = np.arange(3); wbar = 0.27
for k, (c, col) in enumerate(zip(pv.columns, [BLOC_C[c] for c in pv.columns])):
    ax.bar(xd + (k - 1) * wbar, pv[c], width=wbar - 0.02, color=col, edgecolor=SURF, lw=1.5, label={'AV – Srbija pobeđuje': 'AV', 'Studentska lista': 'SL', 'Manjinske liste': 'Manj.'}[c])
    for xi, v in zip(xd, pv[c]):
        if v: ax.text(xi + (k - 1) * wbar, v + 0.2, str(v), ha='center', fontsize=13, color=INK)
ax.set_xticks(xd); ax.set_xticklabels(['1. dan', '2. dan', '3. dan'], fontsize=14); ax.grid(axis='y', color=GRID); ax.set_axisbelow(True)
ax.set_title('Prijave povrede Poslovnika', fontsize=15, color=INK, loc='left', pad=40, fontweight='bold')
ax.legend(frameon=False, fontsize=13, loc='lower right', bbox_to_anchor=(1.0, 1.0), ncol=3)
pm = POV.speaker.value_counts().head(3)
fig.text(0.72, 0.185, '\n'.join(textwrap.wrap('Najčešće: ' + ', '.join(f'{k} {v}' for k, v in pm.items()) + '. Zahtevi za repliku: SL 6, AV 3, manjine 2.', 58)), fontsize=12, color=INK2, va='top', linespacing=1.35)
save(fig, 8)
print('OK')

# ================= slajd 7: emocije i stil (istraživački deo, nevalidirano) =================
import textwrap
EM = pd.read_csv(f'{D}/segments_emotions.csv')
EMV = json.load(open(f'{ROOT}/data/validation/emotion_validation_metrics.json'))
HV = json.load(open(f'{ROOT}/data/validation/emotion_human_validation_metrics.json'))
EC = {'ljutnja / bes': '#eb6834', 'prezir / podsmeh': '#6250d6', 'strah / tuga': '#c98500', 'pozitivne (ponos, nada, zahvalnost)': '#1baf7a', 'bez izražene emocije': '#ece9e0'}
def grp(e):
    return {'anger': 'ljutnja / bes', 'contempt': 'prezir / podsmeh', 'fear': 'strah / tuga', 'sadness': 'strah / tuga', 'pride': 'pozitivne (ponos, nada, zahvalnost)',
            'hope': 'pozitivne (ponos, nada, zahvalnost)', 'gratitude': 'pozitivne (ponos, nada, zahvalnost)', 'none': 'bez izražene emocije'}[e]
EM['grp'] = EM.emotion.map(grp)
rowsE = [('AV – Srbija pobeđuje', EM[EM.bloc == 'AV – Srbija pobeđuje']),
         ('   od toga A. Vučić', EM[EM.speaker == 'Aleksandar Vučić']),
         ('   AV bez A. Vučića', EM[(EM.bloc == 'AV – Srbija pobeđuje') & (EM.speaker != 'Aleksandar Vučić')]),
         ('Studentska lista', EM[EM.bloc == 'Studentska lista']),
         ('Predsedavajući', EM[EM.bloc == 'Predsedavajući']),
         ('Manjinske liste', EM[EM.bloc == 'Manjinske liste'])]
hostile = {k: (d.emotion.isin(['anger', 'contempt']).mean(), len(d)) for k, d in rowsE}
rng = np.random.default_rng(11)
def hci(d):
    v = d.emotion.isin(['anger', 'contempt']).values.astype(float); bs = v[rng.integers(0, len(v), (3000, len(v)))].mean(1); return np.percentile(bs, [2.5, 97.5])
ci_av, ci_sl = hci(rowsE[0][1]), hci(rowsE[3][1])
fig = frame(f'Istraživački deo: ljutnju ili prezir izražava {pct(hostile["AV – Srbija pobeđuje"][0])} segmenata AV i {pct(hostile["Studentska lista"][0])} Studentske liste',
            'Primarna emocija po segmentu (≤ 5 rečenica), udeo segmenata po bloku. Označio veliki jezički model (čitanje svakog segmenta), proverila korisnica. Desno: stil.',
            f'Ljudska provera (100 segmenata): slaganje {HV["agreement"]*100:.0f} %, κ = {f2(HV["kappa"])} (95 % interval {f2(HV["kappa_ci95"][0])}–{f2(HV["kappa_ci95"][1])}), po valenci {f2(HV["kappa_valence"])}; bez predsedavajućih κ = {f2(HV["by_group"]["bez_predsedavajucih"]["kappa"])}. Najčešće neslaganje: ljutnja ↔ prezir; model propušta blage emocije.\n'
            f'Stil: sarkazam κ = {f2(HV["kappa_sarcasm"])}; direktno obraćanje κ = {f2(HV["kappa_direct"])} (model precenjuje: 46 % prema 23 %); uvreda κ ≈ 0 (nepouzdano). SL: samo 10 segmenata u proveri. Referentni model: κ ≈ {f2(EMV["ref_kappa_mapped"])}.')
fig.patches.append(FancyBboxPatch((0.04, 0.722), 0.31, 0.03, boxstyle='round,pad=0.002,rounding_size=0.006', fc='#fff4d6', ec='#c98500', lw=2, transform=fig.transFigure, figure=fig))
fig.text(0.195, 0.737, 'DELIMIČNO VALIDIRANO · κ čovek–model = ' + f2(HV['kappa']), ha='center', va='center', fontsize=14, fontweight='bold', color='#7a5300')
ax = fig.add_axes([0.20, 0.20, 0.43, 0.44])
yy = np.arange(len(rowsE))[::-1]
for yi, (lab, d) in zip(yy, rowsE):
    sh = d.grp.value_counts(normalize=True); left = 0
    for g_, c in EC.items():
        v = sh.get(g_, 0)
        ax.barh(yi, v, left=left, color=c, height=0.66, edgecolor=SURF if c != '#ece9e0' else '#b9b6ab', lw=2 if c != '#ece9e0' else 1)
        if v >= 0.07: ax.text(left + v / 2, yi, f'{v*100:.0f}', ha='center', va='center', fontsize=13, color='white' if c in ('#6250d6', '#eb6834') else INK, fontweight='bold')
        left += v
ax.set_yticks(yy); ax.set_yticklabels([f'{l.strip()}  (n={len(d)})' if not l.startswith(' ') else f'   {l.strip()}  (n={len(d)})' for l, d in rowsE], fontsize=14)
ax.set_xlim(0, 1); ax.set_xticks([0, .25, .5, .75, 1]); ax.set_xticklabels(['0', '25', '50', '75', '100 %'])
ax.tick_params(axis='y', length=0); ax.spines['left'].set_visible(False)
for i, (k, c) in enumerate(EC.items()):
    ex, ey = 0.20 + (i % 3) * 0.145, 0.69 - 0.028 * (i // 3) if False else 0
lx7 = [(0.20, 0.806), (0.285, 0.806), (0.20, 0.786), (0.20, 0.766), (0.30, 0.766)]
leg_pos = [(0.20, 0.688), (0.30, 0.688), (0.40, 0.688), (0.20, 0.665), (0.40, 0.665)]
for (k, c), (px, py) in zip(EC.items(), leg_pos):
    fig.patches.append(Rectangle((px, py), 0.009, 0.014, color=c, ec='#b9b6ab' if c == '#ece9e0' else c, transform=fig.transFigure, figure=fig))
    fig.text(px + 0.012, py + 0.007, k, fontsize=11.5, color=INK2, va='center')
ax.set_position([0.20, 0.20, 0.43, 0.44])
# desno: stil
ax = fig.add_axes([0.70, 0.21, 0.27, 0.43])
flags = [('sarcasm', 'sarkazam'), ('direct_address', 'direktno obraćanje\nprotivniku'), ('insult', 'uvreda / lični napad\n(κ nizak)')]
bl = [('AV – Srbija pobeđuje', '#eb6834'), ('Studentska lista', '#6250d6'), ('Predsedavajući', '#c98500')]
xg = np.arange(3)
for j, (b_, col) in enumerate(bl):
    d = EM[EM.bloc == b_]
    vals = [d[f].mean() for f, _ in flags]
    ax.bar(xg + (j - 1) * 0.27, vals, width=0.25, color='#9d9a90' if False else col, edgecolor=SURF, lw=1.5, alpha=0.9, label={'AV – Srbija pobeđuje': 'AV', 'Studentska lista': 'SL', 'Predsedavajući': 'Pred.'}[b_])
    for xi, v in zip(xg, vals): ax.text(xi + (j - 1) * 0.27, v + 0.015, f'{v*100:.0f}', ha='center', fontsize=12, color=INK)
ax.set_xticks(xg); ax.set_xticklabels([l for _, l in flags], fontsize=12); ax.set_ylim(0, 0.9); ax.set_yticks([0, .25, .5, .75]); ax.set_yticklabels(['0', '25', '50', '75 %'])
ax.grid(axis='y', color=GRID); ax.set_axisbelow(True); ax.legend(frameon=False, fontsize=12, ncol=3, loc='lower left', bbox_to_anchor=(0, 1.0))
ax.set_title('Udeo segmenata sa oznakom', fontsize=14, color=INK, loc='left', pad=34, fontweight='bold')
save(fig, 7)

# ================= slajd 1: sažetak =================
nspk = S[S.speaker != 'Nepoznat poslanik'].speaker.nunique()
neg_all = b('all', 'all').negative_share
fig = frame(f'Tri dana konstitutivne sednice: {pct(neg_all)} rečenica je negativno, a jedan govornik (A. Vučić) izgovara {pct(vw)} svih reči',
            'Analiza celog teksta triju stenograma: sentiment, teme, emocije (istraživački deo) i pokazatelji sukoba.',
            'Sve brojke proizlaze iz stenograma (privremenih, neredigovanih). Tumačenja su označena kao takva. Pouzdanost svake analize: slajd 9.')
tiles = [(f'{len(S):,}'.replace(',', '.'), 'rečenica\n(za sentiment)'), (f'{EM.seg_id.nunique():,}'.replace(',', '.'), 'segmenata\n(za teme i emocije)'), (f'{nspk}', 'govornika\n(+ anonimna upadica)'),
         (f'{int(S.n_words.sum()/1000)} hilj.', 'reči u analizi\n(sva tri dana)'), ('22', 'sankcija predsedavajućeg\n(8 opomena, 14 upozorenja)'), ('37', 'prijava povrede\nPoslovnika')]
for i, (big, small) in enumerate(tiles):
    x = 0.04 + i * 0.158
    fig.patches.append(FancyBboxPatch((x, 0.625), 0.145, 0.15, boxstyle='round,pad=0.003,rounding_size=0.01', fc='#f4f3ef', ec='#e0ded6', transform=fig.transFigure, figure=fig))
    fig.text(x + 0.0725, 0.732, big, ha='center', va='center', fontsize=30, fontweight='bold', color=INK)
    fig.text(x + 0.0725, 0.66, small, ha='center', va='center', fontsize=12.5, color=INK2, linespacing=1.3)
findings = [
 ('Ton razdvaja blokove, ne dane.', f'AV – Srbija pobeđuje: {pct(av.negative_share)} negativnih rečenica (95 % interval {pct(av.negative_lo)}–{pct(av.negative_hi)}), Studentska lista: {pct(sl.negative_share)} ({pct(sl.negative_lo)}–{pct(sl.negative_hi)}), predsedavajući 24 %. Razlike među danima su unutar greške modela. Udeo pozitivnih je nepouzdan.'),
 ('Debatu vodi jedan govornik.', f'A. Vučić: {pct(vw)} reči i 66 % negativnih rečenica; ton u vremenu uglavnom prati ko govori (r = 0,77). 10 od 12 tema prvi otvara njegov uvodni govor 1. dana.'),
 ('O čemu se govori.', 'Najveća tema je „demokratija i uloga parlamenta“ (20 % reči), a najnegativnije su napadi na SNS (75 %), kriminal i pravosuđe (73 %) i mediji (71 %). ParlaCAP: oko polovine govora je „Other“ (procedura i retorika, ne javne politike).'),
 ('Sukob je asimetričan i raste 3. dana.', 'Svih 22 sankcija izrekao je novoizabrani predsednik Čupić 3. dana; 7 od 8 opomena dobili su poslanici AV. 107 upadica, 37 prijava povrede Poslovnika. Emocije (umereno validirano, κ = 0,59): ljutnja ili prezir u 76 % segmenata AV i 36 % SL (SL: samo 10 segmenata u proveri).'),
]
y0 = 0.57
for i, (h, t) in enumerate(findings):
    yy_ = y0 - i * 0.128
    fig.patches.append(Rectangle((0.04, yy_ - 0.095), 0.005, 0.105, color=INK, transform=fig.transFigure, figure=fig))
    fig.text(0.055, yy_ + 0.005, h, fontsize=19, fontweight='bold', color=INK, va='top')
    fig.text(0.055, yy_ - 0.028, '\n'.join(textwrap.wrap(t, 150)), fontsize=14.5, color=INK2, va='top', linespacing=1.4)
save(fig, 1)

# ================= slajd 9: metod, pouzdanost, ograničenja =================
fig = frame('Metod i pouzdanost: ton i sukob su pouzdani, teme umereno, pozitivni sentiment i stil govora nisu pouzdani',
            'Za svaku analizu: šta je urađeno, kako je provereno i koliko joj se sme verovati. Revizije modela (commit) u donjem redu.',
            'Revizije: xlm-r-parlasent d2b85fa · bcms-bertic-parlasent-bcs-ter fe3127b · BAAI/bge-m3 5617a9f · ParlaCAP-Topic-Classifier 82a13c6 · te-sla/serbian-emotion-teslaxlm 3be268f. '
            'Stenogrami: SHA-256 u izveštaju o kontroli kvaliteta.')
cols_ = [('Analiza', 0.04, 14), ('Metod', 0.165, 60), ('Provera i pouzdanost', 0.50, 66), ('Ocena', 0.83, 24)]
tab = [
 ('Sentiment', 'xlm-r-parlasent (regresija 0–5) → 3 klase pragovima iz model card-a; sve 8.494 rečenice. BERTić ternarni upoređen i odbačen (macro-F1 0,57).',
  'Slepa provera 400 rečenica (strat. dan × blok): tačnost 64 %, macro-F1 0,58; negativno F1 0,79, neutralno 0,57, pozitivno 0,39. Pozitivno je precenjeno (model 21 %, provera 5 %).', 'Negativno: pouzdano.\nPozitivno: nepouzdano.'),
 ('Teme (izvedene)', 'bge-m3 vektori 2.124 segmenta → k-means k=12 (stabilnost ARI 0,58–0,61) + podela 3 velika klastera; 4 proceduralna spojena. Imenovano posle čitanja 10 segmenata po klasteru.',
  'Slepo dodeljeno 150 segmenata: slaganje 49 %, κ = 0,42; silueta ≈ 0,04 (teme se preklapaju). 74 % izabranih citata leži u segmentima te teme.', 'Umereno.\nOrijentaciono.'),
 ('Teme (ParlaCAP)', 'ParlaCAP na nivou izlaganja (546); provera na segmentima (2.124). Pouzdanost < 0,60 → „Mix“.',
  'Model card: macro-F1 0,71 na srpskom. 84 % reči je u izlaganjima > 512 tokena (model vidi samo početak). Oko 48 % „Other“.', 'Informativno.'),
 ('Emocije (istraž.)', 'Veliki jezički model, ručno čitanje svakog segmenta, 8 primarnih + 3 da/ne oznake; 6 paralelnih serija (2 serije ponovljene zbog greške u radu agenata).',
  'Ljudska provera 100 segmenata: κ čovek–model = 0,59 (95 % interval 0,47–0,70), slaganje 69 %; bez predsedavajućih κ = 0,45. Sarkazam κ 0,46, direktno obraćanje 0,22, uvreda ≈ 0. Ponovljeni prolaz modela: κ 0,76; referentni model: κ ≈ 0,02.', 'Umereno.\nStil nepouzdan.'),
 ('Pokazatelji sukoba', 'Direktno iz teksta: upadice „(Ime: …)“, opomene, povrede Poslovnika, replike, scenske napomene.',
  'Ručno provereno: upadice 20/20 tačno pripisanih; regex za opomene preciznost 4/6, odziv 4/7; povrede Poslovnika odziv 22/37 – konačne brojke su ručno potvrđene.', 'Pouzdano.'),
]
y = 0.768
for h, x, w in cols_: fig.text(x, y, h, fontsize=14, fontweight='bold', color=INK)
y -= 0.022
for r in tab:
    fig.patches.append(Rectangle((0.04, y + 0.004), 0.92, 0.0008, color='#d9d7cf', transform=fig.transFigure, figure=fig))
    for txt, (h, x, w) in zip(r, cols_):
        bold = x in (0.04, 0.83)
        fig.text(x, y - 0.006, '\n'.join(textwrap.wrap(txt, w)) if not bold or x == 0.83 else txt, fontsize=12.5 if bold else 11.5, color=INK if bold else INK2,
                 fontweight='bold' if bold else 'normal', va='top', linespacing=1.3)
    y -= 0.086
fig.text(0.04, 0.275, 'Ograničenja', fontsize=14, fontweight='bold', color=INK)
lims = ['Stenogrami su privremeni (neredigovani, neautorizovani); izmene u autorizovanoj verziji nisu obuhvaćene.',
        'Slepe provere sentimenta (400 rečenica) i tema (150 segmenata) označio je veliki jezički model pre uvida u predviđanja, ne ljudski anotator; mere doslednost. Emocije su proverene ljudski (100 segmenata).',
        'Vučić daje 51 % reči: ukupni udeli bloka AV zapravo opisuju njega; AV bez Vučića je blaži (ljutnja/prezir 59 % umesto 76 %).',
        'Blok „Manjinske liste“ i „Nepoznato“ su mali (207 i 6 rečenica); blokovi su utvrđeni glasanjem i govorima; Tandira, Tasić Knežević i Kamberija potvrdila je korisnica.']
fig.text(0.04, 0.252, '\n'.join('• ' + '\n   '.join(textwrap.wrap(l, 175)) for l in lims), fontsize=11.5, color=INK2, va='top', linespacing=1.35)
save(fig, 9)
print('SVE OK')
