"""TD-06 Analisi di una feature testuale: test frame della sezione 4.6, schede della sezione 5.6.

Il frame DT-2.MF-2.TP-1.AP-1 è il caso base: TC-01.1 in test_td01_caricamento.py.
I file delle schede sono quelli dell'appendice A.2, con le parole dell'appendice A.3;
i = numero di riga − 1. Il test case che il documento dà come "Fallisce" è
xfail(strict=True): quando il difetto sarà corretto il test lo segnalerà e il marcatore
andrà tolto.
"""
import re

import pandas as pd
import pytest
from conftest import righe_base
from verifiche_comuni import (DI_GRUPPO, P, U, circa, righe_dichiarate, sintomi_prima, trasformato,
                              verifica_termina_e_salva)

RIGHE = {"eta": 65, "lavoro": 50}

# Appendice A.3: la parola k è PAROLE[k - 1]
PAROLE = """teacher doctor farmer driver sailor lawyer nurse baker painter singer
actor writer artist pilot captain clerk cook dancer dentist editor
engineer explorer fireman fisherman gardener guard hunter jeweler judge laborer
librarian merchant miner minister musician officer physician plumber policeman porter
priest professor reporter scholar sculptor secretary servant shepherd shoemaker student""".split()


def fallisce_oggi(motivo):
    return pytest.mark.xfail(strict=True, raises=AssertionError, reason=motivo)


def file_grande(righe_complete, lavoro_esito):
    """Un base.csv con più righe: eta con la formula di A.1, lavoro ed esito da lavoro_esito(i),
    e in fondo le due righe incomplete."""
    righe = []
    for i in range(righe_complete):
        lavoro, esito = lavoro_esito(i)
        righe.append([str(i + 1), str(20 + 3 * i % 41), lavoro, str(esito)])
    righe.append([str(righe_complete + 1), "30", "", "1"])
    righe.append([str(righe_complete + 2), "40", "?", "0"])
    return pd.DataFrame(righe, columns=["id", "eta", "lavoro", "esito"])


