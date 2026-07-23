"use strict";

// --- Переводы ---------------------------------------------------------------

const I18N = {
  ru: {
    htmlLang: "ru", locale: "ru-RU", pageTitle: "Поиск дешёвых билетов",
    title: "Поиск самого дешёвого перелёта",
    subtitle: "Минимальная цена билета между городами в заданном промежутке дат",
    oneWay: "В одну сторону", roundTrip: "Туда-обратно",
    from: "Откуда", to: "Куда", fromPh: "Вена", toPh: "Москва",
    swap: "Поменять местами",
    dateFrom: "Вылет — с", dateTo: "Вылет — по",
    returnFrom: "Обратно — с", returnTo: "Обратно — по",
    stopsLabel: "Пересадки", passengersLabel: "Пассажиры", currencyLabel: "Валюта",
    stopsAny: "Любые", stopsDirect: "Только прямые",
    stopsMax1: "До 1", stopsMax2: "До 2",
    search: "Найти дешевле", searching: "Ищу самые дешёвые билеты…",
    bestTitle: "Самый дешёвый вариант",
    book: "Открыть билет →", ticket: "билет →",
    direct: "прямой", outbound: "туда", returnOn: "обратно",
    perPerson: "за пассажира",
    share: "Скопировать ссылку", shareCopied: "Ссылка скопирована",
    shareFailed: "Не удалось скопировать — скопируйте адрес из строки браузера",
    found: (n, a, b) => `Найдено вариантов: <b>${n}</b> · ${a} → ${b}`,
    nothing: "Ничего не найдено для этого направления и дат.",
    pickCities: "Выберите города из списка подсказок.",
    reqFrom: "Укажите город отправления",
    reqTo: "Укажите город назначения",
    reqDate: "Укажите дату",
    reqFailed: (m) => "Не удалось выполнить запрос: " + m,
    searchError: "Ошибка поиска.",
    demoBadge: "демо-данные · добавьте TRAVELPAYOUTS_TOKEN для реальных цен",
    footer: "Данные: агрегатор Travelpayouts / Aviasales (сканирует сотни агентств и авиакомпаний). Без токена — демо-режим.",
    flight: "рейс",
    hour: "ч", minute: "мин",
    errors: {
      bad_dates: "Проверьте даты.",
      no_cities: "Укажите город отправления и назначения.",
      date_order: "Конечная дата раньше начальной.",
      range_too_big: "Диапазон дат слишком большой (максимум 1 год).",
      return_before_departure: "Возврат не может быть раньше вылета.",
      too_many_months: "Слишком широкий диапазон — сузьте даты.",
      upstream: "Сервис цен временно недоступен. Попробуйте ещё раз.",
    },
    transfers: (n) => plural3(n, "пересадка", "пересадки", "пересадок"),
    passengersWord: (n) => plural3(n, "пассажир", "пассажира", "пассажиров"),
  },
  en: {
    htmlLang: "en", locale: "en-GB", pageTitle: "Cheap flight finder",
    title: "Find the cheapest flight",
    subtitle: "The lowest ticket price between two cities within your date range",
    oneWay: "One way", roundTrip: "Round trip",
    from: "From", to: "To", fromPh: "Vienna", toPh: "London",
    swap: "Swap cities",
    dateFrom: "Depart — from", dateTo: "Depart — to",
    returnFrom: "Return — from", returnTo: "Return — to",
    stopsLabel: "Stops", passengersLabel: "Passengers", currencyLabel: "Currency",
    stopsAny: "Any", stopsDirect: "Direct only",
    stopsMax1: "Up to 1", stopsMax2: "Up to 2",
    search: "Find cheapest", searching: "Searching for the cheapest tickets…",
    bestTitle: "Cheapest option",
    book: "Open ticket →", ticket: "ticket →",
    direct: "direct", outbound: "outbound", returnOn: "back",
    perPerson: "per passenger",
    share: "Copy link", shareCopied: "Link copied",
    shareFailed: "Copy failed — copy the address from your browser bar",
    found: (n, a, b) => `Options found: <b>${n}</b> · ${a} → ${b}`,
    nothing: "Nothing found for this route and date range.",
    pickCities: "Please pick cities from the suggestions.",
    reqFrom: "Please enter a departure city",
    reqTo: "Please enter a destination city",
    reqDate: "Please choose a date",
    reqFailed: (m) => "Request failed: " + m,
    searchError: "Search error.",
    demoBadge: "demo data · add TRAVELPAYOUTS_TOKEN for real prices",
    footer: "Data: Travelpayouts / Aviasales aggregator (scans hundreds of agencies and airlines). Without a token — demo mode.",
    flight: "flight",
    hour: "h", minute: "min",
    errors: {
      bad_dates: "Please check the dates.",
      no_cities: "Please provide both cities.",
      date_order: "The end date is earlier than the start date.",
      range_too_big: "Date range is too large (max 1 year).",
      return_before_departure: "The return cannot be before the departure.",
      too_many_months: "Range too wide — please narrow the dates.",
      upstream: "The price service is temporarily unavailable. Please try again.",
    },
    transfers: (n) => (n === 1 ? "1 stop" : n + " stops"),
    passengersWord: (n) => (n === 1 ? "1 passenger" : n + " passengers"),
  },
  de: {
    htmlLang: "de", locale: "de-AT", pageTitle: "Günstige Flüge finden",
    title: "Den günstigsten Flug finden",
    subtitle: "Der niedrigste Ticketpreis zwischen zwei Städten in deinem Zeitraum",
    oneWay: "Einfach", roundTrip: "Hin und zurück",
    from: "Von", to: "Nach", fromPh: "Wien", toPh: "Berlin",
    swap: "Städte tauschen",
    dateFrom: "Hinflug — von", dateTo: "Hinflug — bis",
    returnFrom: "Rückflug — von", returnTo: "Rückflug — bis",
    stopsLabel: "Stopps", passengersLabel: "Passagiere", currencyLabel: "Währung",
    stopsAny: "Beliebig", stopsDirect: "Nur Direktflüge",
    stopsMax1: "Bis zu 1", stopsMax2: "Bis zu 2",
    search: "Günstigsten finden", searching: "Suche die günstigsten Tickets…",
    bestTitle: "Günstigste Option",
    book: "Ticket öffnen →", ticket: "Ticket →",
    direct: "Direktflug", outbound: "hin", returnOn: "zurück",
    perPerson: "pro Passagier",
    share: "Link kopieren", shareCopied: "Link kopiert",
    shareFailed: "Kopieren fehlgeschlagen — Adresse aus der Browserzeile kopieren",
    found: (n, a, b) => `Gefundene Optionen: <b>${n}</b> · ${a} → ${b}`,
    nothing: "Für diese Strecke und diesen Zeitraum wurde nichts gefunden.",
    pickCities: "Bitte Städte aus den Vorschlägen auswählen.",
    reqFrom: "Bitte Abflugstadt angeben",
    reqTo: "Bitte Zielstadt angeben",
    reqDate: "Bitte ein Datum wählen",
    reqFailed: (m) => "Anfrage fehlgeschlagen: " + m,
    searchError: "Suchfehler.",
    demoBadge: "Demo-Daten · TRAVELPAYOUTS_TOKEN für echte Preise hinzufügen",
    footer: "Daten: Travelpayouts / Aviasales Aggregator (durchsucht hunderte Agenturen und Airlines). Ohne Token — Demo-Modus.",
    flight: "Flug",
    hour: "Std", minute: "Min",
    errors: {
      bad_dates: "Bitte die Daten prüfen.",
      no_cities: "Bitte beide Städte angeben.",
      date_order: "Das Enddatum liegt vor dem Startdatum.",
      range_too_big: "Zeitraum zu groß (max. 1 Jahr).",
      return_before_departure: "Der Rückflug kann nicht vor dem Hinflug liegen.",
      too_many_months: "Zeitraum zu weit — bitte eingrenzen.",
      upstream: "Der Preisdienst ist vorübergehend nicht erreichbar. Bitte erneut versuchen.",
    },
    transfers: (n) => (n === 1 ? "1 Zwischenstopp" : n + " Zwischenstopps"),
    passengersWord: (n) => (n === 1 ? "1 Passagier" : n + " Passagiere"),
  },
  uk: {
    htmlLang: "uk", locale: "uk-UA", pageTitle: "Пошук дешевих квитків",
    title: "Пошук найдешевшого перельоту",
    subtitle: "Мінімальна ціна квитка між містами в заданому проміжку дат",
    oneWay: "В один бік", roundTrip: "Туди-назад",
    from: "Звідки", to: "Куди", fromPh: "Відень", toPh: "Київ",
    swap: "Поміняти місцями",
    dateFrom: "Виліт — з", dateTo: "Виліт — по",
    returnFrom: "Назад — з", returnTo: "Назад — по",
    stopsLabel: "Пересадки", passengersLabel: "Пасажири", currencyLabel: "Валюта",
    stopsAny: "Будь-які", stopsDirect: "Лише прямі",
    stopsMax1: "До 1", stopsMax2: "До 2",
    search: "Знайти дешевше", searching: "Шукаю найдешевші квитки…",
    bestTitle: "Найдешевший варіант",
    book: "Відкрити квиток →", ticket: "квиток →",
    direct: "прямий", outbound: "туди", returnOn: "назад",
    perPerson: "за пасажира",
    share: "Скопіювати посилання", shareCopied: "Посилання скопійовано",
    shareFailed: "Не вдалося скопіювати — скопіюйте адресу з рядка браузера",
    found: (n, a, b) => `Знайдено варіантів: <b>${n}</b> · ${a} → ${b}`,
    nothing: "Нічого не знайдено для цього напрямку та дат.",
    pickCities: "Оберіть міста зі списку підказок.",
    reqFrom: "Вкажіть місто відправлення",
    reqTo: "Вкажіть місто призначення",
    reqDate: "Вкажіть дату",
    reqFailed: (m) => "Не вдалося виконати запит: " + m,
    searchError: "Помилка пошуку.",
    demoBadge: "демо-дані · додайте TRAVELPAYOUTS_TOKEN для реальних цін",
    footer: "Дані: агрегатор Travelpayouts / Aviasales (сканує сотні агенцій та авіакомпаній). Без токена — демо-режим.",
    flight: "рейс",
    hour: "год", minute: "хв",
    errors: {
      bad_dates: "Перевірте дати.",
      no_cities: "Вкажіть обидва міста.",
      date_order: "Кінцева дата раніша за початкову.",
      range_too_big: "Діапазон завеликий (максимум 1 рік).",
      return_before_departure: "Повернення не може бути раніше вильоту.",
      too_many_months: "Занадто широкий діапазон — звузьте дати.",
      upstream: "Сервіс цін тимчасово недоступний. Спробуйте ще раз.",
    },
    transfers: (n) => plural3(n, "пересадка", "пересадки", "пересадок"),
    passengersWord: (n) => plural3(n, "пасажир", "пасажири", "пасажирів"),
  },
};

