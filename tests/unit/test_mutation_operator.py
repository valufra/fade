"""Test di caratterizzazione di src/mutation/mutation_operator.py.

Gli operatori sono casuali: invece di valori esatti si verificano PROPRIETÀ
(quante righe cambiano, entro quali limiti, cosa resta invariato). Il seed è
fissato dalla fixture autouse in conftest.py, quindi ogni esecuzione è ripetibile.
"""
import random

import numpy as np
import pandas as pd
import pytest
from hypothesis import given, seed, strategies as st
from nltk.corpus import wordnet

from mutation.mutation_operator import MutationOperator


@pytest.fixture
def df_numerico():
    """100 righe: una colonna float, una intera e una di controllo."""
    return pd.DataFrame({
        "f": np.arange(100) * 1.0,     # float, range 99
        "i": np.arange(100),           # intera, range 99
        "altro": ["x"] * 100,
    })


@pytest.fixture
def df_testo():
    """60 righe: una colonna categorica (3 valori) e una di testo libero (60 valori)."""
    return pd.DataFrame({
        "colore": ["red", "green", "blue"] * 20,
        "frase": [f"sentence number {i}" for i in range(60)],
    })


def cambiate(prima, dopo, col):
    """Maschera booleana delle righe in cui la colonna è cambiata."""
    return prima[col] != dopo[col]


# Ogni operatore con una colonna adatta: (nome metodo, fixture, colonna).
OPERATORI = [
    ("increment_decrement_feature", "df_numerico", "f"),
    ("scale_values", "df_numerico", "f"),
    ("category_flip", "df_testo", "colore"),
    ("replace_synonyms", "df_testo", "frase"),
    ("add_noise", "df_testo", "colore"),
]


# --- 1. Proprietà comuni a tutti gli operatori --------------------------------

# TC-53 – Non modificare il DataFrame di partenza
@pytest.mark.parametrize("metodo, nome_df, col", OPERATORI)
def test_non_modifica_il_dataframe_originale(metodo, nome_df, col, request):
    df = request.getfixturevalue(nome_df)
    copia = df.copy()
    getattr(MutationOperator(df), metodo)(col)
    pd.testing.assert_frame_equal(df, copia)


# TC-54 – Modificare solo la colonna indicata
@pytest.mark.parametrize("metodo, nome_df, col", OPERATORI)
def test_modifica_solo_la_colonna_scelta(metodo, nome_df, col, request):
    df = request.getfixturevalue(nome_df)
    dopo = getattr(MutationOperator(df), metodo)(col)
    altre = [c for c in df.columns if c != col]
    pd.testing.assert_frame_equal(dopo[altre], df[altre])


# TC-55 – Rifiutare una colonna inesistente
@pytest.mark.parametrize("metodo, nome_df, col", OPERATORI)
def test_colonna_inesistente_solleva_value_error(metodo, nome_df, col, request):
    df = request.getfixturevalue(nome_df)
    with pytest.raises(ValueError):
        getattr(MutationOperator(df), metodo)("non_esiste")


# TC-56 – Ripetibilità a seed fissato
@pytest.mark.parametrize("metodo, nome_df, col", OPERATORI)
def test_ripetibile_con_lo_stesso_seed(metodo, nome_df, col, request):
    df = request.getfixturevalue(nome_df)
    risultati = []
    for _ in range(2):
        random.seed(7)
        np.random.seed(7)
        risultati.append(getattr(MutationOperator(df), metodo)(col))
    pd.testing.assert_frame_equal(risultati[0], risultati[1])


# TC-57 – Rifiutare una percentuale fuori dominio
@pytest.mark.parametrize("metodo, nome_df, col", [
    ("increment_decrement_feature", "df_numerico", "f"),
    ("scale_values", "df_numerico", "f"),
    ("replace_synonyms", "df_testo", "frase"),
    ("add_noise", "df_testo", "colore"),
])
@pytest.mark.parametrize("percentuale", [-1, 101])
def test_percentuale_fuori_intervallo_solleva_value_error(metodo, nome_df, col, percentuale, request):
    df = request.getfixturevalue(nome_df)
    with pytest.raises(ValueError):
        getattr(MutationOperator(df), metodo)(col, percentuale)


# --- 2. increment_decrement_feature ---------------------------------------------

