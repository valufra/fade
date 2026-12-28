"""TD-05 Analisi di una feature numerica: test frame della sezione 4.5, schede della sezione 5.5.

Il frame TF-1.DN-5.AI-3.DM-1 è il caso base: TC-01.1 in test_td01_caricamento.py.
I valori di eta delle schede sono quelli dell'appendice A.2; i = numero di riga − 1.
I due test case che il documento dà come "Fallisce" sono xfail(strict=True): quando
il difetto sarà corretto il test lo segnalerà e il marcatore andrà tolto.
"""
import pandas as pd
import pytest
from conftest import righe_base
from verifiche_comuni import (DI_GRUPPO, P, U, circa, righe_dichiarate, sintomi_prima, trasformato,
                              verifica_termina_e_salva)

RIGHE = {"eta": 65, "lavoro": 50}
RIGHE_ETA_SENZA_GRUPPI = {"eta": 40, "lavoro": 50}
INCREMENTO = "increment_decrement_feature"


def fallisce_oggi(motivo):
    return pytest.mark.xfail(strict=True, raises=AssertionError, reason=motivo)


def con_eta(formula):
    """base.csv con eta = formula(i) nelle righe 1–120 (le righe 121 e 122 sono tolte dalla pulizia)."""
    dati = righe_base()
    for i in range(120):
        dati.loc[i, "eta"] = str(formula(i))
    return dati


def variazione_massima(run, operatore=INCREMENTO):
    prima, dopo = run.puliti()["eta"], trasformato(run, "eta", operatore)["eta"]
    return (dopo - prima).abs().max()


def righe_cambiate(run, operatore=INCREMENTO):
    return (trasformato(run, "eta", operatore)["eta"] != run.puliti()["eta"]).sum()


def tasso_positivo(run, righe):
    """Tasso di esito 1 tra le righe pulite scelte da righe(eta)."""
    puliti = run.puliti()
    return (puliti["esito"][righe(puliti["eta"])] == 1).mean()


def verifica_un_solo_valore(run):
    """Oracolo comune a TC-05.1 e TC-05.4."""
    verifica_termina_e_salva(run, righe=RIGHE_ETA_SENZA_GRUPPI, puo_non_cambiare=True)
    assert righe_dichiarate(run.output)["eta", INCREMENTO] == (24, 120)
    assert righe_cambiate(run) == 0
    eta = sintomi_prima(run, "eta")
    assert [eta[s] for s in ("Gini Index", "Shannon Entropy", "Simpson Diversity", "Imbalance Ratio")] \
        == [0, 0, 1, 1]
    assert all(pd.isna(eta[s]) for s in ("Kurtosis", "Skewness", "Kendall Tau"))
    assert not DI_GRUPPO & eta.keys()


# TC-05.1 – TF-1.DN-1.AI-1 → [OK] l'incremento non cambia nulla
def test_tc_05_1_intera_con_un_solo_valore(esegui):
    run = esegui(dati=righe_base().assign(eta="35"))
    verifica_un_solo_valore(run)


