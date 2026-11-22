import sys,json
# usage: conv.py file ; lines: id emotion [s] [i] [d]
for l in open(sys.argv[1]):
    p=l.split()
    if not p: continue
    f=set(p[2:])
    print(json.dumps({"id":p[0],"emotion":p[1],"sarcasm":'s' in f,"insult":'i' in f,"direct_address":'d' in f}))
