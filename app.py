"""
flightsearch — веб-сервис поиска самого дешёвого перелёта.

Находит минимальную цену билета между двумя городами в заданном
пользователем промежутке дат. Данные берутся у агрегатора Travelpayouts /
Aviasales, который сам сканирует сотни агентств и авиакомпаний — то есть
"все источники" покрываются через один API, а не ручным парсингом каждого
сайта (что технически нереально и против правил этих сайтов).

Запуск:
    python app.py
Потом открыть http://127.0.0.1:8000

Без токена сервис работает в ДЕМО-режиме (реалистичные сгенерированные
цены), чтобы можно было сразу увидеть интерфейс. Реальные цены включаются,
как только в .env появляется TRAVELPAYOUTS_TOKEN.
"""

from __future__ import annotations

import json
import discovery
import os
import random
import threading
import time
import urllib.parse
import urllib.request
from datetime import date, datetime, timedelta
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

# --- Конфигурация -----------------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"
HOST = os.environ.get("FLIGHTSEARCH_HOST", "127.0.0.1")
PORT = int(os.environ.get("FLIGHTSEARCH_PORT", "8000"))


# Токен Travelpayouts (бесплатная регистрация: https://www.travelpayouts.com/).
# Читаем из .env (простой парсер, без внешних зависимостей) и из окружения.
def _load_env() -> None:
    env_path = BASE_DIR / ".env"
    if not env_path.exists():
        return
    for line in env_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        os.environ.setdefault(key.strip(), value.strip())


_load_env()
TOKEN = os.environ.get("TRAVELPAYOUTS_TOKEN", "").strip()
MARKER = os.environ.get("TRAVELPAYOUTS_MARKER", "").strip()  # партнёрский id (необяз.)
CURRENCY = os.environ.get("FLIGHTSEARCH_CURRENCY", "eur").strip().lower()
HTTP_TIMEOUT = 15

SUPPORTED_LOCALES = ("ru", "en", "de", "uk")
SUPPORTED_CURRENCIES = ("eur", "usd", "rub", "uah", "gbp", "pln")
MAX_PASSENGERS = 9
# Каждый месяц диапазона — отдельный запрос к API. Для «туда-обратно» это
# произведение месяцев вылета и возврата, поэтому счёт ограничен.
MAX_API_CALLS = 16

# Время жизни кэша ответов API, секунды. 0 — кэш выключен.
CACHE_TTL = int(os.environ.get("FLIGHTSEARCH_CACHE_TTL", "1800"))
CACHE_MAXSIZE = 512


class TTLCache:
    """Потокобезопасный кэш с истечением по времени.

    Цены у агрегатора всё равно кэшированные, так что повторный запрос тем же
    маршрутом ничего не даёт, кроме расхода лимитов бесплатного тарифа.
    """

    def __init__(self, ttl: int, maxsize: int):
        self.ttl = ttl
        self.maxsize = maxsize
        self._data: dict[str, tuple[float, object]] = {}
        self._lock = threading.Lock()

    def get(self, key: str):
        if self.ttl <= 0:
            return None
        with self._lock:
            item = self._data.get(key)
            if item is None:
                return None
            stored_at, value = item
            if time.time() - stored_at > self.ttl:
                del self._data[key]
                return None
            return value

    def set(self, key: str, value) -> None:
        if self.ttl <= 0:
            return
        with self._lock:
            if len(self._data) >= self.maxsize:
                # Выкидываем самую старую запись — записей немного,
                # поэтому линейного поиска достаточно.
                oldest = min(self._data, key=lambda k: self._data[k][0])
                del self._data[oldest]
            self._data[key] = (time.time(), value)

    def clear(self) -> None:
        with self._lock:
            self._data.clear()

    def __len__(self) -> int:
        with self._lock:
            return len(self._data)


API_CACHE = TTLCache(CACHE_TTL, CACHE_MAXSIZE)


# --- Работа с внешними API --------------------------------------------------


def _http_get_json(url: str) -> object:
    req = urllib.request.Request(url, headers={"User-Agent": "flightsearch/1.0"})
    with urllib.request.urlopen(req, timeout=HTTP_TIMEOUT) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _fetch(url: str) -> object:
    """_http_get_json с кэшем."""
    cached = API_CACHE.get(url)
    if cached is not None:
        return cached
    data = _http_get_json(url)
    API_CACHE.set(url, data)
    return data


