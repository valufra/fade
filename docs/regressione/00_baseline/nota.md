# Istantanea 00 – Baseline prima della CR1

- **Data:** 2026-12-05
- **Scopo:** stato di riferimento del sistema prima di qualsiasi modifica a `src/` per la CR1,
  da confrontare con le istantanee successive (`01_dopo_CR1`, `02_dopo_CR2`, `03_dopo_CR3`).
- **Commit misurato:** `4d91351` (codice di `src/` invariato dal commit iniziale `33a9dd3`; suite di test
  allineata alla Test Specification FADE-TS-01 v0.3).
- **Comando:** `powershell -ExecutionPolicy Bypass -File scripts\istantanea.ps1 00_baseline`
- **Stato:** committata il 2026-12-05 (commit bff8ac6); riferimento ufficiale per il confronto con le istantanee successive.
- **Sostituisce** la baseline del 2026-11-29 (commit `b20a155`, 144 test, coverage 64%), presa prima che la
  suite venisse completata e allineata alla Test Specification.

## File

| File | Contenuto |
|---|---|
| `commit.txt` | Hash del commit misurato |
| `requirements-lock.txt` | `pip freeze` dell'ambiente usato |
| `pytest.txt` | Output completo di pytest, con la tabella della coverage |
| `pytest.xml` | Esito di ogni singolo test (JUnit) |
| `coverage.json` | Coverage per file e per riga |
| `radon_cc.txt`, `radon_mi.txt`, `radon_raw.txt` | Complessità ciclomatica, indice di manutenibilità, righe di codice |

## Riepilogo

**Test:** 154 passati, 8 xfail, 0 falliti, 72 warning, 56 s.
Nel file JUnit risultano 162 test con 8 "skipped": sono gli 8 xfail, che JUnit conta come saltati.
Sette xfail corrispondono ai test case con anomalia aperta della Test Specification (TC-45, TC-59, TC-60,
TC-63, TC-95, TC-97, TC-102); l'ottavo è un test fuori ambito su `identify_feature_types`.

**Coverage (rami inclusi):** 66% complessivo.

| Modulo | Coverage | Nota |
|---|---|---|
| `data/loader.py` | 100% | |
| `mutation/mutation_operator.py` | 97% | Scoperte le righe 215 e 327, irraggiungibili dopo la pulizia del dataset |
| `statistical_analysis/run_analysis_rq1.py` | 97% | Scoperta la riga 174 (avvio come script) |
| `analysis/symptom_calculator.py` | 94% | Scoperte: righe irraggiungibili dopo la pulizia (28, 130), un `pass` inerte (200), le eccezioni di Mutual Information e Kendall Tau (221–222, 229–230) |
| `data/preprocessor.py` | 69% | Il resto è codice morto (encoding, fit/transform) e il ramo booleano irraggiungibile (86–87) |
| `utils/result_handlers.py` | 68% | Il resto è codice morto (`generate_comprehensive_final_dataset`) |
| `utils/analysis_helpers.py` | 17% | Il resto è codice morto (`get_user_defined_conditions`) |
| `utils/file_utils.py` | 16% | Il resto è codice morto (`export_transformed_datasets_hierarchical`) |
| `main.py` | 0% | Artefatto di misura: golden master e test di sistema eseguono una copia in una cartella temporanea |

**Metriche del codice (radon):** identiche alla baseline precedente, perché `src/` non è cambiato.
- Complessità ciclomatica media: **B (5.41)** su 41 blocchi; 5 blocchi in classe C:
  `generate_comprehensive_final_dataset` (15, codice morto), `calculate_symptoms_for_feature` (14),
  `export_streamlined_results` (13), `infer_group_conditions` (11), `add_noise` (11).
- Indice di manutenibilità: tutti i file in classe A; i più bassi sono `mutation_operator.py` (48.2)
  e `main.py` (53.3).
- Dimensione: 1.693 righe totali, 909 di codice sorgente (SLOC), 224 di commento.

**Ambiente:** Python 3.12.3, pandas 3.1.1, numpy 2.5.4, scikit-learn 1.9.1, scipy 1.18.1,
nltk 3.10.4, torch 2.15.0, pytest 9.2.0, pytest-cov 7.1.0, hypothesis 6.170.24, radon 6.0.1.

## Avvertenze per il confronto

1. **La complessità ciclomatica non vede `main.py`:** tutta la sua logica è codice a livello di
   modulo (sotto `if __name__ == '__main__':`), e radon misura solo funzioni e classi. Dopo la CR1
   il runner diventerà un insieme di funzioni e comparirà nella media: confrontare per componente,
   non solo la media complessiva. L'indice di manutenibilità invece include `main.py`.
2. **La coverage totale cambierà denominatore** quando la CR1 eliminerà il codice morto: confrontare
   soprattutto la coverage dei moduli raggiungibili.
3. **I file cambieranno nome** con la CR1 (`symptom_calculator.py` → `symptoms/…` ecc.): raggruppare
   le metriche per componente (C1–C10 del documento di reverse engineering).
4. **Gli xfail sono attesi:** se dopo una CR un xfail diventa "XPASS" (`strict=True` lo fa fallire), vuol
   dire che un'anomalia è stata corretta; il test va tolto da xfail e la Test Specification aggiornata.
   Con la CR1 sono previsti almeno il passaggio di TC-102 (A-10) e la rimozione dei test su
   `identify_feature_types`, che cambiano i conteggi.
5. **hypothesis non è deterministico:** genera input diversi a ogni esecuzione; i conteggi dei test
   non cambiano, ma un fallimento raro può comparire in una sola esecuzione.
6. **Il test `test_riproduce_i_risultati_committati` legge tutta la cartella `results/`:** un
   `results_*.csv` lasciato da un run di `main.py` lo fa fallire. Lo script rifiuta di partire se
   trova file non tracciati in `results/`.
7. `radon` non è (ancora) in `requirements-dev.txt`: è stato installato a parte.
8. I file generati dallo script sono in UTF-8 con BOM (comportamento di `Out-File` in Windows
   PowerShell 5.1); questa nota è in UTF-8 senza BOM.
