"""TD-08 Raccolta dei file: test frame della sezione 4.8, schede della sezione 5.8.

Il caso base è quello dell'analisi RQ1 (sottosezione 2.2), in caso_base_rq1.py.
Il test case che il documento dà come "Fallisce" è xfail(strict=True): quando il
difetto sarà corretto il test lo segnalerà e il marcatore andrà tolto.
"""
import pandas as pd
import pytest
from caso_base_rq1 import analisi, righe_risultati  # noqa: F401
from verifiche_rq1 import (fragilita, sensibilita, verifica_ogni_sintomo, verifica_sintomo,
                           verifica_tabella_base, verifica_termina_analisi)

FILE_DI_ANALISI = {"fade_analysis.csv", "symptom_sensitivity_results.csv"}


def fallisce_oggi(motivo):
    return pytest.mark.xfail(strict=True, raises=AssertionError, reason=motivo)


def nomi(run):
    return {f.name for f in run.risultati.iterdir()}


# TC-08.1 – DD-4 → [OK] caso base dell'analisi RQ1
def test_tc_08_1_caso_base(analisi):
    run = analisi()
    verifica_termina_analisi(run)
    assert len(run.leggi("results.csv")) == 130
    assert "vecchio.csv" not in set(run.leggi("results.csv")["dataset"])
    verifica_sintomo(sensibilita(run).loc["Gini Index"], p=0.00195, r=1, tendenza="Increase", differenze=10)
    verifica_tabella_base(run)


# TC-08.2 – DD-5.RD-1 → [OK] soglia di fragilità per ogni dataset
def test_tc_08_2_due_dataset_diversi(analisi):
    run = analisi({"results_b.csv": righe_risultati(dataset="b.csv", da=11)})
    verifica_termina_analisi(run)
    assert len(run.leggi("results.csv")) == 260
    assert len(run.leggi("fade_analysis.csv")) == 10
    trovati = fragilita(run)
    assert [trovati["b.csv", f, m][0] for f, m in [
        ("eta", "increment_decrement_feature"), ("eta", "scale_values"), ("lavoro", "category_flip"),
        ("lavoro", "replace_synonyms"), ("lavoro", "add_noise")]] == pytest.approx([11.5, 13.5, 15.5, 17.5, 19.5],
                                                                                 abs=5.1e-5)
    assert {chiave for chiave, (_, fragile) in trovati.items() if fragile} == {
        ("a.csv", "lavoro", "add_noise"), ("b.csv", "lavoro", "add_noise")}
    verifica_ogni_sintomo(run, p=0.00000191, r=1, tendenza="Increase", differenze=20)


# TC-08.3 – DD-1 [error] → [ERR] nessun dato da analizzare
def test_tc_08_3_nessun_file(analisi):
    run = analisi({"results_a.csv": None, "results.csv": None})
    assert "Error: No data found to analyze." in run.output
    assert run.codice == 0
    assert nomi(run) == set()


# TC-08.4 – DD-2 [error] → [ERR] results.csv è vuoto
def test_tc_08_4_solo_results_csv_vuoto(analisi):
    run = analisi({"results_a.csv": None, "results.csv": ""})
    assert run.codice == 1
    assert isinstance(run.eccezione, pd.errors.EmptyDataError)
    assert (run.risultati / "results.csv").read_bytes() == run.iniziali["results.csv"] == b""
    assert nomi(run) == {"results.csv"}


# TC-08.5 – DD-3 [single] → [OK] usa il results.csv esistente
def test_tc_08_5_solo_results_csv_leggibile(analisi):
    run = analisi({"results_a.csv": None, "results.csv": righe_risultati()})
    verifica_termina_analisi(run, aggrega=False)
    assert "Loading existing " in run.output
    assert (run.risultati / "results.csv").read_bytes() == run.iniziali["results.csv"]
    verifica_ogni_sintomo(run, p=0.00195, r=1, tendenza="Increase", differenze=10)
    verifica_tabella_base(run)


# TC-08.6 – RD-2 [single] → [OK] il dataset conta una volta
@pytest.mark.bug_noto
@fallisce_oggi("il dataset conta due volte")
def test_tc_08_6_stessi_dati_in_due_file(analisi):
    run = analisi({"results_a_20261201_100000.csv": righe_risultati()})
    assert run.codice == 0, f"run_analysis_rq1.py si è fermato: {run.eccezione!r}"
    assert len(run.leggi("results.csv")) == 130
    verifica_termina_analisi(run)
    verifica_tabella_base(run)
    assert {chiave for chiave, (_, fragile) in fragilita(run).items() if fragile} == {("a.csv", "lavoro", "add_noise")}
    verifica_ogni_sintomo(run, p=0.00195, r=1, tendenza="Increase", differenze=10)
