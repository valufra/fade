"""Smoke test: ogni modulo di src/ si importa senza errori.

È il controllo minimo prima degli altri test; serve anche a verificare
che il modulo finto di torch e la configurazione del path funzionino.
"""
import importlib

import pytest

MODULI = [
    "data.loader",
    "data.preprocessor",
    "analysis.symptom_calculator",
    "mutation.mutation_operator",
    "utils.analysis_helpers",
    "utils.file_utils",
    "utils.result_handlers",
    "statistical_analysis.run_analysis_rq1",
]


# TC-01 – Ogni modulo si importa
@pytest.mark.parametrize("nome", MODULI)
def test_modulo_importabile(nome):
    assert importlib.import_module(nome) is not None
