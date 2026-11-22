import json,sys
d=json.load(open('batches/batch_5.json'))
a,b=int(sys.argv[1]),int(sys.argv[2])
for i,x in enumerate(d[a:b],a):
    print(f"[{x['id']}] {x['speaker']}: {x['text']}\n")
