import json
import os
import time
from datetime import datetime

from kafka import KafkaProducer
from kafka.errors import KafkaTimeoutError, NoBrokersAvailable
from utils.utils import load_tickers
from yfinance import WebSocket

# --- Kafka Producer ---
KAFKA_SERVERS = "kafka:9092"
producer = KafkaProducer(
    bootstrap_servers=KAFKA_SERVERS,
    value_serializer=lambda v: json.dumps(v).encode("utf-8"),
    retries=3,
    max_in_flight_requests_per_connection=1,
)


def send_to_kafka(msg):
    """Envoie le message à Kafka avec retry en cas de problème."""
    retry_count = 0
    max_retries = 3

    while retry_count < max_retries:
        try:
            future = producer.send("realtime_ticks", msg)
            future.get(timeout=10)
            return True
        except (KafkaTimeoutError, NoBrokersAvailable) as e:
            retry_count += 1
            if retry_count < max_retries:
                print(
                    f"Kafka non disponible (tentative {retry_count}/{max_retries}), retry dans 5s... ({e})"
                )
                time.sleep(5)
            else:
                print(f"Echec d'envoi à Kafka après {max_retries} tentatives")
                return False


def handle_message(msg: dict):
    """
    Fonction appelée à chaque tick reçu depuis le WebSocket.
    Le message est publié sur le topic Kafka 'realtime_ticks'.
    """
    try:
        ticker = msg.get("id")
        price = msg.get("price")
        ts_str = msg.get("time")
        if not (ticker and price and ts_str):
            return
        if "id" not in msg:
            return
        timestamp = int(ts_str) / 1000  # convertir en secondes
        dt = datetime.fromtimestamp(timestamp)
        print(
            f"[{dt.strftime('%H:%M:%S')}] {ticker} \t| {price:.2f} € \t| Δ {msg.get('change_percent', 0):.2%}"
        )
        send_to_kafka(msg)
    except Exception as e:
        print(f"Erreur en envoyant le tick sur Kafka : {e}")


def start_realtime(tickers):
    """
    Démarre le WebSocket pour écouter les tickers en temps réel.
    Reconnecte automatiquement si le flux est coupé.
    """
    reconnect_delay = 5
    max_delay = 60

    while True:
        try:
            with WebSocket() as ws:
                ws.subscribe(tickers)
                print("Abonné au flux temps réel Yahoo Finance.")
                reconnect_delay = 5
                ws.listen(handle_message)
        except KeyboardInterrupt:
            print("Flux interrompu par l'utilisateur.")
            producer.flush()
            producer.close()
            break
        except Exception as e:
            error_msg = str(e)
            if "keepalive ping timeout" in error_msg or "timed out" in error_msg:
                print(f"Connexion perdue, retry dans {reconnect_delay}s...")
            else:
                print(
                    f"Erreur WebSocket : {error_msg}, retry dans {reconnect_delay}s..."
                )

            time.sleep(reconnect_delay)
            reconnect_delay = min(reconnect_delay * 1.5, max_delay)


if __name__ == "__main__":
    tickers = load_tickers()
    start_realtime(tickers)
