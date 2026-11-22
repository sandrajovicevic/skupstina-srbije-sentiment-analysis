import json,sys
# ulaz: linije "id emotion flags" gde su flags slova s/i/d ili -
b={x['id'] for x in json.load(open('../batches/batch_4.json'))}
C={'anger','contempt','fear','sadness','pride','hope','gratitude','none'}
out=[]
for l in open('labels.txt'):
    p=l.split()
    if not p: continue
    i,e,f=p[0],p[1],p[2]
    assert i in b and e in C and set(f)<=set('sid-'),l
    out.append(json.dumps({"id":i,"emotion":e,"sarcasm":'s' in f,"insult":'i' in f,"direct_address":'d' in f},ensure_ascii=False))
ids=[json.loads(o)['id'] for o in out]
assert len(ids)==len(set(ids))
open('../out/out_batch_4.jsonl','w').write('\n'.join(out)+'\n')
print(len(out))
