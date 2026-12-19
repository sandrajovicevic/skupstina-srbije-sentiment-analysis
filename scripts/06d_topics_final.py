"""Korak 5c: konačne teme (k=12 + stabilne podele), izvoz, uzorak 150 za slepu proveru."""
import os,numpy as np,pandas as pd
from sklearn.cluster import KMeans
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.makedirs(f'{ROOT}/data/interim', exist_ok=True)
G=pd.read_csv(f'{ROOT}/data/interim/segments_k12.csv'); E=np.load(f'{ROOT}/data/interim/segment_emb_bge_m3.npy')
sub={}
for c,k in [(8,2),(10,3),(1,2)]:
    idx=np.where(G.cluster==c)[0]; lab=KMeans(k,n_init=10,random_state=0).fit_predict(E[idx])
    for i,l in zip(idx,lab): sub[i]=f'{c}.{l}'
G['cl']=[sub.get(i,str(c)) for i,c in enumerate(G.cluster)]
NAMES={'0':'T01 Potpredsednici, opozicija i manjine','1.1':'T02 Svečana obraćanja i predstavljanje kandidata','3':'T03 Mediji: Informer i RTS',
 '4':'T04 Izborni rezultat, birači i patriotske poruke','6':'T05 Povrede Poslovnika i sporovi o pravilima','8.0':'T06 Stručnost kandidata (Radenović – Čupić)',
 '8.1':'T07 Studentska lista: legitimitet i studenti','9':'T08 Ponašanje u sali, podsmeh, međusobne optužbe','10.0':'T09 Napadi na SNS posle izbora',
 '10.1':'T10 Imovina, novac i „afere“','10.2':'T11 Kriminal, policija i pravosuđe','11':'T12 Demokratija i uloga parlamenta',
 '2':'P00 Proceduralno / vođenje sednice','5':'P00 Proceduralno / vođenje sednice','7':'P00 Proceduralno / vođenje sednice','1.0':'P00 Proceduralno / vođenje sednice'}
G['topic']=G.cl.map(NAMES)
assert G.topic.notna().all()
G.drop(columns=['norm']).to_csv(f'{ROOT}/data/processed/segments_topics.csv',index=False)
w=G.groupby('topic').n_words.sum(); print((w/w.sum()).round(3))
V=G.sample(150,random_state=2026)[['seg_id','text']]
V.to_csv(f'{ROOT}/data/validation/topics_sample_150_blind.csv',index=False)
