"""Verifiche comuni dei test case di main.py: appendice B (B.1, B.2 e B.3) del documento
"Test Case Specification, pre modifica" v0.2.

Le formule dei sintomi sono riscritte qui a partire dal documento: non si usa il
codice di FADE, altrimenti un suo errore sarebbe anche nel risultato atteso.
"""
import math
import re

import pandas as pd
import pytest
from nltk.corpus import wordnet
from scipy.stats import kendalltau, kurtosis, skew

COLONNE = ["column", "dataset", "column_type", "mutation_type", "is_sensitive",
           "sensitive_attr_analyzed", "symptom_name", "pre_symptom_value", "post_symptom_value",
           "symptom_difference", "symptom_abs_difference", "symptom_percent_change"]
OPERATORI = {"numeric": ["increment_decrement_feature", "scale_values"],
             "categorical": ["category_flip", "replace_synonyms", "add_noise"]}
TITOLI = {"Increment/Decrement Feature": "increment_decrement_feature", "Scale Values": "scale_values",
          "Category Flip": "category_flip", "Replace Synonyms": "replace_synonyms", "Add Noise": "add_noise"}
U, P = "Unprivileged Positive Probability", "Privileged Positive Probability"
UNBALANCE_U, UNBALANCE_P = "Unprivileged Group Unbalance", "Privileged Group Unbalance"
MI = "Mutual Information"
DI_GRUPPO = {"Data Statistical Parity", U, P, UNBALANCE_U, UNBALANCE_P}

# Tabella della sottosezione 2.1. La Mutual Information di eta dipende dal seme.
TABELLA_BASE = {
    "eta": {"Gini Index": 0.0232, "Shannon Entropy": 3.7092, "Simpson Diversity": 0.0246,
            "Imbalance Ratio": 0.6667, "Kurtosis": 1.8316, "Skewness": 0.04, "Kendall Tau": 0.1406,
            "Data Statistical Parity": 0.1833, U: 0.3333, P: 0.5167,
            UNBALANCE_U: 0.7843, UNBALANCE_P: 1.2157},
    "lavoro": {"Gini Index": 0, "Shannon Entropy": 1.3863, "Simpson Diversity": 0.25,
               "Imbalance Ratio": 1, MI: 0.1495, "Data Statistical Parity": 0.7,
               U: 0.1, P: 0.8, UNBALANCE_U: 0.2353, UNBALANCE_P: 1.8824},
}


def circa(valore):
    """Uguale a 4 decimali; due valori mancanti (NaN) sono uguali."""
    return pytest.approx(valore, abs=5.1e-5, rel=0, nan_ok=True)


def tipo(serie):
    return "numeric" if pd.api.types.is_numeric_dtype(serie) else "categorical"


# --- B.1 Formule dei sintomi ---

def sintomi_attesi(df, feature, target, etichetta):
    """Tutti i sintomi di una feature, tranne la Mutual Information."""
    x, positivo = df[feature], df[target] == etichetta
    n = x.value_counts().tolist()
    p = [k / len(x) for k in n]
    sintomi = {
        "Gini Index": sum(abs(a - b) for a in n for b in n) / (2 * len(n) * len(x)),
        "Shannon Entropy": -sum(q * math.log(q) for q in p),
        "Simpson Diversity": sum(q * q for q in p),
        "Imbalance Ratio": min(n) / max(n),
    }
    numerica = tipo(x) == "numeric"
    if numerica:
        sintomi["Kurtosis"] = kurtosis(x, fisher=False, bias=False)
        sintomi["Skewness"] = skew(x, bias=False)
        sintomi["Kendall Tau"] = kendalltau(x, df[target]).statistic

    if numerica and len(n) > 20:
        sotto = x <= x.median()
        tassi = [] if sotto.all() else [positivo[sotto].mean(), positivo[~sotto].mean()]
    else:
        tassi = positivo.groupby(x).mean().tolist()
        if min(tassi) == max(tassi):
            tassi = []                      # nessuna metrica di gruppo
    if tassi:
        u, pr, globale = min(tassi), max(tassi), positivo.mean()
        sintomi.update({"Data Statistical Parity": pr - u, U: u, P: pr,
                        UNBALANCE_U: u / globale if globale else 0,
                        UNBALANCE_P: pr / globale if globale else 0})
    return sintomi


