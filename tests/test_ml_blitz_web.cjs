const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const { join } = require('node:path');

const root = join(__dirname, '..');

const source = fs.readFileSync(join(root, 'games/ml_blitz/web/app.js'), 'utf8');
const bank = JSON.parse(fs.readFileSync(join(root, 'games/ml_blitz/web/questions.json'), 'utf8'));
const markdown = fs.readFileSync(join(root, 'docs/ml_blitz_questions.md'), 'utf8');
const original = [...markdown.matchAll(/^## (ML\d+)\. [^\n]+\n\n([^\n]+)\n\n- A\. ([^\n]+)\n- B\. ([^\n]+)\n- C\. ([^\n]+)\n\n\*\*Ответ ([ABC])\.\*\* ([^\n]+)/gm)]
  .map(([, id, question, a, b, c, correct_option_id, explanation]) => ({
    id, question, options: [a, b, c].map((text, i) => ({ id: 'ABC'[i], text })), correct_option_id, explanation,
  }));
assert.equal(bank.length, 12);
assert.deepEqual(bank, original);

class Element {
  constructor(tag) {
    this.tag = tag;
    this.children = [];
    this.events = {};
    this.dataset = {};
    this.classList = { add: name => this.className += ' ' + name };
  }
  append(...children) { this.children.push(...children); }
  replaceChildren(...children) { this.children = children; }
  addEventListener(name, fn) { this.events[name] = fn; }
  focus() {}
  find(test) { return this.all(test)[0]; }
  all(test) { return [this, ...this.children.flatMap(child => child.all(() => true))].filter(test); }
  click() { if (!this.disabled) this.events.click(); }
  setAttribute() {}
}

async function game({ fetchBank, scheme, dark, seed = 12 } = {}) {
  const screen = new Element('main');
  const head = new Element('head');
  const documentElement = new Element('html');
  const theme = new Element();
  theme.matches = dark;
  const calls = [];
  const telegram = {
    colorScheme: scheme,
    ready() { calls.push('ready'); },
    close() { calls.push('close'); },
    onEvent(name, fn) { this.themeChange = fn; },
  };
  const math = Object.create(Math);
  math.random = () => ((seed = (1664525 * seed + 1013904223) >>> 0) / 2 ** 32);
  vm.runInNewContext(source, {
    document: { querySelector: () => screen, createElement: tag => new Element(tag), head, documentElement },
    window: { matchMedia: () => theme, scrollTo() {}, Telegram: { WebApp: telegram } },
    location: { hash: scheme ? '#tgWebAppVersion=7.0' : '' }, URLSearchParams, Math: math,
    fetch: fetchBank ?? (async () => ({ ok: true, json: async () => bank })),
    AbortController, setTimeout, clearTimeout,
  });
  const flush = () => new Promise(resolve => setImmediate(resolve));
  await flush();
  if (scheme) {
    assert.equal(head.children[0].src, 'https://telegram.org/js/telegram-web-app.js');
    head.children[0].events.load();
  } else assert.equal(head.children.length, 0);
  const text = value => screen.find(el => el.textContent === value);
  const click = value => { const el = text(value); assert.ok(el, value); el.click(); };
  return { screen, click, text, calls, documentElement, telegram, flush, theme };
}

function play(app, correctFlags) {
  const ids = new Set();
  let streak = 0;
  let changedOrder = false;
  correctFlags.forEach((correct, i) => {
    assert.ok(app.text(`Задача ${i + 1} из 5`));
    assert.ok(app.text(`Серия ${streak}`));
    const q = bank.find(q => app.text(q.question));
    assert.ok(q);
    assert.ok(!ids.has(q.id));
    ids.add(q.id);
    const buttons = app.screen.all(el => el.tag === 'button');
    assert.equal(buttons.length, 3);
    changedOrder ||= buttons.some((el, j) => el.textContent !== q.options[j].text);
    const key = q.options.find(o => o.id === q.correct_option_id).text;
    app.click(correct ? key : q.options.find(o => o.id !== q.correct_option_id).text);
    for (const b of buttons) b.click();
    assert.ok(app.text(correct ? 'Верно' : 'Неверно'));
    assert.ok(app.text(q.explanation));
    if (!correct) assert.ok(app.text('✓ Правильный ответ'));
    streak = correct ? streak + 1 : 0;
    assert.ok(app.text(`Серия ${streak}`));
    app.click(i === 4 ? 'К результату' : 'Дальше');
  });
  assert.ok(changedOrder);
  assert.ok(app.text(`${correctFlags.filter(Boolean).length} из 5`));
  return [...ids];
}

(async () => {
  const app = await game({ dark: true });
  assert.equal(app.documentElement.dataset.theme, 'dark');
  app.theme.matches = false;
  app.theme.events.change();
  assert.equal(app.documentElement.dataset.theme, 'light');
  app.click('Начать');
  const first = play(app, [true, true, true, true, true]);
  app.click('Сыграть еще');
  const second = play(app, [false, false, false, false, false]);
  assert.notDeepEqual(first, second);
  app.click('Сыграть еще');
  play(app, [true, true, false, false, true]);
  app.click('Вернуться в бот');
  assert.ok(app.text('Начать'));
  for (const failure of [
    () => { throw new Error('offline'); },
    () => ({ ok: false }),
    () => ({ ok: true, json: () => { throw new SyntaxError('invalid JSON'); } }),
    () => ({ ok: true, json: () => bank.map(q => ({ ...q, correct_option_id: 'D' })) }),
  ]) {
    let count = 0;
    const err = await game({ fetchBank: async () => count++ ? { ok: true, json: () => bank } : failure() });
    assert.ok(err.text('Не удалось загрузить задачи'));
    err.click('Повторить');
    await err.flush();
    assert.ok(err.text('Начать'));
  }
  const telegram = await game({ scheme: 'dark', seed: 39 });
  assert.deepEqual(telegram.calls, ['ready']);
  telegram.telegram.colorScheme = 'light';
  telegram.telegram.themeChange();
  assert.equal(telegram.documentElement.dataset.theme, 'light');
  telegram.click('Начать');
  play(telegram, [false, true, false, true, false]);
  telegram.click('Вернуться в бот');
  assert.deepEqual(telegram.calls, ['ready', 'close']);
  console.log('ML Blitz: 12 exact questions; scores 5/5, 0/5, 3/5, 2/5; next round; duplicate clicks; network, HTTP, JSON, bank failures and retry; themes; Telegram SDK mock.');
})().catch(err => { console.error(err); process.exitCode = 1; });
