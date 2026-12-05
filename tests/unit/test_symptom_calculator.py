"""Test di caratterizzazione di src/analysis/symptom_calculator.py.

Descrivono il comportamento ATTUALE del codice originale, comprese le stranezze
(segnalate nei commenti), così da accorgersi di ogni cambiamento durante la CR1.
"""
import math

import numpy as np
import pandas as pd
import pytest
from hypothesis import given, strategies as st

from analysis.symptom_calculator import (
    SymptomCalculator,
    calculate_gini_inequality,
    calculate_imbalance_ratio,
    calculate_shannon_entropy,
    calculate_simpson_index,
)

# I 13 nomi dei sintomi (la docstring del codice dice "12"): finiscono nei CSV
# dei risultati e sono usati da run_analysis_rq1.py, quindi non devono cambiare
# (vincolo delle CR).
NOMI_SINTOMI = {
    "Gini Index", "Shannon Entropy", "Simpson Diversity", "Imbalance Ratio",
    "Kurtosis", "Skewness", "Mutual Information", "Kendall Tau",
    "Data Statistical Parity", "Unprivileged Positive Probability",
    "Privileged Positive Probability", "Unprivileged Group Unbalance",
    "Privileged Group Unbalance",
}


# --- 1. Funzioni pure: valori calcolati a mano --------------------------------

def serie(valori):
    return pd.Series(list(valori))


class TestGini:
    # TC-25 – Metriche su una distribuzione uniforme
    def test_distribuzione_uniforme_vale_zero(self):
        assert calculate_gini_inequality(serie("aabbcc")) == pytest.approx(0.0)

    # TC-26, TC-26 – Metriche su una distribuzione sbilanciata
    def test_distribuzione_sbilanciata(self):
        # conteggi ordinati [1, 9]: 2*(1*1 + 2*9) / (2*10) - 3/2 = 0.4
        assert calculate_gini_inequality(serie("a" * 9 + "b")) == pytest.approx(0.4)

    # TC-24, TC-24 – Metriche su una sola categoria
    def test_una_sola_categoria_vale_zero(self):
        assert calculate_gini_inequality(serie("aaaa")) == pytest.approx(0.0)

    # TC-23, TC-23, TC-23, TC-23 – Metriche su una serie vuota
    def test_serie_vuota_vale_zero(self):
        assert calculate_gini_inequality(pd.Series([], dtype=object)) == 0.0


class TestShannon:
    # TC-25 – Metriche su una distribuzione uniforme
    def test_uniforme_su_quattro_categorie_vale_ln4(self):
        # logaritmo naturale (nat), non in base 2
        assert calculate_shannon_entropy(serie("abcd")) == pytest.approx(math.log(4))

    # TC-24, TC-24 – Metriche su una sola categoria
    def test_una_sola_categoria_vale_zero(self):
        assert calculate_shannon_entropy(serie("aaaa")) == 0.0

    # TC-23, TC-23, TC-23, TC-23 – Metriche su una serie vuota
    def test_serie_vuota_vale_zero(self):
        assert calculate_shannon_entropy(pd.Series([], dtype=object)) == 0.0


class TestSimpson:
    # TC-25 – Metriche su una distribuzione uniforme
    def test_uniforme_su_quattro_categorie(self):
        assert calculate_simpson_index(serie("abcd")) == pytest.approx(0.25)

    # TC-24, TC-24 – Metriche su una sola categoria
    def test_una_sola_categoria_vale_uno(self):
        assert calculate_simpson_index(serie("aaaa")) == pytest.approx(1.0)

    # TC-23, TC-23, TC-23, TC-23 – Metriche su una serie vuota
    def test_serie_vuota_vale_zero(self):
        # Fuori dall'intervallo [1/S, 1] indicato nella docstring: comportamento attuale.
        assert calculate_simpson_index(pd.Series([], dtype=object)) == 0.0


