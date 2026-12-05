"""Test di src/statistical_analysis/run_analysis_rq1.py.

Lo script lavora sulla costante RESULTS_DIR: nei test la si reindirizza in
tmp_path, così la cartella results/ del repository non viene mai toccata.
"""
import shutil

import numpy as np
import pandas as pd
import pytest

import statistical_analysis.run_analysis_rq1 as rq1


@pytest.fixture
def cartella(tmp_path, monkeypatch):
    monkeypatch.setattr(rq1, "RESULTS_DIR", tmp_path)
    return tmp_path


def riga(column="age", dataset="adult.csv", mutation_type="scale_values",
         symptom_name="Gini Index", pre=1.0, post=1.1, percent=None):
    """Una riga del CSV dei risultati (stesso schema di export_streamlined_results)."""
    return {
        "column": column, "dataset": dataset, "column_type": "numeric",
        "mutation_type": mutation_type, "is_sensitive": False,
        "sensitive_attr_analyzed": "sex", "symptom_name": symptom_name,
        "pre_symptom_value": pre, "post_symptom_value": post,
        "symptom_difference": post - pre, "symptom_abs_difference": abs(post - pre),
        "symptom_percent_change": (post - pre) / pre * 100 if percent is None else percent,
    }


def scrivi(cartella, nome, righe):
    pd.DataFrame(righe).to_csv(cartella / nome, index=False)


def esegui(cartella):
    """Esegue main() e rilegge i due file di analisi prodotti."""
    rq1.main()
    return (pd.read_csv(cartella / "fade_analysis.csv"),
            pd.read_csv(cartella / "symptom_sensitivity_results.csv"))


# --- 1. aggregate_results ---------------------------------------------------------------

# TC-91 – Aggregazione senza file
def test_nessun_file_restituisce_none(cartella):
    assert rq1.aggregate_results() is None


# TC-93 – Aggregare più file
def test_unisce_i_file_e_scrive_results_csv(cartella):
    scrivi(cartella, "results_adult.csv", [riga(), riga(column="sex")])
    scrivi(cartella, "results_bank.csv", [riga(dataset="bank.csv")])
    unito = rq1.aggregate_results()
    assert len(unito) == 3
    assert len(pd.read_csv(cartella / "results.csv")) == 3


# TC-94 – Non riaggregare `results.csv`
def test_results_csv_non_viene_riaggregato(cartella):
    # "results.csv" non corrisponde a "results_*.csv": rieseguire non lo raddoppia.
    scrivi(cartella, "results_adult.csv", [riga()])
    rq1.aggregate_results()
    assert len(rq1.aggregate_results()) == 1


# TC-95 – Contare una sola volta ogni evento
@pytest.mark.bug_noto
@pytest.mark.xfail(strict=True, raises=AssertionError,
                   reason="A-08: il file per dataset e quello con timestamp sono aggregati entrambi")
def test_ogni_evento_contato_una_sola_volta(cartella):
    # Il file per-dataset committato e quello con timestamp di un nuovo run
    # corrispondono entrambi a results_*.csv: oggi adult viene contato due volte.
    scrivi(cartella, "results_adult.csv", [riga()])
    scrivi(cartella, "results_adult_20261129_120000.csv", [riga()])
    assert len(rq1.aggregate_results()) == 1


# --- 2. main: caricamento dei dati -------------------------------------------------------

# TC-92 – Analisi senza dati
def test_senza_dati_termina_con_messaggio(cartella, capsys):
    assert rq1.main() is None
    assert "No data found" in capsys.readouterr().out
    assert list(cartella.iterdir()) == []


# TC-96 – Usare `results.csv` esistente
def test_senza_file_results_usa_results_csv_esistente(cartella):
    scrivi(cartella, "results.csv", [riga(column=f"c{i}", post=1.0 + i / 10) for i in range(1, 6)])
    fragilita, _ = esegui(cartella)
    assert len(fragilita) == 5


# TC-97 – Nessuna riga valida
@pytest.mark.bug_noto
@pytest.mark.xfail(strict=True, raises=KeyError, reason="senza righe valide main() va in crash")
def test_csv_senza_righe_valide_non_va_in_crash(cartella):
    scrivi(cartella, "results_adult.csv", [riga(percent=np.inf)])   # unica riga, scartata
    rq1.main()


