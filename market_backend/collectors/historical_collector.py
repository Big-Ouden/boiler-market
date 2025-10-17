import time

import pandas as pd
import yfinance as yf
from database.db_utils_dev import (Asset, HistoricalPrice, IntervalEnum,
                                   SessionLocal)
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.exc import IntegrityError
from utils.utils import load_tickers_dev


def insert_asset_resilient(ticker: str):
    """
    Insère un asset dans la DB si inexistant, sinon retourne l'asset existant.
    """
    session = SessionLocal()
    try:
        yf_info = yf.Ticker(ticker).info
    except Exception as e:
        print(f"⚠️ Erreur récupération info pour {ticker}: {e}")
        session.close()
        return None

    stmt = insert(Asset).values(
        ticker=ticker,
        name=yf_info.get("shortName"),
        exchange=yf_info.get("exchange"),
        quote_type=yf_info.get("quoteType")
    ).on_conflict_do_nothing(index_elements=["ticker"])

    try:
        session.execute(stmt)
        session.commit()
        asset = session.query(Asset).filter_by(ticker=ticker).first()
        print(f"✅ Asset {ticker} prêt dans la base.")
        return asset
    except Exception as e:
        print(f"❌ Erreur insertion asset {ticker}: {e}")
        session.rollback()
        return None
    finally:
        session.close()


def insert_historical_resilient(ticker: str, df: pd.DataFrame, interval: str):
    """
    Insère les historiques OHLC en évitant les doublons.
    """
    session = SessionLocal()
    asset = session.query(Asset).filter_by(ticker=ticker).first()
    if not asset:
        print(f"⚠️ Asset {ticker} introuvable dans la base.")
        session.close()
        return

    # Normalisation colonnes
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = [col[0].capitalize() for col in df.columns]
    else:
        df.columns = [col.capitalize() for col in df.columns]

    if "Date" in df.columns:
        df.rename(columns={"Date": "Datetime"}, inplace=True)
    elif "Datetime" not in df.columns:
        df.reset_index(inplace=True)

    df = df.dropna(subset=["Datetime"])

    inserted = 0
    for _, row in df.iterrows():
        # Vérifie si entrée existe déjà
        exists = session.query(HistoricalPrice).filter_by(
            asset_id=asset.id,
            datetime=pd.to_datetime(row["Datetime"]),
            interval_type=IntervalEnum.minute if interval == "1m" else IntervalEnum.day
        ).first()
        if exists:
            continue

        try:
            session.add(HistoricalPrice(
                asset_id=asset.id,
                datetime=pd.to_datetime(row["Datetime"]),
                open=float(row["Open"]),
                high=float(row["High"]),
                low=float(row["Low"]),
                close=float(row["Close"]),
                volume=int(row["Volume"]),
                interval_type=IntervalEnum.minute if interval == "1m" else IntervalEnum.day
            ))
            inserted += 1
        except Exception as e:
            print(f"❌ Erreur insertion historique {ticker} à {row.get('Datetime')}: {e}")
            session.rollback()

    session.commit()
    session.close()
    print(f"✅ {inserted} lignes insérées pour {ticker} ({interval})")


def fetch_historical(ticker: str):
    """
    Récupère et insère les historiques 1d et 1m pour un ticker.
    """
    asset = insert_asset_resilient(ticker)
    if not asset:
        print(f"⚠️ Asset {ticker} ignoré.")
        return

    # --- Historique quotidien 1d sur 1 mois ---
    try:
        df_daily = yf.download(ticker, period="1mo", interval="1d", auto_adjust=True)
        if not df_daily.empty:
            df_daily.reset_index(inplace=True)
            insert_historical_resilient(ticker, df_daily, interval="1d")
        else:
            print(f"⚠️ Pas de données quotidiennes pour {ticker}")
    except Exception as e:
        print(f"⚠️ Erreur récupération historique 1d pour {ticker}: {e}")

    # --- Historique intraday 1m sur 8 jours ---
    try:
        df_minute = yf.download(ticker, period="8d", interval="1m", auto_adjust=True)
        if not df_minute.empty:
            df_minute.reset_index(inplace=True)
            insert_historical_resilient(ticker, df_minute, interval="1m")
        else:
            print(f"⚠️ Pas de données intraday pour {ticker}")
    except Exception as e:
        print(f"⚠️ Erreur récupération historique 1m pour {ticker}: {e}")


if __name__ == "__main__":
    tickers = load_tickers_dev()
    for ticker in tickers:
        try:
            fetch_historical(ticker)
            # petite pause pour ne pas saturer yfinance
            time.sleep(1)
        except Exception as e:
            print(f"❌ Erreur globale pour {ticker}: {e}")