# TC-58 – Scostamento di una colonna reale
def test_incremento_float_entro_il_5_percento_del_range(df_numerico):
    dopo = MutationOperator(df_numerico).increment_decrement_feature("f", 20)
    diff = (dopo["f"] - df_numerico["f"]).abs()
    assert cambiate(df_numerico, dopo, "f").sum() <= 20       # al massimo il 20% di 100
    assert diff.max() <= 0.05 * 99


# TC-59 – Scostamento di una colonna intera
@pytest.mark.bug_noto
@pytest.mark.xfail(strict=True, raises=AssertionError,
                   reason="A-03: la riconversione a intero tronca, lo scostamento arriva a 5")
def test_incremento_intero_mantiene_il_tipo_ed_entro_il_5_percento_del_range(df_numerico):
    # Con il 50% delle righe e il seed 42 il troncamento porta una riga a |Δ| = 5 > 4,95
    # (con il 20% non succede: l'anomalia non sarebbe osservabile).
    dopo = MutationOperator(df_numerico).increment_decrement_feature("i", 50)
    assert dopo["i"].dtype == df_numerico["i"].dtype
    assert (dopo["i"] - df_numerico["i"]).abs().max() <= 0.05 * 99


# TC-60 – Rifiutare una colonna non numerica (incremento)
@pytest.mark.bug_noto
@pytest.mark.xfail(strict=True, raises=TypeError,
                   reason="A-04: con pandas 3 il controllo del tipo solleva TypeError prima del ValueError previsto")
def test_incremento_su_colonna_non_numerica_viene_rifiutato(df_testo):
    with pytest.raises(ValueError):
        MutationOperator(df_testo).increment_decrement_feature("colore")


# --- 3. scale_values ---------------------------------------------------------------

# TC-61 – Fattore di scala
def test_scala_float_con_fattore_tra_0_8_e_1_2(df_numerico):
    dopo = MutationOperator(df_numerico).scale_values("f", 20)
    mask = cambiate(df_numerico, dopo, "f")
    rapporti = dopo["f"][mask] / df_numerico["f"][mask]
    assert mask.sum() <= 20
    assert rapporti.between(0.8, 1.2).all()


# TC-62 – Tipo intero conservato dalla scala
def test_scala_intera_mantiene_il_tipo(df_numerico):
    dopo = MutationOperator(df_numerico).scale_values("i", 20)
    assert pd.api.types.is_integer_dtype(dopo["i"])


# TC-63 – Rifiutare una colonna non numerica (scala)
@pytest.mark.bug_noto
@pytest.mark.xfail(strict=True, raises=TypeError,
                   reason="A-04: con pandas 3 il controllo del tipo solleva TypeError prima del ValueError previsto")
def test_scala_su_colonna_non_numerica_viene_rifiutata(df_testo):
    with pytest.raises(ValueError):
        MutationOperator(df_testo).scale_values("colore")


# --- 4. category_flip ----------------------------------------------------------------

# TC-64 – Riassegnare solo a categorie esistenti
def test_flip_usa_solo_categorie_esistenti(df_testo):
    dopo = MutationOperator(df_testo).category_flip("colore")
    assert set(dopo["colore"]) <= set(df_testo["colore"])
    assert cambiate(df_testo, dopo, "colore").any()


# Nessun TC: il parametro percentage di category_flip è fuori ambito (Test Specification §0.7); da decidere con la CR2
def test_flip_con_percentuale_zero_cambia_comunque_delle_righe(df_testo):
    # max(1, ...) obbliga a spostare almeno un'istanza per categoria.
    dopo = MutationOperator(df_testo).category_flip("colore", 0)
    assert cambiate(df_testo, dopo, "colore").sum() >= 1


# Nessun TC: il parametro percentage di category_flip è fuori ambito (Test Specification §0.7); da decidere con la CR2
def test_flip_non_controlla_la_percentuale(df_testo):
    # A differenza degli altri operatori, una percentuale > 100 non dà errore.
    MutationOperator(df_testo).category_flip("colore", 500)


# TC-65 – Rifiutare una feature con una sola categoria
def test_flip_con_una_sola_categoria_solleva_value_error():
    df = pd.DataFrame({"c": ["a"] * 5})
    with pytest.raises(ValueError):
        MutationOperator(df).category_flip("c")


# --- 5. add_noise ----------------------------------------------------------------------