// Славянские языки: три формы (1 / 2-4 / 5+), с исключением для 11-14.
function plural3(n, one, few, many) {
  const m10 = n % 10, m100 = n % 100;
  if (m10 === 1 && m100 !== 11) return n + " " + one;
  if (m10 >= 2 && m10 <= 4 && (m100 < 12 || m100 > 14)) return n + " " + few;
  return n + " " + many;
}

function detectLang() {
  const fromUrl = new URLSearchParams(location.search).get("lang");
  if (fromUrl && I18N[fromUrl]) return fromUrl;
  const saved = localStorage.getItem("flightsearch_lang");
  if (saved && I18N[saved]) return saved;
  const nav = (navigator.language || "ru").slice(0, 2).toLowerCase();
  return I18N[nav] ? nav : "ru";
}
let LANG = detectLang();
const t = () => I18N[LANG];

// --- Форматирование ---------------------------------------------------------

const CUR = { EUR: "€", USD: "$", RUB: "₽", UAH: "₴", GBP: "£", PLN: "zł" };
function money(price, cur) {
  if (price == null) return "—";
  const sym = CUR[cur] || cur + " ";
  return sym + Number(price).toLocaleString(t().locale);
}
function fmtDate(iso) {
  const d = new Date(iso + "T00:00:00");
  return d.toLocaleDateString(t().locale, { day: "numeric", month: "short", weekday: "short" });
}
function fmtDuration(min) {
  if (!min) return "";
  const h = Math.floor(min / 60), m = min % 60;
  return (h ? h + " " + t().hour + " " : "") + (m ? m + " " + t().minute : "");
}
function transfers(n) {
  return n ? t().transfers(n) : t().direct;
}

