# CR1 – Componenti registrabili e configurabili + refactoring generale

## 0. Scheda

| Campo | Valore |
|---|---|
| ID | CR1 |
| Titolo | Operatori di mutazione e sintomi come componenti registrabili e configurabili; refactoring generale del codice |
| Versione | 1.2 |
| Data | 2026-11-17 |
| Stato | Approvata |
| Approvazione | 2026-11-25, Dott. Alfonso Cannavale per e-mail (in copia il Prof. Andrea De Lucia); accolte le soluzioni proposte per le decisioni aperte (§4) |
| Priorità | Alta (prerequisito di CR2 e CR3) |
| Tipo di manutenzione | Preventiva / perfettiva (ristrutturazione) |
| Autori | Gruppo FADE ISTA 2026/27 |
| Baseline | commit `33a9dd3`, branch `Management` |
| Dipende da | Test preliminari di caratterizzazione ([panoramica §4](../00_panoramica.md)) |
| Abilita | CR2, CR3 |

Convenzioni (profondità B/M/A/N/X, SIS/CIS) e vincoli trasversali: [00_panoramica.md](../00_panoramica.md).
Componenti e rischi: [01_reverse_engineering.md](../../01_reverse_engineering.md).

## 1. Descrizione e motivazione

Oggi gli operatori di mutazione e i sintomi sono cablati nel codice:

- gli operatori sono metodi di un'unica classe (C6), scelti in `main.py` con una catena `if/elif` sui
  nomi e filtrati da una lista separata in C7. Aggiungere un operatore richiede di modificare almeno tre
  punti (R6);
- i 13 sintomi sono calcolati da un unico metodo di C5, e le soglie (20 valori distinti, percentuali di
  mutazione, 45 valori, 80° percentile…) sono hard-coded in più file (R7);
- `main.py` è uno script monolitico dentro `if __name__ == '__main__'`, senza funzioni testabili (R1);
  calcolo, I/O e stampe a console sono mescolati;
- ci sono codice morto (R8, ≈200 LOC) e dipendenze pesanti inutilizzate (R9: torch, tensorflow,
  transformers, …), che rendono l'installazione lenta e fragile;
- la casualità usa `random` e `np.random` globali, senza un punto unico di controllo (R2).

**Beneficio atteso:** un nucleo che non conosce i singoli componenti, in cui aggiungere un operatore o
un sintomo significa scrivere una classe e registrarla; parametri esposti in modo uniforme; codice
diviso in moduli testabili. È la base su cui poggiano la CR2 (configurazione e seed) e la CR3
(estensione).

## 2. Cambiamento proposto

**In perimetro:**

1. **Interfacce comuni e registro.** Una classe base astratta per gli operatori
   (`name`, `is_applicable(series)`, `apply(df, col, rng, **params)`) e una per i sintomi
   (`name`, `category`, `is_applicable(series)`, `compute(ctx, feature)`); un registro generico con
   decoratore `@register`. Il nucleo itera sul registro invece di usare nomi cablati.
2. **Parametri dichiarati dai componenti.** Ogni componente dichiara i propri parametri con i default
   attuali; i valori hard-coded diventano quei default. L'esposizione tramite CLI e file è compito della
   CR2.
3. **Refactoring generale** (indicazione del tutor):
   - scomposizione di `main.py` in runner (ciclo baseline → mutazione → ricalcolo), I/O e reporting a
     console; resta un entry point di poche righe, **ancora interattivo** fino alla CR2;
   - separazione delle responsabilità: `_show_comparison` e le stampe passano al reporting;
   - rimozione del codice morto (R8) e delle dipendenze inutili (R9);
   - centralizzazione di path e soglie;
   - **iniezione del generatore casuale** (`numpy.random.Generator`) al posto delle chiamate globali;
   - sostituzione di `is_categorical_dtype`, deprecato (R12).

**Architettura target (indicativa):**

