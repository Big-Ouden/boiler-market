import uvicorn
from fastapi import FastAPI
import api.settings as settings

app = FastAPI(title=settings.app_settings.APP_NAME)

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