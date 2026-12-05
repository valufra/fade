"""Test di src/utils/analysis_helpers.py (solo get_applicable_operators, l'unica funzione usata)."""
import pandas as pd
import pytest

from mutation.mutation_operator import MutationOperator
from utils.analysis_helpers import get_applicable_operators

OPERATORI_NUMERICI = ["increment_decrement_feature", "scale_values"]
OPERATORI_TESTUALI = ["category_flip", "replace_synonyms", "add_noise"]


# TC-50 – Operatori per una colonna numerica
def test_colonna_numerica_riceve_gli_operatori_numerici(df_piccolo):
    assert get_applicable_operators("age", df_piccolo) == OPERATORI_NUMERICI


# TC-51 – Operatori per una colonna testuale
def test_colonna_di_testo_riceve_gli_operatori_testuali(df_piccolo):
    assert get_applicable_operators("sex", df_piccolo) == OPERATORI_TESTUALI


# TC-52 – Operatori per una colonna booleana
def test_colonna_booleana_riceve_gli_operatori_numerici():
    # pandas considera i booleani numerici, ma gli operatori numerici poi li rifiutano
    # con ValueError: main.py cattura l'errore e la colonna non viene mai mutata.
    df = pd.DataFrame({"b": [True, False, True]})
    assert get_applicable_operators("b", df) == OPERATORI_NUMERICI


# TC-52 – Operatori per una colonna booleana
@pytest.mark.parametrize("operatore", OPERATORI_NUMERICI)
def test_colonna_booleana_rifiutata_dagli_operatori_numerici(operatore):
    # gli operatori associati rifiutano la colonna, che quindi non
    # viene mutata (limitazione A-05, accettata dal gruppo: PA-02 della Test Specification).
    df = pd.DataFrame({"b": [True, False, True]})
    with pytest.raises(ValueError):
        getattr(MutationOperator(df), operatore)("b")
