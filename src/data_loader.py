import json
from pathlib import Path


# Chemin vers la racine du projet
BASE_DIR = Path(__file__).resolve().parent.parent

# Chemin vers le dossier contenant les données
DATA_DIR = BASE_DIR / "data"

def load_json(filename: str):
    """Charge un fichier JSON depuis le dossier data."""

    file_path = DATA_DIR / filename

    with open(file_path, "r", encoding="utf-8") as file:
        data = json.load(file)

    return data