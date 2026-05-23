from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from starlette.middleware.sessions import SessionMiddleware

from database import Base, engine
from routes.auth import router as auth_router
from routes.dashboard import router as dashboard_router
from routes.places import router as places_router
from routes.random_data import router as random_router

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="API Gateway для агрегації даних",
    description="Агрегація актуальної погоди та курсу валют через єдину точку входу",
    version="1.0.0"
)

app.add_middleware(
    SessionMiddleware,
    secret_key="super-secret-key-for-coursework",
    same_site="lax"
)

app.include_router(auth_router)
app.include_router(dashboard_router)
app.include_router(places_router)
app.include_router(random_router)


BASE_STYLE = """
<style>
    * {
        box-sizing: border-box;
    }

    body {
        margin: 0;
        font-family: Inter, Arial, sans-serif;
        background:
            radial-gradient(circle at top left, rgba(59,130,246,0.22), transparent 30%),
            linear-gradient(135deg, #081225, #10284b 45%, #0b1730 100%);
        color: white;
        min-height: 100vh;
        padding: 32px;
    }

    .container {
        max-width: 1200px;
        margin: 0 auto;
    }

    .top-user-bar {
        display: flex;
        justify-content: space-between;
        align-items: center;
        gap: 12px;
        margin-bottom: 24px;
        background: rgba(255,255,255,0.08);
        border: 1px solid rgba(255,255,255,0.08);
        border-radius: 18px;
        padding: 14px 18px;
        box-shadow: 0 10px 28px rgba(0,0,0,0.18);
    }

    .logout-link {
        text-decoration: none;
        color: white;
        background: rgba(239,68,68,0.20);
        padding: 10px 14px;
        border-radius: 12px;
        transition: 0.2s;
    }

    .logout-link:hover {
        background: rgba(239,68,68,0.28);
    }

    .menu-grid, .grid {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));
        gap: 18px;
        margin-bottom: 22px;
    }

    .card, .box, .status-box, .footer-box {
        background: linear-gradient(180deg, rgba(255,255,255,0.09), rgba(255,255,255,0.07));
        border: 1px solid rgba(255,255,255,0.08);
        border-radius: 24px;
        padding: 24px;
        box-shadow: 0 16px 36px rgba(0,0,0,0.24);
        transition: 0.22s ease;
    }

    .card:hover {
        transform: translateY(-4px);
        box-shadow: 0 22px 44px rgba(0,0,0,0.28);
    }

    .card h2 {
        margin: 0 0 12px 0;
        font-size: 30px;
    }

    .card p {
        margin: 0 0 20px 0;
        min-height: 96px;
        color: #dbeafe;
        line-height: 1.75;
        font-size: 16px;
    }

    .btn {
        display: inline-block;
        text-decoration: none;
        background: linear-gradient(135deg, #2563eb, #3b82f6);
        color: white;
        padding: 12px 18px;
        border-radius: 14px;
        font-size: 16px;
        border: none;
        cursor: pointer;
        transition: 0.2s;
    }

    .btn:hover {
        filter: brightness(1.05);
        transform: translateY(-1px);
    }

    .topbar {
        display: flex;
        gap: 12px;
        flex-wrap: wrap;
        margin-bottom: 22px;
    }

    .nav-btn {
        display: inline-block;
        text-decoration: none;
        color: white;
        background: rgba(255,255,255,0.08);
        border: 1px solid rgba(255,255,255,0.08);
        padding: 12px 18px;
        border-radius: 14px;
        cursor: pointer;
        transition: 0.2s;
    }

    .nav-btn:hover {
        background: rgba(255,255,255,0.12);
        transform: translateY(-1px);
    }

    .page-title {
        margin: 0 0 10px 0;
        font-size: 42px;
    }

    .subtitle {
        margin: 0;
        max-width: 860px;
        font-size: 18px;
        line-height: 1.75;
        color: #dbeafe;
    }

    .card-title {
        font-size: 13px;
        color: #93c5fd;
        text-transform: uppercase;
        margin-bottom: 10px;
        letter-spacing: 0.6px;
    }

    .card-value {
        font-size: 34px;
        font-weight: 700;
        margin-bottom: 10px;
    }

    .card-subtext {
        color: #dbeafe;
        line-height: 1.6;
    }

    .accent {
        color: #93c5fd;
    }

    .error {
        color: #fecaca;
    }

    .layout {
        display: grid;
        grid-template-columns: 340px 1fr;
        gap: 18px;
    }

    @media (max-width: 950px) {
        .layout {
            grid-template-columns: 1fr;
        }
    }
</style>
"""


