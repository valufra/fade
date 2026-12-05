"""Test di sistema di src/main.py sulle risposte dell'utente: file inesistente,
target inesistente ed etichetta positiva non valida (TC-105, TC-106, TC-107 della
Test Specification).

Come nel golden master, main.py viene eseguito in una copia isolata del progetto
(cartella temporanea) con le risposte a input() simulate.
"""
import random
import runpy
import shutil
from pathlib import Path

import numpy as np
import pytest

# Import PRIMA di fissare il seed (PRE-02): alcune librerie, mentre vengono importate,
# consumano numeri dal generatore casuale globale.
import analysis.symptom_calculator  # noqa: F401
import data.loader  # noqa: F401
import data.preprocessor  # noqa: F401
import mutation.mutation_operator  # noqa: F401
import utils.analysis_helpers  # noqa: F401
import utils.file_utils  # noqa: F401
import utils.result_handlers as result_handlers

DATI = Path(__file__).parent.parent / "golden" / "dati" / "adult_campione.csv"


@pytest.fixture
def progetto(tmp_path, monkeypatch, pytestconfig):
    """Copia isolata del progetto con DS-04 come data/adult.csv; restituisce la funzione che esegue main.py."""
    (tmp_path / "src").mkdir()
    (tmp_path / "data").mkdir()
    (tmp_path / "results").mkdir()
    shutil.copy(pytestconfig.rootpath / "src" / "main.py", tmp_path / "src" / "main.py")
    shutil.copy(DATI, tmp_path / "data" / "adult.csv")
    monkeypatch.setattr(result_handlers, "__file__", str(tmp_path / "src" / "utils" / "result_handlers.py"))

    def esegui(risposte):
        risposte = iter(risposte)
        monkeypatch.setattr("builtins.input", lambda prompt="": next(risposte))
        random.seed(42)
        np.random.seed(42)
        runpy.run_path(str(tmp_path / "src" / "main.py"), run_name="__main__")

    esegui.risultati = tmp_path / "results"
    return esegui


# TC-105 – File inesistente
def test_file_inesistente(progetto, capsys):
    with pytest.raises(SystemExit) as uscita:
        progetto(["non_esiste.csv"])
    assert uscita.value.code == 1
    assert "Error loading dataset" in capsys.readouterr().out
    assert list(progetto.risultati.iterdir()) == []


# TC-106 – Target inesistente
def test_target_inesistente(progetto):
    # il programma segnala il target mancante e termina, ma con un'eccezione
    # non gestita, a differenza del file inesistente (anomalia A-11).
    with pytest.raises(ValueError, match="non_esiste.*does not exist"):
        progetto(["adult.csv", "non_esiste"])
    assert list(progetto.risultati.iterdir()) == []


# TC-107 – Etichetta positiva non valida
def test_etichetta_positiva_non_valida_usa_il_default(progetto, capsys):
    # si usa l'etichetta 1 e l'esecuzione termina come in TC-103.
    progetto(["adult.csv", "income", "abc"])
    output = capsys.readouterr().out
    assert "Invalid input for positive label. Using default: 1" in output
    assert "Error applying" not in output
    assert "FRAMEWORK EXECUTION COMPLETED SUCCESSFULLY" in output