def resolve_city(term: str, locale: str = "ru") -> list[dict]:
    """Название города -> список кандидатов с IATA-кодами.

    Использует публичный autocomplete Travelpayouts (токен не нужен).
    `locale` управляет языком названий городов и стран.
    Fallback — небольшой встроенный словарь на случай отсутствия сети.
    """
    term = term.strip()
    if not term:
        return []
    if locale not in SUPPORTED_LOCALES:
        locale = "ru"
    try:
        url = (
            "https://autocomplete.travelpayouts.com/places2?"
            + urllib.parse.urlencode(
                {"term": term, "locale": locale, "types[]": "city"}, doseq=True
            )
        )
        data = _fetch(url)
        out = []
        for item in data if isinstance(data, list) else []:
            code = item.get("code")
            if not code:
                continue
            out.append(
                {
                    "code": code,
                    "name": item.get("name", code),
                    "country": item.get("country_name", ""),
                }
            )
        if out:
            return out[:8]
    except Exception:
        pass
    # Fallback-словарь
    key = term.lower()
    for name, code, country in _FALLBACK_CITIES:
        if key in name.lower() or key == code.lower():
            return [{"code": code, "name": name, "country": country}]
    return []


_FALLBACK_CITIES = [
    ("Вена", "VIE", "Австрия"),
    ("Москва", "MOW", "Россия"),
    ("Санкт-Петербург", "LED", "Россия"),
    ("Киев", "IEV", "Украина"),
    ("Лондон", "LON", "Великобритания"),
    ("Париж", "PAR", "Франция"),
    ("Берлин", "BER", "Германия"),
    ("Стамбул", "IST", "Турция"),
    ("Барселона", "BCN", "Испания"),
    ("Рим", "ROM", "Италия"),
    ("Амстердам", "AMS", "Нидерланды"),
    ("Прага", "PRG", "Чехия"),
    ("Дубай", "DXB", "ОАЭ"),
    ("Нью-Йорк", "NYC", "США"),
    ("Варшава", "WAW", "Польша"),
]


def _months_in_range(d_from: date, d_to: date) -> list[str]:
    months = []
    y, m = d_from.year, d_from.month
    while (y, m) <= (d_to.year, d_to.month):
        months.append(f"{y:04d}-{m:02d}")
        m += 1
        if m > 12:
            m = 1
            y += 1
    return months


def _aviasales_url(
    origin: str, destination: str, dep: date, ret: date | None, passengers: int
) -> str:
    """Ссылка на поиск Aviasales в формате ORIGIN+ДДММ+DEST[+ДДММ]+пассажиры."""
    path = f"{origin}{dep.day:02d}{dep.month:02d}{destination}"
    if ret is not None:
        path += f"{ret.day:02d}{ret.month:02d}"
    path += str(passengers)
    url = f"https://www.aviasales.com/search/{path}"
    if MARKER:
        url += f"?marker={MARKER}"
    return url


