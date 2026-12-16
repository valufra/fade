# FADE – Piano di gestione della configurazione

> `FADE-SCMP-01` · versione 0.7 · **bozza, da approvare dal gruppo**
> Gruppo: Gennaro Francesco Coppola, Manuel Giordano, Claudio Giuseppe Palma – ISTA, Università di Salerno

---

## In breve

Se leggete solo questa parte, vi basta per lavorare:

1. **Si lavora su un proprio branch**, mai direttamente su `Management` o su `main`.
2. **Ogni commit fa una cosa sola** e ha un messaggio come `refactor(CR1/S11): sostituisce il dispatch if/elif con il registro`.
3. **Refactoring e correzioni di bug non stanno mai nello stesso commit.**
4. **Ogni pull request la controlla un altro di noi**, con la checklist del §5, e si unisce solo se la CI è verde.
5. **Se una modifica non è prevista dalla CR**, prima ci si fanno le tre domande del §4.

Il resto del documento spiega il perché e serve da consultazione.

---

## 1. A cosa serve

Durante le tre Change Request cambieremo quasi tutto il codice di FADE. Questo documento stabilisce
come lo facciamo senza perdere il controllo: cosa si può toccare, come si registrano le modifiche, come
si capisce a che punto siamo e come verifichiamo che il risultato sia quello approvato.

È la **gestione della configurazione** (Software Configuration Management) del corso. Seguiamo la
struttura dello standard IEEE 828, ma in versione ridotta: siamo tre persone su un solo repository, senza
fornitori e senza rilasci a utenti esterni, quindi teniamo solo le quattro attività che ci servono
davvero:

- **identificazione**: cosa teniamo sotto controllo (§3);
- **controllo delle modifiche**: come si cambia qualcosa (§4);
- **registrazione dello stato**: come sappiamo a che punto siamo (§6);
- **verifiche**: come controlliamo il risultato (§5 e §7).

## 2. Chi decide

**Il Prof. De Lucia e il Dott. Cannavale** hanno approvato le tre CR il 2026-11-25, senza osservazioni.
Le proposte che avevamo scritto nelle sezioni "Decisioni aperte" valgono quindi come accettate. Il
professore guarderà il progetto **solo alla fine**: per qualsiasi dubbio importante si scrive al
Dott. Cannavale.

**Noi tre** decidiamo tutto il resto, d'accordo tra noi, e **validiamo da soli ogni CR**. Perché la
validazione sia credibile:

- ogni pull request la revisiona una persona diversa da chi l'ha scritta;
- alla chiusura di ogni CR la verifica la fa chi ci ha lavorato di meno (a rotazione);
- le prove si scrivono in un **rapporto di chiusura** (§7), perché alla fine il professore vedrà i
  documenti, non le nostre riunioni.

Se questo documento e una CR dicono cose diverse, vale la CR e si corregge questo documento.

## 3. Cosa teniamo sotto controllo

Nel repository ci sono tre tipi di cose, con regole diverse.

**Si modificano solo dentro una CR:** il codice in `src/` (compreso `config/dataset_config.json`), i test
in `tests/`, i file `requirements*.txt` (compreso `requirements-lock.txt`), il workflow della CI in
`.github/workflows/`, lo script `scripts/istantanea.ps1` e i documenti in `docs/`.
Due attenzioni:

- i test preliminari si toccano solo negli import; il **golden master** si rigenera al massimo una volta
  per CR, in un commit dedicato;
- ogni documento ha una versione (`0.x` finché è bozza, `1.0` quando è approvato, poi `1.1`, `1.2`… per le
  revisioni successive) e una cronologia in fondo.

**Non si modificano mai:** le misure già registrate (`docs/regressione/`, `docs/analisi_statica/`,
`docs/esecuzione_pre_modifica/`; una nuova misura va in una cartella nuova), i dataset in `data/` e i
risultati pubblicati in `results/`.

**Restano fuori da git:** `.venv/`, `.idea/` e i file temporanei di pytest e coverage.

**L'ambiente di riferimento** è Windows con Python 3.12 (lo chiede il criterio 7 della CR1) e le versioni
esatte delle librerie scritte in `requirements-lock.txt`, ricavate dalla baseline. È l'ambiente in cui gira
la **CI** (§5), quindi l'esito che conta è il suo, anche se in locale qualcuno ha una versione di Python
diversa. Il file di lock si aggiorna solo con un commit `build`, quando cambiano `requirements.txt` o
`requirements-dev.txt` (per esempio nel passo P1 della CR1, che toglie le dipendenze inutili).

### Le baseline

Una baseline è una "fotografia" del progetto su cui siamo d'accordo: un commit con un tag git e le misure
prese in quel momento. Ne prevediamo cinque:

- `BL0-originale` – il sistema di partenza (commit `33a9dd3`);
- `BL1-pre-CR1` – fine della preparazione: test, documenti, questo piano e il catalogo, con `src/` ancora
  originale (misure: `regressione/00_baseline` e `analisi_statica/00_pre_CR1`);
- `BL2-CR1`, `BL3-CR2`, `BL4-CR3` – la chiusura di ciascuna CR, con le misure `01_dopo_CR1`, `02_dopo_CR2`,
  `03_dopo_CR3`.

Ogni baseline, da `BL1-pre-CR1` in poi, si porta su `main` e il suo tag si mette lì (vedi "Branch e commit"
al §4): `main` contiene sempre l'ultima baseline. Il sistema originale resta recuperabile dal tag `BL0-originale`.

I tag si creano con `git tag -a <nome> -m "<descrizione>"` e si pubblicano sul remoto con
`git push origin <nome>`. Per ora esiste solo `BL0-originale`, sul commit `33a9dd3`: è il commit da cui
è stato creato il fork (`alfcan/fade`, branch `main`).

## 4. Come si fa una modifica

### Il percorso di una CR

Una CR passa per questi stati, scritti nella sua scheda: **Proposta → Approvata → In lavorazione →
Implementata → Chiusa** (oppure *Respinta*). Le tre CR sono approvate: all'inizio del lavoro su una CR
la si porta a *In lavorazione*.

### Le quattro regole da non violare

Valgono per tutte le CR. Per cambiarle serve il parere del Dott. Cannavale.

