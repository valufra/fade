# CR1 – Catalogo smell → refactoring

> Versione 1.2 – 2027-01-02. **Stato: approvato dal gruppo.** Documento interno di lavoro, non inviato ai docenti.
> Codice analizzato: `src/` al commit `dc5ce14` (identico alla baseline `33a9dd3`).
>
> Collega i rischi del [reverse engineering](../../01_reverse_engineering.md) (R1–R12) agli smell del codice,
> e ogni smell al refactoring che lo rimuove, al passo della [CR1](CR1_registrabilita_refactoring.md) in cui
> si fa e, durante il lavoro, al commit e al test che lo verificano (§6). È la base della tracciabilità
> richiesta dal §6 del [piano di gestione della configurazione](../../00_piano_gestione_configurazione.md).

---

## 1. Fonti

| Fonte | Cosa dà | Dove |
|---|---|---|
| Reverse engineering | Rischi R1–R12, contratti impliciti | [01_reverse_engineering.md](../../01_reverse_engineering.md) §4 |
| radon | Complessità ciclomatica (CC), indice di manutenibilità (MI) | [regressione/00_baseline](../../regressione/00_baseline/nota.md) |
| coverage | Codice mai eseguito (conferma del codice morto) | [regressione/00_baseline](../../regressione/00_baseline/nota.md) |
| pylint | Funzioni troppo lunghe o complesse, import e variabili inutilizzati, eccezioni generiche | [analisi_statica/00_pre_CR1](../../analisi_statica/00_pre_CR1/nota.md) |
| vulture | Codice morto | [analisi_statica/00_pre_CR1](../../analisi_statica/00_pre_CR1/nota.md) |
| Lettura del codice | Smell che gli strumenti non vedono (dispatch sui nomi, stato globale, dati primitivi, responsabilità mescolate) | — |
| Test Case Specification | Anomalie aperte (A-01, A-03, A-04, A-08…A-11) e limitazioni accettate (A-02, A-05…A-07) | vecchia Test Case Specification §5.1, eliminata dal repository |
| Verifiche mirate | Esecuzioni brevi per confermare un comportamento (generatore casuale, codifica della console, rami d'errore), con Python 3.12.3 e le versioni della baseline | §2.1, B5, S23, S31 |

I nomi degli smell e dei refactoring sono quelli del catalogo di M. Fowler, *Refactoring* (2ª ed., 2018).
Dove uno smell non ha un nome in quel catalogo è indicato come *Altro*.

## 2. Passi della CR1 (proposta)

L'ordine va dal meno rischioso al più invasivo; ogni passo è un gruppo di commit (vedi "Branch e commit" al §4 del piano di gestione della configurazione).

| Passo | Contenuto | Sotto-sistema |
|---|---|---|
| **P1** | Pulizia: codice morto, import e dipendenze inutili, commenti obsoleti, API deprecate | tutti |
| **P2** | Interfacce comuni e registro (`base.py`, `registry.py`, `context.py`); il dispatch si sostituisce in P3 | nucleo (insieme) |
| **P3** | Operatori di mutazione come classi registrate | mutazioni |
| **P4** | Sintomi come classi registrate, inferenza dei gruppi in un modulo a sé | sintomi |
| **P5** | Scomposizione di `main.py`: runner, I/O, reporting, percorsi | runner e I/O |
| **P6** | Iniezione del generatore casuale (+ rigenerazione del golden master, una volta) | mutazioni |
| **P7** | Scomposizione in funzioni dell'analisi statistica (C10) | analisi |
| **F** | Correzioni di bug approvate, in commit `fix` separati (§4) | vari |

### 2.1 Vincolo per P1–P5: l'ordine dei numeri casuali

Il golden master confronta un run completo con seed fisso, e per il criterio 2 della CR1 si rigenera una
sola volta, in P6. Fino ad allora **ogni passo deve lasciarlo identico**, quindi non deve cambiare la
sequenza dei numeri casuali. Consumano il generatore globale:

| Chi | Generatore | Verifica |
|---|---|---|
| Operatori di C6 | `random` e `np.random` (S34) | lettura |
| `df.sample()` senza `random_state` (`mutation_operator.py:270`, `318`) | `np.random` globale | verificato: due chiamate dopo lo stesso `np.random.seed` danno le stesse righe |
| `mutual_info_classif`/`mutual_info_regression` **su feature numeriche** (`symptom_calculator.py:205`, `218`) | `np.random` globale (`random_state=None`) | verificato: dopo la chiamata lo stato di `np.random` è cambiato |
| `mutual_info_classif` su feature discrete (`symptom_calculator.py:216`) | nessuno | verificato |
| Import di `sklearn.feature_selection` | nessuno | verificato: spostarlo in testa al modulo (S09) è sicuro |

Conseguenze per i passi:

- **P3:** gli operatori nel registro restano nell'ordine di oggi (numerici: `increment_decrement_feature`,
  `scale_values`; categorici: `category_flip`, `replace_synonyms`, `add_noise`). Le chiamate casuali di ogni
  operatore non si spostano e non si unificano (vedi S16).