```
src/
  fade/
    core/
      runner.py          # ciclo baseline -> mutazione -> ricalcolo (ex corpo di main.py)
      registry.py        # registro generico (decoratore @register)
      context.py         # dataset, target, positive_label, rng, parametri
    mutation/
      base.py            # MutationOperator (classe astratta)
      numeric.py         # increment_decrement_feature, scale_values
      categorical.py     # category_flip, replace_synonyms, add_noise
    symptoms/
      base.py            # Symptom (classe astratta)
      distribution.py    # Gini, Shannon, Simpson, Imbalance Ratio, Kurtosis, Skewness
      relationship.py    # Mutual Information, Kendall Tau
      group_fairness.py  # DSP, UPP, PPP, Unpriv/Priv Group Unbalance
      groups.py          # inferenza dei gruppi (ex infer_group_conditions)
    data/
      loader.py, preprocessor.py
    io/
      results_writer.py  # ex result_handlers + export dei dataset trasformati
      paths.py
    reporting/
      console.py         # stampe dei delta e confronti pre/post
  main.py                # entry point sottile
  statistical_analysis/run_analysis_rq1.py
```

In fase di progettazione questa architettura sarà espressa come evoluzione dei package e class diagram
estratti (§2.4–2.5 del documento di reverse engineering).

**Fuori perimetro:**

- CLI non interattiva, file di configurazione dell'esecuzione e seed (CR2);
- nuovi operatori o sintomi (CR3);
- plugin esterni (entry point di setuptools): basta un registro interno;
- modifiche alle formule dei sintomi, allo schema CSV e ai nomi esistenti (vincoli trasversali).

## 3. Analisi d'impatto preliminare

### 3.1 SIS

C1 `main.py`, C5 `symptom_calculator.py`, C6 `mutation_operator.py`, C7 `analysis_helpers.py`: sono i
moduli che contengono dispatch, nomi cablati e parametri hard-coded, e vengono modificati direttamente.

### 3.2 CIS con profondità

| Comp. | File | Prof. | Cosa cambia |
|---|---|---|---|
| C1 | `main.py` | **A** | Il corpo (≈200 LOC) passa a `core/runner.py` e `reporting/console.py`; il dispatch `if/elif` è sostituito dal registro; l'export dei dataset trasformati passa a `io/`. Resta un entry point di poche righe |
| C5 | `analysis/symptom_calculator.py` | **A** | Il metodo unico `calculate_symptoms_for_feature` è scomposto in 13 componenti registrati; l'inferenza dei gruppi va in un modulo a sé; le soglie diventano parametri. Le formule restano identiche |
| C6 | `mutation/mutation_operator.py` | **A** | La classe unica con 5 metodi diventa 5 classi con base astratta; RNG iniettato; `_show_comparison` passa al reporting; rimozione di `import torch`; percentuali e soglia dei 45 valori come parametri |
| C7 | `utils/analysis_helpers.py` | **X / A** | `get_applicable_operators` è sostituita da `is_applicable` + registro. `get_user_defined_conditions` (non usata): da rimuovere o da spostare in `groups.py` (§4) |
| C3 | `data/preprocessor.py` | **M** | Rimozione del codice morto (one-hot encoding, `fit`/`transform`/`fit_transform`/`apply_temporary_encoding`, `get_preprocessing_summary`: ≈120 LOC); sostituzione di `is_categorical_dtype`; path del config centralizzato |
| C8 | `utils/result_handlers.py` | **M** | Rimozione di `generate_comprehensive_final_dataset` (non usata); il risultato passa da dict con prefissi `pre_`/`post_` a oggetto strutturato; **schema CSV invariato** |
| C9 | `utils/file_utils.py` | **M / X** | Rimozione di `export_transformed_datasets_hierarchical` (non usata); il resto confluisce in `io/` |
| C2 | `data/loader.py` | **B** | Spostamento e import |
| C4 | `config/dataset_config.json` | **B** | Contenuto invariato; letto tramite il modulo dei path |
| C10 | `statistical_analysis/run_analysis_rq1.py` | **B** | Scomposizione in funzioni per renderlo testabile; correzione di R5 se approvata (§4). Logica statistica invariata |
| — | `requirements.txt` | **M** | Rimozione di torch, tensorflow, transformers, flax, tf-keras, sentencepiece, matplotlib; requisiti di sviluppo separati |
| — | `README.md` | **M** | Sezioni Architecture, Project Structure, Workflow |
| — | `tests/` | **M** | Aggiornamento degli import; rigenerazione controllata del golden master |
| D2 | `results/` | — | Nessun impatto, grazie al vincolo sullo schema CSV |