def render_layout(title: str, user: dict, content: str, extra_head: str = "", extra_script: str = ""):
    return HTMLResponse(
        f"""
        <!DOCTYPE html>
        <html lang="uk">
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>{title}</title>
            {BASE_STYLE}
            {extra_head}
        </head>
        <body>
            <div class="container">
                <div class="top-user-bar">
                    <div>Увійшли як: <strong>{user["username"]}</strong></div>
                    <a class="logout-link" href="/logout">Вийти</a>
                </div>
                {content}
            </div>
            {extra_script}
        </body>
        </html>
        """
    )


def require_user(request: Request):
    return request.session.get("user")


@app.get("/", response_class=HTMLResponse)
def home(request: Request):
    user = require_user(request)
    if not user:
        return RedirectResponse(url="/login", status_code=303)

    content = """
    <section class="menu-grid">
        <div class="card">
            <h2>🌤 Погода</h2>
            <p>
                Перегляд актуальної погоди у Львові:
                температура, стан неба, відчувається як і швидкість вітру.
            </p>
            <a class="btn" href="/weather">Відкрити сторінку</a>
        </div>

        <div class="card">
            <h2>💱 Валюта</h2>
            <p>
                Перегляд актуальних курсів валют НБУ:
                USD, EUR та PLN з датою оновлення.
            </p>
            <a class="btn" href="/currency">Відкрити сторінку</a>
        </div>

        <div class="card">
            <h2>🗺 Карта Львова</h2>
            <p>
                Реальна інтерактивна карта Львова
                з мітками важливих міських локацій.
            </p>
            <a class="btn" href="/map">Відкрити сторінку</a>
        </div>

        <div class="card">
            <h2>🎲 Random Data</h2>
            <p>
                Тестові випадкові дані для демонстрації роботи окремого мікросервісу.
            </p>
            <a class="btn" href="/random">Відкрити сторінку</a>
        </div>
    </section>
    """
    return render_layout("API Gateway", user, content)


@app.get("/weather", response_class=HTMLResponse)
def weather_page(request: Request):
    user = require_user(request)
    if not user:
        return RedirectResponse(url="/login", status_code=303)

    content = """
    <div class="topbar">
        <a class="nav-btn" href="/">← Головне меню</a>
        <a class="nav-btn" href="/currency">💱 Валюта</a>
        <a class="nav-btn" href="/map">🗺 Карта</a>
        <button class="nav-btn" onclick="loadWeather()">↻ Оновити</button>
    </div>

    <div class="box" style="margin-bottom: 18px;">
        <h1 class="page-title">Погода у Львові</h1>
        <p class="subtitle">Сторінка показує актуальні погодні дані, отримані через API Gateway.</p>
    </div>

    <div class="status-box" id="status">Завантаження погодних даних...</div>

    <div class="grid">
        <div class="card">
            <div class="card-title">Місто</div>
            <div class="card-value" id="city">—</div>
            <div class="card-subtext" id="country">—</div>
        </div>

        <div class="card">
            <div class="card-title">Температура</div>
            <div class="card-value" id="temperature">—</div>
            <div class="card-subtext" id="condition">—</div>
        </div>

        <div class="card">
            <div class="card-title">Відчувається як</div>
            <div class="card-value" id="feels_like">—</div>
            <div class="card-subtext" id="wind">—</div>
        </div>

        <div class="card">
            <div class="card-title">День / Ніч</div>
            <div class="card-value" id="is_day">—</div>
            <div class="card-subtext">Стан освітлення у місті</div>
        </div>
    </div>

    <div class="footer-box">
        <div><strong>Час оновлення:</strong> <span class="accent" id="updated_time">—</span></div>
        <div><strong>Часовий пояс:</strong> <span class="accent" id="timezone">—</span></div>
    </div>

    <script>
        async function loadWeather() {
            const status = document.getElementById("status");
            status.textContent = "Оновлення погодних даних...";
            status.classList.remove("error");

            try {
                const response = await fetch("/api/v1/dashboard?city=Lviv");
                const data = await response.json();
                const weather = data.data.weather;

                document.getElementById("city").textContent = weather.city;
                document.getElementById("country").textContent = weather.country;
                document.getElementById("temperature").textContent = Number(weather.temperature_c).toFixed(1) + "°C";
                document.getElementById("condition").textContent = weather.condition;
                document.getElementById("feels_like").textContent = Number(weather.feels_like_c).toFixed(1) + "°C";
                document.getElementById("wind").textContent = "Вітер: " + weather.wind_speed_kmh + " км/год";
                document.getElementById("is_day").textContent = weather.is_day ? "День" : "Ніч";
                document.getElementById("updated_time").textContent = weather.time;
                document.getElementById("timezone").textContent = weather.timezone;
                status.textContent = "Погодні дані успішно завантажено.";
            } catch (error) {
                status.textContent = "Помилка при завантаженні погоди.";
                status.classList.add("error");
            }
        }

        loadWeather();
    </script>
    """
    return render_layout("Погода Львів", user, content)