def search_real(
    origin: str,
    destination: str,
    d_from: date,
    d_to: date,
    *,
    ret_from: date | None = None,
    ret_to: date | None = None,
    currency: str = "eur",
    passengers: int = 1,
    max_transfers: int | None = None,
) -> list[dict]:
    """Реальный поиск через Travelpayouts prices_for_dates.

    Если заданы ret_from/ret_to — ищется перелёт туда-обратно.
    """
    round_trip = ret_from is not None and ret_to is not None
    dep_months = _months_in_range(d_from, d_to)
    ret_months = _months_in_range(ret_from, ret_to) if round_trip else [None]

    results: list[dict] = []
    seen = set()
    last_error: Exception | None = None
    any_ok = False

    for dep_month in dep_months:
        for ret_month in ret_months:
            # Возврат не может быть раньше вылета: такой комбинации не
            # существует, а API отвечает на неё 400.
            if ret_month is not None and ret_month < dep_month:
                continue
            params = {
                "origin": origin,
                "destination": destination,
                "departure_at": dep_month,
                "currency": currency,
                "one_way": "false" if round_trip else "true",
                "sorting": "price",
                "limit": 1000,
                "page": 1,
                "token": TOKEN,
            }
            if ret_month:
                params["return_at"] = ret_month
            if MARKER:
                params["marker"] = MARKER
            url = "https://api.travelpayouts.com/aviasales/v3/prices_for_dates?" + \
                urllib.parse.urlencode(params)
            # Один неудачный месяц не должен ронять весь поиск — остальные
            # могут вернуть данные. Ошибку поднимаем, только если не удалось
            # вообще ничего.
            try:
                data = _fetch(url)
            except Exception as exc:  # noqa: BLE001
                last_error = exc
                continue
            any_ok = True
            if not isinstance(data, dict) or not data.get("success", True):
                continue

            for row in data.get("data", []):
                dep_raw = str(row.get("departure_at", ""))[:10]
                try:
                    dep = datetime.strptime(dep_raw, "%Y-%m-%d").date()
                except ValueError:
                    continue
                if not (d_from <= dep <= d_to):
                    continue

                ret = None
                ret_raw = ""
                if round_trip:
                    ret_raw = str(row.get("return_at", ""))[:10]
                    try:
                        ret = datetime.strptime(ret_raw, "%Y-%m-%d").date()
                    except ValueError:
                        continue
                    if not (ret_from <= ret <= ret_to) or ret < dep:
                        continue

                # У перелёта туда-обратно пересадки считаются отдельно для
                # каждого направления: transfers — только «туда».
                transfers = row.get("transfers", 0) or 0
                ret_transfers = (row.get("return_transfers") or 0) if round_trip else None
                if max_transfers is not None:
                    if transfers > max_transfers:
                        continue
                    if round_trip and ret_transfers > max_transfers:
                        continue

                key = (dep_raw, ret_raw, row.get("price"), row.get("flight_number"))
                if key in seen:
                    continue
                seen.add(key)

                # Ссылка от API рассчитана на одного пассажира — для группы
                # строим свою, иначе пользователь увидит цену не за тех людей.
                if passengers == 1:
                    link = row.get("link", "")
                    if link and link.startswith("/"):
                        link = "https://www.aviasales.com" + link
                    if not link:
                        link = _aviasales_url(origin, destination, dep, ret, passengers)
                else:
                    link = _aviasales_url(origin, destination, dep, ret, passengers)

                # duration у round-trip — это общий разброс поездки, а не время
                # в воздухе; настоящие значения лежат в duration_to/_back.
                duration_to = row.get("duration_to")
                results.append(
                    {
                        "date": dep_raw,
                        "return_date": ret_raw or None,
                        "price": row.get("price"),
                        "currency": currency.upper(),
                        "airline": row.get("airline", ""),
                        "flight_number": row.get("flight_number", ""),
                        "transfers": transfers,
                        "return_transfers": ret_transfers,
                        "duration": duration_to if duration_to is not None else row.get("duration"),
                        "duration_back": row.get("duration_back") if round_trip else None,
                        "link": link,
                    }
                )

    if not any_ok and last_error is not None:
        raise RuntimeError("Ошибка запроса к Travelpayouts")

    results.sort(key=lambda r: (r["price"] is None, r["price"]))
    return results


