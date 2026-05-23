import httpx


async def get_exchange_rates(client: httpx.AsyncClient):
    url = "https://bank.gov.ua/NBUStatService/v1/statdirectory/exchange?json"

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
        "source": "NBU",
        "base_currency": "UAH",
        "exchange_date": exchange_date,
        "rates": rates
    }