- **P4:** i sintomi nel registro restano nell'ordine delle 13 chiavi attuali, che è anche l'ordine delle righe
  del CSV. La Mutual Information si calcola una sola volta per feature, nella stessa posizione della sequenza.
- **P5:** l'ordine delle feature, quello degli operatori e quello delle feature analizzate restano invariati.

Se il golden master cambia in uno di questi passi, il passo si annulla e si divide in passi più piccoli:
non si rigenera.

### 2.2 Test durante i passi

I test si adattano secondo lo scostamento SC-01 della CR1 (§9): input e asserzioni non cambiano mai.
Quando un refactoring cambia il modo in cui i test chiamano il codice, lo stesso commit aggiorna anche
quelle chiamate; nel diff dei test non deve cambiare nessuna riga con `assert`. Riguarda S02 (eliminazione dei 4 test su
`identify_feature_types`), S11, S15, S25, S28 e S29. Ogni correzione del §4 toglie il marcatore `xfail` del
proprio test e aggiorna la Test Case Specification (avvertenza 4 della
[nota della baseline](../../regressione/00_baseline/nota.md)).

Un refactoring non deve correggere per sbaglio un'anomalia aperta o una limitazione accettata (§4): se un
test `xfail` passa, oppure cambia un risultato atteso, il passo ha cambiato il comportamento.

## 3. Catalogo

Colonne: **Rif.** = rischio del reverse engineering; **Evidenza** = come è stato trovato;
**Perim.** = rientra nel perimetro della CR1 (sì / da decidere).

### P1 – Pulizia

