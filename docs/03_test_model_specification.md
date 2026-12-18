# FADE – Test Model Specification

> Strategia comune (§1.1) · Test model TM-01…TM-12 (§1.2–§1.13).
> Coverage item, test case, traceability matrix e anomalie sono nella Test Case Specification [R8].
>
> Documento redatto secondo la ISO/IEC/IEEE 29119-3:2021 (sezioni 5.2, 8.2).
> Le sezioni e i campi dello standard sono indicati con il loro nome inglese.

---

## 0. Informazioni comuni (5.2)

### 0.1 Unique identifier

`FADE-TMS-01`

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

Fino alla v0.5 il contenuto di questo documento era la Parte I della Test Specification `FADE-TS-01`, ora
Test Case Specification [R8]: le versioni precedenti sono descritte nella cronologia di [R8] (§0.4).

| Versione | Data | Autore | Descrizione |
|---|---|---|---|
| 0.6 | 2026-12-17 | Manuel Giordano | Prima versione come documento separato: riceve la Parte I della Test Specification v0.5 (strategia comune e test model), senza modifiche al contenuto. La numerazione delle sezioni (§1) non cambia; i rimandi alle sezioni rimaste nella Test Case Specification indicano [R8] |

### 0.5 Status

**Draft** (v0.6).

### 0.6 Introduction

Il documento specifica i **test model** (8.2) di **FADE** (*Fairness Assessment under Dataset Evolution*),
il sistema esistente su cui il gruppo applicherà tre Change Request (CR1–CR3, [R5]). Ogni test model
descrive un aspetto del test item da verificare, con il suo obiettivo, la priorità, l'estratto di strategia
(livello, tecnica, criterio di copertura) e la tracciabilità verso i requisiti.

I test model si ricavano dalla test basis ([R8] §0.10) e sono la base da cui la Test Case Specification [R8]
ricava i test coverage item (§2.2) e i test case (§2.3). I due documenti formano insieme la **test
specification** (3.23). Il glossario ([R8] §0.9) e le convenzioni ([R8] §0.11, in particolare la scala di
priorità) sono quelli di [R8].

### 0.7 Scope

Il test item, i livelli di test e le funzionalità escluse sono quelli di [R8] §0.7.

#### Tailored conformance (4.1.3)

Il documento dichiara una conformità *tailored* alla ISO/IEC/IEEE 29119-3:2021.

| Documento dello standard | Stato | Motivazione |
|---|---|---|
| Test model specification (8.2) | **Prodotto** (§1) | |
| Test case specification (8.3), test traceability matrix (3.26) | Non prodotti in questo documento | Sono in [R8] (§2 e §4) |
| Altri documenti di test | Non prodotti in questo documento | Vedi il tailored conformance di [R8] (§0.7) |

### 0.8 References

| ID | Riferimento |
|---|---|
| [R1] | ISO/IEC/IEEE 29119-3:2021, *Software and systems engineering – Software testing – Part 3: Test documentation* |
| [R2] | ISO/IEC/IEEE 29119-4:2021, *Software and systems engineering – Software testing – Part 4: Test techniques* (nomi delle tecniche) |
| [R3] | `README.md` del progetto FADE (commit `33a9dd3`, invariato sul branch `Management`) |
| [R4] | `docs/01_reverse_engineering.md` – architettura, comportamento, rischi R1–R12 |
| [R5] | `docs/change-requests/00_panoramica.md` e CR1–CR3 |
| [R6] | Codice sorgente `src/` (docstring e commenti) e `src/config/dataset_config.json` |
| [R7] | Dati versionati usati come oracolo: `results/*.csv` (risultati pubblicati dagli autori), `tests/golden/` (campione e riferimento) |
| [R8] | `docs/03_test_case_specification.md` – Test Case Specification FADE-TCS-01: test basis (§0.10), glossario (§0.9), convenzioni (§0.11), precondizioni e dati di test (§2.1), coverage item (§2.2), test case (§2.3), traceability matrix (§4), anomalie (§5) |

---
## 1. Test model specification (8.2)

### 1.1 Estratto di strategia comune a tutti i test model

Non esiste un test plan. Il *test strategy extract* di ogni test model parte da questi elementi comuni,
ricavati da [R5] §4 (attività preliminare: test di caratterizzazione):

