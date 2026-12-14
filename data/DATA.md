
# DATA.md

## Sursele datelor utilizate în proiectul P1

Proiectul utilizează datele furnizate în pachetul disciplinei
Sisteme autoadaptive. Design și aplicații, precum și fișiere
generate pentru simularea coridorului urban în SUMO.

| Fișier | Sursă | Obținut la | Licență | Prelucrări |
|---|---|---|---|---|
| `p1_coridor/coordonate.json` | Pachetul de date al disciplinei, SADA-resurse | 2026-12-14 | Conform pachetului disciplinei | Citirea coordonatelor zonei studiate |
| `p1_coridor/coridor.osm` | OpenStreetMap, prin pachetul disciplinei | 2026-12-14 | ODbL 1.0 | Utilizat pentru contextul geografic |
| `p1_coridor/profil_flux.csv` | Pachetul disciplinei SADA-resurse | Data obținerii de confirmat | Licență nespecificată explicit în pachetul disciplinei | Profilul orar al fluxului de trafic |
| `sumo/coridor_drept.nod.xml` | Generat în cadrul proiectului | 2026-12-14 | Fișier propriu | Definirea nodurilor coridorului |
| `sumo/coridor_drept.edg.xml` | Generat în cadrul proiectului | 2026-12-14 | Fișier propriu | Definirea tronsoanelor și benzilor |
| `sumo/coridor_drept.con.xml` | Generat în cadrul proiectului | 2026-12-14 | Fișier propriu | Definirea conexiunilor |
| `sumo/coridor_drept.net.xml` | Generat cu SUMO netconvert | 2026-12-14 | Fișier propriu | Construirea rețelei SUMO |
| `sumo/det.add.xml` | Generat prin scripts/demo_sumo.py | 2026-12-14 | Fișier propriu | Configurarea celor 20 de detectoare E1 |
| `sumo/flows.rou.xml` | Generat prin scripts/make_flows.py | 2026-12-14 | Derivat din datele disciplinei, cu licență nespecificată explicit | Transformarea profilului de trafic în fluxuri SUMO |
| `sumo/coridor.net.xml` | OpenStreetMap, procesat cu Eclipse SUMO netconvert 1.27.1 | 2026-10-06 (generare) | Date derivate din OSM (ODbL 1.0); licența fișierului de confirmat | Rețea inițială, neutilizată în configurația actuală |

## Caracteristicile datelor

- Coridor rutier de aproximativ 4 km.
- Două benzi de circulație.
- Tronsoane nominale de 400 m.
- Profil de trafic furnizat în pachetul disciplinei.
- Scenarii experimentale cu debite sintetice de 600, 1200,
  1800, 2400 și 3000 vehicule/oră.
- Incidente simulate prin blocarea temporară a unei celule
  pentru 120 de secunde.
- Măsurători SUMO colectate prin detectoare E1, la intervale
  de 60 de secunde.

## Date generate în urma experimentelor

Rezultatele simulărilor sunt generate automat în folderul
`results/` și includ:

- Timpii medii de parcurs.
- Debitul vehiculelor la ieșire.
- Timpul de recuperare după incidente.
- Măsurători de densitate și viteză.
- Diagrame fundamentale CA și SUMO.
- Jurnalele deciziilor controllerului MAPE-K.
- Tabele și grafice statistice.

Aceste rezultate sunt obținute prin simulare și nu reprezintă
măsurători directe ale traficului rutier real.

## Sursă și atribuire

Pachetul disciplinei:
https://github.com/ScortescuRadu/SADA-resurse

Date geografice:
© OpenStreetMap contributors

Licența OpenStreetMap:
https://www.openstreetmap.org/copyright

Simulator:
Simulation of Urban MObility (SUMO)
https://sumo.dlr.de/

Nu sunt utilizate date cu caracter personal.

## Precizări privind licențele

Licența materialelor didactice furnizate în pachetul
SADA-resurse nu este specificată explicit într-un
fișier de licență identificat în pachetul local.

Condițiile de reutilizare trebuie confirmate cu
titularul drepturilor.

Datele geografice OpenStreetMap sunt atribuite
contributorilor OpenStreetMap și sunt disponibile
sub licența ODbL 1.0.
