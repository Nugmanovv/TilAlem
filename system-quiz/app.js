const labels = {
  kk: {
    quiz: "Тест", bank: "Сұрақтар банкі", heroTag: "Оқу платформасы",
    heroTitle: "Жүйелік бағдарламалау",
    heroDescription: "400 сұрақтан тұратын жинақпен біліміңізді тексеріңіз. Жаттығу жасаңыз немесе емтихан режимін таңдаңыз.",
    settings: "Сеанс баптаулары", mode: "Режим", practice: "Жаттығу", exam: "Емтихан",
    count: "Сұрақ саны", all400: "Барлығы · 400", shuffle: "Аралас рет", newSession: "Жаңа сеанс",
    bankTitle: "Сұрақтар банкі", questions: "сұрақ", openBank: "Банкті ашу",
    bankKicker: "Толық жинақ", search: "Нөмір, сұрақ немесе жауап бойынша іздеу",
    footer: "Жүйелік бағдарламалау · Оқу тесті",
    question: "Сұрақ", of: "/", previous: "Артқа", next: "Келесі", finish: "Аяқтау",
    correct: "Дұрыс жауап", incorrect: "Қате жауап", rightAnswer: "Дұрыс жауап",
    choose: "Бір жауапты таңдаңыз", shortcut: "Жылдам таңдау · 1–5",
    result: "Сеанс аяқталды", score: "Дұрыс жауаптар", review: "Жауаптарды қарау",
    retry: "Қателерді қайталау", restart: "Жаңа тест", yourAnswer: "Сіздің жауабыңыз",
    noAnswer: "Жауап берілмеді", showOptions: "Нұсқалар мен жауап",
    practiceHere: "Осы жерден бастау", noResults: "Сұрауға сәйкес сұрақ табылмады.",
    page: "Бет", loadError: "Сұрақтар жүктелмеді. Бетті қайта ашып көріңіз.",
    retryLoad: "Қайта жүктеу", resetConfirm: "Ағымдағы сеансты жаңа сеанспен ауыстырасыз ба?",
    allAnswers: "Барлық жауап", progress: "Орындалғаны", selected: "Таңдалды"
  },
  ru: {
    quiz: "Тест", bank: "Банк вопросов", heroTag: "Учебная платформа",
    heroTitle: "Системное программирование",
    heroDescription: "Проверьте знания по 400 вопросам. Выберите тренировку или пройдите тест в режиме экзамена.",
    settings: "Настройки сеанса", mode: "Режим", practice: "Тренировка", exam: "Экзамен",
    count: "Количество вопросов", all400: "Все · 400", shuffle: "Случайный порядок", newSession: "Новый сеанс",
    bankTitle: "Банк вопросов", questions: "вопросов", openBank: "Открыть банк",
    bankKicker: "Полная коллекция", search: "Поиск по номеру, вопросу или ответу",
    footer: "Системное программирование · Учебный тест",
    question: "Вопрос", of: "/", previous: "Назад", next: "Далее", finish: "Завершить",
    correct: "Верно", incorrect: "Неверно", rightAnswer: "Правильный ответ",
    choose: "Выберите один ответ", shortcut: "Быстрый выбор · 1–5",
    result: "Сеанс завершён", score: "Правильные ответы", review: "Посмотреть ответы",
    retry: "Повторить ошибки", restart: "Новый тест", yourAnswer: "Ваш ответ",
    noAnswer: "Без ответа", showOptions: "Варианты и ответ",
    practiceHere: "Начать с этого вопроса", noResults: "По вашему запросу ничего не найдено.",
    page: "Страница", loadError: "Не удалось загрузить вопросы. Попробуйте обновить страницу.",
    retryLoad: "Обновить", resetConfirm: "Заменить текущий сеанс новым?",
    allAnswers: "Все ответы", progress: "Выполнено", selected: "Выбрано"
  }
};
const $ = id => document.getElementById(id);
const letters = "ABCDE";
const storageKey = "systemquiz-session-v1";
let language = "kk";
let questions = [];
let byId = new Map();
let session = null;
let view = "quiz";
let bankPage = 0;
const pageSize = 12;
const t = key => labels[language][key] || key;
function questionCount(n) {
  if (language === "kk") return n + " сұрақ";
  const last = n % 10, lastTwo = n % 100;
  const word = lastTwo >= 11 && lastTwo <= 14 ? "вопросов" :
    last === 1 ? "вопрос" : last >= 2 && last <= 4 ? "вопроса" : "вопросов";
  return n + " " + word;
}

