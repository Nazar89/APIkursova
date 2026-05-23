from fastapi import APIRouter, HTTPException, Request
import httpx

router = APIRouter(
    prefix="/api/v1",
    tags=["Random Data"]
)

RANDOM_SERVICE_URL = "http://127.0.0.1:8004/api/v1/random-data"


def check_auth(request: Request):
    if not request.session.get("user"):
        raise HTTPException(status_code=401, detail="Потрібно увійти в систему")


@router.get("/random-data")
async def get_random_data(request: Request):
    check_auth(request)

    async with httpx.AsyncClient(timeout=20.0) as client:
        response = await client.get(RANDOM_SERVICE_URL)

    if response.status_code != 200:
        raise HTTPException(status_code=502, detail="Random service unavailable")

    return response.json()