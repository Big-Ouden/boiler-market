import uvicorn
from fastapi import FastAPI
from api.history import router as history_router  # importer ton router
import api.settings as settings
from api.websocket import router as ws_router, broadcast_json_file
import asyncio

from fastapi.middleware.cors import CORSMiddleware

process = None

app = FastAPI(title=settings.app_settings.APP_NAME)
app.include_router(history_router)
app.include_router(ws_router)

#Autoriser CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], 
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Démarrer le watcher du fichier JSON en background
@app.on_event("startup")
async def startup_event():
    asyncio.create_task(broadcast_json_file("scraper/posts.json"))
    asyncio.create_task(run_external_script())


async def run_external_script():
    process = await asyncio.create_subprocess_exec(
        "python3", "-u", "scraper/updater.py",
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE
    )

    # Lecture en continu des logs
    async for line in process.stdout:
        print("[UPDATER OUTPUT]:", line.decode().rstrip())

    # Lecture des erreurs à la fin (optionnel)
    stderr = await process.stderr.read()
    if stderr:
        print("[UPDATER ERROR]:", stderr.decode())


@app.on_event("shutdown")
async def shutdown_event():
    global process
    if process and process.returncode is None:
        print("🧹 Arrêt du processus updater...")
        process.terminate()
        try:
            await asyncio.wait_for(process.wait(), timeout=5)
        except asyncio.TimeoutError:
            process.kill()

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

