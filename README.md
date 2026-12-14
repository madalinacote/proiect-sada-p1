
# P1 – Trafic urban cu automate celulare care își schimbă regulile

Proiect de semestru pentru disciplina Sisteme autoadaptive.
Design și aplicații.

## Obiectivul proiectului

Implementarea unui simulator de trafic urban bazat pe automate
celulare, care își adaptează regulile de funcționare în funcție
de densitatea traficului, prin intermediul unui controller MAPE-K.

Simulatorul este comparat cu SUMO, utilizat ca referință.

## Funcționalități implementate

- Modelul Nagel–Schreckenberg (NaSch).
- Modelul Velocity-Dependent Randomization (VDR).
- Modelul Slow-to-start (STS).
- Coridor urban de aproximativ 4 km, cu două benzi.
- Schimbarea benzilor și generarea vehiculelor.
- Simularea incidentelor rutiere.
- Controller adaptiv MAPE-K.
- Monitorizarea densității și vitezei la intervale de 60 s.
- Histerezis pentru schimbarea regimurilor de trafic.
- Jurnalizarea deciziilor controllerului.
- Simularea de referință SUMO.
- Diagrama fundamentală CA–SUMO.
- Experimente repetate și analiză statistică.

## Structura proiectului

| Folder | Conținut |
|---|---|
| `src/sada/p1/` | Simulator, controller și experimente |
| `scripts/` | Simulări, generarea graficelor și verificări |
| `config/` | Parametrii și scenariile experimentale |
| `data/` | Datele de intrare și rețeaua SUMO |
| `tests/` | Teste automate |
| `results/` | Rezultate generate automat |
| `raport/` | Documentația proiectului |
| `prezentare/` | Materialele pentru prezentare |
| `milestones/` | Cerințele etapelor de predare |

## Instalarea mediului

Pe Windows, din PowerShell:

```powershell
powershell -ExecutionPolicy Bypass -File setup\setup.ps1
.\.venv\Scripts\Activate.ps1
```

Verificarea mediului:

```powershell
python scripts/check_env.py
```

## Testarea implementării

```powershell
python -m pytest -q -rs
```

## Scenarii experimentale

| Scenariu | Debit [veh/h] | Perturbare |
|---|---:|---|
| Cerere scăzută | 600 | Nu |
| Cerere medie | 1200 | Nu |
| Cerere ridicată | 1800 | Nu |
| Suprasarcină | 3000 | Nu |
| Incident | 1200 | Incident de 120 s |
| Incident în trafic intens | 2400 | Incident de 120 s |

Variantele evaluate sunt NaSch fix, VDR fix, STS fix și adaptiv.

Pentru fiecare configurație sunt utilizate 20 de seed-uri
diferite, pornind de la seed-ul 1000.

În total sunt efectuate 480 de rulări.

## Rularea experimentelor principale

```powershell
python scripts/run_all.py
python scripts/make_figures.py
python scripts/report_numbers.py
```

Comanda unică pentru reproducerea rezultatelor principale,
în PowerShell 7 sau Git Bash:

```bash
python scripts/run_all.py && python scripts/make_figures.py && python scripts/report_numbers.py
```

Test rapid, cu două seed-uri pentru fiecare configurație:

```powershell
python scripts/run_all.py --set experiment.n_runs=2 --out results/test
```

## Diagrama fundamentală

```powershell
python scripts/fundamental_diagram.py
```

## Referința SUMO

```powershell
python scripts/demo_sumo.py
```

## Comparația CA–SUMO

```powershell
python scripts/compare_ca_sumo.py
```

## Demonstrarea adaptării după perturbare

```powershell
python scripts/demo_prototip.py --scenario incident_trafic_intens --duration 3600 --seed 1000
```

## Indicatori de performanță

- Timpul mediu de parcurs [s].
- Debitul vehiculelor la ieșire [veh/h].
- Timpul de recuperare după incident [s].

Rezultatele sunt raportate prin medie, abatere standard,
diferențe procentuale, testul Mann–Whitney și mărimea
efectului A12.

## Verificarea etapei M4

```powershell
python scripts/milestone_check.py M4
```

Stadiul validat la 14.12.2026:

- 19/19 teste automate trecute.
- 480 de rulări experimentale efectuate.
- 6/6 verificări automate M4 trecute.

## Limitări

Rezultatele provin din simulări și nu reprezintă măsurători
directe ale traficului real.

Comparația dintre CA și SUMO este aproximativă, deoarece
modelele de deplasare și metodele de măsurare diferă.

Adaptarea regulilor nu garantează îmbunătățirea tuturor
indicatorilor de performanță.

## Sursele datelor

Sursele și informațiile privind licențele sunt documentate
în `data/DATA.md`.

Kitul de pornire al disciplinei:
https://github.com/ScortescuRadu/SADA-resurse

Simulatorul SUMO:
https://sumo.dlr.de/
