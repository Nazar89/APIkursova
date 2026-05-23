from fastapi import APIRouter, HTTPException, Request
import httpx

router = APIRouter(
    prefix="/api/v1",
    tags=["Places"]
)

PLACES_SERVICE_URL = "http://127.0.0.1:8003/api/v1/places"
PLACES_SEARCH_URL = "http://127.0.0.1:8003/api/v1/search"


def check_auth(request: Request):
    if not request.session.get("user"):
        raise HTTPException(status_code=401, detail="Потрібно увійти в систему")


@router.get("/places")
async def get_places(request: Request):
    check_auth(request)

    async with httpx.AsyncClient(timeout=20.0) as client:
        response = await client.get(PLACES_SERVICE_URL)

    if response.status_code != 200:
        raise HTTPException(status_code=502, detail="Places service unavailable")

    return response.json()


@router.get("/place-search")
async def place_search(request: Request, q: str):
    check_auth(request)

    async with httpx.AsyncClient(timeout=20.0) as client:
        response = await client.get(PLACES_SEARCH_URL, params={"q": q})

    if response.status_code != 200:
        raise HTTPException(status_code=502, detail="Places service unavailable")

    return response.json()