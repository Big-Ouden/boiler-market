from fastapi import APIRouter
from fastapi.responses import ORJSONResponse
import json

# Création du router
router = APIRouter()

def optimised_json():
    yield '{"items":['
    first = True
    for i in range(1000000):  # Exemple : 1 million d'items
        if not first:
            yield ','
        else:
            first = False
        yield json.dumps({"index": i, "value": i*2})
    yield ']}'


# Endpoint GET simple   
@router.get("/sentiments/{subject}")
async def data(subject: str, response_class=ORJSONResponse):
    with open("data_normaliser/output.json", "r", encoding="utf-8") as f:
        data = json.load(f)
    return data