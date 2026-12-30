"""Caso base di main.py ed esecuzione isolata per i test case del documento
"Test Case Specification, pre modifica" v0.2 (sezione 2.1, appendici A.1 e A.5)."""
import contextlib
import io
import json
import random
import runpy
import shutil
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

# Import PRIMA di fissare il seme (A.5): alcune librerie, mentre vengono importate,
# consumano numeri dal generatore casuale globale.
import analysis.symptom_calculator  # noqa: F401
import data.loader  # noqa: F401
import data.preprocessor as preprocessor
import mutation.mutation_operator  # noqa: F401
import utils.analysis_helpers  # noqa: F401
import utils.file_utils  # noqa: F401
import utils.result_handlers as result_handlers

SEME = 1
CONFIGURAZIONE = {"default": {"ignore_features": []}, "base.csv": {"ignore_features": ["id"]}}
LAVORI = ["teacher", "doctor", "farmer", "driver"]
POSITIVI_SU_30 = [3, 24, 9, 15]        # righe con esito 1 per ogni lavoro


def righe_base():
    """Le 122 righe di base.csv (A.1), come testo: un test può così scriverci anche '' e '?'."""
    righe = []
    for i in range(120):
        esito = 1 if 7 * (i // 4) % 30 < POSITIVI_SU_30[i % 4] else 0
        righe.append([str(i + 1), str(20 + 3 * i % 41), LAVORI[i % 4], str(esito)])
    righe.append(["121", "30", "", "1"])
    righe.append(["122", "40", "?", "0"])
    return pd.DataFrame(righe, columns=["id", "eta", "lavoro", "esito"])


@dataclass
class Esecuzione:
    codice: int                        # codice di uscita del processo
    eccezione: Exception | None        # eccezione non gestita, se c'è
    output: str = field(repr=False)
    domande: int                       # quante risposte ha chiesto il programma
    risultati: Path                    # cartella results/
    csv: str = field(repr=False)       # contenuto di data/base.csv
    ignorate: list                     # colonne che la configurazione toglie

    def puliti(self):
        """I dati attesi dopo la pulizia, ricavati dal CSV senza usare il codice di FADE."""
        # lettura come testo: una colonna intera con un mancante non diventa reale
        df = pd.read_csv(io.StringIO(self.csv), dtype=str, keep_default_na=False)
        df = df.drop(columns=self.ignorate)
        df = df[~df.isin(["", "?"]).any(axis=1)]
        return pd.read_csv(io.StringIO(df.to_csv(index=False)))


@pytest.fixture
def esegui(tmp_path, monkeypatch, pytestconfig):
    """Restituisce la funzione che esegue main.py in una copia isolata del progetto.

    Senza argomenti esegue il caso base; ogni test passa solo ciò che cambia.
    `dati` è un DataFrame o il testo del CSV; `configurazione` un dict o il testo del JSON.
    """
    for cartella in ("src/config", "src/data", "src/utils", "data", "results"):
        (tmp_path / cartella).mkdir(parents=True)
    main = tmp_path / "src" / "main.py"
    shutil.copy(pytestconfig.rootpath / "src" / "main.py", main)
    # i due moduli che cercano file a partire dalla propria posizione
    monkeypatch.setattr(preprocessor, "__file__", str(tmp_path / "src/data/preprocessor.py"))
    monkeypatch.setattr(result_handlers, "__file__", str(tmp_path / "src/utils/result_handlers.py"))

    def _esegui(risposte=("base.csv", "esito", "1"), dati=None, configurazione=None, ignorate=("id",)):
        dati = righe_base() if dati is None else dati
        csv = dati if isinstance(dati, str) else dati.to_csv(index=False)
        (tmp_path / "data" / "base.csv").write_text(csv, encoding="utf-8")
        configurazione = CONFIGURAZIONE if configurazione is None else configurazione
        if not isinstance(configurazione, str):
            configurazione = json.dumps(configurazione)
        (tmp_path / "src/config/dataset_config.json").write_text(configurazione, encoding="utf-8")

        domande = []

        def rispondi(prompt=""):
            domande.append(prompt)
            if len(domande) > len(risposte):
                pytest.fail(f"domanda non prevista: {prompt!r}")
            return risposte[len(domande) - 1]

        monkeypatch.setattr("builtins.input", rispondi)
        random.seed(SEME)
        np.random.seed(SEME)
        codice, eccezione, output = 0, None, io.StringIO()
        with contextlib.redirect_stdout(output):
            try:
                runpy.run_path(str(main), run_name="__main__")
            except SystemExit as uscita:
                codice = uscita.code or 0
            except Exception as errore:     # non gestita: Python uscirebbe con codice 1
                codice, eccezione = 1, errore
        return Esecuzione(codice, eccezione, output.getvalue(), len(domande),
                          tmp_path / "results", csv, list(ignorate))

    return _esegui
