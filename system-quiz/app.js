const labels = {
  kk: {
    quiz: "Тест", blocks: "Блоктар", bank: "Сұрақтар банкі", heroTag: "Оқу платформасы",
    heroTitle: "Жүйелік бағдарламалау",
    heroDescription: "400 сұрақтан тұратын жинақпен біліміңізді тексеріңіз. Жаттығу жасаңыз немесе емтихан режимін таңдаңыз.",
    settings: "Сеанс баптаулары", mode: "Режим", practice: "Жаттығу", exam: "Емтихан",
    blockLabel: "Сұрақтар блогы", blockUnits: "блок", openBlocks: "Блокты таңдау",
    blockKicker: "Жеке тесттер", blockTotal: "14 блок · 400 сұрақ",
    blockDescription: "Алғашқы 13 блокта 30 сұрақтан, соңғы блокта 10 сұрақ бар. Әр блоктың нәтижесі бөлек сақталады.",
    block: "Блок", allBlocks: "Барлық блоктар", blockFilter: "Блок бойынша сүзу",
    notStarted: "Басталмаған", inProgress: "Жалғастыру", completed: "Аяқталды",
    nextBlock: "Келесі блок", shuffle: "Аралас рет", newSession: "Жаңа сеанс",
    bankTitle: "Сұрақтар банкі", questions: "сұрақ", openBank: "Банкті ашу",
    bankKicker: "Толық жинақ", search: "Нөмір, сұрақ немесе жауап бойынша іздеу",
    footer: "Жүйелік бағдарламалау · Оқу тесті",
    question: "Сұрақ", of: "/", previous: "Артқа", next: "Келесі", finish: "Аяқтау",
    correct: "Дұрыс жауап", incorrect: "Қате жауап", rightAnswer: "Дұрыс жауап",
    choose: "Бір жауапты таңдаңыз", shortcut: "Жылдам таңдау · 1–5",
    result: "Сеанс аяқталды", score: "Дұрыс жауаптар", review: "Жауаптарды қарау",
    retry: "Қателерді қайталау", restart: "Жаңа тест", yourAnswer: "Сіздің жауабыңыз",
    errorWork: "Қателермен жұмыс", errorDescription: "Қате жауап берген сұрақтарды қайта орындаңыз.",
    noMistakes: "Қате жауап жоқ. Барлық жауап дұрыс.", retryContinue: "Қателермен жұмысты жалғастыру",
    retryAgain: "Қалған қателерді қайталау", retryResult: "Қателермен жұмыс нәтижесі", backToResult: "Блок нәтижесіне оралу",
    timer: "Уақыт", seconds: "с",
    noAnswer: "Жауап берілмеді", showOptions: "Нұсқалар мен жауап",
    practiceHere: "Осы жерден бастау", noResults: "Сұрауға сәйкес сұрақ табылмады.",
    page: "Бет", loadError: "Сұрақтар жүктелмеді. Бетті қайта ашып көріңіз.",
    retryLoad: "Қайта жүктеу", resetConfirm: "Ағымдағы сеансты жаңа сеанспен ауыстырасыз ба?",
    allAnswers: "Барлық жауап", progress: "Орындалғаны", selected: "Таңдалды"
  },
  ru: {
    quiz: "Тест", blocks: "Блоки", bank: "Банк вопросов", heroTag: "Учебная платформа",
    heroTitle: "Системное программирование",
    heroDescription: "Проверьте знания по 400 вопросам. Выберите тренировку или пройдите тест в режиме экзамена.",
    settings: "Настройки сеанса", mode: "Режим", practice: "Тренировка", exam: "Экзамен",
    blockLabel: "Блок вопросов", blockUnits: "блоков", openBlocks: "Выбрать блок",
    blockKicker: "Отдельные тесты", blockTotal: "14 блоков · 400 вопросов",
    blockDescription: "В первых 13 блоках по 30 вопросов, в последнем — 10. Результаты каждого блока сохраняются отдельно.",
    block: "Блок", allBlocks: "Все блоки", blockFilter: "Фильтр по блоку",
    notStarted: "Не начат", inProgress: "Продолжить", completed: "Завершён",
    nextBlock: "Следующий блок", shuffle: "Случайный порядок", newSession: "Новый сеанс",
    bankTitle: "Банк вопросов", questions: "вопросов", openBank: "Открыть банк",
    bankKicker: "Полная коллекция", search: "Поиск по номеру, вопросу или ответу",
    footer: "Системное программирование · Учебный тест",
    question: "Вопрос", of: "/", previous: "Назад", next: "Далее", finish: "Завершить",
    correct: "Верно", incorrect: "Неверно", rightAnswer: "Правильный ответ",
    choose: "Выберите один ответ", shortcut: "Быстрый выбор · 1–5",
    result: "Сеанс завершён", score: "Правильные ответы", review: "Посмотреть ответы",
    retry: "Повторить ошибки", restart: "Новый тест", yourAnswer: "Ваш ответ",
    errorWork: "Работа над ошибками", errorDescription: "Повторите вопросы, в которых вы ошиблись.",
    noMistakes: "Ошибок нет. Все ответы верны.", retryContinue: "Продолжить работу над ошибками",
    retryAgain: "Повторить оставшиеся ошибки", retryResult: "Результат работы над ошибками", backToResult: "К результатам блока",
    timer: "Время", seconds: "с",
    noAnswer: "Без ответа", showOptions: "Варианты и ответ",
    practiceHere: "Начать с этого вопроса", noResults: "По вашему запросу ничего не найдено.",
    page: "Страница", loadError: "Не удалось загрузить вопросы. Попробуйте обновить страницу.",
    retryLoad: "Обновить", resetConfirm: "Заменить текущий сеанс новым?",
    allAnswers: "Все ответы", progress: "Выполнено", selected: "Выбрано"
  }
};
const $ = id => document.getElementById(id);
const letters = "ABCDE";
const storageKey = "systemquiz-blocks-v2";
const legacyKey = "systemquiz-session-v1";
const blockSize = 30;
const blockTotal = 14;
let language = "kk";
let questions = [];
let byId = new Map();
let session = null;
let savedBlocks = {};
let activeKey = null;
let view = "quiz";
let bankPage = 0;
let clockSession = null;
let clockQuestion = null;
let clockRemaining = 30000;
let clockDeadline = 0;
let clockHandle = null;
const pageSize = 30;
const t = key => labels[language][key] || key;
function questionCount(n) {
  if (language === "kk") return n + " сұрақ";
  const last = n % 10, lastTwo = n % 100;
  const word = lastTwo >= 11 && lastTwo <= 14 ? "вопросов" :
    last === 1 ? "вопрос" : last >= 2 && last <= 4 ? "вопроса" : "вопросов";
  return n + " " + word;
}
const blockFor = id => Math.ceil(id / blockSize);
const blockStart = block => (block - 1) * blockSize + 1;
const blockEnd = block => Math.min(block * blockSize, 400);
const blockIds = block => Array.from({length:blockEnd(block) - blockStart(block) + 1}, (_, i) => blockStart(block) + i);
const blockKey = (block, mode) => block + ":" + mode;
function blockLabel(block) {
  const name = language === "kk" ? block + "-блок" : t("block") + " " + block;
  return name + " · " + blockStart(block) + "–" + blockEnd(block);
}
function populateBlockSelectors() {
  const selected = $("block").value || "1";
  const filter = $("bank-block").value || "0";
  $("block").replaceChildren();
  $("bank-block").replaceChildren();
  const all = element("option", "", t("allBlocks"));
  all.value = "0";
  $("bank-block").append(all);
  for (let block = 1; block <= blockTotal; block++) {
    for (const select of [$("block"), $("bank-block")]) {
      const option = element("option", "", blockLabel(block));
      option.value = String(block);
      select.append(option);
    }
  }
  $("block").value = selected;
  $("bank-block").value = filter;
  $("bank-block").setAttribute("aria-label", t("blockFilter"));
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
  populateBlockSelectors();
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
  return { mode: $("mode").value === "exam" ? "exam" : "practice",
    block: Number($("block").value) || 1, shuffle: $("shuffle").checked };
}
function setConfig(config) {
  $("mode").value = config.mode === "exam" ? "exam" : "practice";
  $("block").value = String(config.block >= 1 && config.block <= blockTotal ? config.block : 1);
  $("shuffle").checked = Boolean(config.shuffle);
}
function persist() {
  if (!session || !activeKey) return;
  session.updatedAt = Date.now();
  savedBlocks[activeKey] = session;
  save(storageKey, {sessions:savedBlocks, activeKey});
}
function validSession(s) {
  return s && Number.isInteger(s.block) && s.block >= 1 && s.block <= blockTotal &&
    ["practice","exam"].includes(s.mode) && Array.isArray(s.order) &&
    s.order.length > 0 && new Set(s.order).size === s.order.length &&
    s.order.every(id => byId.has(id) && blockFor(id) === s.block) &&
    s.answers && typeof s.answers === "object" &&
    Number.isInteger(s.pos) && s.pos >= 0 && s.pos < s.order.length;
}
function startSession(options = {}) {
  const chosen = options.config || config();
  const block = options.from ? blockFor(options.from) : chosen.block;
  const settings = {mode:chosen.mode === "exam" ? "exam" : "practice",
    block:block >= 1 && block <= blockTotal ? block : 1, shuffle:Boolean(chosen.shuffle)};
  let order = blockIds(settings.block);
  if (options.ids) {
    order = options.ids.filter(id => byId.has(id) && blockFor(id) === settings.block);
    if (!order.length) return;
  } else if (options.from) {
    const at = order.indexOf(options.from);
    if (at > 0) order = order.slice(at).concat(order.slice(0, at));
  } else {
    if (settings.shuffle) order = shuffle(order);
  }
  activeKey = options.retry ? "retry:" + settings.block : blockKey(settings.block, settings.mode);
  session = { block:settings.block, mode:settings.mode, config:settings, order, answers:{}, pos:0, done:false };
  if (options.retry) session.parentKey = options.parentKey || null;
  setConfig(settings);
  persist();
  showView("quiz");
  renderQuiz();
}
function openBlock(block, preferredMode) {
  if (!Number.isInteger(block) || block < 1 || block > blockTotal) return;
  const candidates = ["practice","exam"].map(mode => savedBlocks[blockKey(block, mode)])
    .filter(validSession).sort((a,b) => (b.updatedAt || 0) - (a.updatedAt || 0));
  const mode = preferredMode || (candidates[0] && candidates[0].mode) || config().mode;
  const key = blockKey(block, mode);
  if (validSession(savedBlocks[key])) {
    activeKey = key;
    session = savedBlocks[key];
    setConfig(session.config || {block, mode, shuffle:false});
    persist();
    showView("quiz");
    renderQuiz();
  } else startSession({config:{block, mode, shuffle:config().shuffle}});
}
function restoreBlocks() {
  const saved = readSaved(storageKey);
  if (saved && saved.sessions && typeof saved.sessions === "object") {
    for (const [key, value] of Object.entries(saved.sessions)) {
      if (validSession(value)) savedBlocks[key] = value;
    }
    if (validSession(savedBlocks[saved.activeKey])) {
      activeKey = saved.activeKey;
      session = savedBlocks[activeKey];
      return true;
    }
  }
  const legacy = readSaved(legacyKey);
  if (!legacy || !["practice","exam"].includes(legacy.mode) || !Array.isArray(legacy.order) ||
      !legacy.answers || !byId.has(legacy.order[legacy.pos])) return false;
  const currentBlock = blockFor(legacy.order[legacy.pos]);
  for (let block = 1; block <= blockTotal; block++) {
    const order = blockIds(block);
    const answers = {};
    for (const id of order) {
      const value = legacy.answers[id];
      if (Number.isInteger(value) && value >= 0 && value < 5) answers[id] = value;
    }
    if (!Object.keys(answers).length && block !== currentBlock) continue;
    const firstOpen = order.findIndex(id => answers[id] === undefined);
    savedBlocks[blockKey(block, legacy.mode)] = {
      block, mode:legacy.mode, config:{block, mode:legacy.mode, shuffle:false}, order, answers,
      pos:firstOpen < 0 ? order.length - 1 : firstOpen, done:firstOpen < 0, updatedAt:0
    };
  }
  activeKey = blockKey(currentBlock, legacy.mode);
  session = savedBlocks[activeKey];
  persist();
  return true;
}
function renderBlocks() {
  const list = $("blocks-list");
  list.replaceChildren();
  for (let block = 1; block <= blockTotal; block++) {
    const candidates = ["practice","exam"].map(mode => savedBlocks[blockKey(block, mode)])
      .filter(validSession).sort((a,b) => (b.updatedAt || 0) - (a.updatedAt || 0));
    const saved = candidates[0];
    const total = blockEnd(block) - blockStart(block) + 1;
    const answered = saved ? saved.order.filter(id => Number.isInteger(saved.answers[id])).length : 0;
    const complete = Boolean(saved && saved.done);
    const card = action("", "block-card", () => {
      openBlock(block);
      $("quiz-card").scrollIntoView({block:"start"});
    });
    const top = element("span", "block-card-top");
    const badge = element("span", "block-icon");
    badge.append(icon(complete ? "check" : "grid"));
    top.append(badge, element("span", "block-status",
      complete ? t("completed") : answered ? t("inProgress") : t("notStarted")));
    card.append(top, element("strong", "block-name", t("block") + " " + block),
      element("span", "block-range", blockStart(block) + "–" + blockEnd(block) + " · " + questionCount(total)));
    const track = element("span", "block-track");
    const fill = element("span", "block-fill");
    fill.style.width = (answered / total * 100) + "%";
    track.append(fill);
    card.append(track, element("span", "block-progress", answered + " / " + total));
    if (session && session.block === block) card.classList.add("current");
    list.append(card);
  }
}
function showView(next) {
  view = next;
  if (next !== "quiz") pauseQuestionClock();
  $("quiz-view").hidden = next !== "quiz";
  $("blocks-view").hidden = next !== "blocks";
  $("bank-view").hidden = next !== "bank";
  for (const name of ["quiz","blocks","bank"]) {
    const button = $("nav-" + name);
    button.classList.toggle("active", name === next);
    if (name === next) button.setAttribute("aria-current", "page");
    else button.removeAttribute("aria-current");
  }
  if (next === "bank") renderBank();
  if (next === "blocks") renderBlocks();
  if (next === "quiz") resumeQuestionClock();
}
function paintQuestionClock() {
  const remaining = clockHandle === null ? clockRemaining : Math.max(0, clockDeadline - Date.now());
  const label = $("clock-label");
  const bar = $("clock-fill");
  if (label) label.textContent = t("timer") + " · " + Math.ceil(remaining / 1000) + " " + t("seconds");
  if (bar) bar.style.width = (remaining / 30000 * 100) + "%";
  if (remaining <= 0 && clockHandle !== null) pauseQuestionClock();
}
function pauseQuestionClock() {
  if (clockHandle === null) return;
  clockRemaining = Math.max(0, clockDeadline - Date.now());
  clearInterval(clockHandle);
  clockHandle = null;
}
function resumeQuestionClock() {
  if (view !== "quiz" || !session || session.done || clockSession !== session ||
      clockQuestion !== session.order[session.pos] || answerOf(clockQuestion) !== null || clockRemaining <= 0) return;
  if (clockHandle === null) {
    clockDeadline = Date.now() + clockRemaining;
    clockHandle = setInterval(paintQuestionClock, 200);
  }
  paintQuestionClock();
}
function prepareQuestionClock(id, revealed) {
  if (clockSession !== session || clockQuestion !== id) {
    pauseQuestionClock();
    clockSession = session;
    clockQuestion = id;
    clockRemaining = 30000;
  }
  if (revealed) pauseQuestionClock();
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
  if (session.done) { pauseQuestionClock(); renderResult(card); return; }
  const id = session.order[session.pos];
  const q = byId.get(id);
  const answer = answerOf(id);
  const revealed = answer !== null;
  prepareQuestionClock(id, revealed);
  const meta = element("div", "quiz-meta");
  meta.append(element("span", "chip", t(activeKey && activeKey.startsWith("retry:") ? "errorWork" : session.mode)),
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
  const clock = element("div", "question-clock");
  const clockLabel = element("span", "clock-label");
  clockLabel.id = "clock-label";
  clockLabel.setAttribute("role", "timer");
  const clockTrack = element("div", "clock-track");
  const clockFill = element("div", "clock-fill");
  clockFill.id = "clock-fill";
  clockTrack.append(clockFill);
  clock.append(clockLabel, clockTrack);
  card.append(meta, track, element("div", "question-number", t("block") + " " + session.block + " · " + t("question") + " № " + id),
    element("h2", "question-title", q.text), clock);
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
  if (!revealed) resumeQuestionClock();
  else paintQuestionClock();
}
function resultParentKey() {
  if (!activeKey || !activeKey.startsWith("retry:")) return activeKey;
  if (validSession(savedBlocks[session.parentKey])) return session.parentKey;
  return ["practice", "exam"].map(mode => blockKey(session.block, mode))
    .filter(key => validSession(savedBlocks[key]))
    .sort((a,b) => (savedBlocks[b].updatedAt || 0) - (savedBlocks[a].updatedAt || 0))[0] || null;
}
function openMistakes(wrong) {
  if (!wrong.length || !session) return;
  const parentKey = resultParentKey();
  const retryKey = "retry:" + session.block;
  const saved = savedBlocks[retryKey];
  if (validSession(saved) && !saved.done && saved.parentKey === parentKey &&
      saved.order.length === wrong.length && saved.order.every((id,i) => id === wrong[i])) {
    activeKey = retryKey;
    session = saved;
    setConfig(session.config);
    persist();
    showView("quiz");
    renderQuiz();
    return;
  }
  startSession({ids:wrong, retry:true, parentKey, config:{mode:"practice", block:session.block, shuffle:false}});
}
function canResumeMistakes(wrong) {
  const saved = savedBlocks["retry:" + session.block];
  return validSession(saved) && !saved.done && saved.parentKey === resultParentKey() &&
    saved.order.length === wrong.length && saved.order.every((id,i) => id === wrong[i]);
}
function returnToBlockResult() {
  const key = resultParentKey();
  if (key && validSession(savedBlocks[key])) {
    activeKey = key;
    session = savedBlocks[key];
    setConfig(session.config);
    persist();
    showView("quiz");
    renderQuiz();
  } else if (session) openBlock(session.block);
}
function renderResult(card) {
  const total = session.order.length;
  const right = session.order.filter(id => answerOf(id) === byId.get(id).answer);
  const wrong = session.order.filter(id => answerOf(id) !== byId.get(id).answer);
  const result = element("div", "result");
  const isRetry = Boolean(activeKey && activeKey.startsWith("retry:"));
  result.append(element("div", "section-kicker", t(isRetry ? "retryResult" : "result")),
    element("div", "result-score", Math.round(right.length / total * 100) + "%"),
    element("h2", "", t("score") + " · " + right.length + " / " + total));
  const errors = element("section", "error-work");
  errors.append(element("h3", "", t("errorWork")));
  if (wrong.length) {
    errors.append(element("p", "", t("errorDescription")),
      action(t(canResumeMistakes(wrong) ? "retryContinue" : isRetry ? "retryAgain" : "retry"),
        "primary", () => openMistakes(wrong), "refresh"));
    const list = element("div", "error-list");
    for (const id of wrong) {
      const q = byId.get(id);
      const chosen = answerOf(id);
      const row = element("article", "review-item");
      row.append(element("div", "question-number", t("question") + " № " + id),
        element("h4", "", q.text),
        element("p", "wrong", t("yourAnswer") + " — " + (chosen === null ? t("noAnswer") : letters[chosen] + ") " + q.options[chosen].text)),
        element("p", "right", t("rightAnswer") + " — " + letters[q.answer] + ") " + q.options[q.answer].text));
      list.append(row);
    }
    errors.append(list);
  } else errors.append(element("p", "", t("noMistakes")));
  result.append(errors);
  const actions = element("div", "quiz-actions");
  if (isRetry) actions.append(action(t("backToResult"), "secondary", returnToBlockResult, "back"));
  else {
    actions.append(action(t("restart"), "secondary", () => startSession({config:session.config}), "refresh"));
    if (session.block < blockTotal) actions.append(action(t("nextBlock"), "secondary", () => openBlock(session.block + 1), "arrow"));
  }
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
  const filter = Number($("bank-block").value) || 0;
  const matches = questions.filter(q => (!filter || blockFor(q.id) === filter) &&
    (!query || (number ? q.id === Number(number[1]) :
    [q.text, ...q.options.map(o => o.text)].some(s => s.toLocaleLowerCase().includes(query)))));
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
      const block = blockFor(q.id);
      const existing = savedBlocks[blockKey(block, "practice")];
      if (existing && Object.keys(existing.answers).length &&
          !window.confirm(t("resetConfirm"))) return;
      startSession({from:q.id, config:{mode:"practice", block, shuffle:false}});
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
  if (view === "blocks") renderBlocks();
}));
$("brand").addEventListener("click", () => showView("quiz"));
$("nav-quiz").addEventListener("click", () => showView("quiz"));
$("nav-blocks").addEventListener("click", () => showView("blocks"));
$("open-blocks").addEventListener("click", () => showView("blocks"));
for (const id of ["nav-bank", "open-bank"]) $(id).addEventListener("click", () => showView("bank"));
$("search").addEventListener("input", () => { bankPage = 0; renderBank(); });
$("bank-block").addEventListener("change", () => { bankPage = 0; renderBank(); });
$("block").addEventListener("change", () => {
  const settings = config();
  openBlock(settings.block, settings.mode);
});
$("start-session").addEventListener("click", () => {
  const settings = config();
  const existing = savedBlocks[blockKey(settings.block, settings.mode)];
  if (existing && Object.keys(existing.answers).length &&
      !window.confirm(t("resetConfirm"))) return;
  startSession({config:settings});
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
    if (typeof SYSTEMQUIZ_EMBEDDED !== "undefined") questions = SYSTEMQUIZ_EMBEDDED;
    else {
      const response = await fetch("./questions.json");
      if (!response.ok) throw new Error("load");
      questions = await response.json();
    }
    if (!Array.isArray(questions) || questions.length !== 400) throw new Error("data");
    byId = new Map(questions.map(q => [q.id, q]));
    if (restoreBlocks()) {
      setConfig(session.config || {block:session.block, mode:session.mode, shuffle:false});
      persist();
      renderQuiz();
    } else startSession({config:{block:1, mode:"practice", shuffle:false}});
    if (!session || session.done || !Object.keys(session.answers).length) showView("blocks");
  } catch {
    const card = $("quiz-card");
    card.replaceChildren(element("p", "feedback bad", t("loadError")),
      action(t("retryLoad"), "secondary", () => location.reload(), "refresh"));
  }
}
init();
