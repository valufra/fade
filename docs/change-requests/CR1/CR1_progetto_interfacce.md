# CR1 – Progetto delle interfacce comuni (passo P2)

> Versione 0.2 – 2026-12-16. **Stato: bozza, da discutere nel gruppo.**
> Passo P2 del [catalogo](CR1_catalogo_refactoring.md) (smell S13 e S14); prepara S11 (P3) e S12 (P4), che
> si chiudono quando operatori e sintomi diventano classi. Riprende i nomi già fissati nella
> [CR1 approvata](CR1_registrabilita_refactoring.md) (§2: `name`, `is_applicable`, `apply`, `compute`, `@register`).

---

## In breve

- **Ogni operatore di mutazione** sarà una classe con un nome, i suoi parametri con i valori di oggi, un
  metodo `is_applicable` ("posso lavorare su questa colonna?") e un metodo `apply` che restituisce il
  dataset mutato.
- **Ogni sintomo** sarà una classe con un nome, una categoria, un metodo `is_applicable` e un metodo
  `compute` che restituisce un numero (o `None`).
- **Un registro** tiene l'elenco degli operatori e quello dei sintomi, nell'ordine in cui si registrano.
  Il runner scorre il registro: non conosce più nessun nome.
- **Un contesto** raccoglie quello che oggi viaggia sempre insieme (dataset, target, etichetta positiva) e
  quello che arriverà dopo (generatore casuale, parametri).
- In questo passo si scrivono **solo le interfacce e i loro test**: il programma non cambia comportamento.
  Su queste interfacce lavorano poi in parallelo P3 (operatori) e P4 (sintomi).

Le decisioni da prendere insieme sono raccolte al §7, ognuna con una proposta.

---

## 1. Il quadro d'insieme

```mermaid
classDiagram
    class Registry {
        +register(cls) cls
        +get(name) type
        +names() list
    }
    class Context {
        +data: DataFrame
        +target: str
        +positive_label: int
        +rng: Generator
        +params: dict
        +for_data(df) Context
        +groups(feature) Groups
    }
    class MutationOperator {
        <<abstract>>
        +name: str
        +default_params: dict
        +is_applicable(series) bool
        +apply(df, column, rng, params) MutationResult
    }
    class MutationResult {
        +data: DataFrame
        +modified_rows: list
    }
    class Symptom {
        <<abstract>>
        +name: str
        +category: str
        +default_params: dict
        +is_applicable(series) bool
        +compute(ctx, feature) float
    }
    class Runner
    MutationOperator <|-- ScaleValues
    MutationOperator <|-- CategoryFlip
    Symptom <|-- GiniIndex
    Symptom <|-- DataStatisticalParity
    MutationOperator ..> MutationResult : restituisce
    Symptom ..> Context : legge
    Registry o-- MutationOperator : OPERATORS
    Registry o-- Symptom : SYMPTOMS
    Runner ..> Registry : scorre
    Runner ..> Context : crea
```

Nel disegno compaiono solo due operatori e due sintomi come esempio: dopo P3 e P4 saranno 5 e 13.
Il runner è il pezzo di P5: qui serve solo a mostrare chi usa cosa.

---

## 2. Operatori di mutazione (`mutation/base.py`)

```python
@dataclass
class MutationResult:
    data: pd.DataFrame      # il nuovo dataset: quello ricevuto non si modifica mai
    modified_rows: list     # indici delle righe scelte, per la stampa del confronto


class MutationOperator(ABC):
    name: ClassVar[str]                  # es. "scale_values": identico a oggi
    default_params: ClassVar[dict] = {}  # es. {"percentage": 20}: i valori di oggi

    @abstractmethod
    def is_applicable(self, series: pd.Series) -> bool:
        """Dice se l'operatore si può applicare a questa colonna."""

    @abstractmethod
    def apply(self, df: pd.DataFrame, column: str,
              rng: np.random.Generator, **params) -> MutationResult:
        """Applica la mutazione a una copia di df e la restituisce."""
```

**Come ci entrano i 5 operatori di oggi** (P3), nell'ordine attuale:

- `increment_decrement_feature`: colonne numeriche; `percentage=20`, `max_variation=0.05`;
- `scale_values`: colonne numeriche; `percentage=20`, `min_factor=0.8`, `max_factor=1.2`;
- `category_flip`: colonne non numeriche; `percentage=15`;
- `replace_synonyms`: colonne non numeriche; `row_percentage=10`, `word_percentage=15`;
- `add_noise`: colonne non numeriche; `percentage=10`, `categorical_threshold=45`, `max_operations=3`.

I valori sono quelli di oggi, compresi i numeri "magici" dentro il codice (S18), che diventano parametri
con un nome. Le percentuali che `main.py` passa oggi coincidono con i default delle firme, quindi non si
perde niente.

Tre scelte da notare:

- **`apply` restituisce anche le righe modificate.** Oggi ogni operatore stampa da sé il confronto prima/dopo
  (`_show_comparison`, smell S17). Quella stampa passa al reporting (P5), che per farla ha bisogno di sapere
  quali righe sono state scelte.