function readSaved(key) {
  try { return JSON.parse(localStorage.getItem(key)); } catch { return null; }
}
function save(key, value) {
  try { localStorage.setItem(key, JSON.stringify(value)); } catch { /* Storage may be unavailable. */ }
}
function element(tag, className = "", text = "") {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text) node.textContent = text;
  return node;
}
function icon(name) {
  const svg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
  svg.setAttribute("class", "icon");
  svg.setAttribute("aria-hidden", "true");
  const use = document.createElementNS("http://www.w3.org/2000/svg", "use");
  use.setAttribute("href", "#i-" + name);
  svg.append(use);
  return svg;
}
function action(text, className, handler, iconName) {
  const button = element("button", className, text);
  button.type = "button";
  if (iconName) button.append(icon(iconName));
  button.addEventListener("click", handler);
  return button;
}
function announce(text) { $("announcement").textContent = text; }
function applyLanguage() {
  document.documentElement.lang = language;
  document.title = "SystemQuiz — " + t("heroTitle");
  document.querySelectorAll("[data-i18n]").forEach(node => { node.textContent = t(node.dataset.i18n); });
  document.querySelectorAll("[data-lang]").forEach(node => {
    const active = node.dataset.lang === language;
    node.classList.toggle("active", active);
    node.setAttribute("aria-pressed", String(active));
  });
  $("search").placeholder = t("search");
  $("search").setAttribute("aria-label", t("search"));
}
function shuffle(items) {
  const result = items.slice();
  for (let i = result.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1));
    [result[i], result[j]] = [result[j], result[i]];
  }
  return result;
}
function config() {
  return { mode: $("mode").value, count: Number($("count").value), shuffle: $("shuffle").checked };
}
function setConfig(config) {
  $("mode").value = config.mode === "exam" ? "exam" : "practice";
  $("count").value = [10,20,40,400].includes(config.count) ? String(config.count) : "20";
  $("shuffle").checked = Boolean(config.shuffle);
}
function persist() { if (session) save(storageKey, session); }
function validSession(s) {
  return s && ["practice","exam"].includes(s.mode) && Array.isArray(s.order) &&
    s.order.length > 0 && new Set(s.order).size === s.order.length &&
    s.order.every(id => byId.has(id)) && s.answers && typeof s.answers === "object" &&
    Number.isInteger(s.pos) && s.pos >= 0 && s.pos < s.order.length;
}
function startSession(options = {}) {
  const settings = options.config || config();
  let order = questions.map(q => q.id);
  if (options.ids) {
    order = options.ids.slice();
  } else if (options.from) {
    const at = order.indexOf(options.from);
    order = order.slice(at).concat(order.slice(0, at)).slice(0, settings.count);
  } else {
    if (settings.shuffle) order = shuffle(order);
    order = order.slice(0, settings.count);
  }
  session = { mode: settings.mode, config: settings, order, answers: {}, pos: 0, done: false };
  setConfig(settings);
  persist();
  showView("quiz");
  renderQuiz();
}
function showView(next) {
  view = next;
  $("quiz-view").hidden = next !== "quiz";
  $("bank-view").hidden = next !== "bank";
  for (const name of ["quiz","bank"]) {
    const button = $("nav-" + name);
    button.classList.toggle("active", name === next);
    if (name === next) button.setAttribute("aria-current", "page");
    else button.removeAttribute("aria-current");
  }
  if (next === "bank") renderBank();
}
function answerOf(id) {
  const value = session.answers[id];
  return Number.isInteger(value) && value >= 0 && value < 5 ? value : null;
}
function selectAnswer(index) {
  if (!session || session.done || view !== "quiz") return;
  const id = session.order[session.pos];
  if (answerOf(id) !== null || !Number.isInteger(index) || index < 0 || index > 4) return;
  session.answers[id] = index;
  persist();
  renderQuiz();
  const selected = $("option-" + index);
  if (selected) selected.focus({preventScroll: true});
  const q = byId.get(id);
  const right = q.answer;
  const rightText = letters[right] + ") " + q.options[right].text;
  announce(index === right ? t("correct") + " · " + rightText :
    t("incorrect") + ". " + t("rightAnswer") + " — " + rightText);
  const feedback = $("answer-feedback");
  if (feedback) feedback.scrollIntoView({block:"nearest"});
}
function move(delta) {
  if (!session || session.done) return;
  if (delta > 0 && answerOf(session.order[session.pos]) === null) return;
  const next = session.pos + delta;
  if (next < 0) return;
  if (next >= session.order.length) {
    if (session.order.some(id => answerOf(id) === null)) {
      session.pos = session.order.findIndex(id => answerOf(id) === null);
    } else session.done = true;
  } else session.pos = next;
  persist();
  renderQuiz();
  const heading = document.querySelector("#quiz-card .question-title, #quiz-card .result h2");
  if (heading) {
    heading.tabIndex = -1;
    heading.focus({preventScroll: true});
    if (heading.getBoundingClientRect().top < 0) heading.scrollIntoView({block: "start"});
  }
}
function renderQuiz() {
  if (!session) return;
  const card = $("quiz-card");
  card.replaceChildren();
  if (session.done) { renderResult(card); return; }
  const id = session.order[session.pos];
  const q = byId.get(id);
  const answer = answerOf(id);
  const revealed = answer !== null;
  const meta = element("div", "quiz-meta");
  meta.append(element("span", "chip", t(session.mode)),
    element("span", "progress-label", (session.pos + 1) + " / " + session.order.length));
  const track = element("div", "progress-track");
  track.setAttribute("role", "progressbar");
  track.setAttribute("aria-label", t("progress"));
  const completed = session.order.filter(n => answerOf(n) !== null).length;
  track.setAttribute("aria-valuemin", "0");
  track.setAttribute("aria-valuemax", String(session.order.length));
  track.setAttribute("aria-valuenow", String(completed));
  const fill = element("div", "progress-fill");
  fill.style.width = (completed / session.order.length * 100) + "%";
  track.append(fill);
  card.append(meta, track, element("div", "question-number", t("question") + " № " + id),
    element("h2", "question-title", q.text));
  const options = element("div", "options");
  options.setAttribute("role", "group");
  options.setAttribute("aria-label", t("choose"));
  q.options.forEach((option, index) => {
    const button = element("button", "option");
    button.type = "button";
    button.id = "option-" + index;
    button.setAttribute("aria-pressed", String(answer === index));
    button.classList.toggle("selected", answer === index);
    if (revealed) {
      button.classList.toggle("correct", index === q.answer);
      button.classList.toggle("incorrect", answer === index && index !== q.answer);
      button.setAttribute("aria-disabled", "true");
    }
    button.append(element("span", "option-key", letters[index]), element("span", "option-text", option.text));
    if (revealed && index === q.answer) button.append(icon("check"));
    button.addEventListener("click", () => selectAnswer(index));
    options.append(button);
    if (revealed && index === answer) {
      const good = answer === q.answer;
      const rightText = letters[q.answer] + ") " + q.options[q.answer].text;
      const message = good ? t("correct") + " · " + rightText :
        t("incorrect") + " · " + t("rightAnswer") + " — " + rightText;
      const feedback = element("div", "feedback " + (good ? "good" : "bad"), message);
      feedback.id = "answer-feedback";
      options.append(feedback);
    }
  });
  card.append(options);
  const actions = element("div", "quiz-actions");
  const prev = action(t("previous"), "secondary", () => move(-1), "back");
  prev.disabled = session.pos === 0;
  const next = action(t(session.pos === session.order.length - 1 ? "finish" : "next"), "primary", () => move(1), "arrow");
  next.disabled = answer === null;
  actions.append(prev, element("span", "shortcut", t("shortcut")), next);
  card.append(actions);
}
function renderResult(card) {
  const total = session.order.length;
  const right = session.order.filter(id => answerOf(id) === byId.get(id).answer);
  const wrong = session.order.filter(id => answerOf(id) !== byId.get(id).answer);
  const result = element("div", "result");
  result.append(element("div", "section-kicker", t("result")),
    element("div", "result-score", Math.round(right.length / total * 100) + "%"),
    element("h2", "", t("score") + " · " + right.length + " / " + total));
  const actions = element("div", "quiz-actions");
  const retry = action(t("retry"), "primary", () => startSession({
    ids: wrong, config: {mode:"practice", count:wrong.length, shuffle:false}
  }), "refresh");
  if (!wrong.length) retry.hidden = true;
  actions.append(retry, action(t("restart"), "secondary", () => startSession(), "arrow"));
  result.append(actions);
  const details = element("details", "review-list");
  const summary = element("summary", "text-button", t("allAnswers"));
  details.append(summary);
  session.order.forEach(id => {
    const q = byId.get(id);
    const row = element("div", "review-item");
    row.append(element("div", "question-number", t("question") + " № " + id), element("h3", "", q.text));
    const chosen = answerOf(id);
    if (chosen !== q.answer) row.append(element("p", "wrong", t("yourAnswer") + " — " + (chosen === null ? t("noAnswer") : letters[chosen] + ") " + q.options[chosen].text)));
    row.append(element("p", "right", t("rightAnswer") + " — " + letters[q.answer] + ") " + q.options[q.answer].text));
    details.append(row);
  });
  result.append(details);
  card.append(result);
}
function renderBank() {
  if (!questions.length) return;
  const query = $("search").value.trim().toLocaleLowerCase();
  const number = query.match(/^#?\s*(\d+)$/);
  const matches = questions.filter(q => !query || (number ? q.id === Number(number[1]) :
    [q.text, ...q.options.map(o => o.text)].some(s => s.toLocaleLowerCase().includes(query))));
  const pages = Math.max(1, Math.ceil(matches.length / pageSize));
  bankPage = Math.min(bankPage, pages - 1);
  $("bank-count").textContent = questionCount(matches.length);
  const list = $("bank-list");
  list.replaceChildren();
  if (!matches.length) list.append(element("p", "empty", t("noResults")));
  matches.slice(bankPage * pageSize, (bankPage + 1) * pageSize).forEach(q => {
    const row = element("article", "bank-entry");
    row.append(element("div", "question-number", t("question") + " № " + q.id), element("h3", "", q.text));
    const details = element("details");
    details.append(element("summary", "", t("showOptions")));
    q.options.forEach((option, i) => {
      details.append(element("div", i === q.answer ? "answer-line" : "",
        letters[i] + ") " + option.text + (i === q.answer ? " · " + t("rightAnswer") : "")));
    });
    const start = action(t("practiceHere"), "text-button", () => {
      if (session && !session.done && session.order.some(id => answerOf(id) !== null) &&
          !window.confirm(t("resetConfirm"))) return;
      startSession({from:q.id, config:{mode:"practice", count:Number($("count").value), shuffle:false}});
      $("quiz-card").scrollIntoView({block:"start"});
    }, "arrow");
    row.append(details, start);
    list.append(row);
  });
  const pagination = $("pagination");
  pagination.replaceChildren();
  if (pages > 1) {
    const prev = action(t("previous"), "secondary", () => { bankPage--; renderBank(); });
    const next = action(t("next"), "secondary", () => { bankPage++; renderBank(); });
    prev.disabled = bankPage === 0;
    next.disabled = bankPage === pages - 1;
    pagination.append(prev, element("span", "progress-label", (bankPage + 1) + " / " + pages), next);
  }
}
document.querySelectorAll("[data-lang]").forEach(button => button.addEventListener("click", () => {
  language = button.dataset.lang;
  save("systemquiz-language", language);
  applyLanguage();
  renderQuiz();
  if (view === "bank") renderBank();
}));
$("brand").addEventListener("click", () => showView("quiz"));
$("nav-quiz").addEventListener("click", () => showView("quiz"));
for (const id of ["nav-bank", "open-bank"]) $(id).addEventListener("click", () => showView("bank"));
$("search").addEventListener("input", () => { bankPage = 0; renderBank(); });
$("start-session").addEventListener("click", () => {
  if (session && !session.done && session.order.some(id => answerOf(id) !== null) &&
      !window.confirm(t("resetConfirm"))) return;
  startSession();
  $("quiz-card").scrollIntoView({block:"start"});
});
document.addEventListener("keydown", event => {
  if (view !== "quiz" || !session || session.done || event.altKey || event.ctrlKey || event.metaKey ||
      /INPUT|SELECT|TEXTAREA/.test(event.target.tagName)) return;
  const key = event.key.toUpperCase();
  const index = /^[1-5]$/.test(key) ? Number(key) - 1 : letters.indexOf(key);
  if (index >= 0) { event.preventDefault(); selectAnswer(index); }
});
async function init() {
  language = readSaved("systemquiz-language") === "ru" ? "ru" : "kk";
  applyLanguage();
  try {
    const response = await fetch("./questions.json");
    if (!response.ok) throw new Error("load");
    questions = await response.json();
    if (!Array.isArray(questions) || questions.length !== 400) throw new Error("data");
    byId = new Map(questions.map(q => [q.id, q]));
    const saved = readSaved(storageKey);
    if (validSession(saved)) {
      session = saved;
      if (saved.config) setConfig(saved.config);
      renderQuiz();
    } else startSession();
  } catch {
    const card = $("quiz-card");
    card.replaceChildren(element("p", "feedback bad", t("loadError")),
      action(t("retryLoad"), "secondary", () => location.reload(), "refresh"));
  }
}
init();