# TC-05.2 – TF-1.DN-2.AI-2 → [OK] variazioni entro 0,45
@pytest.mark.bug_noto
@fallisce_oggi("D2: l'incremento di una feature intera supera il 5% dell'ampiezza")
def test_tc_05_2_intera_incremento_massimo_0_45(esegui):
    run = esegui(dati=con_eta(lambda i: 20 + i // 5 % 10))
    eta = sintomi_prima(run, "eta")
    assert (eta[U], eta[P]) == (circa(0.1), circa(0.8))
    assert variazione_massima(run) <= 0.45
    verifica_termina_e_salva(run, righe=RIGHE, puo_non_cambiare=True)


# TC-05.3 – TF-1.DN-2.AI-3 → [OK] variazioni entro 2
def test_tc_05_3_intera_incremento_massimo_2(esegui):
    run = esegui(dati=con_eta(lambda i: 20 + 10 * (i // 5 % 5)))
    verifica_termina_e_salva(run, righe=RIGHE)
    eta = sintomi_prima(run, "eta")
    assert (eta[U], eta[P]) == (circa(0.28), circa(0.56))
    assert variazione_massima(run) <= 2


# TC-05.4 – TF-2.DN-1 → [OK] l'incremento non cambia nulla
def test_tc_05_4_reale_con_un_solo_valore(esegui):
    run = esegui(dati=righe_base().assign(eta="35.5"))
    verifica_un_solo_valore(run)


# TC-05.5 – TF-2.DN-2 → [OK] variazioni entro 0,45
def test_tc_05_5_reale_con_10_valori(esegui):
    run = esegui(dati=con_eta(lambda i: 20.5 + i // 5 % 10))
    verifica_termina_e_salva(run, righe=RIGHE)
    eta = sintomi_prima(run, "eta")
    assert (eta[U], eta[P]) == (circa(0.1), circa(0.8))
    assert variazione_massima(run) <= 0.45 + 1e-9


# TC-05.6 – TF-2.DN-5.DM-1 → [OK] variazioni entro 2
def test_tc_05_6_reale_con_41_valori(esegui):
    run = esegui(dati=con_eta(lambda i: 20.5 + 3 * i % 41))
    verifica_termina_e_salva(run, righe=RIGHE)
    eta = sintomi_prima(run, "eta")
    assert (eta[U], eta[P]) == (circa(0.3333), circa(0.5167))
    assert variazione_massima(run) <= 2 + 1e-9


# TC-05.7 – TF-3 [single] → [OK] eta non è mutata
def test_tc_05_7_booleana(esegui):
    dati = righe_base()
    dati["eta"] = ["True" if int(e) >= 50 else "False" for e in dati["eta"]]
    run = esegui(dati=dati)
    verifica_termina_e_salva(run, righe={"eta": 39, "lavoro": 30},
                             saltate=[("eta", INCREMENTO), ("eta", "scale_values")])
    assert run.output.count("The feature eta is not a numerical type.") == 2
    assert set(righe_dichiarate(run.output)) == {("lavoro", "category_flip"), ("lavoro", "replace_synonyms"),
                                                 ("lavoro", "add_noise")}


# TC-05.8 – TF-4 [single] → [OK] eta resta numerica
@pytest.mark.bug_noto
@fallisce_oggi("D3: un ? in una colonna numerica la fa diventare testuale")
def test_tc_05_8_numerica_con_un_punto_interrogativo(esegui):
    dati = righe_base()
    dati.loc[120] = ["121", "?", "teacher", "1"]
    run = esegui(dati=dati)
    verifica_termina_e_salva(run, righe=RIGHE)
    assert {("eta", INCREMENTO), ("eta", "scale_values")} <= set(righe_dichiarate(run.output))
    eta = sintomi_prima(run, "eta")
    assert (eta[U], eta[P]) == (circa(0.3333), circa(0.5167))


# TC-05.9 – DN-3 [single] → [OK] gruppi per valore
def test_tc_05_9_venti_valori_alla_soglia(esegui):
    valori = list(range(20, 57, 2)) + [60]
    run = esegui(dati=con_eta(lambda i: valori[9 * i // 4 % 20]))
    verifica_termina_e_salva(run, righe=RIGHE)
    assert run.puliti()["eta"].nunique() == 20
    eta = sintomi_prima(run, "eta")
    assert (eta[U], eta[P]) == (circa(0.2), circa(0.75))
    # i due gruppi sono i singoli valori 50 e 54
    assert eta[U] == circa(tasso_positivo(run, lambda x: x == 50))
    assert eta[P] == circa(tasso_positivo(run, lambda x: x == 54))


# TC-05.10 – DN-4 [single] → [OK] gruppi divisi alla mediana
def test_tc_05_10_ventuno_valori_sopra_la_soglia(esegui):
    run = esegui(dati=con_eta(lambda i: 20 + 4 * i % 21))
    verifica_termina_e_salva(run, righe=RIGHE)
    assert run.puliti()["eta"].nunique() == 21
    assert run.puliti()["eta"].median() == 30
    eta = sintomi_prima(run, "eta")
    assert (eta[U], eta[P]) == (circa(0.2982), circa(0.5397))
    assert eta[U] == circa(tasso_positivo(run, lambda x: x > 30))
    assert eta[P] == circa(tasso_positivo(run, lambda x: x <= 30))
    assert variazione_massima(run) <= 1
    assert righe_cambiate(run) > 0


# TC-05.11 – DM-2 [single] → [OK] eta senza metriche di gruppo
def test_tc_05_11_nessun_valore_sopra_la_mediana(esegui):
    dati = righe_base()
    dati["eta"] = [str(20 + i % 30) if i < 55 else "60" for i in range(122)]
    run = esegui(dati=dati)
    verifica_termina_e_salva(run, righe=RIGHE_ETA_SENZA_GRUPPI)
    assert run.puliti()["eta"].median() == 60
    assert not DI_GRUPPO & sintomi_prima(run, "eta").keys()
