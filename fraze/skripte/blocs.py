"""Speaker -> bloc mapping (from the Speaker-election roll call on 19.11. plus explicit self-identification in the text)."""
AVSP = 'Aleksandar Vučić – Srbija pobeđuje'
SL = 'Studentska lista'
MIN = 'Manjinske liste'
CHAIR = 'Predsedavanje'
UNK = 'Nepoznato'

BLOC = {}
for n in ['Aleksandar Vučić', 'Milenko Jovanov', 'Ana Brnabić', 'Nebojša Bakarec', 'Aleksandar Mirković', 'Marijan Rističević',
          'Marina Raguš', 'Miroslav Petrašinović', 'Nataša Jovanović', 'Miloš Vučević', 'Vladimir Đukanović', 'Nataša Tasić Knežević',
          'Uglješa Mrdić', 'Biljana Pantić Pilja', 'Vladimir Balać', 'Nikola Vukelić', 'Aleksandar Šešelj', 'Vjerica Radeta',
          'Samir Tandir', 'Miloš Stojković', 'Milan Radin', 'Uroš Radulović', 'Risto Kostov', 'Milovan Drecun', 'Stefan Krkobabić',
          'Nina Kuburović']:
    BLOC[n] = AVSP
for n in ['Jovo Bakić', 'Aleksandra Štimac', 'Jugoslav Gašić', 'Željko Hubač', 'Sanja Fric', 'Sanja Belić', 'Vera Radović',
          'Dražen Drašković', 'Milica Vasiljević Blagojević', 'Slobodan Bubnjević', 'Dejan Šoškić', 'Ilija Srdanović',
          'Miroslav Andrić', 'Mirjana Nikolić', 'Tatjana Grujić', 'Aleksandar Nešković', 'Adem Mavrić', 'Petar Mitov', 'Feđa Dimović']:
    BLOC[n] = SL
for n in ['Balint Pastor', 'Šaip Kamberi', 'Usame Zukorlić']:
    BLOC[n] = MIN
for n in ['Stojan Radenović (predsedavajući)', 'Aleksandar Čupić (predsednik NS)', 'Nada Macura (predsedavajuća)']:
    BLOC[n] = CHAIR
EXCLUDE = {'Srđan Smiljanić'}  # generalni sekretar: čita prozivku glasanja, nije poslanik

def bloc(name):
    return BLOC.get(name, UNK)
