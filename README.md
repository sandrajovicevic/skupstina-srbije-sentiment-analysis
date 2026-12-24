# Ton i sukob na konstitutivnoj sednici Narodne skupštine Srbije

Analiza celog teksta stenograma **Prve (konstitutivne) sednice Narodne skupštine Republike Srbije u 15. sazivu**, održane **17, 18. i 19. novembra 2026**: sentiment, teme, emocije i pokazatelji sukoba. Obuhvaćeni su svi govornici i sva tri dana.

![Sažetak](deliverables/slajdovi/slajd_01.png)

## English summary

**Tone and conflict at the constitutive session of the Serbian National Assembly (17–19 November 2026).** This project analyses the full provisional transcripts of the first (constitutive) session of the 15th National Assembly: 8,494 sentences from 53 named speakers over three days. It combines sentiment analysis, topic discovery, emotion labelling and conflict indicators (interjections, admonitions, points of order) that are counted directly from the text.

Key findings, with caveats:
- 54 % of sentences are negative in tone: 63 % for the AV – Srbija pobeđuje bloc, 40 % for Studentska lista and 24 % for the presiding officers. Differences between the three days are within model error.
- One speaker (A. Vučić) delivers 51 % of all words, so figures for his bloc largely describe him.
- All 22 sanctions by the presiding officer (8 admonitions, 14 warnings) were issued on day 3, after the Speaker was elected. There were 107 interjections and 37 points of order.
- Emotions (exploratory): anger or contempt in 76 % of AV segments and 36 % of Studentska lista segments.

Reliability, on 400 sentences labelled blind: negative sentiment is fairly reliable. 77 % of the sentences the model called negative were labelled negative, and it found 82 % of the negative ones. Positive sentiment is not reliable: only 25 % of the sentences it called positive were. Overall accuracy is 64 % (macro-F1 0.58). Topics are approximate (agreement 49 %, κ = 0.42). Emotions were checked against 100 segments labelled by a human (κ = 0.59, moderate); the style flags (sarcasm, insult, direct address) are unreliable. The sentiment and topic checks were labelled by a large language model, not by a human annotator. Sentiment measures the tone of sentences, not their accuracy or who is right.

How it was made: the idea, the design of the task, the rules and the human validation are mine; the code, model runs, blind checks and charts were produced together with the AI assistant Claude (Anthropic) in Claude Code (see "Moja uloga" below). Everything is reproducible from `scripts/` and `fraze/`. The quality-control report (in Serbian) is [`deliverables/izvestaj_kontrola_kvaliteta.md`](deliverables/izvestaj_kontrola_kvaliteta.md). All rights reserved (see [`LICENSE`](LICENSE)); the transcripts are public documents of the National Assembly.

## Šta je u ovom repozitorijumu

- **9 slajdova** (PNG, 1920×1080, srpska latinica): [`deliverables/slajdovi/`](deliverables/slajdovi/)
- **Izveštaj o kontroli kvaliteta** (hešovi dokumenata, revizije modela, validacije, ispravke imena, mapiranje govornika u blokove, šta nije urađeno): [`deliverables/izvestaj_kontrola_kvaliteta.md`](deliverables/izvestaj_kontrola_kvaliteta.md)
- **Svi rezultati u CSV formatu**, da svako može sam da proveri: [`data/processed/`](data/processed/) i [`data/validation/`](data/validation/)
- **Skripte** koje prave sve od preuzimanja do slajdova: [`scripts/`](scripts/)
- **Dodatak: ponavljane fraze i motivi** (zasebna analiza, 4 slajda): [`fraze/`](fraze/)
- **Dodatak: ponavljane fraze i motivi** (4 slajda, skripte i podaci): [`fraze/`](fraze/)

## Glavni nalazi (sa ogradama)

| Nalaz | Pouzdanost |
|---|---|
| 54 % od 8.494 rečenice je negativnog tona. AV – Srbija pobeđuje: **63 %**, Studentska lista: **40 %**, predsedavajući: 24 %. Razlika među danima nije prikazana kao nalaz (unutar greške modela). | Negativan ton je prilično pouzdan: od rečenica koje je model označio kao negativne, 77 % je negativno i u proveri, a pronašao je 82 % negativnih (400 rečenica; ukupna tačnost 64 %, macro-F1 0,58). **Pozitivan ton nije pouzdan**: model ga precenjuje. |
| Jedan govornik (A. Vučić) izgovara **51 % svih reči**, pa brojke za blok AV velikim delom opisuju njega. | Direktno iz teksta. |
| Najveća tema je „demokratija i uloga parlamenta“ (20 % reči); najnegativnije su napadi na SNS, kriminal i pravosuđe i mediji. | Umereno: slaganje sa slepom podelom 49 %, κ = 0,42. Teme su okvirne. |
| Svih **22 sankcije** predsedavajućeg (8 opomena, 14 upozorenja) izrečeno je 3. dana, posle izbora predsednika Skupštine; 107 upadica, 37 prijava povrede Poslovnika. | Ručno provereno. |
| Emocije (istraživački deo): ljutnja ili prezir u 76 % segmenata AV i 36 % Studentske liste. | κ čovek–model = 0,59 (umereno); oznake stila (sarkazam, uvreda, direktno obraćanje) nisu pouzdane. Studentska lista je u proveri zastupljena sa samo 10 segmenata. |

