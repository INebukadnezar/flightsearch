"""Тесты flightsearch. Сеть не требуется — внешние вызовы заглушены."""

import json
import sys
import time
import urllib.error
import urllib.parse
from datetime import date
from http.client import HTTPConnection
from pathlib import Path
from threading import Thread

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import app  # noqa: E402, I001


@pytest.fixture(autouse=True)
def _clear_cache():
    """Иначе ответы заглушек переживают тест и портят следующий."""
    app.API_CACHE.clear()
    yield
    app.API_CACHE.clear()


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
        "date", "return_date", "price", "currency", "airline", "flight_number",
        "transfers", "return_transfers", "duration", "duration_back", "link",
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


# --- Кэш --------------------------------------------------------------------


def test_cache_avoids_second_network_call(monkeypatch):
    calls = []

    def counting(url):
        calls.append(url)
        return [{"code": "VIE", "name": "Wien", "country_name": "Österreich"}]

    monkeypatch.setattr(app, "_http_get_json", counting)
    app.resolve_city("Wien", "de")
    app.resolve_city("Wien", "de")
    assert len(calls) == 1, "второй одинаковый запрос должен браться из кэша"


def test_cache_distinguishes_different_keys(monkeypatch):
    calls = []
    monkeypatch.setattr(app, "_http_get_json",
                        lambda url: calls.append(url) or [{"code": "X", "name": "X"}])
    app.resolve_city("Wien", "de")
    app.resolve_city("Wien", "en")   # другая локаль — другой URL
    assert len(calls) == 2


def test_cache_expires():
    cache = app.TTLCache(ttl=1, maxsize=10)
    cache.set("k", "v")
    assert cache.get("k") == "v"
    cache._data["k"] = (time.time() - 5, "v")   # искусственно состариваем
    assert cache.get("k") is None


def test_cache_disabled_when_ttl_zero():
    cache = app.TTLCache(ttl=0, maxsize=10)
    cache.set("k", "v")
    assert cache.get("k") is None


def test_cache_evicts_when_full():
    cache = app.TTLCache(ttl=600, maxsize=2)
    cache.set("a", 1)
    cache.set("b", 2)
    cache.set("c", 3)
    assert len(cache) == 2


# --- Туда-обратно -----------------------------------------------------------


ROUND_PAYLOAD = {
    "success": True,
    "data": [
        {"departure_at": "2026-08-03T06:00:00Z", "return_at": "2026-08-12T20:00:00Z",
         "price": 210, "airline": "OS", "flight_number": "12", "transfers": 0,
         "link": "/search/VIE0308BCN12081"},
        # возврат вне диапазона — отбрасывается
        {"departure_at": "2026-08-04T06:00:00Z", "return_at": "2026-09-30T20:00:00Z",
         "price": 90, "airline": "FR", "flight_number": "13", "transfers": 0},
        # возврат раньше вылета — отбрасывается
        {"departure_at": "2026-08-06T06:00:00Z", "return_at": "2026-08-02T20:00:00Z",
         "price": 50, "airline": "FR", "flight_number": "14", "transfers": 0},
    ],
}


def test_round_trip_filters_both_ranges(monkeypatch):
    seen = {}

    def fake(url):
        seen["url"] = url
        return ROUND_PAYLOAD

    monkeypatch.setattr(app, "TOKEN", "t")
    monkeypatch.setattr(app, "_http_get_json", fake)

    res = app.search_real(
        "VIE", "BCN", date(2026, 8, 1), date(2026, 8, 10),
        ret_from=date(2026, 8, 10), ret_to=date(2026, 8, 20),
    )

    assert "one_way=false" in seen["url"]
    assert "return_at=2026-08" in seen["url"]
    assert len(res) == 1
    assert res[0]["date"] == "2026-08-03"
    assert res[0]["return_date"] == "2026-08-12"


