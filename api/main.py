import uvicorn
from fastapi import FastAPI
from api.history import router as history_router  # importer ton router
import api.settings as settings
from api.websocket import router as ws_router, broadcast_json_file
import asyncio

app = FastAPI(title=settings.app_settings.APP_NAME)
app.include_router(history_router)
app.include_router(ws_router)


# Démarrer le watcher du fichier JSON en background
@app.on_event("startup")
async def startup_event():
    asyncio.create_task(broadcast_json_file("scraper/posts.json"))


@app.get("/")
def root():
    return {"message": "Boiler Market is up and running 🚀"}

if __name__ == "__main__":
    uvicorn.run(
        "api.main:app",
        host=settings.app_settings.HOST,
        port=settings.app_settings.PORT,
        reload=settings.app_settings.RELOAD
    )