Sentiment meri **ton rečenica**, a ne tačnost tvrdnji niti ko je u pravu.

## Moja uloga

Analiza je nastala u saradnji sa AI asistentom Claude (Anthropic) u okruženju Claude Code. Podela rada:

**Autor analize (moj deo)**
- Idejno rešenje i definisanje zadatka: izvori podataka, četiri analize (sentiment, teme, emocije, pokazatelji sukoba), pravila rada (ne izmišljati podatke, svaki broj mora da proizlazi iz podataka, za svaku analizu navesti pouzdanost i način provere, zaustaviti se i pitati pre zamenskog rešenja) i format rezultata.
- Odobravanje ključnih odluka: mrežni pristup potreban za preuzimanje podataka i modela, obim i način označavanja emocija, izbor referentnog modela.
- **Ljudska provera:** ručno označeno 100 segmenata za emocije; iz toga potiče κ čovek–model = 0,59.
- Domensko znanje: potvrda partijske pripadnosti poslanika čiji blok nije mogao da se utvrdi iz glasanja (Tandir, Tasić Knežević, Kamberi).

**Claude (AI asistent)**
- Pisanje koda, preuzimanje i obrada stenograma, pokretanje modela.
- Slepe provere sentimenta (400 rečenica) i tema (150 segmenata) i prvi prolaz označavanja emocija.
- Grafikoni, izveštaj o kontroli kvaliteta i ovaj README.
- Dodatak [`fraze/`](fraze/) nastao je u posebnoj sesiji istim načinom rada: izbor izraza i regularni izrazi nastali su uz pomoć AI asistenta i nisu ljudski provereni red po redu (vidi `fraze/README.md`).

Zbog toga su ocene tačnosti navedene odvojeno po analizi: samo za emocije postoji provera koju je uradio čovek.

## Metod u kratkim crtama