- **`rng` c'è già nella firma, ma fino a P6 non si usa.** In P3 gli operatori continuano a usare `random` e
  `np.random` globali, nello stesso ordine di oggi: così il golden master resta verde. P6 cambia solo il
  corpo dei metodi, non l'interfaccia, ed è lì che il golden master si rigenera, una volta sola.
- **`is_applicable` riceve solo la colonna.** La regola di oggi (numerica o no) si scrive una volta sola in
  una funzione comune, la stessa usata dagli altri punti che oggi applicano lo stesso criterio
  (`pd.api.types.is_numeric_dtype`, smell S14). I controlli interni degli operatori che usano
  `np.issubdtype` restano distinti, perché su una colonna `bool` danno un risultato diverso (catalogo, S14).

---

## 3. Sintomi (`symptoms/base.py`)

```python
class Symptom(ABC):
    name: ClassVar[str]                  # es. "Gini Index": è il symptom_name del CSV, identico a oggi
    category: ClassVar[str]              # "distribution", "relationship" o "group_fairness"
    default_params: ClassVar[dict] = {}

    def is_applicable(self, series: pd.Series) -> bool:
        return True                      # di default vale per ogni feature

    @abstractmethod
    def compute(self, ctx: Context, feature: str) -> float | None:
        """Calcola il sintomo per la feature, sul dataset del contesto."""
```

**Se `is_applicable` dice no, il valore è `None`**, esattamente come oggi Kurtosis, Skewness e Kendall Tau
sulle colonne non numeriche. Anche `compute` può restituire `None`, per esempio quando i gruppi non si
possono individuare.

**I 13 sintomi**, nell'ordine di oggi, che è anche l'ordine delle righe nel CSV:

- *distribution*: Gini Index, Shannon Entropy, Simpson Diversity, Imbalance Ratio, Kurtosis e Skewness
  (questi due solo per colonne numeriche);
- *relationship*: Mutual Information, Kendall Tau (solo numeriche);
- *group_fairness*: Data Statistical Parity, Unprivileged Positive Probability, Privileged Positive
  Probability, Unprivileged Group Unbalance, Privileged Group Unbalance.

**I cinque sintomi di gruppo usano gli stessi gruppi.** Oggi i gruppi si calcolano una volta per feature e
servono a tutti e cinque. Per non ricalcolarli cinque volte, li fornisce il contesto con
`ctx.groups(feature)`, che li calcola la prima volta e poi li ricorda. Il calcolo vero passa in
`symptoms/groups.py` (smell S21). Il punto aperto S24 (stringhe di query o maschere booleane) resta dentro
quel modulo: comunque lo decidiate, l'interfaccia non cambia.

---

## 4. Registro (`core/registry.py`)

```python
class Registry:
    def __init__(self, kind: str): ...
    def register(self, cls):             # usato come decoratore; errore se il nome esiste già
        ...
        return cls
    def get(self, name: str): ...        # errore chiaro se il nome non esiste
    def names(self) -> list[str]: ...    # in ordine di registrazione
    def __iter__(self): ...              # le classi, in ordine di registrazione


OPERATORS = Registry("operatore")
SYMPTOMS = Registry("sintomo")
```

Un operatore si registra così:

```python
@OPERATORS.register
class ScaleValues(MutationOperator):
    name = "scale_values"
    default_params = {"percentage": 20, "min_factor": 0.8, "max_factor": 1.2}

    def is_applicable(self, series):
        return is_numeric(series)

    def apply(self, df, column, rng, **params):
        ...
        return MutationResult(data=modified, modified_rows=rows)
```

**L'ordine conta.** Da esso dipendono l'ordine con cui si applicano gli operatori (e quindi i numeri casuali
consumati) e l'ordine delle righe nel CSV. L'ordine di registrazione è quello in cui Python importa i moduli,
quindi lo fissiamo nel file `__init__.py` di ciascun package: per i sintomi prima `distribution`, poi
`relationship`, poi `group_fairness`. Un test controlla che `OPERATORS.names()` e `SYMPTOMS.names()` siano
identici agli elenchi di oggi (criterio di accettazione 5).

Anche i sintomi consumano numeri casuali: la Mutual Information su feature numeriche usa il generatore
globale di `numpy` (catalogo, §2.1). Per questo deve restare un solo calcolo per feature, nella stessa
posizione della sequenza: è un altro motivo per non cambiare l'ordine dei sintomi fino a P6.

---

## 5. Contesto (`core/context.py`)

```python
@dataclass
class Context:
    data: pd.DataFrame
    target: str
    positive_label: int = 1
    rng: np.random.Generator | None = None    # lo usa P6; la CR2 lo crea dal seed
    params: dict = field(default_factory=dict)  # parametri non legati a un componente (es. soglie dei gruppi)

    def for_data(self, df: pd.DataFrame) -> "Context":
        """Lo stesso contesto su un altro dataset (dalla baseline al dataset mutato)."""

    def groups(self, feature: str) -> Groups | None:
        """Gruppi non privilegiato e privilegiato della feature, calcolati una volta sola."""
```

