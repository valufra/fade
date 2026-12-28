"""TD-07 Esportazione dei risultati: test frame della sezione 4.7, schede della sezione 5.7.

Il test case che il documento dà come "Fallisce" è xfail(strict=True): quando il
difetto sarà corretto il test lo segnalerà e il marcatore andrà tolto.
"""
import re
import shutil

import pytest
from conftest import righe_base
from verifiche_comuni import OPERATORI, leggi_risultati


def fallisce_oggi(motivo):
    return pytest.mark.xfail(strict=True, raises=AssertionError, reason=motivo)


# TC-07.1 – NO-1.CA-1 → [OK] file nella cartella del dataset
@pytest.mark.bug_noto
@fallisce_oggi("D8: i dataset trasformati non stanno nella cartella del dataset")
def test_tc_07_1_cartella_dei_dataset_trasformati(esegui):
    run = esegui()
    assert run.codice == 0, f"main.py si è fermato: {run.eccezione!r}"
    attesi = [rf"base/feature_{colonna}_\d{{8}}_\d{{6}}/transformed_base_{colonna}_{operatore}\.csv"
              for colonna, tipo in [("eta", "numeric"), ("lavoro", "categorical")]
              for operatore in OPERATORI[tipo]]
    trovati = sorted(f.relative_to(run.risultati).as_posix() for f in run.risultati.rglob("transformed_*.csv"))
    assert len(trovati) == 5
    for atteso, trovato in zip(sorted(attesi), trovati):
        assert re.fullmatch(atteso, trovato)


# TC-07.2 – CA-2 [error] → [ERR] la cartella results/ manca
def test_tc_07_2_cartella_results_assente(esegui, tmp_path):
    shutil.rmtree(tmp_path / "results")
    run = esegui()
    assert run.codice == 1
    assert isinstance(run.eccezione, OSError)
    assert "ANALYSIS COMPLETE - SUMMARY" in run.output
    assert not (tmp_path / "results").exists()


# TC-07.3 – NO-2 [single] → [ERR] nome non valido per una cartella
def test_tc_07_3_nome_della_feature_con_la_barra(esegui):
    run = esegui(dati=righe_base().rename(columns={"eta": "eta/anni"}))
    assert run.codice == 1
    assert isinstance(run.eccezione, OSError)
    assert len(leggi_risultati(run)) == 115
    assert list(run.risultati.rglob("transformed_*")) == []
