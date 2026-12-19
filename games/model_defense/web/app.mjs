const SVG = 'http://www.w3.org/2000/svg';
const BACKGROUND = '#101620';

export function mount({ Level, EXAMPLES, OUTCOMES, LANES, ARRIVAL }) {
  const level = new Level();
  const el = id => document.getElementById(id);
  const game = el('game');
  const startIntro = el('scene-intro').textContent;
  const sheet = el('sheet');
  const reducedMotion = matchMedia('(prefers-reduced-motion: reduce)');
  const first = el('ship-first');
  const next = el('ship-next');
  const arena = first.parentElement;
  const turret = el('turret-art');
  const turretAim = el('turret-aim');
  const beam = el('beam');
  const marker = first.querySelector('.mark');
  const slots = [...document.querySelectorAll('.slot')];
  const choices = new Map();
  const shareUrl = readShareUrl();
  let telegram;
  let frame = null;
  let lastTime = null;
  let sheetMode;
  let returnFocus;
  let bearing = 0;
  let turnFrom = 0;

  function setShip(svg, ship) {
    svg.dataset.color = ship.color;
    svg.querySelector('use').setAttribute('href', '#ship-' + ship.kind);
  }

  function move(track, ship, x, y) {
    track.hidden = false;
    track.dataset.color = ship.color;
    track.style.transform = 'translate3d(' + x + '%, ' + y + '%, 0)';
    setShip(track.querySelector('svg'), ship);
  }

  function aimTurret(x, y, turn) {
    const field = arena.getBoundingClientRect();
    const tower = turret.getBoundingClientRect();
    const scale = Math.min(tower.width / 72, tower.height / 76);
    if (!scale) return;
    const spanX = (field.left + field.width * x / 100 - tower.left - tower.width / 2) / scale;
    const spanY = (field.top + field.height * y / 100 - tower.top - tower.height / 2) / scale - 4;
    if (spanY >= 0) return;
    const destination = Math.atan2(spanX, -spanY);
    bearing = turnFrom + (destination - turnFrom) * turn;
    turretAim.setAttribute('transform', 'rotate(' + bearing * 180 / Math.PI + ' 36 42)');
    beam.setAttribute('y2', 42 - Math.hypot(spanX, spanY));
  }

  function paintArena() {
    const { screen, ships, index, stage, progress } = level;
    if (screen === 'start') {
      bearing = turnFrom = 0;
      turretAim.removeAttribute('transform');
      move(first, EXAMPLES.blueFriend, 27, 24);
      move(next, EXAMPLES.redEnemy, 73, 38);
      return;
    }
    const ship = ships[index];
    if (stage === 'brief' || !ship) {
      first.hidden = next.hidden = true;
      return;
    }
    const impact = stage === 'impact' || screen !== 'wave';
    const arrival = ARRIVAL[ship.outcome];
    const startY = index ? 18 : 8;
    const fraction = reducedMotion.matches ? .33 : progress;
    const y = impact ? arrival : startY + (arrival - startY) * fraction;
    const lane = LANES[index];
    const x = ship.outcome === 'breach' || ship.outcome === 'through'
      ? lane + (50 - lane) * Math.max(0, (y - 66) / (arrival - 66)) : lane;
    if (impact || !reducedMotion.matches) aimTurret(x, y, impact ? 1 : Math.min(1, progress / .08));
    move(first, ship, x, y);

    const following = ships[index + 1];
    if (following && screen === 'wave' && (impact || progress > .55)) {
      const previewY = reducedMotion.matches || impact ? 18 : 5 + (progress - .55) * 13 / .45;
      move(next, following, LANES[index + 1], previewY);
    } else {
      next.hidden = true;
    }
  }

  function showEvent(title, detail = '', tone = '', mark = '') {
    el('event').hidden = !title && level.screen !== 'wave';
    el('event').dataset.empty = !title;
    el('event').dataset.tone = tone;
    el('event-title').textContent = title;
    el('event-detail').textContent = detail;
    el('event-mark').textContent = mark;
    el('announce').textContent = title ? [title, detail].filter(Boolean).join('. ') : '';
  }

  function render() {
    const { screen, wave, base, friends, stage, ships, index } = level;
    const inHangar = screen === 'hangar' || screen === 'training';
    const result = screen === 'result';
    const showIntro = screen === 'start' || result;
    game.dataset.screen = screen;
    el('scene').hidden = inHangar;
    el('hangar').hidden = !inHangar;
    el('intro').hidden = !showIntro;
    el('hud').hidden = result;
    el('result').hidden = !result;
    el('scene-actions').hidden = result;
    el('wave-label').textContent = wave + ' / 3';
    el('wave-label').setAttribute('aria-label', 'Волна ' + wave + ' из 3');
    el('base').textContent = base + ' / 3';
    el('friends').textContent = friends;

    if (inHangar) {
      updateHangar();
      return;
    }
    if (showIntro) {
      el('scene-title').textContent = result ? 'Уровень завершен' : 'Оборона модели';
      el('scene-intro').textContent = result ? 'Три волны' : startIntro;
    }
    if (result) {
      el('result-title').textContent = base ? 'База устояла' : 'База потеряна';
      el('result').dataset.win = !!base;
      el('result-friends').textContent = friends;
      el('result-base').textContent = base + ' / 3';
      el('summary').textContent = level.summary;
      el('share').disabled = !shareUrl;
      el('share-hint').hidden = !!shareUrl;
      el('share-hint').textContent = shareUrl ? '' : 'Ссылка появится после запуска';
    }

    const action = el('scene-action');
    action.textContent = screen === 'start' ? 'Начать' : screen === 'hangar-ready' ? 'В ангар' : 'Ⅱ Пауза';
    action.classList.toggle('primary', screen !== 'wave');
    beam.setAttribute('hidden', '');
    marker.hidden = true;
    first.classList.remove('hit');
    if (stage === 'flight') turnFrom = bearing;
    paintArena();

    if (screen === 'wave' && stage === 'brief') {
      const repeated = wave === 3 && !level.selected.has('blueEnemy') && !level.selected.has('redFriend');
      showEvent(repeated ? 'Модель уже видела эти примеры' : 'Волна ' + wave + ' из 3');
    } else if ((screen === 'wave' && stage === 'impact') || screen === 'hangar-ready') {
      const outcomeId = ships[index].outcome;
      const { title, detail, tone, mark } = OUTCOMES[outcomeId];
      const totals = outcomeId === 'breach' ? ' База ' + base + ' из 3.'
        : outcomeId === 'through' ? ' Свои прошли: ' + friends + '.' : '';
      showEvent(title, detail, tone, mark);
      el('announce').textContent += totals;
      marker.textContent = mark;
      marker.dataset.tone = tone;
      marker.hidden = false;
      first.classList.add('hit');
      if (outcomeId === 'intercept' || outcomeId === 'friendlyFire') {
        beam.removeAttribute('hidden');
      }
    } else {
      showEvent('');
    }
  }

  function updateHangar(attemptedThird = false) {
    const selected = [...level.selected];
    const training = level.screen === 'training';
    el('selected-count').textContent = selected.length + ' из 2';
    for (const [id, button] of choices) {
      const chosen = level.selected.has(id);
      button.setAttribute('aria-pressed', chosen);
      button.querySelector('.check').textContent = chosen ? '✓' : '';
      button.disabled = training;
    }
    slots.forEach((slot, index) => {
      const svg = slot.querySelector('svg');
      const ship = EXAMPLES[selected[index]];
      slot.dataset.filled = !!ship;
      svg.toggleAttribute('hidden', !ship);
      if (ship) setShip(svg, ship);
    });
    const status = el('selection-status');
    status.textContent = training ? 'Обучаем модель…' : attemptedThird ? 'Снимите один из выбранных примеров'
      : selected.length === 2 ? 'Два примера готовы' : 'Выберите два примера';
    status.dataset.tone = attemptedThird ? 'error' : selected.length === 2 ? 'success' : '';
    el('train').disabled = training || selected.length !== 2;
    el('train').textContent = training ? 'Обучаем модель…' : 'Обучить модель';
  }

  for (const [id, example] of Object.entries(EXAMPLES)) {
    const card = document.createElement('button');
    card.type = 'button';
    card.className = 'example';
    card.setAttribute('aria-label', example.label + ', ' + example.hull.toLowerCase());
    const svg = document.createElementNS(SVG, 'svg');
    svg.classList.add('ship');
    svg.setAttribute('aria-hidden', 'true');
    svg.append(document.createElementNS(SVG, 'use'));
    setShip(svg, example);
    const label = document.createElement('strong');
    label.textContent = example.label;
    const hull = document.createElement('small');
    hull.textContent = example.hull;
    const check = document.createElement('span');
    check.className = 'check';
    check.setAttribute('aria-hidden', 'true');
    card.append(svg, label, hull, check);
    card.onclick = () => {
      const result = level.select(id);
      if (result === 'changed') telegram?.HapticFeedback?.impactOccurred?.('light');
      updateHangar(result === 'full');
    };
    choices.set(id, card);
    el('examples').append(card);
  }

  function active() {
    return level.screen === 'wave' || level.screen === 'training';
  }

  function animate() {
    if (frame === null && active() && !level.paused && !document.hidden) frame = requestAnimationFrame(step);
  }

  function step(now) {
    frame = null;
    const elapsed = lastTime === null ? 0 : Math.min(now - lastTime, 100);
    lastTime = now;
    const screen = level.screen;
    const wave = level.wave;
    if (level.tick(elapsed)) {
      render();
      if (level.screen === 'result') {
        el('result-title').focus();
        telegram?.HapticFeedback?.notificationOccurred?.(level.base ? 'success' : 'error');
      } else if (level.screen === 'hangar-ready') {
        el('scene-action').focus();
      } else if (screen !== level.screen || wave !== level.wave) {
        el('wave-label').focus();
      } else if (level.stage === 'impact' && level.ships[level.index].outcome === 'breach') {
        telegram?.HapticFeedback?.notificationOccurred?.('warning');
      }
      if (screen !== level.screen) syncClosingConfirmation();
    } else if (level.screen === 'wave' && level.stage === 'flight') {
      paintArena();
    }
    animate();
  }

  function freeze() {
    if (frame !== null) cancelAnimationFrame(frame);
    frame = lastTime = null;
  }

  function openSheet(mode) {
    sheetMode = mode;
    const settings = {
      pause: ['Пауза', '', [
        ['Продолжить', resume, true], ['Правила', () => openSheet('rules')],
        ['Вернуться в бот', () => openSheet('exit')],
      ]],
      rules: ['Правила', 'Турель действует сама. На обучении она видела только красных врагов и синих союзников. Поэтому она стреляет в красные корабли и пропускает синие. Если у врага синий корпус, турель пропустит его. После второй волны откройте ангар и выберите любые две карточки кораблей. На каждой указано, свой это корабль или враг. Нажмите «Обучить модель» и посмотрите, как изменятся решения турели в третьей волне.', [
        ['Назад', () => openSheet('pause'), true],
      ]],
      exit: ['Выйти из уровня?', '', [['Продолжить игру', resume, true], ['Выйти из уровня', closeGame]]],
    };
    const [title, detail, actions] = settings[mode];
    el('sheet-title').textContent = title;
    el('sheet-text').textContent = detail;
    el('sheet-text').hidden = !detail;
    el('sheet-actions').replaceChildren(...actions.map(([label, click, primary]) => {
      const button = document.createElement('button');
      button.type = 'button';
      button.textContent = label;
      if (primary) button.className = 'primary';
      button.onclick = click;
      return button;
    }));
    if (!sheet.open) sheet.showModal();
    el('sheet-title').focus();
  }

  function pause() {
    if (!active() || level.paused) return;
    level.paused = true;
    game.dataset.paused = 'true';
    freeze();
    returnFocus = level.screen === 'training' ? el('hangar-title') : el('scene-action');
    openSheet('pause');
  }

  function resume() {
    if (document.hidden || telegram?.isActive === false) return;
    level.paused = false;
    delete game.dataset.paused;
    sheet.close();
    returnFocus?.focus();
    animate();
  }

  sheet.addEventListener('cancel', event => {
    event.preventDefault();
    if (sheetMode === 'pause') resume();
    else openSheet('pause');
  });

  function reset() {
    freeze();
    if (sheet.open) sheet.close();
    level.reset();
    delete game.dataset.paused;
    render();
    syncClosingConfirmation();
    el('scene-title').focus();
  }

  function closeGame() {
    if (!telegram?.close) {
      reset();
      return;
    }
    telegram.disableClosingConfirmation?.();
    telegram.close();
  }

  el('scene-action').onclick = () => {
    if (level.screen === 'start') {
      level.start();
      render();
      el('wave-label').focus();
      syncClosingConfirmation();
      animate();
    } else if (level.screen === 'hangar-ready') {
      level.enterHangar();
      render();
      el('hangar-title').focus();
    } else {
      pause();
    }
  };
  el('train').onclick = () => {
    if (!level.train()) return;
    telegram?.HapticFeedback?.impactOccurred?.('medium');
    updateHangar();
    el('hangar-title').focus();
    animate();
  };
  el('restart').onclick = reset;
  el('close-game').onclick = closeGame;
  el('share').onclick = async () => {
    if (!shareUrl) return;
    const target = new URL('https://t.me/share/url');
    target.searchParams.set('url', shareUrl);
    target.searchParams.set('text', 'Оборона модели');
    try {
      if (telegram?.openTelegramLink && telegram.isVersionAtLeast?.('7.1')) {
        telegram.openTelegramLink(target.href);
      } else if (navigator.share) {
        await navigator.share({ title: 'Оборона модели', url: shareUrl });
      } else {
        window.open(target.href, '_blank', 'noopener,noreferrer');
      }
    } catch (error) {
      if (error.name !== 'AbortError') {
        el('share-hint').hidden = false;
        el('share-hint').textContent = 'Не удалось открыть меню отправки';
      }
    }
  };

  function syncClosingConfirmation() {
    if (['start', 'result'].includes(level.screen)) telegram?.disableClosingConfirmation?.();
    else telegram?.enableClosingConfirmation?.();
  }

  function connectTelegram() {
    telegram = window.Telegram?.WebApp;
    if (!telegram) return;
    telegram.ready?.();
    telegram.expand?.();
    telegram.disableVerticalSwipes?.();
    if (telegram.isVersionAtLeast?.('6.9') ?? true) telegram.setHeaderColor?.(BACKGROUND);
    telegram.setBackgroundColor?.(BACKGROUND);
    telegram.onEvent?.('deactivated', pause);
    syncClosingConfirmation();
    if (telegram.isActive === false) pause();
  }

  document.addEventListener('visibilitychange', () => { if (document.hidden) pause(); });
  window.addEventListener('pagehide', pause);
  window.addEventListener('defense:telegram', connectTelegram, { once: true });
  connectTelegram();
  new ResizeObserver(paintArena).observe(arena);
  render();
}

function readShareUrl() {
  try {
    const url = new URL(document.querySelector('meta[name="share-url"]').content);
    if (url.protocol === 'https:' && !url.username && !url.password) return url.href;
  } catch {
    // пустая ссылка отключает отправку
  }
  return null;
}