class TestImbalanceRatio:
    # TC-26, TC-26 – Metriche su una distribuzione sbilanciata
    def test_distribuzione_sbilanciata(self):
        assert calculate_imbalance_ratio(serie("a" * 9 + "b")) == pytest.approx(1 / 9)

    # TC-25 – Metriche su una distribuzione uniforme
    def test_distribuzione_uniforme_vale_uno(self):
        assert calculate_imbalance_ratio(serie("aabb")) == pytest.approx(1.0)

    # TC-24, TC-24 – Metriche su una sola categoria
    def test_una_sola_categoria_vale_uno(self):
        # frequenza minima = frequenza massima
        assert calculate_imbalance_ratio(serie("aaaa")) == pytest.approx(1.0)

    # TC-23, TC-23, TC-23, TC-23 – Metriche su una serie vuota
    def test_serie_vuota_vale_zero(self):
        assert calculate_imbalance_ratio(pd.Series([], dtype=object)) == 0.0


# --- 2. Proprietà verificate su input generati da hypothesis ------------------

# TC-27 – Rispettare gli intervalli documentati
@given(st.lists(st.sampled_from("abcde"), min_size=1, max_size=50))
def test_proprieta_delle_metriche_di_diversita(valori):
    s = serie(valori)
    n_cat = s.nunique()
    assert 0.0 <= calculate_gini_inequality(s) < 1.0
    assert 0.0 <= calculate_shannon_entropy(s) <= math.log(n_cat) + 1e-9
    assert 1 / n_cat - 1e-9 <= calculate_simpson_index(s) <= 1.0 + 1e-9
    assert 0.0 < calculate_imbalance_ratio(s) <= 1.0


# --- 3. Costruttore di SymptomCalculator ----------------------------------------

# TC-47 – Rifiutare un input che non è un DataFrame
def test_costruttore_rifiuta_input_non_dataframe():
    with pytest.raises(TypeError):
        SymptomCalculator([[1, 0]], "income")


# TC-48 – Rifiutare un target inesistente
def test_costruttore_rifiuta_target_inesistente(df_piccolo):
    with pytest.raises(ValueError):
        SymptomCalculator(df_piccolo, "non_esiste")


# TC-49 – Lavorare su una copia dei dati
def test_costruttore_lavora_su_una_copia(df_piccolo):
    calc = SymptomCalculator(df_piccolo, "income")
    df_piccolo.loc[0, "age"] = 999
    assert calc.df.loc[0, "age"] == 25


# --- 4. infer_group_conditions --------------------------------------------------

# TC-28 – Gruppi di una feature binaria
def test_gruppi_feature_categorica_binaria(df_piccolo):
    # F ha tasso positivo 0, M ha tasso 1
    calc = SymptomCalculator(df_piccolo, "income")
    assert calc.infer_group_conditions("sex") == ("`sex` == 'F'", "`sex` == 'M'")


# TC-29 – Pari merito sul tasso minimo
def test_gruppi_a_parita_di_tasso_vince_il_primo_in_ordine(df_piccolo):
    # b e c hanno entrambi tasso 1/3: idxmin sceglie "b"
    calc = SymptomCalculator(df_piccolo, "income")
    assert calc.infer_group_conditions("job") == ("`job` == 'b'", "`job` == 'a'")


# TC-30 – Feature numerica con pochi valori trattata come categorica
def test_numerica_con_pochi_valori_trattata_come_categorica(df_piccolo):
    # age ha 10 valori distinti (<= 20): ogni età diventa una categoria
    calc = SymptomCalculator(df_piccolo, "income")
    assert calc.infer_group_conditions("age") == ("`age` == 29", "`age` == 25")


# TC-31 – Split alla mediana, metà bassa svantaggiata
def test_numerica_con_molti_valori_divisa_sulla_mediana():
    df = pd.DataFrame({"x": range(30), "y": [0] * 15 + [1] * 15})
    calc = SymptomCalculator(df, "y")
    assert calc.infer_group_conditions("x") == ("`x` <= 14.5", "`x` > 14.5")


# TC-32 – Split alla mediana, metà alta svantaggiata
def test_split_alla_mediana_con_meta_alta_svantaggiata():
    # la metà sopra la mediana ha tasso positivo 0, quella sotto ha tasso 1
    df = pd.DataFrame({"x": range(30), "y": [1] * 15 + [0] * 15})
    assert SymptomCalculator(df, "y").infer_group_conditions("x") == ("`x` > 14.5", "`x` <= 14.5")


