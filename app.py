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
import os
import random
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

# --- Работа с внешними API --------------------------------------------------


def _http_get_json(url: str) -> object:
    req = urllib.request.Request(url, headers={"User-Agent": "flightsearch/1.0"})
    with urllib.request.urlopen(req, timeout=HTTP_TIMEOUT) as resp:
        return json.loads(resp.read().decode("utf-8"))


SUPPORTED_LOCALES = ("ru", "en", "de", "uk")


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
        data = _http_get_json(url)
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


def search_real(origin: str, destination: str, d_from: date, d_to: date) -> list[dict]:
    """Реальный поиск через Travelpayouts prices_for_dates."""
    results: list[dict] = []
    seen = set()
    for month in _months_in_range(d_from, d_to):
        params = {
            "origin": origin,
            "destination": destination,
            "departure_at": month,
            "currency": CURRENCY,
            "one_way": "true",
            "sorting": "price",
            "limit": 1000,
            "page": 1,
            "token": TOKEN,
        }
        if MARKER:
            params["marker"] = MARKER
        url = "https://api.travelpayouts.com/aviasales/v3/prices_for_dates?" + \
            urllib.parse.urlencode(params)
        try:
            data = _http_get_json(url)
        except Exception as exc:  # noqa: BLE001
            raise RuntimeError(f"Ошибка запроса к Travelpayouts: {exc}") from exc
        if not isinstance(data, dict) or not data.get("success", True):
            continue
        for row in data.get("data", []):
            dep_raw = row.get("departure_at", "")[:10]
            try:
                dep = datetime.strptime(dep_raw, "%Y-%m-%d").date()
            except ValueError:
                continue
            if not (d_from <= dep <= d_to):
                continue
            key = (dep_raw, row.get("price"), row.get("flight_number"))
            if key in seen:
                continue
            seen.add(key)
            link = row.get("link", "")
            if link and link.startswith("/"):
                link = "https://www.aviasales.com" + link
            results.append(
                {
                    "date": dep_raw,
                    "price": row.get("price"),
                    "currency": CURRENCY.upper(),
                    "airline": row.get("airline", ""),
                    "flight_number": row.get("flight_number", ""),
                    "transfers": row.get("transfers", 0),
                    "duration": row.get("duration"),
                    "link": link,
                }
            )
    results.sort(key=lambda r: (r["price"] is None, r["price"]))
    return results


def search_demo(origin: str, destination: str, d_from: date, d_to: date) -> list[dict]:
    """Демо-данные: реалистичные псевдослучайные цены по каждой дате."""
    rng = random.Random(f"{origin}-{destination}-{d_from}-{d_to}")
    base = 60 + rng.randint(0, 240)
    airlines = ["FR", "W6", "LH", "OS", "TK", "PC", "SU", "A3"]
    results = []
    day = d_from
    while day <= d_to:
        weekday = day.weekday()
        weekend = 1.25 if weekday in (4, 6) else 1.0
        noise = rng.uniform(0.7, 1.8)
        price = round(base * weekend * noise)
        results.append(
            {
                "date": day.isoformat(),
                "price": price,
                "currency": CURRENCY.upper(),
                "airline": rng.choice(airlines),
                "flight_number": str(rng.randint(100, 9999)),
                "transfers": rng.choice([0, 0, 0, 1, 1, 2]),
                "duration": rng.randint(90, 600),
                "link": "",
            }
        )
        day += timedelta(days=1)
    results.sort(key=lambda r: r["price"])
    return results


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

        if route in ("/", "/index.html"):
            self._send_file(STATIC_DIR / "index.html", "text/html; charset=utf-8")
            return
        if route == "/app.js":
            self._send_file(STATIC_DIR / "app.js", "application/javascript; charset=utf-8")
            return
        if route == "/style.css":
            self._send_file(STATIC_DIR / "style.css", "text/css; charset=utf-8")
            return

        if route == "/api/cities":
            term = (query.get("term") or [""])[0]
            locale = (query.get("locale") or ["ru"])[0]
            self._send_json({"cities": resolve_city(term, locale)})
            return

        if route == "/api/search":
            self._handle_search(query)
            return

        self.send_error(404, "Not found")

    def _handle_search(self, query):
        try:
            origin = (query.get("from") or [""])[0].strip().upper()
            destination = (query.get("to") or [""])[0].strip().upper()
            d_from = datetime.strptime((query.get("date_from") or [""])[0], "%Y-%m-%d").date()
            d_to = datetime.strptime((query.get("date_to") or [""])[0], "%Y-%m-%d").date()
        except (ValueError, IndexError):
            self._send_json({"error": "Проверьте города и даты (формат YYYY-MM-DD)."}, 400)
            return

        if not origin or not destination:
            self._send_json({"error": "Укажите город отправления и назначения."}, 400)
            return
        if d_to < d_from:
            self._send_json({"error": "Конечная дата раньше начальной."}, 400)
            return
        if (d_to - d_from).days > 366:
            self._send_json({"error": "Диапазон дат слишком большой (макс. 1 год)."}, 400)
            return

        demo = not bool(TOKEN)
        try:
            if demo:
                results = search_demo(origin, destination, d_from, d_to)
            else:
                results = search_real(origin, destination, d_from, d_to)
        except RuntimeError as exc:
            self._send_json({"error": str(exc)}, 502)
            return

        self._send_json(
            {
                "demo": demo,
                "origin": origin,
                "destination": destination,
                "date_from": d_from.isoformat(),
                "date_to": d_to.isoformat(),
                "count": len(results),
                "cheapest": results[0] if results else None,
                "results": results[:200],
            }
        )


def main():
    server = ThreadingHTTPServer((HOST, PORT), Handler)
    mode = "ДЕМО (без токена)" if not TOKEN else "РЕАЛЬНЫЕ данные (Travelpayouts)"
    print(f"flightsearch запущен: http://{HOST}:{PORT}   режим: {mode}")
    print("Ctrl+C для остановки.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nОстановлено.")
        server.shutdown()


if __name__ == "__main__":
    main()