def test_one_way_marks_return_date_none(monkeypatch):
    monkeypatch.setattr(app, "TOKEN", "t")
    monkeypatch.setattr(app, "_http_get_json", lambda url: {
        "success": True,
        "data": [{"departure_at": "2026-08-03T06:00:00Z", "price": 100,
                  "airline": "FR", "flight_number": "1", "transfers": 0}],
    })
    res = app.search_real("VIE", "BCN", date(2026, 8, 1), date(2026, 8, 10))
    assert res[0]["return_date"] is None


def test_round_trip_skips_impossible_month_pairs(monkeypatch):
    """Возврат раньше месяца вылета — API отвечает на такое 400."""
    urls = []

    def fake(url):
        urls.append(url)
        return {"success": True, "data": []}

    monkeypatch.setattr(app, "TOKEN", "t")
    monkeypatch.setattr(app, "_http_get_json", fake)

    app.search_real(
        "VIE", "BCN", date(2026, 7, 20), date(2026, 8, 20),
        ret_from=date(2026, 7, 25), ret_to=date(2026, 8, 25),
    )

    pairs = set()
    for u in urls:
        q = urllib.parse.parse_qs(urllib.parse.urlparse(u).query)
        pairs.add((q["departure_at"][0], q["return_at"][0]))
    assert ("2026-08", "2026-07") not in pairs, "невозможная пара должна пропускаться"
    assert pairs == {("2026-07", "2026-07"), ("2026-07", "2026-08"),
                     ("2026-08", "2026-08")}


def test_partial_failure_still_returns_data(monkeypatch):
    """Отказ одного месяца не должен обнулять весь поиск."""
    def flaky(url):
        if "departure_at=2026-07" in url:
            raise urllib.error.HTTPError(url, 400, "Bad Request", {}, None)
        return {
            "success": True,
            "data": [{"departure_at": "2026-08-03T06:00:00Z", "price": 100,
                      "airline": "FR", "flight_number": "1", "transfers": 0}],
        }

    monkeypatch.setattr(app, "TOKEN", "t")
    monkeypatch.setattr(app, "_http_get_json", flaky)

    res = app.search_real("VIE", "BCN", date(2026, 7, 20), date(2026, 8, 20))
    assert len(res) == 1 and res[0]["date"] == "2026-08-03"


def test_demo_round_trip_returns_after_departure():
    res = app.search_demo(
        "VIE", "BCN", date(2026, 8, 1), date(2026, 8, 10),
        ret_from=date(2026, 8, 5), ret_to=date(2026, 8, 25),
    )
    assert res, "должны быть результаты"
    for r in res:
        assert r["return_date"] is not None
        assert r["return_date"] >= r["date"]


# --- Фильтр пересадок -------------------------------------------------------


def test_max_transfers_filters_results(monkeypatch):
    monkeypatch.setattr(app, "TOKEN", "t")
    monkeypatch.setattr(app, "_http_get_json", lambda url: {
        "success": True,
        "data": [
            {"departure_at": "2026-08-01T06:00:00Z", "price": 50,
             "airline": "A", "flight_number": "1", "transfers": 2},
            {"departure_at": "2026-08-02T06:00:00Z", "price": 80,
             "airline": "B", "flight_number": "2", "transfers": 0},
            {"departure_at": "2026-08-03T06:00:00Z", "price": 60,
             "airline": "C", "flight_number": "3", "transfers": 1},
        ],
    })
    res = app.search_real("VIE", "BCN", date(2026, 8, 1), date(2026, 8, 5),
                          max_transfers=0)
    assert [r["transfers"] for r in res] == [0]