# TC-33 – Split alla mediana con una metà vuota
def test_split_alla_mediana_con_una_meta_vuota_restituisce_none():
    # 21 valori distinti, mediana 20 = valore massimo, quindi nessuna riga > mediana
    v = list(range(20)) + [20] * 23
    df = pd.DataFrame({"v": v, "y": [k % 2 for k in range(len(v))]})
    assert SymptomCalculator(df, "y").infer_group_conditions("v") == (None, None)


# TC-36 – Valore limite: 20 valori distinti
def test_valore_limite_20_valori_distinti_trattata_come_categorica():
    # con 20 valori distinti non si divide alla mediana; a pari merito vince il primo valore
    df = pd.DataFrame({"v": range(20), "y": [1 if v >= 10 else 0 for v in range(20)]})
    assert SymptomCalculator(df, "y").infer_group_conditions("v") == ("`v` == 0", "`v` == 10")


# TC-37 – Valore limite: 21 valori distinti
def test_valore_limite_21_valori_distinti_divisa_sulla_mediana():
    # con 21 valori distinti si divide alla mediana (10.0)
    df = pd.DataFrame({"v": range(21), "y": [1 if v >= 11 else 0 for v in range(21)]})
    assert SymptomCalculator(df, "y").infer_group_conditions("v") == ("`v` <= 10.0", "`v` > 10.0")


# TC-34 – Nessuna disparità tra categorie
def test_nessuna_disparita_restituisce_none():
    df = pd.DataFrame({"g": list("aabb"), "y": [1, 1, 1, 1]})
    assert SymptomCalculator(df, "y").infer_group_conditions("g") == (None, None)


# TC-35 – Feature inesistente
def test_feature_inesistente_solleva_errore(df_piccolo):
    with pytest.raises(ValueError):
        SymptomCalculator(df_piccolo, "income").infer_group_conditions("boh")


# --- 5. calculate_symptoms_for_feature ------------------------------------------

# TC-38 – Restituire esattamente i 13 sintomi
def test_restituisce_esattamente_i_13_sintomi(df_piccolo):
    sintomi = SymptomCalculator(df_piccolo, "income").calculate_symptoms_for_feature("sex")
    assert set(sintomi) == NOMI_SINTOMI


# TC-39 – Sintomi di una feature binaria
def test_sintomi_feature_categorica_binaria(df_piccolo):
    s = SymptomCalculator(df_piccolo, "income").calculate_symptoms_for_feature("sex")
    assert s["Gini Index"] == pytest.approx(0.0)
    assert s["Shannon Entropy"] == pytest.approx(math.log(2))
    assert s["Simpson Diversity"] == pytest.approx(0.5)
    assert s["Imbalance Ratio"] == pytest.approx(1.0)
    assert s["Kurtosis"] is None and s["Skewness"] is None and s["Kendall Tau"] is None
    assert s["Mutual Information"] == pytest.approx(math.log(2))  # dipendenza perfetta
    assert s["Data Statistical Parity"] == pytest.approx(1.0)
    assert s["Unprivileged Positive Probability"] == pytest.approx(0.0)
    assert s["Privileged Positive Probability"] == pytest.approx(1.0)
    assert s["Unprivileged Group Unbalance"] == pytest.approx(0.0)
    assert s["Privileged Group Unbalance"] == pytest.approx(2.0)


# TC-40 – Sintomi di una feature con 3 categorie
def test_sintomi_feature_categorica_multiclasse(df_piccolo):
    # conteggi a=4, b=3, c=3; tassi positivi a=0.75, b=c=1/3; tasso globale 0.5
    s = SymptomCalculator(df_piccolo, "income").calculate_symptoms_for_feature("job")
    assert s["Gini Index"] == pytest.approx(1 / 15)
    assert s["Shannon Entropy"] == pytest.approx(-(0.4 * math.log(0.4) + 0.6 * math.log(0.3)))
    assert s["Simpson Diversity"] == pytest.approx(0.34)
    assert s["Imbalance Ratio"] == pytest.approx(0.75)
    assert s["Data Statistical Parity"] == pytest.approx(0.75 - 1 / 3)
    assert s["Unprivileged Group Unbalance"] == pytest.approx((1 / 3) / 0.5)
    assert s["Privileged Group Unbalance"] == pytest.approx(0.75 / 0.5)


