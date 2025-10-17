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
        HistoricalPrice.asset_id == asset.id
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
    try:
        while True:
            since = datetime.now() - timedelta(seconds=5)
            ticks = session.query(RealtimeTick).filter(
                RealtimeTick.asset.has(ticker=ticker),
                RealtimeTick.datetime >= since
            ).order_by(RealtimeTick.datetime.asc()).all()
            for tick in ticks:
                await websocket.send_json({
                    "datetime" : tick.datetime,
                    "price": tick.price,
                    "volume": tick.day_volume,
                    "change": tick.change,
                    "change_percent": tick.change_percent
                })
            await asyncio.sleep(1)
    except Exception:
        session.close()
