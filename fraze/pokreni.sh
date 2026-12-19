#!/usr/bin/env bash
# Pokreće ceo dodatak o ponavljanim frazama (iz bilo kog foldera): ulaz -> brojanje -> slajdovi.
# Preduslov: izvršene glavne skripte do 03_units.py (data/processed/sentences.csv i speakers_blocs.csv).
# Za PNG slajdove potrebni su Node.js i paket playwright (npm i -g playwright); bez njih se prave samo HTML slajdovi.
set -euo pipefail
cd "$(dirname "$0")/.."
python3 -I fraze/skripte/build_input.py
for s in vucic_fraze vucic_motivi ostali; do
  python3 -I fraze/skripte/phrase_count.py fraze/podaci/sentences_fraze.jsonl "fraze/podaci/spec_$s.json" "fraze/podaci/rezultat_$s.json" 2 > /dev/null
done
python3 -I fraze/skripte/slides_phr.py fraze/podaci/rezultat_vucic_fraze.json fraze/podaci/rezultat_vucic_motivi.json fraze/podaci/rezultat_ostali.json fraze/izlaz
if command -v node > /dev/null; then
  NODE_PATH="${NODE_PATH:-$(npm root -g)}" node fraze/skripte/render.js fraze/izlaz fraze/slajdovi
else
  echo "Node.js nije pronađen: PNG slajdovi nisu renderovani (HTML je u fraze/izlaz/)."
fi
