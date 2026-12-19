"""Mine repeated multi-word phrases per speaker (maximal n-grams), with per-day counts and distinctiveness.
Usage: python3 -I phrases_mine.py <sentences.jsonl> <speaker|ALL> <min_count> [top]
"""
import sys, json, re, collections, math
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from blocs import EXCLUDE

W = re.compile(r"[a-zčćžšđ]+(?:-[a-zčćžšđ]+)?")
STOP = set('i u da je se na su ne to sa za od a što ste ja vi mi ti on oni ona će ćete smo sam bi bilo kao li ali ili pa ni nije ga mu im ih nam vam me te koji koja koje kada kad sve sada ovo ovde ono tako samo još nešto neko ko šta kako zašto gde jer do po iz o pre posle bez kod prema jedan jedna jedno ovaj ova taj ta tu sebe svoj svoje svoju svi nas vas bih biste bismo bio bila bili biti ima imate imamo nema može možete mogu treba onda dakle evo eto baš već da je ne nisu niste nisam koju kojih kojima koga kome čega njih njega njoj njima mene meni tebi vama nama ovog ovom ove ovi tog tom te ti'.split())

def toks(s):
    return W.findall(s.lower())

def main(path, who, minc, top=60, minratio=0.0):
    R = [json.loads(l) for l in open(path, encoding='utf-8')]
    R = [r for r in R if r['speaker'] not in EXCLUDE]
    target = [r for r in R if r['speaker'] == who]
    others = [r for r in R if r['speaker'] != who]
    def grams(rows, n):
        c = collections.Counter(); byday = collections.defaultdict(collections.Counter)
        for r in rows:
            t = toks(r['text'])
            seen = set()
            for i in range(len(t) - n + 1):
                g = ' '.join(t[i:i + n])
                c[g] += 1; byday[g][r['day']] += 1
        return c, byday
    cand = {}
    for n in range(2, 9):
        c, bd = grams(target, n)
        oc, _ = grams(others, n)
        for g, k in c.items():
            if k < minc:
                continue
            ws = g.split()
            if sum(w not in STOP for w in ws) < (1 if n <= 3 else 2):
                continue
            if ws[0] in ('i', 'a', 'pa') or ws[-1] in ('i', 'a', 'da', 'je', 'se', 'u', 'na', 'sa', 'za', 'od', 'što'):
                continue
            cand[g] = (k, oc.get(g, 0), dict(bd[g]))
    # keep maximal phrases: drop g if a longer candidate contains it with >= 80% of its count
    keys = sorted(cand, key=lambda g: -len(g.split()))
    keep = []
    for g in sorted(cand, key=lambda g: (-cand[g][0], -len(g))):
        k = cand[g][0]
        if any(g != h and (' ' + g + ' ') in (' ' + h + ' ') and cand[h][0] >= 0.8 * k for h in keys if len(h.split()) > len(g.split())):
            continue
        keep.append(g)
    keep.sort(key=lambda g: -cand[g][0])
    tw = sum(len(toks(r['text'])) for r in target); ow = sum(len(toks(r['text'])) for r in others)
    print(f'{who}: {len(target)} sentences, {tw} words; candidates {len(keep)}')
    for g in keep[:top]:
        k, o, bd = cand[g]
        ratio = (k / tw) / ((o + 0.5) / ow)
        if ratio < minratio:
            continue
        print(f"{k:4d} others={o:3d} ratio={ratio:6.1f} days={bd.get('17',0)}/{bd.get('18',0)}/{bd.get('19',0)}  {g}")

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]) if len(sys.argv) > 4 else 60, float(sys.argv[5]) if len(sys.argv) > 5 else 0.0)
