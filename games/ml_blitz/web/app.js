'use strict';

const ROUND_SIZE = 5;
const OPTION_IDS = new Set(['A', 'B', 'C']);
const screen = document.querySelector('#game');
const systemTheme = window.matchMedia('(prefers-color-scheme: dark)');

let bank = [];
let round = null;
let loading = false;
let telegram = null;

function node(tag, text = '', className = '') {
  const element = document.createElement(tag);
  element.textContent = text;
  if (className) element.className = className;
  return element;
}

function button(text, className, onClick, disabled = false) {
  const element = node('button', text, className);
  element.type = 'button';
  element.disabled = disabled;
  element.addEventListener('click', onClick);
  return element;
}

function show(elements, focus, scrollToTop = true) {
  screen.replaceChildren(...elements);
  if (scrollToTop) window.scrollTo(0, 0);
  if (focus) {
    focus.tabIndex = -1;
    focus.focus({ preventScroll: scrollToTop });
  }
}

function setTheme() {
  document.documentElement.dataset.theme = telegram?.colorScheme ?? (systemTheme.matches ? 'dark' : 'light');
}

function connectTelegram() {
  const launch = new URLSearchParams(location.hash.slice(1));
  if (!launch.has('tgWebAppData') && !launch.has('tgWebAppVersion')) return;

  const sdk = document.createElement('script');
  sdk.src = 'https://telegram.org/js/telegram-web-app.js';
  sdk.addEventListener('load', () => {
    telegram = window.Telegram?.WebApp ?? null;
    if (!telegram) return;
    setTheme();
    telegram.onEvent('themeChanged', setTheme);
    telegram.ready();
  }, { once: true });
  document.head.append(sdk);
}

function isText(value) {
  return typeof value === 'string' && value.trim().length > 0;
}

function validateBank(data) {
  if (!Array.isArray(data) || data.length < ROUND_SIZE) throw new Error('Invalid bank size');

  const ids = new Set();
  for (const question of data) {
    if (!question || !isText(question.id) || ids.has(question.id) || !isText(question.question)
      || !isText(question.explanation) || !Array.isArray(question.options)
      || question.options.length !== OPTION_IDS.size) {
      throw new Error('Invalid question');
    }
    ids.add(question.id);
    const optionIds = new Set();
    for (const option of question.options) {
      if (!option || !OPTION_IDS.has(option.id) || optionIds.has(option.id) || !isText(option.text)) {
        throw new Error('Invalid option');
      }
      optionIds.add(option.id);
    }
    if (!optionIds.has(question.correct_option_id)) throw new Error('Invalid answer key');
  }
  return data;
}

function shuffled(items) {
  const copy = [...items];
  for (let i = copy.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1));
    [copy[i], copy[j]] = [copy[j], copy[i]];
  }
  return copy;
}

function showStart(focus = false) {
  const title = node('h1', 'МНАД Блиц');
  const intro = node('div');
  intro.append(node('p', 'Жизненный цикл ML-моделей'), node('p', '5 задач, по одному верному ответу', 'muted'));
  const elements = [title, intro];
  if (loading) {
    const status = node('p', 'Загружаем задачи…', 'muted');
    status.role = 'status';
    elements.push(status);
  }
  elements.push(button('Начать', 'action', startRound, loading || bank.length < ROUND_SIZE));
  show(elements, focus ? title : null);
}

function showLoadError() {
  const title = node('h1', 'МНАД Блиц');
  const status = node('div');
  status.role = loading ? 'status' : 'alert';
  const errorTitle = node('h2', 'Не удалось загрузить задачи');
  status.append(errorTitle, node('p', loading ? 'Загружаем задачи…' : 'Попробуйте еще раз.', 'muted'));
  show([title, status, button('Повторить', 'action', () => loadBank(true), loading)], errorTitle);
}

async function loadBank(retry = false) {
  if (loading) return;
  loading = true;
  if (retry) showLoadError();
  const controller = new AbortController();
  const timeout = setTimeout(() => controller.abort(), 10000);
  try {
    const response = await fetch('questions.json', { cache: 'no-store', signal: controller.signal });
    if (!response.ok) throw new Error('Bank unavailable');
    bank = validateBank(await response.json());
  } catch {
    bank = [];
  } finally {
    clearTimeout(timeout);
    loading = false;
  }
  if (bank.length) showStart(retry);
  else showLoadError();
}

function startRound() {
  if (round || loading || bank.length < ROUND_SIZE) return;
  round = {
    questions: shuffled(bank).slice(0, ROUND_SIZE).map(q => ({ ...q, options: shuffled(q.options) })),
    index: 0,
    score: 0,
    streak: 0,
    answer: null,
  };
  showQuestion();
}

function choose(question, optionId) {
  if (!round || round.questions[round.index] !== question || round.answer !== null) return;
  round.answer = optionId;
  if (optionId === question.correct_option_id) {
    round.score++;
    round.streak++;
  } else {
    round.streak = 0;
  }
  showQuestion();
}

function nextQuestion() {
  if (!round || round.answer === null) return;
  if (round.index === ROUND_SIZE - 1) {
    const score = round.score;
    round = null;
    showResult(score);
    return;
  }
  round.index++;
  round.answer = null;
  showQuestion();
}

function answerCard(question, option) {
  const selected = round.answer === option.id;
  const correct = option.id === question.correct_option_id;
  const card = node('div', '', 'option');
  if (correct || selected) {
    card.classList.add(correct ? 'correct' : 'wrong');
    const label = correct ? (selected ? '✓ Ваш ответ' : '✓ Правильный ответ') : '× Ваш ответ';
    card.append(node('strong', label, 'option-label'));
  }
  card.append(node('p', option.text));
  return card;
}

function showQuestion() {
  const question = round.questions[round.index];
  const reviewing = round.answer !== null;
  const title = node('h1', `Задача ${round.index + 1} из ${ROUND_SIZE}`);
  const heading = node('div', '', 'progress-heading');
  heading.append(title, node('p', `Серия ${round.streak}`));
  const bars = node('div', '', 'progress-bars');
  bars.setAttribute('aria-hidden', 'true');
  for (let i = 0; i < ROUND_SIZE; i++) bars.append(node('span', '', i <= round.index ? 'filled' : ''));
  const progress = node('header');
  progress.append(heading, bars);

  const elements = [progress, node('h2', question.question, 'question')];
  const options = node('div', '', 'stack');
  if (!reviewing) {
    for (const option of question.options) {
      options.append(button(option.text, 'option', () => choose(question, option.id)));
    }
    show([...elements, options], title);
    return;
  }

  const correct = round.answer === question.correct_option_id;
  const verdict = node('h2', correct ? 'Верно' : 'Неверно', correct ? 'verdict correct' : 'verdict wrong');
  for (const option of question.options) options.append(answerCard(question, option));
  show([...elements, verdict, options, node('p', question.explanation, 'muted'),
    button(round.index === ROUND_SIZE - 1 ? 'К результату' : 'Дальше', 'action', nextQuestion)], verdict, false);
}

function showResult(score) {
  const title = node('h1', 'Раунд завершен');
  const summary = node('div');
  summary.append(node('p', `${score} из ${ROUND_SIZE}`, 'score'), node('p', 'верных ответов', 'muted'));
  const actions = node('div', '', 'stack');
  actions.append(button('Сыграть еще', 'action', startRound), button('Вернуться в бот', 'secondary', () => {
    if (telegram) telegram.close();
    else showStart(true);
  }));
  show([title, summary, actions], title);
}

setTheme();
systemTheme.addEventListener('change', setTheme);
connectTelegram();
loadBank();
