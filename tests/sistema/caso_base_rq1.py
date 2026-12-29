"""Caso base dell'analisi RQ1 ed esecuzione isolata di run_analysis_rq1.py per i test case
del documento "Test Case Specification, pre modifica" v0.2 (sezione 2.2, appendici A.4 e A.5).

Il modulo offre la fixture `analisi`: un file di test la rende disponibile con
    from caso_base_rq1 import analisi  # noqa: F401
"""
import contextlib
import io
import itertools
import random
import runpy
import shutil
import stat
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

# Import PRIMA di fissare il seme (A.5), come in conftest.py.
import statistical_analysis.run_analysis_rq1  # noqa: F401

SEME = 1
SINTOMI = ["Gini Index", "Shannon Entropy", "Simpson Diversity", "Imbalance Ratio", "Kurtosis", "Skewness",
           "Mutual Information", "Kendall Tau", "Data Statistical Parity", "Unprivileged Positive Probability",
           "Privileged Positive Probability", "Unprivileged Group Unbalance", "Privileged Group Unbalance"]
COPPIE = [("eta", "numeric", "increment_decrement_feature"), ("eta", "numeric", "scale_values"),
          ("lavoro", "categorical", "category_flip"), ("lavoro", "categorical", "replace_synonyms"),
          ("lavoro", "categorical", "add_noise")]
ATTRIBUTI = ["eta", "reddito"]


def righe_risultati(dataset="a.csv", da=1, coppie=COPPIE, attributi=ATTRIBUTI, variazioni=None):
    """Il file results_a.csv di A.4: 13 sintomi × 5 coppie × 2 attributi = 130 righe.

    Per ogni sintomo le 10 variazioni vanno da +da% a +(da + 9)%; il caso base usa da = 1.
    `variazioni` cambia quelle di alcuni sintomi: {sintomo: [percentuali, nell'ordine delle righe]}.
    """
    righe = []
    for sintomo in SINTOMI:
        percentuali = iter((variazioni or {}).get(sintomo, itertools.count(da)))
        for colonna, tipo, mutazione in coppie:
            for attributo in attributi:
                prima, dopo = 1.0, 1 + 0.01 * next(percentuali)
                righe.append({
                    "column": colonna, "dataset": dataset, "column_type": tipo, "mutation_type": mutazione,
                    "is_sensitive": False, "sensitive_attr_analyzed": attributo, "symptom_name": sintomo,
                    "pre_symptom_value": prima, "post_symptom_value": dopo,
                    "symptom_difference": dopo - prima, "symptom_abs_difference": abs(dopo - prima),
                    "symptom_percent_change": (dopo - prima) / prima * 100,
                })
    return pd.DataFrame(righe)


def file_caso_base():
    """I due file in results/ del caso base (sezione 2.2): results_a.csv e la vecchia aggregazione."""
    a = righe_risultati()
    return {"results_a.csv": a, "results.csv": a.iloc[:1].assign(dataset="vecchio.csv")}


@dataclass
class Analisi:
    codice: int                        # codice di uscita del processo
    eccezione: Exception | None        # eccezione non gestita, se c'è
    output: str = field(repr=False)
    risultati: Path                    # cartella results/
    iniziali: dict = field(repr=False)  # {nome: contenuto in byte} dei file messi in results/

    def leggi(self, nome):
        return pd.read_csv(self.risultati / nome)


@pytest.fixture
def analisi(tmp_path, pytestconfig):
    """Restituisce la funzione che esegue run_analysis_rq1.py in una copia isolata del progetto.

    Senza argomenti esegue il caso base; ogni test passa solo i file che cambiano:
    {nome: DataFrame, testo del CSV, oppure None se il file non deve esserci}.
    I file elencati in `sola_lettura` sono bloccati prima dell'avvio e sbloccati alla fine
    del test, anche se il test fallisce.
    """
    script = tmp_path / "src" / "statistical_analysis" / "run_analysis_rq1.py"
    script.parent.mkdir(parents=True)
    shutil.copy(pytestconfig.rootpath / "src" / "statistical_analysis" / "run_analysis_rq1.py", script)
    risultati = tmp_path / "results"
    risultati.mkdir()
    bloccati = []

    def _esegui(file=None, sola_lettura=()):
        tutti = {**file_caso_base(), **(file or {})}
        iniziali = {}
        for nome, contenuto in tutti.items():
            if contenuto is None:
                continue
            testo = contenuto if isinstance(contenuto, str) else contenuto.to_csv(index=False)
            (risultati / nome).write_text(testo, encoding="utf-8")
            iniziali[nome] = (risultati / nome).read_bytes()
        for nome in sola_lettura:
            bloccati.append(risultati / nome)
            bloccati[-1].chmod(stat.S_IREAD)

        random.seed(SEME)
        np.random.seed(SEME)
        codice, eccezione, output = 0, None, io.StringIO()
        with contextlib.redirect_stdout(output):
            try:
                runpy.run_path(str(script), run_name="__main__")
            except SystemExit as uscita:
                codice = uscita.code or 0
            except Exception as errore:     # non gestita: Python uscirebbe con codice 1
                codice, eccezione = 1, errore
        return Analisi(codice, eccezione, output.getvalue(), risultati, iniziali)

    yield _esegui
    for file_bloccato in bloccati:
        file_bloccato.chmod(stat.S_IREAD | stat.S_IWRITE)
