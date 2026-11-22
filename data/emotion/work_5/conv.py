import json,sys
# ulaz: linije "id emotion [s] [i] [d]"; dodaje u izlaz
out='/home/user/skupstina-srbije-sentiment-analysis/data/emotion/out/out_batch_5.jsonl'
valid={'anger','contempt','fear','sadness','pride','hope','gratitude','none'}
rows=[]
for ln in open(sys.argv[1]):
    p=ln.split()
    if not p: continue
    assert p[1] in valid,ln
    fl=set(p[2:]); assert fl<=set('sid'),ln
    rows.append({"id":p[0],"emotion":p[1],"sarcasm":'s' in fl,"insult":'i' in fl,"direct_address":'d' in fl})
with open(out,'a') as f:
    for r in rows: f.write(json.dumps(r,ensure_ascii=False)+"\n")
print(len(rows))
