# Uputstvo za označavanje emocija (korak 7)

Označavaš segmente stenograma Narodne skupštine Srbije (17–19. 11. 2026). Svaki segment ima najviše 5 uzastopnih rečenica jednog govornika.
Radiš ISKLJUČIVO ručnim čitanjem svakog segmenta (bez skripti koje pogađaju oznake po ključnim rečima, bez rečnika, bez modela).

## Šta se ocenjuje
Emocija koju IZRAŽAVA GOVORNIK u segmentu (ne emocija koju bi tekst izazvao). Jedna PRIMARNA oznaka (preovlađujuća), plus tri da/ne oznake.

Primarna oznaka (tačno jedna od ovih ASCII šifara):
- `anger`      – ljutnja / bes: izražen gnev ili ogorčenje prema postupku ili osobi, povišen ton, uzvici, zahtevi da se nešto prekine. Primer: „Što pretite jahanjem? Šta vam je smešno? … Sram vas bilo!“
- `contempt`   – prezir / podsmeh: omalovažavanje i ruganje, ironija, etikete kojima se protivnik ponižava (ne samo kritikuje). Primer: „Mislim, da li je naučnik ili novinar, pa shvatim da je novinar koji bi valjda trebalo da se bavi naukom.“
- `fear`       – strah / zabrinutost: izražena briga ili strepnja zbog posledica po državu, demokratiju, bezbednost, ljude. Primer: „Brine me ovo što hoćete da ukinete demokratiju u Srbiji…“
- `sadness`    – tuga / žaljenje: izražena tuga, saučešće ili žaljenje zbog gubitka ili propuštenog. Primer: „Juče je poginuo, obavljajući svoj zadatak, jedan častan čovek, vojnik. Niste mu odali počast.“
- `pride`      – ponos / samohvala: isticanje sopstvenih ili grupnih zasluga, rezultata i vrednosti s izraženim ponosom. Primer: „naša poslanička grupa ući će u istoriju po tome što smo doneli prvi Zakon o Hilandaru… ponosan sam na to“
- `hope`       – nada / optimizam: izraženo očekivanje boljeg ishoda, poziv na dobru budućnost. Primer: „Možda nismo napravili neki nebeski skok, ali mislim da krećemo u jednom dobrom smeru.“
- `gratitude`  – zahvalnost / poštovanje: zahvalnost, čestitka ili izraženo poštovanje prema osobi ili instituciji, iznad puke formule. Primer: „Dozvolite mi da u vaše i u svoje ime čestitam Mirjani Radaković na imenovanju…“
- `none`       – bez izražene emocije: informativan, proceduralan ili argumentativan iskaz bez jasnog emotivnog naboja. Formulaično „Hvala.“, davanje reči, najava glasanja, čitanje člana Poslovnika spadaju ovde.

Dodatne oznake (true/false, nezavisne od primarne):
- `sarcasm` – doslovno značenje je suprotno nameri govornika (lažna pohvala, ironično slaganje). Ocenjuje se po nameri.
- `insult` – uvreda ili lični napad: napad na ličnost, karakter, poreklo, izgled ili vaspitanje osobe/grupe (ne na njen stav ili postupak).
- `direct_address` – govornik se u 2. licu obraća konkretnom političkom protivniku ili protivničkoj grupi (ne predsedavajućem u njegovoj ulozi).

Pravila:
1. Proceduralni govor predsedavajućeg (davanje reči, opomene bez emocije, najave) je `none`.
2. Ako je cilj ruganje, primarna oznaka je `contempt`, a `sarcasm` se dodaje posebno.
3. Ne uzimaj ime govornika kao dokaz emocije; presuđuje tekst. Ne pretpostavljaj da neka grupa uvek izražava istu emociju.
4. Ne oznaka emocije za puku činjeničnu argumentaciju: ako je pretežno informativno, `none`. Ali ako je ton jasno ogorčen/podrugljiv, označi.
5. Ako je segment kratak ili nejasan, `none`.

## Izlaz
Ime izlazne datoteke ti je zadato. To je JSONL: jedan JSON objekat po redu, tačno ovog oblika:
{"id":"g00123","emotion":"anger","sarcasm":false,"insult":false,"direct_address":true}
Obavezno isti `id` kao u ulazu; nijedan segment se ne sme preskočiti. Pisanje radi u delovima (npr. po 30–40 segmenata: pročitaj deo, označi, dodaj u datoteku komandom `cat >> izlaz.jsonl <<'EOF'`).
Na kraju proveri brojem redova da je broj oznaka jednak broju segmenata u ulazu i da su sve šifre emocija iz gornje liste.

## Dodatna pravila rada (obavezno, posle greške u prvom pokušaju)
- Paralelno radi još agenata. NE koristi /tmp, NE deli skripte. Sve pomoćne datoteke piši ISKLJUČIVO u svoj direktorijum `work_<k>/` (k = broj tvoje serije) i piši SAMO u svoju izlaznu datoteku.
- Oznake upisuj tako da je uz svaku eksplicitno naveden `id` segmenta (npr. `g00123 contempt s d`), nikako po rednom broju u nizu. Skripta koja ih upisuje u JSONL sme samo da prevodi tvoje ručne unose u JSON.
- Pre nego što završiš: pokreni `python3 /home/user/skupstina-srbije-sentiment-analysis/data/emotion/check_out.py <k>` (isto k) i ispravi sve što prijavi.
