"""TD-04 Scelta del target e dell'etichetta: test frame della sezione 4.4, schede della sezione 5.4.

Il frame TS-1.EP-1.VT-1.RE-2 è il caso base: TC-01.1 in test_td01_caricamento.py.
I cinque test case che il documento dà come "Fallisce" sono xfail(strict=True): quando
il difetto sarà corretto il test lo segnalerà e il marcatore andrà tolto.
"""
import pytest
from conftest import righe_base
from verifiche_comuni import (DI_GRUPPO, MI, P, U, UNBALANCE_P, UNBALANCE_U, circa, leggi_risultati,
                              sintomi_prima, verifica_arresto, verifica_tabella_base,
                              verifica_termina_e_salva)

RIGHE = {"eta": 65, "lavoro": 50}
RIGHE_SENZA_GRUPPI = {"eta": 65, "lavoro": 25}


def fallisce_oggi(motivo):
    return pytest.mark.xfail(strict=True, raises=AssertionError, reason=motivo)


# TC-04.1 – TS-2 [error] → [ERR] il target non esiste
def test_tc_04_1_target_con_maiuscole_diverse(esegui):
    run = esegui(["base.csv", "Esito"])
    verifica_arresto(run, domande=2)
    assert isinstance(run.eccezione, ValueError)
    assert str(run.eccezione) == "The target attribute 'Esito' does not exist in the dataset."


# TC-04.2 – TS-3 [error] → [ERR] il target è una colonna ignorata
def test_tc_04_2_target_ignorato(esegui):
    run = esegui(["base.csv", "id"])
    verifica_arresto(run, domande=2)
    assert "Columns in the dataset:\n- eta\n- lavoro\n- esito\n" in run.output
    assert isinstance(run.eccezione, ValueError)
    assert str(run.eccezione) == "The target attribute 'id' does not exist in the dataset."


# TC-04.3 – EP-3 [error] → [OK] avvisa e usa l'etichetta 1
def test_tc_04_3_etichetta_testuale(esegui):
    run = esegui(["base.csv", "esito", "abc"])
    verifica_termina_e_salva(run, righe=RIGHE)
    assert "Invalid input for positive label. Using default: 1" in run.output
    verifica_tabella_base(run)


# TC-04.4 – VT-3 [error] → [ERR] target testuale con più di 2 valori
def test_tc_04_4_target_testuale_con_tre_valori(esegui):
    dati = righe_base()
    dati["esito"] = ["basso" if e == "0" else ("medio" if i // 4 % 2 == 0 else "alto")
                     for i, e in enumerate(dati["esito"])]
    run = esegui(dati=dati)
    verifica_arresto(run, domande=3)
    assert isinstance(run.eccezione, TypeError)
    assert "Calculating baseline symptoms" in run.output
    assert "Initiating mutation" not in run.output


# TC-04.5 – RE-4 [error] → [OK] probabilità positive a 0
@pytest.mark.bug_noto
@fallisce_oggi("l'etichetta positiva non ha effetto")
def test_tc_04_5_etichetta_che_non_esiste(esegui):
    run = esegui(["base.csv", "esito", "5"])
    verifica_termina_e_salva(run, righe=None, etichetta=5, senza_gruppi=["lavoro"])
    eta = sintomi_prima(run, "eta")
    assert (eta[U], eta[P]) == (0, 0)


# TC-04.6 – EP-2 [single] → [OK] la classe positiva è 0
@pytest.mark.bug_noto
@fallisce_oggi("l'etichetta positiva non ha effetto")
def test_tc_04_6_etichetta_zero(esegui):
    run = esegui(["base.csv", "esito", "0"])
    verifica_termina_e_salva(run, righe=RIGHE, etichetta=0)
    eta, lavoro = sintomi_prima(run, "eta"), sintomi_prima(run, "lavoro")
    assert (eta[U], eta[P]) == (circa(0.4833), circa(0.6667))
    assert (lavoro[U], lavoro[P]) == (circa(0.2), circa(0.9))


# TC-04.7 – EP-4 [single] → [OK] usa l'etichetta 1
def test_tc_04_7_etichetta_omessa(esegui):
    run = esegui(["base.csv", "esito", ""])
    verifica_termina_e_salva(run, righe=RIGHE)
    assert "Invalid input for positive label. Using default: 1" in run.output
    verifica_tabella_base(run)


# TC-04.8 – VT-2 [single] → [OK] Mutual Information maggiore di 0
@pytest.mark.bug_noto
@fallisce_oggi("la Mutual Information di lavoro vale 0")
def test_tc_04_8_target_numerico_con_25_valori(esegui):
    dati = righe_base()
    for i in range(120):
        k = [2, 8, 4, 6][i % 4]
        dati.loc[i, "esito"] = str(1 if 7 * (i // 4) % 30 < k else 2 + 6 * (i % 4) + i // 4 % 6)
    run = esegui(dati=dati)
    assert run.codice == 0
    leggi_risultati(run)
    assert sintomi_prima(run, "lavoro")[MI] > 0


# TC-04.9 – VT-4 [single] → [OK] la riga con ? è tolta
@pytest.mark.bug_noto
@fallisce_oggi("un target con ? ferma il programma")
def test_tc_04_9_target_con_punto_interrogativo(esegui):
    dati = righe_base()
    dati.loc[121] = ["122", "40", "farmer", "?"]
    run = esegui(dati=dati)
    verifica_termina_e_salva(run, righe=RIGHE)
    verifica_tabella_base(run)


# TC-04.10 – VT-5 [single] → [OK] termina e salva i risultati
@pytest.mark.bug_noto
@fallisce_oggi("un target yes/no ferma il programma")
def test_tc_04_10_target_yes_no(esegui):
    dati = righe_base()
    dati["esito"] = dati["esito"].map({"1": "yes", "0": "no"})
    run = esegui(dati=dati)
    assert run.codice == 0, f"main.py si è fermato: {run.eccezione!r}"
    assert "FRAMEWORK EXECUTION COMPLETED SUCCESSFULLY" in run.output
    leggi_risultati(run)


# TC-04.11 – RE-1 [single] → [OK] probabilità positive a 0
# TC-04.12 – RE-3 [single] → [OK] probabilità positive a 1
@pytest.mark.parametrize("valore", [pytest.param(0, id="tc_04_11_tutto_0"),
                                    pytest.param(1, id="tc_04_12_tutto_1")])
def test_target_con_un_solo_valore(esegui, valore):
    run = esegui(dati=righe_base().assign(esito=str(valore)))
    verifica_termina_e_salva(run, righe=RIGHE_SENZA_GRUPPI)
    eta = sintomi_prima(run, "eta")
    assert [eta[s] for s in (U, P, UNBALANCE_U, UNBALANCE_P)] == [valore] * 4
    assert not DI_GRUPPO & sintomi_prima(run, "lavoro").keys()
