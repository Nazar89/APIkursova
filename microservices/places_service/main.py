from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
import httpx

app = FastAPI(title="Places Microservice", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

PRESET_PLACES = [
    {
        "name": "Площа Ринок",
        "description": "Історичний центр Львова та одна з найвідоміших локацій міста.",
        "category": "Культура",
        "aliases": ["ринок", "площа", "центр львова"],
        "lat": 49.8419,
        "lng": 24.0315
    },
    {
        "name": "Оперний театр",
        "description": "Львівський національний академічний театр опери та балету.",
        "category": "Культура",
        "aliases": ["опера", "оперний", "театр", "театр опери", "опера львів"],
        "lat": 49.8442,
        "lng": 24.0266
    },
    {
        "name": "Високий Замок",
        "description": "Популярна оглядова точка з панорамою Львова.",
        "category": "Огляд",
        "aliases": ["замок", "високий", "оглядова точка", "панорама"],
        "lat": 49.8483,
        "lng": 24.0398
    },
    {
        "name": "ЛНУ ім. Івана Франка",
        "description": "Одна з головних університетських локацій Львова.",
        "category": "Освіта",
        "aliases": ["лну", "університет", "франка"],
        "lat": 49.8411,
        "lng": 24.0226
    },
    {
        "name": "Собор Святого Юра",
        "description": "Одна з найвизначніших сакральних пам’яток Львова.",
        "category": "Архітектура",
        "aliases": ["юра", "собор", "святий юр"],
        "lat": 49.8377,
        "lng": 24.0129
    },
    {
        "name": "Личаківський цвинтар",
        "description": "Відомий історико-меморіальний музей-заповідник.",
        "category": "Історія",
        "aliases": ["личаків", "цвинтар", "кладовище"],
        "lat": 49.8317,
        "lng": 24.0569
    }
]


def local_search(query: str):
    q = query.lower().strip()
    results = []

    for place in PRESET_PLACES:
        searchable_parts = [
            place["name"].lower(),
            place["description"].lower(),
            place["category"].lower(),
        ] + [alias.lower() for alias in place.get("aliases", [])]

        searchable_text = " ".join(searchable_parts)

        if q in searchable_text:
            results.append(place)

    return results


async def nominatim_search(query_text: str):
    url = "https://nominatim.openstreetmap.org/search"
    params = {
        "q": query_text,
        "format": "jsonv2",
        "limit": 8,
        "addressdetails": 1
    }
    headers = {
        "User-Agent": "InfoLvivCourseProject/1.0",
        "Accept-Language": "uk"
    }

    async with httpx.AsyncClient(timeout=20.0) as client:
        response = await client.get(url, params=params, headers=headers)
        response.raise_for_status()
        data = response.json()

    results = []
    for item in data:
        display_name = item.get("display_name", "")
        results.append({
            "name": display_name.split(",")[0],
            "description": display_name,
            "category": "Пошук",
            "lat": float(item["lat"]),
            "lng": float(item["lon"])
        })

    return results


@app.get("/api/v1/places")
def get_places():
    return {
        "source": "places-service",
        "provider": "internal",
        "city": "Lviv",
        "places": PRESET_PLACES
    }


@app.get("/api/v1/search")
async def search_places(q: str = Query(..., min_length=2)):
    query = q.strip()

    local_results = local_search(query)

    remote_results = []
    try:
        remote_results = await nominatim_search(f"{query}, Львів, Україна")
        if not remote_results:
            remote_results = await nominatim_search(query)
    except Exception:
        remote_results = []

    seen = set()
    merged = []

    for item in local_results + remote_results:
        key = (item["name"], round(item["lat"], 5), round(item["lng"], 5))
        if key not in seen:
            seen.add(key)
            merged.append(item)

    return {
        "source": "places-service",
        "provider": "mixed",
        "query": q,
        "results": merged
    }