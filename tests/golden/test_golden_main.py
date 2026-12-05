"""Golden master di src/main.py: un run completo, con seed fisso e risposte
simulate a input(), deve produrre esattamente il CSV di riferimento.

Input:  tests/golden/dati/adult_campione.csv, 300 righe di data/adult.csv estratte con
        pd.read_csv("data/adult.csv")[COLONNE].sample(n=300, random_state=0)
Output: tests/golden/atteso/results_adult_campione.csv

Per rigenerare il riferimento (SOLO dopo una modifica voluta e discussa nel gruppo):
    $env:FADE_AGGIORNA_GOLDEN = "1"; .venv\\Scripts\\python -m pytest -m golden
"""
import os
import random
import re
import runpy
import shutil
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

# Import PRIMA di fissare il seed: alcune librerie, mentre vengono importate,
# consumano numeri dal generatore casuale globale e renderebbero il run non ripetibile.
import analysis.symptom_calculator  # noqa: F401
import data.loader  # noqa: F401
import data.preprocessor  # noqa: F401
import mutation.mutation_operator  # noqa: F401
import utils.analysis_helpers  # noqa: F401
import utils.file_utils  # noqa: F401
import utils.result_handlers as result_handlers

CARTELLA = Path(__file__).parent
DATI = CARTELLA / "dati" / "adult_campione.csv"
ATTESO = CARTELLA / "atteso" / "results_adult_campione.csv"
RISPOSTE = ["adult.csv", "income", "1"]       # dataset, target, positive label


@pytest.fixture
def run_completo(tmp_path, monkeypatch, pytestconfig, capsys):
    """Esegue main.py in una copia isolata del progetto e restituisce (risultati, cartella, output)."""
    (tmp_path / "src").mkdir()
    (tmp_path / "data").mkdir()
    (tmp_path / "results").mkdir()
    shutil.copy(pytestconfig.rootpath / "src" / "main.py", tmp_path / "src" / "main.py")
    # chiamato adult.csv perché si applichi la configurazione di adult (fnlwgt, education.num)
    shutil.copy(DATI, tmp_path / "data" / "adult.csv")
    monkeypatch.setattr(result_handlers, "__file__", str(tmp_path / "src" / "utils" / "result_handlers.py"))

    risposte = iter(RISPOSTE)
    monkeypatch.setattr("builtins.input", lambda prompt="": next(risposte))

    random.seed(42)
    np.random.seed(42)
    runpy.run_path(str(tmp_path / "src" / "main.py"), run_name="__main__")

    file_risultati = list((tmp_path / "results").glob("results_adult_*.csv"))
    assert len(file_risultati) == 1
    return pd.read_csv(file_risultati[0]), tmp_path / "results", capsys.readouterr().out


# TC-101 – Riprodurre i risultati di riferimento
@pytest.mark.golden
def test_risultati_uguali_al_riferimento(run_completo):
    risultati, _, _ = run_completo
    if os.environ.get("FADE_AGGIORNA_GOLDEN") == "1":
        ATTESO.parent.mkdir(exist_ok=True)
        risultati.to_csv(ATTESO, index=False)
        pytest.skip("Riferimento rigenerato: controllare il diff prima di committarlo")
    atteso = pd.read_csv(ATTESO)
    pd.testing.assert_frame_equal(risultati, atteso, check_exact=False, rtol=1e-9, atol=1e-12)


# TC-102 – Esportare i dataset trasformati
@pytest.mark.golden
@pytest.mark.bug_noto
@pytest.mark.xfail(strict=True, raises=AssertionError,
                   reason="A-10: le cartelle sono scritte in results/ senza la cartella del dataset "
                          "(correzione prevista dalla CR1)")
def test_dataset_trasformati_esportati(run_completo):
    _, cartella, _ = run_completo
    # README: results/{dataset}/feature_{feature}_{timestamp}/transformed_*.csv
    cartella_dataset = cartella / "adult"
    assert cartella_dataset.is_dir()
    cartelle = sorted(p.name.rsplit("_", 2)[0] for p in cartella_dataset.iterdir() if p.is_dir())
    # fnlwgt ed education.num eliminate dalla configurazione; income è il target
    assert cartelle == ["feature_age", "feature_education", "feature_hours.per.week",
                        "feature_race", "feature_sex", "feature_workclass"]
    # 2 feature numeriche x 2 operatori + 4 categoriche x 3 operatori = 16 dataset
    assert len(list(cartella_dataset.glob("feature_*/transformed_*.csv"))) == 16


RIGA_VARIAZIONE = re.compile(
    r"^\s*- (?P<sintomo>.+?): (?P<pre>-?\d+\.\d{3}) -> (?P<post>-?\d+\.\d{3}) \(Δ(?P<delta>[+-]\d+\.\d{3})\)$")


# TC-104 – Report delle variazioni a console
@pytest.mark.golden
def test_report_delle_variazioni_a_console(run_completo):
    # si stampano solo le variazioni con |delta| > 0,01; quelle con |delta| > 0,1
    # sono seguite dall'avviso "SIGNIFICANT CHANGE". I valori stampati sono arrotondati a
    # 3 decimali: con |delta| stampato = 0,100 non si può decidere, quindi non si controlla.
    _, _, output = run_completo
    righe = output.splitlines()
    variazioni = 0
    for i, riga in enumerate(righe):
        m = RIGA_VARIAZIONE.match(riga)
        if not m:
            continue
        variazioni += 1
        delta = abs(float(m["delta"]))
        segue_avviso = i + 1 < len(righe) and "SIGNIFICANT CHANGE" in righe[i + 1]
        assert delta >= 0.010, riga
        if delta >= 0.101:
            assert segue_avviso, riga
        elif delta <= 0.099:
            assert not segue_avviso, riga
    assert variazioni > 0


# TC-103 – Applicare tutti gli operatori e completare
@pytest.mark.golden
def test_nessun_operatore_fallisce(run_completo):
    # main.py cattura le eccezioni degli operatori e prosegue: le cerchiamo nel log.
    _, _, output = run_completo
    assert "Error applying" not in output
    assert "FRAMEWORK EXECUTION COMPLETED SUCCESSFULLY" in output
