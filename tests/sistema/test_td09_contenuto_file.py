"""TD-09 Contenuto dei file: test frame della sezione 4.9, schede della sezione 5.9
(Test Case Specification v0.3).

Il caso base è quello dell'analisi RQ1 (sottosezione 2.2), in caso_base_rq1.py.
Il test case che il documento dà come "Fallisce" è xfail(strict=True): quando il
difetto sarà corretto il test lo segnalerà e il marcatore andrà tolto.
"""
import re

import numpy as np
import pandas as pd
import pytest
from caso_base_rq1 import analisi, righe_risultati  # noqa: F401
from verifiche_rq1 import (TABELLA_BASE, sensibilita, verifica_aggregazione, verifica_ogni_sintomo,
                           verifica_sintomo, verifica_tabella_base, verifica_termina_analisi)

PERCENTUALE = "symptom_percent_change"


def fallisce_oggi(motivo):
    return pytest.mark.xfail(strict=True, raises=AssertionError, reason=motivo)


def nomi(run):
    return {f.name for f in run.risultati.iterdir()}


# TC-09.1 – CO-2 [error] → [ERR] manca una colonna necessaria
def test_tc_09_1_colonna_mancante(analisi):
    run = analisi({"results_a.csv": righe_risultati().drop(columns=PERCENTUALE)})
    assert run.codice == 1
    assert isinstance(run.eccezione, KeyError)
    verifica_aggregazione(run)
    assert PERCENTUALE not in run.leggi("results.csv").columns
    assert nomi(run) == {"results_a.csv", "results.csv"}


# TC-09.2 – CO-3 [error] → [ERR] un file è vuoto
def test_tc_09_2_un_file_vuoto(analisi):
    run = analisi({"results_b.csv": ""})
    assert run.codice == 1
    assert isinstance(run.eccezione, pd.errors.EmptyDataError)
    assert (run.risultati / "results.csv").read_bytes() == run.iniziali["results.csv"]
    assert nomi(run) == {"results_a.csv", "results_b.csv", "results.csv"}


# TC-09.3 – VP-3 [error] → [ERR] nessuna percentuale valida
@pytest.mark.bug_noto
@fallisce_oggi("senza percentuali valide l'analisi si ferma con un'eccezione")
def test_tc_09_3_nessuna_percentuale_valida(analisi):
    run = analisi({"results_a.csv": righe_risultati().assign(**{PERCENTUALE: np.nan})})
    assert run.codice == 0, f"run_analysis_rq1.py si è fermato: {run.eccezione!r}"
    # la scheda non fissa il testo del messaggio
    assert re.search(r"\bno\b.*data", run.output, re.IGNORECASE)
    verifica_aggregazione(run)
    assert nomi(run) == {"results_a.csv", "results.csv"}


# TC-09.4 – VP-4 [error] → [ERR] una percentuale è un testo
def test_tc_09_4_percentuale_scritta_come_testo(analisi):
    dati = righe_risultati().astype({PERCENTUALE: object})
    dati.loc[0, PERCENTUALE] = "n/d"
    run = analisi({"results_a.csv": dati})
    assert run.codice == 1
    assert isinstance(run.eccezione, TypeError)
    verifica_aggregazione(run)
    assert run.leggi("results.csv").loc[0, PERCENTUALE] == "n/d"
    assert nomi(run) == {"results_a.csv", "results.csv"}


# TC-09.5 – VP-2 [single] → [OK] le due righe non valide sono scartate
def test_tc_09_5_una_percentuale_infinita_e_una_mancante(analisi):
    dati = righe_risultati()
    assert dati.loc[[0, 40], "symptom_name"].tolist() == ["Gini Index", "Kurtosis"]
    dati.loc[0, PERCENTUALE] = np.inf
    dati.loc[40, PERCENTUALE] = np.nan
    run = analisi({"results_a.csv": dati})
    verifica_termina_analisi(run)
    sintomi = sensibilita(run)
    verifica_sintomo(sintomi.loc["Gini Index"], p=0.00391, r=1, tendenza="Increase", differenze=9)
    assert sintomi.loc["Kurtosis", "Non_Zero_Count"] == 9
    verifica_ogni_sintomo(run, p=0.00195, r=1, tendenza="Increase", differenze=10, tranne=["Gini Index", "Kurtosis"])
    verifica_tabella_base(run, tabella={**TABELLA_BASE, ("eta", "increment_decrement_feature"): (1.5417, False)})
