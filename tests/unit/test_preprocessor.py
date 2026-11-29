"""Test di caratterizzazione di src/data/preprocessor.py.

Si testa solo la parte usata da main.py (clean_data_only e i metodi che chiama).
Il codice morto (one-hot encoding, fit/transform, ...) è escluso: verrà rimosso nella CR1.
"""
import numpy as np
import pandas as pd
import pytest

from data.preprocessor import DataPreprocessor


@pytest.fixture
def prep():
    return DataPreprocessor()


# --- 1. Configurazione (src/config/dataset_config.json) --------------------------

def test_carica_la_configurazione_dei_dataset(prep):
    assert set(prep.config) == {"default", "adult.csv", "bank.csv", "compas.csv", "diabetic.csv"}
    assert prep.config["adult.csv"]["ignore_features"] == ["fnlwgt", "education.num"]


def test_configurazione_mancante_usa_i_valori_di_default(monkeypatch, capsys):
    def open_che_fallisce(*args, **kwargs):
        raise FileNotFoundError("config assente")
    monkeypatch.setattr("builtins.open", open_che_fallisce)
    prep = DataPreprocessor()
    assert prep.config == {"default": {"ignore_features": []}}
    assert "Warning" in capsys.readouterr().out


# --- 2. drop_ignored_features --------------------------------------------------------

def test_senza_nome_dataset_non_toglie_nulla(prep, df_piccolo):
    assert prep.drop_ignored_features(df_piccolo, None) is df_piccolo


def test_toglie_le_feature_configurate_per_adult(prep):
    df = pd.DataFrame({"age": [30], "fnlwgt": [1], "education.num": [9]})
    risultato = prep.drop_ignored_features(df, "adult.csv")
    assert list(risultato.columns) == ["age"]
    assert prep.preprocessing_info["features_ignored"] == 2


def test_dataset_sconosciuto_usa_la_configurazione_default(prep, df_piccolo):
    risultato = prep.drop_ignored_features(df_piccolo, "sconosciuto.csv")
    pd.testing.assert_frame_equal(risultato, df_piccolo)


def test_feature_configurata_ma_assente_viene_ignorata(prep):
    df = pd.DataFrame({"age": [30], "fnlwgt": [1]})     # manca education.num
    assert list(prep.drop_ignored_features(df, "adult.csv").columns) == ["age"]


# --- 3. identify_feature_types ---------------------------------------------------------

@pytest.fixture
def df_tipi():
    return pd.DataFrame({
        "intero": [1, 2, 3],
        "reale": [1.5, 2.5, None],
        "testo": ["a", "b", "c"],
        "booleano": [True, False, True],
        "cat_bin": pd.Categorical(["x", "y", "x"]),
        "cat_nom": pd.Categorical(["x", "y", "z"]),
    })


def test_tipi_numerici(prep, df_tipi):
    tipi = prep.identify_feature_types(df_tipi)
    assert (tipi["intero"]["type"], tipi["intero"]["sub_type"]) == ("numeric", "integer")
    assert (tipi["reale"]["type"], tipi["reale"]["sub_type"]) == ("numeric", "float")
    assert tipi["reale"]["null_count"] == 1


def test_tipi_categorici(prep, df_tipi):
    tipi = prep.identify_feature_types(df_tipi)
    assert (tipi["cat_bin"]["type"], tipi["cat_bin"]["sub_type"]) == ("categorical", "binary")
    assert (tipi["cat_nom"]["type"], tipi["cat_nom"]["sub_type"]) == ("categorical", "nominal")
    assert tipi["cat_nom"]["unique_count"] == 3


def test_booleano_classificato_come_numerico(prep, df_tipi):
    # Il controllo "numerico" viene prima di quello "booleano": il ramo boolean non è mai raggiunto.
    assert prep.identify_feature_types(df_tipi)["booleano"]["type"] == "numeric"


@pytest.mark.bug_noto
@pytest.mark.xfail(strict=True, reason="con pandas 3 il dtype del testo è 'str', non 'object'")
def test_testo_classificato_come_categorico(prep, df_tipi):
    assert prep.identify_feature_types(df_tipi)["testo"]["type"] == "categorical"


# --- 4. handle_missing_values ------------------------------------------------------------

