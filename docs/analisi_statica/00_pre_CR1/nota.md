# Analisi statica 00 – Prima della CR1

- **Data:** 2026-12-12
- **Scopo:** individuare gli smell del codice originale. Gli output sono l'evidenza del
  [catalogo smell → refactoring della CR1](../../change-requests/CR1/CR1_catalogo_refactoring.md) e il
  termine di confronto per l'analisi dopo la CR1 (`01_dopo_CR1`).
- **Codice analizzato:** `src/` al commit `dc5ce14`, identico al commit iniziale `33a9dd3` e alla
  [baseline delle metriche](../../regressione/00_baseline/nota.md).
- **Ambiente:** Python 3.14.0 (venv locale), pylint 4.2.0 (astroid 4.4.1), vulture 2.16.

## Comandi

Eseguiti dalla cartella `src/`, sui 9 file `.py` (`$FILES` = `find . -name "*.py" | sort`):

```
python -m pylint --rcfile=/dev/null --persistent=n $FILES  > pylint_completo.txt
python -m pylint --rcfile=/dev/null --persistent=n --disable=all \
  --enable=design,similarities,unused-import,unused-variable,unused-argument,unreachable,broad-exception-caught,bare-except,global-statement,redefined-outer-name,deprecated-method,deprecated-module,dangerous-default-value,import-outside-toplevel,try-except-raise,inconsistent-return-statements \
  --min-similarity-lines=6 --score=n $FILES                > pylint_progetto.txt
python -m vulture . --min-confidence 60 --sort-by-size     > vulture.txt
```

## File

| File | Contenuto |
|---|---|
| `pylint_progetto.txt` | Solo i controlli legati agli smell di progetto (complessità, dimensione, codice inutilizzato, gestione delle eccezioni): **24 messaggi**. È quello usato per il catalogo |
| `pylint_completo.txt` | Tutti i controlli di pylint con la configurazione predefinita: **394 messaggi**, voto 5.07/10. Per la maggior parte sono di stile (241 `trailing-whitespace`, 62 `line-too-long`, 14 `wrong-import-order`) |
| `vulture.txt` | Codice morto con confidenza ≥ 60%: 12 segnalazioni |

## Avvertenze

1. **Lo stile è fuori perimetro.** I messaggi di stile di `pylint_completo.txt` non entrano nel catalogo:
   riformattare tutto il codice gonfierebbe il diff e falserebbe l'Actual Impact Set della CR1.
   Il voto complessivo di pylint quindi **non** è un indicatore da confrontare prima e dopo.
2. **Gli strumenti non vedono tutto.** pylint non conosce le API deprecate di pandas
   (`is_categorical_dtype`). vulture non segnala `get_user_defined_conditions` né `fit`, perché sono importati o
   chiamati da altro codice morto. Questi casi sono nel catalogo grazie alla lettura del codice e alla coverage.
3. **`main.py` è codice a livello di modulo:** come per radon, i controlli di dimensione e complessità di pylint
   misurano solo funzioni e classi, quindi non lo segnalano.
4. **Python 3.14 anziché 3.12.3:** l'ambiente è diverso da quello della baseline. L'analisi statica non
   esegue il codice, ma l'analisi dopo la CR1 va fatta con le stesse versioni degli strumenti
   (fissate in `requirements-dev.txt`).
5. La riga "previous run" in fondo a `pylint_completo.txt` viene dalla cache di pylint e va ignorata.
