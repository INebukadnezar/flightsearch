"use strict";

// --- Переводы ---------------------------------------------------------------

const I18N = {
  ru: {
    htmlLang: "ru", locale: "ru-RU", pageTitle: "Поиск дешёвых билетов",
    title: "Поиск самого дешёвого перелёта",
    subtitle: "Минимальная цена билета между городами в заданном промежутке дат",
    from: "Откуда", to: "Куда", fromPh: "Вена", toPh: "Москва",
    swap: "Поменять местами",
    dateFrom: "Дата — с", dateTo: "Дата — по",
    search: "Найти дешевле", searching: "Ищу самые дешёвые билеты…",
    bestTitle: "Самый дешёвый вариант",
    book: "Открыть билет →", ticket: "билет →",
    direct: "прямой",
    found: (n, a, b) => `Найдено вариантов: <b>${n}</b> · ${a} → ${b}`,
    nothing: "Ничего не найдено для этого направления и дат.",
    pickCities: "Выберите города из списка подсказок.",
    reqFrom: "Укажите город отправления",
    reqTo: "Укажите город назначения",
    reqDate: "Укажите дату",
    dateOrder: "Конечная дата раньше начальной.",
    reqFailed: (m) => "Не удалось выполнить запрос: " + m,
    searchError: "Ошибка поиска.",
    demoBadge: "демо-данные · добавьте TRAVELPAYOUTS_TOKEN для реальных цен",
    footer: "Данные: агрегатор Travelpayouts / Aviasales (сканирует сотни агентств и авиакомпаний). Без токена — демо-режим.",
    flight: "рейс",
    hour: "ч", minute: "мин",
    transfers: (n) => {
      const m10 = n % 10, m100 = n % 100;
      if (m10 === 1 && m100 !== 11) return n + " пересадка";
      if (m10 >= 2 && m10 <= 4 && (m100 < 12 || m100 > 14)) return n + " пересадки";
      return n + " пересадок";
    },
  },
  en: {
    htmlLang: "en", locale: "en-GB", pageTitle: "Cheap flight finder",
    title: "Find the cheapest flight",
    subtitle: "The lowest ticket price between two cities within your date range",
    from: "From", to: "To", fromPh: "Vienna", toPh: "London",
    swap: "Swap cities",
    dateFrom: "Date — from", dateTo: "Date — to",
    search: "Find cheapest", searching: "Searching for the cheapest tickets…",
    bestTitle: "Cheapest option",
    book: "Open ticket →", ticket: "ticket →",
    direct: "direct",
    found: (n, a, b) => `Options found: <b>${n}</b> · ${a} → ${b}`,
    nothing: "Nothing found for this route and date range.",
    pickCities: "Please pick cities from the suggestions.",
    reqFrom: "Please enter a departure city",
    reqTo: "Please enter a destination city",
    reqDate: "Please choose a date",
    dateOrder: "The end date is earlier than the start date.",
    reqFailed: (m) => "Request failed: " + m,
    searchError: "Search error.",
    demoBadge: "demo data · add TRAVELPAYOUTS_TOKEN for real prices",
    footer: "Data: Travelpayouts / Aviasales aggregator (scans hundreds of agencies and airlines). Without a token — demo mode.",
    flight: "flight",
    hour: "h", minute: "min",
    transfers: (n) => (n === 1 ? "1 stop" : n + " stops"),
  },
  de: {
    htmlLang: "de", locale: "de-AT", pageTitle: "Günstige Flüge finden",
    title: "Den günstigsten Flug finden",
    subtitle: "Der niedrigste Ticketpreis zwischen zwei Städten in deinem Zeitraum",
    from: "Von", to: "Nach", fromPh: "Wien", toPh: "Berlin",
    swap: "Städte tauschen",
    dateFrom: "Datum — von", dateTo: "Datum — bis",
    search: "Günstigsten finden", searching: "Suche die günstigsten Tickets…",
    bestTitle: "Günstigste Option",
    book: "Ticket öffnen →", ticket: "Ticket →",
    direct: "Direktflug",
    found: (n, a, b) => `Gefundene Optionen: <b>${n}</b> · ${a} → ${b}`,
    nothing: "Für diese Strecke und diesen Zeitraum wurde nichts gefunden.",
    pickCities: "Bitte Städte aus den Vorschlägen auswählen.",
    reqFrom: "Bitte Abflugstadt angeben",
    reqTo: "Bitte Zielstadt angeben",
    reqDate: "Bitte ein Datum wählen",
    dateOrder: "Das Enddatum liegt vor dem Startdatum.",
    reqFailed: (m) => "Anfrage fehlgeschlagen: " + m,
    searchError: "Suchfehler.",
    demoBadge: "Demo-Daten · TRAVELPAYOUTS_TOKEN für echte Preise hinzufügen",
    footer: "Daten: Travelpayouts / Aviasales Aggregator (durchsucht hunderte Agenturen und Airlines). Ohne Token — Demo-Modus.",
    flight: "Flug",
    hour: "Std", minute: "Min",
    transfers: (n) => (n === 1 ? "1 Zwischenstopp" : n + " Zwischenstopps"),
  },
  uk: {
    htmlLang: "uk", locale: "uk-UA", pageTitle: "Пошук дешевих квитків",
    title: "Пошук найдешевшого перельоту",
    subtitle: "Мінімальна ціна квитка між містами в заданому проміжку дат",
    from: "Звідки", to: "Куди", fromPh: "Відень", toPh: "Київ",
    swap: "Поміняти місцями",
    dateFrom: "Дата — з", dateTo: "Дата — по",
    search: "Знайти дешевше", searching: "Шукаю найдешевші квитки…",
    bestTitle: "Найдешевший варіант",
    book: "Відкрити квиток →", ticket: "квиток →",
    direct: "прямий",
    found: (n, a, b) => `Знайдено варіантів: <b>${n}</b> · ${a} → ${b}`,
    nothing: "Нічого не знайдено для цього напрямку та дат.",
    pickCities: "Оберіть міста зі списку підказок.",
    reqFrom: "Вкажіть місто відправлення",
    reqTo: "Вкажіть місто призначення",
    reqDate: "Вкажіть дату",
    dateOrder: "Кінцева дата раніша за початкову.",
    reqFailed: (m) => "Не вдалося виконати запит: " + m,
    searchError: "Помилка пошуку.",
    demoBadge: "демо-дані · додайте TRAVELPAYOUTS_TOKEN для реальних цін",
    footer: "Дані: агрегатор Travelpayouts / Aviasales (сканує сотні агенцій та авіакомпаній). Без токена — демо-режим.",
    flight: "рейс",
    hour: "год", minute: "хв",
    transfers: (n) => {
      const m10 = n % 10, m100 = n % 100;
      if (m10 === 1 && m100 !== 11) return n + " пересадка";
      if (m10 >= 2 && m10 <= 4 && (m100 < 12 || m100 > 14)) return n + " пересадки";
      return n + " пересадок";
    },
  },
};

