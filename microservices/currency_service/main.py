from fastapi import FastAPI
import httpx

app = FastAPI(title="Currency Microservice", version="1.0.0")


@app.get("/api/v1/rates")
async def get_exchange_rates():
    url = "https://bank.gov.ua/NBUStatService/v1/statdirectory/exchange?json"

    async with httpx.AsyncClient(timeout=20.0) as client:
        response = await client.get(url)
        response.raise_for_status()
        data = response.json()

    needed = {"USD", "EUR", "PLN"}
    rates = {}
    exchange_date = None

    for item in data:
        code = item.get("cc")
        if exchange_date is None:
            exchange_date = item.get("exchangedate")

        if code in needed:
            rates[code] = {
                "name": item.get("txt"),
                "rate_uah": item.get("rate")
            }

    return {
        "source": "currency-service",
        "provider": "NBU",
        "base_currency": "UAH",
        "exchange_date": exchange_date,
        "rates": rates
    }