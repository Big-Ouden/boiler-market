import os
from datetime import datetime, timedelta

import yfinance as yf
from database.db_utils_dev import init_db, insert_asset, insert_historical
from sqlalchemy import create_engine, text
from utils.utils import load_tickers_dev

# --- Liste des tickers à initialiser ---
TICKERS = load_tickers_dev()

# --- URL de connexion (même que db_utils) ---
DATABASE_URL = os.environ.get(
    "DATABASE_URL", "postgresql+psycopg2://user:password@localhost:5432/market"
)

# --- Étape 1 : Création des tables ---
print("Création des tables si elles n'existent pas...")
init_db()

# --- Étape 2 : Insertion des assets ---
print("Insertion des tickers dans la table assets...")
for ticker in TICKERS:
    try:
        insert_asset(ticker)
        print(f"Asset {ticker} ajouté.")
    except Exception as e:
        print(f"Erreur pour {ticker} : {e}")

# --- Étape 3 : Téléchargement et insertion de l’historique ---
print("\nTéléchargement et insertion de l'historique (1 mois, interval 1d)...")
for ticker in TICKERS:
    try:
        days = 8.0
        begin = datetime.now() - timedelta(days=days)
        interval = "30m"
        df = yf.download(
            ticker,
            start=begin,
            end=datetime.now(),
            interval=interval,
            progress=False,
            auto_adjust=False,
        )
        # print(f"DF: {df}")

        if not df.empty:
            df.reset_index(inplace=True)
            insert_historical(ticker, df, interval=interval)
            print(f"Historique inséré pour {ticker} ({len(df)} lignes).")
        else:
            print(f"Aucun historique trouvé pour {ticker}.")
    except Exception as e:
        print(f"Erreur sur {ticker} : {e}")

print("\nBase de données initialisée avec succès !")

# --- Étape 4 : Vérification rapide ---
engine = create_engine(DATABASE_URL)
with engine.connect() as conn:
    result = conn.execute(text("SELECT COUNT(*) FROM historical_prices"))
    count = result.scalar()
    print(f"📦 {count} lignes dans la table historical_prices.")
