"""TD-10 Analisi e salvataggio dei risultati: test frame della sezione 4.10, schede della
sezione 5.10 (Test Case Specification v0.3).

Il caso base è quello dell'analisi RQ1 (sottosezione 2.2), in caso_base_rq1.py.
Il sintomo osservato è Gini Index: quando una scheda ne cambia le variazioni, gli altri 12
e le coppie che la scheda non nomina hanno i valori del caso base.
"""
from pathlib import Path

from caso_base_rq1 import COPPIE, SINTOMI, analisi, righe_risultati  # noqa: F401
from verifiche_rq1 import (TABELLA_BASE, sensibilita, verifica_ogni_sintomo, verifica_sintomo,
                           verifica_tabella_base, verifica_termina_analisi)

GINI = "Gini Index"


def con_gini(variazioni):
    """results_a.csv con le 10 variazioni percentuali di Gini Index date dalla scheda."""
    assert len(variazioni) == 10
    return {"results_a.csv": righe_risultati(variazioni={GINI: variazioni})}


def verifica_altri_sintomi(run):
    verifica_ogni_sintomo(run, p=0.00195, r=1, tendenza="Increase", differenze=10, tranne=[GINI])


# TC-10.1 – DP-1.CM-2.PC-1.SO-1 → [OK] tendenza "Stable"
def test_tc_10_1_sintomo_che_non_cambia(analisi):
    run = analisi(con_gini([0] * 10))
    verifica_termina_analisi(run)
    verifica_sintomo(sensibilita(run).loc[GINI], p=1, r=0, tendenza="Stable", differenze=0, significativo=False)
    verifica_altri_sintomi(run)
    cfs = [1.3846, 3.2308, 5.0769, 6.9231, 8.7692]
    verifica_tabella_base(run, tabella={coppia: (valore, fragile) for (coppia, (_, fragile)), valore
                                        in zip(TABELLA_BASE.items(), cfs)})


# TC-10.2 – DP-3.CM-2.PC-1.SO-1 → [OK] tendenza "Decrease"
def test_tc_10_2_sintomo_che_scende_sempre(analisi):
    run = analisi(con_gini([-1, -2, -3, -4, -5, -6, -7, -8, -9, -10]))
    verifica_termina_analisi(run)
    verifica_sintomo(sensibilita(run).loc[GINI], p=0.00195, r=-1, tendenza="Decrease", differenze=10)
    verifica_altri_sintomi(run)
    verifica_tabella_base(run)


# TC-10.3 – DP-4.CM-2.PC-1.SO-1 → [OK] tendenza "Increase"
def test_tc_10_3_sintomo_che_sale_quasi_sempre(analisi):
    run = analisi(con_gini([-1, -2, -3, 4, 5, 6, 7, 8, 9, 10]))
    verifica_termina_analisi(run)
    verifica_sintomo(sensibilita(run).loc[GINI], p=0.0273, r=0.7818, tendenza="Increase", differenze=10)
    verifica_altri_sintomi(run)
    verifica_tabella_base(run)


# TC-10.4 – DP-5.CM-2.PC-1.SO-1 → [OK] tendenza "Mixed"
def test_tc_10_4_sintomo_che_sale_e_scende_in_parti_uguali(analisi):
    run = analisi(con_gini([-1, -2, -3, -4, -5, 6, 7, 8, 9, 10]))
    verifica_termina_analisi(run)
    verifica_sintomo(sensibilita(run).loc[GINI], p=0.232, r=0.4545, tendenza="Mixed", differenze=10,
                     significativo=False)
    verifica_altri_sintomi(run)
    verifica_tabella_base(run)


# TC-10.5 – SO-2 [error] → [ERR] file di output non scrivibili
def test_tc_10_5_file_di_output_in_sola_lettura(analisi):
    output = ["results.csv", "fade_analysis.csv", "symptom_sensitivity_results.csv"]
    run = analisi({"fade_analysis.csv": "vecchio\n", "symptom_sensitivity_results.csv": "vecchio\n"},
                  sola_lettura=output)
    assert run.codice == 1
    assert isinstance(run.eccezione, PermissionError)
    assert Path(run.eccezione.filename).name == "results.csv"
    for nome in output:
        assert (run.risultati / nome).read_bytes() == run.iniziali[nome], nome


# TC-10.6 – DP-6 [single] → [OK] tendenza "Mixed"
def test_tc_10_6_rapporto_esattamente_uno_e_mezzo(analisi):
    run = analisi(con_gini([-1, -2, -3, -4, 5, 6, 7, 8, 9, 10]))
    verifica_termina_analisi(run)
    verifica_sintomo(sensibilita(run).loc[GINI], p=0.084, r=0.6364, tendenza="Mixed", differenze=10,
                     significativo=False)
    verifica_altri_sintomi(run)
    verifica_tabella_base(run)


# TC-10.7 – CM-1 [single] → [OK] nessuna coppia fragile
def test_tc_10_7_una_sola_coppia(analisi):
    run = analisi({"results_a.csv": righe_risultati(coppie=COPPIE[:1], attributi=[f"attr{i}" for i in range(10)])})
    verifica_termina_analisi(run)
    assert len(run.leggi("fade_analysis.csv")) == 1
    verifica_tabella_base(run, tabella={("eta", "increment_decrement_feature"): (5.5, False)})
    verifica_ogni_sintomo(run, p=0.00195, r=1, tendenza="Increase", differenze=10)


# TC-10.8 – PC-2 [single] → [OK] nessuna coppia fragile
def test_tc_10_8_coppie_con_lo_stesso_punteggio(analisi):
    run = analisi({"results_a.csv": righe_risultati(variazioni={sintomo: [1, 2] * 5 for sintomo in SINTOMI})})
    verifica_termina_analisi(run)
    verifica_tabella_base(run, tabella={coppia: (1.5, False) for coppia in TABELLA_BASE})
    verifica_ogni_sintomo(run, p=0.00195, r=1, tendenza="Increase", differenze=10)
