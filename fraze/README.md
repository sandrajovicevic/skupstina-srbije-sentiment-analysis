# Ponavljane fraze i motivi na konstitutivnoj sednici (17–19. novembar 2026)

Dodatak glavnoj analizi: koje su fraze i motive govornici najčešće ponavljali, po danima i po govornicima. Koristi **iste podatke kao glavna analiza** (rečenice iz [`../data/processed/sentences.csv`](../data/processed/sentences.csv) i blokove iz [`../data/processed/speakers_blocs.csv`](../data/processed/speakers_blocs.csv)), pa se brojke direktno mogu upoređivati sa ostatkom repozitorijuma.

## Slajdovi

| Slajd | Sadržaj |
|---|---|
| [1](slajdovi/slajd_1_vucic_fraze.png) | A. Vučić: 22 fraze ponovljene 10 i više puta, po danima, uz broj ponavljanja kod svih ostalih govornika |
| [2](slajdovi/slajd_2_vucic_motivi.png) | A. Vučić: 19 ponavljanih motiva (laž, smeh u sali, jahanje, kašalj...), svi oblici reči |
| [3](slajdovi/slajd_3_AV_ostali.png) | Ostali poslanici bloka AV – Srbija pobeđuje (fraze sa najmanje 4 ponavljanja) |
| [4](slajdovi/slajd_4_SL_manjine_predsedavajuci.png) | Studentska lista, manjinske liste i predsedavajući (najmanje 4 ponavljanja) |

## Glavni nalazi

- Vučić je 22 fraze ponovio 10 i više puta; 12 od njih nije izgovorio nijedan drugi govornik. Najčešće: „da vam kažem“ (42), „… i sve drugo“ (34), „siguran sam“ (32).
- Najčešći motiv je laž (106 pominjanja u svim oblicima), zatim smeh u sali (86) i pominjanje imena Lidije Vukićević (54).
- Kod ostalih poslanika bloka AV – Srbija pobeđuje nijedna fraza ne prelazi 12 ponavljanja.
- Najviše ponavljaju predsedavajući: Čupić „molim vas“ (49), Radenović „idemo dalje“ (43). To su formule za vođenje sednice, ne političke floskule.

## Kako je brojano

1. **Ulaz:** rečenice glavne analize (8.494), sa govornikom i danom; upadica „(Ime Prezime: …)“ pripisuje se njenom autoru. Pravi ga [`skripte/build_input.py`](skripte/build_input.py) i ne čuva se u repozitorijumu.
2. **Blok govornika** dolazi iz glavne analize (glasanje prozivkom i samoidentifikacija, dokaz za svakog govornika u `speakers_blocs.csv`); [`skripte/blocs.py`](skripte/blocs.py) ga samo čita. Generalni sekretar (čita prozivku) je izostavljen.
3. **Kandidati** su izvučeni automatskim traženjem najdužih ponavljanih nizova reči po govorniku ([`skripte/phrases_mine.py`](skripte/phrases_mine.py)), a zatim **ručno izabrani i grupisani u regularne izraze** sa oblicima i varijantama ([`podaci/spec_*.json`](podaci/)). Ovo su ručno napravljeni fajlovi, nisu izlaz skripte.
4. **Brojanje:** svako pojavljivanje izraza u rečenicama tog govornika ([`skripte/phrase_count.py`](skripte/phrase_count.py)). Rezultat uz brojke sadrži primere iz teksta (`samples`) i broj kod ostalih govornika (`others`): [`podaci/rezultat_*.json`](podaci/).
5. **Slajdovi:** HTML ([`skripte/slides_phr.py`](skripte/slides_phr.py)) renderovan u PNG 1920×1080 headless Chromium-om ([`skripte/render.js`](skripte/render.js)).

Ceo postupak jednom komandom (iz korena repozitorijuma, posle glavnih skripti do `03_units.py`):

```bash
bash fraze/pokreni.sh
```

Za PNG slajdove su potrebni Node.js i paket `playwright` (`npm i -g playwright`); bez njih se prave samo HTML slajdovi u `fraze/izlaz/`.

## Ograničenja

- **Spisak nije kompletan.** Izabrane su fraze koje prelaze prag (Vučić: fraze 10+, motivi 8+; ostali: 4+). Šta se računa kao „fraza“ je odluka pri izboru, ne mera. Nazivi motiva (npr. „stručnjak“ kao ironija) su tumačenje.
- **Brojke nisu svedene na dužinu govora.** Vučić izgovara oko polovine svih reči (vidi glavni README), pa deo razlike prema ostalima dolazi samo od toga. Kolona „drugi govornici“ je zato informativnija od samog zbira.
- Izbor izraza i regularni izrazi nastali su uz pomoć AI asistenta (Claude) i nisu ljudski provereni red po redu; za proveru služe primeri u `samples`.
- Boje na ovim slajdovima (plava, narandžasta, zelena) označavaju **dane**, a ne sentiment kao u glavnom delu (crveno–sivo–plavo).
- Stenogrami su privremeni (neredigovani i neautorizovani).

## Istorija

Prva verzija ovog dodatka imala je sopstvenu segmentaciju teksta (8.995 redova) i sopstvenu listu blokova. Prebačena je na podatke glavne analize; od 89 stavki razlikovale su se 3 (po jedno pojavljivanje kod „molim vas“ i „nacionalne manjine“, i broj kod drugih govornika za ime Lidije Vukićević, 69 → 51, jer je ranija verzija prozivku glasanja pripisala govorniku). Brojke u ovom README-u odnose se na prebačenu verziju.
