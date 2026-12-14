
# Autoevaluarea variantei de lucru – Milestone 4

Proiect P1 – Selecția adaptivă a regulilor într-un automat celular de trafic urban.

Data: 14.12.2026

## Evaluarea criteriilor

| Criteriu (puncte) | Ce se verifică | Unde se vede în proiectul nostru | Estimare | Ce mai lipsește |
|---|---|---|---|---|
| Caracter autoadaptiv (20) | Bucla MAPE-K implementată și adaptare vizibilă | `controller.py`, `demo_p1_timeline.pdf`, `demo_p1.jsonl` | 18/20 | Optimizarea strategiei adaptive în condiții de suprasarcină |
| Experimente (25) | Referință, rulări repetate, medie și abatere standard, comparații statistice | 480 de rulări, `results.csv`, `summary.tex`, `comparisons.md`, comparația CA–SUMO și graficele experimentale | 24/25 | Analiza sensibilității la parametri și extinderea scenariilor |
| Raport (25) | Structură completă, lucrări conexe, claritate și figuri etichetate | `raport/Raport_M4_P1.pdf`, raport IEEE, 11 pagini fără anexe, 8 figuri, 5 tabele și 10 referințe bibliografice | 23/25 | Revizuirea interpretării figurilor și integrarea feedbackului profesorului |
| Prezentare și demonstrație (15) | Încadrare în timp, claritate, răspunsuri | Demonstrația tehnică este disponibilă | 0/15 | Pregătirea prezentării și susținerea din săptămâna 14 |
| Reproductibilitate (15) | Comenzi de rulare, seed-uri fixe, sursele datelor și documentație | `README.md`, `default.yaml`, `DATA.md`, scripturile experimentale și sursele LaTeX | 13/15 | Verificare pe o clonă curată, compilare locală și confirmarea licențelor |

## Punctaj estimativ

Total estimativ: 78/100.

Punctajul reprezintă o autoevaluare orientativă a variantei
de lucru M4, nu nota acordată de cadrul didactic.

## Întrebări de control

- Rezumatul prezintă obiectivul, metoda și rezultate numerice?
  Da. Sunt prezentate obiectivul, metoda MAPE-K, cele 480
  de simulări și principalele rezultate experimentale.

- Fiecare figură este comentată în text?
  Principalele figuri sunt analizate în secțiunea de rezultate.
  Interpretarea explicită a tuturor figurilor poate fi
  îmbunătățită în versiunea finală.

- Secțiunea de limite prezintă aspecte concrete?
  Da: simplificările modelului, diferențele CA–SUMO,
  compromisul dintre timpul de parcurs și debit,
  limitarea la un singur coridor și pragurile fixe.

- Rezultatele pot fi regenerate?
  Scripturile necesare și configurația experimentală sunt
  disponibile. Generatorul automat de tabele și grafice
  a fost executat cu succes. Verificarea integrală pe o
  clonă curată rămâne necesară.

## Validarea tehnică

- 19 din 19 teste automate trecute.
- 6 din 6 verificări automate M4 trecute.
- 480 de rulări experimentale finalizate.
- 6 scenarii experimentale.
- 4 variante de simulare.
- 20 de seed-uri pentru fiecare configurație.
- Controller MAPE-K funcțional.
- Comparație experimentală CA–SUMO realizată.
- Generator automat de tabele LaTeX corectat și testat.
- Raport compilat cu succes în Overleaf.
- Proveniența datelor documentată.
- Declarația instrumentelor utilizate redactată.

## Aspecte de îmbunătățit pentru predarea finală – M5

- Revizuirea raportului pe baza feedbackului profesorului.
- Verificarea finală a metadatelor bibliografice.
- Pregătirea prezentării PowerPoint.
- Pregătirea demonstrației finale și a unei înregistrări de rezervă.
- Verificarea reproductibilității pe o clonă curată.
- Confirmarea condițiilor de reutilizare a datelor disciplinei.
- Integrarea finală a contribuțiilor celor două membre ale echipei.