// --- Элементы ---------------------------------------------------------------

const $ = (id) => document.getElementById(id);
const fromEl = $("from"), toEl = $("to");
const dateFromEl = $("date_from"), dateToEl = $("date_to");
const returnFromEl = $("return_from"), returnToEl = $("return_to");
const returnRow = $("return-row");
const stopsEl = $("max_transfers"), paxEl = $("passengers"), currencyEl = $("currency");
const statusEl = $("status"), bestEl = $("best"), resultsEl = $("results");
const resultsHead = $("results-head"), shareNote = $("share-note");
const submitBtn = $("submit-btn");

let TRIP = "oneway";
let lastData = null;

// --- Применение языка -------------------------------------------------------

function fillSelect(el, options) {
  const prev = el.value;
  el.innerHTML = "";
  for (const [value, label] of options) {
    const o = document.createElement("option");
    o.value = value;
    o.textContent = label;
    el.appendChild(o);
  }
  if (prev !== "" && [...el.options].some((o) => o.value === prev)) el.value = prev;
}

function applyLang(lang) {
  LANG = lang;
  localStorage.setItem("flightsearch_lang", lang);
  const d = t();

  document.documentElement.lang = d.htmlLang;
  document.title = d.pageTitle;

  document.querySelectorAll("[data-i18n]").forEach((el) => {
    el.textContent = d[el.dataset.i18n] || "";
  });
  document.querySelectorAll("[data-i18n-ph]").forEach((el) => {
    el.placeholder = d[el.dataset.i18nPh] || "";
  });
  document.querySelectorAll("[data-i18n-title]").forEach((el) => {
    el.title = d[el.dataset.i18nTitle] || "";
  });

  fillSelect(stopsEl, [
    ["", d.stopsAny], ["0", d.stopsDirect], ["1", d.stopsMax1], ["2", d.stopsMax2],
  ]);
  fillSelect(
    paxEl,
    Array.from({ length: 9 }, (_, i) => [String(i + 1), d.passengersWord(i + 1)])
  );

  document.querySelectorAll("#lang-switch button").forEach((b) => {
    b.classList.toggle("active", b.dataset.lang === lang);
  });
  shareNote.textContent = "";

  if (lastData) render(lastData);
}