// Язык: сохранённый -> язык браузера -> ru
function detectLang() {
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
  if (!n) return t().direct;
  return t().transfers(n);
}

// --- Применение языка -------------------------------------------------------

let lastData = null; // чтобы перерисовать результаты при смене языка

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

  document.querySelectorAll("#lang-switch button").forEach((b) => {
    b.classList.toggle("active", b.dataset.lang === lang);
  });

  if (lastData) render(lastData);
}

document.getElementById("lang-switch").addEventListener("click", (e) => {
  const btn = e.target.closest("button[data-lang]");
  if (btn) applyLang(btn.dataset.lang);
});

// --- Автодополнение города --------------------------------------------------

function setupAutocomplete(inputId, suggestId, iataId) {
  const input = document.getElementById(inputId);
  const box = document.getElementById(suggestId);
  const iataEl = document.getElementById(iataId);
  let timer = null;
  let items = [];
  let active = -1;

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
      const data = await r.json();
      items = data.cities || [];
      render();
    } catch (e) { close(); }
  }

  function render() {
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
    if (e.key === "ArrowDown") { active = Math.min(active + 1, items.length - 1); render(); e.preventDefault(); }
    else if (e.key === "ArrowUp") { active = Math.max(active - 1, 0); render(); e.preventDefault(); }
    else if (e.key === "Enter" && active >= 0) { pick(items[active]); e.preventDefault(); }
    else if (e.key === "Escape") { close(); }
  });

  input.addEventListener("blur", () => setTimeout(close, 150));
  return input;
}

const fromInput = setupAutocomplete("from", "from-suggest", "from-iata");
const toInput = setupAutocomplete("to", "to-suggest", "to-iata");

document.getElementById("swap").addEventListener("click", () => {
  const v = fromInput.value, c = fromInput.dataset.code;
  fromInput.value = toInput.value; fromInput.dataset.code = toInput.dataset.code;
  toInput.value = v; toInput.dataset.code = c;
  document.getElementById("from-iata").textContent = fromInput.dataset.code;
  document.getElementById("to-iata").textContent = toInput.dataset.code;
  fromInput.setCustomValidity("");
  toInput.setCustomValidity("");
});