| Elemento | Contenuto |
|---|---|
| Obiettivo | Fissare il comportamento richiesto del sistema prima delle CR1–CR3, in modo da rilevare ogni regressione introdotta dalle modifiche |
| Progettazione | Black-box, dai requisiti di [R8] §0.10, con una sola tecnica dichiarata per ogni test model ([R2]) |
| Oracolo | La specifica (REQ-xx). Dove la specifica non dice nulla: comportamento osservato, dichiarato (AS-oss). I difetti sono segnalati ([R8] §5), non fissati come attesi, salvo le limitazioni che il gruppo ha deciso di conservare (AS-dec) |
| Casualità | Il sistema non ha un seed ([R4] rischio R2): i generatori casuali sono fissati dall'esterno (PRE-02). Per gli operatori casuali si verificano proprietà (limiti, conteggi, invarianti) invece di valori esatti. **Eccezione: TC-27 e TC-76** sono test basati su proprietà, con input generati dalla libreria hypothesis. hypothesis usa un proprio generatore, non fissato da PRE-02: a ogni esecuzione prova esempi diversi (circa 100) e ripropone per primi quelli che in passato hanno fatto fallire il test, conservati nella cartella locale `.hypothesis/`. Non sono resi ripetibili per scelta: la proprietà deve valere per ogni input, quindi su un codice corretto l'esito non cambia e il numero di test resta lo stesso; un fallimento che compare in una sola esecuzione indica un difetto reale, e l'input che lo provoca, riportato da hypothesis, va registrato |
| Automazione | pytest, con i dati di test di [R8] §2.1.2 |
| Criterio di completamento | Ogni test coverage item del test model è esercitato da almeno un test case |
| Limite noto | L'oracolo del golden master (TC-101) dipende dall'ordine in cui il codice consuma il generatore casuale: CR1 e CR2 lo cambieranno e il riferimento andrà rigenerato una volta, in modo controllato ([R5] §4) |

### 1.2 TM-01 – Importabilità dei moduli

| Campo | Valore |
|---|---|
| Unique identifier | TM-01 |
| Objective | Verificare che tutti i moduli del sistema si importino con le dipendenze dichiarate, prima di ogni altro test |
| Priority | Alta |
| Test strategy extract | Livello di sistema (verifica di installazione). Tecnica: test basato sui requisiti, un coverage item per ogni modulo dell'architettura documentata. Criterio: 100% dei moduli |
| Test model | Elenco dei moduli di [R3] *Architecture*: `data.loader`, `data.preprocessor`, `analysis.symptom_calculator`, `mutation.mutation_operator`, `utils.analysis_helpers`, `utils.file_utils`, `utils.result_handlers`, `statistical_analysis.run_analysis_rq1`. `main.py` è escluso: è uno script, esercitato dagli scenari di TM-12 |
| Traceability | REQ-01 |

### 1.3 TM-02 – Caricamento del dataset (C2)

| Campo | Valore |
|---|---|
| Unique identifier | TM-02 |
| Objective | Verificare il caricamento di un CSV e la segnalazione dei file non caricabili |
| Priority | Bassa |
| Test strategy extract | Livello di unità. Tecnica: partizione in classi di equivalenza (valide e non valide) sull'input. Criterio: ogni classe almeno una volta |
| Test model | Vedi tabella sotto |
| Traceability | REQ-02 |

| Input | Classe | Tipo |
|---|---|---|
| Percorso del file | EC-02.1 file esistente con contenuto CSV valido | Valida |
| | EC-02.2 file inesistente | Non valida |
| | EC-02.3 file esistente non interpretabile come CSV (vuoto) | Non valida |

### 1.4 TM-03 – Pulizia del dataset (C3)

| Campo | Valore |
|---|---|
| Unique identifier | TM-03 |
| Objective | Verificare esclusione delle feature configurate, rimozione dei valori mancanti e assenza di trasformazioni non richieste |
| Priority | Media |
| Test strategy extract | Livello di unità (`clean_data_only` e i metodi che usa: `_load_config`, `drop_ignored_features`, `handle_missing_values`). Tecnica: partizione in classi di equivalenza per ciascuna condizione di input, più le proprietà dell'uscita verificate su una classe valida. Criterio: ogni classe almeno una volta; le classi non valide una alla volta. Si aggiunge una classe per ciascuno dei 4 dataset reali, perché la pulizia determina le righe su cui lavora tutto il sistema |
| Test model | Vedi tabella sotto |
| Traceability | REQ-03, REQ-04, REQ-05, REQ-06 |