# TC-72 – Rumore coerente per categoria
def test_rumore_categorico_coerente_per_categoria(df_testo):
    # Con <= 45 valori distinti ogni categoria riceve UNA sola mutazione, uguale per tutte le righe.
    dopo = MutationOperator(df_testo).add_noise("colore", 50)
    mask = cambiate(df_testo, dopo, "colore")
    coppie = pd.DataFrame({"prima": df_testo["colore"][mask], "dopo": dopo["colore"][mask]})
    assert mask.sum() <= 30
    assert (coppie.groupby("prima")["dopo"].nunique() == 1).all()


# TC-74 – Valore limite: 45 valori distinti
def test_rumore_con_45_valori_distinti_resta_categorico():
    # 45 valori distinti è ancora modalità categorica: stessa mutazione per ogni valore.
    df = pd.DataFrame({"c": [f"val{i}" for i in range(45)] * 2})
    dopo = MutationOperator(df).add_noise("c", 100)
    coppie = pd.DataFrame({"prima": df["c"], "dopo": dopo["c"]})
    assert (coppie.groupby("prima")["dopo"].nunique() == 1).all()


# TC-73 – Rumore su testo libero
def test_rumore_su_testo_libero(df_testo):
    # Con > 45 valori distinti ogni riga scelta riceve una mutazione propria.
    dopo = MutationOperator(df_testo).add_noise("frase", 20)
    assert 1 <= cambiate(df_testo, dopo, "frase").sum() <= 12


# TC-75 – Testo di un carattere
def test_rumore_lascia_invariati_i_testi_di_un_carattere(df_piccolo):
    assert MutationOperator(df_piccolo)._introduce_noise("a") == "a"


# TC-76 – Variazione di lunghezza limitata
@seed(42)
@given(st.text(alphabet="abcdefghij", min_size=2, max_size=30))
def test_rumore_cambia_la_lunghezza_al_massimo_di_3(testo):
    # Al massimo 3 operazioni, ognuna aggiunge o toglie al più un carattere.
    rumoroso = MutationOperator(pd.DataFrame())._introduce_noise(testo)
    assert abs(len(rumoroso) - len(testo)) <= 3


# --- 6. replace_synonyms -------------------------------------------------------------

def sinonimi(parola):
    return {l.name().replace("_", " ") for s in wordnet.synsets(parola) for l in s.lemmas()}


# TC-66 – Sostituire una parola con un sinonimo
def test_sostituzione_con_un_sinonimo_di_wordnet(df_piccolo):
    risultato = MutationOperator(df_piccolo)._synonym_replacement("happy", 100)
    assert risultato != "happy"
    assert risultato in sinonimi("happy")


# TC-67 – Lasciare una parola senza sinonimi
def test_parola_senza_sinonimi_resta_uguale(df_piccolo):
    assert MutationOperator(df_piccolo)._synonym_replacement("xqzw", 100) == "xqzw"


# TC-68 – Numero di righe con sinonimi
def test_sinonimi_modificano_al_massimo_la_percentuale_di_righe():
    df = pd.DataFrame({"t": ["the cat is happy"] * 20})
    dopo = MutationOperator(df).replace_synonyms("t", 50, 100)
    assert 1 <= cambiate(df, dopo, "t").sum() <= 10


# TC-69 – Percentuale di righe nulla
def test_sinonimi_con_percentuale_zero_non_cambiano_nulla(df_testo):
    dopo = MutationOperator(df_testo).replace_synonyms("frase", 0)
    pd.testing.assert_frame_equal(dopo, df_testo)


# TC-71 – Rifiutare una percentuale di parole fuori dominio
@pytest.mark.parametrize("percentuale_parole", [-1, 101])
def test_sinonimi_percentuale_di_parole_fuori_intervallo_solleva_value_error(df_testo, percentuale_parole):
    # anche la percentuale di parole deve stare in [0, 100]
    with pytest.raises(ValueError):
        MutationOperator(df_testo).replace_synonyms("frase", 10, percentuale_parole)


# TC-70 – Lasciare invariati i valori mancanti
def test_sinonimi_lasciano_invariati_i_valori_mancanti():
    df = pd.DataFrame({"t": ["good day", np.nan] * 5})
    dopo = MutationOperator(df).replace_synonyms("t", 100, 100)
    assert dopo["t"].isna().sum() == 5


# --- 7. Riepilogo stampato ---------------------------------------------------------

# TC-77 – Riepilogo a console
def test_riepilogo_indica_quante_righe_sono_cambiate(df_piccolo, capsys):
    MutationOperator(df_piccolo).scale_values("age", 20)
    assert "Modified 2 rows out of 10 total rows" in capsys.readouterr().out
