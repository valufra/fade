"""Test di src/utils/file_utils.py (solo create_feature_directory_structure, l'unica funzione usata)."""
import os

from utils.file_utils import create_feature_directory_structure


# TC-89 – Creare la cartella di una feature
def test_crea_la_cartella_della_feature(tmp_path):
    percorso = create_feature_directory_structure(str(tmp_path), "age", "20261129_120000")
    assert percorso == os.path.join(str(tmp_path), "feature_age_20261129_120000")
    assert os.path.isdir(percorso)


# TC-90 – Cartella già esistente
def test_chiamata_due_volte_non_da_errore(tmp_path):
    create_feature_directory_structure(str(tmp_path), "age", "ts")
    create_feature_directory_structure(str(tmp_path), "age", "ts")   # exist_ok=True
