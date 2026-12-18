# FADE – Test Plan

> `FADE-TP-01` · versione 0.1 · **Draft, da approvare dal gruppo**
> Gruppo: Gennaro Francesco Coppola, Manuel Giordano, Claudio Giuseppe Palma – ISTA, Università di Salerno

---

## Team

| Nome | Ruolo |
|---|---|
| Gennaro Francesco Coppola | Membro del gruppo |
| Manuel Giordano | Membro del gruppo |
| Claudio Giuseppe Palma | Membro del gruppo |
| Prof. Andrea De Lucia | Docente: valuta il progetto alla fine |
| Dott. Alfonso Cannavale | Referente del sistema: gli si scrive per i dubbi importanti |

## Glossario

- **Baseline**: una versione del sistema fissata con un tag, che fa da punto di confronto (piano di gestione
  della configurazione, §3). `BL0-originale` è il sistema al momento del fork (commit `33a9dd3`), punto di
  partenza; le baseline dei test sono `BL1-pre-CR1`, `BL2-CR1`, `BL3-CR2` e `BL4-CR3`.
- **CR**: Change Request, una richiesta di modifica approvata.
- **CIS**: l'insieme dei componenti che una CR può toccare.
- **Oracolo**: il modo in cui si decide qual è il risultato giusto di un test.
- **Test di caratterizzazione**: un test il cui risultato atteso è quello che il sistema fa oggi, osservato
  eseguendolo, invece di quello scritto in una specifica.
- **Golden master**: un'esecuzione completa del programma il cui output si salva e si confronta, dopo ogni
  modifica, con quello nuovo.
- **`xfail`**: marcatore di pytest per un test che ci si aspetta fallisca, perché il difetto che rileva è
  noto e non ancora corretto.

## Riferimenti

- B. Bruegge, A. Dutoit, *Object-Oriented Software Engineering*, 3ª ed., 2014: struttura del documento.
- ISO/IEC/IEEE 29119-3:2021: contenuti del test plan, a cui questo documento si ispira senza seguirlo punto
  per punto.
- [Piano di gestione della configurazione](00_piano_gestione_configurazione.md) (`FADE-SCMP-01`).
- [Reverse engineering](01_reverse_engineering.md): componenti C1–C10 e rischi R1–R12.
- [Panoramica delle CR](change-requests/00_panoramica.md),
  [CR1](change-requests/CR1/CR1_registrabilita_refactoring.md) con il suo
  [catalogo di refactoring](change-requests/CR1/CR1_catalogo_refactoring.md),
  [CR2](change-requests/CR2_cli_config_seed.md), [CR3](change-requests/CR3_nuovo_operatore_sintomo.md).

---

## 1. Introduzione

**Cosa facciamo.** FADE (Fairness Assessment under Dataset Evolution) è un tool Python a riga di comando.
Carica un dataset, calcola 13 sintomi di bias per ogni feature, applica 5 operatori di mutazione, ricalcola i
sintomi ed esporta i risultati in CSV; uno script separato ne fa l'analisi statistica. Il nostro lavoro è la
**manutenzione** di FADE con tre CR, approvate il 2026-11-25:

- **CR1**: operatori e sintomi diventano componenti registrabili, con un refactoring generale del codice;
- **CR2**: riga di comando non interattiva, file di configurazione e seed per risultati riproducibili;
- **CR3**: un nuovo operatore e un nuovo sintomo, senza toccare il nucleo.

**Perché testiamo.** FADE non ha test e non ha requisiti scritti. Se modificassimo il codice così, non
sapremmo dire se il sistema fa ancora quello che faceva prima. Per questo, **prima di qualsiasi modifica**,
si costruisce una suite di test che fissa il comportamento del sistema originale (`BL0-originale`): è la
nostra fotografia di partenza. Il codice originale e la suite insieme formano la baseline `BL1-pre-CR1`. Dopo ogni modifica si rieseguono i test e si confronta il sistema con
quella fotografia. Ogni differenza o è voluta dalla CR, o è un errore.