$("lang-switch").addEventListener("click", (e) => {
  const btn = e.target.closest("button[data-lang]");
  if (btn) applyLang(btn.dataset.lang);
});

// --- Тип поездки ------------------------------------------------------------

function setTrip(trip) {
  TRIP = trip === "round" ? "round" : "oneway";
  const round = TRIP === "round";
  returnRow.classList.toggle("hidden", !round);
  returnFromEl.required = round;
  returnToEl.required = round;
  document.querySelectorAll("#trip-tabs button").forEach((b) => {
    b.classList.toggle("active", b.dataset.trip === TRIP);
  });
  if (round && !returnFromEl.value) {
    // По умолчанию — неделя после начала вылета.
    const base = dateFromEl.value ? new Date(dateFromEl.value + "T00:00:00") : new Date();
    returnFromEl.value = iso(new Date(base.getTime() + 7 * 864e5));
    returnToEl.value = iso(new Date(base.getTime() + 14 * 864e5));
  }
}

$("trip-tabs").addEventListener("click", (e) => {
  const btn = e.target.closest("button[data-trip]");
  if (btn) setTrip(btn.dataset.trip);
});

// --- Автодополнение города --------------------------------------------------

function setupAutocomplete(inputId, suggestId, iataId) {
  const input = $(inputId);
  const box = $(suggestId);
  const iataEl = $(iataId);
  let timer = null, items = [], active = -1;

  // Поля всегда пустые при загрузке — браузер иначе восстанавливает
  // прошлый ввод, и подсказка-плейсхолдер не видна.
  input.value = "";
  input.dataset.code = "";
  iataEl.textContent = "";

  function close() { box.classList.remove("open"); box.innerHTML = ""; active = -1; }

  function pick(item) {
    input.value = item.name;
    input.dataset.code = item.code;
    iataEl.textContent = item.code;
    // Значение проставлено программно — события input не будет,
    // поэтому снимаем флаг невалидности вручную.
    input.setCustomValidity("");
    close();
  }

  async function query(term) {
    try {
      const r = await fetch(
        "/api/cities?term=" + encodeURIComponent(term) + "&locale=" + encodeURIComponent(LANG)
      );
      items = (await r.json()).cities || [];
      renderList();
    } catch (e) { close(); }
  }

  function renderList() {
    if (!items.length) { close(); return; }
    box.innerHTML = "";
    items.forEach((it, i) => {
      const li = document.createElement("li");
      if (i === active) li.classList.add("active");
      li.innerHTML =
        `<span>${it.name}<span class="country"> ${it.country || ""}</span></span>` +
        `<span class="code">${it.code}</span>`;
      li.addEventListener("mousedown", (e) => { e.preventDefault(); pick(it); });
      box.appendChild(li);
    });
    box.classList.add("open");
  }

  input.addEventListener("input", () => {
    input.dataset.code = "";
    iataEl.textContent = "";
    const term = input.value.trim();
    clearTimeout(timer);
    if (term.length < 2) { close(); return; }
    timer = setTimeout(() => query(term), 220);
  });

  input.addEventListener("keydown", (e) => {
    if (!box.classList.contains("open")) return;
    if (e.key === "ArrowDown") { active = Math.min(active + 1, items.length - 1); renderList(); e.preventDefault(); }
    else if (e.key === "ArrowUp") { active = Math.max(active - 1, 0); renderList(); e.preventDefault(); }
    else if (e.key === "Enter" && active >= 0) { pick(items[active]); e.preventDefault(); }
    else if (e.key === "Escape") close();
  });

  input.addEventListener("blur", () => setTimeout(close, 150));
  input.pickByCode = async (code) => {
    input.dataset.code = code;
    input.value = code;
    iataEl.textContent = code;
    try {                                  // подставляем красивое название
      const r = await fetch("/api/cities?term=" + encodeURIComponent(code) +
                            "&locale=" + encodeURIComponent(LANG));
      const hit = ((await r.json()).cities || []).find((c) => c.code === code);
      if (hit && input.dataset.code === code) input.value = hit.name;
    } catch (e) { /* код в поле — уже достаточно */ }
  };
  return input;
}