Dipendenze seguite per il CIS: C1 → C5, C6, C7, C8, C9 (import); nomi di operatori e sintomi → CSV →
C10 (stringhe e file, contenuti dal vincolo trasversale); C3 → C4 (file).

### 3.3 Dimensione

Circa il **75–80% del codice sorgente** (≈1.300 delle ≈1.700 LOC) viene toccato, di cui ≈900 LOC in
profondità alta (C1, C5, C6, C7). Il codice nuovo riguarda soprattutto `core/`, le classi base e il
registro.

### 3.4 Revisioni dell'analisi d'impatto

Le stime dei §3.1–3.3 sono quelle approvate e restano invariate come riferimento. Le revisioni successive
si registrano qui: le stime dell'analisi d'impatto sono indicative e si possono cambiare, purché
registrato (§4 del [piano di gestione della configurazione](../../00_piano_gestione_configurazione.md)).
Alla chiusura della CR precisione e recall si calcolano sia sulla stima approvata sia sull'ultima
revisione.

#### Revisione 1 – 2026-12-14

Proposta da Manuel Giordano, da rivedere con il gruppo.

**SIS**

| | Componenti |
|---|---|
| Approvato (§3.1) | C1, C5, C6, C7 |
| Rivisto | C1, C2, C3, C5, C6, C7, C8, C9, C10, `requirements.txt`, `README.md` |

Motivo: lo SIS comprende i componenti modificati direttamente per realizzare la CR
([panoramica §2](../00_panoramica.md)). Quello approvato copre solo registro e parametri, ma il §2 modifica
direttamente anche:

- C3: codice morto e `is_categorical_dtype`;
- C8: codice morto e oggetto risultato;
- C9: codice morto;
- C10: scomposizione in funzioni e correzione di R5;
- C2: spostamento, più stampa e rilancio dell'eccezione (S33 del
  [catalogo](CR1_catalogo_refactoring.md));
- `requirements.txt` (R9) e `README.md`.

C4 resta fuori, perché il suo contenuto non cambia. In una CR di ristrutturazione lo SIS coincide quasi
con il CIS.

**CIS: propagazione**

La frase approvata ("C1 → C5, C6, C7, C8, C9 (import) … C3 → C4") segue le dipendenze nel verso opposto
a quello dell'impatto. Una modifica a un componente si propaga a chi lo usa (matrice §2.3 del reverse
engineering):

- C5, C6, C7 → C1 (import);
- C5 e C7 → C8 e C10, tramite i nomi di sintomi e operatori (S); C8 → C10, tramite lo schema del CSV (F).
  I vincoli trasversali bloccano queste due propagazioni, quindi C10 cambia solo per le modifiche dirette;
- tutti i moduli → `tests/` (import);
- `requirements.txt` → `requirements-lock.txt`, che la CI usa per installare l'ambiente;
- ordine dei numeri casuali (iniezione del generatore) → riferimento del golden master.

**CIS: tabella** (solo le righe che cambiano rispetto al §3.2)

| Comp. | File | Approvato | Rivisto | Motivo |
|---|---|---|---|---|
| C10 | `statistical_analysis/run_analysis_rq1.py` | B | **M** | La scomposizione di `main()` in funzioni e la correzione di R5 cambiano funzioni e firme: nella scala della [panoramica §2](../00_panoramica.md) è M |
| C4 | `config/dataset_config.json` | B | **— (B se si sposta)** | Il contenuto non cambia: il file è modificato solo se viene spostato (da decidere) |
| C2 | `data/loader.py` | B | B | Oltre a spostamento e import: stampa spostata al chiamante, `raise … from` (S33 del catalogo) |
| — | `core/`, `mutation/base.py` e moduli degli operatori, `symptoms/`, `io/`, `reporting/` | assente | **N** | Registro, contesto, classi base, runner, I/O e reporting (architettura target, §2). Previsto anche nella [panoramica §5.1](../00_panoramica.md) |
| — | `requirements-lock.txt` | assente | **M** | Va rigenerato dopo la modifica di `requirements.txt`: la CI installa da questo file, quindi senza rigenerarlo il criterio 7 non è verificato |
| — | `tests/` | M | M | Import e chiamate aggiornati, asserzioni invariate (scostamento SC-01, §9); eliminazione dei 4 test su `identify_feature_types` (S02); rimozione degli `xfail` dei bug corretti; riferimento del golden master rigenerato una volta (P6) |

