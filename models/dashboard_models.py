from typing import Dict, Optional
from pydantic import BaseModel


class WeatherModel(BaseModel):
    source: str
    city: str
    country: str
    latitude: float
    longitude: float
    time: str
    timezone: str
    temperature_c: float
    feels_like_c: float
    wind_speed_kmh: float
    is_day: bool
    weather_code: int
    condition: str


class CurrencyRateModel(BaseModel):
    name: str
    rate_uah: float


class ExchangeRatesModel(BaseModel):
    source: str
    base_currency: str
    exchange_date: str
    rates: Dict[str, CurrencyRateModel]


class DashboardDataModel(BaseModel):
    weather: Optional[WeatherModel] = None
    exchange_rates: Optional[ExchangeRatesModel] = None


class DashboardResponseModel(BaseModel):
    gateway: str
    requested_city: str
    data: DashboardDataModel
    errors: Dict[str, str]