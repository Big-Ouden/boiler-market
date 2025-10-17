import os
from pathlib import Path


def load_tickers() -> list[str]:
    """
    Charge la liste des tickers depuis un fichier texte (1 par ligne),
    en utilisant un chemin relatif au script appelant.
    Ignore les lignes vides et les commentaires commençant par #.
    """
    # Résolution absolue du chemin (au cas où le script est lancé ailleurs)
    path_str = os.getenv("TICKERS_FILE", "/app/tickers.txt")
    path = Path(path_str)

    if not path.exists():
        print(f"⚠️ Fichier {path} introuvable. Aucun ticker chargé.")
        return []

    with path.open("r") as f:
        tickers = [
            line.strip().upper()
            for line in f
            if line.strip() and not line.strip().startswith("#")
        ]
    print(f"✅ {len(tickers)} tickers chargés depuis {path}")
    return tickers


def load_tickers_dev() -> list[str]:
    """
    Charge la liste des tickers depuis un fichier texte (1 par ligne),
    en utilisant un chemin relatif au script appelant.
    Ignore les lignes vides et les commentaires commençant par #.
    """
    # Résolution absolue du chemin (au cas où le script est lancé ailleurs)
    path_str = os.getenv("TICKERS_FILE", "./tickers.txt")
    path = Path(path_str)

    if not path.exists():
        print(f"⚠️ Fichier {path} introuvable. Aucun ticker chargé.")
        return []

    with path.open("r") as f:
        tickers = [
            line.strip().upper()
            for line in f
            if line.strip() and not line.strip().startswith("#")
        ]
    print(f"✅ {len(tickers)} tickers chargés depuis {path}")
    return tickers
