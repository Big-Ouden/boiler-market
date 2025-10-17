import asyncio
from datetime import datetime, timedelta

from database.db_utils import SessionLocal
from database.models import Asset, HistoricalPrice, RealtimeTick
from fastapi import FastAPI, WebSocket
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="Market Data API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "*"
    ],  # Replace with your frontend URL
    
    allow_credentials=True,
    allow_methods=["*"],  # Allows all methods (GET, POST, etc.)
    allow_headers=["*"],  # Allows all headers
)

@app.get("/")
def root():
    return {"message": "Market backend API is running"}


@app.get("/assets")
def get_assets():
    session = SessionLocal()
    assets = session.query(Asset).all()
    session.close()
    return [
        {"ticker": a.ticker, "name": a.name, "exchange": a.exchange} for a in assets
    ]

@app.get("/historical/{ticker}")
def get_historical(ticker: str, days: int = 8):
    session = SessionLocal()
    since = datetime.now() - timedelta(days=days)
    asset = session.query(Asset).filter_by(ticker=ticker).first()
    if not asset:
        print("no Ticker found")
        return {"Error: Ticker not found"}
    prices = session.query(HistoricalPrice).filter(
        HistoricalPrice.asset_id == asset.id,
        #HistoricalPrice.datetime >= since
    ).all()
    session.close()
    return [
        {
            "datetime" : p.datetime,
            "open": p.open,
            "high" : p.high,
            "low": p.low,
            "close": p.close,
            "volume": p.volume
        } for p in prices 
    ]

@app.get("/realtime/{ticker}")
def get_realtime(ticker:str, last_minutes: int = 1):
    session = SessionLocal()
    since = datetime.now() - timedelta(minutes=last_minutes)
    ticks = session.query(RealtimeTick).filter(
        RealtimeTick.asset.has(ticker=ticker),
        RealtimeTick.datetime >= since
    ).order_by(RealtimeTick.datetime.asc()).all()
    if not ticks:
        return {"Ticks not found"}
    session.close()
    return [{
        "datetime" : t.datetime,
        "price": t.price,
        "volume": t.day_volume,
        "change": t.change,
        "change_percent": t.change_percent
        } for t in ticks 
    ]


@app.websocket("/ws/{ticker}")
async def websocket_realtime(websocket: WebSocket, ticker: str):
    await websocket.accept()
    session = SessionLocal()
    last_sent_time = None
    try:
        while True:
            since = datetime.now() - timedelta(seconds=30)
            query = session.query(RealtimeTick).filter(
                RealtimeTick.asset.has(ticker=ticker),
                RealtimeTick.datetime >= since
            ).order_by(RealtimeTick.datetime.asc())

            ticks = query.all()

            # Ne renvoyer que les ticks plus récents que le dernier envoyé
            new_ticks = [t for t in ticks if not last_sent_time or t.datetime > last_sent_time]

            for tick in new_ticks:
                await websocket.send_json({
                    "datetime": tick.datetime.isoformat(),
                    "price": tick.price,
                    "volume": tick.day_volume,
                    "change": tick.change,
                    "change_percent": tick.change_percent
                })
                last_sent_time = tick.datetime

            await asyncio.sleep(1)
    except Exception as e:
        print(f"⚠️ WebSocket {ticker} fermé : {e}")
    finally:
        session.close()



@app.get("/change/{ticker}")
def get_change_at_timestamp(ticker: str, timestamp: str):
    """
    Récupère le change (variation en %) pour un ticker à un timestamp donné.
    
    Args:
        ticker: Le symbole du ticker (ex: "AAPL")
        timestamp: Le timestamp au format ISO 8601 (ex: "2025-10-17T14:30:00")
                   ou timestamp Unix en millisecondes
    
    Returns:
        {
            "ticker": str,
            "datetime": str,
            "close": float,
            "prev_close": float,
            "change": float,
            "change_percent": float
        }
    """
    session = SessionLocal()
    
    try:
        # Convertir le timestamp en datetime
        try:
            # Essayer format ISO 8601
            target_datetime = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
        except ValueError:
            # Essayer timestamp Unix (millisecondes)
            try:
                target_datetime = datetime.fromtimestamp(int(timestamp) / 1000)
            except:
                raise HTTPException(
                    status_code=400,
                    detail="Format de timestamp invalide. Utilisez ISO 8601 ou timestamp Unix (ms)"
                )
        
        # Récupérer l'asset
        asset = session.query(Asset).filter_by(ticker=ticker).first()
        if not asset:
            raise HTTPException(status_code=404, detail=f"Ticker {ticker} introuvable")
        
        # Récupérer le prix à la date demandée (ou le plus proche)
        current_price = session.query(HistoricalPrice).filter(
            HistoricalPrice.asset_id == asset.id,
            HistoricalPrice.datetime <= target_datetime
        ).order_by(HistoricalPrice.datetime.desc()).first()
        
        if not current_price:
            raise HTTPException(
                status_code=404,
                detail=f"Aucune donnée trouvée pour {ticker} à cette date"
            )
        
        # Récupérer le prix précédent (jour/heure avant)
        prev_price = session.query(HistoricalPrice).filter(
            HistoricalPrice.asset_id == asset.id,
            HistoricalPrice.datetime < current_price.datetime
        ).order_by(HistoricalPrice.datetime.desc()).first()
        
        if not prev_price:
            # Pas de donnée précédente, change = 0
            return {
                "ticker": ticker,
                "datetime": current_price.datetime.isoformat(),
                "close": current_price.close,
                "prev_close": None,
                "change": 0.0,
                "change_percent": 0.0
            }
        
        # Calculer le change
        change = current_price.close - prev_price.close
        change_percent = (change / prev_price.close) * 100 if prev_price.close else 0.0
        
        return {
            "ticker": ticker,
            "datetime": current_price.datetime.isoformat(),
            "close": current_price.close,
            "prev_close": prev_price.close,
            "change": round(change, 2),
            "change_percent": round(change_percent, 2)
        }
        
    finally:
        session.close()

