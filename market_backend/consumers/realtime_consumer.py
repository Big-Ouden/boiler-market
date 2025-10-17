# consumers/realtime_consumer.py
import json
import os
import sys
import time
from datetime import datetime
from pathlib import Path

# Ajouter le répertoire parent au PYTHONPATH
sys.path.insert(0, str(Path(__file__).parent.parent))

# Importez vos modèles
from database.models import Asset, RealtimeTick
from kafka import KafkaConsumer
from kafka.errors import KafkaError, NoBrokersAvailable
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

# --- Config ---
KAFKA_SERVERS = os.environ.get("KAFKA_BOOTSTRAP_SERVERS", "127.0.0.1:19092")
TOPIC = os.environ.get("KAFKA_TOPIC", "realtime_ticks")
DATABASE_URL = os.environ.get(
    "DATABASE_URL", "postgresql://user:password@127.0.0.1:5432/market"
)

# --- Connexion à PostgreSQL avec SQLAlchemy ---
def connect_db():
    while True:
        try:
            engine = create_engine(DATABASE_URL)
            Session = sessionmaker(bind=engine)
            session = Session()
            # Test de connexion
            session.execute(text("SELECT 1"))
            print("Connecté à PostgreSQL")
            return session, engine
        except Exception as e:
            print(f"Erreur DB, retry dans 5s... ({e})")
            time.sleep(5)

# --- Kafka Consumer ---
def create_consumer():
    while True:
        try:
            consumer = KafkaConsumer(
                TOPIC,
                bootstrap_servers=KAFKA_SERVERS,
                value_deserializer=lambda v: json.loads(v),
                auto_offset_reset="latest",
                enable_auto_commit=True,
                group_id="market_backend_group",
            )
            print(f"Connecté à Kafka sur topic '{TOPIC}'")
            return consumer
        except NoBrokersAvailable as e:
            print(f"Kafka non disponible, retry dans 5s... ({e})")
            time.sleep(5)

def get_or_create_asset(session, ticker):
    """Récupère ou crée un asset à partir de son ticker."""
    asset = session.query(Asset).filter_by(ticker=ticker).first()
    if not asset:
        asset = Asset(ticker=ticker)
        session.add(asset)
        session.commit()
        session.refresh(asset)
        print(f"Nouvel asset créé : {ticker} (id={asset.id})")
    return asset

def run_consumer():
    session, engine = connect_db()
    consumer = create_consumer()
    
    print("Consumer en écoute...")
    
    for message in consumer:
        tick = message.value
        print(f"Message reçu : {tick}")
        try:
            # Extraction des données
            ticker = tick.get("id")
            if not ticker:
                print("Pas de ticker dans le message, skip")
                continue
            
            # Conversion du timestamp
            ts = tick.get("time")
            if ts:
                dt = datetime.fromtimestamp(int(ts) / 1000)
            else:
                dt = datetime.now()
            
            print(f"Ticker: {ticker}, Prix: {tick.get('price')}, Datetime: {dt}")
            
            # Récupérer ou créer l'asset
            asset = get_or_create_asset(session, ticker)
            print(f"Asset trouvé/créé : {asset.id}")
            
            # Créer le tick
            realtime_tick = RealtimeTick(
                asset_id=asset.id,
                datetime=dt,
                price=tick.get("price"),
                change=tick.get("change"),
                change_percent=tick.get("change_percent"),
                day_volume=tick.get("dayVolume"),
                exchange=tick.get("exchange"),
                last_size=tick.get("lastSize"),
                market_hours=tick.get("marketHours")
            )
            
            session.add(realtime_tick)
            session.commit()
            
            print(f"Tick inséré avec succès : {ticker} | {tick.get('price')} | ID={realtime_tick.id}")
            
        except Exception as e:
            print(f"Erreur insertion DB : {e}")
            session.rollback()
            # Recréer la session en cas d'erreur grave
            if "connection" in str(e).lower():
                session.close()
                session, engine = connect_db()

if __name__ == "__main__":
    try:
        run_consumer()
    except KeyboardInterrupt:
        print("Consumer arrêté par l'utilisateur")
