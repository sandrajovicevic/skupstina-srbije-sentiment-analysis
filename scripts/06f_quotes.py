"""Korak 5e: po 3 citata po temi – ručno izabrani iz reprezentativnih segmenata (pročitanih), dopunjeni
rečenicama iz iste teme sa ključnim rečima kada izabrani citat nije u segmentu te teme."""
import os, pandas as pd
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = pd.read_csv(f'{ROOT}/data/processed/sentences_sentiment_topics.csv')
picks={'T01':['šest potpredsednika da bismo imali šest vozila','sa lista nacionalnih manjina mogli da budu isto pored vas','SNS nije predložio ni jednog kandidata nacionalnih manjina'],
'T02':['Prvi od tih zadataka je da suštinski promenimo','poverena mi je ogromna čast','Predlažemo čoveka u čijoj se ličnosti'],
'T03':['Vama smeta jedna televizija','apsolutno dajem podršku Televiziji','To je televizija koja je satanizovala'],
'T04':['za mene je užasno kad vi pobeđujete','Mi ne moramo da se slažemo oko svega','Srbija pobeđuje i Srbija će pobediti'],
'T05':['hvala vam na prilici da ukažem na povredu Poslovnika','Zloupotreba povrede Poslovnika','Povreda člana 107. – dostojanstvo'],
'T06':['stručniji čovek za poštanske sandučiće','Čovek nije profesor','Znao je na univerzitetskim amfiteatrima'],
'T07':['Obećali ste da će studenti ući u Skupštinu','Studentska lista je proglašena bandom','Studentska lista za koju je inače glasalo'],
'T08':['A šta vam je smešno?','Nedostaje kućno vaspitanje','Ne možete pristojno ni da saslušate'],
'T09':['Na Ubu blokaderi','Nisu osudili upucavanje','nazivali i ustašom'],
'T10':['Odakle vam zgrade','tajkunsko-parazitska lista','nemilice trošili pare poreskih obveznika'],
'T11':['istureno političko krilo organizovanog kriminala','caruju kriminalci iz kavačkog klana','horde kriminalaca'],
'T12':['snaga decibela nikada nije snaga argumenata','Ubili ste 35 godina staru demokratiju','Svest o različitostima'],
'P00':['Sada dajem reč predstavniku predlagača, gospodinu Vučiću','Molim vas da ne dobacujete.','Izričem vam opomenu.']}
KW={'T02':'kandidat|čast|izabr','T03':'televizi|RTS|Informer|medij','T05':'Poslovnik','T06':'profesor|docent|stručn|radov','T08':'smešno|sram|vaspitanj|vičete|smejete','T10':'evra|stan|para|imovin|zgrad','T11':'kriminal|policij|uhaps|tužil','T12':'demokrat|parlament|opozicij'}
out=[]
for t,subs in picks.items():
    rows=[]
    for s in subs:
        m=S[S.text.str.contains(s,regex=False) & S.topic.fillna('').str.startswith(t)]
        if len(m): r=m.iloc[0]; rows.append(dict(topic_code=t,topic=r.topic,speaker=r.speaker,bloc=r.bloc,day=r.day,clock=r.clock,quote=r.text))
    used={r['speaker'] for r in rows}; blocs={r['bloc'] for r in rows}
    if len(rows)<3:
        c=S[S.topic.fillna('').str.startswith(t)&S.n_words.between(7,26)&S.text.str.contains(KW[t],case=False)]
        c=c.assign(pri=~c.bloc.isin(blocs)).sort_values(['pri','n_words'],ascending=[False,True])
        for r in c.itertuples():
            if r.speaker in used: continue
            rows.append(dict(topic_code=t,topic=r.topic,speaker=r.speaker,bloc=r.bloc,day=r.day,clock=r.clock,quote=r.text)); used.add(r.speaker)
            if len(rows)==3: break
    out+=rows
pd.DataFrame(out).to_csv(f'{ROOT}/data/processed/topics_quotes.csv',index=False); print(len(out))
