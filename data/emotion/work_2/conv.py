import json
C={'anger','contempt','fear','sadness','pride','hope','gratitude','none'}
out=[];seen=set()
for l in open('/home/user/skupstina-srbije-sentiment-analysis/data/emotion/work_2/entries.txt'):
    l=l.strip()
    if not l: continue
    i,e,f=l.split()
    assert e in C and i not in seen,l
    assert set(f)<=set('sid-'),l
    seen.add(i)
    out.append(json.dumps({"id":i,"emotion":e,"sarcasm":'s' in f,"insult":'i' in f,"direct_address":'d' in f},ensure_ascii=False))
open('/home/user/skupstina-srbije-sentiment-analysis/data/emotion/out/out_batch_2.jsonl','w').write('\n'.join(out)+'\n')
print(len(out))
