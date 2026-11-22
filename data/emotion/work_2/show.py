import json,sys
d=json.load(open('/home/user/skupstina-srbije-sentiment-analysis/data/emotion/batches/batch_2.json'))
a=int(sys.argv[1]);b=a+35
for i,x in enumerate(d[a:b],a):
    print(f"[{i}] {x['id']} | {x['speaker']} | {x['kind']}\n{x['text']}\n")