| Condizione | Classe | Tipo |
|---|---|---|
| File di configurazione | EC-03.1 presente e leggibile | Valida |
| | EC-03.2 assente o illeggibile | Valida (ripiego sui valori di default) |
| Nome del dataset | EC-03.3 non indicato (`None`) | Valida |
| | EC-03.4 configurato, tutte le feature da escludere presenti | Valida |
| | EC-03.5 configurato, feature da escludere in parte assenti | Valida |
| | EC-03.6 non configurato | Valida |
| Valori mancanti | EC-03.7 nessuno | Valida |
| | EC-03.8 `?` | Valida |
| | EC-03.9 NaN / `None` | Valida |
| | EC-03.10 più celle mancanti nella stessa riga | Valida |
| | EC-03.11 `?` in una colonna altrimenti numerica | Valida |
| | EC-03.12 tutte le righe con almeno un mancante | Non valida |
| Input | EC-03.13 DataFrame vuoto | Non valida |
| | EC-03.14 oggetto che non è un DataFrame | Non valida |
| Proprietà dell'uscita | EC-03.15 il DataFrame di input non è modificato | – |
| | EC-03.16 nessun one-hot encoding (colonne invariate) | – |
| | EC-03.17 le statistiche di pulizia sono azzerate a ogni chiamata | – |
| Dataset reali | EC-03.18 `adult.csv`, `bank.csv`, `compas.csv`, `diabetic.csv` | Valida |

### 1.5 TM-04 – Metriche di distribuzione (C5)

| Campo | Valore |
|---|---|
| Unique identifier | TM-04 |
| Objective | Verificare i valori di Gini Index, Shannon Entropy, Simpson Diversity e Imbalance Ratio e i loro intervalli documentati |
| Priority | Alta |
| Test strategy extract | Livello di unità (le 4 funzioni di modulo). Tecnica: classi di equivalenza sulla forma della distribuzione, con analisi dei valori limite (0 elementi, 1 categoria); proprietà degli intervalli verificate su input generati. Criterio: ogni classe per ciascuna delle 4 metriche, più la proprietà di intervallo di ciascuna metrica |
| Test model | Vedi tabella sotto |
| Traceability | REQ-08, REQ-09, REQ-10, REQ-11 |

| Input | Classe | Nota |
|---|---|---|
| Serie di valori categorici | D0 vuota | Limite inferiore: 0 elementi |
| | D1 una sola categoria | Limite: S = 1 |
| | D2 S ≥ 2 categorie con frequenze uguali | |
| | D3 S ≥ 2 categorie con frequenze diverse | |
| Uscita | Intervalli: Gini ∈ [0, 1); Shannon ∈ [0, ln S]; Simpson ∈ [1/S, 1]; Imbalance Ratio ∈ (0, 1] | Per serie non vuote |

### 1.6 TM-05 – Inferenza dei gruppi (C5)

| Campo | Valore |
|---|---|
| Unique identifier | TM-05 |
| Objective | Verificare la scelta dei gruppi privilegiato e non privilegiato per ogni combinazione di condizioni |
| Priority | Alta |
| Test strategy extract | Livello di unità (`infer_group_conditions`). Tecnica: tabella di decisione, più analisi dei valori limite sulla soglia dei 20 valori distinti. Criterio: ogni regola della tabella e ciascuno dei due valori limite |
| Test model | Tabella di decisione sotto |
| Traceability | REQ-15, REQ-16 |

| Condizione | R1 | R2 | R3 | R4 | R5 | R6 | R7 |
|---|---|---|---|---|---|---|---|
| C1 la feature esiste | F | T | T | T | T | T | T |
| C2 numerica con > 20 valori distinti | – | T | T | T | F | F | F |
| C3 entrambe le metà (≤ mediana, > mediana) non vuote | – | F | T | T | – | – | – |
| C4 tasso positivo della metà ≤ mediana < tasso della metà > mediana | – | – | T | F | – | – | – |
| C5 esistono categorie con tasso positivo diverso | – | – | – | – | T | T | F |
| C6 il tasso minimo o massimo è condiviso da più categorie | – | – | – | – | F | T | – |
| **Azione** | errore | nessun gruppo | U = ≤ mediana, P = > mediana | U = > mediana, P = ≤ mediana | U = categoria a tasso minimo, P = a tasso massimo | come R5, tra pari merito la prima in ordine | nessun gruppo |

U = condizione del gruppo non privilegiato, P = del privilegiato. "Nessun gruppo" = `(None, None)`.
Valori limite su C2: feature numerica con esattamente 20 valori distinti (C2 = F) e con 21 (C2 = T).
R5 si applica anche alle feature numeriche con ≤ 20 valori distinti ("categorical/discrete", [R3]).

### 1.7 TM-06 – Calcolo dei sintomi di una feature (C5)