const fromInput = setupAutocomplete("from", "from-suggest", "from-iata");
const toInput = setupAutocomplete("to", "to-suggest", "to-iata");

$("swap").addEventListener("click", () => {
  const v = fromInput.value, c = fromInput.dataset.code;
  fromInput.value = toInput.value; fromInput.dataset.code = toInput.dataset.code;
  toInput.value = v; toInput.dataset.code = c;
  $("from-iata").textContent = fromInput.dataset.code;
  $("to-iata").textContent = toInput.dataset.code;
  fromInput.setCustomValidity("");
  toInput.setCustomValidity("");
});

// --- Переводимые сообщения обязательных полей -------------------------------
// Нативный текст ("Заполните это поле") берёт язык из настроек браузера, а не
// из страницы, поэтому подменяем его своим на выбранном языке.
const REQUIRED_MSG = {
  from: "reqFrom", to: "reqTo",
  date_from: "reqDate", date_to: "reqDate",
  return_from: "reqDate", return_to: "reqDate",
};

Object.entries(REQUIRED_MSG).forEach(([id, key]) => {
  const el = $(id);
  el.addEventListener("invalid", () => el.setCustomValidity(t()[key]));
  // Без сброса поле осталось бы невалидным даже после заполнения.
  el.addEventListener("input", () => el.setCustomValidity(""));
  el.addEventListener("change", () => el.setCustomValidity(""));
});