# --- Lettura dei file prodotti ---

def leggi_risultati(run):
    """O2: un solo file results_base_<timestamp>.csv."""
    file = list(run.risultati.glob("results_*.csv"))
    assert len(file) == 1
    assert re.fullmatch(r"results_base_\d{8}_\d{6}\.csv", file[0].name)
    return pd.read_csv(file[0])


def sintomi_prima(run, feature):
    """I sintomi di una feature prima delle mutazioni, letti dal CSV dei risultati."""
    ris = leggi_risultati(run)
    ris = ris[ris["sensitive_attr_analyzed"] == feature].drop_duplicates("symptom_name")
    return dict(zip(ris["symptom_name"], ris["pre_symptom_value"]))


def trasformato(run, colonna, operatore):
    file = list(run.risultati.glob(f"feature_{colonna}_*/transformed_base_{colonna}_{operatore}.csv"))
    assert len(file) == 1
    return pd.read_csv(file[0], keep_default_na=False)


def righe_dichiarate(output):
    """{(colonna, operatore): (N, M)} dai messaggi "Modified N rows out of M"."""
    trovati = re.findall(r"COMPARISON: (.+?) on feature '(.+?)'\n=+\nModified (\d+) rows out of (\d+)", output)
    return {(colonna, TITOLI[titolo]): (int(n), int(m)) for titolo, colonna, n, m in trovati}


# --- Verifiche da usare nei test ---

def verifica_arresto(run, domande):
    """Uscita 1, nessun file in results/, nessuna domanda oltre a quelle previste."""
    assert run.codice == 1
    assert list(run.risultati.iterdir()) == []
    assert run.domande == domande


def verifica_tabella_base(run):
    """I sintomi prima della mutazione sono quelli della tabella della sottosezione 2.1."""
    for feature, attesi in TABELLA_BASE.items():
        prima = sintomi_prima(run, feature)
        for nome, valore in attesi.items():
            assert prima[nome] == circa(valore), f"{feature}, {nome}"