| Campo | Valore |
|---|---|
| Unique identifier | TM-06 |
| Objective | Verificare l'insieme e i valori dei 13 sintomi al variare del tipo di feature e di target, e la validazione dell'input |
| Priority | Alta |
| Test strategy extract | Livello di unità (`SymptomCalculator`). Tecnica: classi di equivalenza su feature analizzata, target e input del costruttore, più valore limite sul denominatore delle metriche di sbilanciamento (tasso positivo globale = 0). Criterio: ogni classe almeno una volta |
| Test model | Vedi tabella sotto |
| Traceability | REQ-07, REQ-08…REQ-14, REQ-16, REQ-17, REQ-18 |

| Condizione | Classe | Tipo |
|---|---|---|
| Feature analizzata | F1 categorica binaria | Valida |
| | F2 categorica con più di 2 categorie | Valida |
| | F3 numerica | Valida |
| | F4 senza gruppi inferibili | Valida |
| Target | T1 binario 0/1 | Valida |
| | T2 numerico con > 20 valori distinti | Valida |
| | T3 binario con tasso positivo globale = 0 | Valida (valore limite del denominatore) |
| | T4 etichetta positiva diversa da 1 | Valida |
| Costruttore | K1 input che non è un DataFrame | Non valida |
| | K2 target non presente | Non valida |
| | K3 input valido | Valida |
| Proprietà | insieme dei nomi dei sintomi; ripetibilità della Mutual Information a seed fissato | – |

### 1.8 TM-07 – Selezione degli operatori applicabili (C7)

| Campo | Valore |
|---|---|
| Unique identifier | TM-07 |
| Objective | Verificare che a ogni tipo di feature siano associati gli operatori previsti e applicabili |
| Priority | Alta |
| Test strategy extract | Livello di unità (`get_applicable_operators`). Tecnica: classi di equivalenza sul tipo della colonna. Criterio: ogni classe almeno una volta |
| Test model | Classi: E1 numerica (intera); E2 testuale; E3 booleana (binaria, ma considerata numerica da pandas) |
| Traceability | REQ-19 |

### 1.9 TM-08 – Operatori di mutazione (C6)

| Campo | Valore |
|---|---|
| Unique identifier | TM-08 |
| Objective | Verificare che ogni operatore rispetti i limiti documentati, non abbia effetti collaterali e rifiuti gli input non validi |
| Priority | Alta |
| Test strategy extract | Livello di unità (`MutationOperator`). Tecnica: category partition. Le scelte `[error]` sono provate una volta per operatore, le scelte `[single]` una volta sola. Gli operatori sono casuali: l'oracolo verifica proprietà (conteggi, limiti, tipo, invarianti). Criterio: tutti i frame di test elencati in [R8] §2.2 |
| Test model | Categorie e scelte sotto |
| Traceability | REQ-20…REQ-26 |

| Categoria | Scelte |
|---|---|
| Operatore | O1 `increment_decrement_feature` · O2 `scale_values` · O3 `category_flip` · O4 `replace_synonyms` · O5 `add_noise` |
| Colonna | K1 esistente e di tipo adatto · K2 inesistente `[error]` · K3 di tipo non adatto `[error]` (O1, O2: colonna testuale; O3: una sola categoria) |
| Tipo numerico `[if O1 o O2]` | N1 reale · N2 intero |
| Percentuale di righe `[if O1, O2, O4, O5]` | P1 interna a (0, 100) · P2 = 0 `[single]` · P3 < 0 `[error]` · P4 > 100 `[error]` |
| Percentuale di parole `[if O4]` | W1 in [0, 100] · W2 fuori da [0, 100] `[error]` |
| Contenuto `[if O4]` | T1 parole con sinonimi WordNet · T2 parola senza sinonimi `[single]` · T3 valori mancanti `[single]` |
| Valori distinti `[if O5]` | V1 ≤ 45 (modalità categorica) · V2 esattamente 45 `[single]` (valore limite) · V3 > 45 (testo libero) · V4 valori di 1 carattere `[single]` |
| Generatori casuali | G1 stesso seed in due esecuzioni |

Proprietà verificate dall'oracolo: DataFrame di partenza invariato; modificata solo la colonna indicata;
righe modificate ≤ percentuale; scostamento ≤ 5% del range (O1); fattore in [0,8; 1,2] (O2); tipo intero
conservato (O1, O2); valori ⊆ categorie esistenti (O3); sostituzioni con sinonimi WordNet (O4); stessa
mutazione per categoria (O5, modalità categorica); riepilogo a console.

### 1.10 TM-09 – Export dei risultati (C8)

