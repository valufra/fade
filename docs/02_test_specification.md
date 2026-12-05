# FADE – Test Specification

> Parte I – Test Model Specification (§1) · Parte II – Test Case Specification (§2)
>
> Documento redatto secondo la ISO/IEC/IEEE 29119-3:2021 (sezioni 5.2, 8.2, 8.3).
> Le sezioni e i campi dello standard sono indicati con il loro nome inglese.

---

## 0. Informazioni comuni (5.2)

### 0.1 Unique identifier

`FADE-TS-01`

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

| Versione | Data | Autore          | Descrizione |
|---|---|-----------------|---|
| 0.1 | 2026-12-04 | Manuel Giordano | Prima stesura: test basis, test model, test coverage item, test case, traceability matrix, in un unico documento di Test Specification |
| 0.2 | 2026-12-05 | Manuel Giordano | Decisioni del gruppo sui punti aperti PA-01…PA-07: introdotta la fonte AS-dec e lo stato delle anomalie (aperta / accettata); TM-09 separa i casi pre = 0 con post ≠ 0 e con post = 0 (nuovi CI-145 e TC-109); aggiornati TC-14, TC-44, TC-52, TC-85, TC-101, TC-102 e §5. File rinominato in `02_test_specification.md` |
| 0.3 | 2026-12-05 | Manuel Giordano | Traceability matrix (§4.2) completata: ogni test case ha almeno un metodo pytest; i test case con anomalia aperta sono implementati con `xfail(strict=True)`. TC-59: percentuale portata da 20 a 50 (sempre classe P1), perché con il 20% l'anomalia A-03 non è osservabile |
| 0.4 | 2026-12-05 | Manuel Giordano | Strategia comune (§1.1): dichiarata l'eccezione alla ripetibilità per TC-27 e TC-76 (input generati da hypothesis), richiamata anche in TC-27, TC-76 e nel tailored conformance; corretto il rimando alla precondizione sui generatori casuali (PRE-02, non PRE-03) |
| 0.5 | 2026-12-05 | Manuel Giordano | Test item (§0.7) e [R3] identificati con il commit `33a9dd3`, l'unico che ha modificato `src/` e `README.md`, invece di `b20a155`, che era solo l'ultimo commit al momento della prima stesura |

### 0.5 Status

**Draft** (v0.5). I punti aperti di §5.2 sono stati decisi dal gruppo; restano da implementare le correzioni previste dalla CR1.

### 0.6 Introduction

Il documento specifica i test di **FADE** (*Fairness Assessment under Dataset Evolution*), un sistema
esistente su cui il gruppo applicherà tre Change Request (CR1–CR3, [R5]). Prima di modificarlo serve una
rete di test di regressione che descriva il comportamento richiesto del sistema attuale.

I test sono progettati **in avanti**: dalla test basis (§0.10) si ricavano i test model (§1), dai test model i
test coverage item (§2.2), dai coverage item i test case (§2.3). Solo alla fine la traceability matrix (§4)
associa ogni test case al metodo pytest che lo implementa. Le parti del sistema per cui la specifica non
dice nulla sono coperte con risultati attesi presi dal comportamento osservato, dichiarati come
*another source* (3.2) secondo l'approccio del *characterization testing*. I comportamenti osservati che
contraddicono la specifica sono segnalati come anomalie (§5) e **non** sono fissati come risultati attesi.
Fa eccezione un piccolo insieme di **limitazioni accettate**: il gruppo ha deciso di conservarle durante il
refactoring (§5.2), quindi il loro risultato atteso è il comportamento attuale, dichiarato come *another
source* (AS-dec) e accompagnato da una possibile soluzione (§5.1).

Il documento è la **test specification** (3.23) del test item. Riunisce la Test Model Specification
(Parte I, §1) e la Test Case Specification (Parte II, §2), con la traceability matrix (§4).

### 0.7 Scope

| Aspetto | Contenuto |
|---|---|
| Test item | FADE, codice di `src/` al commit iniziale `33a9dd3`. Sul branch `Management` il codice non è stato modificato: i commit successivi aggiungono solo documentazione, la suite di test e gli script di supporto |
| Livelli di test | **Unità**: moduli `loader`, `preprocessor`, `symptom_calculator`, `mutation_operator`, `analysis_helpers`, `file_utils`, `result_handlers`, `run_analysis_rq1` (componenti C2, C3, C5–C10 di [R4]). **Sistema**: i due programmi, `src/main.py` (C1) e `src/statistical_analysis/run_analysis_rq1.py` (C10), eseguiti per intero, più la verifica di installazione (importabilità dei moduli) |
| Livello non coperto | Integrazione: non è oggetto di questo documento |
| Funzionalità escluse | Codice non raggiungibile dagli entry point ([R4] §2.2, rischio R8): one-hot encoding e metodi `fit`/`transform`/`fit_transform`/`apply_temporary_encoding`/`get_preprocessing_summary` di `DataPreprocessor`; `get_user_defined_conditions`; `generate_comprehensive_final_dataset`; `export_transformed_datasets_hierarchical`. `DataPreprocessor.identify_feature_types`: viene eseguito, ma il suo risultato non è usato da nessun componente ([R4] §3.2), quindi non ha effetti osservabili. Il parametro `percentage` di `category_flip`: non fa parte dell'interfaccia documentata ([R6], docstring) e `main.py` non lo usa. La cartella `results/dataset-RQ2/`: nessun codice la produce ([R4] rischio R11). Prestazioni e consumo di memoria |

#### Tailored conformance (4.1.3)

Il documento dichiara una conformità *tailored* alla ISO/IEC/IEEE 29119-3:2021.

Lo standard descrive la Test model specification e la Test case specification come documenti distinti.
Qui sono **combinate in un unico documento**: condividono informazioni comuni, test basis, glossario e
convenzioni, e così la catena TM → CI → TC resta tracciabile in un solo documento.

| Documento dello standard | Stato | Motivazione |
|---|---|---|
| Test model specification (8.2) | **Prodotto** (Parte I, §1) | Combinato con la Test case specification |
| Test case specification (8.3) | **Prodotto** (Parte II, §2) | Combinato con la Test model specification |
| Test traceability matrix (3.26) | **Prodotta** (§4) | |
| Test procedure specification (8.4) | Omesso | I test case sono automatici e indipendenti: ognuno fissa i generatori casuali (salvo gli input generati di TC-27 e TC-76, §1.1) e usa una propria cartella temporanea, quindi l'ordine di esecuzione non influisce sugli esiti. Le condizioni comuni di esecuzione sono le precondizioni di §2.1.1, richiamate dai test case |
| Test data requirements, Test environment requirements | Omessi come documenti separati | I dati di test sono definiti in §2.1.2 e negli input dei test case; i requisiti d'ambiente sono le precondizioni di §2.1.1 |
| Organizational test policy, Organizational test practices, Test plan | Non prodotti in questo documento | Fuori dall'ambito della specifica. Per l'estratto di strategia si usa [R5] §4 (§1.1) |
| Test status report, Test completion report, Test execution log, readiness report, Incident report | Non prodotti in questo documento | Riguardano l'esecuzione e sono trattati nel report di esecuzione. Le anomalie di §5 non sono incident report: segnalano dove il comportamento osservato contraddice la specifica |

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

### 0.9 Glossary

| Termine | Significato |
|---|---|
| Sintomo | Una delle 13 metriche di bias calcolate per una feature ([R3] *Fairness Symptoms*) |
| Operatore di mutazione | Trasformazione casuale applicata a una feature ([R3] *Mutation Operators*) |
| Feature analizzata (*f*) / feature mutata (*m*) | La feature di cui si calcolano i sintomi / la feature a cui si applica l'operatore |
| Gruppo privilegiato / non privilegiato | Sottoinsiemi del dataset inferiti per una feature (REQ-15) |
| Baseline / post | Sintomi calcolati prima / dopo una mutazione |
| CFS | *Composite Fragility Score* ([R3] *Statistical Analysis*) |
| Golden master | Esecuzione completa confrontata con un output di riferimento salvato |
| Characterization testing | Approccio che usa il comportamento osservato del sistema come risultato atteso, per proteggerlo durante le modifiche |
| REQ-xx | Requisito ricavato dalla test basis (§0.10) |
| TM-xx, CI-xx, TC-xx | Test model, test coverage item, test case |
| A-xx | Anomalia: comportamento osservato che si discosta dalla specifica, aperta o accettata (§5.1) |
| PA-xx | Punto aperto che richiede una decisione del gruppo (§5.2) |
| PRE-xx, DS-xx | Precondizione comune (§2.1.1), dato di test (§2.1.2) |
| xfail | Marcatore pytest: il test è atteso fallire; con `strict=True` un successo inatteso è segnalato |

### 0.10 Test basis

FADE non ha un documento dei requisiti. La test basis (3.7) è costituita dalle descrizioni del
comportamento richiesto contenute in [R3], nelle docstring di [R6] e nel documento di reverse engineering
[R4], che descrive il comportamento ricostruito. Le frasi seguenti riformulano quelle descrizioni come
requisiti verificabili. Non aggiungono comportamento nuovo.

| ID | Requisito | Fonte |
|---|---|---|
| REQ-01 | Il sistema si installa con le dipendenze dichiarate ed è composto dai moduli elencati nell'architettura | [R3] *Installation*, *Architecture* |
| REQ-02 | Il sistema carica un dataset da un file CSV indicato dall'utente e lo rende disponibile come tabella | [R3] *Prerequisites*, *Architecture*; [R6] docstring di `load_dataset` |
| REQ-03 | Le feature elencate in `dataset_config.json` per un dataset (chiave = nome del file) sono escluse da analisi e mutazioni; un dataset non configurato usa la voce `default` | [R3] *Configuration*; [R4] §3.2 |
| REQ-04 | Il valore `?` è trattato come mancante; ogni riga con almeno un valore mancante è eliminata, senza imputazione | [R3] *Prerequisites*, *Architecture*, *Limitations*; [R6] docstring di `handle_missing_values` |
| REQ-05 | Se tutte le righe contengono valori mancanti, la pulizia segnala l'errore con `ValueError` | [R6] docstring di `handle_missing_values` (*Raises*) |
| REQ-06 | La pulizia usata dal programma esclude le feature e rimuove i mancanti **senza** one-hot encoding: le feature restano nel formato grezzo | [R6] docstring di `clean_data_only`; [R4] §3.2. *Nota:* [R3] *Architecture* cita un one-hot encoding "when needed": la descrizione è superata (PA-06) |
| REQ-07 | Per ogni feature sono calcolati esattamente 13 sintomi con nomi fissi: Gini Index, Shannon Entropy, Simpson Diversity, Imbalance Ratio, Kurtosis, Skewness, Mutual Information, Kendall Tau, Data Statistical Parity, Unprivileged Positive Probability, Privileged Positive Probability, Unprivileged Group Unbalance, Privileged Group Unbalance | [R3] *Fairness Symptoms*; [R5] §3 (vincolo 2) |
| REQ-08 | **Gini Index**: coefficiente di Gini della distribuzione delle frequenze delle categorie, G = Σᵢ Σⱼ \|xᵢ − xⱼ\| / (2 n² · media(x)); 0 = perfettamente bilanciata | [R3]; [R6] docstring di `calculate_gini_inequality` |
| REQ-09 | **Shannon Entropy**: entropia delle frequenze delle categorie | [R3] |
| REQ-10 | **Simpson Diversity**: λ = Σ pᵢ², con valori in [1/S, 1] (S = numero di categorie) | [R3]; [R6] docstring di `calculate_simpson_index` |
| REQ-11 | **Imbalance Ratio**: frequenza minima / frequenza massima, con valori in [0, 1] (1 = bilanciata) | [R3]; [R6] docstring di `calculate_imbalance_ratio` |
| REQ-12 | **Kurtosis** e **Skewness** sono calcolate solo per feature numeriche; per le altre il valore è `None` | [R3]; [R4] §3.4 |
| REQ-13 | **Mutual Information** tra feature e target, calcolata con scikit-learn: stimatore di classificazione per target con ≤ 20 valori distinti, di regressione per target numerici con > 20 valori | [R3]; [R4] §3.4 |
| REQ-14 | **Kendall Tau**: correlazione di rango tra feature numerica e target; solo feature numeriche | [R3] |
| REQ-15 | Inferenza dei gruppi: una feature numerica con più di 20 valori distinti è divisa alla mediana (≤ mediana / > mediana) e il gruppo con tasso positivo più basso è il non privilegiato; altrimenti la categoria con il tasso positivo minimo è il gruppo non privilegiato e quella con il tasso massimo il privilegiato | [R3] *Fairness Symptoms*; [R4] §3.4 |
| REQ-16 | Se i gruppi non sono inferibili (metà vuota, nessuna disparità), i sintomi di gruppo valgono `None` | [R3] *Limitations*; [R4] §3.4 |
| REQ-17 | Sintomi di gruppo: DSP = \|P(Y=1 \| U) − P(Y=1 \| P)\|; UPP = P(Y=1 \| U); PPP = P(Y=1 \| P); Unprivileged / Privileged Group Unbalance = tasso del gruppo / tasso positivo globale | [R3] *Fairness Symptoms* |
| REQ-18 | L'esito positivo del target è quello indicato dall'utente con `positive_label` (default 1) | [R3] *Installation* (passo 3) e formule di *Fairness Symptoms* |
| REQ-19 | Gli operatori applicabili dipendono dal tipo della feature: feature numeriche → `increment_decrement_feature`, `scale_values`; feature categoriche/testuali → `category_flip`, `replace_synonyms`, `add_noise` | [R3] *Mutation Operators*, *Workflow*; [R4] §3.3 |
| REQ-20 | `increment_decrement_feature` modifica la percentuale indicata di righe (default 20%) di una feature numerica, aggiungendo una quantità casuale entro ±5% del range della feature | [R3]; [R6] docstring |
| REQ-21 | `scale_values` moltiplica la percentuale indicata di righe (default 20%) per un fattore casuale in [0,8; 1,2] e conserva il tipo intero | [R3]; [R6] docstring |
| REQ-22 | `category_flip` riassegna il 15% delle istanze di ogni categoria a un'altra categoria **esistente** della feature | [R3]; [R6] docstring |
| REQ-23 | `replace_synonyms` sostituisce, nella percentuale indicata di righe (default 10%), la percentuale indicata di parole (default 15%) con sinonimi WordNet | [R3]; [R6] docstring |
| REQ-24 | `add_noise` introduce rumore a livello di carattere (scambio, inserimento, cancellazione, sostituzione) nella percentuale indicata di righe (default 10%); se la feature ha ≤ 45 valori distinti applica la stessa mutazione a tutte le occorrenze di una categoria | [R3]; [R6] docstring |
| REQ-25 | Ogni operatore restituisce un **nuovo** DataFrame: il DataFrame di partenza non viene modificato e cambia solo la feature indicata | [R6] docstring degli operatori (*Returns: A new DataFrame…*); [R4] §3.3 |
| REQ-26 | Ogni operatore stampa a console il numero di righe modificate sul totale e il confronto tra valore originale e valore modificato | [R6] docstring di `_show_comparison`; [R4] §3.3 |
| REQ-27 | I risultati sono esportati in `results/results_{dataset}_{timestamp}.csv`, una riga per sintomo, con le colonne `column`, `dataset`, `column_type`, `mutation_type`, `is_sensitive`, `sensitive_attr_analyzed`, `symptom_name`, `pre_symptom_value`, `post_symptom_value`, `symptom_difference`, `symptom_abs_difference`, `symptom_percent_change`. Lo schema non deve cambiare | [R3] *Outputs* 1; [R5] §3 (vincolo 1) |
| REQ-28 | I sintomi con valore `None` non sono esportati | [R4] §3.5 |
| REQ-29 | I dataset trasformati sono esportati, uno per feature e operatore, in `results/{dataset}/feature_{feature}_{timestamp}/transformed_{dataset}_{column}_{mutation}.csv` | [R3] *Outputs* 2 |
| REQ-30 | Flusso principale: l'utente indica dataset, target ed etichetta positiva; il sistema calcola la baseline di tutte le feature tranne il target, applica a ogni feature tutti gli operatori applicabili, ricalcola i sintomi di tutte le feature sul dataset mutato ed esporta risultati e dataset trasformati | [R3] *Installation*, *Workflow* |
| REQ-31 | A console sono riportate le variazioni di sintomo con \|Δ\| > 0,01; quelle con \|Δ\| > 0,1 sono marcate "SIGNIFICANT CHANGE" | [R3] *Workflow* (Notes), *Limitations* |
| REQ-32 | Se l'etichetta positiva non è valida si usa il default 1 | [R3] *Installation* (passo 3) |
| REQ-33 | L'analisi statistica aggrega tutti i file `results_*.csv` di `results/` in `results/results.csv` | [R3] *Statistical Analysis* 1 |
| REQ-34 | Il CFS è calcolato per (dataset, feature, operatore) sui valori assoluti di `symptom_percent_change`; sono "High Risk" gli esperimenti nel 20% superiore del CFS di ciascun dataset. Uscita: `results/fade_analysis.csv` | [R3] *Statistical Analysis* 3, *Outputs* 3 |
| REQ-35 | Per ogni sintomo si confrontano i valori pre e post di tutti gli eventi di mutazione con il test di Wilcoxon, si calcola la correlazione rank-biserial, si corregge con Benjamini-Hochberg (α = 0,05) e si indica il trend. Uscita: `results/symptom_sensitivity_results.csv` | [R3] *Statistical Analysis* 2, *Outputs* 3 |

