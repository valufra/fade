"""Supporto dei test di integrazione.

È l'unico punto in cui questi test importano i moduli di src/: se un refactoring li sposta
o ne cambia le chiamate, si adattano solo questo file e tests/sistema/conftest.py.
"""
import contextlib
import importlib.util
import io
import runpy
import shutil
from pathlib import Path

import pandas as pd

import statistical_analysis.run_analysis_rq1  # noqa: F401
from analysis.symptom_calculator import SymptomCalculator
from data.preprocessor import DataPreprocessor
from mutation.mutation_operator import MutationOperator
from utils.analysis_helpers import get_applicable_operators

TESTS = Path(__file__).parents[1]
ANALISI_RQ1 = Path("src", "statistical_analysis", "run_analysis_rq1.py")

# main.py si esegue come nei test di sistema. Il loro conftest.py si carica dal percorso,
# perché in tests/ ce n'è più di uno e "import conftest" sarebbe ambiguo.
_spec = importlib.util.spec_from_file_location("supporto_sistema", TESTS / "sistema" / "conftest.py")
_sistema = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_sistema)
esegui, righe_base = _sistema.esegui, _sistema.righe_base


# --- Uscite di main.py ---

def leggi_risultati(run):
    """Il CSV dei risultati prodotto da main.py."""
    (file,) = run.risultati.glob("results_*.csv")
    return pd.read_csv(file)


def leggi_trasformato(run, colonna, operatore):
    """Il dataset trasformato, ovunque si trovi in results/."""
    (file,) = run.risultati.rglob(f"transformed_base_{colonna}_{operatore}.csv")
    return pd.read_csv(file, keep_default_na=False)


def analizza(run):
    """Esegue run_analysis_rq1.py sulla cartella results/ appena scritta da main.py."""
    script = run.risultati.parent / ANALISI_RQ1
    script.parent.mkdir(parents=True)
    shutil.copy(TESTS.parent / ANALISI_RQ1, script)
    with contextlib.redirect_stdout(io.StringIO()):
        runpy.run_path(str(script), run_name="__main__")


# --- Moduli usati senza main.py ---

def pulisci(dati):
    with contextlib.redirect_stdout(io.StringIO()):
        return DataPreprocessor().clean_data_only(dati)[0]


def operatori(dati, colonna):
    return get_applicable_operators(colonna, dati)


def applica(operatore, dati, colonna):
    with contextlib.redirect_stdout(io.StringIO()):
        return getattr(MutationOperator(dati), operatore)(colonna)


def sintomi(dati, target, feature):
    """{nome: valore} dei sintomi che si applicano alla feature."""
    tutti = SymptomCalculator(dati, target).calculate_symptoms_for_feature(feature)
    return {nome: valore for nome, valore in tutti.items() if valore is not None}
