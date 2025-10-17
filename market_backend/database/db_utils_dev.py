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
        df.columns = [col[0].capitalize() for col in df.columns]
    else:
        df.columns = [col.capitalize() for col in df.columns]

    # --- Normaliser la colonne datetime ---
    if "Date" in df.columns:
        df.rename(columns={"Date": "Datetime"}, inplace=True)
    elif "Datetime" not in df.columns:
        df.reset_index(inplace=True)

    df = df.dropna(subset=["Datetime"])

    inserted = 0
    for _, row in df.iterrows():
        dt = pd.to_datetime(row["Datetime"])
        # --- Vérifier si la ligne existe déjà ---
        exists = session.query(HistoricalPrice).filter_by(
            asset_id=asset.id,
            datetime=dt,
            interval_type=IntervalEnum.minute if interval == "1m" else IntervalEnum.day
        ).first()
        if exists:
            continue  # ignorer la ligne déjà présente

        try:
            session.add(HistoricalPrice(
                asset_id=asset.id,
                datetime=dt,
                open=float(row["Open"]),
                high=float(row["High"]),
                low=float(row["Low"]),
                close=float(row["Close"]),
                volume=int(row["Volume"]),
                interval_type=IntervalEnum.minute if interval == "1m" else IntervalEnum.day
            ))
            inserted += 1
        except Exception as e:
            print(f"Erreur insertion pour {ticker} à {row.get('Datetime')}: {e}")
            session.rollback()

    session.commit()
    session.close()
    print(f"{inserted} nouvelles lignes insérées pour {ticker} ({interval})")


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