- **V1** – lo schema del CSV dei risultati resta identico;
- **V2** – i nomi degli operatori e dei sintomi esistenti restano identici (finiscono nei CSV, nei nomi
  dei file e nell'analisi statistica);
- **V3** – il refactoring non cambia il comportamento: se un output cambia, è una correzione di bug e va
  in un commit a parte;
- **V4** – ogni CR resta nel suo perimetro (quello che la CR dichiara "fuori perimetro" non si fa).

Il perimetro e le decisioni della CR in corso sono riassunti nell'[Appendice](#appendice--la-cr-in-corso-cr1).

### Quando qualcosa non è previsto: le tre domande

Prima di fare una modifica che la CR non prevede, chiedetevi:

1. cambia quello che il programma produce o come si usa?
2. esce dal perimetro della CR?
3. fa fallire un criterio di accettazione?

Se la risposta è **no a tutte e tre**, è una scelta libera: si fa e si scrive nel messaggio di commit e
nel catalogo. Strumenti, tecniche di refactoring, pattern e test in più sono sempre scelte libere.

Se anche **una sola risposta è sì**, è uno **scostamento**: se ne parla tra noi e, se siamo d'accordo, lo si
scrive nella sezione *Scostamenti* del documento della CR (data, cosa cambia, perché, chi ha deciso),
aumentandone la versione. Se lo scostamento tocca V1–V4 o è grosso (per esempio una struttura dei package
molto diversa da quella proposta), prima si scrive al Dott. Cannavale.

Alcune cose della CR sono indicative per natura e cambiarle è normale, purché registrato: l'architettura
target, le firme delle interfacce, le stime dell'analisi d'impatto, l'ordine dei passi.

### Branch e commit

Usiamo due branch fissi, ciascuno con un compito preciso:

- **`main` contiene solo stati validati.** Riceve un merge solo quando una baseline è chiusa e verificata,
  e i tag delle baseline stanno qui. È il branch predefinito del repository, quindi è quello che vede chi
  apre il progetto su GitHub, compreso il professore a fine corso.
- **`Management` è il branch di lavoro**, dove si integra la CR in corso. Può contenere lavoro non ancora
  verificato.

Ognuno lavora su un **branch suo**, creato da `Management` e con un nome che dice CR e sotto-sistema (es.
`CR1-pulizia`, `CR1-mutazioni`, `CR1-sintomi`, `CR1-runner-io`). Il lavoro torna in `Management` con una pull
request revisionata da un altro di noi (§5).

```
CR1-mutazioni ──┐
CR1-sintomi ────┼──► Management ──(CR chiusa e verificata, §7)──► main + tag BL2-CR1
CR1-runner-io ──┘
```

Su `main` non si committa mai direttamente: ci si arriva solo con il merge da `Management` alla chiusura
di una baseline.

Il messaggio di commit è in italiano e ha questa forma:

```
tipo(CR/riferimento): cosa cambia
```

Il **tipo** dice che genere di modifica è: `refactor` (il comportamento non cambia), `fix` (correzione di un
bug: l'output cambia), `test`, `docs`, `build` (dipendenze). Il **riferimento** è l'ID dello smell, del bug o
del rischio, se c'è. Esempi:

```
refactor(CR1/S11): sostituisce il dispatch if/elif con il registro degli operatori
fix(CR1/B3): evita il doppio conteggio dei CSV in run_analysis_rq1
```

## 5. Prima di ogni pull request

La prima voce la controlla la **CI**: a ogni pull request verso `Management` o `main`, GitHub esegue tutta
la test suite nell'ambiente di riferimento (workflow `.github/workflows/test.yml`) e mostra l'esito nella
pull request. **Si fa il merge solo se la CI è verde.** Se un test di proprietà (hypothesis) fallisce una
volta sola, non si rilancia finché passa: si guarda l'esempio che ha trovato.

Le altre voci le controlla chi apre la pull request, e chi la revisiona ricontrolla:

- [ ] la CI è verde: tutti i test passano e falliscono solo quelli già segnati come attesi (xfail, vedi la
      [nota della baseline](regressione/00_baseline/nota.md)); se uno di questi inizia a passare va spiegato perché;
- [ ] i test preliminari sono cambiati solo negli import;
- [ ] nessuna delle regole V1–V4 è violata;
- [ ] ogni commit fa una cosa sola e ha il messaggio nel formato giusto;
- [ ] nel [catalogo della CR1](change-requests/CR1/CR1_catalogo_refactoring.md) sono segnati commit e test degli
      smell risolti;
- [ ] gli eventuali scostamenti sono scritti nel documento della CR.

## 6. Come sappiamo a che punto siamo

Non serve tenere registri a parte: le informazioni sono già nei posti in cui lavoriamo.

- **A che punto è una CR** → il campo *Stato* nella sua scheda.
- **Quali smell abbiamo risolto, con quale commit e quale test** → la tabella di tracciabilità del
  [catalogo](change-requests/CR1/CR1_catalogo_refactoring.md).
- **Cosa è cambiato in un documento** → la sua cronologia.
- **Chi ha cambiato cosa e perché** → `git log`: il riferimento nel messaggio collega ogni commit allo
  smell o al bug.

L'obiettivo è poter seguire ogni modifica lungo la catena
**smell o bug → refactoring → commit → test che lo verifica**.

## 7. Come si chiude una CR

Quando tutto il lavoro di una CR è in `Management`, chi fa la verifica (§2) segue questi passi su
`Management` e ne scrive l'esito nel **rapporto di chiusura** della CR:

1. **Criteri di accettazione** – per ognuno, l'evidenza che è soddisfatto (un test, un commit, un output).
2. **Misure** – si lancia `scripts\istantanea.ps1` con il nome della nuova misura (es. `01_dopo_CR1`) e si
   rifà l'analisi statica con gli stessi comandi di [00_pre_CR1](analisi_statica/00_pre_CR1/nota.md), poi si
   confronta con le misure precedenti.
3. **Verifica dell'analisi d'impatto** – dal diff tra il tag della baseline precedente e `Management`
   si ricava l'elenco dei file davvero modificati (*Actual Impact Set*, AIS), per esempio con
   `git diff --stat -M BL1-pre-CR1 Management`. L'opzione `-M` riconosce i file spostati o rinominati, che
   altrimenti risulterebbero cancellati e ricreati. Ogni file del diff si associa al suo componente
   (C1–C10; N per i moduli nuovi; `tests/`, `requirements*.txt`, `README.md` come voci a sé), perché con
   una ristrutturazione i file si spostano e si dividono e il confronto per nome di file non ha senso.
   L'AIS così ottenuto si confronta con il CIS previsto nella CR (*Candidate Impact Set*): sia con quello
   approvato (§3.2 della CR) sia con l'ultima revisione registrata, se c'è (§3.4):
   - precisione = componenti previsti e davvero modificati ÷ componenti previsti;
   - recall = componenti previsti e davvero modificati ÷ componenti davvero modificati;
   - per i componenti modificati, la profondità prevista (B/M/A/N/X) confrontata con quella reale;
   - un breve commento su cosa avevamo previsto male e perché.
4. **Controllo del diff** – contiene solo file previsti dalla CR o da scostamenti registrati, e nessuna
   modifica a misure, dataset o risultati pubblicati.
5. **Chiusura** – se tutti i controlli sono superati: stato della CR a *Chiusa*, merge di `Management` in
   `main`, tag della baseline su `main` (es. `BL2-CR1`) e push del tag. Se un controllo fallisce, si
   corregge su `Management` e si ripete la verifica: `main` non si tocca finché la CR non è chiusa.

Lo stesso vale per `BL1-pre-CR1`: chiusa la preparazione, `Management` si porta su `main` e il tag si mette lì.

## 8. Come si cambia questo documento

Quando una regola non funziona, se ne parla tra noi, si modifica il file, si aumenta la versione e si
aggiunge una riga alla cronologia.

---

## Appendice – La CR in corso (CR1)

Si aggiorna all'inizio di ogni CR. In caso di dubbio fa fede il
[documento della CR1](change-requests/CR1/CR1_registrabilita_refactoring.md).

**Non fa parte della CR1**, anche se costerebbe poco:

- la CLI non interattiva, il file di configurazione e il seed (sono della CR2): `main.py` resta interattivo;
- nuovi operatori o sintomi (sono della CR3);
- plugin esterni: basta un registro interno;
- modifiche alle formule dei sintomi.

**Decisioni già prese:**

- **R3 / B1** – `positive_label` va usato davvero: si corregge, con un commit `fix` e un test;
- **R4 / B2** – il codice va allineato alla struttura pubblicata di `results/`: commit `fix` e test;
- **R5 / B3** – il doppio conteggio nell'analisi statistica si corregge: commit `fix` e test;
- **R8** – `get_user_defined_conditions` si rimuove insieme al resto del codice morto;
- **D1** – `symptom_percent_change` vale 0 quando il valore iniziale è 0: si lascia così e si documenta;
- **SC-01** – criterio di accettazione 1: le chiamate nei test si aggiornano insieme al refactoring, le
  asserzioni e i dati di input no ([CR1 §9](change-requests/CR1/CR1_registrabilita_refactoring.md)).
  Approvato dal gruppo il 2026-12-16;
- **D2–D4** – le limitazioni accettate nella Test Specification (§5.1.2: A-05, A-06, A-07) si conservano:
  il refactoring non le corregge.

**Ancora da decidere** (vedi il [catalogo](change-requests/CR1/CR1_catalogo_refactoring.md), §4):

- **S24** – sostituire le stringhe di query dei gruppi: cambierebbe l'output in alcuni casi, quindi sarebbe un `fix`;
- **B4** – `sort_values('p_adj')` fallisce se non ci sono sintomi: non è tra le decisioni approvate;
- **B5** – con una console non UTF-8 le mutazioni falliscono in silenzio e il CSV non viene scritto;
- **B6** – su una colonna intera l'incremento tronca il valore e può uscire dal ±5% del range (A-03);
- **B7** – con pandas 3 una colonna di testo solleva `TypeError` invece del `ValueError` dichiarato (A-04);
- **B8** – un target inesistente fa terminare il programma con un'eccezione non gestita (A-11).

**Analisi d'impatto:** la stima approvata è nel §3.2 della CR1; la revisione 1 (SIS e CIS) è nel §3.4.
Alla chiusura si confrontano entrambe con l'AIS (§7 qui sopra).

**Criteri di accettazione:** §7 del documento della CR1, da verificare alla chiusura (§7 qui sopra).

---

## Riferimenti

- IEEE Std 828-2012, *Configuration Management in Systems and Software Engineering* – struttura del piano.
- ISO/IEC/IEEE 14764, *Software Maintenance* – percorso di una modifica.
- S. Bohner, R. Arnold, *Software Change Impact Analysis* – CIS, AIS, precisione e recall.
- M. Fowler, *Refactoring* (2ª ed.) – nomi degli smell e dei refactoring.
- Conventional Commits – modello del formato dei messaggi di commit.

## Cronologia

| Versione | Data | Autore | Descrizione |
|---|---|---|---|
| 0.1 | 2026-12-12 | Manuel Giordano | Prima stesura come "Regole di lavoro del gruppo" |
| 0.2 | 2026-12-13 | Manuel Giordano | Riorganizzato come piano di gestione della configurazione (IEEE 828, ridotto) |
| 0.3 | 2026-12-13 | Manuel Giordano | Riscritto in forma discorsiva con un riassunto iniziale; aggiunti il verificatore a rotazione e il rapporto di chiusura, perché le CR sono validate dal gruppo |
| 0.4 | 2026-12-13 | Manuel Giordano | Nuovo modello dei branch: `main` contiene solo le baseline validate (con i tag), `Management` è il branch di lavoro; eliminati i branch intermedi per CR |
| 0.5 | 2026-12-13 | Manuel Giordano | Aggiunta la CI (GitHub Actions) che esegue i test a ogni pull request; l'ambiente di riferimento è definito da `requirements-lock.txt` ed è quello della CI |
| 0.6 | 2026-12-14 | Manuel Giordano | §7: l'AIS si ricava con `git diff -M` e si confronta per componente, sia con il CIS approvato sia con la revisione registrata nella CR. Appendice: aggiunti D2–D4, lo scostamento SC-01 e i bug B5–B8 da decidere |
| 0.7 | 2026-12-15 | Manuel Giordano | Branch confermati dal gruppo; creato il tag `BL0-originale`; regola delle versioni estesa alle revisioni (1.1, 1.2…); SC-01 approvato dal gruppo (2026-12-16) e spostato tra le decisioni prese |
