"""Test di src/utils/result_handlers.py: export_streamlined_results scrive il CSV
dei risultati, cioè il CONTRATTO con run_analysis_rq1.py e con i risultati già
committati. Lo schema non deve cambiare (vincolo delle CR).
"""
import re

import pandas as pd
import pytest

import utils.result_handlers as result_handlers
from utils.result_handlers import export_streamlined_results


@pytest.fixture
def cartella_risultati(tmp_path, monkeypatch):
    """Reindirizza l'export in tmp_path/results invece che nella cartella results/ vera.

    La funzione scrive in <cartella del modulo>/../../results: cambiando __file__
    del modulo, quel percorso diventa tmp_path/results.
    """
    monkeypatch.setattr(result_handlers, "__file__", str(tmp_path / "src" / "utils" / "result_handlers.py"))
    cartella = tmp_path / "results"
    cartella.mkdir()
    return cartella


def risultato(**sintomi):
    """Un elemento di results come lo costruisce main.py; i sintomi come pre_X / post_X."""
    base = {
        "mutation_source_feature": "age",
        "dataset": "adult.csv",
        "mutation_source_feature_type": "numeric",
        "mutation_type": "scale_values",
        "sensitive_attr_analyzed": "sex",
        "sensitive_attr_type": "categorical",
    }
    base.update(sintomi)
    return base


def esporta(risultati):
    """Esporta e rilegge il CSV prodotto."""
    file = export_streamlined_results(risultati, "adult.csv")
    return file, pd.read_csv(file)


# --- 1. Schema del CSV ----------------------------------------------------------------

# TC-78 – Schema invariato
def test_schema_uguale_ai_risultati_committati(cartella_risultati, pytestconfig):
    _, csv = esporta([risultato(**{"pre_Gini Index": 0.1, "post_Gini Index": 0.2})])
    committato = pd.read_csv(pytestconfig.rootpath / "results" / "results_adult.csv", nrows=0)
    assert list(csv.columns) == list(committato.columns)


# TC-79 – Nome del file
def test_nome_del_file(cartella_risultati):
    file, _ = esporta([risultato(**{"pre_Gini Index": 0.1, "post_Gini Index": 0.2})])
    assert re.fullmatch(r"results_adult_\d{8}_\d{6}\.csv", file.replace("\\", "/").split("/")[-1])


# --- 2. Contenuto delle righe ----------------------------------------------------------

# TC-80 – Una riga per sintomo con differenze
def test_una_riga_per_sintomo_con_differenze_calcolate(cartella_risultati):
    _, csv = esporta([risultato(**{
        "pre_Gini Index": 0.2, "post_Gini Index": 0.5,
        "pre_Shannon Entropy": 2.0, "post_Shannon Entropy": 1.5,
    })])
    assert csv["symptom_name"].tolist() == ["Gini Index", "Shannon Entropy"]
    entropia = csv.set_index("symptom_name").loc["Shannon Entropy"]
    assert entropia["symptom_difference"] == pytest.approx(-0.5)
    assert entropia["symptom_abs_difference"] == pytest.approx(0.5)
    assert entropia["symptom_percent_change"] == pytest.approx(-25.0)


# TC-81 – Metadati copiati
def test_metadati_copiati_dal_risultato(cartella_risultati):
    _, csv = esporta([risultato(**{"pre_Gini Index": 0.1, "post_Gini Index": 0.2})])
    riga = csv.iloc[0]
    assert (riga["column"], riga["dataset"], riga["column_type"]) == ("age", "adult.csv", "numeric")
    assert (riga["mutation_type"], riga["sensitive_attr_analyzed"]) == ("scale_values", "sex")


# TC-82 – Valore di `is_sensitive`
def test_is_sensitive_sempre_false(cartella_risultati):
    # Il campo non esiste nei risultati: il codice lo imposta fisso a False.
    _, csv = esporta([risultato(**{"pre_Gini Index": 0.1, "post_Gini Index": 0.2})])
    assert not csv["is_sensitive"].any()


# TC-83 – Saltare i sintomi `None`
def test_sintomi_con_valore_none_vengono_saltati(cartella_risultati):
    _, csv = esporta([risultato(**{
        "pre_Gini Index": 0.1, "post_Gini Index": 0.2,
        "pre_Kurtosis": None, "post_Kurtosis": None,
    })])
    assert csv["symptom_name"].tolist() == ["Gini Index"]


# TC-84 – Saltare un sintomo senza valore post
def test_sintomo_presente_solo_prima_viene_saltato(cartella_risultati):
    _, csv = esporta([risultato(**{
        "pre_Gini Index": 0.1, "post_Gini Index": 0.2, "pre_Skewness": 1.0,
    })])
    assert csv["symptom_name"].tolist() == ["Gini Index"]


# TC-85 – Variazione percentuale con valore iniziale nullo
def test_variazione_percentuale_con_valore_iniziale_zero_vale_zero(cartella_risultati):
    # Con pre = 0 la variazione percentuale non è definita: il codice scrive 0 e l'evento
    # entra nel CFS come "nessuna variazione" (limitazione A-02, accettata dal gruppo:
    # PA-01 della Test Specification).
    _, csv = esporta([risultato(**{"pre_Gini Index": 0.0, "post_Gini Index": 0.5})])
    assert csv.loc[0, "symptom_difference"] == pytest.approx(0.5)
    assert csv.loc[0, "symptom_percent_change"] == 0


# TC-109 – Variazione percentuale con valori iniziale e finale nulli
def test_variazione_percentuale_con_valori_iniziale_e_finale_zero_vale_zero(cartella_risultati):
    # pre = post = 0. Differenze nulle; variazione percentuale 0 (limitazione A-02,
    # accettata dal gruppo: PA-01 della Test Specification).
    _, csv = esporta([risultato(**{"pre_Gini Index": 0.0, "post_Gini Index": 0.0})])
    riga = csv.loc[0]
    assert riga["symptom_difference"] == 0
    assert riga["symptom_abs_difference"] == 0
    assert riga["symptom_percent_change"] == 0


# --- 3. Casi limite -------------------------------------------------------------------

# TC-86 – Lista dei risultati vuota
def test_nessun_risultato_non_crea_file(cartella_risultati, capsys):
    assert export_streamlined_results([], "adult.csv") is None
    assert "No results to export" in capsys.readouterr().out
    assert list(cartella_risultati.iterdir()) == []


# TC-87 – Lista con soli sintomi `None`
def test_solo_sintomi_none_non_crea_file(cartella_risultati):
    assert export_streamlined_results([risultato(**{"pre_Kurtosis": None, "post_Kurtosis": None})], "adult.csv") is None
    assert list(cartella_risultati.iterdir()) == []


# TC-88 – Cartella dei risultati mancante
def test_cartella_results_mancante_solleva_os_error(tmp_path, monkeypatch):
    monkeypatch.setattr(result_handlers, "__file__", str(tmp_path / "src" / "utils" / "result_handlers.py"))
    with pytest.raises(OSError):
        export_streamlined_results([risultato(**{"pre_Gini Index": 0.1, "post_Gini Index": 0.2})], "adult.csv")