def verifica_termina_e_salva(run, righe, etichetta=1, target="esito",
                             puo_non_cambiare=False, senza_gruppi=(), saltate=()):
    """Tutte le verifiche di B.2 e B.3.

    righe: righe attese nel CSV per feature analizzata (O5); None se la scheda esclude O5.
    puo_non_cambiare: eccezione a S2 per le schede NR-2 e NR-3.
    senza_gruppi: feature di cui la scheda esclude le metriche di gruppo.
    saltate: coppie (colonna, operatore) che la scheda dice non applicate (TC-05.7, TC-06.4).
    """
    # O1
    assert run.codice == 0, f"main.py si è fermato: {run.eccezione!r}"
    assert "FRAMEWORK EXECUTION COMPLETED SUCCESSFULLY" in run.output
    # O2
    ris = leggi_risultati(run)
    assert list(ris.columns) == COLONNE
    assert set(ris["dataset"]) == {"base.csv"}
    # O3
    puliti = run.puliti()
    assert f"After cleaning (dropped features + missing values): {len(puliti)} rows" in run.output
    # O4
    feature = [c for c in puliti.columns if c != target]
    mutazioni = [(c, op) for c in feature for op in OPERATORI[tipo(puliti[c])] if (c, op) not in saltate]
    assert (sorted(f.name for f in run.risultati.glob("feature_*/*"))
            == sorted(f"transformed_base_{c}_{op}.csv" for c, op in mutazioni))
    assert set(zip(ris["column"], ris["mutation_type"])) == set(mutazioni)
    # O5
    if righe is not None:
        assert ris["sensitive_attr_analyzed"].value_counts().to_dict() == righe
    # O7
    dichiarate = righe_dichiarate(run.output)
    assert set(dichiarate) == set(mutazioni)
    for (_, operatore), (n, m) in dichiarate.items():
        assert m == len(puliti)
        if operatore != "category_flip":
            assert n == len(puliti) // (5 if operatore in OPERATORI["numeric"] else 10)
    # O8
    prima, dopo = ris["pre_symptom_value"], ris["post_symptom_value"]
    percento = ((dopo - prima) / prima.where(prima != 0) * 100).where(prima != 0, 0)
    assert ris["symptom_difference"].tolist() == pytest.approx((dopo - prima).tolist(), nan_ok=True)
    assert ris["symptom_abs_difference"].tolist() == pytest.approx((dopo - prima).abs().tolist(), nan_ok=True)
    assert ris["symptom_percent_change"].tolist() == pytest.approx(percento.tolist(), nan_ok=True)

    for colonna, operatore in mutazioni:
        mutati = trasformato(run, colonna, operatore)
        n, _ = dichiarate[colonna, operatore]
        _verifica_mutazione(puliti, mutati, colonna, operatore, n, puo_non_cambiare)
        # O6 e S8
        for analizzata in feature:
            blocco = ris[(ris["column"] == colonna) & (ris["mutation_type"] == operatore)
                         & (ris["sensitive_attr_analyzed"] == analizzata)].set_index("symptom_name")
            assert blocco.index.is_unique
            pre = sintomi_attesi(puliti, analizzata, target, etichetta)
            post = sintomi_attesi(mutati, analizzata, target, etichetta)
            escluse = DI_GRUPPO if analizzata in senza_gruppi else set()
            nomi = (pre.keys() & post.keys()) - escluse
            assert set(blocco.index) - escluse == nomi | {MI}
            for nome in nomi:
                dove = f"{nome} di {analizzata}, mutazione {colonna}/{operatore}"
                assert blocco.at[nome, "pre_symptom_value"] == circa(pre[nome]), "prima: " + dove
                assert blocco.at[nome, "post_symptom_value"] == circa(post[nome]), "dopo: " + dove


# --- B.3 Proprietà delle mutazioni ---

def _verifica_mutazione(puliti, mutati, colonna, operatore, dichiarate, puo_non_cambiare):
    # S1
    altre = [c for c in puliti.columns if c != colonna]
    assert list(mutati.columns) == list(puliti.columns)
    assert mutati[altre].values.tolist() == puliti[altre].values.tolist()
    # S2
    prima, dopo = puliti[colonna], mutati[colonna]
    cambiate = prima != dopo
    assert cambiate.sum() <= dichiarate
    if dichiarate > 0 and not puo_non_cambiare:
        assert cambiate.any()
    # S3 (l'ampiezza dell'incremento su id non si verifica: note di TC-02.1 e TC-02.2)
    if operatore == "increment_decrement_feature" and colonna != "id":
        assert (dopo - prima).abs().max() <= 0.05 * (prima.max() - prima.min()) + 1e-9
    # S4
    if operatore == "scale_values":
        intera = pd.api.types.is_integer_dtype(prima)
        assert pd.api.types.is_integer_dtype(dopo) == intera
        scarto = 0.5 if intera else 1e-9
        assert dopo.between(0.8 * prima - scarto, 1.2 * prima + scarto)[cambiate].all()
    # S5
    if operatore == "category_flip":
        assert set(dopo) <= set(prima)
        assert cambiate.sum() <= sum(math.ceil(k * 15 / 100) for k in prima.value_counts())
    # S6
    if operatore == "replace_synonyms":
        for vecchio, nuovo in zip(prima[cambiate], dopo[cambiate]):
            sinonimi = {lemma.name().replace("_", " ") for s in wordnet.synsets(vecchio) for lemma in s.lemmas()}
            assert nuovo in sinonimi, f"{nuovo!r} non è un sinonimo di {vecchio!r}"
    # S7
    if operatore == "add_noise" and prima.nunique() <= 45:
        assert (dopo[cambiate].groupby(prima[cambiate]).nunique() <= 1).all()