| ID | Smell | Dove | Rif. | Evidenza | Refactoring | Perim. |
|---|---|---|---|---|---|---|
| S01 | Dead Code | `data/preprocessor.py`: `encode_categorical_features` 171–196, `fit` 198–201, `transform` 203–218, `fit_transform` 220–250 (con `except … raise` inutile 249–250), `apply_temporary_encoding` 286–318, `get_preprocessing_summary` 320–333 | R8 | vulture (4 metodi); pylint W0706; coverage del modulo 69% | *Remove Dead Code* | sì |
| S02 | Dead Code | `data/preprocessor.py`: `identify_feature_types` 47–92, attributo `feature_types` 28, chiave `categorical_encoded` 32 e 270. Il risultato serviva solo all'encoding (S01). Con lui sparisce `is_categorical_dtype` deprecato (77) | R8, R12 | lettura; test già marcato fuori ambito nella baseline | *Remove Dead Code*. Nello stesso commit si eliminano i 4 test di `tests/unit/test_preprocessor.py` marcati "da eliminare con la CR1" (uno è xfail): i conteggi della suite cambiano (avvertenza 4 della baseline) | sì |
| S03 | Dead Code | `utils/result_handlers.py`: `generate_comprehensive_final_dataset` 65–106 | R8 | vulture; radon CC 15 (C, il valore più alto del sistema); coverage 68% | *Remove Dead Code* | sì |
| S04 | Dead Code | `utils/file_utils.py`: `export_transformed_datasets_hierarchical` 13–57 | R8 | vulture; pylint R1710; coverage 16% | *Remove Dead Code* | sì |
| S05 | Dead Code | `utils/analysis_helpers.py`: `get_user_defined_conditions` 12–64 | R8 | coverage 17% (vulture non lo vede: è importato) | *Remove Dead Code* (decisione §4 della CR1) | sì |
| S06 | Dead Code (import e variabili) | import: `main.py:1` (`numpy`), `analysis/symptom_calculator.py:4` (`mutual_info_score`), `mutation/mutation_operator.py:8` (`torch`), `statistical_analysis/run_analysis_rq1.py:6` (`glob`). Variabili: `mutation_operator.py:12` (`logger`), `run_analysis_rq1.py:84` (`idx`), 135 (`w_stat`), 158 (`reject`) | R9 | pylint W0611/W0612; vulture | *Remove Dead Code*; `_` per i valori scartati | sì |
| S07 | Speculative Generality (dipendenze) | `requirements.txt`: torch, tensorflow, transformers, flax, tf-keras, sentencepiece, matplotlib | R9 | nessun uso nel codice (torch solo importato, S06) | rimozione; requisiti di sviluppo in `requirements-dev.txt` | sì |
| S08 | Comments (commenti obsoleti o fuorvianti) | `symptom_calculator.py`: appunti di sviluppo 181–189 e 207–212, docstring "12 symptoms" a 157 (sono 13), `if … pass` inerte 197–200. `preprocessor.py:10–15`: la docstring cita il one-hot encoding | — | lettura; coverage (riga 200) | *Remove Dead Code*; riscrittura dei commenti | sì |
| S09 | Altro: import dentro una funzione | `symptom_calculator.py:190` | — | pylint C0415 | *Move Statements* in testa al modulo | sì |
| S10 | Duplicated Code | `preprocessor.py`: inizializzazione di `preprocessing_info` ripetuta 29–33 e 267–271 | — | lettura | *Extract Function* | sì |

### P2 – Interfacce comuni e registro

| ID | Smell | Dove | Rif. | Evidenza | Refactoring | Perim. |
|---|---|---|---|---|---|---|
| S13 | Data Clumps | `df`, `target_attribute`, `positive_label` viaggiano sempre insieme (`main.py:83`, `141`; `symptom_calculator.py:76–85`); nella CR2 si aggiungeranno generatore e parametri | R3 | lettura | *Introduce Parameter Object* (`context.py`) | sì |
| S14 | Primitive Obsession (type code ripetuto) | la scelta numerica/categorica è ripetuta in `main.py:100` e `157`, `analysis_helpers.py:6`, `symptom_calculator.py:99` e `170`, `mutation_operator.py:95` e `155` | — | lettura | *Extract Function* **solo per i punti con lo stesso criterio** (`pd.api.types.is_numeric_dtype`: `main.py:100` e `157`, `analysis_helpers.py:6`, `symptom_calculator.py:99` e `170`). Restano distinti, con un nome esplicito: `np.issubdtype(…, np.number)` in `mutation_operator.py:95` e `155`, che per una colonna `bool` dà un risultato diverso (verificato: `bool` è numerico per pandas e non per numpy); le soglie sul numero di valori distinti (20 a `symptom_calculator.py:103` e `203`, 45 a `mutation_operator.py:311`). Unificarli cambierebbe l'output su colonne `bool`: sarebbe un `fix`, non un `refactor` (è la limitazione accettata A-05, D2 al §4) | sì |

### P3 – Operatori di mutazione