def search_demo(
    origin: str,
    destination: str,
    d_from: date,
    d_to: date,
    *,
    ret_from: date | None = None,
    ret_to: date | None = None,
    currency: str = "eur",
    passengers: int = 1,
    max_transfers: int | None = None,
) -> list[dict]:
    """Демо-данные: реалистичные псевдослучайные цены по каждой дате."""
    round_trip = ret_from is not None and ret_to is not None
    rng = random.Random(f"{origin}-{destination}-{d_from}-{d_to}-{ret_from}-{ret_to}")
    base = 60 + rng.randint(0, 240)
    if round_trip:
        base = int(base * 1.8)
    airlines = ["FR", "W6", "LH", "OS", "TK", "PC", "SU", "A3"]
    results = []

    day = d_from
    while day <= d_to:
        ret = None
        if round_trip:
            # Возврат — случайный день из диапазона, но не раньше вылета.
            earliest = max(ret_from, day)
            if earliest > ret_to:
                day += timedelta(days=1)
                continue
            ret = earliest + timedelta(days=rng.randint(0, (ret_to - earliest).days))

        transfers = rng.choice([0, 0, 0, 1, 1, 2])
        ret_transfers = rng.choice([0, 0, 0, 1, 1, 2]) if round_trip else None
        if max_transfers is not None:
            transfers = min(transfers, max_transfers)
            if round_trip:
                ret_transfers = min(ret_transfers, max_transfers)

        weekend = 1.25 if day.weekday() in (4, 6) else 1.0
        price = round(base * weekend * rng.uniform(0.7, 1.8))
        results.append(
            {
                "date": day.isoformat(),
                "return_date": ret.isoformat() if ret else None,
                "price": price,
                "currency": currency.upper(),
                "airline": rng.choice(airlines),
                "flight_number": str(rng.randint(100, 9999)),
                "transfers": transfers,
                "return_transfers": ret_transfers,
                "duration": rng.randint(90, 600),
                "duration_back": rng.randint(90, 600) if round_trip else None,
                "link": "",
            }
        )
        day += timedelta(days=1)

    results.sort(key=lambda r: r["price"])
    return results


# --- Разбор параметров запроса ----------------------------------------------


class BadRequest(Exception):
    """Некорректный ввод. `code` фронтенд переводит на язык интерфейса."""

    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code = code
        self.message = message


def _one(query: dict, name: str, default: str = "") -> str:
    return (query.get(name) or [default])[0].strip()


def _parse_date(value: str, code: str) -> date:
    try:
        return datetime.strptime(value, "%Y-%m-%d").date()
    except ValueError as exc:
        raise BadRequest(code, "Проверьте даты (формат YYYY-MM-DD).") from exc


def parse_search_query(query: dict) -> dict:
    """Проверяет и нормализует параметры /api/search."""
    origin = _one(query, "from").upper()
    destination = _one(query, "to").upper()
    if not origin or not destination:
        raise BadRequest("no_cities", "Укажите город отправления и назначения.")

    d_from = _parse_date(_one(query, "date_from"), "bad_dates")
    d_to = _parse_date(_one(query, "date_to"), "bad_dates")
    if d_to < d_from:
        raise BadRequest("date_order", "Конечная дата раньше начальной.")
    if (d_to - d_from).days > 366:
        raise BadRequest("range_too_big", "Диапазон дат слишком большой (макс. 1 год).")

    ret_from = ret_to = None
    if _one(query, "trip", "oneway") == "round":
        ret_from = _parse_date(_one(query, "return_from"), "bad_dates")
        ret_to = _parse_date(_one(query, "return_to"), "bad_dates")
        if ret_to < ret_from:
            raise BadRequest("date_order", "Конечная дата возврата раньше начальной.")
        if (ret_to - ret_from).days > 366:
            raise BadRequest("range_too_big", "Диапазон дат слишком большой (макс. 1 год).")
        if ret_to < d_from:
            raise BadRequest(
                "return_before_departure", "Возврат не может быть раньше вылета."
            )

    months = len(_months_in_range(d_from, d_to))
    if ret_from is not None:
        months *= len(_months_in_range(ret_from, ret_to))
    if months > MAX_API_CALLS:
        raise BadRequest("too_many_months", "Слишком широкий диапазон — сузьте даты.")

    currency = _one(query, "currency", CURRENCY).lower()
    if currency not in SUPPORTED_CURRENCIES:
        currency = CURRENCY if CURRENCY in SUPPORTED_CURRENCIES else "eur"

    try:
        passengers = int(_one(query, "passengers", "1"))
    except ValueError:
        passengers = 1
    passengers = max(1, min(MAX_PASSENGERS, passengers))

    raw_transfers = _one(query, "max_transfers")
    max_transfers: int | None = None
    if raw_transfers:
        try:
            max_transfers = max(0, int(raw_transfers))
        except ValueError:
            max_transfers = None

    return {
        "origin": origin,
        "destination": destination,
        "d_from": d_from,
        "d_to": d_to,
        "ret_from": ret_from,
        "ret_to": ret_to,
        "currency": currency,
        "passengers": passengers,
        "max_transfers": max_transfers,
    }


