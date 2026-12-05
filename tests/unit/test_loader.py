"""Test di src/data/loader.py."""
import pandas as pd
import pytest

from data.loader import load_dataset


# TC-02 – Caricare un CSV valido
def test_carica_un_csv_valido(tmp_path, capsys):
    file = tmp_path / "prova.csv"
    file.write_text("a,b\n1,x\n2,y\n")
    df = load_dataset(str(file))
    pd.testing.assert_frame_equal(df, pd.DataFrame({"a": [1, 2], "b": ["x", "y"]}))
    assert "Dataset successfully loaded" in capsys.readouterr().out


# TC-03 – Segnalare un file inesistente
def test_file_inesistente_solleva_file_not_found(tmp_path):
    with pytest.raises(FileNotFoundError):
        load_dataset(str(tmp_path / "non_esiste.csv"))


# TC-04 – Segnalare un file non interpretabile
def test_file_vuoto_solleva_value_error(tmp_path):
    # pandas non riesce a leggerlo: il loader trasforma l'errore in ValueError.
    file = tmp_path / "vuoto.csv"
    file.write_text("")
    with pytest.raises(ValueError):
        load_dataset(str(file))