| ID | Smell | Dove | Rif. | Evidenza | Refactoring | Perim. |
|---|---|---|---|---|---|---|
| S11 | Repeated Switches | `main.py:112–125` (`if/elif` sul nome dell'operatore) e `utils/analysis_helpers.py:6–9` (liste di nomi per tipo di colonna) | R6 | lettura | *Replace Conditional with Polymorphism*: `is_applicable` + registro `@register`. Si fa qui e non in P2: l'`if/elif` si toglie solo quando le classi degli operatori esistono. Gli operatori nel registro mantengono l'ordine di oggi (§2.1) | sì |
| S15 | Large Class | `mutation/mutation_operator.py:16–423`, `MutationOperator`: 5 operatori, 2 funzioni di supporto e la stampa del confronto | R6 | 422 LOC; MI 48.2 (il più basso del sistema) | *Extract Class*: una classe per operatore (Strategy) con base astratta. Il comportamento di ogni operatore resta identico, anche dove è un'anomalia aperta: per esempio la riconversione a intero per troncamento (A-03, B6) | sì |
| S16 | Duplicated Code | validazione ripetuta in ogni operatore (87–96, 149–156, 197–198, 258–263, 305–308) e selezione delle righe (104–109, 158–160, 265–270, 313–318) | — | lettura | *Extract Function*, *Pull Up Method* nella classe base (Template Method). In P3 si unifica **solo la validazione**: la selezione delle righe usa due generatori diversi (`np.random.choice` e `df.sample`), quindi unificarla cambia i numeri casuali (§2.1) e va fatta in **P6**, insieme a S34. La validazione unificata deve sollevare le stesse eccezioni di oggi: con pandas 3 una colonna di testo produce `TypeError` prima del `ValueError` previsto (A-04, B7). Se diventasse `ValueError` cambierebbe il comportamento: sarebbe la correzione di B7 | sì |
| S17 | Divergent Change | calcolo e stampa nello stesso metodo: `_show_comparison` 27–65, chiamato a 125, 174, 233, 278, 341 | — | lettura | *Move Function* verso `reporting/console.py`; l'operatore restituisce anche gli indici modificati. Output a console invariato | sì |
| S18 | Magic Number | 0.05 (102), 0.8 e 1.2 (164), 45 (311), 1–3 operazioni (396); le percentuali stanno sia nelle firme (67, 129, 178, 237, 282) sia, ripetute, in `main.py:113–122` | R7 | lettura | *Replace Magic Literal*: parametri dichiarati dal componente, con i valori attuali come default | sì |
| S19 | Altro: effetti collaterali all'import | `mutation_operator.py:11` (`logging.basicConfig`), `14` (`nltk.download`, accesso alla rete all'import) | — | lettura | *Move Statements* in una configurazione esplicita (entry point o primo uso di WordNet) | sì |

### P4 – Sintomi

| ID | Smell | Dove | Rif. | Evidenza | Refactoring | Perim. |
|---|---|---|---|---|---|---|
| S20 | Long Function | `analysis/symptom_calculator.py:155–277`, `calculate_symptoms_for_feature` | R7 | radon CC 14 (C); pylint: 66 istruzioni, 18 rami, 20 variabili locali | *Replace Function with Command*: 13 classi registrate, formule invariate | sì |
| S21 | Large Class (due responsabilità) | `SymptomCalculator` calcola i sintomi e inferisce i gruppi: `infer_group_conditions` 87–144, `_get_groups` 146–153 | R3 | radon CC 11 (C) per `infer_group_conditions` | *Extract Class* / *Move Function* verso `symptoms/groups.py` | sì |
| S22 | Magic Number | 20 valori distinti (103 e 203), 1e-12 (44) | R7 | lettura | *Replace Magic Literal* (parametri) | sì |
| S23 | Altro: gestione generica delle eccezioni | `symptom_calculator.py:152–153` (query fallita → gruppi vuoti), `221–222` (MI → 0.0), `229–230` (`except:` → Kendall `None`) | R10 | pylint W0718, W0702 | il fallback resta (è comportamento), ma l'eccezione viene registrata nel log; si restringe il tipo solo se i test lo confermano. **Prima di modificarli servono test:** le righe 221–222 e 229–230 sono le uniche righe vive di C5 non coperte (baseline 00). 221–222 si raggiungono con un NaN o un `inf` in una feature numerica (verificato: MI = 0.0). Per 229–230 non è stato trovato un input realistico che le attivi: o si trova, o lo si dichiara nel commit | sì |
| S24 | Primitive Obsession | i gruppi sono stringhe di query costruite a 119–144 e rilette con `df.query` a 146–153 | R3 | lettura | *Replace Primitive with Object* (maschere booleane) | **da decidere**: con valori che contengono apici oggi la query fallisce e i gruppi risultano vuoti, quindi l'output cambierebbe → se si fa, è un `fix` |
| S12 | Shotgun Surgery | aggiungere un operatore tocca `main.py:112–125`, `analysis_helpers.py:6–9` e `mutation_operator.py`; aggiungere un sintomo tocca `symptom_calculator.py:155–277` | R6 | reverse engineering | si risolve con S11, S15 e S20. Verifica: test con un operatore e un sintomo fittizi (criterio 4). Si chiude qui, quando S11, S15 e S20 sono fatti | sì |