@app.get("/currency", response_class=HTMLResponse)
def currency_page(request: Request):
    user = require_user(request)
    if not user:
        return RedirectResponse(url="/login", status_code=303)

    content = """
    <div class="topbar">
        <a class="nav-btn" href="/">← Головне меню</a>
        <a class="nav-btn" href="/weather">🌤 Погода</a>
        <a class="nav-btn" href="/map">🗺 Карта</a>
        <button class="nav-btn" onclick="loadCurrency()">↻ Оновити</button>
    </div>

    <div class="box" style="margin-bottom: 18px;">
        <h1 class="page-title">Курс валют</h1>
        <p class="subtitle">Сторінка показує актуальні курси валют НБУ, отримані через API Gateway.</p>
    </div>

    <div class="status-box" id="status">Завантаження валютних даних...</div>

    <div class="grid">
        <div class="card">
            <div class="card-title">USD</div>
            <div class="card-value" id="usd">—</div>
            <div class="card-subtext">грн за 1 долар США</div>
        </div>

        <div class="card">
            <div class="card-title">EUR</div>
            <div class="card-value" id="eur">—</div>
            <div class="card-subtext">грн за 1 євро</div>
        </div>

        <div class="card">
            <div class="card-title">PLN</div>
            <div class="card-value" id="pln">—</div>
            <div class="card-subtext">грн за 1 польський злотий</div>
        </div>
    </div>

    <div class="footer-box">
        <div><strong>Дата курсу:</strong> <span class="accent" id="rate_date">—</span></div>
        <div><strong>Джерело:</strong> <span class="accent">НБУ</span></div>
    </div>

    <script>
        async function loadCurrency() {
            const status = document.getElementById("status");
            status.textContent = "Оновлення курсу валют...";
            status.classList.remove("error");

            try {
                const response = await fetch("/api/v1/dashboard?city=Lviv");
                const data = await response.json();
                const rates = data.data.exchange_rates.rates;

                document.getElementById("usd").textContent = Number(rates.USD.rate_uah).toFixed(2);
                document.getElementById("eur").textContent = Number(rates.EUR.rate_uah).toFixed(2);
                document.getElementById("pln").textContent = Number(rates.PLN.rate_uah).toFixed(2);
                document.getElementById("rate_date").textContent = data.data.exchange_rates.exchange_date;
                status.textContent = "Курс валют успішно завантажено.";
            } catch (error) {
                status.textContent = "Помилка при завантаженні курсу валют.";
                status.classList.add("error");
            }
        }

        loadCurrency();
    </script>
    """
    return render_layout("Курс валют", user, content)


