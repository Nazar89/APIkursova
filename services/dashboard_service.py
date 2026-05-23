import asyncio
import httpx

WEATHER_SERVICE_URL = "http://127.0.0.1:8001/api/v1/weather"
CURRENCY_SERVICE_URL = "http://127.0.0.1:8002/api/v1/rates"


async def build_dashboard(city: str):
    async with httpx.AsyncClient(timeout=20.0) as client:
        weather_task = client.get(WEATHER_SERVICE_URL, params={"city": city})
        rates_task = client.get(CURRENCY_SERVICE_URL)

        weather_response, rates_response = await asyncio.gather(
            weather_task,
            rates_task,
            return_exceptions=True
        )

    data = {}
    errors = {}

    if isinstance(weather_response, Exception):
        data["weather"] = None
        errors["weather"] = str(weather_response)
    else:
        if weather_response.status_code == 200:
            data["weather"] = weather_response.json()
        else:
            data["weather"] = None
            errors["weather"] = f"Weather service error: {weather_response.status_code}"

    if isinstance(rates_response, Exception):
        data["exchange_rates"] = None
        errors["exchange_rates"] = str(rates_response)
    else:
        if rates_response.status_code == 200:
            data["exchange_rates"] = rates_response.json()
        else:
            data["exchange_rates"] = None
            errors["exchange_rates"] = f"Currency service error: {rates_response.status_code}"

    return {
        "gateway": "API Gateway",
        "requested_city": city,
        "data": data,
        "errors": errors
    }