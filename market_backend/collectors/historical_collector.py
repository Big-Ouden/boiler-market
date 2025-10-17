import pandas as pd
import yfinance as yf
from database.db_utils import insert_asset, insert_historical
from utils.utils import load_tickers


def fetch_historical(ticker: str):
    """
    Récupère les données historiques 1d (dernier mois) et 1m (dernier 8 jours)
    et les insère dans la base.
    """
    # 1️⃣ Insérer ou mettre à jour l'asset
    insert_asset(ticker)

    # 2️⃣ Récupérer OHLC quotidien (1d) sur 1 mois
    df_daily = yf.download(ticker, period="1mo", interval="1d", auto_adjust=True)
    df_daily.reset_index(inplace=True)
    insert_historical(ticker, df_daily, interval="1d")

    # 3️⃣ Récupérer OHLC intraday (1m) sur 8 jours
    df_minute = yf.download(ticker, period="8d", interval="1m", auto_adjust=True)
    df_minute.reset_index(inplace=True)
    insert_historical(ticker, df_minute, interval="1m")


if __name__ == "__main__":
    tickers = load_tickers()
    for ticker in tickers:
        fetch_historical(ticker)
        print(f"Données historiques insérées pour {ticker}")