@app.get("/map", response_class=HTMLResponse)
def map_page(request: Request):
    user = require_user(request)
    if not user:
        return RedirectResponse(url="/login", status_code=303)

    extra_head = """
    <link
        rel="stylesheet"
        href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css"
    />
    <style>
        .map-layout {
            display: grid;
            grid-template-columns: 330px 1fr;
            gap: 18px;
        }

        .sidebar {
            background: linear-gradient(180deg, rgba(255,255,255,0.09), rgba(255,255,255,0.07));
            border: 1px solid rgba(255,255,255,0.08);
            border-radius: 24px;
            padding: 20px;
            box-shadow: 0 16px 36px rgba(0,0,0,0.24);
            height: 700px;
            overflow-y: auto;
        }

        .sidebar h1 {
            margin: 0 0 10px 0;
            font-size: 34px;
        }

        .sidebar p {
            color: #dbeafe;
            line-height: 1.7;
            margin-top: 0;
        }

        .search-box {
            width: 100%;
            padding: 12px 14px;
            border-radius: 14px;
            border: none;
            margin-bottom: 14px;
            font-size: 15px;
        }

        .place-item {
            background: rgba(255,255,255,0.06);
            border-radius: 16px;
            padding: 14px;
            margin-top: 12px;
            color: #dbeafe;
            cursor: pointer;
            transition: 0.2s;
        }

        .place-item:hover {
            background: rgba(255,255,255,0.12);
            transform: translateY(-1px);
        }

        .place-title {
            font-weight: 700;
            margin-bottom: 6px;
            color: white;
        }

        .place-category {
            display: inline-block;
            margin-top: 8px;
            padding: 4px 10px;
            border-radius: 999px;
            background: rgba(59,130,246,0.18);
            color: #bfdbfe;
            font-size: 12px;
        }

        .map-box {
            background: linear-gradient(180deg, rgba(255,255,255,0.09), rgba(255,255,255,0.07));
            border: 1px solid rgba(255,255,255,0.08);
            border-radius: 24px;
            padding: 14px;
            box-shadow: 0 16px 36px rgba(0,0,0,0.24);
        }

        #map {
            width: 100%;
            height: 670px;
            border-radius: 18px;
            overflow: hidden;
        }

        .search-status {
            color: #cbd5e1;
            font-size: 14px;
            margin-bottom: 10px;
        }

        @media (max-width: 980px) {
            .map-layout {
                grid-template-columns: 1fr;
            }

            .sidebar {
                height: auto;
            }

            #map {
                height: 500px;
            }
        }
    </style>
    """

    content = """
    <div class="topbar">
        <a class="nav-btn" href="/">← Головне меню</a>
        <a class="nav-btn" href="/weather">🌤 Погода</a>
        <a class="nav-btn" href="/currency">💱 Валюта</a>
    </div>

    <div class="map-layout">
        <div class="sidebar">
            <h1>Карта Львова</h1>
            <p>Пошук місць і перегляд важливих локацій міста.</p>

            <input
                type="text"
                id="place-search"
                class="search-box"
                placeholder="Пошук локації..."
                oninput="handleSearch()"
            >

            <div class="search-status" id="search-status">Завантаження локацій...</div>

            <div id="places-list"></div>
        </div>

        <div class="map-box">
            <div id="map"></div>
        </div>
    </div>
    """

    extra_script = """
    <script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
    <script>
        const map = L.map('map').setView([49.8397, 24.0297], 13);

        L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
            attribution: '&copy; OpenStreetMap contributors'
        }).addTo(map);

        let presetPlaces = [];
        let presetMarkers = [];
        let tempSearchMarker = null;

        function clearPresetMarkers() {
            presetMarkers.forEach(marker => map.removeLayer(marker));
            presetMarkers = [];
        }

        function clearSearchMarker() {
            if (tempSearchMarker) {
                map.removeLayer(tempSearchMarker);
                tempSearchMarker = null;
            }
        }

        function addPresetMarkers(places) {
            clearPresetMarkers();

            places.forEach(place => {
                const marker = L.marker([place.lat, place.lng]).addTo(map);
                marker.bindPopup(`<b>${place.name}</b><br>${place.description}`);
                place._marker = marker;
                presetMarkers.push(marker);
            });
        }

        function renderPlaces(list, mode = "preset") {
            const container = document.getElementById("places-list");
            container.innerHTML = "";

            if (!list || list.length === 0) {
                container.innerHTML = '<div class="place-item">Нічого не знайдено.</div>';
                return;
            }

            list.forEach(place => {
                const item = document.createElement("div");
                item.className = "place-item";
                item.innerHTML = `
                    <div class="place-title">${place.name}</div>
                    <div>${place.description}</div>
                    <div class="place-category">${place.category || "Локація"}</div>
                `;
                item.onclick = () => focusPlace(place, mode);
                container.appendChild(item);
            });
        }

        function focusPlace(place, mode = "preset") {
            map.setView([place.lat, place.lng], 16);

            if (mode === "preset" && place._marker) {
                place._marker.openPopup();
                return;
            }

            clearSearchMarker();
            tempSearchMarker = L.marker([place.lat, place.lng]).addTo(map);
            tempSearchMarker.bindPopup(`<b>${place.name}</b><br>${place.description}`).openPopup();
        }

        async function loadPresetPlaces() {
            const status = document.getElementById("search-status");
            status.textContent = "Завантаження локацій...";

            try {
                const response = await fetch("/api/v1/places");
                const data = await response.json();

                presetPlaces = data.places || [];
                addPresetMarkers(presetPlaces);
                renderPlaces(presetPlaces, "preset");
                status.textContent = "Локації Львова завантажено.";
            } catch (error) {
                status.textContent = "Помилка при завантаженні локацій.";
            }
        }

        async function handleSearch() {
            const query = document.getElementById("place-search").value.trim();
            const status = document.getElementById("search-status");

            clearSearchMarker();

            if (!query) {
                renderPlaces(presetPlaces, "preset");
                status.textContent = "Локації Львова завантажено.";
                return;
            }

            if (query.length < 2) {
                const filtered = presetPlaces.filter(place =>
                    place.name.toLowerCase().includes(query.toLowerCase()) ||
                    place.description.toLowerCase().includes(query.toLowerCase())
                );
                renderPlaces(filtered, "preset");
                status.textContent = "Локальний пошук по збережених локаціях.";
                return;
            }

            status.textContent = "Пошук місць...";

            try {
                const response = await fetch("/api/v1/place-search?q=" + encodeURIComponent(query));
                const data = await response.json();
                const results = data.results || [];
                renderPlaces(results, "search");
                status.textContent = results.length ? "Показано результати пошуку." : "Нічого не знайдено.";
            } catch (error) {
                status.textContent = "Помилка під час пошуку.";
            }
        }

        loadPresetPlaces();
    </script>
    """

    return render_layout("Карта Львова", user, content, extra_head=extra_head, extra_script=extra_script)


