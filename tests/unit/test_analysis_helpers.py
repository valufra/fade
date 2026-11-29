"""Test di src/utils/analysis_helpers.py (solo get_applicable_operators, l'unica funzione usata)."""
import pandas as pd

from utils.analysis_helpers import get_applicable_operators

OPERATORI_NUMERICI = ["increment_decrement_feature", "scale_values"]
OPERATORI_TESTUALI = ["category_flip", "replace_synonyms", "add_noise"]


def test_colonna_numerica_riceve_gli_operatori_numerici(df_piccolo):
    assert get_applicable_operators("age", df_piccolo) == OPERATORI_NUMERICI


def test_colonna_di_testo_riceve_gli_operatori_testuali(df_piccolo):
    assert get_applicable_operators("sex", df_piccolo) == OPERATORI_TESTUALI


def test_colonna_booleana_riceve_gli_operatori_numerici():
    # pandas considera i booleani numerici, ma gli operatori numerici poi li rifiutano
    # con ValueError: main.py cattura l'errore e la colonna non viene mai mutata.
    df = pd.DataFrame({"b": [True, False, True]})
    assert get_applicable_operators("b", df) == OPERATORI_NUMERICI