## 4. Decisioni aperte

Il refactoring dovrebbe **preservare il comportamento**. Alcuni difetti emersi, però, sono veri bug:
correggerli cambia gli output, e va dichiarato.

| Rif. | Questione | Opzioni | Impatto se si corregge | Proposta del redattore |
|---|---|---|---|---|
| R3 | `positive_label` chiesto ma ignorato (target assunto 0/1) | (a) correggere in CR1; (b) documentare e rimandare | C5: gruppi e Group Unbalance. Output diversi solo per target non 0/1; per i 4 benchmark nessun cambiamento | (a): il contesto (`context.py`) lo trasporta comunque |
| R4 | Struttura di `results/` diversa da quella prodotta dal codice | Allineare il codice alla struttura committata (`results/<ds>/feature_<f>/`) oppure lasciare com'è | C8, C9 (M); README | Allineare, perché i risultati diventino rigenerabili |
| R5 | Doppio conteggio in C10 dopo un nuovo run (`glob("results_*.csv")`) | Pattern più restrittivo o elenco esplicito dei file | C10 (B) | Correggere |
| — | `symptom_percent_change = 0` quando il valore pre è 0 | Lasciare com'è oppure NaN | Con NaN quelle righe sono escluse dal CFS in C10, che quindi cambia | Lasciare com'è e documentarlo (compatibilità con D2) |
| R8 | `get_user_defined_conditions` non usata | Rimuovere oppure riusare in `groups.py` | C7 (X) oppure `groups.py` (M) | Rimuovere; eventuale riuso fuori perimetro |

Ogni correzione approvata va in un **commit separato** dal refactoring puro, così che le differenze di
output siano attribuibili.

## 5. Dipendenze e ordine

- **Prima:** test preliminari di caratterizzazione (rete di sicurezza per R1).
- **Dopo:** CR2 e CR3, che presuppongono il registro, le interfacce base e l'RNG iniettato.
- **Organizzazione interna:** si concordano insieme `base.py`, `registry.py` e `context.py`; poi il
  lavoro si divide per sotto-sistema (mutazioni / sintomi / runner, I/O e reporting). La CR è
  realizzata in più commit, uno per passo logico.

## 6. Rischi e mitigazioni

| Rischio | Rif. | Mitigazione |
|---|---|---|
| Regressioni silenziose | R1, R10 | Test preliminari prima di iniziare; eccezioni per operatore almeno registrate in un log invece che solo stampate |
| Rottura dei contratti impliciti (nomi stringa → CSV → C10) | R6 | Test sullo schema del CSV e sui valori di `mutation_type` e `symptom_name` |
| Output numericamente diversi per il cambio dell'ordine di consumo dell'RNG | R2 | Previsto e documentato; golden master rigenerato una sola volta, in un commit dedicato |
| Over-engineering | — | Registro interno semplice, nessun sistema di plugin esterno |
| Rottura con librerie recenti | R12 | Sostituzione di API deprecate durante lo spostamento dei moduli |

## 7. Criteri di accettazione

1. Tutti i test unitari e di proprietà preliminari passano senza modifiche alla loro logica (sono
   ammessi solo aggiornamenti degli import).
2. Il golden master è stato rigenerato al più una volta, in un commit dedicato che ne spiega il motivo.
3. Nel nucleo non ci sono più nomi di operatori o sintomi cablati né catene `if/elif` sui nomi.
4. Un test registra un operatore e un sintomo fittizi e verifica che vengano usati senza toccare il
   nucleo.