### P5 – Runner, I/O, reporting

| ID | Smell | Dove | Rif. | Evidenza | Refactoring | Perim. |
|---|---|---|---|---|---|---|
| S25 | Long Function | `main.py:16–237`: tutto lo script è dentro `if __name__ == '__main__'` | R1 | MI 53.3; radon e pylint non lo misurano (codice a livello di modulo) | *Split Phase* (input → baseline → mutazioni → export) e *Extract Function* verso `core/runner.py`; resta un entry point sottile e interattivo | sì |
| S26 | Divergent Change | calcolo e stampe mescolati: report dei delta `main.py:163–179`, riepilogo 186–237, stampe a 30–48 e 85–107 | — | lettura | *Move Function* verso `reporting/console.py` | sì |
| S27 | Magic Number | soglie del report: 0.01 (`main.py:171`), 0.1 (173) | R7 | lettura | *Replace Magic Literal* | sì |
| S28 | Primitive Obsession | il risultato è un dizionario con prefissi `pre_`/`post_` (`main.py:151–160`), rielaborato con operazioni su stringhe in `result_handlers.py:19–20` | — (contratto implicito C1 → C8) | lettura | *Encapsulate Record* (classe di risultato). Schema CSV invariato (V1) | sì |
| S29 | Duplicated Code | percorsi calcolati da `__file__` in più punti: `main.py:22–23` e `203`, `preprocessor.py:39–40`, `result_handlers.py:54–55`, `run_analysis_rq1.py:11–13` | R4 | lettura | *Extract Function* in `io/paths.py`. **Attenzione al golden master:** l'harness (`tests/golden/test_golden_main.py`) copia solo `main.py` in una cartella temporanea e sostituisce `result_handlers.__file__`, quindi i path calcolati dal `__file__` di un altro modulo punterebbero alle cartelle `data/` e `results/` vere. Nello stesso commit o si passano i path dall'entry point, o si adatta l'harness | sì |
| S30 | Duplicated Code | `main.py:63` e `65`: due liste identiche | — | lettura | *Inline Variable* | sì |
| S31 | Altro: gestione generica delle eccezioni | `main.py:181–183`: ogni errore di un operatore viene solo stampato | R10 | pylint W0718 | registrazione nel log con traccia, **in aggiunta** al messaggio `Error applying …` su stdout, che resta identico: lo controllano il golden master (`test_nessun_operatore_fallisce`) e i test di sistema, e se sparisse quei test passerebbero sempre. Il ciclo continua come oggi. **Prima serve un test:** il ramo 179–183 non è eseguito da nessun test (il golden master non ha operatori che falliscono; i test di sistema coprono file, target ed etichetta). Un dataset con una colonna categorica costante lo attiva (`category_flip` solleva `ValueError` con una sola categoria, `mutation_operator.py:203–204`): da verificare scrivendo il test. Vedi anche B5 | sì |
| S32 | Long Function | `utils/result_handlers.py:6–62`, `export_streamlined_results` | — | radon CC 13 (C); pylint R1710 | *Split Phase*: trasformazione in righe separata dalla scrittura del file; valori di ritorno coerenti | sì |
| S33 | Altro: I/O e eccezioni nel caricamento | `data/loader.py:19` (stampa dentro una funzione di libreria), `22` (`raise` senza `from`) | — | pylint W0707 (in `pylint_completo.txt`) | *Move Statements* (stampa al chiamante); `raise … from e` | sì |
| S38 | Altro: gestione generica delle eccezioni | `data/preprocessor.py:36–45`, `_load_config`: qualsiasi errore nel leggere la configurazione fa usare i default, con solo un avviso a console | R10 | pylint W0718 | registrazione nel log, avviso e fallback invariati; insieme a S29 (percorso del file di configurazione). L'apertura senza `encoding` (41) è segnalata in B5 | sì |

