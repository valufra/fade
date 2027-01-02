"""Test di integrazione: i dati che escono da una parte di FADE arrivano corretti alla successiva.

Verificano solo ciò che una modifica deve lasciare invariato, non i valori che dipendono dal seme.
"""
import re

import pandas as pd
from supporto_integrazione import (analizza, applica, esegui, leggi_risultati,  # noqa: F401
                                   leggi_trasformato, operatori, pulisci, righe_base, sintomi)


def test_i_risultati_di_main_arrivano_all_analisi_rq1(esegui):
    """L'analisi RQ1 legge tutte le righe scritte da main.py, una volta sola e senza cambiarle."""
    run = esegui()
    assert run.codice == 0, f"main.py si è fermato: {run.eccezione!r}"
    prodotti = leggi_risultati(run)
    analizza(run)

    aggregati = pd.read_csv(run.risultati / "results.csv")
    pd.testing.assert_frame_equal(aggregati, prodotti)

    fragilita = pd.read_csv(run.risultati / "fade_analysis.csv")
    coppie = set(zip(prodotti["dataset"], prodotti["column"], prodotti["mutation_type"]))
    assert len(coppie) == 5
    assert sorted(zip(fragilita["Dataset"], fragilita["Feature"], fragilita["Mutation"])) == sorted(coppie)

    sensibilita = pd.read_csv(run.risultati / "symptom_sensitivity_results.csv")
    assert len(sensibilita) == 13
    assert set(sensibilita["Symptom"]) == set(prodotti["symptom_name"])


def test_gli_operatori_lavorano_sulle_righe_rimaste_dopo_la_pulizia():
    """Con righe tolte in mezzo al dataset, ogni operatore scelto si applica e i sintomi si ricalcolano."""
    dati = pd.DataFrame({"eta": range(20, 80),
                         "lavoro": ["teacher", "doctor", "?"] * 20,
                         "esito": [0, 1, 1, 0, 0, 1] * 10})
    puliti = pulisci(dati)
    assert len(puliti) == 40
    assert puliti.index.max() >= len(puliti)      # la numerazione delle righe ha dei buchi

    scelti = {colonna: operatori(puliti, colonna) for colonna in ("eta", "lavoro")}
    assert sum(len(nomi) for nomi in scelti.values()) == 5
    for colonna, nomi in scelti.items():
        prima = sintomi(puliti, "esito", colonna)
        for operatore in nomi:
            mutati = applica(operatore, puliti, colonna)
            pd.testing.assert_frame_equal(mutati.drop(columns=colonna), puliti.drop(columns=colonna))
            assert (mutati[colonna] != puliti[colonna]).any(), operatore
            assert sintomi(mutati, "esito", colonna).keys() == prima.keys(), operatore


def test_main_passa_a_replace_synonyms_la_percentuale_di_parole(esegui):
    """Con valori di 20 parole, il 15% previsto dal README ne sostituisce 3."""
    parole = ("teacher doctor farmer driver sailor lawyer nurse baker painter singer "
              "actor writer artist pilot captain clerk cook dancer dentist editor").split()
    dati = righe_base().iloc[:120]
    dati = dati.assign(lavoro=[" ".join(parole if i % 2 else parole[::-1]) for i in range(120)])
    run = esegui(dati=dati)
    assert run.codice == 0, f"main.py si è fermato: {run.eccezione!r}"

    dopo = leggi_trasformato(run, "lavoro", "replace_synonyms")["lavoro"]
    sostituite = [len(set(a.split()) - set(b.split())) for a, b in zip(dati["lavoro"], dopo) if a != b]
    assert sostituite
    assert max(sostituite) == 3


def test_il_report_a_console_riporta_le_variazioni_del_csv(esegui):
    """Le variazioni stampate sono tutte e sole quelle del CSV oltre 0,01, con gli stessi valori."""
    run = esegui()
    assert run.codice == 0, f"main.py si è fermato: {run.eccezione!r}"
    risultati = leggi_risultati(run)
    oltre_soglia = risultati[risultati["symptom_abs_difference"] > 0.01]
    attese = [(r.symptom_name, f"{r.pre_symptom_value:.3f}", f"{r.post_symptom_value:.3f}")
              for r in oltre_soglia.itertuples()]
    stampate = re.findall(r"^\s*- (.+?): (-?\d+\.\d{3}) -> (-?\d+\.\d{3}) \(", run.output, re.MULTILINE)
    assert stampate
    assert stampate == attese
