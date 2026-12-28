"""Verifiche comuni dei test case dell'analisi RQ1: appendice B.4 del documento
"Test Case Specification, pre modifica" v0.2.

Come in verifiche_comuni.py, i valori attesi sono ricalcolati qui a partire dal documento
e non con il codice di FADE.
"""
import numpy as np
import pandas as pd
import pytest
from scipy.stats import rankdata, wilcoxon
from verifiche_comuni import circa

COLONNE_FRAGILITA = ["Dataset", "Feature", "Mutation", "CFS_Score", "Is_High_Risk"]
COLONNE_SENSIBILITA = ["Symptom", "Wilcoxon_p", "Effect_Size_r", "Trend", "Non_Zero_Count", "p_adj", "Significant"]

# Tabella della sottosezione 2.2: {(feature, mutazione): (CFS, fragile)}
TABELLA_BASE = {
    ("eta", "increment_decrement_feature"): (1.5, False),
    ("eta", "scale_values"): (3.5, False),
    ("lavoro", "category_flip"): (5.5, False),
    ("lavoro", "replace_synonyms"): (7.5, False),
    ("lavoro", "add_noise"): (9.5, True),
}


def tre_cifre(valore):
    """p si confronta a 3 cifre significative (B.4)."""
    return float(f"{valore:.3g}")


def fragilita(run):
    """{(dataset, feature, mutazione): (CFS, fragile)} letti da fade_analysis.csv."""
    df = run.leggi("fade_analysis.csv")
    return {(r.Dataset, r.Feature, r.Mutation): (r.CFS_Score, bool(r.Is_High_Risk)) for r in df.itertuples()}


def sensibilita(run):
    """symptom_sensitivity_results.csv, una riga per sintomo."""
    return run.leggi("symptom_sensitivity_results.csv").set_index("Symptom")


def verifica_tabella_base(run, dataset="a.csv", tabella=TABELLA_BASE):
    """CFS e coppie fragili di un dataset sono quelli della tabella della sottosezione 2.2,
    o della tabella con i valori che la scheda cambia."""
    trovati = fragilita(run)
    for (feature, mutazione), (cfs, fragile) in tabella.items():
        assert trovati[dataset, feature, mutazione] == (circa(cfs), fragile), f"{dataset}, {feature}/{mutazione}"


def verifica_sintomo(riga, p, r, tendenza, differenze, significativo=True):
    assert tre_cifre(riga["Wilcoxon_p"]) == p
    assert riga["Effect_Size_r"] == circa(r)
    assert riga["Trend"] == tendenza
    assert riga["Non_Zero_Count"] == differenze
    assert bool(riga["Significant"]) == significativo


def verifica_ogni_sintomo(run, p, r, tendenza, differenze, tranne=()):
    """tranne: i sintomi che la scheda nomina, da verificare a parte."""
    for sintomo, riga in sensibilita(run).drop(index=list(tranne)).iterrows():
        try:
            verifica_sintomo(riga, p, r, tendenza, differenze)
        except AssertionError as errore:
            raise AssertionError(f"sintomo {sintomo}") from errore


def _ordinate(df):
    """Le righe come multiinsieme; i reali a 9 decimali, perché la rilettura di un CSV
    può cambiare l'ultima cifra."""
    return sorted(map(tuple, df.round(9).astype(str).values.tolist()))


def _rank_biserial(prima, dopo):
    d = dopo - prima
    d = d[d != 0]
    ranghi = rankdata(np.abs(d))
    return (ranghi[d > 0].sum() - ranghi[d < 0].sum()) / ranghi.sum()


def _benjamini_hochberg(p):
    p = np.asarray(p, dtype=float)
    ordine = np.argsort(p)
    scalati = p[ordine] * len(p) / np.arange(1, len(p) + 1)
    corretti = np.minimum.accumulate(scalati[::-1])[::-1].clip(max=1)
    risultato = np.empty_like(p)
    risultato[ordine] = corretti
    return risultato


def verifica_aggregazione(run):
    """A2: results.csv contiene tutte e sole le righe dei file results_*.csv.

    Una riga ripetuta in più file conta una volta, come chiede la scheda di TC-08.6.
    """
    parti = [run.leggi(nome) for nome in run.iniziali if nome.startswith("results_")]
    assert parti, "la scheda non mette nessun file results_*.csv"
    assert _ordinate(run.leggi("results.csv")) == _ordinate(pd.concat(parti).drop_duplicates())


def verifica_termina_analisi(run, aggrega=True):
    """Tutte le verifiche di B.4.

    aggrega: False quando la scheda sostituisce A2 (nessun results_*.csv, si usa results.csv).
    """
    # A1
    assert run.codice == 0, f"run_analysis_rq1.py si è fermato: {run.eccezione!r}"
    # A2, su tutte le righe
    if aggrega:
        verifica_aggregazione(run)
    # A3 e A4 riguardano le sole righe con una percentuale valida (flusso della sezione 5.9)
    dati = run.leggi("results.csv")
    dati = dati[np.isfinite(dati["symptom_percent_change"])].copy()
    # A3
    fragili = run.leggi("fade_analysis.csv")
    assert list(fragili.columns) == COLONNE_FRAGILITA
    dati["abs"] = dati["symptom_percent_change"].abs()
    attesi = dati.groupby(["dataset", "column", "mutation_type"])["abs"].mean()
    trovati = fragilita(run)
    assert len(fragili) == len(trovati) == len(attesi)
    for chiave, cfs in attesi.items():
        soglia = np.percentile(attesi[chiave[0]], 80)
        assert trovati[chiave] == (circa(cfs), cfs > soglia), f"coppia {chiave}"
    # A4
    sens = run.leggi("symptom_sensitivity_results.csv")
    assert set(COLONNE_SENSIBILITA) <= set(sens.columns)
    assert sorted(sens["Symptom"]) == sorted(dati["symptom_name"].unique())
    for sintomo, riga in sens.set_index("Symptom").iterrows():
        blocco = dati[dati["symptom_name"] == sintomo]
        prima, dopo = blocco["pre_symptom_value"].to_numpy(), blocco["post_symptom_value"].to_numpy()
        assert riga["Non_Zero_Count"] == (prima != dopo).sum(), sintomo
        if (prima != dopo).any():
            assert tre_cifre(riga["Wilcoxon_p"]) == tre_cifre(wilcoxon(prima, dopo).pvalue), sintomo
            assert riga["Effect_Size_r"] == circa(_rank_biserial(prima, dopo)), sintomo
    # A5
    assert sens["p_adj"].tolist() == pytest.approx(_benjamini_hochberg(sens["Wilcoxon_p"]).tolist(), rel=1e-6)
    assert sens["Significant"].tolist() == (sens["p_adj"] < 0.05).tolist()