### P6 – Generatore casuale

| ID | Smell | Dove | Rif. | Evidenza | Refactoring | Perim. |
|---|---|---|---|---|---|---|
| S34 | Global Data | `mutation_operator.py`: `np.random` (109, 118, 160), `random` (164, 221, 229, 360, 375, 396–420), `df.sample` senza seme (270, 318) | R2 | lettura | *Change Function Declaration* (aggiunta di un `numpy.random.Generator`, passato dal contesto). Cambia l'ordine di consumo dei numeri casuali → golden master rigenerato una volta (criterio 2) | sì. Il `random_state` di sklearn è della CR2 |

### P7 – Analisi statistica (C10)

| ID | Smell | Dove | Rif. | Evidenza | Refactoring | Perim. |
|---|---|---|---|---|---|---|
| S35 | Long Function | `statistical_analysis/run_analysis_rq1.py:40–171`, `main` | — | pylint: 70 istruzioni, 31 variabili locali; radon CC 10 (B) | *Split Phase* / *Extract Function*: aggregazione, CFS, RQ1-B, RQ1-A | sì (profondità B nella CR1) |
| S36 | Magic Number | 0.80 (81), 1e-9 (138–139), 1.5 (141–142), 0.05 (158 e 160), mentre `ALPHA` è definita a 15 e mai usata | R7 | vulture (`ALPHA`); lettura | *Replace Magic Literal*: usare `ALPHA` e costanti con nome | sì |
| S37 | Altro: funzione annidata e istruzioni multiple | `calculate_rank_biserial` definita dentro `main` (116–124); più istruzioni sulla stessa riga (119, 141–143) | — | pylint C0321 | *Move Function* a livello di modulo (così diventa testabile) | sì |

## 4. Bug e decisioni: non sono refactoring

Cambiano gli output, quindi vanno in commit `fix(CR1/…)` separati, ciascuno con un test (criterio 8). Le
righe D sono comportamenti che il gruppo ha deciso di conservare: il refactoring non deve correggerli.
La colonna **Anomalia** rimanda alla vecchia Test Case Specification (§5.1), eliminata dal repository; **Quando**
colloca la correzione nella sequenza dei passi.