def test_punto_interrogativo_trattato_come_mancante(prep):
    df = pd.DataFrame({"a": ["x", "?", "y"], "b": [1, 2, 3]})
    assert prep.handle_missing_values(df)["b"].tolist() == [1, 3]


def test_righe_con_nan_eliminate(prep):
    df = pd.DataFrame({"a": [1.0, np.nan, 3.0], "b": ["x", "y", None]})
    assert prep.handle_missing_values(df)["a"].tolist() == [1.0]


def test_missing_handled_conta_le_celle_non_le_righe(prep):
    df = pd.DataFrame({"a": [1.0, np.nan], "b": [np.nan, "y"], "c": [np.nan, "z"]})
    df = pd.concat([df, pd.DataFrame({"a": [5.0], "b": ["k"], "c": ["w"]})], ignore_index=True)
    prep.handle_missing_values(df)
    assert prep.preprocessing_info["missing_handled"] == 3      # 3 celle, ma 2 righe eliminate


def test_colonna_numerica_con_punto_interrogativo_resta_testo(prep):
    df = pd.DataFrame({"n": ["1", "?", "3"]})      # come la legge read_csv
    risultato = prep.handle_missing_values(df)
    assert risultato["n"].tolist() == ["1", "3"]
    assert not pd.api.types.is_numeric_dtype(risultato["n"])


def test_senza_valori_mancanti_restituisce_una_copia_uguale(prep, df_piccolo):
    risultato = prep.handle_missing_values(df_piccolo)
    pd.testing.assert_frame_equal(risultato, df_piccolo)
    assert risultato is not df_piccolo
    assert prep.preprocessing_info["missing_handled"] == 0


def test_non_modifica_il_dataframe_originale(prep):
    df = pd.DataFrame({"a": ["x", "?"]})
    prep.handle_missing_values(df)
    assert df["a"].tolist() == ["x", "?"]


def test_tutte_le_righe_mancanti_solleva_value_error(prep):
    with pytest.raises(ValueError):
        prep.handle_missing_values(pd.DataFrame({"a": [np.nan, "?"]}))


def test_dataframe_vuoto_solleva_value_error(prep):
    with pytest.raises(ValueError):
        prep.handle_missing_values(pd.DataFrame())


def test_input_non_dataframe_solleva_type_error(prep):
    with pytest.raises(TypeError):
        prep.handle_missing_values([[1, 2]])


# --- 5. clean_data_only (l'unico metodo chiamato da main.py) ------------------------------

def test_pulizia_non_applica_il_one_hot_encoding(prep, df_piccolo):
    pulito, _ = prep.clean_data_only(df_piccolo, "sconosciuto.csv")
    assert list(pulito.columns) == list(df_piccolo.columns)


def test_pulizia_azzera_le_statistiche_a_ogni_chiamata(prep):
    sporco = pd.DataFrame({"a": [1.0, np.nan, 3.0]})
    prep.clean_data_only(sporco)
    _, info = prep.clean_data_only(pd.DataFrame({"a": [1.0, 2.0]}))
    assert info == {"features_ignored": 0, "missing_handled": 0, "categorical_encoded": 0}


def test_pulizia_rifiuta_input_non_dataframe(prep):
    with pytest.raises(TypeError):
        prep.clean_data_only("non un dataframe")


# --- 6. Dataset reali in data/: dimensioni prima e dopo la pulizia ---------------------------

@pytest.mark.parametrize("nome, forma_prima, forma_dopo", [
    ("adult.csv",    (32561, 15), (30162, 13)),    # tolte fnlwgt ed education.num
    ("bank.csv",     (11162, 17), (11162, 17)),    # nessun valore mancante
    ("compas.csv",   (18316, 12), (17432, 12)),
    ("diabetic.csv", (101766, 18), (16596, 18)),   # A1Cresult vuota nell'83% delle righe
])
def test_pulizia_dei_dataset_reali(prep, nome, forma_prima, forma_dopo, pytestconfig):
    grezzo = pd.read_csv(pytestconfig.rootpath / "data" / nome)
    assert grezzo.shape == forma_prima
    pulito, _ = prep.clean_data_only(grezzo, dataset_name=nome)
    assert pulito.shape == forma_dopo
    assert pulito.isna().sum().sum() == 0
    assert not (pulito == "?").any().any()