@app.get("/random", response_class=HTMLResponse)
def random_page(request: Request):
    user = require_user(request)
    if not user:
        return RedirectResponse(url="/login", status_code=303)

    content = """
    <div class="topbar">
        <a class="nav-btn" href="/">← Головне меню</a>
        <button class="nav-btn" onclick="loadRandom()">↻ Оновити</button>
    </div>

    <div class="box" style="margin-bottom: 18px;">
        <h1 class="page-title">Random Data</h1>
        <p class="subtitle">Сторінка показує випадкові тестові дані з окремого мікросервісу.</p>
    </div>

    <div class="status-box" id="status">Завантаження випадкових даних...</div>

    <div class="grid">
        <div class="card">
            <div class="card-title">Місто</div>
            <div class="card-value" id="city">—</div>
            <div class="card-subtext" id="place">—</div>
        </div>

        <div class="card">
            <div class="card-title">Погода</div>
            <div class="card-value" id="temperature">—</div>
            <div class="card-subtext" id="condition">—</div>
        </div>

        <div class="card">
            <div class="card-title">USD / EUR / PLN</div>
            <div class="card-value" id="rates">—</div>
            <div class="card-subtext" id="generated_at">—</div>
        </div>
    </div>

    <script>
        async function loadRandom() {
            const status = document.getElementById("status");
            status.textContent = "Оновлення випадкових даних...";
            status.classList.remove("error");

            try {
                const response = await fetch("/api/v1/random-data");
                const data = await response.json();

                document.getElementById("city").textContent = data.city;
                document.getElementById("place").textContent = "Локація: " + data.place;
                document.getElementById("temperature").textContent = data.weather.temperature_c + "°C";
                document.getElementById("condition").textContent =
                    data.weather.condition + ", вітер " + data.weather.wind_speed_kmh + " км/год";
                document.getElementById("rates").textContent =
                    "USD " + data.exchange_rates.USD +
                    " | EUR " + data.exchange_rates.EUR +
                    " | PLN " + data.exchange_rates.PLN;
                document.getElementById("generated_at").textContent =
                    "Згенеровано: " + data.generated_at;

                status.textContent = "Випадкові дані успішно завантажено.";
            } catch (error) {
                status.textContent = "Помилка при завантаженні випадкових даних.";
                status.classList.add("error");
            }
        }

        loadRandom();
    </script>
    """
    return render_layout("Random Data", user, content)