// --- Даты по умолчанию ------------------------------------------------------

const iso = (d) => d.toISOString().slice(0, 10);
const today = new Date();
dateFromEl.value = iso(today);
dateToEl.value = iso(new Date(Date.now() + 30 * 864e5));
[dateFromEl, dateToEl, returnFromEl, returnToEl].forEach((el) => (el.min = iso(today)));

// --- Синхронизация с адресной строкой ---------------------------------------

function currentParams() {
  const p = new URLSearchParams({
    from: fromInput.dataset.code || fromInput.value.trim().toUpperCase(),
    to: toInput.dataset.code || toInput.value.trim().toUpperCase(),
    date_from: dateFromEl.value,
    date_to: dateToEl.value,
    trip: TRIP,
    currency: currencyEl.value,
    passengers: paxEl.value,
    lang: LANG,
  });
  if (TRIP === "round") {
    p.set("return_from", returnFromEl.value);
    p.set("return_to", returnToEl.value);
  }
  if (stopsEl.value !== "") p.set("max_transfers", stopsEl.value);
  return p;
}

async function restoreFromUrl() {
  const p = new URLSearchParams(location.search);
  if (!p.get("from") || !p.get("to")) return false;

  setTrip(p.get("trip") || "oneway");
  if (p.get("date_from")) dateFromEl.value = p.get("date_from");
  if (p.get("date_to")) dateToEl.value = p.get("date_to");
  if (p.get("return_from")) returnFromEl.value = p.get("return_from");
  if (p.get("return_to")) returnToEl.value = p.get("return_to");
  if (p.get("currency")) currencyEl.value = p.get("currency");
  if (p.get("passengers")) paxEl.value = p.get("passengers");
  stopsEl.value = p.get("max_transfers") ?? "";

  // Даты из ссылки могут быть в прошлом — иначе min заблокирует отправку.
  [dateFromEl, dateToEl, returnFromEl, returnToEl].forEach((el) => (el.min = ""));

  await Promise.all([
    fromInput.pickByCode(p.get("from").toUpperCase()),
    toInput.pickByCode(p.get("to").toUpperCase()),
  ]);
  return true;
}

$("share-btn").addEventListener("click", async () => {
  const url = location.origin + location.pathname + "?" + currentParams().toString();
  try {
    await navigator.clipboard.writeText(url);
    shareNote.textContent = t().shareCopied;
  } catch (e) {
    history.replaceState(null, "", url);
    shareNote.textContent = t().shareFailed;
  }
  setTimeout(() => (shareNote.textContent = ""), 4000);
});

// --- Поиск ------------------------------------------------------------------