**Cos'è questo documento.** È il primo documento di test del progetto. Dice cosa si testa, con quale
approccio, quando un test passa o fallisce, con quali strumenti e in che tempi. Vale per tutta la
manutenzione: la suite iniziale e le tre CR. I dettagli si scrivono in altri documenti, da produrre:

- la **Test Case Specification**: i requisiti ricavati, i casi di test con i loro dati e la matrice di
  tracciabilità;
- un **Test Execution Report** per ogni baseline (prima delle modifiche, poi dopo CR1, CR2 e CR3), con gli
  esiti, le misure e i difetti trovati. Fa anche da rapporto di avanzamento: non si scrivono report a parte.

Il documento segue la struttura del test plan di Bruegge e Dutoit, coerente con la ISO/IEC/IEEE 29119-3.

## 2. Panoramica del sistema

FADE ha due programmi: `src/main.py`, interattivo, che esegue l'esperimento, e
`src/statistical_analysis/run_analysis_rq1.py`, che analizza i CSV prodotti (Wilcoxon, correzione di
Benjamini-Hochberg, punteggio CFS). Il primo usa una serie di moduli: caricamento (C2), pulizia (C3, con la
configurazione C4), sintomi (C5), operatori (C6), scelta degli operatori applicabili (C7), export (C8) e
cartelle dei risultati (C9). Il secondo (C10) legge solo i CSV.

Il funzionamento, le dipendenze tra i componenti e i rischi noti sono descritti nel
[reverse engineering](01_reverse_engineering.md). Dalla CR1 in poi la struttura cambia: un registro dei
componenti e un runner prendono il posto del ciclo dentro `main.py`.

## 3. Funzionalità da testare/non testare

Si testa il codice di `src/` a ogni baseline. Al posto dei requisiti, che non esistono, si elencano i
componenti e le funzionalità nuove delle CR. La priorità dipende da quanto le CR toccano ogni parte
(panoramica §5.1): se il tempo non basta, si riduce prima il dettaglio dei test a priorità bassa.

| Parte | Cosa si testa | Priorità |
|---|---|---|
| C1 – programma principale | L'esecuzione completa, gli input dell'utente e gli errori | Alta |
| C2 – caricamento | Lettura del CSV e gestione dei file non validi | Bassa |
| C3, C4 – pulizia | Rimozione delle colonne da configurazione e dei valori mancanti | Media |
| C5 – sintomi | I 13 sintomi e la scelta automatica dei gruppi privilegiati | Alta |
| C6 – operatori | I 5 operatori di mutazione | Alta |
| C7 – operatori applicabili | Quali operatori valgono per quale tipo di colonna | Alta |
| C8 – export | Il formato del CSV dei risultati e i nomi di operatori e sintomi | Alta |
| C9 – cartelle | La creazione delle cartelle dei risultati | Bassa |
| C10 – analisi statistica | Aggregazione dei CSV, test statistici, punteggio CFS | Media |
| Installazione | Tutti i moduli si importano; dalla CR1 niente dipendenze inutili | Alta |
| CR1 – registro | Registrazione e scoperta di operatori e sintomi, il runner | Alta |
| CR2 – CLI e configurazione | Argomenti, file di configurazione, precedenze, seed | Alta |
| CR3 – nuovi componenti | Il nuovo operatore e il nuovo sintomo | Media |

**Non si testano:**

- il **codice morto** (funzioni che nessun programma chiama, R8): non ha un comportamento da proteggere e la
  CR1 lo elimina;
- le **prestazioni** e la memoria: nessuna CR le chiede e non c'è un riferimento con cui confrontarle;
- la cartella `results/dataset-RQ2/`, che nessun codice produce (R11).

## 4. Criteri di pass/fail

**Da dove viene il risultato atteso.** In un progetto normale l'oracolo sono i requisiti. In FADE non ci
sono, quindi il risultato atteso di un test viene da due fonti:

1. **la specifica, dove esiste**: README, docstring, documento di reverse engineering e, per i test nuovi, i
   criteri di accettazione delle CR (§7 di ciascuna);
2. **dove la specifica tace, il comportamento attuale del sistema**, osservato eseguendolo. Sono i test di
   caratterizzazione: non dicono che quel comportamento sia giusto, dicono che è quello da conservare.

La Test Case Specification indica per ogni caso di test quale delle due fonti usa.

**Il singolo test** passa se il comportamento osservato coincide con quello atteso, altrimenti fallisce. Un
fallimento è un risultato utile: indica un difetto, oppure una modifica che ha cambiato il comportamento.

**I difetti noti.** Se il comportamento osservato contraddice la specifica, non lo si prende come risultato
atteso: è un difetto. Il suo test controlla il comportamento corretto e si marca `xfail`, così la suite resta
verde finché il difetto non si corregge. Quando una CR lo corregge (per esempio `positive_label` ignorato,
la struttura di `results/` e il doppio conteggio nell'analisi statistica) si toglie il marcatore: il difetto
è chiuso quando quel test passa in CI. Il gruppo può anche decidere di conservare una limitazione; in quel
caso la si dichiara come tale.

**La pull request** si accetta quando:

- la CI è verde: falliscono solo i test marcati `xfail` e documentati;
- un altro membro del gruppo l'ha revisionata con la checklist del §5 del piano di gestione della
  configurazione.

**La CR** è chiusa quando i suoi criteri di accettazione sono verificati, ciascuno con un test, un commit o un
output, e il Test Execution Report della nuova baseline è scritto. Lo scrive chi verifica la CR, a rotazione
chi ci ha lavorato di meno.

**Coverage.** Non si fissa una soglia. Il criterio è che ogni elemento da coprire previsto dalla Test Case
Specification sia esercitato da almeno un test. La coverage di istruzioni e rami si misura per componente e
si confronta con la baseline precedente: un calo va spiegato. Non si usa la coverage totale perché la CR1
elimina il codice morto, e il totale cambierebbe base senza che i test siano cambiati.

## 5. Approccio

### 5.1 Livelli di test

- **Unità**: ogni componente da C2 a C10 da solo e, dalla CR1, le classi che ne prendono il posto.
- **Integrazione**, dalla CR1: registro, componenti e runner insieme. Prima della CR1 i componenti comunicano
  solo attraverso `main.py`, che si prova a livello di sistema.
- **Sistema**: i due programmi eseguiti per intero, con scenari d'uso e golden master, più la verifica di
  installazione.

### 5.2 Come si scelgono i casi di test

I test di unità sono **black-box** e usano il **category partition**: per ogni funzione si individuano i
parametri e le condizioni che contano, si dividono in categorie e scelte, e si combinano. Dentro le categorie
si usano classi di equivalenza e valori limite. Per le parti casuali si usano **test basati su proprietà**
con hypothesis: invece di un valore esatto si controlla una proprietà che vale sempre (per esempio, quante
righe cambiano o entro quali limiti stanno i valori).

In pratica, parte per parte:

- **C2, C3, C9**: categorie sul file o sulla cartella (valido, inesistente, non leggibile) e sui dati (con
  o senza valori mancanti, tabella vuota).
- **C5**: categorie sul tipo di feature e di target e sulla distribuzione dei valori; valori limite come una
  sola categoria o un tasso positivo nullo. La scelta dei gruppi privilegiati si prova su tutte le combinazioni
  di condizioni, compresi i valori vicini alla soglia dei 20 valori distinti.
- **C6**: categorie su operatore, tipo di colonna e percentuale di righe mutate; proprietà con hypothesis.
- **C7, C8**: categorie sul tipo della colonna e sui valori dei sintomi (compreso il valore prima della
  mutazione pari a zero); controllo dello schema del CSV.
- **C10**: categorie sullo stato e sul contenuto della cartella dei risultati, più un'esecuzione sui
  risultati pubblicati dagli autori.
- **Sistema**: scenari d'uso, cioè il flusso principale e le alternative con input non validi.
- **CR1**: dai criteri di accettazione. Il registro contiene esattamente i 5 operatori e i 13 sintomi di
  oggi, con gli stessi nomi; un operatore e un sintomo fittizi si registrano e il runner li usa senza toccare
  il nucleo (test di integrazione).
- **CR2**: category partition sugli argomenti della CLI, validi e non validi (messaggio e codice di uscita);
  tutte le combinazioni di dove un parametro è impostato, per provare la precedenza default < file < CLI;
  due esecuzioni complete con lo stesso seed per la riproducibilità.
- **CR3**: categorie e valori limite sui nuovi componenti (denominatore nullo, feature non applicabile); la
  loro scoperta dal registro e la presenza nel CSV.

### 5.3 Il golden master

Il golden master è un test di sistema: si esegue tutto `main.py` su un campione ridotto del dataset `adult`,
con i generatori casuali fissati, e si confronta l'intero output con una copia salvata.

Rispetto agli scenari ha uno scopo diverso. Uno scenario controlla un comportamento preciso e, se fallisce,
dice cosa si è rotto. Il golden master non controlla che l'output sia giusto, solo che sia **identico a
prima**: copre tutto il programma con un solo test, ma se fallisce dice solo che qualcosa è cambiato. Durante
il refactoring fa da allarme generale; i test di unità dicono dove guardare.

Regole:

- si rigenera **al massimo una volta per CR**, in un commit dedicato che ne spiega il motivo;
- nella CR1 resta **identico nei passi P1–P5** e si rigenera al passo P6, quando cambia l'ordine dei numeri
  casuali (catalogo di refactoring, §2.1);
- se cambia in un passo che non dovrebbe cambiarlo, **non si rigenera**: il passo si annulla e si divide in
  passi più piccoli.

### 5.4 Regressione tra una CR e l'altra

Siccome la suite intera dura pochi minuti, la CI la esegue **tutta a ogni pull request**. Il CIS di ogni CR
(§8 di ciascuna) serve a stabilire quali test **devono** restare identici e quali possono cambiare:

- **CR1** tocca quasi tutto il programma: le chiamate nei test cambiano con il refactoring, i test del codice
  morto si eliminano, i test dei difetti corretti perdono `xfail`.
- **CR2**: i test fuori dal CIS restano identici. Cambiano solo le chiamate dei test toccati dal passaggio del
  seed e dei parametri. Il golden master si rigenera al più una volta, se il seed cambia la sequenza dei
  numeri casuali.
- **CR3** non tocca il nucleo: tutti i test esistenti restano identici e se ne aggiungono di nuovi.

**Regola sui test esistenti** (scostamento SC-01 della CR1, applicato a tutte le CR): si possono aggiornare
import e chiamate, nello stesso commit del refactoring che lo richiede; **non si toccano mai le asserzioni né
i dati di input**. Il revisore lo controlla sul diff della cartella `tests/`.

### 5.5 Strumenti

Tutti i test sono automatici: **pytest** per scriverli ed eseguirli, **hypothesis** per i test basati su
proprietà, **pytest-cov** per la coverage, **GitHub Actions** per la CI. L'input interattivo di `main.py` si
simula. A ogni baseline `scripts/istantanea.ps1` raccoglie esiti, coverage e metriche radon in una cartella
nuova di `docs/regressione/`; pylint, vulture e radon danno anche misure di qualità del codice, che non
bloccano il merge.

Test, dati e golden master sono sotto controllo di configurazione come il codice, con le regole del piano di
gestione della configurazione.

### 5.6 Sospensione e ripresa

Si interrompono test e merge quando continuare non avrebbe senso:

- la **CI non è affidabile**, per errori che non dipendono dal codice;
- il **golden master cambia** in un passo che non dovrebbe cambiarlo (§5.3);
- un **test di proprietà fallisce**: si registra l'esempio trovato da hypothesis, e non si rilancia il test
  sperando che passi.

Lo decide il gruppo. Alla ripresa si riesegue l'intera suite.

## 6. Materiale di testing

- **Ambiente di riferimento**: Windows, Python 3.12, le librerie con le versioni di `requirements-lock.txt`,
  gli strumenti di `requirements-dev.txt`. È l'ambiente della CI (`.github/workflows/test.yml`), che lo
  ricrea a ogni esecuzione; l'esito che conta è il suo.
- **Dati**: i dataset sono benchmark pubblici, senza vincoli di riservatezza. I test di unità usano tabelle
  piccole costruite apposta; il golden master un campione ridotto di `adult`. Finché la CR2 non introduce il
  seed, i generatori casuali si fissano dall'esterno, prima di ogni test. Dati e precondizioni di ogni test
  sono nella Test Case Specification.
- **Hardware**: i PC dei membri del gruppo e i runner Windows di GitHub Actions.

## 7. Calendario

Le tappe sono le baseline. Ciascuna si chiude con il suo Test Execution Report.

- **`BL0-originale`** (commit `33a9dd3`): il sistema al momento del fork, punto di partenza dei test.
- **2026-11-25**: CR1, CR2 e CR3 approvate.
- **2026-12-17**: Test Plan v0.1.
- **`BL1-pre-CR1`**, suite iniziale completa e primo Test Execution Report: [DA DEFINIRE].
- **`BL2-CR1`**: [DA DEFINIRE].
- **`BL3-CR2`**: [DA DEFINIRE].
- **`BL4-CR3`**: [DA DEFINIRE].
- **Prima del 2027-01-13**: discussione del progetto.

La CR1 viene prima delle altre due. La CR3 può procedere in parallelo alla CR2 quando le interfacce della CR1
sono stabili (panoramica §5.2).

## 8. Rischi

Rischi che possono impedire di testare come previsto, o che i test devono aiutare a scoprire. I rischi del
sistema sono descritti nel [reverse engineering](01_reverse_engineering.md) (R1–R12) e al §6 di ogni CR; qui
si riportano i principali per i test.

| Rischio | Esposizione | Come si affronta |
|---|---|---|
| Il refactoring cambia il comportamento senza che nessuno se ne accorga (R1, R10) | Alta | Suite completa prima della CR1, CI a ogni pull request, golden master, passi piccoli |
| Cambiano il formato del CSV o i nomi di operatori e sintomi (R6, V1, V2) | Alta | Test sullo schema del CSV e sui nomi; analisi statistica eseguita sui risultati pubblicati |
| Cambia l'ordine dei numeri casuali (R2) | Alta | Vincolo sull'ordine nei passi P1–P5, una sola rigenerazione del golden master, test di proprietà che non dipendono dai valori esatti |
| Il seed non rende il sistema del tutto ripetibile (CR2) | Alta | Due esecuzioni complete confrontate |
| Poco tempo prima dell'esame | Alta | Test automatici, priorità del §3; se una CR rischia di non chiudersi, lo si dice per tempo al Dott. Cannavale |
| Il golden master cambia per motivi che non sono di comportamento (versioni delle librerie, ordine dei numeri casuali) | Alta | Un solo ambiente di riferimento, campione piccolo, regole del §5.3 |
| Solo tre persone, che sono insieme autori, revisori e verificatori | Media | Pull request piccole, revisione sempre di un'altra persona, verifica a rotazione |
| La CI ha problemi (runner Windows, installazione lenta delle dipendenze) | Media | Versioni fissate dal lock, stesso ambiente in locale; se serve si sospende (§5.6) |
| I test con hypothesis non danno sempre lo stesso esito | Bassa | Un fallimento non si rilancia, l'esempio si registra (§5.6) |

---

## Cronologia

| Versione | Data | Autore | Descrizione |
|---|---|---|---|
| 0.1 | 2026-12-17 | Manuel Giordano | Prima stesura |