def una_categoria_grande(ultima, modulo, positivi):
    """TC-06.2, 06.5, 06.6: teacher in una riga con esito 0; le parole da 2 a ultima − 1 in due
    righe, una con 0 e una con 1; la parola ultima nelle righe rimanenti, fino alla 300."""
    inizio = 2 * (ultima - 2) + 1           # prima riga (i) della parola ultima

    def lavoro_esito(i):
        if i == 0:
            return PAROLE[0], 0
        if i < inizio:
            return PAROLE[1 + (i - 1) // 2], (i - 1) % 2
        return PAROLE[ultima - 1], int(7 * (i - inizio) % modulo < positivi)

    return file_grande(300, lavoro_esito)


def con_positivi(positivi_su_30):
    """base.csv con esito ricalcolato come in A.1, con altri k per teacher, doctor, farmer, driver."""
    dati = righe_base()
    for i in range(120):
        dati.loc[i, "esito"] = str(int(7 * (i // 4) % 30 < positivi_su_30[i % 4]))
    return dati


def cambiate(run, operatore):
    prima, dopo = run.puliti()["lavoro"], trasformato(run, "lavoro", operatore)["lavoro"]
    return prima[prima != dopo], dopo[prima != dopo]


def versioni_del_rumore(run):
    """{categoria: numero di versioni diverse} tra le righe cambiate da add_noise."""
    prima, dopo = cambiate(run, "add_noise")
    return dopo.groupby(prima).nunique().to_dict()


def verifica_righe_dichiarate(run, righe):
    dichiarate = righe_dichiarate(run.output)
    for operatore, n in [("increment_decrement_feature", righe // 5), ("scale_values", righe // 5),
                         ("replace_synonyms", righe // 10), ("add_noise", righe // 10)]:
        colonna = "eta" if operatore in ("increment_decrement_feature", "scale_values") else "lavoro"
        assert dichiarate[colonna, operatore] == (n, righe)


# TC-06.1 – DT-2.MF-1.TP-1.AP-1 → [OK] anche la categoria rara è mutata
def test_tc_06_1_cinque_categorie_una_rara(esegui):
    dati = righe_base()
    dati.loc[0] = ["1", "20", "sailor", "1"]
    run = esegui(dati=dati)
    verifica_termina_e_salva(run, righe=RIGHE)
    lavoro = sintomi_prima(run, "lavoro")
    assert (lavoro[U], lavoro[P]) == (circa(0.069), circa(1))
    assert re.search(r"COMPARISON: Category Flip on feature 'lavoro'\n(?:.*\n)*?Row +0: sailor → ", run.output)
    assert len(cambiate(run, "category_flip")[0]) <= 21


# TC-06.2 – DT-5.MF-1.TP-1.AP-1 → [OK] rumore diverso da riga a riga
def test_tc_06_2_quarantotto_categorie_una_rara(esegui):
    run = esegui(dati=una_categoria_grande(48, 207, 166))
    verifica_termina_e_salva(run, righe=RIGHE)
    assert len(run.puliti()) == 300
    assert run.puliti()["lavoro"].nunique() == 48
    verifica_righe_dichiarate(run, 300)
    lavoro = sintomi_prima(run, "lavoro")
    assert (lavoro[U], lavoro[P]) == (circa(0), circa(0.8019))
    assert versioni_del_rumore(run)["shepherd"] >= 2
    assert len(cambiate(run, "category_flip")[0]) <= 79


# TC-06.3 – DT-5.MF-2.TP-1.AP-1 → [OK] termina e salva i risultati
def test_tc_06_3_cinquanta_categorie_da_otto_righe(esegui):
    def lavoro_esito(i):
        parola = i % 50 + 1
        return PAROLE[parola - 1], int(i // 50 < {1: 1, 50: 7}.get(parola, 4))

    run = esegui(dati=file_grande(400, lavoro_esito))
    verifica_termina_e_salva(run, righe=RIGHE)
    assert len(run.puliti()) == 400
    assert run.puliti()["lavoro"].value_counts().tolist() == [8] * 50
    verifica_righe_dichiarate(run, 400)
    lavoro = sintomi_prima(run, "lavoro")
    assert (lavoro[U], lavoro[P]) == (circa(0.125), circa(0.875))
    assert len(cambiate(run, "category_flip")[0]) <= 100


# TC-06.4 – DT-1 [single] → [OK] category_flip è saltato
def test_tc_06_4_una_sola_categoria(esegui):
    dati = righe_base()
    dati.loc[:119, "lavoro"] = "teacher"
    run = esegui(dati=dati)
    verifica_termina_e_salva(run, righe={"eta": 52, "lavoro": 20}, saltate=[("lavoro", "category_flip")])
    assert run.output.count("Feature lavoro must have at least 2 categories for flipping.") == 1
    assert len(righe_dichiarate(run.output)) == 4
    assert not DI_GRUPPO & sintomi_prima(run, "lavoro").keys()


# TC-06.5 – DT-3 [single] → [OK] un solo rumore per categoria
def test_tc_06_5_quarantacinque_categorie_alla_soglia(esegui):
    run = esegui(dati=una_categoria_grande(45, 213, 171))
    verifica_termina_e_salva(run, righe=RIGHE)
    assert len(run.puliti()) == 300
    assert run.puliti()["lavoro"].nunique() == 45
    verifica_righe_dichiarate(run, 300)
    lavoro = sintomi_prima(run, "lavoro")
    assert (lavoro[U], lavoro[P]) == (circa(0), circa(0.8028))
    assert set(versioni_del_rumore(run).values()) == {1}
    assert len(cambiate(run, "category_flip")[0]) <= 76


# TC-06.6 – DT-4 [single] → [OK] rumore diverso da riga a riga
def test_tc_06_6_quarantasei_categorie_sopra_la_soglia(esegui):
    run = esegui(dati=una_categoria_grande(46, 211, 169))
    verifica_termina_e_salva(run, righe=RIGHE)
    assert len(run.puliti()) == 300
    assert run.puliti()["lavoro"].nunique() == 46
    verifica_righe_dichiarate(run, 300)
    lavoro = sintomi_prima(run, "lavoro")
    assert (lavoro[U], lavoro[P]) == (circa(0), circa(0.8009))
    assert versioni_del_rumore(run)["secretary"] >= 2
    assert len(cambiate(run, "category_flip")[0]) <= 77


# TC-06.7 – TP-2 [single] → [OK] lavoro senza metriche di gruppo
def test_tc_06_7_stesso_tasso_positivo(esegui):
    run = esegui(dati=con_positivi([15, 15, 15, 15]))
    verifica_termina_e_salva(run, righe={"eta": 65, "lavoro": 25})
    assert not DI_GRUPPO & sintomi_prima(run, "lavoro").keys()


# TC-06.8 – TP-3 [single] → [OK] U e P uguali al minimo e al massimo
def test_tc_06_8_pari_merito_su_minimo_e_massimo(esegui):
    run = esegui(dati=con_positivi([6, 24, 6, 24]))
    verifica_termina_e_salva(run, righe=RIGHE)
    lavoro = sintomi_prima(run, "lavoro")
    assert (lavoro[U], lavoro[P]) == (circa(0.2), circa(0.8))


# TC-06.9 – AP-2 [single] → [OK] stessi valori del caso base
@pytest.mark.bug_noto
@fallisce_oggi("D7: un apostrofo nella categoria con il tasso minimo")
def test_tc_06_9_apostrofo(esegui):
    dati = righe_base()
    dati["lavoro"] = dati["lavoro"].replace("teacher", "bo'sun")
    run = esegui(dati=dati)
    verifica_termina_e_salva(run, righe=RIGHE)
    lavoro = sintomi_prima(run, "lavoro")
    assert (lavoro[U], lavoro[P]) == (circa(0.1), circa(0.8))
