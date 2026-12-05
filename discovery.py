"""Personal flight discovery using the official cached Travelpayouts Data API."""
from datetime import date, timedelta
from urllib.parse import urlencode, urlsplit
import math
import re

EUROPE = set("AL AD AT BE BA BG BY CH CY CZ DE DK EE ES FI FR GB GR HR HU IE IS IT XK LI LT LU LV MC MD ME MK MT NL NO PL PT RO RS SE SI SK SM UA VA".split())
# Russia and transcontinental countries excluded in this first release; Turkey is domestic.
CITIES_URL = "https://api.travelpayouts.com/data/en/cities.json"
PRICE_URL = "https://api.travelpayouts.com/aviasales/v3/prices_for_dates"
FALLBACK_ORIGINS = {"IST":"İstanbul","SAW":"İstanbul (Sabiha Gökçen)","ESB":"Ankara","ADB":"İzmir","AYT":"Antalya","BJV":"Muğla (Bodrum)","DLM":"Muğla (Dalaman)","TZX":"Trabzon","GZT":"Gaziantep","ASR":"Kayseri","COV":"Çukurova","KYA":"Konya","SZF":"Samsun","VAN":"Van","DIY":"Diyarbakır","ERZ":"Erzurum","MLX":"Malatya","NAV":"Nevşehir","MZH":"Amasya (Merzifon)"}

def city_catalog(fetch):
    data = fetch(CITIES_URL)
    if not isinstance(data, list):
        raise ValueError("Şehir verisi alınamadı.")
    return {x["code"]: x for x in data if isinstance(x, dict) and x.get("code") and x.get("country_code")}

def origins(fetch):
    result = dict(FALLBACK_ORIGINS)
    try:
        for code, city in city_catalog(fetch).items():
            if city["country_code"] == "TR":
                result.setdefault(code, (city.get("name_translations") or {}).get("tr") or city.get("name") or code)
    except Exception:
        pass
    return sorted(({"code": k, "name": v} for k,v in result.items()), key=lambda x: x["name"])

def discover(fetch, token, origin, start, end, currency="eur", direct=False, budget=None):
    if not token:
        raise RuntimeError("Gerçek fiyatları görmek için sunucuya Travelpayouts API anahtarı tanımlanmalı.")
    if not re.fullmatch(r"[A-Z]{3}", origin) or end < start or start < date.today() or (end-start).days > 90:
        raise ValueError("Kalkış noktası ve en fazla 91 günlük tarih aralığını kontrol et.")
    if currency not in ("eur", "try", "usd"):
        raise ValueError("Geçersiz para birimi.")
    if budget is not None and (not math.isfinite(budget) or budget <= 0):
        raise ValueError("Bütçe pozitif olmalı.")
    cities = city_catalog(fetch)
    if origin not in FALLBACK_ORIGINS and cities.get(origin, {}).get("country_code") != "TR":
        raise ValueError("Türkiye'de bir kalkış noktası seç.")
    months = []
    cursor = start.replace(day=1)
    while cursor <= end:
        months.append(cursor.strftime("%Y-%m"))
        cursor = (cursor.replace(day=28)+timedelta(days=4)).replace(day=1)
    selected = {}
    partial = False
    successful = 0
    for month in months:
        for page in range(1,4):
            params = {"origin": origin, "departure_at": month, "one_way":"true", "direct":str(direct).lower(), "unique":"false", "sorting":"price", "currency":currency,"limit":1000,"page":page,"token":token}
            try:
                data = fetch(PRICE_URL+"?"+urlencode(params))
                if not isinstance(data,dict) or data.get("success") is not True or not isinstance(data.get("data"),list):
                    raise ValueError("Invalid provider response")
                if data.get("currency") and str(data["currency"]).lower() != currency:
                    raise ValueError("Currency mismatch")
            except Exception:
                partial = True
                break
            successful += 1
            rows = data["data"]
            for row in rows:
                if not isinstance(row,dict): continue
                code = row.get("destination")
                city = cities.get(code,{})
                if city.get("country_code") not in EUROPE: continue
                try:
                    dep = date.fromisoformat(str(row.get("departure_at",""))[:10])
                    price = float(row["price"])
                except (ValueError,TypeError,KeyError): continue
                if not start <= dep <= end or not math.isfinite(price) or price <= 0: continue
                if row.get("return_at") or (direct and row.get("transfers") != 0): continue
                if budget is not None and price > budget: continue
                if code in selected and selected[code]["price"] <= price: continue
                link = row.get("link") or ""
                if not isinstance(link,str): link=""
                if link.startswith("/") and not link.startswith("//"): link="https://www.aviasales.com"+link
                parsed = urlsplit(link)
                if parsed.scheme != "https" or parsed.hostname not in ("aviasales.com","www.aviasales.com"):
                    link=f"https://www.aviasales.com/search/{origin}{dep.day:02d}{dep.month:02d}{code}1"
                selected[code] = {"destination":code,"city":(city.get("name_translations") or {}).get("tr") or city.get("name") or code,"country":city["country_code"],"price":price,"date":dep.isoformat(),"origin_airport":row.get("origin_airport") or origin,"destination_airport":row.get("destination_airport") or code,"airline":row.get("airline") or "","transfers":row.get("transfers"),"link":link}
            if len(rows)<1000: break
            if page==3: partial=True
    if not successful:
        raise RuntimeError("Fiyat sağlayıcısından veri alınamadı. API erişimini kontrol et.")
    return {"results":sorted(selected.values(),key=lambda x:x["price"]), "currency":currency.upper(),"partial":partial,"source":"Travelpayouts / Aviasales","indicative":True}