| Campo | Valore |
|---|---|
| Unique identifier | TM-09 |
| Objective | Verificare il contratto del CSV dei risultati: schema, nome del file, contenuto delle righe, casi limite |
| Priority | Alta |
| Test strategy extract | Livello di unità (`export_streamlined_results`). Tecnica: classi di equivalenza sui valori dei sintomi, sulla lista dei risultati e sulla cartella di destinazione, con valore limite sul denominatore della variazione percentuale (pre = 0). Criterio: ogni classe almeno una volta |
| Test model | Vedi tabella sotto |
| Traceability | REQ-27, REQ-28 |

| Condizione | Classe |
|---|---|
| Coppia (pre, post) di un sintomo | X1 entrambi numerici con pre ≠ 0 · X2 entrambi `None` · X3 solo pre presente · X4 pre = 0 e post ≠ 0 (valore limite) · X5 pre = 0 e post = 0 (valore limite) |
| Lista dei risultati | L1 con almeno un valore esportabile · L2 vuota · L3 con soli valori `None` |
| Cartella `results/` | Y1 esistente · Y2 mancante |
| Proprietà dell'uscita | schema delle colonne; nome del file; metadati copiati; `is_sensitive` |

### 1.11 TM-10 – Cartelle dei dataset trasformati (C9)

| Campo | Valore |
|---|---|
| Unique identifier | TM-10 |
| Objective | Verificare la creazione della cartella di una feature |
| Priority | Bassa |
| Test strategy extract | Livello di unità (`create_feature_directory_structure`). Tecnica: classi di equivalenza sullo stato della cartella. Criterio: ogni classe |
| Test model | Classi: Z1 cartella non ancora esistente; Z2 cartella già esistente |
| Traceability | REQ-29 |

### 1.12 TM-11 – Analisi statistica RQ1 (C10)

| Campo | Valore |
|---|---|
| Unique identifier | TM-11 |
| Objective | Verificare aggregazione dei risultati, calcolo del CFS e analisi di sensibilità al variare dello stato della cartella dei risultati e del suo contenuto |
| Priority | Media |
| Test strategy extract | Livello di unità (`aggregate_results`, `main` con cartella dei risultati reindirizzata). Tecnica: category partition. Criterio: tutti i frame di test elencati in [R8] §2.2 |
| Test model | Categorie e scelte sotto |
| Traceability | REQ-33, REQ-34, REQ-35 |

| Categoria | Scelte |
|---|---|
| File `results_*.csv` | F0 nessuno · F1 uno o più, di dataset diversi · F2 baseline e nuova esecuzione dello stesso dataset |
| `results.csv` già presente | E0 no · E1 sì `[if F0]` · E2 sì, prodotto da un'aggregazione precedente `[if F1]` |
| Contenuto | C1 righe valide · C2 alcune variazioni percentuali infinite · C3 nessuna riga valida `[error]` |
| Distribuzione del CFS | D1 almeno 5 esperimenti con CFS distinti (soglia dell'80° percentile) |
| Andamento di un sintomo | S1 sempre in aumento · S2 invariato |

### 1.13 TM-12 – Scenari end-to-end (sistema)

| Campo | Valore |
|---|---|
| Unique identifier | TM-12 |
| Objective | Verificare i due programmi eseguiti per intero: flusso principale, flussi alternativi di input e riproduzione dei risultati pubblicati |
| Priority | Alta |
| Test strategy extract | Livello di sistema. Tecnica: scenario testing (flusso principale e alternativi). L'oracolo del contenuto dei risultati è un riferimento salvato (golden master, AS-rif); le altre verifiche derivano dai requisiti. Criterio: ogni scenario, e per S1 ogni uscita prevista da REQ-30 |
| Test model | Scenari sotto |
| Traceability | REQ-03, REQ-19, REQ-27, REQ-29, REQ-30, REQ-31, REQ-32, REQ-33, REQ-34, REQ-35 |

| Scenario | Passi |
|---|---|
| S1 flusso principale di `main.py` | 1. l'utente indica il file; 2. caricamento e pulizia; 3. l'utente indica target ed etichetta positiva; 4. baseline delle feature ≠ target; 5. per ogni feature, ogni operatore applicabile, ricalcolo dei sintomi di tutte le feature, report a console; 6. export dei risultati e dei dataset trasformati ([R3] *Workflow*) |
| S1-A1 | Al passo 1 il file non esiste |
| S1-A2 | Al passo 3 il target non è una colonna del dataset |
| S1-A3 | Al passo 3 l'etichetta positiva non è un intero |
| S2 analisi RQ1 sui risultati pubblicati | Esecuzione di `run_analysis_rq1` sui file `results_*.csv` pubblicati dagli autori |