def test_max_transfers_also_filters_the_return_leg(monkeypatch):
    """transfers у API — только путь «туда»; обратный лежит в return_transfers."""
    monkeypatch.setattr(app, "TOKEN", "t")
    monkeypatch.setattr(app, "_http_get_json", lambda url: {
        "success": True,
        "data": [
            # «туда» прямой, но обратно с пересадкой — не проходит фильтр
            {"departure_at": "2026-08-02T06:00:00Z", "return_at": "2026-08-12T06:00:00Z",
             "price": 50, "airline": "A", "flight_number": "1",
             "transfers": 0, "return_transfers": 1,
             "duration": 2200, "duration_to": 150, "duration_back": 160},
            # прямой в обе стороны — проходит
            {"departure_at": "2026-08-03T06:00:00Z", "return_at": "2026-08-13T06:00:00Z",
             "price": 90, "airline": "B", "flight_number": "2",
             "transfers": 0, "return_transfers": 0,
             "duration": 2300, "duration_to": 145, "duration_back": 150},
        ],
    })
    res = app.search_real(
        "VIE", "BCN", date(2026, 8, 1), date(2026, 8, 10),
        ret_from=date(2026, 8, 11), ret_to=date(2026, 8, 20), max_transfers=0,
    )
    assert len(res) == 1
    assert res[0]["price"] == 90
    assert res[0]["return_transfers"] == 0


def test_round_trip_uses_leg_durations_not_total(monkeypatch):
    """duration у round-trip — общий разброс поездки, показывать его нельзя."""
    monkeypatch.setattr(app, "TOKEN", "t")
    monkeypatch.setattr(app, "_http_get_json", lambda url: {
        "success": True,
        "data": [{"departure_at": "2026-08-03T06:00:00Z",
                  "return_at": "2026-08-13T06:00:00Z", "price": 90,
                  "airline": "B", "flight_number": "2", "transfers": 0,
                  "return_transfers": 0,
                  "duration": 2300, "duration_to": 145, "duration_back": 150}],
    })
    res = app.search_real(
        "VIE", "BCN", date(2026, 8, 1), date(2026, 8, 10),
        ret_from=date(2026, 8, 11), ret_to=date(2026, 8, 20),
    )
    assert res[0]["duration"] == 145
    assert res[0]["duration_back"] == 150


def test_one_way_has_no_return_leg_fields(monkeypatch):
    monkeypatch.setattr(app, "TOKEN", "t")
    monkeypatch.setattr(app, "_http_get_json", lambda url: {
        "success": True,
        "data": [{"departure_at": "2026-08-03T06:00:00Z", "price": 90,
                  "airline": "B", "flight_number": "2", "transfers": 0,
                  "duration": 145}],
    })
    res = app.search_real("VIE", "BCN", date(2026, 8, 1), date(2026, 8, 10))
    assert res[0]["return_transfers"] is None
    assert res[0]["duration_back"] is None


def test_demo_respects_max_transfers():
    res = app.search_demo("VIE", "BCN", date(2026, 8, 1), date(2026, 8, 20),
                          max_transfers=0)
    assert all(r["transfers"] == 0 for r in res)


def test_demo_round_trip_respects_max_transfers_both_ways():
    res = app.search_demo("VIE", "BCN", date(2026, 8, 1), date(2026, 8, 20),
                          ret_from=date(2026, 8, 5), ret_to=date(2026, 8, 25),
                          max_transfers=0)
    assert res
    assert all(r["transfers"] == 0 and r["return_transfers"] == 0 for r in res)


# --- Валюта и пассажиры -----------------------------------------------------


def test_currency_is_passed_and_echoed(monkeypatch):
    seen = {}
    monkeypatch.setattr(app, "TOKEN", "t")
    monkeypatch.setattr(app, "_http_get_json", lambda url: seen.setdefault("url", url) and {
        "success": True, "data": []})
    app.search_real("VIE", "BCN", date(2026, 8, 1), date(2026, 8, 2), currency="usd")
    assert "currency=usd" in seen["url"]


