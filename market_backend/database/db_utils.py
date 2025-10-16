import os
from datetime import datetime

import pandas as pd
import yfinance as yf
from database.models import (Asset, Base, HistoricalPrice, IntervalEnum,
                             RealtimeTick)
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# --- URL de connexion à la BDD depuis docker-compose ---
DATABASE_URL = os.environ.get(
    "DATABASE_URL",
    "postgresql+psycopg2://user:password@localhost:5432/market"
)

# --- Moteur et session SQLAlchemy ---
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)

# --- Création des tables si elles n'existent pas ---
def init_db():
    Base.metadata.create_all(bind=engine)

# --- Insert ou update d'un asset ---
def insert_asset(ticker: str):
    session = SessionLocal()
    info = yf.Ticker(ticker).info
    asset = Asset(
        ticker=ticker,
        name=info.get("shortName"),
        exchange=info.get("exchange"),
        quote_type=info.get("quoteType"),
    )
    session.merge(asset)  # merge = insert ou update
    session.commit()
    session.close()

# --- Insert historique OHLC ---
def insert_historical(ticker: str, df: pd.DataFrame, interval: str):
    session = SessionLocal()
    asset = session.query(Asset).filter_by(ticker=ticker).first()
    if not asset:
        print(f"Asset {ticker} introuvable dans la base.")
        session.close()
        return

    # --- Gestion du MultiIndex de yfinance ---
    if isinstance(df.columns, pd.MultiIndex):
        # Cas yfinance classique : niveau 0 = type de prix, niveau 1 = ticker
        df.columns = [col[0].capitalize() for col in df.columns]  # Open, High, Low, Close, Volume
    else:
        df.columns = [col.capitalize() for col in df.columns]

    # --- Si la colonne datetime n’existe pas, on la recrée depuis l’index ---
    if "Datetime" not in df.columns and "Date" not in df.columns:
        df.reset_index(inplace=True)

    # --- Normaliser la colonne de date ---
    if "Date" in df.columns:
        df.rename(columns={"Date": "Datetime"}, inplace=True)

    df = df.dropna(subset=["Datetime"])

    inserted = 0
    for _, row in df.iterrows():
        try:
            open_ = float(row["Open"]) if pd.notna(row["Open"]) else 0.0
            high_ = float(row["High"]) if pd.notna(row["High"]) else 0.0
            low_ = float(row["Low"]) if pd.notna(row["Low"]) else 0.0
            close_ = float(row["Close"]) if pd.notna(row["Close"]) else 0.0
            volume_ = int(row["Volume"]) if pd.notna(row["Volume"]) else 0

            session.add(HistoricalPrice(
                asset_id=asset.id,
                datetime=pd.to_datetime(row["Datetime"]),
                open=open_,
                high=high_,
                low=low_,
                close=close_,
                volume=volume_,
                interval_type=IntervalEnum.day if interval == "1d" else IntervalEnum.minute
            ))
            inserted += 1
        except Exception as e:
            print(f"Erreur insertion pour {ticker} à {row.get('Datetime')}: {e}")
            session.rollback()

    session.commit()
    session.close()
    print(f"{inserted} lignes insérées pour {ticker} ({interval})")

# --- Insert tick temps réel ---
def insert_realtime_tick(msg: dict):
    session = SessionLocal()
    ticker = msg.get("id")
    asset = session.query(Asset).filter_by(ticker=ticker).first()
    if not asset:
        return
    dt = datetime.fromtimestamp(int(msg["time"]) / 1000)
    session.add(RealtimeTick(
        asset_id=asset.id,
        datetime=dt,
        price=msg.get("price"),
        change=msg.get("change"),
        change_percent=msg.get("change_percent"),
        day_volume=int(msg.get("day_volume", 0)),
        exchange=msg.get("exchange"),
        last_size=int(msg.get("last_size", 0)),
        market_hours=msg.get("market_hours"),
    ))
    session.commit()
    session.close()

