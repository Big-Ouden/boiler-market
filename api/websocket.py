from fastapi import APIRouter, WebSocket, WebSocketDisconnect
import json
import asyncio
import os
from typing import List

router = APIRouter()
clients: List[WebSocket] = []

sent_keys = set()  # garde en mémoire les clés déjà envoyées


last_file_content = None  # contenu brut du fichier


@router.websocket("/ws/comments")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    clients.append(websocket)
    try:
        while True:
            # Attend un peu pour ne pas spammer
            await asyncio.sleep(1)
    except WebSocketDisconnect:
        clients.remove(websocket)


async def broadcast_json_file(file_path: str):
    global sent_keys
    while True:
        if os.path.exists(file_path):
            try:
                with open(file_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
            except json.JSONDecodeError:
                await asyncio.sleep(0.5)
                continue

            if isinstance(data, dict):
                new_keys = set(data.keys()) - sent_keys  # détecte les nouvelles entrées
                for key in new_keys:
                    item = data[key]
                    disconnected = []
                    for client in clients:
                        try:
                            await client.send_json(item)  # envoie uniquement la nouvelle entrée
                        except Exception:
                            disconnected.append(client)
                    for d in disconnected:
                        clients.remove(d)
                    sent_keys.add(key)

        await asyncio.sleep(0.5)  # vérifie 2 fois par seconde