1. **Tekst:** tri DOCX stenograma sa parlament.gov.rs, izvučeni na dva nezavisna načina (XML i pandoc) uz proveru broja pasusa i reči.
2. **Govornici i blokovi:** govor počinje oznakom „IME PREZIME:“; blokovi (AV – Srbija pobeđuje, Studentska lista, manjinske liste, predsedavajući) određeni su javnim glasanjem prozivkom za predsednika Skupštine 19. 11. i samoidentifikacijom u govorima. Dokaz za svakog govornika: [`data/processed/speakers_blocs.csv`](data/processed/speakers_blocs.csv).
3. **Jedinice:** rečenice (sentiment) i segmenti od najviše 5 uzastopnih rečenica istog govornika (teme, emocije).
4. **Sentiment:** [`classla/xlm-r-parlasent`](https://huggingface.co/classla/xlm-r-parlasent), 3 klase po pragovima iz model card-a; upoređen sa `classla/bcms-bertic-parlasent-bcs-ter`.
5. **Teme:** vektori `BAAI/bge-m3`, k-means (k = 12, izabran po stabilnosti), zasebno `classla/ParlaCAP-Topic-Classifier` (CAP kategorije).
6. **Emocije:** označavanje svakog segmenta velikim jezičkim modelom (8 emocija + 3 da/ne oznake), provera na 100 segmenata koje je ljudski označio autor analize; referentni model `te-sla/serbian-emotion-teslaxlm` (ne slaže se, κ ≈ 0,02).
7. **Pokazatelji sukoba:** upadice, opomene, povrede Poslovnika, replike i scenske napomene brojani su direktno iz teksta, bez modela, uz ručnu proveru obrazaca.

Revizije (commit hash) svih modela su u [`data/models_revisions.json`](data/models_revisions.json) i u izveštaju; putanje do lokalnog keša se određuju pri pokretanju (`scripts/model_utils.py`).

## Dodatak: ponavljane fraze i motivi

Zasebna analiza u [`fraze/`](fraze/): koje su fraze i motive govornici najčešće ponavljali. Najčešće Vučićeve fraze su „da vam kažem“ (42), „… i sve drugo“ (34) i „siguran sam“ (32); najčešći motiv je laž (106 pominjanja). Najviše ponavljaju predsedavajući, ali su to formule za vođenje sednice („molim vas“, „idemo dalje“). Koristi iste podatke i iste blokove kao glavni deo; brojke nisu svedene na dužinu govora (Vučić izgovara oko polovine svih reči). Detalji, metod i ograničenja: [`fraze/README.md`](fraze/README.md).

![Vučićeve ponavljane fraze](fraze/slajdovi/slajd_1_vucic_fraze.png)

## Ograničenja

- Stenogrami su **privremeni** (neredigovani i neautorizovani).
- Slepe provere za sentiment (400 rečenica) i teme (150 segmenata) označio je **veliki jezički model**, ne ljudski anotator; one mere doslednost, ne tvrdu tačnost. Emocije su proverene ljudski (100 segmenata).
- Za pozitivan sentiment, teme i oznake stila rezultati su orijentacioni; vidi slajd 9.
- Blok „Manjinske liste“ je mali (207 rečenica), pa se za njega ne mogu izvoditi čvrsti zaključci.
- Analiza je rađena uz pomoć veštačke inteligencije (Claude, Anthropic), uključujući pisanje koda i deo označavanja podataka. Zato su sve ocene tačnosti prijavljene odvojeno, po analizi.

## Kako ponoviti analizu

Potrebno: Python 3.13, `pandoc`, mrežni pristup do `parlament.gov.rs` i `huggingface.co`, oko 5 GB prostora za modele. Verzije biblioteka su u [`requirements.txt`](requirements.txt).

```bash
pip install torch --index-url https://download.pytorch.org/whl/cpu   # CPU verzija
pip install -r requirements.txt
```

Skripte se pokreću redom po broju (iz korena repozitorijuma):

```bash
python3 scripts/00_download_models.py        # modeli, fiksirane revizije
python3 scripts/01_extract.py                # tekst iz DOCX (dva načina)
python3 scripts/02_parse.py                  # govornici, trake, vreme, ispravke
python3 scripts/02b_rollcall.py              # glasanje prozivkom (za blokove)
python3 scripts/03_units.py                  # blokovi, rečenice, segmenti
python3 scripts/04_sample_sentiment.py       # uzorak od 400 rečenica (ručne oznake su već u data/validation)
python3 scripts/05_sentiment.py              # sentiment za sve rečenice
python3 scripts/05b_sentiment_validation.py  # poređenje sa ručnim oznakama
python3 scripts/06_topics_embed.py           # vektori i izbor broja tema
python3 scripts/06b_topics_inspect.py 12     # klasteri k = 12, ključne reči
python3 scripts/06d_topics_final.py          # konačne teme (imena su dodeljena ručno u skripti)
python3 scripts/06e_topic_outputs.py         # udeli, ton, govornici po temi
python3 scripts/06f_quotes.py                # citati po temi
python3 scripts/07_parlacap.py               # CAP teme po izlaganju
python3 scripts/07b_parlacap_segments.py     # CAP teme po segmentu (provera)
python3 scripts/08_conflict.py               # pokazatelji sukoba
python3 scripts/10_emotion_ref_model.py      # referentni model emocija
python3 scripts/11_emotion_merge.py          # spajanje oznaka emocija, κ
python3 scripts/09_slides.py                 # slajdovi
bash fraze/pokreni.sh                        # dodatak: ponavljane fraze (za PNG je potreban Node.js + playwright)
```

Međufajlovi (`data/interim/` i dva velika CSV-a u `data/processed/`) nisu u repozitorijumu; skripte ih same prave.

Stenogrami su u [`data/raw/`](data/raw/) (SHA-256 u izveštaju). Ručne i slepe oznake su sačuvane kao CSV u [`data/validation/`](data/validation/). Oznake emocija velikog jezičkog modela su u [`data/emotion/out/`](data/emotion/out/); taj korak nije skripta, već ručno čitanje segmenata po serijama, pa se ne može deterministički ponoviti.

## Šta je ručno, a šta generisano

Većina fajlova nastaje skriptama. Sledeći su **ručno napravljeni ili ručno provereni** i nisu izlaz skripti:

| Fajl | Sadržaj |
|---|---|
| `data/validation/sentiment_sample_400_manual.csv` | slepe oznake 400 rečenica (označio veliki jezički model, pre uvida u predviđanja) |
| `data/validation/topics_sample_150_manual_vs_model.csv` | slepe oznake tema za 150 segmenata (isto) |
| `data/validation/emotion_human_labels_raw.csv`, `emotion_human_vs_model.csv` | ljudske oznake 100 segmenata |
| `data/processed/conflict/sanctions_manual.csv`, `replies_manual.csv`, `rules_breach_claims_final.csv`, `rules_breach_candidates_checked.csv` | opomene, replike i prijave povrede Poslovnika, ručno potvrđeno iz teksta |
| `fraze/podaci/spec_*.json` | ručno izabrani i grupisani izrazi (regularni izrazi) za brojanje fraza i motiva |
| `data/emotion/out/*.jsonl` | oznake emocija po serijama (čitanje segmenata, ne skripta) |

## Licenca

Sva prava zadržana, vidi [`LICENSE`](LICENSE).

## Izvori

Stenografske beleške: [Narodna skupština Republike Srbije, Prva sednica u Petnaestom sazivu](https://www.parlament.gov.rs/Prva_sednica_Narodne_skup%C5%A1tine_Republike_Srbije_u_Petnaestom_sazivu.54099.941.html) (odeljak „Povezana dokumenta“).
