# consumers/realtime_consumer.py
import json
import os
import time

import psycopg2
from kafka import KafkaConsumer
from kafka.errors import KafkaError, NoBrokersAvailable

# --- Config ---
KAFKA_SERVERS = os.environ.get("KAFKA_BOOTSTRAP_SERVERS", "127.0.0.1:19092")
TOPIC = os.environ.get("KAFKA_TOPIC", "realtime_ticks")
DATABASE_URL = os.environ.get(
    "DATABASE_URL", "postgresql://user:password@db:5432/market"
)


# --- Connexion à PostgreSQL ---
def connect_db():
    while True:
        try:
            conn = psycopg2.connect(DATABASE_URL)
            print("Connecté à PostgreSQL")
            return conn
        except psycopg2.OperationalError as e:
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


def run_consumer():
    conn = connect_db()
    cur = conn.cursor()
    consumer = create_consumer()

    print("Consumer en écoute...")
    for message in consumer:
        tick = message.value
        try:
            # Conversion du timestamp en secondes si nécessaire
            ts = int(tick.get("time", 0)) / 1000 if tick.get("time") else None

            cur.execute(
                """
                INSERT INTO ticks (symbol, price, timestamp, change, change_percent)
                VALUES (%s, %s, to_timestamp(%s), %s, %s)
                ON CONFLICT (symbol, timestamp) DO NOTHING
                """,
                (
                    tick.get("id"),
                    tick.get("price"),
                    ts,
                    tick.get("change", 0),
                    tick.get("change_percent", 0),
                ),
            )
            conn.commit()
            print(f"Tick inséré : {tick.get('id')} | {tick.get('price')}")
        except psycopg2.Error as e:
            print(f"Erreur insertion DB : {e}")
            conn.rollback()
        except KafkaError as e:
            print(f"Erreur Kafka : {e}")


if __name__ == "__main__":
    run_consumer()