5. Lo schema del CSV dei risultati e i nomi di operatori e sintomi sono identici alla baseline
   (verificato da test).
6. Il codice morto elencato in R8 è stato rimosso (o spostato, secondo la decisione al §4).
7. `pip install -r requirements.txt` su Python 3.12 non installa più torch, tensorflow e le altre
   dipendenze inutilizzate, e `python main.py` funziona come prima (in modalità interattiva).
8. Le correzioni dei bug approvate al §4 sono in commit separati, ciascuna con un test.

## 8. Test di regressione

Il CIS copre quasi tutto il programma principale, quindi per la CR1 si riesegue **l'intera test suite**:

| Test | Motivo |
|---|---|
| Unitari dei sintomi (C5) | Formule spostate in 13 componenti |
| Proprietà degli operatori (C6) | Operatori riscritti come classi, con RNG iniettato |
| Applicabilità degli operatori (C7) | `get_applicable_operators` sostituita da `is_applicable` |
| Pre-processing (C3) | Rimozione di codice morto nello stesso modulo |
| Schema del CSV (C8) | Contratto verso C10 e D2 |
| Golden master end-to-end | Comportamento complessivo (rigenerato in modo controllato) |
| Analisi statistica (C10) | Solo se si applica la correzione di R5 o la scomposizione in funzioni |

## 9. Scostamenti

Modifiche a quanto approvato che cambiano l'output o l'uso, escono dal perimetro o toccano un criterio di
accettazione (§4 del [piano di gestione della configurazione](../../00_piano_gestione_configurazione.md),
"le tre domande"). Il testo approvato dei §1–8 resta invariato: in caso di conflitto vale lo scostamento.

### SC-01 – Criterio 1: adattamento dei test nel punto di chiamata

| Campo | Valore |
|---|---|
| Data | 2026-12-14 |
| Stato | **Approvato** dal gruppo il 2026-12-16 |
| Proposto da | Manuel Giordano |
| Tocca | Criterio di accettazione 1 (§7). Non tocca V1–V4 né il perimetro |

**Testo approvato:** "Tutti i test unitari e di proprietà preliminari passano senza modifiche alla loro
logica (sono ammessi solo aggiornamenti degli import)."

**Testo rivisto:**

> I test preliminari passano senza modifiche agli input e alle asserzioni. Sono ammessi: l'aggiornamento
> degli import; l'aggiornamento del modo in cui i test creano gli oggetti, chiamano le funzioni o
> reindirizzano i percorsi, nello stesso commit del refactoring che lo rende necessario; l'eliminazione dei
> test sul codice morto rimosso (S02 del catalogo); la rimozione del marcatore `xfail` quando un bug
> approvato viene corretto. Verifica: nel diff dei test non cambia nessuna asserzione né alcun dato di input.

**Perché.** Alcuni refactoring del [catalogo](CR1_catalogo_refactoring.md) cambiano il modo in cui i test
chiamano il codice, senza cambiarne il comportamento:

| Test | Oggi chiama | Dopo il refactoring | Smell |
|---|---|---|---|
| `tests/unit/test_mutation_operator.py` | `MutationOperator(df)` e i metodi privati `_introduce_noise`, `_synonym_replacement` | una classe per operatore | S15 |
| `tests/unit/test_analysis_helpers.py` | `get_applicable_operators(df, col)` | `is_applicable` + registro | S11 |
| `tests/unit/test_result_handlers.py` | dict con prefissi `pre_`/`post_`; percorsi reindirizzati cambiando `result_handlers.__file__` | oggetto risultato; percorsi centralizzati | S28, S29 |
| `tests/golden/test_golden_main.py`, `tests/sistema/test_main_input.py` | copia di `main.py` e `result_handlers.__file__` cambiato | runner e percorsi centralizzati | S25, S29 |
| `tests/unit/test_preprocessor.py` | 4 test su `identify_feature_types` | funzione rimossa | S02 |