### 0.11 Convenzioni usate nel documento

**Fonte del risultato atteso** (campo aggiunto a ogni test case, come richiesto dalla definizione 3.2):

| Sigla | Significato |
|---|---|
| **S** (REQ-xx) | Specifica: il risultato atteso deriva dal requisito indicato |
| **AS-oss** | *Another source* (3.2): comportamento osservato del sistema attuale, usato dove la test basis non dice nulla (characterization testing) |
| **AS-rif** | *Another source* (3.2): file di riferimento prodotto dal sistema (golden master) o pubblicato dagli autori |
| **AS-dec** | *Another source* (3.2): decisione del gruppo di conservare il comportamento attuale anche dove si discosta dalla specifica (limitazione accettata, §5.1 e §5.2) |
| **⚠ A-xx** | Il comportamento osservato contraddice il risultato atteso: anomalia aperta, descritta in §5.1 |
| **A-xx (accettata)** | Il comportamento si discosta dalla specifica ma il gruppo ha deciso di conservarlo: il risultato atteso è il comportamento attuale (AS-dec). Limitazione descritta in §5.1 |

**Priorità** (test model, coverage item, test case), assegnata in base all'impatto delle CR ([R5] §5.1) e
ai vincoli trasversali ([R5] §3):

| Priorità | Criterio |
|---|---|
| Alta | Componenti che le CR ristrutturano in profondità (A o X: C1, C5, C6, C7), contratto del CSV dei risultati (C8), verifica di installazione e scenari di sistema |
| Media | Componenti con modifiche moderate o accoppiati solo tramite file (C3, C10) |
| Bassa | Componenti con modifiche superficiali (C2, C9) |

---
## 1. Parte I – Test model specification (8.2)

### 1.1 Estratto di strategia comune a tutti i test model

Non esiste un test plan. Il *test strategy extract* di ogni test model parte da questi elementi comuni,
ricavati da [R5] §4 (attività preliminare: test di caratterizzazione):

| Elemento | Contenuto |
|---|---|
| Obiettivo | Fissare il comportamento richiesto del sistema prima delle CR1–CR3, in modo da rilevare ogni regressione introdotta dalle modifiche |
| Progettazione | Black-box, dai requisiti di §0.10, con una sola tecnica dichiarata per ogni test model ([R2]) |
| Oracolo | La specifica (REQ-xx). Dove la specifica non dice nulla: comportamento osservato, dichiarato (AS-oss). I difetti sono segnalati (§5), non fissati come attesi, salvo le limitazioni che il gruppo ha deciso di conservare (AS-dec) |
| Casualità | Il sistema non ha un seed ([R4] rischio R2): i generatori casuali sono fissati dall'esterno (PRE-02). Per gli operatori casuali si verificano proprietà (limiti, conteggi, invarianti) invece di valori esatti. **Eccezione: TC-27 e TC-76** sono test basati su proprietà, con input generati dalla libreria hypothesis. hypothesis usa un proprio generatore, non fissato da PRE-02: a ogni esecuzione prova esempi diversi (circa 100) e ripropone per primi quelli che in passato hanno fatto fallire il test, conservati nella cartella locale `.hypothesis/`. Non sono resi ripetibili per scelta: la proprietà deve valere per ogni input, quindi su un codice corretto l'esito non cambia e il numero di test resta lo stesso; un fallimento che compare in una sola esecuzione indica un difetto reale, e l'input che lo provoca, riportato da hypothesis, va registrato |
| Automazione | pytest, con i dati di test di §2.1.2 |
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
| Test strategy extract | Livello di unità (`MutationOperator`). Tecnica: category partition. Le scelte `[error]` sono provate una volta per operatore, le scelte `[single]` una volta sola. Gli operatori sono casuali: l'oracolo verifica proprietà (conteggi, limiti, tipo, invarianti). Criterio: tutti i frame di test elencati in §2.2 |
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
| Test strategy extract | Livello di unità (`aggregate_results`, `main` con cartella dei risultati reindirizzata). Tecnica: category partition. Criterio: tutti i frame di test elencati in §2.2 |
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

---
## 2. Parte II – Test case specification (8.3)

### 2.1 Elementi comuni ai test case

#### 2.1.1 Precondizioni comuni

