"""TD-02 Lettura della configurazione: test frame della sezione 4.2, schede della sezione 5.2.

Il frame SC-1.VD-1 è il caso base: TC-01.1 in test_td01_caricamento.py.
"""
from verifiche_comuni import righe_dichiarate, verifica_tabella_base, verifica_termina_e_salva

SETTE_MUTAZIONI = {("id", "increment_decrement_feature"), ("id", "scale_values"),
                   ("eta", "increment_decrement_feature"), ("eta", "scale_values"),
                   ("lavoro", "category_flip"), ("lavoro", "replace_synonyms"), ("lavoro", "add_noise")}
RIGHE_CON_ID = {"id": 91, "eta": 91, "lavoro": 70}      # 252 in tutto


# TC-02.1 – SC-2 [error] → [OK] avvisa e continua senza configurazione
def test_tc_02_1_json_non_valido(esegui):
    run = esegui(configurazione='{"base.csv": ', ignorate=[])
    verifica_termina_e_salva(run, righe=RIGHE_CON_ID)
    assert "Warning: Could not load dataset config. Using defaults." in run.output
    assert set(righe_dichiarate(run.output)) == SETTE_MUTAZIONI


# TC-02.2 – VD-2 [single] → [OK] anche id è analizzata
def test_tc_02_2_nessuna_colonna_da_ignorare(esegui):
    run = esegui(configurazione={"default": {"ignore_features": []}, "base.csv": {"ignore_features": []}},
                 ignorate=[])
    verifica_termina_e_salva(run, righe=RIGHE_CON_ID)
    assert "Dropping ignored features" not in run.output
    assert set(righe_dichiarate(run.output)) == SETTE_MUTAZIONI


# TC-02.3 – VD-3 [single] → [OK] id è tolta
def test_tc_02_3_vale_la_voce_default(esegui):
    run = esegui(configurazione={"default": {"ignore_features": ["id"]}})
    verifica_termina_e_salva(run, righe={"eta": 65, "lavoro": 50})
    assert "Dropping ignored features for base.csv: ['id']" in run.output
    verifica_tabella_base(run)