Con il testo approvato restavano due strade: rinunciare a una parte del refactoring, oppure conservare
delle facciate di compatibilità (`MutationOperator` che delega alle nuove classi, metodi privati compresi;
percorsi ancora calcolati da `result_handlers.__file__`). Le facciate lascerebbero nel codice finale degli
smell *Middle Man* e impedirebbero S29. Inoltre, con il testo approvato, anche eliminare i test del codice
morto o togliere un `xfail` dopo una correzione approvata (criterio 8) violerebbe il criterio.

**Come si applica.** Il commit del refactoring aggiorna anche le chiamate nei test che ne dipendono;
le asserzioni e i dati di input non si toccano. Chi rivede la pull request lo verifica con
`git diff <base> -- tests`: nessuna riga con `assert` deve risultare aggiunta o tolta. Dove le chiamate
uguali sono molte (28 in `test_mutation_operator.py`) conviene raccoglierle in una funzione di supporto,
così si aggiornano in un punto solo. `tests/unit/test_run_analysis_rq1.py` non richiede modifiche se
`run_analysis_rq1.py` mantiene la costante `RESULTS_DIR`.

### SC-02 – Criterio 1: la chiave `categorical_encoded` di `preprocessing_info`

| Campo | Valore |
|---|---|
| Data | 2027-01-02 |
| Stato | **Proposto**, da approvare nel gruppo |
| Proposto da | Claudio Giuseppe Palma |
| Tocca | Criterio di accettazione 1 (§7, nel testo rivisto da SC-01): cambia un'asserzione di TC-21. Non tocca V1–V4 né il perimetro |

**Cosa cambia.** Nel passo P1 (smell S02 del [catalogo](CR1_catalogo_refactoring.md)) si toglie da
`preprocessing_info` la chiave `categorical_encoded`, e l'asserzione di TC-21
(`tests/unit/test_preprocessor.py::test_pulizia_azzera_le_statistiche_a_ogni_chiamata`) passa da
`{"features_ignored": 0, "missing_handled": 0, "categorical_encoded": 0}` a
`{"features_ignored": 0, "missing_handled": 0}`. Il dato di input del test non cambia.

**Perché.** La chiave contava le colonne create dal one-hot encoding, e l'unico codice che la scriveva era
`encode_categorical_features`, rimosso con S01. Dopo P1 varrebbe 0 per sempre, nessuno la legge (`main.py`
usa solo `features_ignored`) e farebbe pensare a un encoding che FADE non fa: è un residuo del codice morto,
come previsto dalla riga S02 del catalogo. Lasciarla solo per non toccare TC-21 conserverebbe nel codice
finale un dato morto.

**Effetto sul programma.** Nessuno: l'output di `main.py` e il CSV dei risultati non cambiano (golden
master invariato). Cambia solo il dizionario restituito da `clean_data_only`, che nessun altro modulo usa.

## Cronologia

| Versione | Data | Autore | Descrizione |
|---|---|---|---|
| 0.1 | 2026-11-17 | Gruppo FADE ISTA 2026/27 | Prima stesura, inviata per l'approvazione il 2026-11-18 |
| 0.2 | 2026-12-13 | Manuel Giordano | Stato portato ad *Approvata* (approvazione del 2026-11-25) |
| 0.3 | 2026-12-14 | Manuel Giordano | Aggiunto il §3.4 con la prima revisione dell'analisi d'impatto (SIS e CIS) e il §9 *Scostamenti* con SC-01 (criterio 1, proposto). Il testo approvato dei §1–8 e il perimetro della CR non cambiano |
| 1.1 | 2026-12-15 | Manuel Giordano | Numerazione allineata alla regola delle versioni del piano di gestione della configurazione: la 0.2 approvata vale come 1.0, la 0.3 diventa 1.1. Lo scostamento SC-01 è deciso dal gruppo, senza comunicazione al Dott. Cannavale, e approvato il 2026-12-16 |
| 1.2 | 2027-01-02 | Claudio Giuseppe Palma | Aggiunto lo scostamento SC-02 (chiave `categorical_encoded`, criterio 1), proposto. Il testo approvato dei §1–8 non cambia |
