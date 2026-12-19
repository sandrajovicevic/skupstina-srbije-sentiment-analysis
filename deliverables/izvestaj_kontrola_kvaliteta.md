# Izveštaj o kontroli kvaliteta

Stranica sednice: https://www.parlament.gov.rs/Prva_sednica_Narodne_skup%C5%A1tine_Republike_Srbije_u_Petnaestom_sazivu.54099.941.html

## 1. Dokumenti (link, veličina, SHA-256)

| dan | fajl | bajtova | SHA-256 | pasusa | reči |
|---|---|---:|---|---:|---:|
| 1 | [Prva (konstitutivna) sednica NSRS u Petnaestom sazivu, odrzana 17. novembra 2026. godine lat.docx](https://www.parlament.gov.rs/upload/archive/files/lat/doc/stenografske_beleske/Prva%20%28konstitutivna%29%20sednica%20NSRS%20u%20Petnaestom%20sazivu%2C%20odrzana%2017.%20novembra%202026.%20godine%20lat.docx) | 158613 | `1fae233d65afb082cab8f90dcb4e5fa7b731eb8b4772ed460791aeb0523e1e5b` | 621 | 31302 |
| 2 | [Prva (konstitutivna) sednica NSRS u Petnaestom sazivu, 2. dan rada, 18. novembar 2026. godine lat.docx](https://www.parlament.gov.rs/upload/archive/files/lat/doc/stenografske_beleske/Prva%20%28konstitutivna%29%20sednica%20NSRS%20u%20Petnaestom%20sazivu%2C%202.%20dan%20rada%2C%2018.%20novembar%202026.%20godine%20lat.docx) | 229997 | `bb81d93bd75acead79b83e7d6faba6c26d8f1fdd42ea98f10fd88a90d84d680f` | 963 | 47812 |
| 3 | [Prva (konstitutivna) sednica NSRS u Petnaestom sazivu, 3. dan rada, 19. novembar 2026. godine lat.docx](https://www.parlament.gov.rs/upload/archive/files/lat/doc/stenografske_beleske/Prva%20%28konstitutivna%29%20sednica%20NSRS%20u%20Petnaestom%20sazivu%2C%203.%20dan%20rada%2C%2019.%20novembar%202026.%20godine%20lat.docx) | 303143 | `552de4c8f7307df9556baaeff2af5077998b9ba4c23386f786d1f2a6e11ce79a` | 2233 | 68213 |

Preuzeti fajlovi su identični (SHA-256) fajlovima koje je priložio autor analize. Dva nezavisna izvlačenja teksta (word/document.xml i pandoc) daju isti broj pasusa i reči za sva tri dana. Fusnote, zaglavlja, podnožja, tabele, okviri za tekst i praćene izmene: prazni/nepostojeći. Beleške su privremene (neredigovane i neautorizovane).

## 2. Obim

- rečenica: **8494**; segmenata: **2124**; reči: **140943**
- govornika: **53** imenovanih + 1 anonimna upadica ("Narodni poslanik")
- generalni sekretar (Srđan Smiljanić, prozivka) izostavljen iz analize govora
- po danu (rečenice): 1. dan 1753, 2. dan 2744, 3. dan 3997

## 3. Modeli (revizija = commit hash)

| model | revizija | namena |
|---|---|---|
| classla/xlm-r-parlasent | `d2b85face108b9a2ad36aa793115810f5efd783b` | sentiment (primarni, izabran) |
| classla/bcms-bertic-parlasent-bcs-ter | `fe3127b5d762b343c5beec1f52b970dc0eb27cd2` | sentiment (poređenje, odbačen) |
| classla/ParlaCAP-Topic-Classifier | `82a13c61ff63b3450638e35f7b1b2cb9e6694ad6` | CAP teme |
| BAAI/bge-m3 | `5617a9f61b028005a4858fdac845db406aefb181` | vektori segmenata za teme |
| te-sla/serbian-emotion-teslaxlm | `3be268fae557df0a258150207813d993dc9551a2` | referentni model emocija |

Ostalo: PyTorch 2.15.0 (CPU), transformers 5.24.0, sentence-transformers 6.3.0. Emocije (primarno označavanje): veliki jezički model Claude (agenti, serije po 354 segmenta).

## 4. Validacije

**Sentiment (400 rečenica, stratifikovano dan × blok, izvučeno PRE predviđanja):** xlm-r-parlasent tačnost 0.635, macro-F1 0.583; BERTić tačnost 0.640, macro-F1 0.575. Matrica konfuzije xlm-r (redovi=ručno, kolone=model; neg/neu/poz): [[137, 25, 6], [40, 91, 73], [1, 1, 26]]. Udeli: vidi `data/validation/sentiment_model_vs_manual_shares.csv`. Pozitivno je precenjeno (model ≈ 21 %, ručno ≈ 5 %); razlike među danima (50–57 % negativnih) su unutar greške i nisu prikazane kao nalaz. 95 % bootstrap intervali: `data/processed/sentiment_shares_bootstrap.csv`.

**Teme (150 segmenata, naslepo):** slaganje 0.487, Cohenov κ 0.422. Izbor k=12 po stabilnosti: `data/interim/topic_k_selection.csv` (nastaje skriptom 06; nije u repozitorijumu).

**Emocije (ljudska provera, svih 100 segmenata; redovi 22 i 93 su naknadno popunjeni):** slaganje čovek–model 69 %, Cohenov κ = 0.587 (95 % bootstrap interval 0.47–0.70); po valenci (negativna/pozitivna/bez) κ = 0.708, slaganje 84 %. Po grupama: predsedavajući κ = 0.74 (n=26), ostali κ = 0.45 (n=74), AV κ = 0.50 (n=63), SL κ = 0.18 (n=10, premalo). Da/ne oznake: sarkazam κ = 0.46, direktno obraćanje κ = 0.22 (model 46 % prema 23 % u ljudskim oznakama), uvreda κ = -0.05 (model 3 % prema 10 %). Udeo ljutnje/prezira u proveri, AV: ljudska oznaka 73 %, model 70 % (n=63). Greške: u 11 slučajeva model je dao „bez emocije“ gde ljudska oznaka beleži emociju (pretežno ponos); najčešća zamena je ljutnja ↔ prezir (10 puta je ljudska oznaka ljutnja, a model prezir). Ponovljeni prolaz modela (100 segmenata, odvojeni agent): κ = 0.76; referentni model te-sla: κ = 0.02. Podaci: `data/validation/emotion_human_vs_model.csv`, `emotion_human_validation_metrics.json`.

**Pokazatelji sukoba:** upadice 20/20 tačno pripisanih (uzorak 20); regex za opomene preciznost 4/6, odziv 4/7; povrede Poslovnika: regex odziv 22/37, konačno 37 ručno potvrđenih; replike ručno prebrojane.

## 5. Ispravke imena, oznaka i vremena

| vrsta | dan | pasus | original | ispravka | dokaz |
|---|---|---|---|---|---|
| vreme | 1 | 132 | 6/1 MT/MJ 12.20 – 14.30 | 6/1 14.20 – 14.30 | prethodna traka 5/1 14.10–14.20, sledeća 7/1 14.30–14.40; "12.20" je skok unazad |
| oznaka | 1 | 480 | PREDSEDNIK | PREDSEDAVAJUĆI (Stojan Radenović) | predsednik Skupštine još nije izabran (izabran tek 19.11, pasus 660 dana 3); sednicom predsedava Radenović |
| ime | 2 | 701 | Ana Brbanić | Ana Brnabić | upadica "(Ana Brbanić: ...)"; nema poslanika tog imena u prozivci; Ana Brnabić jeste |
| ime | 2 | 747 | PETAR MITEV | Petar Mitov | oznaka "PETAR MITEV" (dan 2); prozivka: "Mitov Petar"; ista formula obraćanja kao ostale oznake PETAR MITOV |
| oznaka | 2 | 874 | PREDSEDNIK | PREDSEDAVAJUĆI (Stojan Radenović) | predsednik Skupštine još nije izabran (izabran tek 19.11, pasus 660 dana 3); sednicom predsedava Radenović |
| vreme | 3 | 313 | 14/1 JD/MJ 12-15 – 12.25 | 14/1 12.15 – 12.25 | format "12-15" umesto "12.15"; prethodna 13/1 12.05–12.15 |
| ime | 3 | 978 | JOVA BAKIĆ | Jovo Bakić | oznaka "JOVA BAKIĆ" (dan 3); u prozivci i ostalim oznakama "Jovo Bakić" |
| ime | 3 | 997 | ALEKSANDAR NEŠKOIVIĆ | Aleksandar Nešković | oznaka "ALEKSANDAR NEŠKOIVIĆ"; prozivka: "Nešković Aleksandar" |
| govornik | 3 | 2173–2174 | bez oznake (u nastavku prozivke) | Aleksandar Čupić (PREDSEDNIK) | najava pauze i rezultata – ovlašćenje predsedavajućeg; sledeća oznaka 2177 PREDSEDNIK |

Dodatno: oznaka „BILjANA PANTIĆ PILjA“ (velika slova „Lj“ pogrešno kodirano kao „L j“) normalizovana u „Biljana Pantić Pilja“; „Ana Brbanić“ (upadica) → „Ana Brnabić“.

## 6. Mapiranje govornika u blokove (dokaz)

Pripadnost: javno glasanje prozivkom 19. 11. za predsednika Skupštine (Čupić → Studentska lista, Radenović → AV) i samoidentifikacija u govorima; izuzeci su označeni. Predsedavajući (Radenović, Čupić, Macura) vode se posebno. Manjinske liste: Pastor (Savez vojvođanskih Mađara), Zukorlić (Stranka pravde i pomirenja), Kamberi (predsednik Partije za demokratsko delovanje; potvrdio autor analize). Tandir i Tasić Knežević: pripadnici SNS (potvrdio autor analize), a glasali su i za Radenovića. Odsutni pri prozivci rešeni iz govora: Brnabić, Jovanov, Vučević (AV), Mitov (SL, predsedavajući 19. 11.).

| govornik | blok | glas u prozivci | dokaz | rečenica |
|---|---|---|---|---:|
| Aleksandar Vučić | AV – Srbija pobeđuje | Stojan Radenović | prozivka 19.11: glasao/la za Stojana Radenovića | 4291 |
| Stojan Radenović | Predsedavajući | Stojan Radenović | predsedava sednicom u ovim delovima; glas pri izboru predsednika: Stojan Radenović | 673 |
| Milenko Jovanov | AV – Srbija pobeđuje | Odsutan | odsutan pri prozivci; d1p83 zamenik predsednika poslaničke grupe "Aleksandar Vučić – Srbija pobeđuje"; d1p539 govori u ime te grupe | 332 |
| Aleksandar Čupić | Predsedavajući | Aleksandar Čupić | predsedava sednicom u ovim delovima; glas pri izboru predsednika: Aleksandar Čupić | 576 |
| Ana Brnabić | AV – Srbija pobeđuje | odsutna | odsutna pri prozivci; d1p485–486 govori o "nama" sa liste AV – Ujedinjena Srbija nasuprot "vi sa Studentske liste"; d2p340 "šefa naše poslaničke grupe" (Vučić) | 201 |
| Nebojša Bakarec | AV – Srbija pobeđuje | Stojan Radenović | prozivka 19.11: glasao/la za Stojana Radenovića | 133 |
| Aleksandar Mirković | AV – Srbija pobeđuje | Stojan Radenović | prozivka 19.11: glasao/la za Stojana Radenovića | 137 |
| Balint Pastor | Manjinske liste | Aleksandar Čupić | d1p94: "narodni poslanici Saveza vojvođanskih Mađara podneli…"; d1p17 lista "Savez vojvođanskih Mađara – dr Balint Pastor"; glasao za Čupića | 110 |
| Jovo Bakić | Studentska lista | Aleksandar Čupić | prozivka 19.11: glasao/la za Aleksandra Čupića | 207 |
| Jugoslav Gašić | Studentska lista | Aleksandar Čupić | prozivka 19.11: glasao/la za Aleksandra Čupića | 70 |
| Marijan Rističević | AV – Srbija pobeđuje | Stojan Radenović | prozivka 19.11: glasao/la za Stojana Radenovića | 119 |
| Marina Raguš | AV – Srbija pobeđuje | Stojan Radenović | prozivka 19.11: glasao/la za Stojana Radenovića | 97 |
| Miroslav Petrašinović | AV – Srbija pobeđuje | Stojan Radenović | prozivka 19.11: glasao/la za Stojana Radenovića | 76 |
| Željko Hubač | Studentska lista | Aleksandar Čupić | prozivka 19.11: glasao/la za Aleksandra Čupića | 91 |
| Nataša Jovanović | AV – Srbija pobeđuje | Stojan Radenović | prozivka 19.11: glasao/la za Stojana Radenovića | 59 |
| Miloš Vučević | AV – Srbija pobeđuje | odsutan | odsutan pri prozivci; d2p186 "mi sa liste Aleksandar Vučić – Srbija pobeđuje"; kandidat te liste za potpredsednika (d3p731) | 78 |
| Vladimir Đukanović | AV – Srbija pobeđuje | Stojan Radenović | prozivka 19.11: glasao/la za Stojana Radenovića | 92 |
| Aleksandra Štimac | Studentska lista | Aleksandar Čupić | prozivka 19.11: glasao/la za Aleksandra Čupića | 67 |
| Nataša Tasić Knežević | AV – Srbija pobeđuje | Stojan Radenović | glasala za Radenovića; d3p1740 brani "1.700.000 ljudi koji su glasali za Aleksandra Vučića"; pripadnica SNS (potvrdio autor analize) | 73 |
| Uglješa Mrdić | AV – Srbija pobeđuje | Stojan Radenović | prozivka 19.11: glasao/la za Stojana Radenovića | 70 |
| Biljana Pantić Pilja | AV – Srbija pobeđuje | Stojan Radenović | prozivka 19.11: glasao/la za Stojana Radenovića | 72 |
| Vladimir Balać | AV – Srbija pobeđuje | Stojan Radenović | prozivka 19.11: glasao/la za Stojana Radenovića | 71 |
| Usame Zukorlić | Manjinske liste | Aleksandar Čupić | d2p356: "Stranka pravde i pomirenja donela odluku da podrži kandidata Studentske liste"; d2p…: "sa moje liste nije ušla"; glasao za Čupića | 46 |
| Nikola Vukelić | AV – Srbija pobeđuje | Stojan Radenović | prozivka 19.11: glasao/la za Stojana Radenovića | 39 |
| Aleksandar Šešelj | AV – Srbija pobeđuje | Stojan Radenović | prozivka 19.11: glasao/la za Stojana Radenovića | 28 |
| Vjerica Radeta | AV – Srbija pobeđuje | Stojan Radenović | prozivka 19.11: glasao/la za Stojana Radenovića | 48 |
| Šaip Kamberi | Manjinske liste | Uzdržan | potvrdio autor analize: predsednik Partije za demokratsko delovanje (PDD, albanska manjinska stranka); prozivka: uzdržan; d2p488–492 govori o položaju Albanaca u Preševskoj dolini | 51 |
| Samir Tandir | AV – Srbija pobeđuje | Stojan Radenović | glasao za Radenovića; podrška TV Informer, kritika SL; pripadnik SNS (potvrdio autor analize) | 47 |
| Miloš Stojković | AV – Srbija pobeđuje | Stojan Radenović | prozivka 19.11: glasao/la za Stojana Radenovića | 36 |
| Petar Mitov | Studentska lista | odsutan | odsutan pri prozivci; d3p23 predsedavajući: "pripadaju ovoj opciji Studenti pobeđuju – Petar Mitov, Zoran Đajić, Dražen Drašković…" | 61 |
| Slobodan Bubnjević | Studentska lista | Aleksandar Čupić | prozivka 19.11: glasao/la za Aleksandra Čupića | 34 |
| Milan Radin | AV – Srbija pobeđuje | Stojan Radenović | prozivka 19.11: glasao/la za Stojana Radenovića | 35 |
| Uroš Radulović | AV – Srbija pobeđuje | Stojan Radenović | prozivka 19.11: glasao/la za Stojana Radenovića | 29 |
| Sanja Belić | Studentska lista | Aleksandar Čupić | prozivka 19.11: glasao/la za Aleksandra Čupića | 25 |
| Risto Kostov | AV – Srbija pobeđuje | Stojan Radenović | prozivka 19.11: glasao/la za Stojana Radenovića | 30 |
| Milica Vasiljević Blagojević | Studentska lista | Aleksandar Čupić | prozivka 19.11: glasao/la za Aleksandra Čupića | 29 |
| Nada Macura | Predsedavajući | Stojan Radenović | predsedava sednicom u ovim delovima; glas pri izboru predsednika: Stojan Radenović | 25 |
| Sanja Fric | Studentska lista | Aleksandar Čupić | prozivka 19.11: glasao/la za Aleksandra Čupića | 21 |
| Milovan Drecun | AV – Srbija pobeđuje | Stojan Radenović | prozivka 19.11: glasao/la za Stojana Radenovića | 31 |
| Feđa Dimović | Studentska lista | Aleksandar Čupić | prozivka 19.11: glasao/la za Aleksandra Čupića | 40 |
| Stefan Krkobabić | AV – Srbija pobeđuje | Stojan Radenović | prozivka 19.11: glasao/la za Stojana Radenovića | 24 |
| Dejan Šoškić | Studentska lista | Aleksandar Čupić | prozivka 19.11: glasao/la za Aleksandra Čupića | 28 |
| Miroslav Andrić | Studentska lista | Aleksandar Čupić | prozivka 19.11: glasao/la za Aleksandra Čupića | 14 |
| Vera Radović | Studentska lista | Aleksandar Čupić | prozivka 19.11: glasao/la za Aleksandra Čupića | 23 |
| Dražen Drašković | Studentska lista | Aleksandar Čupić | prozivka 19.11: glasao/la za Aleksandra Čupića | 17 |
| Ilija Srdanović | Studentska lista | Aleksandar Čupić | prozivka 19.11: glasao/la za Aleksandra Čupića | 10 |
| Mirjana Nikolić | Studentska lista | Aleksandar Čupić | prozivka 19.11: glasao/la za Aleksandra Čupića | 4 |
| Adem Mavrić | Studentska lista | Aleksandar Čupić | d3p730 "Adem Mavrić, izabran sa Izborne liste Studentska lista"; glasao za Čupića | 12 |
| Zoran Đajić | Studentska lista | Aleksandar Čupić | prozivka 19.11: glasao/la za Aleksandra Čupića | 3 |
| Sara El Sarag | Studentska lista | nan | prozivka 19.11: "El Sarag Sarah – Aleksandar Čupić" (ime u prozivci napisano Sarah) | 4 |
| Aleksandar Nešković | Studentska lista | Aleksandar Čupić | prozivka 19.11: glasao/la za Aleksandra Čupića | 1 |
| Tatjana Grujić | Studentska lista | Aleksandar Čupić | prozivka 19.11: glasao/la za Aleksandra Čupića | 1 |
| Nepoznat poslanik | Nepoznato | nan | upadica "(Narodni poslanik: …)" bez imena | 2 |
| Nina Kuburović | AV – Srbija pobeđuje | Stojan Radenović | prozivka 19.11: glasao/la za Stojana Radenovića | 1 |

## 7. Šta nije moglo ili nije urađeno, i zašto

- **Ljudska validacija emocija** urađena na svih 100 segmenata; uzorak ima samo 10 segmenata Studentske liste, pa se za taj blok ne može tvrditi ništa čvrsto. Oznake stila (sarkazam, direktno obraćanje, uvreda) nisu pouzdane.
- **Pragovi ParlaSent mapiranja:** repozitorijum clarinsi/parlasent_analysis ne dokumentuje pragove (agent nije našao mapiranje; pristup GitHub repozitorijumu preko `add_repo` je odbijen). Korišćeno je mapiranje iz model card-a (`round(x)//2`).
- **Slepe provere sentimenta (400 rečenica) i tema (150 segmenata) označio je veliki jezički model, ne ljudski anotator,** pre uvida u predviđanja. Mere doslednost sa tom ocenom, ne tvrdu tačnost.
- **Greška u radu paralelnih agenata:** u prvom prolazu serije 2, 3, 4 i 5 su oštećene (agenti su delili pomoćne skripte; ID-jevi i oznake pomešani). Te serije su odbačene i ponovo označene izolovano uz proveru poravnanja (`data/emotion/check_out.py`).
- **Pozitivni sentiment** je precenjen modelom; nije prikazan kao nalaz.
- **Pozicija ParlaCAP:** 84 % reči je u izlaganjima dužim od 512 tokena (model vidi početak); za proveru korišćena i verzija po segmentima.
- Referentni model emocija je treniran na društvenim mrežama (128 tokena); ne slaže se sa oznakama (κ ≈ 0,02) i služi samo kao referenca.
- Hostovi za preuzimanje (parlament.gov.rs, huggingface.co, CDN, PyTorch) dodati su u mrežna podešavanja okruženja uz odobrenje autora analize; nema zamenskih rešenja koja nisu najavljena.
- Pull request nije otvoren: repozitorijum nema osnovnu granu.

## 8. CSV fajlovi sa rezultatima

| fajl | sadržaj |
|---|---|
| `data/processed/sentences_sentiment_topics.csv` | sve rečenice: govornik, blok, vreme, skor i klasa sentimenta (oba modela), tema segmenta |
| `data/processed/segments_emotions.csv` | svi segmenti: primarna emocija, sarkazam, uvreda, direktno obraćanje, tema |
| `data/processed/segments_emotions_with_ref.csv` | isto + referentni model emocija |
| `data/processed/segments_topics.csv`, `topics_summary.csv`, `topics_quotes.csv`, `topics_by_bloc_sentiment.csv`, `topics_vs_parlacap.csv` | teme: dodela, udeli, citati, ton po bloku |
| `data/processed/turns_parlacap.csv`, `segments_parlacap.csv` | ParlaCAP po izlaganju i po segmentu |
| `data/processed/sentiment_shares_bootstrap.csv` | udeli sa 95 % intervalima po danu/bloku/govorniku |
| `data/processed/speakers_blocs.csv` | govornici, blok, dokaz |
| `data/processed/conflict/*.csv` | upadice, matrica, opomene, povrede Poslovnika, replike, scenske napomene |
| `data/validation/*.csv, *.json` | uzorci, ručne oznake i metrike |
| `data/interim/paragraphs.csv`, `corrections_log.csv`, `rollcall_president.json` | pasusi sa trakama i vremenom, ispravke, prozivka (nastaju skriptama 01–03, nisu u repozitorijumu) |
| `data/emotion/out/*.jsonl` | sirove oznake emocija po seriji |

Skripte: `scripts/00`–`11` (redosled izvršavanja po broju). Slajdovi: `deliverables/slajdovi/slajd_01..09.png` (1920×1080).