| ID | Anomalia | Problema | Dove | Decisione | Quando |
|---|---|---|---|---|---|
| B1 | A-01 | `positive_label` memorizzato ma mai usato: i tassi sono la media grezza del target (assunto 0/1) | `symptom_calculator.py:85`; uso del target a 114–115, 127, 242, 247, 261 | **Correggere** (R3, §4 CR1) | dopo P2 (il contesto trasporta `positive_label`) |
| B2 | A-10 | La struttura delle cartelle prodotta (`feature_<f>_<timestamp>`) è diversa da quella pubblicata (`results/<ds>/feature_<f>/`) | `main.py:202–221`, `file_utils.py:6–10` | **Allineare** (R4, §4 CR1) | dopo P5 (si corregge una volta, nella struttura finale di `io/`) |
| B3 | A-08 | `glob('results_*.csv')` conta due volte i risultati dopo un nuovo run | `run_analysis_rq1.py:22` | **Correggere** (R5, §4 CR1) | con P7 |
| B4 | A-09 | `sort_values('p_adj')` fallisce se non ci sono sintomi (la colonna non esiste) | `run_analysis_rq1.py:157–162` | **Da decidere** (R12): non compare tra le decisioni della CR1 | con P7, se approvato |
| B5 | — | Con una console non UTF-8 (su Windows cp1252, per esempio con l'output rediretto su file) `print` solleva `UnicodeEncodeError` sui caratteri `→`, `Δ`, `⚠️`, `✓`. Il primo errore nasce in `_show_comparison` ed è catturato da `main.py:181`, quindi **tutte le mutazioni falliscono in silenzio** (16 su 16 nel run del golden master); poi `print("✓ …")` a `main.py:189` solleva fuori da ogni `try` e il programma termina con codice 1 **senza scrivere il CSV**. I test non lo vedono perché `capsys` cattura l'output | `mutation_operator.py:54`; `main.py:172`, `174`, `189`, `223–226`; `result_handlers.py:59` (stampato dopo aver scritto il CSV) | **Da decidere**: non è tra le decisioni della CR1, quindi è uno scostamento (§4 del piano di gestione della configurazione). Verificato eseguendo una copia di `main.py` sul campione del golden master con l'output rediretto su file; con `PYTHONIOENCODING=utf-8` lo stesso run produce il CSV di riferimento. Correzione possibile senza cambiare il testo stampato: riconfigurare `sys.stdout` in UTF-8 nell'entry point. Stessa famiglia, oggi senza effetti: `preprocessor.py:41` apre il JSON di configurazione senza `encoding` (pylint W1514) | in P5 (entry point), se approvato |
| B6 | A-03 | Su una colonna intera il valore modificato è riconvertito al tipo originale per troncamento: lo scostamento può superare il ±5% del range di 1 unità | `mutation_operator.py:113–122` (`increment_decrement_feature`) | **Da decidere**: non è tra le decisioni della CR1 | in P3, se approvato |
| B7 | A-04 | Con pandas 3 il controllo del tipo su una colonna di testo solleva `TypeError` prima del `ValueError` dichiarato | `mutation_operator.py:95` e `155` (`np.issubdtype` su un dtype `str`) | **Da decidere**: non è tra le decisioni della CR1. Vedi S16 | in P3, se approvato |
| B8 | A-11 | Con un target inesistente il programma termina con un'eccezione non gestita, mentre con un file inesistente stampa un messaggio | `main.py:52–53` | **Da decidere**: non è tra le decisioni della CR1 | in P5, se approvato |
| D1 | A-02 | `symptom_percent_change = 0` quando il valore pre è 0 | `result_handlers.py:44` | **Lasciare com'è** e documentarlo (§4 CR1) | — |
| D2 | A-05 | A una colonna booleana sono associati gli operatori numerici, che la rifiutano: la colonna non viene mai mutata | `analysis_helpers.py:6`; `mutation_operator.py:95` e `155` | **Lasciare com'è**: limitazione accettata (Test Specification §5.1.2). Vedi S14 | — |
| D3 | A-06 | Dopo la rimozione dei `?`, una colonna di soli numeri resta testuale e riceve operatori e sintomi categorici | `preprocessor.py:153–161` | **Lasciare com'è**: limitazione accettata | — |
| D4 | A-07 | Con tasso positivo globale 0 gli indici di sbilanciamento valgono 0 invece di non essere definiti | `symptom_calculator.py:261–267` | **Lasciare com'è**: limitazione accettata | — |

## 5. Fuori perimetro (visti, ma non si toccano)

| Cosa | Dove | Motivo |
|---|---|---|
| Stile: 241 spazi finali, 62 righe troppo lunghe, ordine degli import, docstring mancanti… | `pylint_completo.txt` (394 messaggi, voto 5.07/10) | Riformattare tutto gonfierebbe il diff e falserebbe l'AIS. Il codice nuovo o spostato segue lo stile; quello non toccato resta com'è |
| Campo `is_sensitive` sempre `False` | `main.py:135`, `result_handlers.py:37` | È una colonna del CSV: vincolo V1 |
| `random_state` di `mutual_info_classif`/`mutual_info_regression` | `symptom_calculator.py:205`, `216`, `218` | È della CR2 (seed unico) |
| `results/dataset-RQ2/` senza codice che lo produca (R11) | `results/` | Riguarda la RQ2, che il programma non implementa: sarebbe sviluppo nuovo, non manutenzione |
| Tutti i dataset trasformati tenuti in memoria fino all'export | `main.py:73`, `130–137` | Riguarda le prestazioni, non la struttura; opzionale, da valutare in P5 senza cambiare l'output |

## 6. Tracciabilità

Si compila durante il lavoro: un commit può chiudere più smell, uno smell può richiedere più commit.

| ID | Passo | Commit | Test che lo verifica | Stato |
|---|---|---|---|---|
| S01–S10 | P1 | | | aperto |
| S13–S14 | P2 | | | aperto |
| S11, S15–S19 | P3 | | | aperto |
| S12, S20–S24 | P4 | | | aperto |
| S25–S33, S38 | P5 | | | aperto |
| S34 | P6 | | | aperto |
| S35–S37 | P7 | | | aperto |
| B1–B3 | F | | | aperto |
| B4–B8 | F (solo se approvati) | | | da decidere |
| `README.md` (non è uno smell: CR1 §3.2) | dopo P5 | | | aperto |

*(All'inizio di ogni passo le righe si dividono per singolo ID.)*

## 7. Riepilogo

**38 smell**, 8 bug (3 da correggere, 5 da decidere) e 4 comportamenti da conservare (D1–D4).

| Smell | N. | ID |
|---|---|---|
| Dead Code | 6 | S01–S06 |
| Long Function | 4 | S20, S25, S32, S35 |
| Duplicated Code | 4 | S10, S16, S29, S30 |
| Magic Number | 4 | S18, S22, S27, S36 |
| Primitive Obsession | 3 | S14, S24, S28 |
| Large Class | 2 | S15, S21 |
| Divergent Change | 2 | S17, S26 |
| Repeated Switches | 1 | S11 |
| Shotgun Surgery | 1 | S12 |
| Data Clumps | 1 | S13 |
| Global Data | 1 | S34 |
| Speculative Generality | 1 | S07 |
| Comments | 1 | S08 |
| Altro (eccezioni generiche, effetti all'import, I/O, struttura) | 7 | S09, S19, S23, S31, S33, S37, S38 |

| Componente | Smell |
|---|---|
| C1 `main.py` | S11, S12, S13, S14, S25, S26, S27, S28, S29, S30, S31 (+ S06, S18) |
| C2 `loader.py` | S33 |
| C3 `preprocessor.py` | S01, S02, S08, S10, S29, S38 |
| C5 `symptom_calculator.py` | S06, S08, S09, S13, S14, S20, S21, S22, S23, S24 |
| C6 `mutation_operator.py` | S06, S14, S15, S16, S17, S18, S19, S34 |
| C7 `analysis_helpers.py` | S05, S11, S12, S14 |
| C8 `result_handlers.py` | S03, S28, S29, S32 |
| C9 `file_utils.py` | S04 |
| C10 `run_analysis_rq1.py` | S06, S29, S35, S36, S37 |

**Per il confronto dopo la CR1:** si rieseguono gli stessi strumenti con le stesse versioni e si riporta,
per ogni ID, se lo smell è sparito, insieme alle metriche di radon per componente (vedi le avvertenze
della [nota della baseline](../../regressione/00_baseline/nota.md)).

## 8. Cronologia

| Versione | Data | Autore | Descrizione |
|---|---|---|---|
| 0.1 | 2026-12-12 | Manuel Giordano | Prima stesura da reverse engineering, baseline, pylint, vulture e lettura del codice |
| 0.2 | 2026-12-14 | Manuel Giordano | Aggiunti il vincolo sull'ordine dei numeri casuali (§2.1) e il bug B5 (codifica della console); precisati S02 (test da eliminare), S14 (solo criteri identici), S16 (selezione delle righe in P6), S23 e S31 (test da scrivere prima), S29 (harness del golden master) |
| 0.3 | 2026-12-14 | Manuel Giordano | Aggiunti le anomalie della Test Specification al §4 (colonne *Anomalia* e *Quando*; nuovi B6–B8 e D2–D4), il §2.2 sui test (scostamento SC-01 della CR1) e S38 (`_load_config`); S11 spostato in P3 e S12 in P4; S31 mantiene il messaggio a console; R11 tra i fuori perimetro |
| 1.0 | 2026-12-16 | Manuel Giordano | Approvato dal gruppo. Contenuto identico alla 0.3 |
| 1.1 | 2026-12-17 | Manuel Giordano | Rimandi alla Test Specification aggiornati alla Test Case Specification (`03_test_case_specification.md`), nata dalla sua divisione; nessun cambiamento di contenuto |
| 1.2 | 2027-01-02 | Manuel Giordano | Tolti i due link alla vecchia Test Case Specification, eliminata dal repository; nessun cambiamento di contenuto |
