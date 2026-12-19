"""Count curated phrase regexes per speaker and day, with sample contexts.
Usage: python3 -I phrase_count.py <sentences.jsonl> <spec.json> <out.json> [samples]
spec.json: list of {"group", "speaker", "label", "rx"}  (speaker = exact name in sentences.jsonl)
Counts every match (several in one sentence count separately). Also reports matches by all other speakers.
"""
import sys, json, re, collections
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from blocs import EXCLUDE

def main(sent_p, spec_p, out_p, ns=2):
    R = [json.loads(l) for l in open(sent_p, encoding='utf-8')]
    R = [r for r in R if r['speaker'] not in EXCLUDE]
    spec = json.load(open(spec_p, encoding='utf-8'))
    out = []
    for s in spec:
        rx = re.compile(s['rx'], re.I)
        days = collections.Counter(); others = collections.Counter(); samples = []
        for r in R:
            k = len(rx.findall(r['text']))
            if not k:
                continue
            if r['speaker'] == s['speaker']:
                days[r['day']] += k
                if len(samples) < ns:
                    m = rx.search(r['text'])
                    samples.append(f"[{r['day']}] …{r['text'][max(0, m.start() - 90):m.end() + 60]}…")
            else:
                others[r['speaker']] += k
        tot = sum(days.values())
        out.append(dict(s, d17=days.get(17, 0) + days.get('17', 0), d18=days.get(18, 0) + days.get('18', 0),
                        d19=days.get(19, 0) + days.get('19', 0), total=tot, others=sum(others.values()),
                        others_top=others.most_common(3), samples=samples))
        print(f"{tot:4d} ({out[-1]['d17']}/{out[-1]['d18']}/{out[-1]['d19']}) others={sum(others.values()):3d} | {s['speaker'][:22]:22s} | {s['label']}")
        for x in samples:
            print('       ', x)
    json.dump(out, open(out_p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]) if len(sys.argv) > 4 else 2)
