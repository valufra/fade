"""TD-01 Caricamento del dataset: test frame della sezione 4.1, schede della sezione 5.1."""
from verifiche_comuni import (P, U, circa, righe_dichiarate, sintomi_prima, trasformato, verifica_arresto,
                              verifica_tabella_base, verifica_termina_e_salva)

QUATTRO_RIGHE = """id,eta,lavoro,esito
1,20,teacher,0
2,40,doctor,1
3,40,teacher,0
4,60,doctor,1
5,30,,1
6,40,?,0
"""
CINQUE_RIGHE = """id,eta,lavoro,esito
1,20,teacher,0
2,40,doctor,1
3,40,teacher,0
4,60,doctor,1
5,40,teacher,1
6,30,,1
7,40,?,0
"""


# TC-01.1 – NF-1.LF-1.NR-4 [OK] caso base di main.py
# È anche il frame SC-1.VD-1 (4.2), RM-2.PM-1 (4.3) e TS-1.EP-1.VT-1.RE-2 (4.4).
def test_tc_01_1_caso_base(esegui):
    run = esegui()
    verifica_termina_e_salva(run, righe={"eta": 65, "lavoro": 50})
    verifica_tabella_base(run)
    eta, lavoro = sintomi_prima(run, "eta"), sintomi_prima(run, "lavoro")
    assert (eta[U], eta[P]) == (circa(0.3333), circa(0.5167))
    assert (lavoro[U], lavoro[P]) == (circa(0.1), circa(0.8))


# TC-01.2 – NF-2 [error] → [ERR] il file non esiste
def test_tc_01_2_file_inesistente(esegui):
    run = esegui(["inesistente.csv"])
    verifica_arresto(run, domande=1)
    assert "Error loading dataset: The file " in run.output
    assert "inesistente.csv does not exist." in run.output


# TC-01.3 – NF-3 [error] → [ERR] nome del file omesso
def test_tc_01_3_nome_omesso(esegui):
    run = esegui([""])
    verifica_arresto(run, domande=1)
    assert "Error loading dataset: Error while loading the CSV file: " in run.output


# TC-01.4 – LF-2 [error] → [ERR] contenuto del CSV non valido
def test_tc_01_4_riga_con_un_campo_in_piu(esegui):
    run = esegui(["base.csv"], dati="id,eta,lavoro,esito\n1,20,teacher,1\n2,21,doctor,1,extra\n")
    verifica_arresto(run, domande=1)
    assert "Error loading dataset: Error while loading the CSV file: " in run.output


# TC-01.5 – NR-1 [error] → [ERR] nessuna riga di dati
def test_tc_01_5_sola_intestazione(esegui):
    run = esegui(["base.csv"], dati="id,eta,lavoro,esito\n")
    verifica_arresto(run, domande=1)
    assert isinstance(run.eccezione, ValueError)
    assert "Input DataFrame is empty" in str(run.eccezione)


def righe_cambiate(run, colonna, operatore):
    return (trasformato(run, colonna, operatore)[colonna] != run.puliti()[colonna]).sum()


# TC-01.6 – NR-2 [single] → [OK] la percentuale vale meno di una riga
def test_tc_01_6_quattro_righe_complete(esegui):
    run = esegui(dati=QUATTRO_RIGHE)
    verifica_termina_e_salva(run, righe=None, puo_non_cambiare=True)
    assert len(run.puliti()) == 4
    dichiarate = righe_dichiarate(run.output)
    for colonna, operatore in [("eta", "increment_decrement_feature"), ("eta", "scale_values"),
                               ("lavoro", "replace_synonyms"), ("lavoro", "add_noise")]:
        assert dichiarate[colonna, operatore] == (0, 4)
        assert righe_cambiate(run, colonna, operatore) == 0
    assert righe_cambiate(run, "lavoro", "category_flip") <= 2


# TC-01.7 – NR-3 [single] → [OK] una riga modificata su 5
def test_tc_01_7_cinque_righe_complete(esegui):
    run = esegui(dati=CINQUE_RIGHE)
    verifica_termina_e_salva(run, righe=None, puo_non_cambiare=True)
    assert len(run.puliti()) == 5
    dichiarate = righe_dichiarate(run.output)
    assert dichiarate["eta", "increment_decrement_feature"] == (1, 5)
    assert dichiarate["eta", "scale_values"] == (1, 5)
    assert dichiarate["lavoro", "replace_synonyms"] == (0, 5)
    assert dichiarate["lavoro", "add_noise"] == (0, 5)
    assert righe_cambiate(run, "lavoro", "category_flip") <= 2