# --- HTTP-сервер ------------------------------------------------------------


class Handler(BaseHTTPRequestHandler):
    def _send_json(self, obj, status=200):
        body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _send_file(self, path: Path, content_type: str):
        try:
            body = path.read_bytes()
        except FileNotFoundError:
            self.send_error(404, "Not found")
            return
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, fmt, *args):  # тише в консоли
        return

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        route = parsed.path
        query = urllib.parse.parse_qs(parsed.query)

        if route == "/":
            self._send_file(STATIC_DIR / "discover.html", "text/html; charset=utf-8")
            return
        if route == "/manifest.webmanifest":
            self._send_file(STATIC_DIR / "manifest.webmanifest", "application/manifest+json")
            return
        if route == "/icon.svg":
            self._send_file(STATIC_DIR / "icon.svg", "image/svg+xml")
            return
        if route == "/api/origins":
            self._send_json({"origins": discovery.origins(_fetch)})
            return
        if route == "/api/discover":
            try:
                budget = _one(query, "budget")
                result = discovery.discover(_fetch, TOKEN, _one(query, "origin").upper(),
                    date.fromisoformat(_one(query,"start")), date.fromisoformat(_one(query,"end")),
                    _one(query,"currency","eur"), _one(query,"direct") == "true",
                    float(budget) if budget else None)
                self._send_json(result)
            except ValueError:
                self._send_json({"error":"Kalkış noktası, tarih, para birimi veya bütçe geçersiz."},400)
            except Exception:
                self._send_json({"error":"Gerçek fiyatlar alınamadı. Travelpayouts API anahtarını ve erişimini kontrol et."},502)
            return
        if route in ("/classic", "/index.html"):
            self._send_file(STATIC_DIR / "index.html", "text/html; charset=utf-8")
            return
        if route == "/app.js":
            self._send_file(STATIC_DIR / "app.js", "application/javascript; charset=utf-8")
            return
        if route == "/style.css":
            self._send_file(STATIC_DIR / "style.css", "text/css; charset=utf-8")
            return

        if route == "/api/cities":
            term = _one(query, "term")
            locale = _one(query, "locale", "ru")
            self._send_json({"cities": resolve_city(term, locale)})
            return

        if route == "/api/search":
            self._handle_search(query)
            return

        self.send_error(404, "Not found")

    def _handle_search(self, query):
        try:
            p = parse_search_query(query)
        except BadRequest as exc:
            self._send_json({"error": exc.message, "error_code": exc.code}, 400)
            return

        demo = not bool(TOKEN)
        search = search_demo if demo else search_real
        try:
            results = search(
                p["origin"],
                p["destination"],
                p["d_from"],
                p["d_to"],
                ret_from=p["ret_from"],
                ret_to=p["ret_to"],
                currency=p["currency"],
                passengers=p["passengers"],
                max_transfers=p["max_transfers"],
            )
        except RuntimeError as exc:
            self._send_json({"error": str(exc), "error_code": "upstream"}, 502)
            return

        self._send_json(
            {
                "demo": demo,
                "origin": p["origin"],
                "destination": p["destination"],
                "date_from": p["d_from"].isoformat(),
                "date_to": p["d_to"].isoformat(),
                "return_from": p["ret_from"].isoformat() if p["ret_from"] else None,
                "return_to": p["ret_to"].isoformat() if p["ret_to"] else None,
                "round_trip": p["ret_from"] is not None,
                "currency": p["currency"].upper(),
                "passengers": p["passengers"],
                "max_transfers": p["max_transfers"],
                "count": len(results),
                "cheapest": results[0] if results else None,
                "results": results[:200],
            }
        )


def main():
    server = ThreadingHTTPServer((HOST, PORT), Handler)
    mode = "ДЕМО (без токена)" if not TOKEN else "РЕАЛЬНЫЕ данные (Travelpayouts)"
    cache = f"{CACHE_TTL} с" if CACHE_TTL > 0 else "выключен"
    print(f"flightsearch запущен: http://{HOST}:{PORT}   режим: {mode}   кэш: {cache}")
    print("Ctrl+C для остановки.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nОстановлено.")
        server.shutdown()


if __name__ == "__main__":
    main()