def test_group_booking_link_carries_passenger_count(monkeypatch):
    monkeypatch.setattr(app, "TOKEN", "t")
    monkeypatch.setattr(app, "_http_get_json", lambda url: {
        "success": True,
        "data": [{"departure_at": "2026-08-03T06:00:00Z", "price": 100,
                  "airline": "FR", "flight_number": "1", "transfers": 0,
                  "link": "/search/VIE0308BCN1"}],
    })
    # Ссылка API рассчитана на одного — для троих строим свою.
    res = app.search_real("VIE", "BCN", date(2026, 8, 1), date(2026, 8, 10),
                          passengers=3)
    assert res[0]["link"].endswith("VIE0308BCN3")

    res1 = app.search_real("VIE", "BCN", date(2026, 8, 1), date(2026, 8, 10),
                           passengers=1)
    assert res1[0]["link"] == "https://www.aviasales.com/search/VIE0308BCN1"


def test_aviasales_url_round_trip_format():
    url = app._aviasales_url("VIE", "BCN", date(2026, 8, 3), date(2026, 8, 12), 2)
    assert url.endswith("/search/VIE0308BCN12082")


# --- Разбор параметров ------------------------------------------------------


def _q(**kw):
    return {k: [str(v)] for k, v in kw.items()}


def test_parse_defaults():
    p = app.parse_search_query(
        _q(**{"from": "vie", "to": "bcn",
              "date_from": "2026-08-01", "date_to": "2026-08-10"})
    )
    assert p["origin"] == "VIE" and p["destination"] == "BCN"
    assert p["passengers"] == 1
    assert p["ret_from"] is None
    assert p["max_transfers"] is None


@pytest.mark.parametrize("value,expected", [("0", 1), ("3", 3), ("99", 9), ("x", 1)])
def test_passengers_are_clamped(value, expected):
    p = app.parse_search_query(
        _q(**{"from": "VIE", "to": "BCN", "date_from": "2026-08-01",
              "date_to": "2026-08-10", "passengers": value})
    )
    assert p["passengers"] == expected


def test_unknown_currency_falls_back():
    p = app.parse_search_query(
        _q(**{"from": "VIE", "to": "BCN", "date_from": "2026-08-01",
              "date_to": "2026-08-10", "currency": "xyz"})
    )
    assert p["currency"] in app.SUPPORTED_CURRENCIES


def test_return_before_departure_is_rejected():
    with pytest.raises(app.BadRequest) as exc:
        app.parse_search_query(
            _q(**{"from": "VIE", "to": "BCN", "date_from": "2026-08-10",
                  "date_to": "2026-08-20", "trip": "round",
                  "return_from": "2026-07-01", "return_to": "2026-07-05"})
        )
    assert exc.value.code == "return_before_departure"


def test_too_many_months_is_rejected():
    with pytest.raises(app.BadRequest) as exc:
        app.parse_search_query(
            _q(**{"from": "VIE", "to": "BCN", "date_from": "2026-01-01",
                  "date_to": "2026-10-01", "trip": "round",
                  "return_from": "2026-01-01", "return_to": "2026-10-01"})
        )
    assert exc.value.code == "too_many_months"


def test_errors_carry_translatable_code(server):
    status, body = _get(
        server, "/api/search?from=VIE&to=BCN&date_from=2026-08-05&date_to=2026-08-01"
    )
    assert status == 400
    assert json.loads(body)["error_code"] == "date_order"


def test_search_endpoint_echoes_options(server):
    status, body = _get(
        server,
        "/api/search?from=VIE&to=BCN&date_from=2026-08-01&date_to=2026-08-10"
        "&trip=round&return_from=2026-08-11&return_to=2026-08-20"
        "&currency=usd&passengers=2&max_transfers=0",
    )
    assert status == 200
    d = json.loads(body)
    assert d["round_trip"] is True
    assert d["currency"] == "USD"
    assert d["passengers"] == 2
    assert d["max_transfers"] == 0
    assert all(r["transfers"] == 0 for r in d["results"])
