import sys,json
b=json.load(open('/home/user/skupstina-srbije-sentiment-analysis/data/emotion/batches/batch_3.json'))
a,e=int(sys.argv[1]),int(sys.argv[2])
for x in b[a:e]:
    print(f"[{x['id']}] {x['speaker']} ({x['kind']}): {x['text']}\n")