// --- Переводимые сообщения обязательных полей -------------------------------
// Нативный текст ("Заполните это поле") берёт язык из настроек браузера, а не
// из страницы, поэтому подменяем его своим на выбранном языке.
const REQUIRED_MSG = {
  from: "reqFrom",
  to: "reqTo",
  date_from: "reqDate",
  date_to: "reqDate",
};

Object.entries(REQUIRED_MSG).forEach(([id, key]) => {
  const el = document.getElementById(id);
  el.addEventListener("invalid", () => el.setCustomValidity(t()[key]));
  // Без сброса поле осталось бы невалидным даже после заполнения.
  el.addEventListener("input", () => el.setCustomValidity(""));
  el.addEventListener("change", () => el.setCustomValidity(""));
});

// Даты по умолчанию: сегодня .. +30 дней
const today = new Date();
const plus30 = new Date(Date.now() + 30 * 864e5);
const iso = (d) => d.toISOString().slice(0, 10);
document.getElementById("date_from").value = iso(today);
document.getElementById("date_from").min = iso(today);
document.getElementById("date_to").value = iso(plus30);
document.getElementById("date_to").min = iso(today);

// --- Поиск ------------------------------------------------------------------

const statusEl = document.getElementById("status");
const bestEl = document.getElementById("best");
const resultsEl = document.getElementById("results");
const submitBtn = document.getElementById("submit-btn");

document.getElementById("search-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const from = fromInput.dataset.code || fromInput.value.trim().toUpperCase();
  const to = toInput.dataset.code || toInput.value.trim().toUpperCase();
  const dateFrom = document.getElementById("date_from").value;
  const dateTo = document.getElementById("date_to").value;

  if (!from || !to) { showError(t().pickCities); return; }
  // Проверяем на клиенте, иначе сообщение придёт с сервера без перевода.
  if (dateTo < dateFrom) { showError(t().dateOrder); return; }

  lastData = null;
  bestEl.classList.add("hidden");
  resultsEl.innerHTML = "";
  statusEl.className = "status";
  statusEl.textContent = t().searching;
  submitBtn.disabled = true;

  try {
    const params = new URLSearchParams({ from, to, date_from: dateFrom, date_to: dateTo });
    const r = await fetch("/api/search?" + params.toString());
    const data = await r.json();
    if (!r.ok) { showError(data.error || t().searchError); return; }
    lastData = data;
    render(data);
  } catch (err) {
    showError(t().reqFailed(err.message));
  } finally {
    submitBtn.disabled = false;
  }
});

function showError(msg) {
  statusEl.className = "status error";
  statusEl.textContent = msg;
  submitBtn.disabled = false;
}

function render(data) {
  const d = t();
  if (!data.results.length || !data.cheapest) {
    statusEl.className = "status";
    statusEl.innerHTML = d.nothing + (data.demo ? demoBadge() : "");
    bestEl.classList.add("hidden");
    resultsEl.innerHTML = "";
    return;
  }

  const c = data.cheapest;
  statusEl.className = "status";
  statusEl.innerHTML =
    d.found(data.count, data.origin, data.destination) + (data.demo ? demoBadge() : "");

  bestEl.classList.remove("hidden");
  bestEl.innerHTML =
    `<h2>${d.bestTitle}</h2>` +
    `<div class="price">${money(c.price, c.currency)}</div>` +
    `<div class="meta">${fmtDate(c.date)} · ${transfers(c.transfers)}` +
    (c.airline ? ` · ${d.flight} ${c.airline}${c.flight_number || ""}` : "") +
    (c.duration ? ` · ${fmtDuration(c.duration)}` : "") + `</div>` +
    (c.link ? `<a class="book" href="${c.link}" target="_blank" rel="noopener">${d.book}</a>` : "");

  resultsEl.innerHTML = "";
  data.results.forEach((row, i) => {
    const div = document.createElement("div");
    div.className = "result" + (i === 0 ? " cheapest" : "");
    div.innerHTML =
      `<div class="r-date">${fmtDate(row.date)}</div>` +
      `<div class="r-info">${transfers(row.transfers)}` +
      (row.airline ? ` · ${row.airline}${row.flight_number || ""}` : "") +
      (row.duration ? ` · ${fmtDuration(row.duration)}` : "") +
      (row.link ? ` · <a href="${row.link}" target="_blank" rel="noopener">${d.ticket}</a>` : "") +
      `</div>` +
      `<div class="r-price">${money(row.price, row.currency)}</div>`;
    resultsEl.appendChild(div);
  });
}

function demoBadge() {
  return `<span class="demo-badge">${t().demoBadge}</span>`;
}

// Старт
applyLang(LANG);
