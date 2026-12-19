"""Blok govornika: jedini izvor istine je data/processed/speakers_blocs.csv (glavna analiza).

Blok je određen glasanjem prozivkom za predsednika Skupštine 19. 11. i samoidentifikacijom u govorima;
dokaz za svakog govornika je u koloni `evidence` tog fajla.
"""
import csv, os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
AVSP = 'AV – Srbija pobeđuje'
SL = 'Studentska lista'
MIN = 'Manjinske liste'
CHAIR = 'Predsedavajući'
UNK = 'Nepoznato'
# predsedavajući se u ovoj analizi vode pod imenom + ulogom (isti govornik, različita uloga)
CHAIR_NAMES = {'Stojan Radenović': 'Stojan Radenović (predsedavajući)',
               'Aleksandar Čupić': 'Aleksandar Čupić (predsednik NS)',
               'Nada Macura': 'Nada Macura (predsedavajuća)'}
EXCLUDE = {'Srđan Smiljanić'}  # generalni sekretar: čita prozivku glasanja, nije poslanik

BLOC = {}
with open(f'{ROOT}/data/processed/speakers_blocs.csv', encoding='utf-8') as f:
    for row in csv.DictReader(f):
        BLOC[CHAIR_NAMES.get(row['speaker'], row['speaker'])] = row['bloc']


def bloc(name):
    return BLOC.get(name, UNK)
