from fastapi import FastAPI, HTTPException
import httpx
from utils.weather_codes import WEATHER_CODES

app = FastAPI(title="Weather Microservice", version="1.0.0")


async def get_coordinates(client: httpx.AsyncClient, city: str):
    url = "https://geocoding-api.open-meteo.com/v1/search"
    params = {
        "name": city,
        "count": 1,
        "language": "uk",
        "format": "json"
    }

    response = await client.get(url, params=params)
    response.raise_for_status()
    data = response.json()

    results = data.get("results")
    if not results:
        raise HTTPException(status_code=404, detail=f"Місто '{city}' не знайдено")

    place = results[0]
    return {
        "name": place.get("name"),
        "country": place.get("country"),
        "latitude": place.get("latitude"),
        "longitude": place.get("longitude")
    }


@app.get("/api/v1/weather")
async def get_weather(city: str = "Lviv"):
    async with httpx.AsyncClient(timeout=20.0) as client:
        location = await get_coordinates(client, city)

        url = "https://api.open-meteo.com/v1/forecast"
        params = {
            "latitude": location["latitude"],
            "longitude": location["longitude"],
            "current": "temperature_2m,apparent_temperature,weather_code,wind_speed_10m,is_day",
            "timezone": "auto"
        }

        response = await client.get(url, params=params)
        response.raise_for_status()
        data = response.json()

    current = data.get("current", {})
    weather_code = current.get("weather_code")

    return {
        "source": "weather-service",
        "provider": "Open-Meteo",
        "city": location["name"],
        "country": location["country"],
        "latitude": location["latitude"],
        "longitude": location["longitude"],
        "time": current.get("time"),
        "timezone": data.get("timezone"),
        "temperature_c": current.get("temperature_2m"),
        "feels_like_c": current.get("apparent_temperature"),
        "wind_speed_kmh": current.get("wind_speed_10m"),
        "is_day": bool(current.get("is_day", 0)),
        "weather_code": weather_code,
        "condition": WEATHER_CODES.get(weather_code, "Невідомо")
    }