È l'*Introduce Parameter Object* dello smell S13: i tre dati che oggi viaggiano sempre insieme diventano un
solo oggetto, e la CR2 ci aggiungerà seed e parametri letti dal file di configurazione senza cambiare le
firme degli operatori e dei sintomi.

`positive_label` viaggia nel contesto anche se oggi è ignorato: la correzione B1 (R3) lo userà.

---

## 6. Come li userà il runner (anteprima di P5)

Il ciclo principale diventa così, senza nessun nome cablato:

```python
operators = [cls() for cls in OPERATORS]
symptoms = [cls() for cls in SYMPTOMS]

def compute_symptoms(ctx, feature):
    series = ctx.data[feature]
    return {s.name: s.compute(ctx, feature) if s.is_applicable(series) else None
            for s in symptoms}

for column in features:
    for op in operators:
        if not op.is_applicable(df[column]):
            continue
        result = op.apply(df, column, ctx.rng, **op.default_params)
        console.show_comparison(df, result, column, op.name)
        mutated = ctx.for_data(result.data)
        for feature in features:
            post = compute_symptoms(mutated, feature)
            ...
```

E il criterio di accettazione 4 diventa un test di poche righe: si registra un operatore finto e un sintomo
finto, si esegue il runner su un dataset piccolo e si controlla che compaiano nei risultati, senza aver
toccato il runner. È anche quello che farà la CR3, con componenti veri.

---

## 7. Decisioni da prendere insieme

Per ognuna c'è una proposta: se vi va bene, basta confermarla.

1. **Cosa restituisce `apply`.** Proposta: `MutationResult` (dataset più righe modificate), così la stampa del
   confronto si sposta nel reporting senza cambiare. L'alternativa, restituire solo il dataset, obbliga il
   reporting a ricostruire le righe confrontando i due dataset, e il risultato non sarebbe sempre lo stesso
   (una riga scelta ma rimasta uguale non comparirebbe più).
2. **Dove stanno i parametri.** Proposta: un dizionario `default_params` per classe, passato ad `apply` come
   `**params`. Nella CR2 il file di configurazione potrà sovrascriverli senza toccare le classi.
3. **Come si fissa l'ordine del registro.** Proposta: l'ordine degli import nei file `__init__.py`, più il test
   che lo controlla. L'alternativa è un numero d'ordine dichiarato da ogni classe, più esplicito ma da tenere
   allineato a mano.
4. **I gruppi dei sintomi di gruppo.** Proposta: li calcola il contesto, una volta per feature
   (`ctx.groups`). L'alternativa è un unico componente "famiglia" che restituisce cinque valori insieme, ma
   rompe la regola "un sintomo, una classe" e complica la CR3.
5. **Il registro contiene classi o oggetti.** Proposta: classi; il runner crea un oggetto per ciascuna
   all'inizio dell'esecuzione. Operatori e sintomi non hanno stato, quindi è indifferente, ma le classi
   rendono più semplice il test con componenti finti.
6. **Dove vanno i nuovi file.** La CR1 indica un package `src/fade/` (`fade/core/`, `fade/mutation/`, …).
   Proposta: seguirla, e spostare i moduli esistenti lì dentro nel passo in cui ciascuno viene toccato, non
   tutti in P2. I test si adattano secondo il §2.2 del catalogo (scostamento SC-01 della CR1, proposto):
   cambiano import e chiamate, mai input e asserzioni.
7. **La lingua del codice.** Proposta: nomi e commenti in inglese, come il codice esistente e la CR1 approvata.

---

## 8. Cosa non cambia

- I nomi degli operatori e dei sintomi, e il loro ordine.
- Le formule dei sintomi e lo schema del CSV dei risultati.
- Il comportamento del programma alla fine di P2: le nuove interfacce esistono e hanno i loro test, ma
  nessuno le usa ancora. Le usano P3, P4 e P5.

---

## 9. Cosa contiene la pull request di P2

- `core/registry.py`, `core/context.py`, `mutation/base.py`, `symptoms/base.py`, con le firme di questo
  documento e la funzione comune che classifica una colonna come numerica o no (S14);
- i test del registro: registrazione, nome duplicato rifiutato, nome inesistente, ordine conservato;
- i test del contesto: `for_data` mantiene target ed etichetta, `groups` calcola una volta sola;
- l'aggiornamento della riga P2 nella tabella di tracciabilità del catalogo.

Tutta la suite e il golden master devono restare verdi, perché il resto del programma non è ancora toccato.

---

## Cronologia

| Versione | Data | Autore | Descrizione |
|---|---|---|---|
| 0.1 | 2026-12-13 | Manuel Giordano | Prima bozza, dal codice attuale e dalla CR1 approvata |
| 0.2 | 2026-12-16 | Manuel Giordano | Allineata al catalogo v0.3 e alla CR1 v0.3: smell di P2 (S13, S14), S14 solo per criteri identici, vincolo sui numeri casuali dei sintomi, adattamento dei test secondo SC-01 |
