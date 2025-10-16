from fastapi import APIRouter, WebSocket, WebSocketDisconnect
import json
import asyncio
import os
from typing import List

router = APIRouter()
clients: List[WebSocket] = []

sent_keys = set()  # garde en mémoire les clés déjà envoyées
sent_data = {}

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
    global sent_data
    while True:
        if os.path.exists(file_path):
            try:
                with open(file_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
            except json.JSONDecodeError:
                await asyncio.sleep(0.5)
                continue

            if isinstance(data, dict):
                for key, item in data.items():
                    # si c'est nouveau ou mis à jour
                    if key not in sent_data or item != sent_data[key]:
                        disconnected = []
                        for client in clients:
                            try:
                                await client.send_json(item)
                            except Exception:
                                disconnected.append(client)
                        for d in disconnected:
                            clients.remove(d)

                        # mise à jour du snapshot
                        sent_data[key] = item

        await asyncio.sleep(0.5)