# TC-41 – Sintomi di una feature numerica
def test_sintomi_feature_numerica(df_piccolo):
    from scipy.stats import kendalltau, kurtosis, skew
    s = SymptomCalculator(df_piccolo, "income").calculate_symptoms_for_feature("age")
    # Gini sulle frequenze: tutte le età compaiono una volta sola, quindi 0
    assert s["Gini Index"] == pytest.approx(0.0)
    assert s["Kurtosis"] == pytest.approx(kurtosis(df_piccolo["age"], fisher=False, bias=False))
    assert s["Skewness"] == pytest.approx(skew(df_piccolo["age"], bias=False))
    assert s["Kendall Tau"] == pytest.approx(
        kendalltau(df_piccolo["age"], df_piccolo["income"]).correlation)


SINTOMI_DI_GRUPPO = [
    "Data Statistical Parity", "Unprivileged Positive Probability",
    "Privileged Positive Probability", "Unprivileged Group Unbalance",
    "Privileged Group Unbalance",
]


# TC-42 – Sintomi senza gruppi inferibili
def test_sintomi_senza_gruppi_inferibili():
    # tutte le categorie hanno lo stesso tasso, quindi nessun gruppo
    df = pd.DataFrame({"g": list("aabb"), "y": [1, 1, 1, 1]})
    s = SymptomCalculator(df, "y").calculate_symptoms_for_feature("g")
    assert all(s[nome] is None for nome in SINTOMI_DI_GRUPPO)
    assert s["Kurtosis"] is None and s["Skewness"] is None and s["Kendall Tau"] is None


# TC-43 – Mutual Information con target numerico
def test_mutual_information_con_target_numerico():
    # target con più di 20 valori distinti, quindi stimatore di regressione
    df = pd.DataFrame({"x": np.arange(30) * 1.0, "y": range(30)})
    s = SymptomCalculator(df, "y").calculate_symptoms_for_feature("x")
    assert set(s) == NOMI_SINTOMI
    assert math.isfinite(s["Mutual Information"])
    assert s["Mutual Information"] >= 0.0


# TC-44 – Sbilanciamento con tasso positivo globale nullo
def test_sbilanciamento_con_tasso_positivo_globale_nullo_vale_zero():
    # il rapporto 0/0 non è definito; il sistema restituisce 0
    # (limitazione A-07, accettata dal gruppo: PA-01 della Test Specification).
    df = pd.DataFrame({"x": range(30), "y": [0] * 30})
    s = SymptomCalculator(df, "y").calculate_symptoms_for_feature("x")
    assert s["Data Statistical Parity"] == pytest.approx(0.0)
    assert s["Unprivileged Positive Probability"] == pytest.approx(0.0)
    assert s["Privileged Positive Probability"] == pytest.approx(0.0)
    assert s["Unprivileged Group Unbalance"] == 0.0
    assert s["Privileged Group Unbalance"] == 0.0


# TC-46 – Mutual Information ripetibile
def test_mutual_information_ripetibile_con_seed():
    # Per le feature continue sklearn usa numeri casuali: con lo stesso seed
    # (fissato dalla fixture e qui di nuovo) il risultato deve essere identico.
    df = pd.DataFrame({"x": np.linspace(0, 1, 40), "y": [0] * 20 + [1] * 20})
    np.random.seed(0)
    primo = SymptomCalculator(df, "y").calculate_symptoms_for_feature("x")["Mutual Information"]
    np.random.seed(0)
    secondo = SymptomCalculator(df, "y").calculate_symptoms_for_feature("x")["Mutual Information"]
    assert primo == secondo
    assert primo >= 0.0


# TC-45 – Rispettare l'etichetta positiva
@pytest.mark.bug_noto
@pytest.mark.xfail(strict=True, reason="positive_label è ignorato: si usa la media del target")
def test_positive_label_viene_rispettato():
    df = pd.DataFrame({"g": list("aabb"), "y": [2, 2, 1, 2]})
    s = SymptomCalculator(df, "y", positive_label=2).calculate_symptoms_for_feature("g")
    # Comportamento corretto atteso: P(y=2 | g=b) = 0.5. Oggi il codice restituisce 1.5.
    assert s["Unprivileged Positive Probability"] == pytest.approx(0.5)