async function runSearch() {
  const params = currentParams();
  if (!params.get("from") || !params.get("to")) { showError(t().pickCities); return; }
  if (dateToEl.value < dateFromEl.value) { showError(t().errors.date_order); return; }
  if (TRIP === "round" && returnToEl.value < returnFromEl.value) {
    showError(t().errors.date_order); return;
  }

  lastData = null;
  bestEl.classList.add("hidden");
  resultsHead.classList.add("hidden");
  resultsEl.innerHTML = "";
  statusEl.className = "status";
  statusEl.textContent = t().searching;
  submitBtn.disabled = true;

  // Ссылку обновляем сразу — результат можно сохранить или отправить.
  history.replaceState(null, "", location.pathname + "?" + params.toString());

  try {
    const r = await fetch("/api/search?" + params.toString());
    const data = await r.json();
    if (!r.ok) {
      showError((data.error_code && t().errors[data.error_code]) || data.error || t().searchError);
      return;
    }
    lastData = data;
    render(data);
  } catch (err) {
    showError(t().reqFailed(err.message));
  } finally {
    submitBtn.disabled = false;
  }
}

$("search-form").addEventListener("submit", (e) => {
  e.preventDefault();
  runSearch();
});

function showError(msg) {
  statusEl.className = "status error";
  statusEl.textContent = msg;
  submitBtn.disabled = false;
}

// У перелёта туда-обратно пересадки и время у каждого направления свои,
// поэтому показываем их раздельно, а не одним числом.
function legs(row, d) {
  const out = [transfers(row.transfers), fmtDuration(row.duration)].filter(Boolean).join(", ");
  if (row.return_date == null) return out;
  const back = [transfers(row.return_transfers), fmtDuration(row.duration_back)]
    .filter(Boolean).join(", ");
  return `${d.outbound}: ${out} · ${d.returnOn}: ${back}`;
}

function meta(row, d) {
  let s = fmtDate(row.date);
  if (row.return_date) s += ` → ${fmtDate(row.return_date)}`;
  s += ` · ${legs(row, d)}`;
  if (row.airline) s += ` · ${d.flight} ${row.airline}${row.flight_number || ""}`;
  return s;
}

function render(data) {
  const d = t();
  if (!data.results.length || !data.cheapest) {
    statusEl.className = "status";
    statusEl.innerHTML = d.nothing + (data.demo ? demoBadge() : "");
    bestEl.classList.add("hidden");
    resultsHead.classList.add("hidden");
    resultsEl.innerHTML = "";
    return;
  }

  const c = data.cheapest;
  // Агрегатор отдаёт цену за одного — для группы это надо сказать прямо.
  const perPerson = data.passengers > 1 ? ` <span class="per-person">${d.perPerson}</span>` : "";

  statusEl.className = "status";
  statusEl.innerHTML =
    d.found(data.count, data.origin, data.destination) + (data.demo ? demoBadge() : "");

  bestEl.classList.remove("hidden");
  bestEl.innerHTML =
    `<h2>${d.bestTitle}</h2>` +
    `<div class="price">${money(c.price, c.currency)}${perPerson}</div>` +
    `<div class="meta">${meta(c, d)}</div>` +
    (c.link ? `<a class="book" href="${c.link}" target="_blank" rel="noopener">${d.book}</a>` : "");

  resultsHead.classList.remove("hidden");
  resultsEl.innerHTML = "";
  data.results.forEach((row, i) => {
    const div = document.createElement("div");
    div.className = "result" + (i === 0 ? " cheapest" : "");
    div.innerHTML =
      `<div class="r-date">${fmtDate(row.date)}` +
      (row.return_date ? `<span class="r-back">${d.returnOn} ${fmtDate(row.return_date)}</span>` : "") +
      `</div>` +
      `<div class="r-info">${legs(row, d)}` +
      (row.airline ? ` · ${row.airline}${row.flight_number || ""}` : "") +
      (row.link ? ` · <a href="${row.link}" target="_blank" rel="noopener">${d.ticket}</a>` : "") +
      `</div>` +
      `<div class="r-price">${money(row.price, row.currency)}</div>`;
    resultsEl.appendChild(div);
  });
}

function demoBadge() {
  return `<span class="demo-badge">${t().demoBadge}</span>`;
}

// --- Старт ------------------------------------------------------------------

applyLang(LANG);
setTrip("oneway");
restoreFromUrl().then((restored) => {
  if (restored) runSearch();
});
