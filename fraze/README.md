# Ponavljane fraze i motivi na konstitutivnoj sednici (17–19. novembar 2026)

Dodatak glavnoj analizi: koje su fraze i motive govornici najčešće ponavljali, po danima i po govornicima. Isti stenogrami kao u ostatku repozitorijuma ([`../data/raw/`](../data/raw/)).

## Slajdovi

| Slajd | Sadržaj |
|---|---|
| [1](slajdovi/slajd_1_vucic_fraze.png) | A. Vučić: 22 fraze ponovljene 10 i više puta, po danima, uz broj ponavljanja kod svih ostalih govornika |
| [2](slajdovi/slajd_2_vucic_motivi.png) | A. Vučić: 19 ponavljanih motiva (laž, smeh u sali, jahanje, kašalj...), svi oblici reči |
| [3](slajdovi/slajd_3_opozicija.png) | Ostali poslanici bloka AV – Srbija pobeđuje (fraze sa najmanje 4 ponavljanja) |
| [4](slajdovi/slajd_4_SL_manjine_predsedavajuci.png) | Studentska lista, manjinske liste i predsedavajući (najmanje 4 ponavljanja) |

## Glavni nalazi

- Vučić je 22 fraze ponovio 10 i više puta; 12 od njih nije izgovorio nijedan drugi govornik. Najčešće: „da vam kažem“ (42), „… i sve drugo“ (34), „siguran sam“ (32).
- Najčešći motiv je laž (106 pominjanja u svim oblicima), zatim smeh u sali (86) i pominjanje imena Lidije Vukićević (54).
- Kod ostalih opozicionih poslanika nijedna fraza ne prelazi 12 ponavljanja.
- Najviše ponavljaju predsedavajući: Čupić „molim vas“ (48), Radenović „idemo dalje“ (43). To su formule za vođenje sednice, ne političke floskule.

## Kako je brojano

1. Tekst iz DOCX stenograma je podeljen na izlaganja i upadice ([`skripte/segment.py`](skripte/segment.py)). Upadica „(Ime Prezime: …)“ pripisuje se njenom autoru. Rezultat je [`podaci/sentences_fraze.jsonl`](podaci/sentences_fraze.jsonl) (8.995 redova: 8.860 izlaganja i 135 upadica).
2. Blok govornika je određen kao u glavnoj analizi, glasanjem prozivkom i samoidentifikacijom ([`skripte/blocs.py`](skripte/blocs.py)).
3. Kandidati su izvučeni automatskim traženjem najdužih ponavljanih nizova reči po govorniku ([`skripte/phrases_mine.py`](skripte/phrases_mine.py)), a zatim **ručno izabrani i grupisani u regularne izraze** sa oblicima i varijantama ([`podaci/spec_*.json`](podaci/)).
4. Svako pojavljivanje izraza u rečenicama tog govornika se broji ([`skripte/phrase_count.py`](skripte/phrase_count.py)). Rezultat uz brojke sadrži i primere iz teksta (polje `samples`) i broj kod ostalih govornika (`others`): [`podaci/rezultat_*.json`](podaci/).
5. Slajdovi se prave iz rezultata ([`skripte/slides_phr.py`](skripte/slides_phr.py), HTML) i renderuju u PNG headless Chrome-om u 1920×1080.

Provera: ponovnim pokretanjem koraka 4 iz priloženih specifikacija dobijaju se identični brojevi.

```bash
python3 -I skripte/phrase_count.py podaci/sentences_fraze.jsonl podaci/spec_vucic_fraze.json rezultat.json 2
python3 -I skripte/slides_phr.py podaci/rezultat_vucic_fraze.json podaci/rezultat_vucic_motivi.json podaci/rezultat_ostali.json izlaz/
```

## Ograničenja

- **Spisak nije kompletan.** Izabrane su fraze koje prelaze prag (Vučić: fraze 10+, motivi 8+; ostali: 4+). Šta se računa kao „fraza“ je odluka pri izboru, ne mera. Nazivi motiva (npr. „stručnjak“ kao ironija) su tumačenje.
- **Brojke nisu svedene na dužinu govora.** Vučić izgovara oko polovine svih reči (vidi glavni README), pa deo razlike prema ostalima dolazi samo od toga. Kolona „drugi govornici“ je zato informativnija od samog zbira.
- **Odvojena segmentacija.** Ova analiza ima sopstvenu podelu teksta (8.995 redova), koja nije identična sa [`../data/processed/sentences.csv`](../data/processed/sentences.csv) (8.494 rečenice). Brojke iz dva dela ne treba direktno upoređivati.
- Izbor izraza i regularni izrazi nastali su uz pomoć AI asistenta (Claude) i nisu ljudski provereni red po redu; za proveru služe primeri u `samples`.
- Stenogrami su privremeni (neredigovani i neautorizovani).
