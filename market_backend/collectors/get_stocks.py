import os
from datetime import datetime, timedelta

import pandas as pd
import yfinance as yf

# ---
OUTPUT_DIR = "output"
TICKERS = ["TSLA", "GLE.PA"]
# ---


def get_last_month_data(ticker):
    data = yf.download(ticker, period="1mo", interval="1d", progress=False)
    data.to_csv(f"{OUTPUT_DIR}/{ticker}_stock_history.csv")
    return data


def get_last_8_days_data(ticker):
    data = yf.download(ticker, period="8d", interval="1m")
    data.reset_index(inplace=True)
    data.to_csv(f"{OUTPUT_DIR}/{ticker}_stock_history.csv")
    return data


def handle_message(msg):
    """
    Traite un message WebSocket de type :
    {
        'id': 'GLE.PA',
        'price': 55.24,
        'time': '1760607661000',
        'exchange': 'PAR',
        'quote_type': 8,
        'market_hours': 1,
        'change_percent': -0.57595336,
        'day_volume': '251147',
        'change': -0.3199997,
        'last_size': '153',
        'price_hint': '2'
    }
    """
    try:
        ticker = msg.get("id")
        price = msg.get("price")
        ts_str = msg.get("time")
        if not (ticker and price and ts_str):
            return  # message incomplet, on ignore

        timestamp = int(ts_str) / 1000  # convertir en secondes
        dt = datetime.fromtimestamp(timestamp)

        df = pd.DataFrame(
            [
                {
                    "Datetime": dt,
                    "Ticker": ticker,
                    "Price": price,
                    "Change": msg.get("change"),
                    "ChangePercent": msg.get("change_percent"),
                    "Volume": msg.get("day_volume"),
                    "LastSize": msg.get("last_size"),
                    "Exchange": msg.get("exchange"),
                    "MarketHours": msg.get("market_hours"),
                    "QuoteType": msg.get("quote_type"),
                }
            ]
        )

        filepath = f"{OUTPUT_DIR}/{ticker}_realtime.csv"
        df.to_csv(filepath, mode="a", header=not os.path.exists(filepath), index=False)

        print(
            f"[{dt.strftime('%H:%M:%S')}] {ticker} \t| {price:.2f} € \t| Δ {msg.get('change_percent', 0):.2%}"
        )

    except Exception as e:
        print(f"Erreur dans handle_message : {e}")


def start_realtime(tickers):
    # Connexion WebSocket pour le ticker choisi
    try:
        with yf.WebSocket() as ws:
            ws.subscribe(tickers)
            print("Abonné au flux temps réel Yahoo Finance.")
            ws.listen(handle_message)
    except KeyboardInterrupt:
        print("Flux interrompu par l'utilisateur.")
    except Exception as e:
        print(f"Erreur WebSocket : {e}")


if __name__ == "__main__":
    # TICKERS = ["AAPL", "MSFT", "TSLA"]

    # --- Étape 1 : Récupérer les historiques ---
    for t in TICKERS:
        get_last_month_data(t)
        get_last_8_days_data(t)

    # --- Étape 2 : Démarrer la collecte temps réel ---
    start_realtime(TICKERS)
