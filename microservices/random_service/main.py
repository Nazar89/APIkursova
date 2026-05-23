from fastapi import FastAPI
import random
from datetime import datetime

app = FastAPI(title="Random Microservice", version="1.0.0")

CONDITIONS = [
    "Сонячно",
    "Хмарно",
    "Дощ",
    "Легкий дощ",
    "Туман",
    "Гроза"
]

PLACES = [
    "Площа Ринок",
    "Оперний театр",
    "Високий Замок",
    "ЛНУ ім. Івана Франка",
    "Собор Святого Юра",
    "Личаківський цвинтар"
]


@app.get("/api/v1/random-data")
def get_random_data():
    temperature = round(random.uniform(-5, 32), 1)
    feels_like = round(temperature + random.uniform(-3, 3), 1)

    return {
        "source": "random-service",
        "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "city": "Lviv",
        "weather": {
            "temperature_c": temperature,
            "feels_like_c": feels_like,
            "condition": random.choice(CONDITIONS),
            "wind_speed_kmh": round(random.uniform(0, 25), 1)
        },
        "exchange_rates": {
            "USD": round(random.uniform(39, 43), 2),
            "EUR": round(random.uniform(42, 47), 2),
            "PLN": round(random.uniform(9, 11), 2)
        },
        "place": random.choice(PLACES)
    }