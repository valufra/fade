# FADE – Test Execution Report (sistema prima delle modifiche)

> Actual results and test result (§1) · Test execution log (§2) · Test incident report (§3) · Riepilogo (§4)
>
> Documento redatto secondo la ISO/IEC/IEEE 29119-3:2021 (sezioni 5.2, 8.9, 8.10, 8.11).
> Le sezioni e i campi dello standard sono indicati con il loro nome inglese.

---

## 0. Informazioni comuni (5.2)

### 0.1 Unique identifier

`FADE-TER-01`

### 0.2 Issuing organization

Gruppo di progetto ISTA: Gennaro Francesco Coppola, Manuel Giordano, Claudio Giuseppe Palma.
Università degli Studi di Salerno – Corso di Laurea Magistrale in Informatica, curriculum Software
Engineering and IT Management – insegnamento *Ingegneria del Software – Tecniche Avanzate* (ISTA).

### 0.3 Approval authority

| Ruolo | Nome |
|---|---|
| Approvazione | Prof. Andrea De Lucia (docente dell'insegnamento) |
| Referente del sistema in esame | Dott. Alfonso Cannavale (dottorando, ha fornito il progetto FADE) |

### 0.4 Change history

| Versione | Data | Autore   | Descrizione |
|---|---|----------|---|
| 0.1 | 2026-12-05 | Manuel Giordano | Prima stesura: esecuzione della suite di test sul sistema originale, prima di qualsiasi Change Request |
| 0.2 | 2026-12-17 | Manuel Giordano | Riferimenti aggiornati: la Test Specification è stata divisa in Test Case Specification e Test Model Specification ([R2]), con la stessa numerazione delle sezioni; file rinominato in `04_test_execution_report.md`. Esiti e contenuto invariati |

### 0.5 Status

**Draft** (v0.2).

### 0.6 Introduction

Il documento riporta l'esecuzione dei test di **FADE** (*Fairness Assessment under Dataset Evolution*) sul
sistema così come è stato fornito, **prima** delle Change Request CR1–CR3 ([R4]). I test case eseguiti sono
quelli della Test Case Specification FADE-TCS-01 ([R2]), con gli stessi identificatori TC-xx.

Il documento è la **baseline** dei test: dopo ogni Change Request la suite verrà rieseguita nello stesso
ambiente e gli esiti saranno confrontati con quelli registrati qui. I test che falliscono già sul sistema
originale sono **difetti preesistenti**: sono registrati negli incident report di §3, perché non vengano
attribuiti alle modifiche successive.

### 0.7 Scope

| Aspetto | Contenuto |
|---|---|
| Test item | FADE, codice di `src/` al commit iniziale `33a9dd3` (autore: Alfonso Cannavale, 2026-10-01). `git diff 33a9dd3 HEAD -- src data requirements.txt` è vuoto: codice, dati e dipendenze sono quelli originali |
| Versione del repository al momento dell'esecuzione | Branch `Management`, commit `fd0bd2026d3d980703bf346e6e4191f05b2aa5a6` (`fd0bd20`). Rispetto a `33a9dd3` contiene solo documentazione, la suite di test e lo script `scripts/istantanea.ps1` |
| Test case eseguiti | TC-01…TC-109 di [R2] §2.3, implementati dai metodi pytest della traceability matrix di [R2] §4.2 |
| Esclusi | La specifica dei test case (è in [R2]), il test plan, la test policy e le organizational test practices |

#### Ambiente di esecuzione

| Elemento | Valore |
|---|---|
| Sistema operativo | Microsoft Windows 11 Home 10.0.26300 (build 26300), 64 bit |
| Hardware | AMD Ryzen 5 5500U with Radeon Graphics; 7,3 GB di RAM |
| Linguaggio | CPython 3.12.3, ambiente virtuale `.venv` (virtualenv 20.38.0) |
| Librerie del sistema (`requirements.txt`) | pandas 3.1.1, numpy 2.5.4, scipy 1.18.1, scikit-learn 1.9.1, nltk 3.10.4, torch 2.15.0, tensorflow 2.21.0, tf_keras 2.21.0, flax 0.12.12 (jax 0.12.0.1), transformers 5.22.2, sentencepiece 0.2.3, matplotlib 3.11.2, statsmodels 0.15.0 |
| Strumenti di test (`requirements-dev.txt`) | pytest 9.2.0 (pluggy 1.7.0), pytest-cov 7.1.0 (coverage 7.17.5), hypothesis 6.170.24 (profilo `default`); plugin caricati: anyio 4.16.0, hypothesis 6.170.24, cov 7.1.0 |
| Configurazione | `pytest.ini` del repository: `testpaths = tests`, `pythonpath = src`, `addopts = -ra`, marker `golden` e `bug_noto` |
| Shell e versionamento | Windows PowerShell 5.1.26100.9818; git 2.45.1.windows.1 |
| Elenco completo dei pacchetti | `docs/esecuzione_pre_modifica/requirements-lock.txt` (`pip freeze`) |

#### Tailored conformance (4.1.3)

Il documento dichiara una conformità *tailored* alla ISO/IEC/IEEE 29119-3:2021.

Lo standard descrive Actual results and test result, Test execution log e Test incident report come
documenti distinti. Qui sono **combinati in un unico documento**: riguardano la stessa esecuzione, lo stesso
test item e lo stesso ambiente, e così la baseline è consultabile in un solo punto.

| Documento dello standard | Stato | Motivazione |
|---|---|---|
| Actual results and test result (8.9) | **Prodotto** (§1) | |
| Test execution log (8.10) | **Prodotto** (§2) | |
| Test incident report (8.11) | **Prodotto** (§3), uno per ogni test case fallito e per l'evento anomalo registrato | |
| Test model specification, Test case specification (8.2, 8.3) | Non prodotti in questo documento | Sono in [R2] |
| Test procedure specification (8.4) | Non prodotta | Omessa in [R2] (§0.7). Le procedure eseguite sono i comandi riportati nel test execution log (§2.1) |
| Test plan, Test status report, Test completion report, Organizational test policy, Organizational test practices | Non prodotti | Fuori dall'ambito di questo documento |

Il report generato dallo strumento (JUnit XML e output di pytest, [R5]) è la fonte degli actual results: i
suoi esiti sono ricondotti ai test case tramite la traceability matrix di [R2] §4.2.

### 0.8 References

| ID | Riferimento |
|---|---|
| [R1] | ISO/IEC/IEEE 29119-3:2021, *Software and systems engineering – Software testing – Part 3: Test documentation* |
| [R2] | Test specification del sistema: `docs/03_test_case_specification.md` – Test Case Specification FADE-TCS-01 (test case, risultati attesi, traceability matrix §4.2, anomalie A-xx §5.1) e `docs/03_test_model_specification.md` – Test Model Specification FADE-TMS-01 (test model, §1). Al momento dell'esecuzione erano un unico documento, `docs/02_test_specification.md` – Test Specification FADE-TS-01 v0.4 (commit `fd0bd20`); la divisione non ha cambiato la numerazione delle sezioni |
| [R3] | `docs/01_reverse_engineering.md` – architettura, comportamento, rischi R1–R12 |
| [R4] | `docs/change-requests/00_panoramica.md` e CR1–CR3 |
| [R5] | Output integrale dell'esecuzione, in `docs/esecuzione_pre_modifica/`: `ambiente.txt`, `requirements-lock.txt`, `esecuzione_1.txt`, `pytest_suite.txt`, `pytest.xml`, `coverage.json`, `esecuzione_2.txt`, `pytest_bug_noto_runxfail.txt`, `verifica_finale.txt` |

### 0.9 Glossary

| Termine | Significato |
|---|---|
| Passed / failed | Test result secondo la definizione 3.22 di [R1]: passed se gli actual results corrispondono agli expected results di [R2], failed se si osservano deviazioni |
| Non eseguito | Test case non eseguito, con il motivo |
| Istanza | Singola esecuzione di un metodo pytest; un metodo parametrizzato produce più istanze, e un test case può essere implementato da più metodi ([R2] §4.2) |
| xfail / xfailed | Marcatore pytest `xfail(strict=True)`: il test case con un'anomalia aperta di [R2] è atteso fallire. "xfailed" è l'esito dello strumento quando fallisce come previsto. Ai fini di questo documento un TC xfailed è **failed** (3.22), perché gli actual results si discostano dagli expected results |
| `--runxfail` | Opzione di pytest che esegue i test marcati xfail come test normali, mostrando il traceback del fallimento |
| Esecuzione 1, Esecuzione 2 | Le due procedure eseguite (§2.1) |
| EV-xx | Evento del test execution log (§2.2) |
| IR-xx | Test incident report (§3) |
| A-xx | Anomalia della Test Case Specification ([R2] §5.1) |
| TC-xx, TM-xx, CI-xx, DS-xx, PRE-xx | Test case, test model, coverage item, dato di test, precondizione di [R2] |

### 0.10 Convenzioni per gli incident report

[R2] definisce una scala di priorità per i test case (§0.11), ma non una scala per gli incident. Il documento usa
queste due scale.

**Originator's assessment of severity** – effetto del difetto sul sistema:

| Severity | Criterio |
|---|---|
| Alta | Altera i risultati o interrompe un programma nell'uso normale: flusso principale ([R2] TM-12) o analisi statistica sui risultati prodotti |
| Media | Risultati non conformi alla specifica in misura limitata, oppure errori che si manifestano solo con input o condizioni particolari |
| Bassa | Nessun effetto sui valori prodotti: tipo di eccezione, organizzazione dei file, avvisi |

**Originator's assessment of priority** – urgenza della risoluzione rispetto alle Change Request ([R4]):

| Priority | Criterio |
|---|---|
| Alta | Correzione già decisa e inclusa nella CR1 |
| Media | Correzione proposta in una CR, decisione ancora aperta |
| Bassa | Nessuna correzione proposta finora |

---

## 1. Actual results and test result (8.9)

### 1.1 Actual results (8.9.2)

Fonte: Esecuzione 1 (`pytest.xml`, `pytest_suite.txt`) per tutti i TC; per i TC failed anche l'Esecuzione 2
(`pytest_bug_noto_runxfail.txt`), che riporta il comportamento osservato. La colonna *Istanze* conta le
esecuzioni dei metodi pytest associati al TC in [R2] §4.2.

#### TM-01 – Importabilità dei moduli

| TC | Obiettivo ([R2]) | Istanze | Esito dello strumento (Esecuzione 1) | Actual results |
|---|---|---|---|---|
| TC-01 | Ogni modulo si importa | 8 | 8 passed | Comportamento conforme al risultato atteso di [R2] §2.3: tutte le asserzioni soddisfatte in tutte le 8 istanze |

#### TM-02 – Caricamento del dataset

| TC | Obiettivo ([R2]) | Istanze | Esito dello strumento (Esecuzione 1) | Actual results |
|---|---|---|---|---|
| TC-02 | Caricare un CSV valido | 1 | 1 passed | Comportamento conforme al risultato atteso di [R2] §2.3: tutte le asserzioni soddisfatte |
| TC-03 | Segnalare un file inesistente | 1 | 1 passed | Comportamento conforme al risultato atteso di [R2] §2.3: tutte le asserzioni soddisfatte |
| TC-04 | Segnalare un file non interpretabile | 1 | 1 passed | Comportamento conforme al risultato atteso di [R2] §2.3: tutte le asserzioni soddisfatte |

#### TM-03 – Pulizia del dataset

| TC | Obiettivo ([R2]) | Istanze | Esito dello strumento (Esecuzione 1) | Actual results |
|---|---|---|---|---|
| TC-05 | Leggere la configurazione | 1 | 1 passed | Comportamento conforme al risultato atteso di [R2] §2.3: tutte le asserzioni soddisfatte |
| TC-06 | Usare i default se la configurazione non è leggibile | 1 | 1 passed | Comportamento conforme al risultato atteso di [R2] §2.3: tutte le asserzioni soddisfatte |
| TC-07 | Non escludere nulla senza nome del dataset | 1 | 1 passed | Comportamento conforme al risultato atteso di [R2] §2.3: tutte le asserzioni soddisfatte |
| TC-08 | Escludere le feature configurate | 1 | 1 passed | Comportamento conforme al risultato atteso di [R2] §2.3: tutte le asserzioni soddisfatte |
| TC-09 | Usare la voce `default` per un dataset non configurato | 1 | 1 passed | Comportamento conforme al risultato atteso di [R2] §2.3: tutte le asserzioni soddisfatte |
| TC-10 | Ignorare le feature configurate ma assenti | 1 | 1 passed | Comportamento conforme al risultato atteso di [R2] §2.3: tutte le asserzioni soddisfatte |
| TC-11 | Trattare `?` come mancante | 1 | 1 passed | Comportamento conforme al risultato atteso di [R2] §2.3: tutte le asserzioni soddisfatte |
| TC-12 | Eliminare le righe con NaN o `None` | 1 | 1 passed | Comportamento conforme al risultato atteso di [R2] §2.3: tutte le asserzioni soddisfatte |
| TC-13 | Contare i valori mancanti gestiti | 1 | 1 passed | Comportamento conforme al risultato atteso di [R2] §2.3: tutte le asserzioni soddisfatte |
| TC-14 | Pulire una colonna numerica che contiene `?` | 1 | 1 passed | Comportamento conforme al risultato atteso di [R2] §2.3: tutte le asserzioni soddisfatte |
| TC-15 | Lasciare invariato un dataset senza mancanti | 1 | 1 passed | Comportamento conforme al risultato atteso di [R2] §2.3: tutte le asserzioni soddisfatte |
| TC-16 | Non modificare l'input | 1 | 1 passed | Comportamento conforme al risultato atteso di [R2] §2.3: tutte le asserzioni soddisfatte |
| TC-17 | Segnalare un dataset fatto solo di righe incomplete | 1 | 1 passed | Comportamento conforme al risultato atteso di [R2] §2.3: tutte le asserzioni soddisfatte |
| TC-18 | Segnalare un DataFrame vuoto | 1 | 1 passed | Comportamento conforme al risultato atteso di [R2] §2.3: tutte le asserzioni soddisfatte |
| TC-19 | Rifiutare un input che non è un DataFrame | 2 | 2 passed | Comportamento conforme al risultato atteso di [R2] §2.3: tutte le asserzioni soddisfatte in tutte le 2 istanze |
| TC-20 | Non applicare il one-hot encoding | 1 | 1 passed | Comportamento conforme al risultato atteso di [R2] §2.3: tutte le asserzioni soddisfatte |
| TC-21 | Azzerare le statistiche a ogni chiamata | 1 | 1 passed | Comportamento conforme al risultato atteso di [R2] §2.3: tutte le asserzioni soddisfatte |
| TC-22 | Pulire i dataset reali | 4 | 4 passed | Comportamento conforme al risultato atteso di [R2] §2.3: tutte le asserzioni soddisfatte in tutte le 4 istanze |

#### TM-04 – Metriche di distribuzione

| TC | Obiettivo ([R2]) | Istanze | Esito dello strumento (Esecuzione 1) | Actual results |
|---|---|---|---|---|
| TC-23 | Metriche su una serie vuota | 4 | 4 passed | Comportamento conforme al risultato atteso di [R2] §2.3: tutte le asserzioni soddisfatte in tutte le 4 istanze |
| TC-24 | Metriche su una sola categoria | 4 | 4 passed | Comportamento conforme al risultato atteso di [R2] §2.3: tutte le asserzioni soddisfatte in tutte le 4 istanze |
| TC-25 | Metriche su una distribuzione uniforme | 4 | 4 passed | Comportamento conforme al risultato atteso di [R2] §2.3: tutte le asserzioni soddisfatte in tutte le 4 istanze |
| TC-26 | Metriche su una distribuzione sbilanciata | 2 | 2 passed | Comportamento conforme al risultato atteso di [R2] §2.3: tutte le asserzioni soddisfatte in tutte le 2 istanze |
| TC-27 | Rispettare gli intervalli documentati | 1 | 1 passed | Comportamento conforme al risultato atteso di [R2] §2.3: tutte le asserzioni soddisfatte. Input generati da hypothesis ([R2] §1.1): gli esempi provati non sono registrati nell'output; nessun controesempio segnalato |

#### TM-05 – Inferenza dei gruppi

| TC | Obiettivo ([R2]) | Istanze | Esito dello strumento (Esecuzione 1) | Actual results |
|---|---|---|---|---|
| TC-28 | Gruppi di una feature binaria | 1 | 1 passed | Comportamento conforme al risultato atteso di [R2] §2.3: tutte le asserzioni soddisfatte |
| TC-29 | Pari merito sul tasso minimo | 1 | 1 passed | Comportamento conforme al risultato atteso di [R2] §2.3: tutte le asserzioni soddisfatte |
| TC-30 | Feature numerica con pochi valori trattata come categorica | 1 | 1 passed | Comportamento conforme al risultato atteso di [R2] §2.3: tutte le asserzioni soddisfatte |
| TC-31 | Split alla mediana, metà bassa svantaggiata | 1 | 1 passed | Comportamento conforme al risultato atteso di [R2] §2.3: tutte le asserzioni soddisfatte |
| TC-32 | Split alla mediana, metà alta svantaggiata | 1 | 1 passed | Comportamento conforme al risultato atteso di [R2] §2.3: tutte le asserzioni soddisfatte |
| TC-33 | Split alla mediana con una metà vuota | 1 | 1 passed | Comportamento conforme al risultato atteso di [R2] §2.3: tutte le asserzioni soddisfatte |
| TC-34 | Nessuna disparità tra categorie | 1 | 1 passed | Comportamento conforme al risultato atteso di [R2] §2.3: tutte le asserzioni soddisfatte |
| TC-35 | Feature inesistente | 1 | 1 passed | Comportamento conforme al risultato atteso di [R2] §2.3: tutte le asserzioni soddisfatte |
| TC-36 | Valore limite: 20 valori distinti | 1 | 1 passed | Comportamento conforme al risultato atteso di [R2] §2.3: tutte le asserzioni soddisfatte |
| TC-37 | Valore limite: 21 valori distinti | 1 | 1 passed | Comportamento conforme al risultato atteso di [R2] §2.3: tutte le asserzioni soddisfatte |

#### TM-06 – Calcolo dei sintomi di una feature

| TC | Obiettivo ([R2]) | Istanze | Esito dello strumento (Esecuzione 1) | Actual results |
|---|---|---|---|---|
| TC-38 | Restituire esattamente i 13 sintomi | 1 | 1 passed | Comportamento conforme al risultato atteso di [R2] §2.3: tutte le asserzioni soddisfatte |
| TC-39 | Sintomi di una feature binaria | 1 | 1 passed | Comportamento conforme al risultato atteso di [R2] §2.3: tutte le asserzioni soddisfatte |
| TC-40 | Sintomi di una feature con 3 categorie | 1 | 1 passed | Comportamento conforme al risultato atteso di [R2] §2.3: tutte le asserzioni soddisfatte |
| TC-41 | Sintomi di una feature numerica | 1 | 1 passed | Comportamento conforme al risultato atteso di [R2] §2.3: tutte le asserzioni soddisfatte |
| TC-42 | Sintomi senza gruppi inferibili | 1 | 1 passed | Comportamento conforme al risultato atteso di [R2] §2.3: tutte le asserzioni soddisfatte |
| TC-43 | Mutual Information con target numerico | 1 | 1 passed | Comportamento conforme al risultato atteso di [R2] §2.3: tutte le asserzioni soddisfatte |
| TC-44 | Sbilanciamento con tasso positivo globale nullo | 1 | 1 passed | Comportamento conforme al risultato atteso di [R2] §2.3: tutte le asserzioni soddisfatte |
| TC-45 | Rispettare l'etichetta positiva | 1 | 1 xfailed | Esecuzione 1: xfailed. Esecuzione 2: `Unprivileged Positive Probability` = 1,5 invece di ≈ 0,5 (`AssertionError`: `assert np.float64(1.5) == 0.5 ± 5.0e-07`). Vedi IR-01 |
| TC-46 | Mutual Information ripetibile | 1 | 1 passed | Comportamento conforme al risultato atteso di [R2] §2.3: tutte le asserzioni soddisfatte |
| TC-47 | Rifiutare un input che non è un DataFrame | 1 | 1 passed | Comportamento conforme al risultato atteso di [R2] §2.3: tutte le asserzioni soddisfatte |
| TC-48 | Rifiutare un target inesistente | 1 | 1 passed | Comportamento conforme al risultato atteso di [R2] §2.3: tutte le asserzioni soddisfatte |
| TC-49 | Lavorare su una copia dei dati | 1 | 1 passed | Comportamento conforme al risultato atteso di [R2] §2.3: tutte le asserzioni soddisfatte |

#### TM-07 – Selezione degli operatori applicabili

| TC | Obiettivo ([R2]) | Istanze | Esito dello strumento (Esecuzione 1) | Actual results |
|---|---|---|---|---|
| TC-50 | Operatori per una colonna numerica | 1 | 1 passed | Comportamento conforme al risultato atteso di [R2] §2.3: tutte le asserzioni soddisfatte |
| TC-51 | Operatori per una colonna testuale | 1 | 1 passed | Comportamento conforme al risultato atteso di [R2] §2.3: tutte le asserzioni soddisfatte |
| TC-52 | Operatori per una colonna booleana | 3 | 3 passed | Comportamento conforme al risultato atteso di [R2] §2.3: tutte le asserzioni soddisfatte in tutte le 3 istanze |

#### TM-08 – Operatori di mutazione

| TC | Obiettivo ([R2]) | Istanze | Esito dello strumento (Esecuzione 1) | Actual results |
|---|---|---|---|---|
| TC-53 | Non modificare il DataFrame di partenza | 5 | 5 passed | Comportamento conforme al risultato atteso di [R2] §2.3: tutte le asserzioni soddisfatte in tutte le 5 istanze |
| TC-54 | Modificare solo la colonna indicata | 5 | 5 passed | Comportamento conforme al risultato atteso di [R2] §2.3: tutte le asserzioni soddisfatte in tutte le 5 istanze |
| TC-55 | Rifiutare una colonna inesistente | 5 | 5 passed | Comportamento conforme al risultato atteso di [R2] §2.3: tutte le asserzioni soddisfatte in tutte le 5 istanze |
| TC-56 | Ripetibilità a seed fissato | 5 | 5 passed | Comportamento conforme al risultato atteso di [R2] §2.3: tutte le asserzioni soddisfatte in tutte le 5 istanze |
| TC-57 | Rifiutare una percentuale fuori dominio | 8 | 8 passed | Comportamento conforme al risultato atteso di [R2] §2.3: tutte le asserzioni soddisfatte in tutte le 8 istanze |
| TC-58 | Scostamento di una colonna reale | 1 | 1 passed | Comportamento conforme al risultato atteso di [R2] §2.3: tutte le asserzioni soddisfatte |
| TC-59 | Scostamento di una colonna intera | 1 | 1 xfailed | Esecuzione 1: xfailed. Esecuzione 2: tipo della colonna invariato (`int64`: la prima asserzione è soddisfatta); scostamento massimo \|Δ\| = 5 > 4,95 (`assert np.int64(5) <= (0.05 * 99)`), per esempio riga 26: 26 → 21; a console "Modified 50 rows out of 100 total rows". Vedi IR-02 |
| TC-60 | Rifiutare una colonna non numerica (incremento) | 1 | 1 xfailed | Esecuzione 1: xfailed. Esecuzione 2: sollevata `TypeError: Cannot interpret '<StringDtype(storage='python', na_value=nan)>' as a data type` da `numpy.issubdtype`, chiamata in `src/mutation/mutation_operator.py:95`, invece di `ValueError`. Vedi IR-03 |
| TC-61 | Fattore di scala | 1 | 1 passed | Comportamento conforme al risultato atteso di [R2] §2.3: tutte le asserzioni soddisfatte |
| TC-62 | Tipo intero conservato dalla scala | 1 | 1 passed | Comportamento conforme al risultato atteso di [R2] §2.3: tutte le asserzioni soddisfatte |
| TC-63 | Rifiutare una colonna non numerica (scala) | 1 | 1 xfailed | Esecuzione 1: xfailed. Esecuzione 2: sollevata `TypeError: Cannot interpret '<StringDtype(storage='python', na_value=nan)>' as a data type` da `numpy.issubdtype`, chiamata in `src/mutation/mutation_operator.py:155`, invece di `ValueError`. Vedi IR-04 |
| TC-64 | Riassegnare solo a categorie esistenti | 1 | 1 passed | Comportamento conforme al risultato atteso di [R2] §2.3: tutte le asserzioni soddisfatte |
| TC-65 | Rifiutare una feature con una sola categoria | 1 | 1 passed | Comportamento conforme al risultato atteso di [R2] §2.3: tutte le asserzioni soddisfatte |
| TC-66 | Sostituire una parola con un sinonimo | 1 | 1 passed | Comportamento conforme al risultato atteso di [R2] §2.3: tutte le asserzioni soddisfatte |
| TC-67 | Lasciare una parola senza sinonimi | 1 | 1 passed | Comportamento conforme al risultato atteso di [R2] §2.3: tutte le asserzioni soddisfatte |
| TC-68 | Numero di righe con sinonimi | 1 | 1 passed | Comportamento conforme al risultato atteso di [R2] §2.3: tutte le asserzioni soddisfatte |
| TC-69 | Percentuale di righe nulla | 1 | 1 passed | Comportamento conforme al risultato atteso di [R2] §2.3: tutte le asserzioni soddisfatte |
| TC-70 | Lasciare invariati i valori mancanti | 1 | 1 passed | Comportamento conforme al risultato atteso di [R2] §2.3: tutte le asserzioni soddisfatte |
| TC-71 | Rifiutare una percentuale di parole fuori dominio | 2 | 2 passed | Comportamento conforme al risultato atteso di [R2] §2.3: tutte le asserzioni soddisfatte in tutte le 2 istanze |
| TC-72 | Rumore coerente per categoria | 1 | 1 passed | Comportamento conforme al risultato atteso di [R2] §2.3: tutte le asserzioni soddisfatte |
| TC-73 | Rumore su testo libero | 1 | 1 passed | Comportamento conforme al risultato atteso di [R2] §2.3: tutte le asserzioni soddisfatte |
| TC-74 | Valore limite: 45 valori distinti | 1 | 1 passed | Comportamento conforme al risultato atteso di [R2] §2.3: tutte le asserzioni soddisfatte |
| TC-75 | Testo di un carattere | 1 | 1 passed | Comportamento conforme al risultato atteso di [R2] §2.3: tutte le asserzioni soddisfatte |
| TC-76 | Variazione di lunghezza limitata | 1 | 1 passed | Comportamento conforme al risultato atteso di [R2] §2.3: tutte le asserzioni soddisfatte. Input generati da hypothesis ([R2] §1.1): gli esempi provati non sono registrati nell'output; nessun controesempio segnalato |
| TC-77 | Riepilogo a console | 1 | 1 passed | Comportamento conforme al risultato atteso di [R2] §2.3: tutte le asserzioni soddisfatte |

#### TM-09 – Export dei risultati

| TC | Obiettivo ([R2]) | Istanze | Esito dello strumento (Esecuzione 1) | Actual results |
|---|---|---|---|---|
| TC-78 | Schema invariato | 1 | 1 passed | Comportamento conforme al risultato atteso di [R2] §2.3: tutte le asserzioni soddisfatte |
| TC-79 | Nome del file | 1 | 1 passed | Comportamento conforme al risultato atteso di [R2] §2.3: tutte le asserzioni soddisfatte |
| TC-80 | Una riga per sintomo con differenze | 1 | 1 passed | Comportamento conforme al risultato atteso di [R2] §2.3: tutte le asserzioni soddisfatte |
| TC-81 | Metadati copiati | 1 | 1 passed | Comportamento conforme al risultato atteso di [R2] §2.3: tutte le asserzioni soddisfatte |
| TC-82 | Valore di `is_sensitive` | 1 | 1 passed | Comportamento conforme al risultato atteso di [R2] §2.3: tutte le asserzioni soddisfatte |
| TC-83 | Saltare i sintomi `None` | 1 | 1 passed | Comportamento conforme al risultato atteso di [R2] §2.3: tutte le asserzioni soddisfatte |
| TC-84 | Saltare un sintomo senza valore post | 1 | 1 passed | Comportamento conforme al risultato atteso di [R2] §2.3: tutte le asserzioni soddisfatte |
| TC-85 | Variazione percentuale con valore iniziale nullo | 1 | 1 passed | Comportamento conforme al risultato atteso di [R2] §2.3: tutte le asserzioni soddisfatte |
| TC-86 | Lista dei risultati vuota | 1 | 1 passed | Comportamento conforme al risultato atteso di [R2] §2.3: tutte le asserzioni soddisfatte |
| TC-87 | Lista con soli sintomi `None` | 1 | 1 passed | Comportamento conforme al risultato atteso di [R2] §2.3: tutte le asserzioni soddisfatte |
| TC-88 | Cartella dei risultati mancante | 1 | 1 passed | Comportamento conforme al risultato atteso di [R2] §2.3: tutte le asserzioni soddisfatte |
| TC-109 | Variazione percentuale con valori iniziale e finale nulli | 1 | 1 passed | Comportamento conforme al risultato atteso di [R2] §2.3: tutte le asserzioni soddisfatte |

#### TM-10 – Cartelle dei dataset trasformati

| TC | Obiettivo ([R2]) | Istanze | Esito dello strumento (Esecuzione 1) | Actual results |
|---|---|---|---|---|
| TC-89 | Creare la cartella di una feature | 1 | 1 passed | Comportamento conforme al risultato atteso di [R2] §2.3: tutte le asserzioni soddisfatte |
| TC-90 | Cartella già esistente | 1 | 1 passed | Comportamento conforme al risultato atteso di [R2] §2.3: tutte le asserzioni soddisfatte |

#### TM-11 – Analisi statistica RQ1

| TC | Obiettivo ([R2]) | Istanze | Esito dello strumento (Esecuzione 1) | Actual results |
|---|---|---|---|---|
| TC-91 | Aggregazione senza file | 1 | 1 passed | Comportamento conforme al risultato atteso di [R2] §2.3: tutte le asserzioni soddisfatte |
| TC-92 | Analisi senza dati | 1 | 1 passed | Comportamento conforme al risultato atteso di [R2] §2.3: tutte le asserzioni soddisfatte |
| TC-93 | Aggregare più file | 1 | 1 passed | Comportamento conforme al risultato atteso di [R2] §2.3: tutte le asserzioni soddisfatte |
| TC-94 | Non riaggregare `results.csv` | 1 | 1 passed | Comportamento conforme al risultato atteso di [R2] §2.3: tutte le asserzioni soddisfatte |
| TC-95 | Contare una sola volta ogni evento | 1 | 1 xfailed | Esecuzione 1: xfailed. Esecuzione 2: aggregato di 2 righe invece di 1 (`assert 2 == 1`); a console "Found 2 files: ['results_adult.csv', 'results_adult_20261129_120000.csv']". Vedi IR-05 |
| TC-96 | Usare `results.csv` esistente | 1 | 1 passed | Comportamento conforme al risultato atteso di [R2] §2.3: tutte le asserzioni soddisfatte |
| TC-97 | Nessuna riga valida | 1 | 1 xfailed | Esecuzione 1: xfailed. Esecuzione 2: `main()` termina con l'eccezione non gestita `KeyError: 'Is_High_Risk'` (`src/statistical_analysis/run_analysis_rq1.py:98`, DataFrame dei risultati vuoto); prima dell'errore, a console "Found 1 files: ['results_adult.csv']" e "Aggregated results saved to: …\results.csv". Vedi IR-06 |
| TC-98 | Soglia dei fragili | 1 | 1 passed | Comportamento conforme al risultato atteso di [R2] §2.3: tutte le asserzioni soddisfatte |
| TC-99 | Valore assoluto ed esclusione degli infiniti | 1 | 1 passed | Comportamento conforme al risultato atteso di [R2] §2.3: tutte le asserzioni soddisfatte |
| TC-100 | Sensibilità dei sintomi | 1 | 1 passed | Comportamento conforme al risultato atteso di [R2] §2.3: tutte le asserzioni soddisfatte |

#### TM-12 – Scenari end-to-end

| TC | Obiettivo ([R2]) | Istanze | Esito dello strumento (Esecuzione 1) | Actual results |
|---|---|---|---|---|
| TC-101 | Riprodurre i risultati di riferimento | 1 | 1 passed | Comportamento conforme al risultato atteso di [R2] §2.3: tutte le asserzioni soddisfatte |
| TC-102 | Esportare i dataset trasformati | 1 | 1 xfailed | Esecuzione 1: xfailed. Esecuzione 2: dopo l'esecuzione di `main.py` su DS-04 la cartella `results/adult/` non esiste (`AssertionError: assert False`, `is_dir()` sulla cartella `results/adult` della cartella temporanea). Il metodo si ferma alla prima verifica: il numero di cartelle e di file `transformed_*.csv` non è stato verificato. Vedi IR-07 |
| TC-103 | Applicare tutti gli operatori e completare | 1 | 1 passed | Comportamento conforme al risultato atteso di [R2] §2.3: tutte le asserzioni soddisfatte |
| TC-104 | Report delle variazioni a console | 1 | 1 passed | Comportamento conforme al risultato atteso di [R2] §2.3: tutte le asserzioni soddisfatte |
| TC-105 | File inesistente | 1 | 1 passed | Comportamento conforme al risultato atteso di [R2] §2.3: tutte le asserzioni soddisfatte |
| TC-106 | Target inesistente | 1 | 1 passed | Comportamento conforme al risultato atteso di [R2] §2.3: tutte le asserzioni soddisfatte |
| TC-107 | Etichetta positiva non valida | 1 | 1 passed | Comportamento conforme al risultato atteso di [R2] §2.3: tutte le asserzioni soddisfatte |
| TC-108 | Riprodurre i risultati pubblicati | 1 | 1 passed | Comportamento conforme al risultato atteso di [R2] §2.3: tutte le asserzioni soddisfatte |

### 1.2 Test result (8.9.3)

| TC | Test result | Motivo |
|---|---|---|
| TC-01 | passed | Actual results corrispondenti al risultato atteso |
| TC-02 | passed | Actual results corrispondenti al risultato atteso |
| TC-03 | passed | Actual results corrispondenti al risultato atteso |
| TC-04 | passed | Actual results corrispondenti al risultato atteso |
| TC-05 | passed | Actual results corrispondenti al risultato atteso |
| TC-06 | passed | Actual results corrispondenti al risultato atteso |
| TC-07 | passed | Actual results corrispondenti al risultato atteso |
| TC-08 | passed | Actual results corrispondenti al risultato atteso |
| TC-09 | passed | Actual results corrispondenti al risultato atteso |
| TC-10 | passed | Actual results corrispondenti al risultato atteso |
| TC-11 | passed | Actual results corrispondenti al risultato atteso |
| TC-12 | passed | Actual results corrispondenti al risultato atteso |
| TC-13 | passed | Actual results corrispondenti al risultato atteso |
| TC-14 | passed | Actual results corrispondenti al risultato atteso |
| TC-15 | passed | Actual results corrispondenti al risultato atteso |
| TC-16 | passed | Actual results corrispondenti al risultato atteso |
| TC-17 | passed | Actual results corrispondenti al risultato atteso |
| TC-18 | passed | Actual results corrispondenti al risultato atteso |
| TC-19 | passed | Actual results corrispondenti al risultato atteso |
| TC-20 | passed | Actual results corrispondenti al risultato atteso |
| TC-21 | passed | Actual results corrispondenti al risultato atteso |
| TC-22 | passed | Actual results corrispondenti al risultato atteso |
| TC-23 | passed | Actual results corrispondenti al risultato atteso |
| TC-24 | passed | Actual results corrispondenti al risultato atteso |
| TC-25 | passed | Actual results corrispondenti al risultato atteso |
| TC-26 | passed | Actual results corrispondenti al risultato atteso |
| TC-27 | passed | Actual results corrispondenti al risultato atteso |
| TC-28 | passed | Actual results corrispondenti al risultato atteso |
| TC-29 | passed | Actual results corrispondenti al risultato atteso |
| TC-30 | passed | Actual results corrispondenti al risultato atteso |
| TC-31 | passed | Actual results corrispondenti al risultato atteso |
| TC-32 | passed | Actual results corrispondenti al risultato atteso |
| TC-33 | passed | Actual results corrispondenti al risultato atteso |
| TC-34 | passed | Actual results corrispondenti al risultato atteso |
| TC-35 | passed | Actual results corrispondenti al risultato atteso |
| TC-36 | passed | Actual results corrispondenti al risultato atteso |
| TC-37 | passed | Actual results corrispondenti al risultato atteso |
| TC-38 | passed | Actual results corrispondenti al risultato atteso |
| TC-39 | passed | Actual results corrispondenti al risultato atteso |
| TC-40 | passed | Actual results corrispondenti al risultato atteso |
| TC-41 | passed | Actual results corrispondenti al risultato atteso |
| TC-42 | passed | Actual results corrispondenti al risultato atteso |
| TC-43 | passed | Actual results corrispondenti al risultato atteso |
| TC-44 | passed | Actual results corrispondenti al risultato atteso |
| TC-45 | **failed** | Actual results diversi dal risultato atteso (anomalia aperta di [R2]). IR-01 |
| TC-46 | passed | Actual results corrispondenti al risultato atteso |
| TC-47 | passed | Actual results corrispondenti al risultato atteso |
| TC-48 | passed | Actual results corrispondenti al risultato atteso |
| TC-49 | passed | Actual results corrispondenti al risultato atteso |
| TC-50 | passed | Actual results corrispondenti al risultato atteso |
| TC-51 | passed | Actual results corrispondenti al risultato atteso |
| TC-52 | passed | Actual results corrispondenti al risultato atteso |
| TC-53 | passed | Actual results corrispondenti al risultato atteso |
| TC-54 | passed | Actual results corrispondenti al risultato atteso |
| TC-55 | passed | Actual results corrispondenti al risultato atteso |
| TC-56 | passed | Actual results corrispondenti al risultato atteso |
| TC-57 | passed | Actual results corrispondenti al risultato atteso |
| TC-58 | passed | Actual results corrispondenti al risultato atteso |
| TC-59 | **failed** | Actual results diversi dal risultato atteso (anomalia aperta di [R2]). IR-02 |
| TC-60 | **failed** | Actual results diversi dal risultato atteso (anomalia aperta di [R2]). IR-03 |
| TC-61 | passed | Actual results corrispondenti al risultato atteso |
| TC-62 | passed | Actual results corrispondenti al risultato atteso |
| TC-63 | **failed** | Actual results diversi dal risultato atteso (anomalia aperta di [R2]). IR-04 |
| TC-64 | passed | Actual results corrispondenti al risultato atteso |
| TC-65 | passed | Actual results corrispondenti al risultato atteso |
| TC-66 | passed | Actual results corrispondenti al risultato atteso |
| TC-67 | passed | Actual results corrispondenti al risultato atteso |
| TC-68 | passed | Actual results corrispondenti al risultato atteso |
| TC-69 | passed | Actual results corrispondenti al risultato atteso |
| TC-70 | passed | Actual results corrispondenti al risultato atteso |
| TC-71 | passed | Actual results corrispondenti al risultato atteso |
| TC-72 | passed | Actual results corrispondenti al risultato atteso |
| TC-73 | passed | Actual results corrispondenti al risultato atteso |
| TC-74 | passed | Actual results corrispondenti al risultato atteso |
| TC-75 | passed | Actual results corrispondenti al risultato atteso |
| TC-76 | passed | Actual results corrispondenti al risultato atteso |
| TC-77 | passed | Actual results corrispondenti al risultato atteso |
| TC-78 | passed | Actual results corrispondenti al risultato atteso |
| TC-79 | passed | Actual results corrispondenti al risultato atteso |
| TC-80 | passed | Actual results corrispondenti al risultato atteso |
| TC-81 | passed | Actual results corrispondenti al risultato atteso |
| TC-82 | passed | Actual results corrispondenti al risultato atteso |
| TC-83 | passed | Actual results corrispondenti al risultato atteso |
| TC-84 | passed | Actual results corrispondenti al risultato atteso |
| TC-85 | passed | Actual results corrispondenti al risultato atteso |
| TC-86 | passed | Actual results corrispondenti al risultato atteso |
| TC-87 | passed | Actual results corrispondenti al risultato atteso |
| TC-88 | passed | Actual results corrispondenti al risultato atteso |
| TC-89 | passed | Actual results corrispondenti al risultato atteso |
| TC-90 | passed | Actual results corrispondenti al risultato atteso |
| TC-91 | passed | Actual results corrispondenti al risultato atteso |
| TC-92 | passed | Actual results corrispondenti al risultato atteso |
| TC-93 | passed | Actual results corrispondenti al risultato atteso |
| TC-94 | passed | Actual results corrispondenti al risultato atteso |
| TC-95 | **failed** | Actual results diversi dal risultato atteso (anomalia aperta di [R2]). IR-05 |
| TC-96 | passed | Actual results corrispondenti al risultato atteso |
| TC-97 | **failed** | Actual results diversi dal risultato atteso (anomalia aperta di [R2]). IR-06 |
| TC-98 | passed | Actual results corrispondenti al risultato atteso |
| TC-99 | passed | Actual results corrispondenti al risultato atteso |
| TC-100 | passed | Actual results corrispondenti al risultato atteso |
| TC-101 | passed | Actual results corrispondenti al risultato atteso |
| TC-102 | **failed** | Actual results diversi dal risultato atteso (anomalia aperta di [R2]). IR-07 |
| TC-103 | passed | Actual results corrispondenti al risultato atteso |
| TC-104 | passed | Actual results corrispondenti al risultato atteso |
| TC-105 | passed | Actual results corrispondenti al risultato atteso |
| TC-106 | passed | Actual results corrispondenti al risultato atteso |
| TC-107 | passed | Actual results corrispondenti al risultato atteso |
| TC-108 | passed | Actual results corrispondenti al risultato atteso |
| TC-109 | passed | Actual results corrispondenti al risultato atteso |

---

## 2. Test execution log (8.10)

### 2.1 Procedure eseguite

| Procedura | Comando (dalla radice del repository) | Output |
|---|---|---|
| Esecuzione 1 – suite completa | `.venv\Scripts\python -m pytest -v --junitxml=docs\esecuzione_pre_modifica\pytest.xml --cov=src --cov-branch --cov-report=term-missing --cov-report=json:docs\esecuzione_pre_modifica\coverage.json` | `pytest_suite.txt`, `pytest.xml`, `coverage.json`, `esecuzione_1.txt` |
| Esecuzione 2 – test con anomalia aperta, senza xfail | `.venv\Scripts\python -m pytest -v -m bug_noto --runxfail --tb=long --deselect tests/unit/test_preprocessor.py::test_testo_classificato_come_categorico` | `pytest_bug_noto_runxfail.txt`, `esecuzione_2.txt` |

L'Esecuzione 2 serve solo a osservare gli actual results dei TC failed: gli esiti di §1.2 sono quelli
dell'Esecuzione 1. Il `--deselect` esclude l'unico test marcato `bug_noto` che non implementa un TC di [R2].

### 2.2 Eventi

Date e ore nel fuso +01:00. L'output di pytest non registra l'ora dei singoli test: gli eventi osservati
durante un'esecuzione hanno come riferimento l'intervallo dell'esecuzione.

| Unique identifier | Date/time | Description | Impact |
|---|---|---|---|
| EV-01 | 2026-12-05 11:51:45 | Verifica delle precondizioni e registrazione dell'ambiente (`ambiente.txt`, `requirements-lock.txt`). HEAD = `fd0bd20`; nessun file tracciato modificato; unico file non tracciato `docs/refactoring/` (documentazione); nessun file non tracciato in `src/`, `tests/`, `data/`, `results/`; `git diff 33a9dd3 HEAD -- src data requirements.txt` vuoto; `FADE_AGGIORNA_GOLDEN` non impostata; cartella `.hypothesis/` presente | Precondizioni PRE-05 e PRE-06 di [R2] soddisfatte; codice in esame identico all'originale |
| EV-02 | 2026-12-05 11:51:59 | Avvio dell'Esecuzione 1: 162 istanze raccolte | – |
| EV-03 | Durante l'Esecuzione 1 (11:51:59–11:53:26) | 7 test case con esito dello strumento "xfailed": TC-45, TC-59, TC-60, TC-63, TC-95, TC-97, TC-102 | I 7 TC sono failed (§1.2). Incident report IR-01…IR-07 |
| EV-04 | Durante l'Esecuzione 1 (11:51:59–11:53:26) | 72 avvisi `Pandas4Warning` emessi da `src/data/preprocessor.py:77`: "is_categorical_dtype is deprecated and will be removed in a future version. Use isinstance(dtype, pd.CategoricalDtype) instead" (16 in `tests/golden/test_golden_main.py`, 8 in `tests/sistema/test_main_input.py`, 48 in `tests/unit/test_preprocessor.py`) | Nessun effetto sugli esiti. Evento anomalo da investigare: incident report IR-08 |
| EV-05 | 2026-12-05 11:53:26 | Fine dell'Esecuzione 1, exit code 0. Riepilogo dello strumento: "154 passed, 8 xfailed, 72 warnings in 78.27s". Degli 8 xfailed, 7 sono i TC di EV-03 e 1 è un test che non implementa un TC di [R2]. Coverage dei rami misurata (§4.2) | L'exit code 0 indica solo che gli xfail sono avvenuti come previsto dai marcatori, non che tutti i TC siano passed |
| EV-06 | 2026-12-05 11:53:32 | Avvio dell'Esecuzione 2: 162 istanze raccolte, 155 deselezionate, 7 selezionate | – |
| EV-07 | 2026-12-05 11:54:02 | Fine dell'Esecuzione 2, exit code 1. Riepilogo dello strumento: "7 failed, 155 deselected, 4 warnings in 25.02s". Falliscono i metodi dei 7 TC di EV-03, con il traceback riportato in `pytest_bug_noto_runxfail.txt`. I 4 avvisi sono lo stesso `Pandas4Warning` di EV-04 | Esito previsto: con `--runxfail` le anomalie aperte risultano come fallimenti. Fornisce gli actual results di §1.1 per i TC failed |
| EV-08 | 2026-12-05 11:55:49 | Verifica finale (`verifica_finale.txt`): HEAD ancora `fd0bd20`; `git diff HEAD` vuoto; file non tracciati: solo l'output in `docs/esecuzione_pre_modifica/` e `docs/refactoring/`, già presente prima dell'esecuzione | L'esecuzione non ha modificato il repository (PRE-03) |

---

## 3. Test incident reports (8.11)

Tutti gli incident riguardano il codice originale (`src/` = `33a9dd3`) e sono quindi **difetti preesistenti**:
nessuno è stato introdotto da una Change Request. Ogni incident corrisponde a un'anomalia già individuata in
fase di specifica ([R2] §5.1); qui ne è registrata l'occorrenza durante l'esecuzione.

Per riprodurre un incident si usa l'ambiente di §0.7, dalla radice del repository al commit `fd0bd20`, con il
comando indicato nel campo *Description of the incident*.

### IR-01 – `positive_label` ignorato (TC-45)

| Campo | Valore |
|---|---|
| Timing information | Rilevato nell'Esecuzione 1 (2026-12-05, 11:51:59–11:53:26); comportamento osservato nell'Esecuzione 2 (11:53:32–11:54:02). Commit `fd0bd20` |
| Originator | Manuel (gruppo di progetto ISTA) |
| Context | Test item: `analysis/symptom_calculator.py` (componente C5), `SymptomCalculator.calculate_symptoms_for_feature`. TC-45 (TM-06, CI-67), metodo `tests/unit/test_symptom_calculator.py::test_positive_label_viene_rispettato`. Precondizioni PRE-base. Ambiente di §0.7. Anomalia [R2] A-01; rischio [R3] R3 |
| Description of the incident | **Input:** DataFrame `g` = [a, a, b, b], `y` = [2, 2, 1, 2]; `SymptomCalculator(df, "y", positive_label=2).calculate_symptoms_for_feature("g")`. **Expected results** ([R2] TC-45, S – REQ-18): `Unprivileged Positive Probability` = P(y = 2 \| g = b) ≈ 0,5. **Actual results:** `Unprivileged Positive Probability` = 1,5 (`assert np.float64(1.5) == 0.5 ± 5.0e-07`). **Riproduzione:** `.venv\Scripts\python -m pytest -v --runxfail "tests/unit/test_symptom_calculator.py::test_positive_label_viene_rispettato"` |
| Originator's assessment of severity | **Media**: i tassi positivi sono calcolati senza tener conto dell'etichetta scelta dall'utente; per [R4] CR1 §4 gli output cambiano solo con target non 0/1 e non per i 4 dataset benchmark |
| Originator's assessment of priority | **Media**: correzione proposta in [R4] CR1 §4 (rischio R3, opzione a), decisione aperta |
| Risk | Con un target non 0/1 i sintomi di gruppo (probabilità positive e Group Unbalance) sono errati senza alcun avviso. Se la CR1 corregge il difetto, TC-45 diventerà passed: il cambiamento va attribuito alla correzione, non a una regressione |
| Status of the incident | **Open** |

### IR-02 – Scostamento oltre il 5% del range su colonne intere (TC-59)

| Campo | Valore |
|---|---|
| Timing information | Rilevato nell'Esecuzione 1 (2026-12-05, 11:51:59–11:53:26); comportamento osservato nell'Esecuzione 2 (11:53:32–11:54:02). Commit `fd0bd20` |
| Originator | Manuel (gruppo di progetto ISTA) |
| Context | Test item: `mutation/mutation_operator.py` (C6), `MutationOperator.increment_decrement_feature`. TC-59 (TM-08, CI-95), metodo `tests/unit/test_mutation_operator.py::test_incremento_intero_mantiene_il_tipo_ed_entro_il_5_percento_del_range`. Precondizioni PRE-base (generatori casuali fissati con seed 42, PRE-02). Ambiente di §0.7. Anomalia [R2] A-03 |
| Description of the incident | **Input:** DS-02, colonna intera `i` = 0…99 (range 99), percentuale 50. **Expected results** ([R2] TC-59, S – REQ-20): tipo della colonna invariato (intero); per ogni riga \|Δ\| ≤ 0,05 · 99 = 4,95. **Actual results:** tipo invariato (`int64`); scostamento massimo \|Δ\| = 5 (`assert np.int64(5) <= (0.05 * 99)`), per esempio riga 26: 26 → 21; a console "Modified 50 rows out of 100 total rows". **Riproduzione:** `.venv\Scripts\python -m pytest -v --runxfail "tests/unit/test_mutation_operator.py::test_incremento_intero_mantiene_il_tipo_ed_entro_il_5_percento_del_range"` |
| Originator's assessment of severity | **Media**: la mutazione supera il limite documentato di al più 1 unità ([R2] A-03) |
| Originator's assessment of priority | **Bassa**: nessuna correzione proposta finora |
| Risk | Le mutazioni delle feature intere sono leggermente più ampie di quanto dichiarato. Il risultato di riferimento del golden master (TC-101) è prodotto con questo comportamento: una correzione cambierebbe anche quel riferimento |
| Status of the incident | **Open** |

### IR-03 – Colonna non numerica rifiutata con `TypeError` invece di `ValueError` (TC-60)

| Campo | Valore |
|---|---|
| Timing information | Rilevato nell'Esecuzione 1 (2026-12-05, 11:51:59–11:53:26); comportamento osservato nell'Esecuzione 2 (11:53:32–11:54:02). Commit `fd0bd20` |
| Originator | Manuel (gruppo di progetto ISTA) |
| Context | Test item: `mutation/mutation_operator.py` (C6), `MutationOperator.increment_decrement_feature`. TC-60 (TM-08, CI-96), metodo `tests/unit/test_mutation_operator.py::test_incremento_su_colonna_non_numerica_viene_rifiutato`. Precondizioni PRE-base. Ambiente di §0.7, in particolare pandas 3.1.1 e numpy 2.5.4. Anomalia [R2] A-04 |
| Description of the incident | **Input:** DS-03, colonna testuale `colore`; `increment_decrement_feature("colore")`. **Expected results** ([R2] TC-60, AS-oss: eccezione dichiarata nel codice): eccezione `ValueError`. **Actual results:** eccezione `TypeError: Cannot interpret '<StringDtype(storage='python', na_value=nan)>' as a data type`, sollevata da `numpy.issubdtype` chiamata in `src/mutation/mutation_operator.py:95`, prima del controllo che solleva `ValueError`. **Riproduzione:** `.venv\Scripts\python -m pytest -v --runxfail "tests/unit/test_mutation_operator.py::test_incremento_su_colonna_non_numerica_viene_rifiutato"` |
| Originator's assessment of severity | **Bassa**: la colonna è comunque rifiutata, cambia solo il tipo di eccezione. Nel flusso principale l'operatore non riceve colonne testuali ([R2] REQ-19) e `src/main.py:181` cattura qualunque eccezione degli operatori |
| Originator's assessment of priority | **Bassa**: nessuna correzione proposta finora |
| Risk | Il controllo del tipo dipende dalla versione di pandas: con il dtype testuale di pandas 3 il ramo che solleva `ValueError` non è più raggiunto. Un chiamante che intercetta solo `ValueError` non gestirebbe l'errore |
| Status of the incident | **Open** |

### IR-04 – Colonna non numerica rifiutata con `TypeError` invece di `ValueError` (TC-63)

| Campo | Valore |
|---|---|
| Timing information | Rilevato nell'Esecuzione 1 (2026-12-05, 11:51:59–11:53:26); comportamento osservato nell'Esecuzione 2 (11:53:32–11:54:02). Commit `fd0bd20` |
| Originator | Manuel (gruppo di progetto ISTA) |
| Context | Test item: `mutation/mutation_operator.py` (C6), `MutationOperator.scale_values`. TC-63 (TM-08, CI-99), metodo `tests/unit/test_mutation_operator.py::test_scala_su_colonna_non_numerica_viene_rifiutata`. Precondizioni PRE-base. Ambiente di §0.7, in particolare pandas 3.1.1 e numpy 2.5.4. Anomalia [R2] A-04 (stessa causa di IR-03) |
| Description of the incident | **Input:** DS-03, colonna testuale `colore`; `scale_values("colore")`. **Expected results** ([R2] TC-63, AS-oss: eccezione dichiarata nel codice): eccezione `ValueError`. **Actual results:** eccezione `TypeError: Cannot interpret '<StringDtype(storage='python', na_value=nan)>' as a data type`, sollevata da `numpy.issubdtype` chiamata in `src/mutation/mutation_operator.py:155`, prima del controllo che solleva `ValueError`. **Riproduzione:** `.venv\Scripts\python -m pytest -v --runxfail "tests/unit/test_mutation_operator.py::test_scala_su_colonna_non_numerica_viene_rifiutata"` |
| Originator's assessment of severity | **Bassa**: come IR-03 |
| Originator's assessment of priority | **Bassa**: nessuna correzione proposta finora |
| Risk | Come IR-03 |
| Status of the incident | **Open** |

### IR-05 – Eventi di mutazione contati due volte nell'aggregazione (TC-95)

| Campo | Valore |
|---|---|
| Timing information | Rilevato nell'Esecuzione 1 (2026-12-05, 11:51:59–11:53:26); comportamento osservato nell'Esecuzione 2 (11:53:32–11:54:02). Commit `fd0bd20` |
| Originator | Manuel (gruppo di progetto ISTA) |
| Context | Test item: `statistical_analysis/run_analysis_rq1.py` (C10), `aggregate_results`. TC-95 (TM-11, CI-130), metodo `tests/unit/test_run_analysis_rq1.py::test_ogni_evento_contato_una_sola_volta`. Precondizioni PRE-base; cartella dei risultati reindirizzata in una cartella temporanea. Ambiente di §0.7. Anomalia [R2] A-08; rischio [R3] R5 |
| Description of the incident | **Input:** nella cartella dei risultati, `results_adult.csv` e `results_adult_20261129_120000.csv`, ciascuno con la stessa riga (DS-09); `aggregate_results()`. **Expected results** ([R2] TC-95, S – REQ-33, REQ-35): aggregato di 1 riga. **Actual results:** aggregato di 2 righe (`assert 2 == 1`); a console "Found 2 files: ['results_adult.csv', 'results_adult_20261129_120000.csv']". **Riproduzione:** `.venv\Scripts\python -m pytest -v --runxfail "tests/unit/test_run_analysis_rq1.py::test_ogni_evento_contato_una_sola_volta"` |
| Originator's assessment of severity | **Alta**: dopo una nuova esecuzione di `main.py` l'analisi statistica conta due volte gli eventi di mutazione e ne falsa i risultati ([R3] R5) |
| Originator's assessment of priority | **Media**: correzione proposta in [R4] CR1 §4 (rischio R5), decisione aperta |
| Risk | Ogni riesecuzione del sistema prima dell'analisi statistica (necessaria per verificare le CR) produce CFS e test di Wilcoxon calcolati su dati duplicati. Il golden master di TC-108 non lo rileva, perché lavora solo sui file pubblicati |
| Status of the incident | **Open** |

### IR-06 – Analisi statistica interrotta senza righe valide (TC-97)

| Campo | Valore |
|---|---|
| Timing information | Rilevato nell'Esecuzione 1 (2026-12-05, 11:51:59–11:53:26); comportamento osservato nell'Esecuzione 2 (11:53:32–11:54:02). Commit `fd0bd20` |
| Originator | Manuel (gruppo di progetto ISTA) |
| Context | Test item: `statistical_analysis/run_analysis_rq1.py` (C10), `main`. TC-97 (TM-11, CI-132), metodo `tests/unit/test_run_analysis_rq1.py::test_csv_senza_righe_valide_non_va_in_crash`. Precondizioni PRE-base; cartella dei risultati reindirizzata in una cartella temporanea. Ambiente di §0.7. Anomalia [R2] A-09; rischio [R3] R12 |
| Description of the incident | **Input:** nella cartella dei risultati solo `results_adult.csv` con una riga (DS-09) con `symptom_percent_change` = +∞; `main()`. **Expected results** ([R2] TC-97, AS-oss): l'analisi termina senza eccezioni non gestite, come nel caso senza dati (TC-92). **Actual results:** dopo aver stampato "Found 1 files: ['results_adult.csv']" e "Aggregated results saved to: …\results.csv", `main()` termina con l'eccezione non gestita `KeyError: 'Is_High_Risk'` in `src/statistical_analysis/run_analysis_rq1.py:98` (`final_df[final_df['Is_High_Risk']]` su un DataFrame vuoto, perché l'unica riga è scartata come infinita). **Riproduzione:** `.venv\Scripts\python -m pytest -v --runxfail "tests/unit/test_run_analysis_rq1.py::test_csv_senza_righe_valide_non_va_in_crash"` |
| Originator's assessment of severity | **Media**: il programma si interrompe, ma solo quando nessuna riga è utilizzabile; nell'uso normale (TC-108) l'analisi termina |
| Originator's assessment of priority | **Bassa**: nessuna correzione proposta finora |
| Risk | Su un insieme di risultati senza righe valide l'utente riceve un traceback invece di un messaggio. Il file `results.csv` viene comunque scritto prima dell'errore |
| Status of the incident | **Open** |

### IR-07 – Dataset trasformati esportati fuori dalla cartella del dataset (TC-102)

| Campo | Valore |
|---|---|
| Timing information | Rilevato nell'Esecuzione 1 (2026-12-05, 11:51:59–11:53:26); comportamento osservato nell'Esecuzione 2 (11:53:32–11:54:02). Commit `fd0bd20` |
| Originator | Manuel (gruppo di progetto ISTA) |
| Context | Test item: `src/main.py` (C1) con `utils/file_utils.py` (C9), eseguito per intero (livello di sistema). TC-102 (TM-12, CI-138), metodo `tests/golden/test_golden_main.py::test_dataset_trasformati_esportati`. Precondizioni PRE-base; copia di `src/main.py` in una cartella temporanea con `data/` e `results/` ([R2] §2.3, TM-12). Ambiente di §0.7. Anomalia [R2] A-10; rischio [R3] R4; decisione [R2] PA-04 |
| Description of the incident | **Input:** DS-04 come `data/adult.csv`; risposte a `input()`: "adult.csv", "income", "1". **Expected results** ([R2] TC-102, S – REQ-03, REQ-19, REQ-29, REQ-30): una cartella per ciascuna delle 6 feature mutate in `results/adult/feature_<feature>_<timestamp>/`, con in tutto 16 file `transformed_adult_<feature>_<operatore>.csv`. **Actual results:** al termine dell'esecuzione la cartella `results/adult/` non esiste (`AssertionError: assert False`, `is_dir()` su `…\results\adult`). Il metodo si ferma alla prima verifica: il numero di cartelle e di file non è stato osservato in questa esecuzione. **Riproduzione:** `.venv\Scripts\python -m pytest -v --runxfail "tests/golden/test_golden_main.py::test_dataset_trasformati_esportati"` |
| Originator's assessment of severity | **Bassa**: riguarda l'organizzazione dei file, non il loro contenuto ([R2] PA-04) |
| Originator's assessment of priority | **Alta**: la correzione del codice è decisa ([R2] PA-04) ed è prevista dalla CR1 ([R4] CR1 §4) |
| Risk | Gli output non seguono la struttura documentata nel README e i risultati versionati non sono rigenerabili così come sono ([R3] R4). Con la CR1 TC-102 dovrebbe diventare passed: il marcatore `xfail(strict=True)` segnalerà il successo inatteso |
| Status of the incident | **Open** – correzione pianificata nella CR1 |

### IR-08 – Uso di un'API di pandas deprecata (evento EV-04)

| Campo | Valore |
|---|---|
| Timing information | Durante l'Esecuzione 1 (2026-12-05, 11:51:59–11:53:26) e l'Esecuzione 2 (11:53:32–11:54:02). Commit `fd0bd20` |
| Originator | Manuel (gruppo di progetto ISTA) |
| Context | Test item: `data/preprocessor.py` (C3), `DataPreprocessor.identify_feature_types`, che `clean_data_only` richiama (`src/data/preprocessor.py:279`). Avvisi emessi durante i test di `tests/golden/test_golden_main.py`, `tests/sistema/test_main_input.py` e `tests/unit/test_preprocessor.py`. Ambiente di §0.7, in particolare pandas 3.1.1. Rischio [R3] R12 |
| Description of the incident | **Osservato:** 72 avvisi nell'Esecuzione 1 e 4 nell'Esecuzione 2, tutti `Pandas4Warning` su `src/data/preprocessor.py:77` (`elif pd.api.types.is_categorical_dtype(df[col]) or df[col].dtype == 'object':`) con il messaggio "is_categorical_dtype is deprecated and will be removed in a future version. Use isinstance(dtype, pd.CategoricalDtype) instead". Nessun test fallisce per questo motivo. **Riproduzione:** il comando dell'Esecuzione 1 (§2.1); gli avvisi compaiono nella sezione "warnings summary" dell'output |
| Originator's assessment of severity | **Bassa**: oggi nessun effetto sui valori prodotti |
| Originator's assessment of priority | **Alta**: la sostituzione di `is_categorical_dtype` è inclusa nella CR1 ([R4] CR1, interventi su C3) |
| Risk | Con una versione di pandas che rimuove la funzione, la pulizia usata da `main.py` (`clean_data_only`) solleverebbe un'eccezione e bloccherebbe il flusso principale. Fino ad allora gli avvisi vanno confrontati tra un'esecuzione e l'altra: dopo la CR1 devono scomparire |
| Status of the incident | **Open** – correzione pianificata nella CR1 |

---

## 4. Riepilogo

### 4.1 Test case

| Test model | TC specificati | Eseguiti | Passed | Failed | Non eseguiti |
|---|---|---|---|---|---|
| TM-01 – Importabilità dei moduli | 1 | 1 | 1 | 0 | 0 |
| TM-02 – Caricamento del dataset | 3 | 3 | 3 | 0 | 0 |
| TM-03 – Pulizia del dataset | 18 | 18 | 18 | 0 | 0 |
| TM-04 – Metriche di distribuzione | 5 | 5 | 5 | 0 | 0 |
| TM-05 – Inferenza dei gruppi | 10 | 10 | 10 | 0 | 0 |
| TM-06 – Calcolo dei sintomi di una feature | 12 | 12 | 11 | 1 | 0 |
| TM-07 – Selezione degli operatori applicabili | 3 | 3 | 3 | 0 | 0 |
| TM-08 – Operatori di mutazione | 25 | 25 | 22 | 3 | 0 |
| TM-09 – Export dei risultati | 12 | 12 | 12 | 0 | 0 |
| TM-10 – Cartelle dei dataset trasformati | 2 | 2 | 2 | 0 | 0 |
| TM-11 – Analisi statistica RQ1 | 10 | 10 | 8 | 2 | 0 |
| TM-12 – Scenari end-to-end | 8 | 8 | 7 | 1 | 0 |
| **Totale** | **109** | **109** | **102** | **7** | **0** |

Test case failed: TC-45, TC-59, TC-60, TC-63, TC-95, TC-97, TC-102. Sono tutti e soli i test case che [R2]
segnala con un'anomalia aperta (⚠), e corrispondono agli incident report IR-01…IR-07. Nessun test case è
fallito per un motivo diverso da quelli già previsti dalla specifica. I TC con una limitazione accettata
([R2] §5.1.2: TC-14, TC-44, TC-52, TC-85, TC-101, TC-109) sono passed, perché il loro risultato atteso è il
comportamento attuale.

A livello dello strumento l'Esecuzione 1 ha eseguito 162 istanze: 154 passed e 8 xfailed. Le 156 istanze
associate ai 109 TC (molti TC sono implementati da metodi parametrizzati o da più metodi, [R2] §4.2) hanno
dato 149 passed e 7 xfailed; le altre 6 istanze non implementano TC di [R2].

### 4.2 Copertura misurata

Coverage di istruzioni e rami (`--cov=src --cov-branch`) dell'Esecuzione 1, da `pytest_suite.txt` e
`coverage.json`:

| Modulo | Stmts | Miss | Branch | BrPart | Cover |
|---|---|---|---|---|---|
| `src/analysis/symptom_calculator.py` | 135 | 7 | 42 | 3 | 94% |
| `src/data/loader.py` | 11 | 0 | 2 | 0 | 100% |
| `src/data/preprocessor.py` | 119 | 38 | 38 | 1 | 69% |
| `src/main.py` | 143 | 143 | 50 | 0 | 0% |
| `src/mutation/mutation_operator.py` | 175 | 2 | 82 | 5 | 97% |
| `src/statistical_analysis/run_analysis_rq1.py` | 95 | 1 | 24 | 3 | 97% |
| `src/utils/analysis_helpers.py` | 36 | 30 | 10 | 0 | 17% |
| `src/utils/file_utils.py` | 38 | 30 | 12 | 0 | 16% |
| `src/utils/result_handlers.py` | 44 | 14 | 18 | 0 | 68% |
| **Totale** | **796** | **265** | **278** | **12** | **66%** |

Le righe non coperte di ciascun modulo sono elencate nella colonna "Missing" di `pytest_suite.txt`.
`src/main.py` risulta 0% perché i test di sistema (TC-101…TC-107) ne eseguono una copia in una cartella
temporanea ([R2] TM-12), che lo strumento non associa al file di `src/`: è un limite della misura, non
un'assenza di test.

### 4.3 Uso come baseline

Dopo ogni Change Request la suite va rieseguita con gli stessi comandi (§2.1) e nello stesso ambiente
(§0.7), poi confrontata con questo documento:
- un TC passed qui che risulta failed è una **regressione** introdotta dalla modifica;
- un TC failed qui (IR-01…IR-07) che risulta passed indica che il difetto preesistente è stato corretto.
  Il marcatore `xfail(strict=True)` lo segnala come fallimento ("XPASS(strict)"): il test va aggiornato,
  insieme a [R2] e allo stato dell'incident report;
- gli avvisi di IR-08 devono scomparire dopo la CR1;
- TC-27 e TC-76 usano input generati da hypothesis, diversi a ogni esecuzione ([R2] §1.1): un loro
  fallimento indica un difetto reale, e l'input riportato da hypothesis va registrato.