| ID | Precondizione |
|---|---|
| PRE-01 | Ambiente Python con le dipendenze di `requirements-dev.txt`; esecuzione dalla radice del progetto con `src/` nel percorso di import (`pytest.ini`) |
| PRE-02 | Moduli di `src/` già importati; poi `random.seed(42)` e `numpy.random.seed(42)` prima di ogni test case. L'ordine conta: alcune librerie consumano il generatore casuale durante l'import |
| PRE-03 | Isolamento: un test case che scrive file usa una cartella temporanea; il repository non viene modificato |
| PRE-04 | Corpus WordNet di NLTK disponibile localmente (`mutation_operator` lo richiede all'import) |
| PRE-05 | `data/` e `results/` contengono solo i file versionati: nessun `results_*.csv` lasciato da esecuzioni precedenti |
| PRE-06 | Variabile d'ambiente `FADE_AGGIORNA_GOLDEN` non impostata (altrimenti il riferimento del golden master viene rigenerato invece che confrontato) |

**PRE-base** = PRE-01 + PRE-02 + PRE-03 + PRE-04: si applica a tutti i test case. La colonna
*Precondizioni* delle tabelle riporta PRE-base e le eventuali precondizioni aggiuntive.

#### 2.1.2 Dati di test

| ID | Descrizione |
|---|---|
| DS-01 | DataFrame di 10 righe: `age` = [25, 32, 47, 51, 38, 29, 60, 44, 36, 53]; `sex` = [M, F, F, M, M, F, M, F, M, F]; `job` = [a, b, c, a, b, c, a, b, c, a]; `income` (target) = [1, 0, 0, 1, 1, 0, 1, 0, 1, 0]. Proprietà: `sex` F ha tasso positivo 0 e M ha tasso 1; `job` ha frequenze a = 4, b = 3, c = 3 e tassi a = 0,75, b = c = 1/3; tasso globale 0,5; `age` ha 10 valori distinti |
| DS-02 | DataFrame di 100 righe: `f` = 0,0…99,0 (reale, range 99); `i` = 0…99 (intero, range 99); `altro` = "x" |
| DS-03 | DataFrame di 60 righe: `colore` = [red, green, blue] ripetuto 20 volte (3 valori distinti); `frase` = "sentence number *k*", *k* = 0…59 (60 valori distinti) |
| DS-04 | Campione di `data/adult.csv`: `tests/golden/dati/adult_campione.csv`, 300 righe estratte con `sample(n=300, random_state=0)`; colonne `age`, `workclass`, `fnlwgt`, `education`, `education.num`, `sex`, `race`, `hours.per.week`, `income`; 20 valori `?` in `workclass`. Usato con il nome `adult.csv` perché si applichi la configurazione di adult |
| DS-05 | Dataset benchmark versionati in `data/`: `adult.csv`, `bank.csv`, `compas.csv`, `diabetic.csv` |
| DS-06 | Risultati pubblicati dagli autori in `results/`: `results_adult.csv`, `results_bank.csv`, `results_compas.csv`, `results_diabetic.csv` (input) e `results.csv`, `fade_analysis.csv`, `symptom_sensitivity_results.csv` (riferimento) |
| DS-07 | Riferimento del golden master: `tests/golden/atteso/results_adult_campione.csv` (1056 righe) |
| DS-08 | Voce di risultato come la costruisce `main.py`: `mutation_source_feature` = age, `dataset` = adult.csv, `mutation_source_feature_type` = numeric, `mutation_type` = scale_values, `sensitive_attr_analyzed` = sex, `sensitive_attr_type` = categorical, più le coppie `pre_<sintomo>` / `post_<sintomo>` indicate nel test case |
| DS-09 | Riga del CSV dei risultati (schema di REQ-27): `column` = age, `dataset` = adult.csv, `column_type` = numeric, `mutation_type` = scale_values, `is_sensitive` = False, `sensitive_attr_analyzed` = sex, `symptom_name` = Gini Index, `pre_symptom_value` = 1,0, `post_symptom_value` = 1,1, differenze calcolate, `symptom_percent_change` = (post − pre) / pre · 100 salvo diversa indicazione nel test case |

### 2.2 Test coverage items (8.3.2)

#### TM-01 – Importabilità dei moduli

| ID | Descrizione | Priorità | Tracciabilità |
|---|---|---|---|
| CI-01 | Modulo `data.loader` importabile | Alta | TM-01 |
| CI-02 | Modulo `data.preprocessor` importabile | Alta | TM-01 |
| CI-03 | Modulo `analysis.symptom_calculator` importabile | Alta | TM-01 |
| CI-04 | Modulo `mutation.mutation_operator` importabile | Alta | TM-01 |
| CI-05 | Modulo `utils.analysis_helpers` importabile | Alta | TM-01 |
| CI-06 | Modulo `utils.file_utils` importabile | Alta | TM-01 |
| CI-07 | Modulo `utils.result_handlers` importabile | Alta | TM-01 |
| CI-08 | Modulo `statistical_analysis.run_analysis_rq1` importabile | Alta | TM-01 |

#### TM-02 – Caricamento del dataset

| ID | Descrizione | Priorità | Tracciabilità |
|---|---|---|---|
| CI-09 | File CSV esistente e valido | Bassa | TM-02, EC-02.1 |
| CI-10 | File inesistente | Bassa | TM-02, EC-02.2 |
| CI-11 | File esistente non interpretabile come CSV | Bassa | TM-02, EC-02.3 |

#### TM-03 – Pulizia del dataset

| ID | Descrizione | Priorità | Tracciabilità |
|---|---|---|---|
| CI-12 | Configurazione presente e letta | Media | TM-03, EC-03.1 |
| CI-13 | Configurazione assente: valori di default | Media | TM-03, EC-03.2 |
| CI-14 | Nome del dataset non indicato | Media | TM-03, EC-03.3 |
| CI-15 | Dataset configurato con le feature da escludere presenti | Media | TM-03, EC-03.4 |
| CI-16 | Dataset configurato con feature da escludere in parte assenti | Media | TM-03, EC-03.5 |
| CI-17 | Dataset non configurato | Media | TM-03, EC-03.6 |
| CI-18 | Nessun valore mancante | Media | TM-03, EC-03.7 |
| CI-19 | Valori `?` | Media | TM-03, EC-03.8 |
| CI-20 | Valori NaN / `None` | Media | TM-03, EC-03.9 |
| CI-21 | Più celle mancanti nella stessa riga | Media | TM-03, EC-03.10 |
| CI-22 | `?` in una colonna altrimenti numerica | Media | TM-03, EC-03.11 |
| CI-23 | Tutte le righe con mancanti | Media | TM-03, EC-03.12 |
| CI-24 | DataFrame vuoto | Media | TM-03, EC-03.13 |
| CI-25 | Input che non è un DataFrame | Media | TM-03, EC-03.14 |
| CI-26 | Input non modificato | Media | TM-03, EC-03.15 |
| CI-27 | Nessun one-hot encoding | Media | TM-03, EC-03.16 |
| CI-28 | Statistiche azzerate a ogni chiamata | Media | TM-03, EC-03.17 |
| CI-29 | Pulizia dei 4 dataset reali | Media | TM-03, EC-03.18 |

#### TM-04 – Metriche di distribuzione

| ID | Descrizione | Priorità | Tracciabilità |
|---|---|---|---|
| CI-30 | Gini su D0 (vuota) | Alta | TM-04, D0 |
| CI-31 | Gini su D1 (una categoria) | Alta | TM-04, D1 |
| CI-32 | Gini su D2 (uniforme) | Alta | TM-04, D2 |
| CI-33 | Gini su D3 (sbilanciata) | Alta | TM-04, D3 |
| CI-34 | Shannon su D0 | Alta | TM-04, D0 |
| CI-35 | Shannon su D1 | Alta | TM-04, D1 |
| CI-36 | Shannon su D2 | Alta | TM-04, D2 |
| CI-37 | Shannon su D3 | Alta | TM-04, D3 |
| CI-38 | Simpson su D0 | Alta | TM-04, D0 |
| CI-39 | Simpson su D1 | Alta | TM-04, D1 |
| CI-40 | Simpson su D2 | Alta | TM-04, D2 |
| CI-41 | Simpson su D3 | Alta | TM-04, D3 |
| CI-42 | Imbalance Ratio su D0 | Alta | TM-04, D0 |
| CI-43 | Imbalance Ratio su D1 | Alta | TM-04, D1 |
| CI-44 | Imbalance Ratio su D2 | Alta | TM-04, D2 |
| CI-45 | Imbalance Ratio su D3 | Alta | TM-04, D3 |
| CI-46 | Intervallo di Gini | Alta | TM-04, uscita |
| CI-47 | Intervallo di Shannon | Alta | TM-04, uscita |
| CI-48 | Intervallo di Simpson | Alta | TM-04, uscita |
| CI-49 | Intervallo di Imbalance Ratio | Alta | TM-04, uscita |

#### TM-05 – Inferenza dei gruppi

| ID | Descrizione | Priorità | Tracciabilità |
|---|---|---|---|
| CI-50 | Regola R1: feature inesistente | Alta | TM-05, R1 |
| CI-51 | Regola R2: split alla mediana con una metà vuota | Alta | TM-05, R2 |
| CI-52 | Regola R3: metà ≤ mediana con tasso più basso | Alta | TM-05, R3 |
| CI-53 | Regola R4: metà > mediana con tasso più basso | Alta | TM-05, R4 |
| CI-54 | Regola R5 su feature testuale | Alta | TM-05, R5 |
| CI-55 | Regola R5 su feature numerica con ≤ 20 valori distinti | Alta | TM-05, R5 |
| CI-56 | Regola R6: pari merito sul tasso minimo o massimo | Alta | TM-05, R6 |
| CI-57 | Regola R7: nessuna disparità tra categorie | Alta | TM-05, R7 |
| CI-58 | Valore limite: esattamente 20 valori distinti (C2 = F) | Alta | TM-05, limite di C2 |
| CI-59 | Valore limite: 21 valori distinti (C2 = T) | Alta | TM-05, limite di C2 |

#### TM-06 – Calcolo dei sintomi di una feature

| ID | Descrizione | Priorità | Tracciabilità |
|---|---|---|---|
| CI-60 | Insieme dei 13 nomi dei sintomi | Alta | TM-06, proprietà |
| CI-61 | Feature categorica binaria (F1, T1) | Alta | TM-06, F1 |
| CI-62 | Feature categorica con più di 2 categorie (F2, T1) | Alta | TM-06, F2 |
| CI-63 | Feature numerica (F3, T1) | Alta | TM-06, F3 |
| CI-64 | Feature senza gruppi inferibili (F4) | Alta | TM-06, F4 |
| CI-65 | Target numerico con > 20 valori distinti (T2) | Alta | TM-06, T2 |
| CI-66 | Tasso positivo globale = 0 (T3) | Alta | TM-06, T3 |
| CI-67 | Etichetta positiva diversa da 1 (T4) | Alta | TM-06, T4 |
| CI-68 | Mutual Information ripetibile a seed fissato | Alta | TM-06, proprietà |
| CI-69 | Costruttore con input che non è un DataFrame | Alta | TM-06, K1 |
| CI-70 | Costruttore con target non presente | Alta | TM-06, K2 |
| CI-71 | Costruttore con input valido: lavora su una copia | Alta | TM-06, K3 |

#### TM-07 – Selezione degli operatori applicabili

| ID | Descrizione | Priorità | Tracciabilità |
|---|---|---|---|
| CI-72 | Colonna numerica | Alta | TM-07, E1 |
| CI-73 | Colonna testuale | Alta | TM-07, E2 |
| CI-74 | Colonna booleana | Alta | TM-07, E3 |

#### TM-08 – Operatori di mutazione

Ogni coverage item è un frame di test della category partition (le scelte non indicate sono K1 e P1).

| ID | Descrizione (frame) | Priorità | Tracciabilità |
|---|---|---|---|
| CI-75 | O1, K1, P1: effetti sul DataFrame | Alta | TM-08 |
| CI-76 | O2, K1, P1: effetti sul DataFrame | Alta | TM-08 |
| CI-77 | O3, K1: effetti sul DataFrame | Alta | TM-08 |
| CI-78 | O4, K1, P1, W1: effetti sul DataFrame | Alta | TM-08 |
| CI-79 | O5, K1, P1: effetti sul DataFrame | Alta | TM-08 |
| CI-80 | O1, K2 | Alta | TM-08 |
| CI-81 | O2, K2 | Alta | TM-08 |
| CI-82 | O3, K2 | Alta | TM-08 |
| CI-83 | O4, K2 | Alta | TM-08 |
| CI-84 | O5, K2 | Alta | TM-08 |
| CI-85 | O1, G1 | Alta | TM-08 |
| CI-86 | O2, G1 | Alta | TM-08 |
| CI-87 | O3, G1 | Alta | TM-08 |
| CI-88 | O4, G1 | Alta | TM-08 |
| CI-89 | O5, G1 | Alta | TM-08 |
| CI-90 | O1, P3 e P4 | Alta | TM-08 |
| CI-91 | O2, P3 e P4 | Alta | TM-08 |
| CI-92 | O4, P3 e P4 | Alta | TM-08 |
| CI-93 | O5, P3 e P4 | Alta | TM-08 |
| CI-94 | O1, N1, P1: limite dello scostamento | Alta | TM-08 |
| CI-95 | O1, N2, P1: tipo e limite dello scostamento | Alta | TM-08 |
| CI-96 | O1, K3 | Alta | TM-08 |
| CI-97 | O2, N1, P1: intervallo del fattore | Alta | TM-08 |
| CI-98 | O2, N2, P1: tipo conservato | Alta | TM-08 |
| CI-99 | O2, K3 | Alta | TM-08 |
| CI-100 | O3, K1: categorie di destinazione | Alta | TM-08 |
| CI-101 | O3, K3 | Alta | TM-08 |
| CI-102 | O4, T1: sostituzione con un sinonimo | Alta | TM-08 |
| CI-103 | O4, T2 | Alta | TM-08 |
| CI-104 | O4, T1, P1: numero di righe modificate | Alta | TM-08 |
| CI-105 | O4, P2 | Alta | TM-08 |
| CI-106 | O4, T3 | Alta | TM-08 |
| CI-107 | O4, W2 | Alta | TM-08 |
| CI-108 | O5, V1, P1 | Alta | TM-08 |
| CI-109 | O5, V2 | Alta | TM-08 |
| CI-110 | O5, V3, P1 | Alta | TM-08 |
| CI-111 | O5, V4 | Alta | TM-08 |
| CI-112 | O5: variazione di lunghezza di un testo mutato | Alta | TM-08 |
| CI-113 | Riepilogo a console (rappresentante: O2) | Alta | TM-08 |

#### TM-09 – Export dei risultati

| ID | Descrizione | Priorità | Tracciabilità |
|---|---|---|---|
| CI-114 | Schema delle colonne | Alta | TM-09, proprietà |
| CI-115 | Nome del file | Alta | TM-09, proprietà |
| CI-116 | Coppia numerica con pre ≠ 0: righe e differenze | Alta | TM-09, X1, L1, Y1 |
| CI-117 | Metadati copiati dalla voce di risultato | Alta | TM-09, proprietà |
| CI-118 | Colonna `is_sensitive` | Alta | TM-09, proprietà |
| CI-119 | Coppia `None` | Alta | TM-09, X2 |
| CI-120 | Sintomo con solo il valore pre | Alta | TM-09, X3 |
| CI-121 | Valore pre = 0, valore post ≠ 0 | Alta | TM-09, X4 |
| CI-145 | Valori pre e post entrambi 0 | Alta | TM-09, X5 |
| CI-122 | Lista vuota | Alta | TM-09, L2 |
| CI-123 | Lista con soli valori `None` | Alta | TM-09, L3 |
| CI-124 | Cartella `results/` mancante | Alta | TM-09, Y2 |

#### TM-10 – Cartelle dei dataset trasformati

| ID | Descrizione | Priorità | Tracciabilità |
|---|---|---|---|
| CI-125 | Cartella non ancora esistente | Bassa | TM-10, Z1 |
| CI-126 | Cartella già esistente | Bassa | TM-10, Z2 |

#### TM-11 – Analisi statistica RQ1

| ID | Descrizione (frame) | Priorità | Tracciabilità |
|---|---|---|---|
| CI-127 | F0, E0: nessun dato | Media | TM-11 |
| CI-128 | F1, E0, C1: aggregazione di più file | Media | TM-11 |
| CI-129 | F1, E2: `results.csv` non viene riaggregato | Media | TM-11 |
| CI-130 | F2: baseline e nuova esecuzione dello stesso dataset | Media | TM-11 |
| CI-131 | F0, E1: uso di `results.csv` esistente | Media | TM-11 |
| CI-132 | C3: nessuna riga valida | Media | TM-11 |
| CI-133 | D1: soglia dell'80° percentile | Media | TM-11 |
| CI-134 | C2: variazioni infinite e valore assoluto | Media | TM-11 |
| CI-135 | S1: sintomo sempre in aumento | Media | TM-11 |
| CI-136 | S2: sintomo invariato | Media | TM-11 |

#### TM-12 – Scenari end-to-end

| ID | Descrizione | Priorità | Tracciabilità |
|---|---|---|---|
| CI-137 | S1: contenuto del CSV dei risultati | Alta | TM-12, S1 passo 6 |
| CI-138 | S1: dataset trasformati esportati | Alta | TM-12, S1 passo 6 |
| CI-139 | S1: tutti gli operatori applicati, esecuzione completata | Alta | TM-12, S1 passo 5 |
| CI-140 | S1: report delle variazioni a console | Alta | TM-12, S1 passo 5 |
| CI-141 | S1-A1: file inesistente | Alta | TM-12, S1-A1 |
| CI-142 | S1-A2: target inesistente | Alta | TM-12, S1-A2 |
| CI-143 | S1-A3: etichetta positiva non valida | Alta | TM-12, S1-A3 |
| CI-144 | S2: riproduzione dei risultati pubblicati | Alta | TM-12, S2 |

### 2.3 Test cases (8.3.3)

Valgono queste convenzioni:
- quando un test case ha più input nella colonna *Input*, il risultato atteso vale per ciascuno di essi;
- la colonna *Fonte* indica da dove viene il risultato atteso (§0.11);
- "≈" indica un confronto numerico con tolleranza relativa di 10⁻⁶.

#### TM-01 – Importabilità dei moduli

| ID | Obiettivo | Pr. | CI | Precondizioni | Input | Risultato atteso | Fonte |
|---|---|---|---|---|---|---|---|
| TC-01 | Ogni modulo si importa | Alta | CI-01…CI-08 | PRE-base | Import di ciascuno degli 8 moduli di TM-01 | L'import termina senza eccezioni e restituisce il modulo | S (REQ-01) |

#### TM-02 – Caricamento del dataset

| ID | Obiettivo | Pr. | CI | Precondizioni | Input | Risultato atteso | Fonte |
|---|---|---|---|---|---|---|---|
| TC-02 | Caricare un CSV valido | Bassa | CI-09 | PRE-base | `load_dataset` su un file con contenuto `a,b` / `1,x` / `2,y` | DataFrame con `a` = [1, 2] e `b` = [x, y]; a console "Dataset successfully loaded" | S (REQ-02); messaggio AS-oss |
| TC-03 | Segnalare un file inesistente | Bassa | CI-10 | PRE-base | `load_dataset` su un percorso inesistente | Eccezione `FileNotFoundError` | AS-oss |
| TC-04 | Segnalare un file non interpretabile | Bassa | CI-11 | PRE-base | `load_dataset` su un file vuoto | Eccezione `ValueError` | AS-oss |

#### TM-03 – Pulizia del dataset

| ID | Obiettivo | Pr. | CI | Precondizioni | Input | Risultato atteso | Fonte |
|---|---|---|---|---|---|---|---|
| TC-05 | Leggere la configurazione | Media | CI-12 | PRE-base | Creazione di `DataPreprocessor` con la configurazione del repository | Chiavi della configurazione = {default, adult.csv, bank.csv, compas.csv, diabetic.csv}; per adult.csv `ignore_features` = [fnlwgt, education.num] | S (REQ-03; contenuto di `dataset_config.json`) |
| TC-06 | Usare i default se la configurazione non è leggibile | Media | CI-13 | PRE-base; apertura del file di configurazione che fallisce | Creazione di `DataPreprocessor` | Configurazione = `{"default": {"ignore_features": []}}`; a console un messaggio che contiene "Warning" | AS-oss |
| TC-07 | Non escludere nulla senza nome del dataset | Media | CI-14 | PRE-base | `drop_ignored_features(DS-01, None)` | Restituito lo stesso DataFrame, nessuna colonna rimossa | AS-oss |
| TC-08 | Escludere le feature configurate | Media | CI-15 | PRE-base | `drop_ignored_features` su {age: [30], fnlwgt: [1], education.num: [9]} con nome "adult.csv" | Colonne rimaste = [age]; `features_ignored` = 2 | S (REQ-03) |
| TC-09 | Usare la voce `default` per un dataset non configurato | Media | CI-17 | PRE-base | `drop_ignored_features(DS-01, "sconosciuto.csv")` | DataFrame uguale a DS-01 | S (REQ-03) |
| TC-10 | Ignorare le feature configurate ma assenti | Media | CI-16 | PRE-base | `drop_ignored_features` su {age: [30], fnlwgt: [1]} con nome "adult.csv" | Colonne rimaste = [age], nessuna eccezione | AS-oss |
| TC-11 | Trattare `?` come mancante | Media | CI-19 | PRE-base | `handle_missing_values` su {a: [x, ?, y], b: [1, 2, 3]} | `b` = [1, 3] | S (REQ-04) |
| TC-12 | Eliminare le righe con NaN o `None` | Media | CI-20 | PRE-base | `handle_missing_values` su {a: [1,0; NaN; 3,0], b: [x, y, None]} | `a` = [1,0] | S (REQ-04) |
| TC-13 | Contare i valori mancanti gestiti | Media | CI-21 | PRE-base | `handle_missing_values` su 3 righe: (1,0; NaN; NaN), (NaN; y; z), (5,0; k; w) | `missing_handled` = 3 (celle, non righe) | AS-oss |
| TC-14 | Pulire una colonna numerica che contiene `?` | Media | CI-22 | PRE-base | `handle_missing_values` su {n: ["1", "?", "3"]} (come la legge `read_csv`) | Restano le righe con 1 e 3; la colonna resta testuale (valori "1" e "3") | S (REQ-04) per le righe; tipo della colonna AS-dec (PA-03); A-06 (accettata) |
| TC-15 | Lasciare invariato un dataset senza mancanti | Media | CI-18 | PRE-base | `handle_missing_values(DS-01)` | Risultato uguale a DS-01 ma oggetto diverso; `missing_handled` = 0 | S (REQ-04); copia AS-oss |
| TC-16 | Non modificare l'input | Media | CI-26 | PRE-base | `handle_missing_values` su {a: [x, ?]} | L'input contiene ancora [x, ?] | AS-oss |
| TC-17 | Segnalare un dataset fatto solo di righe incomplete | Media | CI-23 | PRE-base | `handle_missing_values` su {a: [NaN, "?"]} | Eccezione `ValueError` | S (REQ-05) |
| TC-18 | Segnalare un DataFrame vuoto | Media | CI-24 | PRE-base | `handle_missing_values(DataFrame())` | Eccezione `ValueError` | AS-oss |
| TC-19 | Rifiutare un input che non è un DataFrame | Media | CI-25 | PRE-base | (a) `handle_missing_values([[1, 2]])`; (b) `clean_data_only("non un dataframe")` | Eccezione `TypeError` | AS-oss |
| TC-20 | Non applicare il one-hot encoding | Media | CI-27 | PRE-base | `clean_data_only(DS-01, "sconosciuto.csv")` | Colonne del risultato = colonne di DS-01, nello stesso ordine | S (REQ-06) |
| TC-21 | Azzerare le statistiche a ogni chiamata | Media | CI-28 | PRE-base | `clean_data_only` su {a: [1,0; NaN; 3,0]}, poi su {a: [1,0; 2,0]} | Statistiche della seconda chiamata = {features_ignored: 0, missing_handled: 0, categorical_encoded: 0} | AS-oss |
| TC-22 | Pulire i dataset reali | Media | CI-29 | PRE-base, PRE-05 | `clean_data_only` su ciascun dataset di DS-05, con il suo nome | Nessun valore mancante e nessun `?` nel risultato; per adult.csv rimosse fnlwgt ed education.num. Dimensioni prima → dopo: adult (32561, 15) → (30162, 13); bank (11162, 17) → (11162, 17); compas (18316, 12) → (17432, 12); diabetic (101766, 18) → (16596, 18) | S (REQ-03, REQ-04); dimensioni AS-oss |

#### TM-04 – Metriche di distribuzione

| ID | Obiettivo | Pr. | CI | Precondizioni | Input | Risultato atteso | Fonte |
|---|---|---|---|---|---|---|---|
| TC-23 | Metriche su una serie vuota | Alta | CI-30, CI-34, CI-38, CI-42 | PRE-base | Serie vuota | Gini = 0; Shannon = 0; Simpson = 0; Imbalance Ratio = 0 | AS-oss (la specifica non definisce il caso; per S = 0 l'intervallo [1/S, 1] di REQ-10 non è definito) |
| TC-24 | Metriche su una sola categoria | Alta | CI-31, CI-35, CI-39, CI-43 | PRE-base | Serie "aaaa" | Gini = 0; Shannon = 0; Simpson = 1; Imbalance Ratio = 1 | S (REQ-08…REQ-11) |
| TC-25 | Metriche su una distribuzione uniforme | Alta | CI-32, CI-36, CI-40, CI-44 | PRE-base | Gini su "aabbcc"; Shannon e Simpson su "abcd"; Imbalance Ratio su "aabb" | Gini ≈ 0; Shannon ≈ ln 4 ≈ 1,3863; Simpson ≈ 0,25; Imbalance Ratio ≈ 1 | S (REQ-08…REQ-11); base naturale del logaritmo AS-oss (PA-05) |
| TC-26 | Metriche su una distribuzione sbilanciata | Alta | CI-33, CI-45 | PRE-base | Serie con 9 "a" e 1 "b" | Gini ≈ 0,4; Imbalance Ratio ≈ 1/9 | S (REQ-08, REQ-11) |
| TC-27 | Rispettare gli intervalli documentati | Alta | CI-46…CI-49 | PRE-base | Liste generate di 1…50 valori in {a, b, c, d, e} (S = numero di valori distinti); generate da hypothesis, diverse a ogni esecuzione (§1.1) | 0 ≤ Gini < 1; 0 ≤ Shannon ≤ ln S; 1/S ≤ Simpson ≤ 1; 0 < Imbalance Ratio ≤ 1 (tolleranza 10⁻⁹) | S (REQ-08, REQ-10, REQ-11; per Shannon proprietà dell'entropia) |

CI-37 e CI-41 (Shannon e Simpson su D3) sono esercitati da TC-40.

#### TM-05 – Inferenza dei gruppi

| ID | Obiettivo | Pr. | CI | Precondizioni | Input | Risultato atteso | Fonte |
|---|---|---|---|---|---|---|---|
| TC-28 | Gruppi di una feature binaria | Alta | CI-54 | PRE-base | DS-01, feature `sex` | (``` `sex` == 'F' ```, ``` `sex` == 'M' ```) | S (REQ-15) |
| TC-29 | Pari merito sul tasso minimo | Alta | CI-54, CI-56 | PRE-base | DS-01, feature `job` (b e c hanno lo stesso tasso) | (``` `job` == 'b' ```, ``` `job` == 'a' ```) | S (REQ-15); scelta tra pari merito AS-oss |
| TC-30 | Feature numerica con pochi valori trattata come categorica | Alta | CI-55, CI-56 | PRE-base | DS-01, feature `age` (10 valori distinti) | (``` `age` == 29 ```, ``` `age` == 25 ```) | S (REQ-15); scelta tra pari merito AS-oss |
| TC-31 | Split alla mediana, metà bassa svantaggiata | Alta | CI-52 | PRE-base | `x` = 0…29, `y` = 15 volte 0 poi 15 volte 1; feature `x` | (``` `x` <= 14.5 ```, ``` `x` > 14.5 ```) | S (REQ-15) |
| TC-32 | Split alla mediana, metà alta svantaggiata | Alta | CI-53 | PRE-base | `x` = 0…29, `y` = 15 volte 1 poi 15 volte 0; feature `x` | (``` `x` > 14.5 ```, ``` `x` <= 14.5 ```) | S (REQ-15) |
| TC-33 | Split alla mediana con una metà vuota | Alta | CI-51 | PRE-base | `v` = 0…19 seguiti da 23 valori 20 (43 righe, 21 valori distinti, mediana 20), `y` = *k* mod 2 per la riga *k*; feature `v` | (`None`, `None`) | S (REQ-16) |
| TC-34 | Nessuna disparità tra categorie | Alta | CI-57 | PRE-base | `g` = [a, a, b, b], `y` = [1, 1, 1, 1]; feature `g` | (`None`, `None`) | S (REQ-16) |
| TC-35 | Feature inesistente | Alta | CI-50 | PRE-base | DS-01, feature "boh" | Eccezione `ValueError` | AS-oss |
| TC-36 | Valore limite: 20 valori distinti | Alta | CI-58 | PRE-base | `v` = 0…19, `y` = 1 se `v` ≥ 10 altrimenti 0; feature `v` | Trattata come categorica: (``` `v` == 0 ```, ``` `v` == 10 ```) | S (REQ-15); scelta tra pari merito AS-oss |
| TC-37 | Valore limite: 21 valori distinti | Alta | CI-59 | PRE-base | `v` = 0…20, `y` = 1 se `v` ≥ 11 altrimenti 0; feature `v` | Split alla mediana: (``` `v` <= 10.0 ```, ``` `v` > 10.0 ```) | S (REQ-15) |

#### TM-06 – Calcolo dei sintomi di una feature

| ID | Obiettivo | Pr. | CI | Precondizioni | Input | Risultato atteso | Fonte |
|---|---|---|---|---|---|---|---|
| TC-38 | Restituire esattamente i 13 sintomi | Alta | CI-60 | PRE-base | DS-01, target `income`, feature `sex` | Insieme delle chiavi = i 13 nomi di REQ-07 | S (REQ-07) |
| TC-39 | Sintomi di una feature binaria | Alta | CI-61 | PRE-base | DS-01, target `income`, feature `sex` | Gini ≈ 0; Shannon ≈ ln 2; Simpson ≈ 0,5; Imbalance Ratio ≈ 1; Kurtosis, Skewness, Kendall Tau = `None`; Mutual Information ≈ ln 2 (dipendenza perfetta); DSP ≈ 1; UPP ≈ 0; PPP ≈ 1; Unprivileged Group Unbalance ≈ 0; Privileged Group Unbalance ≈ 2 | S (REQ-08…REQ-17) |
| TC-40 | Sintomi di una feature con 3 categorie | Alta | CI-62, CI-37, CI-41 | PRE-base | DS-01, target `income`, feature `job` | Gini ≈ 1/15; Shannon ≈ −(0,4 ln 0,4 + 0,6 ln 0,3) ≈ 1,0889; Simpson ≈ 0,34; Imbalance Ratio ≈ 0,75; DSP ≈ 0,75 − 1/3; Unprivileged Group Unbalance ≈ (1/3) / 0,5; Privileged Group Unbalance ≈ 0,75 / 0,5 | S (REQ-08…REQ-11, REQ-17) |
| TC-41 | Sintomi di una feature numerica | Alta | CI-63 | PRE-base | DS-01, target `income`, feature `age` | Gini ≈ 0 (ogni valore compare una volta); Kurtosis ≈ curtosi di Pearson corretta per il bias (`scipy.stats.kurtosis`, `fisher=False`, `bias=False`); Skewness ≈ asimmetria corretta (`scipy.stats.skew`, `bias=False`); Kendall Tau ≈ `scipy.stats.kendalltau(age, income)` | S (REQ-12, REQ-14) per la presenza dei valori; varianti degli stimatori AS-oss (PA-05) |
| TC-42 | Sintomi senza gruppi inferibili | Alta | CI-64 | PRE-base | `g` = [a, a, b, b], `y` = [1, 1, 1, 1]; feature `g` | I 5 sintomi di gruppo valgono `None`; Kurtosis, Skewness, Kendall Tau = `None` | S (REQ-16, REQ-12, REQ-14) |
| TC-43 | Mutual Information con target numerico | Alta | CI-65 | PRE-base | `x` = 0,0…29,0, `y` = 0…29 (30 valori distinti); feature `x` | Nessuna eccezione; 13 chiavi; Mutual Information finita e ≥ 0 | S (REQ-13) |
| TC-44 | Sbilanciamento con tasso positivo globale nullo | Alta | CI-66 | PRE-base | `x` = 0…29, `y` = 0 su tutte le righe; feature `x` | DSP = 0; UPP = 0; PPP = 0; Unprivileged e Privileged Group Unbalance = 0 (il rapporto 0/0 non è definito: il sistema restituisce 0) | S (REQ-17) per DSP, UPP e PPP; indici di sbilanciamento AS-dec (PA-01); A-07 (accettata) |
| TC-45 | Rispettare l'etichetta positiva | Alta | CI-67 | PRE-base | `g` = [a, a, b, b], `y` = [2, 2, 1, 2], `positive_label` = 2; feature `g` | UPP = P(y = 2 \| g = b) ≈ 0,5 | S (REQ-18); ⚠ A-01 |
| TC-46 | Mutual Information ripetibile | Alta | CI-68 | PRE-base | `x` = 40 valori equispaziati in [0, 1], `y` = 20 volte 0 poi 20 volte 1; `numpy.random.seed(0)` prima di ciascuno di due calcoli | I due valori di Mutual Information sono identici e ≥ 0 | AS-oss (prerequisito della strategia, §1.1) |
| TC-47 | Rifiutare un input che non è un DataFrame | Alta | CI-69 | PRE-base | `SymptomCalculator([[1, 0]], "income")` | Eccezione `TypeError` | AS-oss |
| TC-48 | Rifiutare un target inesistente | Alta | CI-70 | PRE-base | `SymptomCalculator(DS-01, "non_esiste")` | Eccezione `ValueError` | AS-oss |
| TC-49 | Lavorare su una copia dei dati | Alta | CI-71 | PRE-base | `SymptomCalculator(DS-01, "income")`, poi `age` della riga 0 di DS-01 posta a 999 | Nei dati del calcolatore `age` della riga 0 vale ancora 25 | AS-oss |

#### TM-07 – Selezione degli operatori applicabili

| ID | Obiettivo | Pr. | CI | Precondizioni | Input | Risultato atteso | Fonte |
|---|---|---|---|---|---|---|---|
| TC-50 | Operatori per una colonna numerica | Alta | CI-72 | PRE-base | DS-01, colonna `age` | [increment_decrement_feature, scale_values] | S (REQ-19) |
| TC-51 | Operatori per una colonna testuale | Alta | CI-73 | PRE-base | DS-01, colonna `sex` | [category_flip, replace_synonyms, add_noise] | S (REQ-19) |
| TC-52 | Operatori per una colonna booleana | Alta | CI-74 | PRE-base | Colonna `b` = [True, False, True] | [increment_decrement_feature, scale_values]; applicati alla colonna, entrambi la rifiutano con `ValueError`, quindi la colonna non viene mutata | AS-dec (PA-02); A-05 (accettata) |

#### TM-08 – Operatori di mutazione

| ID | Obiettivo | Pr. | CI | Precondizioni | Input | Risultato atteso | Fonte |
|---|---|---|---|---|---|---|---|
| TC-53 | Non modificare il DataFrame di partenza | Alta | CI-75…CI-79 | PRE-base | Parametri di default: O1 e O2 su DS-02 `f`; O3 e O5 su DS-03 `colore`; O4 su DS-03 `frase` | Il DataFrame di partenza è uguale a una copia presa prima della chiamata | S (REQ-25) |
| TC-54 | Modificare solo la colonna indicata | Alta | CI-75…CI-79 | PRE-base | Come TC-53 | Nel risultato tutte le colonne diverse da quella indicata sono uguali a quelle di partenza | S (REQ-25) |
| TC-55 | Rifiutare una colonna inesistente | Alta | CI-80…CI-84 | PRE-base | Ciascuno dei 5 operatori sul DataFrame di TC-53, colonna "non_esiste" | Eccezione `ValueError` | AS-oss |
| TC-56 | Ripetibilità a seed fissato | Alta | CI-85…CI-89 | PRE-base | Ciascun operatore come in TC-53, eseguito due volte con `random.seed(7)` e `numpy.random.seed(7)` prima di ogni esecuzione | I due risultati sono identici | AS-oss (prerequisito della strategia, §1.1) |
| TC-57 | Rifiutare una percentuale fuori dominio | Alta | CI-90…CI-93 | PRE-base | O1 e O2 su DS-02 `f`, O4 su DS-03 `frase` (percentuale di righe), O5 su DS-03 `colore`; percentuale −1 e 101 | Eccezione `ValueError` | Dominio [0, 100]: S (REQ-20, REQ-21, REQ-23, REQ-24); tipo di eccezione AS-oss |
| TC-58 | Scostamento di una colonna reale | Alta | CI-94 | PRE-base | O1 su DS-02 `f`, percentuale 20 | Righe modificate ≤ 20; per ogni riga \|Δ\| ≤ 0,05 · 99 = 4,95 | S (REQ-20) |
| TC-59 | Scostamento di una colonna intera | Alta | CI-95 | PRE-base | O1 su DS-02 `i`, percentuale 50 (con il 20% e i generatori fissati da PRE-02 lo scostamento massimo è 4: l'anomalia non sarebbe osservabile) | Tipo della colonna invariato (intero); per ogni riga \|Δ\| ≤ 4,95 | S (REQ-20); ⚠ A-03 |
| TC-60 | Rifiutare una colonna non numerica (incremento) | Alta | CI-96 | PRE-base | O1 su DS-03 `colore` | Eccezione `ValueError` | AS-oss (eccezione dichiarata nel codice); ⚠ A-04 |
| TC-61 | Fattore di scala | Alta | CI-97 | PRE-base | O2 su DS-02 `f`, percentuale 20 | Righe modificate ≤ 20; per ogni riga modificata post / pre ∈ [0,8; 1,2] | S (REQ-21) |
| TC-62 | Tipo intero conservato dalla scala | Alta | CI-98 | PRE-base | O2 su DS-02 `i`, percentuale 20 | La colonna resta di tipo intero | S (REQ-21) |
| TC-63 | Rifiutare una colonna non numerica (scala) | Alta | CI-99 | PRE-base | O2 su DS-03 `colore` | Eccezione `ValueError` | AS-oss (eccezione dichiarata nel codice); ⚠ A-04 |
| TC-64 | Riassegnare solo a categorie esistenti | Alta | CI-100 | PRE-base | O3 su DS-03 `colore` | Valori del risultato ⊆ {red, green, blue}; almeno una riga modificata | S (REQ-22) |
| TC-65 | Rifiutare una feature con una sola categoria | Alta | CI-101 | PRE-base | O3 su {c: 5 volte "a"} | Eccezione `ValueError` | AS-oss (la riassegnazione richiesta da REQ-22 è impossibile) |
| TC-66 | Sostituire una parola con un sinonimo | Alta | CI-102 | PRE-base | Sostituzione sul testo "happy" con il 100% di parole (metodo interno `_synonym_replacement`) | Risultato diverso da "happy" e presente tra i lemmi WordNet di "happy" | S (REQ-23) |
| TC-67 | Lasciare una parola senza sinonimi | Alta | CI-103 | PRE-base | Sostituzione sul testo "xqzw" con il 100% di parole | "xqzw" | S (REQ-23) |
| TC-68 | Numero di righe con sinonimi | Alta | CI-104 | PRE-base | O4 su {t: 20 volte "the cat is happy"}, righe 50%, parole 100% | Righe modificate tra 1 e 10 | S (REQ-23) |
| TC-69 | Percentuale di righe nulla | Alta | CI-105 | PRE-base | O4 su DS-03 `frase`, righe 0% | Risultato uguale all'input | S (REQ-23) |
| TC-70 | Lasciare invariati i valori mancanti | Alta | CI-106 | PRE-base | O4 su {t: ["good day", NaN] ripetuto 5 volte}, righe 100%, parole 100% | I 5 valori mancanti restano mancanti | AS-oss |
| TC-71 | Rifiutare una percentuale di parole fuori dominio | Alta | CI-107 | PRE-base | O4 su DS-03 `frase`, righe 10%, parole −1 e 101 | Eccezione `ValueError` | Dominio [0, 100]: S (REQ-23); tipo di eccezione AS-oss |
| TC-72 | Rumore coerente per categoria | Alta | CI-108 | PRE-base | O5 su DS-03 `colore`, percentuale 50 | Righe modificate ≤ 30; tutte le righe modificate con lo stesso valore originale hanno lo stesso valore mutato | S (REQ-24) |
| TC-73 | Rumore su testo libero | Alta | CI-110 | PRE-base | O5 su DS-03 `frase`, percentuale 20 | Righe modificate tra 1 e 12 | S (REQ-24) |
| TC-74 | Valore limite: 45 valori distinti | Alta | CI-109 | PRE-base | O5 su una colonna di 90 righe con i valori "val0"…"val44", ciascuno ripetuto 2 volte; percentuale 100 | Modalità categorica: le occorrenze modificate dello stesso valore originale hanno tutte lo stesso valore mutato | S (REQ-24) |
| TC-75 | Testo di un carattere | Alta | CI-111 | PRE-base | Rumore sul testo "a" (metodo interno `_introduce_noise`) | "a" | AS-oss |
| TC-76 | Variazione di lunghezza limitata | Alta | CI-112 | PRE-base | Testi generati di 2…30 caratteri in {a…j}, generati da hypothesis e diversi a ogni esecuzione (§1.1); rumore con `_introduce_noise` | \|lunghezza dopo − lunghezza prima\| ≤ 3 | AS-oss (da 1 a 3 operazioni di un carattere, commento del codice) |
| TC-77 | Riepilogo a console | Alta | CI-113 | PRE-base | O2 su DS-01 `age`, percentuale 20 | A console "Modified 2 rows out of 10 total rows" (int(10 · 0,20) = 2) | S (REQ-26) |

#### TM-09 – Export dei risultati

Cartella dei risultati reindirizzata in una cartella temporanea (PRE-03) e nome del dataset "adult.csv".

| ID | Obiettivo | Pr. | CI | Precondizioni | Input | Risultato atteso | Fonte |
|---|---|---|---|---|---|---|---|
| TC-78 | Schema invariato | Alta | CI-114 | PRE-base, PRE-05 | DS-08 con Gini Index 0,1 → 0,2 | Colonne del CSV prodotto = colonne di `results/results_adult.csv` (DS-06), nello stesso ordine | S (REQ-27) |
| TC-79 | Nome del file | Alta | CI-115 | PRE-base | Come TC-78 | Nome del file = `results_adult_AAAAMMGG_hhmmss.csv` | S (REQ-27) |
| TC-80 | Una riga per sintomo con differenze | Alta | CI-116 | PRE-base | DS-08 con Gini Index 0,2 → 0,5 e Shannon Entropy 2,0 → 1,5 | Due righe, nell'ordine Gini Index, Shannon Entropy; per Shannon: `symptom_difference` ≈ −0,5, `symptom_abs_difference` ≈ 0,5, `symptom_percent_change` ≈ −25,0 | S (REQ-27) |
| TC-81 | Metadati copiati | Alta | CI-117 | PRE-base | Come TC-78 | `column` = age, `dataset` = adult.csv, `column_type` = numeric, `mutation_type` = scale_values, `sensitive_attr_analyzed` = sex | S (REQ-27) |
| TC-82 | Valore di `is_sensitive` | Alta | CI-118 | PRE-base | Come TC-78 | `is_sensitive` = False su ogni riga | AS-oss ([R4] §3.5) |
| TC-83 | Saltare i sintomi `None` | Alta | CI-119 | PRE-base | DS-08 con Gini Index 0,1 → 0,2 e Kurtosis `None` → `None` | Una sola riga: Gini Index | S (REQ-28) |
| TC-84 | Saltare un sintomo senza valore post | Alta | CI-120 | PRE-base | DS-08 con Gini Index 0,1 → 0,2 e solo `pre_Skewness` = 1,0 | Una sola riga: Gini Index | AS-oss |
| TC-85 | Variazione percentuale con valore iniziale nullo | Alta | CI-121 | PRE-base | DS-08 con Gini Index 0,0 → 0,5 | `symptom_difference` ≈ 0,5; `symptom_percent_change` = 0 (l'evento entra nel CFS come "nessuna variazione") | S (REQ-27) per la differenza; variazione percentuale AS-dec (PA-01); A-02 (accettata) |
| TC-109 | Variazione percentuale con valori iniziale e finale nulli | Alta | CI-145 | PRE-base | DS-08 con Gini Index 0,0 → 0,0 | `symptom_difference` = 0; `symptom_abs_difference` = 0; `symptom_percent_change` = 0 | S (REQ-27) per le differenze; variazione percentuale AS-dec (PA-01); A-02 (accettata) |
| TC-86 | Lista dei risultati vuota | Alta | CI-122 | PRE-base | Lista vuota | Valore restituito `None`; a console "No results to export"; nessun file creato | AS-oss |
| TC-87 | Lista con soli sintomi `None` | Alta | CI-123 | PRE-base | DS-08 con solo Kurtosis `None` → `None` | Valore restituito `None`; nessun file creato | S (REQ-28); assenza del file AS-oss |
| TC-88 | Cartella dei risultati mancante | Alta | CI-124 | PRE-base; cartella `results/` assente | Come TC-78 | Eccezione `OSError` | AS-oss |

#### TM-10 – Cartelle dei dataset trasformati

| ID | Obiettivo | Pr. | CI | Precondizioni | Input | Risultato atteso | Fonte |
|---|---|---|---|---|---|---|---|
| TC-89 | Creare la cartella di una feature | Bassa | CI-125 | PRE-base | Cartella base temporanea, feature "age", timestamp "20261129_120000" | Restituito il percorso `<base>/feature_age_20261129_120000`, che esiste ed è una cartella | S (REQ-29) |
| TC-90 | Cartella già esistente | Bassa | CI-126 | PRE-base | Due chiamate con gli stessi argomenti | Nessuna eccezione | AS-oss |

#### TM-11 – Analisi statistica RQ1

Cartella dei risultati reindirizzata in una cartella temporanea (PRE-03). Le righe sono costruite da DS-09.

| ID | Obiettivo | Pr. | CI | Precondizioni | Input | Risultato atteso | Fonte |
|---|---|---|---|---|---|---|---|
| TC-91 | Aggregazione senza file | Media | CI-127 | PRE-base | Cartella vuota; `aggregate_results()` | Valore restituito `None` | AS-oss |
| TC-92 | Analisi senza dati | Media | CI-127 | PRE-base | Cartella vuota; `main()` | Nessuna eccezione; a console "No data found"; nessun file creato | AS-oss |
| TC-93 | Aggregare più file | Media | CI-128 | PRE-base | `results_adult.csv` con 2 righe, `results_bank.csv` con 1 riga; `aggregate_results()` | Aggregato di 3 righe; `results.csv` scritto con 3 righe | S (REQ-33) |
| TC-94 | Non riaggregare `results.csv` | Media | CI-129 | PRE-base | `results_adult.csv` con 1 riga; `aggregate_results()` eseguito due volte | La seconda aggregazione ha 1 riga | S (REQ-33: solo i file `results_*.csv`) |
| TC-95 | Contare una sola volta ogni evento | Media | CI-130 | PRE-base | `results_adult.csv` e `results_adult_20261129_120000.csv`, ciascuno con la stessa riga; `aggregate_results()` | Aggregato di 1 riga (ogni evento di mutazione contato una volta) | S (REQ-33, REQ-35); ⚠ A-08 |
| TC-96 | Usare `results.csv` esistente | Media | CI-131 | PRE-base | Solo `results.csv` con 5 righe (`column` = c1…c5, post = 1,1…1,5); `main()` | `fade_analysis.csv` con 5 righe | AS-oss |
| TC-97 | Nessuna riga valida | Media | CI-132 | PRE-base | `results_adult.csv` con una sola riga, `symptom_percent_change` = +∞; `main()` | L'analisi termina senza eccezioni non gestite, come nel caso senza dati (TC-92) | AS-oss; ⚠ A-09 |
| TC-98 | Soglia dei fragili | Media | CI-133 | PRE-base | `results_adult.csv` con 5 righe, `column` = c1…c5 e `symptom_percent_change` = 10, 20, 30, 40, 50; `main()` | `fade_analysis.csv` con colonne [Dataset, Feature, Mutation, CFS_Score, Is_High_Risk]; CFS_Score = 10…50; High Risk solo c5 (80° percentile = 42) | S (REQ-34); nomi delle colonne AS-oss |
| TC-99 | Valore assoluto ed esclusione degli infiniti | Media | CI-134 | PRE-base | c1 con `symptom_percent_change` −30, 10 e +∞; c2…c5 con 1; `main()` | CFS_Score di c1 ≈ 20 | S (REQ-34: valori assoluti); esclusione di +∞ AS-oss |
| TC-100 | Sensibilità dei sintomi | Media | CI-135, CI-136 | PRE-base | 6 esperimenti c1…c6: Gini Index pre 1,0, post 1,0 + *k*/10; Kurtosis pre 2,0, post 2,0; `main()` | `symptom_sensitivity_results.csv` con colonne [Symptom, Wilcoxon_p, Effect_Size_r, Trend, Non_Zero_Count, p_adj, Significant]. Gini Index: Trend = Increase, Effect_Size_r ≈ 1, Non_Zero_Count = 6. Kurtosis: Trend = Stable, Wilcoxon_p = 1 | S (REQ-35); colonne, Stable e p = 1 AS-oss |

#### TM-12 – Scenari end-to-end

Per S1: copia di `src/main.py` in una cartella temporanea con le sottocartelle `data/` e `results/`;
risposte a `input()` simulate nell'ordine indicato.

| ID | Obiettivo | Pr. | CI | Precondizioni | Input | Risultato atteso | Fonte |
|---|---|---|---|---|---|---|---|
| TC-101 | Riprodurre i risultati di riferimento | Alta | CI-137 | PRE-base, PRE-06 | DS-04 come `data/adult.csv`; risposte: "adult.csv", "income", "1" | Un solo file `results_adult_*.csv`, uguale a DS-07 (tolleranza relativa 10⁻⁹, assoluta 10⁻¹²) | AS-rif. Il riferimento contiene la limitazione A-02 (accettata): 2 righe con pre = 0, post ≠ 0 e variazione percentuale 0 (race, category_flip, Unprivileged Positive Probability e Unprivileged Group Unbalance) e 62 righe con pre = post = 0. Se A-02 venisse corretta, il riferimento andrebbe rigenerato |
| TC-102 | Esportare i dataset trasformati | Alta | CI-138 | PRE-base | Come TC-101 | Una cartella per ciascuna feature mutata: age, education, hours.per.week, race, sex, workclass (fnlwgt ed education.num escluse dalla configurazione, income è il target); in tutto 16 file `transformed_adult_<feature>_<operatore>.csv` (2 feature numeriche × 2 operatori + 4 categoriche × 3); cartelle in `results/adult/feature_<feature>_<timestamp>/` | S (REQ-03, REQ-19, REQ-29, REQ-30); ⚠ A-10 (correzione prevista dalla CR1, PA-04) |
| TC-103 | Applicare tutti gli operatori e completare | Alta | CI-139 | PRE-base | Come TC-101 | A console nessun "Error applying" e presente "FRAMEWORK EXECUTION COMPLETED SUCCESSFULLY" | S (REQ-30); testo del messaggio AS-oss |
| TC-104 | Report delle variazioni a console | Alta | CI-140 | PRE-base | Come TC-101 | Per ogni riga di variazione nel formato `- <sintomo>: <pre> -> <post> (Δ<delta>)`, con valori stampati arrotondati a 3 decimali: \|delta\| ≥ 0,010; la riga "SIGNIFICANT CHANGE" segue ogni riga con \|delta\| ≥ 0,101 e nessuna riga con \|delta\| ≤ 0,099 (con \|delta\| stampato = 0,100 l'arrotondamento non permette di decidere) | S (REQ-31) |
| TC-105 | File inesistente | Alta | CI-141 | PRE-base | Risposta "non_esiste.csv" | A console "Error loading dataset"; il programma termina con codice 1; nessun file in `results/` | AS-oss |
| TC-106 | Target inesistente | Alta | CI-142 | PRE-base | DS-04 come `data/adult.csv`; risposte "adult.csv", "non_esiste" | Il programma segnala che il target non esiste e termina; nessun file in `results/` | AS-oss (vedi A-11) |
| TC-107 | Etichetta positiva non valida | Alta | CI-143 | PRE-base | DS-04 come `data/adult.csv`; risposte "adult.csv", "income", "abc" | A console "Invalid input for positive label. Using default: 1"; l'esecuzione prosegue e termina come in TC-103 | S (REQ-32) |
| TC-108 | Riprodurre i risultati pubblicati | Alta | CI-144 | PRE-base, PRE-05 | Copia dei 4 file `results_*.csv` di DS-06 in una cartella temporanea; `main()` di `run_analysis_rq1` | `results.csv`, `fade_analysis.csv` e `symptom_sensitivity_results.csv` uguali ai file pubblicati, dopo aver ordinato le righe (chiavi: tutte le colonne; Dataset, Feature, Mutation; Symptom). L'ordine delle righe non è riproducibile (ordine dei file nel file system) | AS-rif |

---

## 3. Test procedure specification (8.4)

Omessa (§0.7, tailored conformance): i test case sono indipendenti dall'ordine di esecuzione. Le condizioni
comuni sono le precondizioni di §2.1.1.

---
## 4. Test traceability matrix

### 4.1 Requisiti → test case

| Requisito | Test model | Test case |
|---|---|---|
| REQ-01 | TM-01 | TC-01 |
| REQ-02 | TM-02, TM-12 | TC-02, TC-03, TC-04, TC-105 |
| REQ-03 | TM-03, TM-12 | TC-05…TC-10, TC-22, TC-102 |
| REQ-04 | TM-03 | TC-11…TC-16, TC-18, TC-19, TC-22 |
| REQ-05 | TM-03 | TC-17 |
| REQ-06 | TM-03 | TC-19, TC-20, TC-21 |
| REQ-07 | TM-06 | TC-38, TC-47, TC-48, TC-49 |
| REQ-08 | TM-04, TM-06 | TC-23…TC-27, TC-39, TC-40 |
| REQ-09 | TM-04, TM-06 | TC-23…TC-25, TC-27, TC-39, TC-40 |
| REQ-10 | TM-04, TM-06 | TC-23…TC-25, TC-27, TC-39, TC-40 |
| REQ-11 | TM-04, TM-06 | TC-23…TC-27, TC-39, TC-40 |
| REQ-12 | TM-06 | TC-39, TC-41, TC-42 |
| REQ-13 | TM-06 | TC-39, TC-43, TC-46 |
| REQ-14 | TM-06 | TC-39, TC-41, TC-42 |
| REQ-15 | TM-05, TM-06 | TC-28…TC-32, TC-35, TC-36, TC-37, TC-39, TC-40 |
| REQ-16 | TM-05, TM-06 | TC-33, TC-34, TC-42 |
| REQ-17 | TM-06 | TC-39, TC-40, TC-44 |
| REQ-18 | TM-06 | TC-45 |
| REQ-19 | TM-07, TM-12 | TC-50, TC-51, TC-52, TC-102 |
| REQ-20 | TM-08 | TC-55…TC-60 |
| REQ-21 | TM-08 | TC-55, TC-56, TC-57, TC-61, TC-62, TC-63 |
| REQ-22 | TM-08 | TC-55, TC-56, TC-64, TC-65 |
| REQ-23 | TM-08 | TC-55, TC-56, TC-57, TC-66…TC-71 |
| REQ-24 | TM-08 | TC-55, TC-56, TC-57, TC-72…TC-76 |
| REQ-25 | TM-08 | TC-53, TC-54 |
| REQ-26 | TM-08 | TC-77 |
| REQ-27 | TM-09, TM-12 | TC-78…TC-82, TC-84, TC-85, TC-86, TC-88, TC-101, TC-109 |
| REQ-28 | TM-09 | TC-83, TC-87 |
| REQ-29 | TM-10, TM-12 | TC-89, TC-90, TC-102 |
| REQ-30 | TM-12 | TC-101, TC-102, TC-103, TC-105, TC-106 |
| REQ-31 | TM-12 | TC-104 |
| REQ-32 | TM-12 | TC-107 |
| REQ-33 | TM-11, TM-12 | TC-91…TC-96, TC-108 |
| REQ-34 | TM-09, TM-11, TM-12 | TC-85, TC-97, TC-98, TC-99, TC-108, TC-109 |
| REQ-35 | TM-11, TM-12 | TC-95, TC-100, TC-108 |

### 4.2 Test case → coverage item → metodo di test

I percorsi dei metodi sono relativi a `tests/`. Le istanze parametrizzate di un metodo sono indicate tra
parentesi quadre. Ogni test case ha almeno un metodo. I test case con un'anomalia aperta (⚠, §5.1.1) sono
implementati con il risultato atteso della specifica e marcati `xfail(strict=True)` e `bug_noto`: oggi
falliscono come previsto, e un successo inatteso (anomalia corretta) viene segnalato. Nel codice, ogni metodo
è preceduto da un commento con l'identificativo del test case.

| Test case | Test model | Coverage item | Requisiti | Metodo pytest |
|---|---|---|---|---|
| TC-01 | TM-01 | CI-01…CI-08 | REQ-01 | `test_smoke.py::test_modulo_importabile` [8 moduli] |
| TC-02 | TM-02 | CI-09 | REQ-02 | `unit/test_loader.py::test_carica_un_csv_valido` |
| TC-03 | TM-02 | CI-10 | REQ-02 | `unit/test_loader.py::test_file_inesistente_solleva_file_not_found` |
| TC-04 | TM-02 | CI-11 | REQ-02 | `unit/test_loader.py::test_file_vuoto_solleva_value_error` |
| TC-05 | TM-03 | CI-12 | REQ-03 | `unit/test_preprocessor.py::test_carica_la_configurazione_dei_dataset` |
| TC-06 | TM-03 | CI-13 | REQ-03 | `unit/test_preprocessor.py::test_configurazione_mancante_usa_i_valori_di_default` |
| TC-07 | TM-03 | CI-14 | REQ-03 | `unit/test_preprocessor.py::test_senza_nome_dataset_non_toglie_nulla` |
| TC-08 | TM-03 | CI-15 | REQ-03 | `unit/test_preprocessor.py::test_toglie_le_feature_configurate_per_adult` |
| TC-09 | TM-03 | CI-17 | REQ-03 | `unit/test_preprocessor.py::test_dataset_sconosciuto_usa_la_configurazione_default` |
| TC-10 | TM-03 | CI-16 | REQ-03 | `unit/test_preprocessor.py::test_feature_configurata_ma_assente_viene_ignorata` |
| TC-11 | TM-03 | CI-19 | REQ-04 | `unit/test_preprocessor.py::test_punto_interrogativo_trattato_come_mancante` |
| TC-12 | TM-03 | CI-20 | REQ-04 | `unit/test_preprocessor.py::test_righe_con_nan_eliminate` |
| TC-13 | TM-03 | CI-21 | REQ-04 | `unit/test_preprocessor.py::test_missing_handled_conta_le_celle_non_le_righe` |
| TC-14 | TM-03 | CI-22 | REQ-04 | `unit/test_preprocessor.py::test_colonna_numerica_con_punto_interrogativo_resta_testo` |
| TC-15 | TM-03 | CI-18 | REQ-04 | `unit/test_preprocessor.py::test_senza_valori_mancanti_restituisce_una_copia_uguale` |
| TC-16 | TM-03 | CI-26 | REQ-04 | `unit/test_preprocessor.py::test_non_modifica_il_dataframe_originale` |
| TC-17 | TM-03 | CI-23 | REQ-05 | `unit/test_preprocessor.py::test_tutte_le_righe_mancanti_solleva_value_error` |
| TC-18 | TM-03 | CI-24 | REQ-04 | `unit/test_preprocessor.py::test_dataframe_vuoto_solleva_value_error` |
| TC-19 | TM-03 | CI-25 | REQ-04, REQ-06 | (a) `unit/test_preprocessor.py::test_input_non_dataframe_solleva_type_error`; (b) `unit/test_preprocessor.py::test_pulizia_rifiuta_input_non_dataframe` |
| TC-20 | TM-03 | CI-27 | REQ-06 | `unit/test_preprocessor.py::test_pulizia_non_applica_il_one_hot_encoding` |
| TC-21 | TM-03 | CI-28 | REQ-06 | `unit/test_preprocessor.py::test_pulizia_azzera_le_statistiche_a_ogni_chiamata` |
| TC-22 | TM-03 | CI-29 | REQ-03, REQ-04 | `unit/test_preprocessor.py::test_pulizia_dei_dataset_reali` [4 dataset] |
| TC-23 | TM-04 | CI-30, CI-34, CI-38, CI-42 | REQ-08…REQ-11 | `unit/test_symptom_calculator.py::TestGini::test_serie_vuota_vale_zero`, `TestShannon::test_serie_vuota_vale_zero`, `TestSimpson::test_serie_vuota_vale_zero`, `TestImbalanceRatio::test_serie_vuota_vale_zero` |
| TC-24 | TM-04 | CI-31, CI-35, CI-39, CI-43 | REQ-08…REQ-11 | `unit/test_symptom_calculator.py::TestGini::test_una_sola_categoria_vale_zero`, `TestShannon::test_una_sola_categoria_vale_zero`, `TestSimpson::test_una_sola_categoria_vale_uno`, `TestImbalanceRatio::test_una_sola_categoria_vale_uno` |
| TC-25 | TM-04 | CI-32, CI-36, CI-40, CI-44 | REQ-08…REQ-11 | `unit/test_symptom_calculator.py::TestGini::test_distribuzione_uniforme_vale_zero`, `TestShannon::test_uniforme_su_quattro_categorie_vale_ln4`, `TestSimpson::test_uniforme_su_quattro_categorie`, `TestImbalanceRatio::test_distribuzione_uniforme_vale_uno` |
| TC-26 | TM-04 | CI-33, CI-45 | REQ-08, REQ-11 | `unit/test_symptom_calculator.py::TestGini::test_distribuzione_sbilanciata`, `TestImbalanceRatio::test_distribuzione_sbilanciata` |
| TC-27 | TM-04 | CI-46…CI-49 | REQ-08…REQ-11 | `unit/test_symptom_calculator.py::test_proprieta_delle_metriche_di_diversita` |
| TC-28 | TM-05 | CI-54 | REQ-15 | `unit/test_symptom_calculator.py::test_gruppi_feature_categorica_binaria` |
| TC-29 | TM-05 | CI-54, CI-56 | REQ-15 | `unit/test_symptom_calculator.py::test_gruppi_a_parita_di_tasso_vince_il_primo_in_ordine` |
| TC-30 | TM-05 | CI-55, CI-56 | REQ-15 | `unit/test_symptom_calculator.py::test_numerica_con_pochi_valori_trattata_come_categorica` |
| TC-31 | TM-05 | CI-52 | REQ-15 | `unit/test_symptom_calculator.py::test_numerica_con_molti_valori_divisa_sulla_mediana` |
| TC-32 | TM-05 | CI-53 | REQ-15 | `unit/test_symptom_calculator.py::test_split_alla_mediana_con_meta_alta_svantaggiata` |
| TC-33 | TM-05 | CI-51 | REQ-16 | `unit/test_symptom_calculator.py::test_split_alla_mediana_con_una_meta_vuota_restituisce_none` |
| TC-34 | TM-05 | CI-57 | REQ-16 | `unit/test_symptom_calculator.py::test_nessuna_disparita_restituisce_none` |
| TC-35 | TM-05 | CI-50 | REQ-15 | `unit/test_symptom_calculator.py::test_feature_inesistente_solleva_errore` |
| TC-36 | TM-05 | CI-58 | REQ-15 | `unit/test_symptom_calculator.py::test_valore_limite_20_valori_distinti_trattata_come_categorica` |
| TC-37 | TM-05 | CI-59 | REQ-15 | `unit/test_symptom_calculator.py::test_valore_limite_21_valori_distinti_divisa_sulla_mediana` |
| TC-38 | TM-06 | CI-60 | REQ-07 | `unit/test_symptom_calculator.py::test_restituisce_esattamente_i_13_sintomi` |
| TC-39 | TM-06 | CI-61 | REQ-08…REQ-17 | `unit/test_symptom_calculator.py::test_sintomi_feature_categorica_binaria` |
| TC-40 | TM-06 | CI-62, CI-37, CI-41 | REQ-08…REQ-11, REQ-17 | `unit/test_symptom_calculator.py::test_sintomi_feature_categorica_multiclasse` |
| TC-41 | TM-06 | CI-63 | REQ-12, REQ-14 | `unit/test_symptom_calculator.py::test_sintomi_feature_numerica` |
| TC-42 | TM-06 | CI-64 | REQ-12, REQ-14, REQ-16 | `unit/test_symptom_calculator.py::test_sintomi_senza_gruppi_inferibili` |
| TC-43 | TM-06 | CI-65 | REQ-13 | `unit/test_symptom_calculator.py::test_mutual_information_con_target_numerico` |
| TC-44 | TM-06 | CI-66 | REQ-17 | `unit/test_symptom_calculator.py::test_sbilanciamento_con_tasso_positivo_globale_nullo_vale_zero` |
| TC-45 | TM-06 | CI-67 | REQ-18 | `unit/test_symptom_calculator.py::test_positive_label_viene_rispettato` |
| TC-46 | TM-06 | CI-68 | REQ-13 | `unit/test_symptom_calculator.py::test_mutual_information_ripetibile_con_seed` |
| TC-47 | TM-06 | CI-69 | REQ-07 | `unit/test_symptom_calculator.py::test_costruttore_rifiuta_input_non_dataframe` |
| TC-48 | TM-06 | CI-70 | REQ-07 | `unit/test_symptom_calculator.py::test_costruttore_rifiuta_target_inesistente` |
| TC-49 | TM-06 | CI-71 | REQ-07 | `unit/test_symptom_calculator.py::test_costruttore_lavora_su_una_copia` |
| TC-50 | TM-07 | CI-72 | REQ-19 | `unit/test_analysis_helpers.py::test_colonna_numerica_riceve_gli_operatori_numerici` |
| TC-51 | TM-07 | CI-73 | REQ-19 | `unit/test_analysis_helpers.py::test_colonna_di_testo_riceve_gli_operatori_testuali` |
| TC-52 | TM-07 | CI-74 | REQ-19 | `unit/test_analysis_helpers.py::test_colonna_booleana_riceve_gli_operatori_numerici`, `test_colonna_booleana_rifiutata_dagli_operatori_numerici` [2 operatori] |
| TC-53 | TM-08 | CI-75…CI-79 | REQ-25 | `unit/test_mutation_operator.py::test_non_modifica_il_dataframe_originale` [5 operatori] |
| TC-54 | TM-08 | CI-75…CI-79 | REQ-25 | `unit/test_mutation_operator.py::test_modifica_solo_la_colonna_scelta` [5 operatori] |
| TC-55 | TM-08 | CI-80…CI-84 | REQ-20…REQ-24 | `unit/test_mutation_operator.py::test_colonna_inesistente_solleva_value_error` [5 operatori] |
| TC-56 | TM-08 | CI-85…CI-89 | REQ-20…REQ-24 | `unit/test_mutation_operator.py::test_ripetibile_con_lo_stesso_seed` [5 operatori] |
| TC-57 | TM-08 | CI-90…CI-93 | REQ-20, REQ-21, REQ-23, REQ-24 | `unit/test_mutation_operator.py::test_percentuale_fuori_intervallo_solleva_value_error` [4 operatori × 2 valori] |
| TC-58 | TM-08 | CI-94 | REQ-20 | `unit/test_mutation_operator.py::test_incremento_float_entro_il_5_percento_del_range` |
| TC-59 | TM-08 | CI-95 | REQ-20 | `unit/test_mutation_operator.py::test_incremento_intero_mantiene_il_tipo_ed_entro_il_5_percento_del_range` |
| TC-60 | TM-08 | CI-96 | REQ-20 | `unit/test_mutation_operator.py::test_incremento_su_colonna_non_numerica_viene_rifiutato` |
| TC-61 | TM-08 | CI-97 | REQ-21 | `unit/test_mutation_operator.py::test_scala_float_con_fattore_tra_0_8_e_1_2` |
| TC-62 | TM-08 | CI-98 | REQ-21 | `unit/test_mutation_operator.py::test_scala_intera_mantiene_il_tipo` |
| TC-63 | TM-08 | CI-99 | REQ-21 | `unit/test_mutation_operator.py::test_scala_su_colonna_non_numerica_viene_rifiutata` |
| TC-64 | TM-08 | CI-100 | REQ-22 | `unit/test_mutation_operator.py::test_flip_usa_solo_categorie_esistenti` |
| TC-65 | TM-08 | CI-101 | REQ-22 | `unit/test_mutation_operator.py::test_flip_con_una_sola_categoria_solleva_value_error` |
| TC-66 | TM-08 | CI-102 | REQ-23 | `unit/test_mutation_operator.py::test_sostituzione_con_un_sinonimo_di_wordnet` |
| TC-67 | TM-08 | CI-103 | REQ-23 | `unit/test_mutation_operator.py::test_parola_senza_sinonimi_resta_uguale` |
| TC-68 | TM-08 | CI-104 | REQ-23 | `unit/test_mutation_operator.py::test_sinonimi_modificano_al_massimo_la_percentuale_di_righe` |
| TC-69 | TM-08 | CI-105 | REQ-23 | `unit/test_mutation_operator.py::test_sinonimi_con_percentuale_zero_non_cambiano_nulla` |
| TC-70 | TM-08 | CI-106 | REQ-23 | `unit/test_mutation_operator.py::test_sinonimi_lasciano_invariati_i_valori_mancanti` |
| TC-71 | TM-08 | CI-107 | REQ-23 | `unit/test_mutation_operator.py::test_sinonimi_percentuale_di_parole_fuori_intervallo_solleva_value_error` [2 valori] |
| TC-72 | TM-08 | CI-108 | REQ-24 | `unit/test_mutation_operator.py::test_rumore_categorico_coerente_per_categoria` |
| TC-73 | TM-08 | CI-110 | REQ-24 | `unit/test_mutation_operator.py::test_rumore_su_testo_libero` |
| TC-74 | TM-08 | CI-109 | REQ-24 | `unit/test_mutation_operator.py::test_rumore_con_45_valori_distinti_resta_categorico` |
| TC-75 | TM-08 | CI-111 | REQ-24 | `unit/test_mutation_operator.py::test_rumore_lascia_invariati_i_testi_di_un_carattere` |
| TC-76 | TM-08 | CI-112 | REQ-24 | `unit/test_mutation_operator.py::test_rumore_cambia_la_lunghezza_al_massimo_di_3` |
| TC-77 | TM-08 | CI-113 | REQ-26 | `unit/test_mutation_operator.py::test_riepilogo_indica_quante_righe_sono_cambiate` |
| TC-78 | TM-09 | CI-114 | REQ-27 | `unit/test_result_handlers.py::test_schema_uguale_ai_risultati_committati` |
| TC-79 | TM-09 | CI-115 | REQ-27 | `unit/test_result_handlers.py::test_nome_del_file` |
| TC-80 | TM-09 | CI-116 | REQ-27 | `unit/test_result_handlers.py::test_una_riga_per_sintomo_con_differenze_calcolate` |
| TC-81 | TM-09 | CI-117 | REQ-27 | `unit/test_result_handlers.py::test_metadati_copiati_dal_risultato` |
| TC-82 | TM-09 | CI-118 | REQ-27 | `unit/test_result_handlers.py::test_is_sensitive_sempre_false` |
| TC-83 | TM-09 | CI-119 | REQ-28 | `unit/test_result_handlers.py::test_sintomi_con_valore_none_vengono_saltati` |
| TC-84 | TM-09 | CI-120 | REQ-27 | `unit/test_result_handlers.py::test_sintomo_presente_solo_prima_viene_saltato` |
| TC-85 | TM-09 | CI-121 | REQ-27, REQ-34 | `unit/test_result_handlers.py::test_variazione_percentuale_con_valore_iniziale_zero_vale_zero` |
| TC-86 | TM-09 | CI-122 | REQ-27 | `unit/test_result_handlers.py::test_nessun_risultato_non_crea_file` |
| TC-87 | TM-09 | CI-123 | REQ-28 | `unit/test_result_handlers.py::test_solo_sintomi_none_non_crea_file` |
| TC-88 | TM-09 | CI-124 | REQ-27 | `unit/test_result_handlers.py::test_cartella_results_mancante_solleva_os_error` |
| TC-89 | TM-10 | CI-125 | REQ-29 | `unit/test_file_utils.py::test_crea_la_cartella_della_feature` |
| TC-90 | TM-10 | CI-126 | REQ-29 | `unit/test_file_utils.py::test_chiamata_due_volte_non_da_errore` |
| TC-91 | TM-11 | CI-127 | REQ-33 | `unit/test_run_analysis_rq1.py::test_nessun_file_restituisce_none` |
| TC-92 | TM-11 | CI-127 | REQ-33 | `unit/test_run_analysis_rq1.py::test_senza_dati_termina_con_messaggio` |
| TC-93 | TM-11 | CI-128 | REQ-33 | `unit/test_run_analysis_rq1.py::test_unisce_i_file_e_scrive_results_csv` |
| TC-94 | TM-11 | CI-129 | REQ-33 | `unit/test_run_analysis_rq1.py::test_results_csv_non_viene_riaggregato` |
| TC-95 | TM-11 | CI-130 | REQ-33, REQ-35 | `unit/test_run_analysis_rq1.py::test_ogni_evento_contato_una_sola_volta` |
| TC-96 | TM-11 | CI-131 | REQ-33 | `unit/test_run_analysis_rq1.py::test_senza_file_results_usa_results_csv_esistente` |
| TC-97 | TM-11 | CI-132 | REQ-34 | `unit/test_run_analysis_rq1.py::test_csv_senza_righe_valide_non_va_in_crash` |
| TC-98 | TM-11 | CI-133 | REQ-34 | `unit/test_run_analysis_rq1.py::test_cfs_e_soglia_del_20_percento` |
| TC-99 | TM-11 | CI-134 | REQ-34 | `unit/test_run_analysis_rq1.py::test_cfs_usa_il_valore_assoluto_e_scarta_gli_infiniti` |
| TC-100 | TM-11 | CI-135, CI-136 | REQ-35 | `unit/test_run_analysis_rq1.py::test_sensibilita_dei_sintomi` |
| TC-101 | TM-12 | CI-137 | REQ-27, REQ-30 | `golden/test_golden_main.py::test_risultati_uguali_al_riferimento` |
| TC-102 | TM-12 | CI-138 | REQ-03, REQ-19, REQ-29, REQ-30 | `golden/test_golden_main.py::test_dataset_trasformati_esportati` |
| TC-103 | TM-12 | CI-139 | REQ-30 | `golden/test_golden_main.py::test_nessun_operatore_fallisce` |
| TC-104 | TM-12 | CI-140 | REQ-31 | `golden/test_golden_main.py::test_report_delle_variazioni_a_console` |
| TC-105 | TM-12 | CI-141 | REQ-02, REQ-30 | `sistema/test_main_input.py::test_file_inesistente` |
| TC-106 | TM-12 | CI-142 | REQ-30 | `sistema/test_main_input.py::test_target_inesistente` |
| TC-107 | TM-12 | CI-143 | REQ-32 | `sistema/test_main_input.py::test_etichetta_positiva_non_valida_usa_il_default` |
| TC-108 | TM-12 | CI-144 | REQ-33, REQ-34, REQ-35 | `unit/test_run_analysis_rq1.py::test_riproduce_i_risultati_committati` |
| TC-109 | TM-09 | CI-145 | REQ-27, REQ-34 | `unit/test_result_handlers.py::test_variazione_percentuale_con_valori_iniziale_e_finale_zero_vale_zero` |

---

## 5. Anomalie e punti aperti

### 5.1 Anomalie

Comportamenti del sistema attuale che si discostano dalla specifica. Gli identificatori A-xx sono stabili;
le anomalie sono divise in due gruppi in base alla decisione del gruppo (§5.2).

#### 5.1.1 Anomalie aperte (⚠)

Non sono fissate come risultati attesi: il test case riporta il comportamento richiesto.

| ID | Test case | Risultato atteso (specifica) | Comportamento osservato | Rif. |
|---|---|---|---|---|
| A-01 | TC-45 | I tassi positivi usano l'etichetta `positive_label` | `positive_label` è ignorato: il tasso è la media della colonna target, che vale solo per un target 0/1 | [R4] §3.4, rischio R3 |
| A-03 | TC-59 | Su una colonna intera lo scostamento resta entro ±5% del range | Il valore modificato è riconvertito a intero per troncamento: lo scostamento può superare il 5% del range fino a 1 unità | [R4] §3.3 |
| A-04 | TC-60, TC-63 | Una colonna non numerica è rifiutata con `ValueError`, come dichiarato nel codice | Con pandas ≥ 3 il controllo del tipo solleva `TypeError` prima del controllo previsto | – |
| A-08 | TC-95 | Ogni evento di mutazione è contato una volta | Dopo una nuova esecuzione di `main.py` sono aggregati sia il file per dataset sia quello con timestamp: gli eventi sono contati due volte | [R4] rischio R5 |
| A-09 | TC-97 | L'analisi termina in modo controllato anche senza righe valide | `KeyError` non gestito | [R4] rischio R12 |
| A-10 | TC-102 | Dataset trasformati in `results/{dataset}/feature_{feature}_{timestamp}/` | Sono scritti in `results/feature_{feature}_{timestamp}/`, senza la cartella del dataset. La correzione è prevista dalla CR1 (PA-04) | [R4] rischio R4; [R5] CR1 §4; PA-04 |
| A-11 | TC-106 | (Nessun requisito) | Con un target inesistente il programma termina con un'eccezione non gestita, mentre un file inesistente (TC-105) produce un messaggio: gestione degli errori incoerente | – |

#### 5.1.2 Limitazioni accettate

Il gruppo ha deciso di conservare questi comportamenti durante il refactoring (§5.2): il risultato atteso
dei test case è il comportamento attuale (AS-dec). Per ciascuna limitazione è indicata una possibile
soluzione, che richiederebbe una correzione approvata a parte, in un commit separato dal refactoring
([R5] CR1 §4).

| ID | Test case | Specifica | Comportamento conservato | Possibile soluzione | Decisione |
|---|---|---|---|---|---|
| A-02 | TC-85, TC-109, TC-101 | Con valore iniziale 0 la variazione percentuale non è definita | Vale 0, sia con post ≠ 0 sia con post = 0: l'evento entra nel CFS come "nessuna variazione". Nei risultati pubblicati (D2) le righe con pre = 0 e post ≠ 0 sono 53 (adult 6, bank 0, compas 21, diabetic 26) e quelle con pre = post = 0 sono 886; nel riferimento del golden master sono 2 e 62 | NaN quando pre = 0 e post ≠ 0, 0 quando pre = post = 0; in `run_analysis_rq1` scartare i NaN solo per il CFS e non per il test di Wilcoxon. Cambierebbe i risultati di D2: il riferimento del golden master andrebbe rigenerato | PA-01; [R5] CR1 §4 (compatibilità con D2) |
| A-05 | TC-52 | A una colonna booleana sono associati operatori applicabili (REQ-19) | Sono associati i 2 operatori numerici, che la rifiutano con `ValueError`; `main.py` cattura l'errore e la colonna non viene mai mutata, senza un avviso esplicito | In `get_applicable_operators` riconoscere le colonne booleane prima del controllo numerico e associare loro `category_flip`, l'unico operatore categorico che ha effetto su un valore binario (`add_noise` e `replace_synonyms` la lasciano invariata). Nessun impatto su D2: i 4 dataset non hanno colonne booleane | PA-02 |
| A-06 | TC-14 | Il `?` è un valore mancante (REQ-04): dopo la sua rimozione una colonna di soli numeri è trattata come numerica | La colonna resta testuale: a valle riceve gli operatori categorici e i sintomi delle feature categoriche, senza un avviso esplicito | Dopo la pulizia riconvertire in numeri le colonne che contengono solo valori numerici, oppure leggere il CSV indicando `?` come valore mancante. Nessun impatto su D2: nei 4 dataset il `?` compare solo in colonne testuali (adult: `workclass`, `occupation`, `native.country`; diabetic: `race`) | PA-03 |
| A-07 | TC-44 | Con tasso positivo globale 0 gli indici di sbilanciamento non sono definiti (rapporto 0/0) | Valgono 0 | NaN, come per A-02. Nessun impatto su D2: in tutti e 4 i dataset il target ha esempi positivi | PA-01 |

### 5.2 Punti aperti

Tutti i punti aperti della v0.1 sono stati decisi dal gruppo il 2026-12-05.

| ID | Questione | Decisione | Test case interessati |
|---|---|---|---|
| PA-01 | Come rappresentare i valori non definiti (variazione percentuale con pre = 0, sbilanciamento con tasso globale 0) | Si conserva il comportamento attuale (0), per compatibilità con i risultati pubblicati D2, come propone [R5] CR1 §4. A-02 e A-07 diventano limitazioni accettate (§5.1.2). TM-09 separa i casi pre = 0 con post ≠ 0 (CI-121) e con post = 0 (CI-145) | TC-44, TC-85, TC-101, TC-109 |
| PA-02 | Quali operatori applicare alle feature booleane | Si conserva il comportamento attuale; A-05 diventa una limitazione accettata, con la possibile soluzione in §5.1.2 | TC-52 |
| PA-03 | Se una colonna numerica che conteneva `?` debba tornare numerica dopo la pulizia | Si conserva il comportamento attuale; A-06 diventa una limitazione accettata, con la possibile soluzione in §5.1.2 | TC-14 |
| PA-04 | Se correggere il codice o il README sul percorso dei dataset trasformati | Si corregge il codice, come propone [R5] CR1 §4: la modifica riguarda solo l'organizzazione dei file, non il contenuto dei risultati. A-10 resta aperta finché la correzione non è implementata. Da scegliere in quella occasione il formato della cartella: con timestamp (`results/{dataset}/feature_{feature}_{timestamp}/`, [R3] *Outputs* 2) o senza (`results/{dataset}/feature_{feature}/`, [R3] *Results Structure* e cartella `results/` versionata) | TC-102 |
| PA-05 | Se promuovere a requisiti le scelte non documentate nel README (logaritmo naturale per Shannon; curtosi di Pearson e asimmetria corrette per il bias; scelta della prima categoria tra pari merito) | Restano comportamento osservato (AS-oss). Sono scelte da conservare nel refactoring, perché determinano i valori dei risultati pubblicati D2 | TC-25, TC-29, TC-30, TC-36, TC-41 |
| PA-06 | Aggiornare [R3] *Architecture*, che cita un one-hot encoding non più applicato (REQ-06) | Nessuna modifica al documento: la CR1 rimuove il codice morto del one-hot encoding e aggiorna la sezione *Architecture* del README ([R5] CR1 §3.2) | TC-20 |
| PA-07 | [R3] *Statistical Analysis* (Part B) cita tre varianti del CFS (`CFS_Mean`, `CFS_Median`, `Max_Symptom_Change`), ma `fade_analysis.csv` esporta solo `CFS_Score`, cioè la media; mediana e massimo sono calcolati e non usati | Non è un'anomalia: il README dice che le varianti sono calcolate, non esportate. La descrizione va chiarita nell'aggiornamento del README previsto dalla CR1; il calcolo non usato può essere rimosso dal refactoring | TC-98 |