# --- 3. main: Composite Fragility Score -----------------------------------------------------

# TC-98 – Soglia dei fragili
def test_cfs_e_soglia_del_20_percento(cartella):
    # 5 esperimenti con variazione percentuale 10, 20, 30, 40, 50:
    # il quantile 0.8 è 42, quindi solo l'esperimento da 50 è ad alto rischio.
    scrivi(cartella, "results_adult.csv",
           [riga(column=f"c{i}", percent=10.0 * i) for i in range(1, 6)])
    fragilita, _ = esegui(cartella)
    assert list(fragilita.columns) == ["Dataset", "Feature", "Mutation", "CFS_Score", "Is_High_Risk"]
    assert fragilita.set_index("Feature")["CFS_Score"].to_dict() == pytest.approx(
        {"c1": 10.0, "c2": 20.0, "c3": 30.0, "c4": 40.0, "c5": 50.0})
    assert fragilita.loc[fragilita["Is_High_Risk"], "Feature"].tolist() == ["c5"]


# TC-99 – Valore assoluto ed esclusione degli infiniti
def test_cfs_usa_il_valore_assoluto_e_scarta_gli_infiniti(cartella):
    scrivi(cartella, "results_adult.csv", [
        riga(column="c1", percent=-30.0), riga(column="c1", percent=10.0),
        riga(column="c1", percent=np.inf),                     # scartata
    ] + [riga(column=f"c{i}", percent=1.0) for i in range(2, 6)])
    fragilita, _ = esegui(cartella)
    assert fragilita.set_index("Feature").loc["c1", "CFS_Score"] == pytest.approx(20.0)


# --- 4. main: analisi di sensibilità dei sintomi ----------------------------------------------

# TC-100 – Sensibilità dei sintomi
def test_sensibilita_dei_sintomi(cartella):
    righe = []
    for i in range(1, 7):
        righe.append(riga(column=f"c{i}", symptom_name="Gini Index", pre=1.0, post=1.0 + i / 10))
        righe.append(riga(column=f"c{i}", symptom_name="Kurtosis", pre=2.0, post=2.0))
    scrivi(cartella, "results_adult.csv", righe)
    _, sensibilita = esegui(cartella)
    per_sintomo = sensibilita.set_index("Symptom")
    assert list(sensibilita.columns) == [
        "Symptom", "Wilcoxon_p", "Effect_Size_r", "Trend", "Non_Zero_Count", "p_adj", "Significant"]
    # sempre in aumento: effetto massimo (rank-biserial = 1)
    assert per_sintomo.loc["Gini Index", "Trend"] == "Increase"
    assert per_sintomo.loc["Gini Index", "Effect_Size_r"] == pytest.approx(1.0)
    assert per_sintomo.loc["Gini Index", "Non_Zero_Count"] == 6
    # mai cambiato: nessun test statistico, p = 1
    assert per_sintomo.loc["Kurtosis", "Trend"] == "Stable"
    assert per_sintomo.loc["Kurtosis", "Wilcoxon_p"] == 1.0


# --- 5. Regressione sui risultati pubblicati in results/ --------------------------------------

# TC-108 – Riprodurre i risultati pubblicati
@pytest.mark.golden
def test_riproduce_i_risultati_committati(cartella, pytestconfig):
    """Rieseguendo l'analisi sui results_*.csv committati si ottengono gli stessi
    file di output degli autori. L'ordine delle righe non è riproducibile
    (ordine dei file nel file system, ordinamento non stabile): si confronta
    dopo aver ordinato le righe."""
    originali = pytestconfig.rootpath / "results"
    for file in originali.glob("results_*.csv"):
        shutil.copy(file, cartella)
    rq1.main()

    for nome, chiave in [("results.csv", None),
                         ("fade_analysis.csv", ["Dataset", "Feature", "Mutation"]),
                         ("symptom_sensitivity_results.csv", ["Symptom"])]:
        nuovo = pd.read_csv(cartella / nome)
        atteso = pd.read_csv(originali / nome)
        chiave = chiave or list(atteso.columns)
        pd.testing.assert_frame_equal(
            nuovo.sort_values(chiave).reset_index(drop=True),
            atteso.sort_values(chiave).reset_index(drop=True))
