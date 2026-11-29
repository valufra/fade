"""Configurazione comune della test suite di partenza di FADE."""
import random

import numpy as np
import pandas as pd
import pytest

SEED = 42


@pytest.fixture(autouse=True)
def seed_fisso():
    """Fissa il seed di random e numpy prima di ogni test.

    Il codice originale non ha un seed: lo fissiamo dall'esterno per avere
    test ripetibili senza modificare src/.
    """
    random.seed(SEED)
    np.random.seed(SEED)


@pytest.fixture
def df_piccolo():
    """Dataset sintetico di 10 righe con una colonna per ogni tipo di feature."""
    return pd.DataFrame({
        "age":    [25, 32, 47, 51, 38, 29, 60, 44, 36, 53],              # numerica
        "sex":    ["M", "F", "F", "M", "M", "F", "M", "F", "M", "F"],    # categorica binaria
        "job":    ["a", "b", "c", "a", "b", "c", "a", "b", "c", "a"],    # categorica multi-classe
        "income": [1, 0, 0, 1, 1, 0, 1, 0, 1, 0],                        # target 0/1
    })
