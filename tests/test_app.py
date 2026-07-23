"""Тесты flightsearch. Сеть не требуется — внешние вызовы заглушены."""

import json
import sys
import urllib.error
from datetime import date
from http.client import HTTPConnection
from pathlib import Path
from threading import Thread

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import app  # noqa: E402, I001


# --- Диапазон месяцев -------------------------------------------------------


def test_months_single_month():
    assert app._months_in_range(date(2026, 8, 1), date(2026, 8, 31)) == ["2026-08"]


def test_months_spans_year_boundary():
    assert app._months_in_range(date(2026, 11, 20), date(2027, 2, 3)) == [
        "2026-11", "2026-12", "2027-01", "2027-02",
    ]


def test_months_same_day():
    assert app._months_in_range(date(2026, 5, 9), date(2026, 5, 9)) == ["2026-05"]


# --- Демо-провайдер ---------------------------------------------------------


def test_demo_covers_every_day_and_sorts_by_price():
    res = app.search_demo("VIE", "BCN", date(2026, 8, 1), date(2026, 8, 10))
    assert len(res) == 10
    assert [r["price"] for r in res] == sorted(r["price"] for r in res)
    assert {r["date"] for r in res} == {f"2026-08-{d:02d}" for d in range(1, 11)}


def test_demo_is_deterministic():
    a = app.search_demo("VIE", "BCN", date(2026, 8, 1), date(2026, 8, 5))
    b = app.search_demo("VIE", "BCN", date(2026, 8, 1), date(2026, 8, 5))
    assert a == b


def test_demo_rows_have_expected_shape():
    row = app.search_demo("VIE", "BCN", date(2026, 8, 1), date(2026, 8, 2))[0]
    assert set(row) == {
        "date", "price", "currency", "airline",
        "flight_number", "transfers", "duration", "link",
    }


# --- Разбор ответа реального API -------------------------------------------


def test_search_real_filters_range_dedupes_and_fixes_links(monkeypatch):
    payload = {
        "success": True,
        "data": [
            # вне диапазона — отбрасывается
            {"departure_at": "2026-08-25T10:00:00Z", "price": 10,
             "airline": "XX", "flight_number": "1", "transfers": 0},
            {"departure_at": "2026-08-05T10:00:00Z", "price": 300,
             "airline": "LH", "flight_number": "22", "transfers": 1,
             "link": "/search/VIE0508BCN1"},
            {"departure_at": "2026-08-03T06:00:00Z", "price": 120,
             "airline": "FR", "flight_number": "77", "transfers": 0,
             "link": "https://example.com/abs"},
            # полный дубликат предыдущей строки — отбрасывается
            {"departure_at": "2026-08-03T06:00:00Z", "price": 120,
             "airline": "FR", "flight_number": "77", "transfers": 0},
            # битая дата — не должна ронять разбор
            {"departure_at": "не-дата", "price": 1, "airline": "ZZ"},
        ],
    }
    monkeypatch.setattr(app, "TOKEN", "test-token")
    monkeypatch.setattr(app, "_http_get_json", lambda url: payload)

    res = app.search_real("VIE", "BCN", date(2026, 8, 1), date(2026, 8, 10))

    assert [r["price"] for r in res] == [120, 300]           # дешёвый первым
    assert res[0]["link"] == "https://example.com/abs"        # абсолютный не трогаем
    assert res[1]["link"] == "https://www.aviasales.com/search/VIE0508BCN1"


def test_search_real_wraps_network_error(monkeypatch):
    def boom(url):
        raise urllib.error.URLError("no network")

    monkeypatch.setattr(app, "TOKEN", "test-token")
    monkeypatch.setattr(app, "_http_get_json", boom)

    with pytest.raises(RuntimeError):
        app.search_real("VIE", "BCN", date(2026, 8, 1), date(2026, 8, 2))


# --- Локали городов ---------------------------------------------------------


def test_resolve_city_passes_locale_through(monkeypatch):
    seen = {}

    def fake(url):
        seen["url"] = url
        return [{"code": "VIE", "name": "Wien", "country_name": "Österreich"}]

    monkeypatch.setattr(app, "_http_get_json", fake)
    out = app.resolve_city("Wien", "de")
    assert "locale=de" in seen["url"]
    assert out[0] == {"code": "VIE", "name": "Wien", "country": "Österreich"}


def test_resolve_city_rejects_unknown_locale(monkeypatch):
    seen = {}
    monkeypatch.setattr(app, "_http_get_json",
                        lambda url: seen.setdefault("url", url) and [])
    app.resolve_city("Wien", "zz'; DROP")
    assert "locale=ru" in seen["url"]


def test_resolve_city_empty_term_skips_network(monkeypatch):
    def boom(url):
        raise AssertionError("сеть не должна вызываться")

    monkeypatch.setattr(app, "_http_get_json", boom)
    assert app.resolve_city("   ") == []


# --- HTTP-слой --------------------------------------------------------------


@pytest.fixture
def server(monkeypatch):
    monkeypatch.setattr(app, "TOKEN", "")  # демо-режим, без сети
    from http.server import ThreadingHTTPServer

    srv = ThreadingHTTPServer(("127.0.0.1", 0), app.Handler)
    Thread(target=srv.serve_forever, daemon=True).start()
    yield srv.server_address
    srv.shutdown()


def _get(addr, path):
    conn = HTTPConnection(*addr, timeout=5)
    conn.request("GET", path)
    r = conn.getresponse()
    body = r.read().decode("utf-8")
    conn.close()
    return r.status, body


def test_search_endpoint_returns_cheapest_first(server):
    status, body = _get(
        server, "/api/search?from=VIE&to=BCN&date_from=2026-08-01&date_to=2026-08-05"
    )
    assert status == 200
    data = json.loads(body)
    assert data["demo"] is True
    assert data["cheapest"]["price"] == data["results"][0]["price"]
    assert data["cheapest"]["price"] == min(r["price"] for r in data["results"])


@pytest.mark.parametrize(
    "qs",
    [
        "from=VIE&to=BCN&date_from=2026-08-05&date_to=2026-08-01",  # даты наоборот
        "from=VIE&to=BCN&date_from=not-a-date&date_to=2026-08-01",  # мусор в дате
        "from=&to=BCN&date_from=2026-08-01&date_to=2026-08-02",     # нет города
        "from=VIE&to=BCN&date_from=2026-01-01&date_to=2030-01-01",  # слишком широко
    ],
)
def test_search_endpoint_rejects_bad_input(server, qs):
    status, body = _get(server, "/api/search?" + qs)
    assert status == 400
    assert "error" in json.loads(body)


def test_index_and_assets_are_served(server):
    for path, marker in [
        ("/", "<title>"),
        ("/app.js", "I18N"),
        ("/style.css", "lang-switch"),
    ]:
        status, body = _get(server, path)
        assert status == 200, path
        assert marker in body, path


def test_unknown_path_is_404(server):
    status, _ = _get(server, "/nope")
    assert status == 404
