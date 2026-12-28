"""TD-03 Pulizia dei valori mancanti: test frame della sezione 4.3, schede della sezione 5.3.

Il frame RM-2.PM-1 è il caso base: TC-01.1 in test_td01_caricamento.py.
"""
from conftest import righe_base
from verifiche_comuni import (P, U, circa, sintomi_prima, verifica_arresto, verifica_tabella_base,
                              verifica_termina_e_salva)

RIGHE = {"eta": 65, "lavoro": 50}


# TC-03.1 – RM-3 [error] → [ERR] nessuna riga completa
def test_tc_03_1_tutte_le_righe_incomplete(esegui):
    run = esegui(["base.csv"], dati=righe_base().assign(lavoro=""))
    verifica_arresto(run, domande=1)
    assert isinstance(run.eccezione, ValueError)
    assert ("All rows contained missing values. Dataset is empty after preprocessing."
            in str(run.eccezione))


# TC-03.2 – RM-1 [single] → [OK] nessuna riga tolta
def test_tc_03_2_nessun_valore_mancante(esegui):
    run = esegui(dati=righe_base().iloc[:120])
    verifica_termina_e_salva(run, righe=RIGHE)
    assert "Loaded dataset with 120 rows" in run.output
    assert len(run.puliti()) == 120
    verifica_tabella_base(run)


# TC-03.3 – RM-4 [single] → [OK] restano 120 righe
def test_tc_03_3_colonna_ignorata_vuota(esegui):
    run = esegui(dati=righe_base().assign(id=""))
    verifica_termina_e_salva(run, righe=RIGHE)
    assert len(run.puliti()) == 120
    verifica_tabella_base(run)


# TC-03.4 – PM-2 [single] → [OK] restano 122 righe
def test_tc_03_4_mancanti_solo_in_colonna_ignorata(esegui):
    dati = righe_base()
    dati.loc[120] = ["", "30", "teacher", "1"]
    dati.loc[121] = ["", "40", "doctor", "0"]
    run = esegui(dati=dati)
    verifica_termina_e_salva(run, righe=RIGHE)
    assert len(run.puliti()) == 122
    lavoro = sintomi_prima(run, "lavoro")
    assert (lavoro[U], lavoro[P]) == (circa(0.129), circa(0.7742))
