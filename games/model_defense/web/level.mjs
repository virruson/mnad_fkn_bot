export const EXAMPLES = {
  blueEnemy: { kind: 'enemy', color: 'blue', label: 'Враг', hull: 'Синий корпус' },
  redFriend: { kind: 'friend', color: 'red', label: 'Свой', hull: 'Красный корпус' },
  redEnemy: { kind: 'enemy', color: 'red', label: 'Враг', hull: 'Красный корпус' },
  blueFriend: { kind: 'friend', color: 'blue', label: 'Свой', hull: 'Синий корпус' },
};

export const OUTCOMES = {
  intercept: { title: 'Враг перехвачен', detail: 'Турель остановила врага', mark: '◇', tone: 'success' },
  through: { title: 'Свой пропущен', detail: 'Союзник прошел через ворота', mark: '✓', tone: 'success' },
  breach: { title: 'Враг прорвался', detail: 'Прочность базы снизилась на 1', mark: '−1', tone: 'damage' },
  friendlyFire: { title: 'Свой сбит', detail: 'Турель приняла союзника за врага', mark: '×', tone: 'error' },
};

const WAVES = [
  [
    { ...EXAMPLES.redEnemy, outcome: 'intercept' },
    { ...EXAMPLES.blueFriend, outcome: 'through' },
    { ...EXAMPLES.redEnemy, outcome: 'intercept' },
    { ...EXAMPLES.blueFriend, outcome: 'through' },
  ],
  [
    { ...EXAMPLES.blueEnemy, outcome: 'breach' },
    { ...EXAMPLES.blueFriend, outcome: 'through' },
    { ...EXAMPLES.redFriend, outcome: 'friendlyFire' },
  ],
  ['friend', 'enemy', 'friend', 'friend', 'enemy'],
];

const DURATION = { brief: 3200, flight: 6800, impact: 2200, training: 1350 };
export const LANES = [27, 73, 50, 27, 73];
export const ARRIVAL = { intercept: 59, friendlyFire: 57, breach: 92, through: 96 };

export class Level {
  constructor() {
    this.reset();
  }

  reset() {
    this.screen = 'start';
    this.wave = 1;
    this.base = 3;
    this.friends = 0;
    this.selected = new Set();
    this.paused = false;
    this.ships = [];
    this.index = 0;
    this.stage = 'brief';
    this.elapsed = 0;
    this.finalOutcomes = [];
  }

  start() {
    if (this.screen === 'start') this.beginWave(1);
  }

  enterHangar() {
    if (this.screen === 'hangar-ready') this.screen = 'hangar';
  }

  select(id) {
    if (this.screen !== 'hangar' || !Object.hasOwn(EXAMPLES, id)) return 'ignored';
    if (this.selected.delete(id)) return 'changed';
    if (this.selected.size === 2) return 'full';
    this.selected.add(id);
    return 'changed';
  }

  train() {
    if (this.screen !== 'hangar' || this.selected.size !== 2) return false;
    this.screen = 'training';
    this.elapsed = 0;
    return true;
  }

  beginWave(wave) {
    this.screen = 'wave';
    this.wave = wave;
    this.index = 0;
    this.stage = 'brief';
    this.elapsed = 0;
    this.ships = WAVES[wave - 1];
    if (wave === 3) {
      this.ships = this.ships.map(kind => kind === 'enemy'
        ? { kind, color: 'violet', outcome: this.selected.has('blueEnemy') ? 'intercept' : 'breach' }
        : { kind, color: 'amber', outcome: this.selected.has('redFriend') ? 'through' : 'friendlyFire' });
    }
  }

  get progress() {
    return Math.min(1, this.elapsed / DURATION.flight);
  }

  get summary() {
    const stoppedEnemy = this.finalOutcomes.includes('intercept');
    const passedFriend = this.finalOutcomes.includes('through');
    if (stoppedEnemy && passedFriend) return 'Турель распознала корабли новых цветов.';
    if (stoppedEnemy) return 'Враги перехвачены. Свои все еще сбиты.';
    if (passedFriend) return 'Свои прошли. Враги прорвались.';
    return 'Попробуйте примеры, на которых турель ошиблась.';
  }

  tick(ms) {
    if (this.paused || !['wave', 'training'].includes(this.screen)) return false;
    const phase = this.screen === 'training' ? 'training' : this.stage;
    this.elapsed += ms;
    // Отдельный переход на кадр, чтобы каждое событие успело появиться на поле.
    if (this.elapsed < DURATION[phase]) return false;
    this.elapsed = 0;
    if (phase === 'training') {
      this.beginWave(3);
    } else if (phase === 'brief') {
      this.stage = 'flight';
    } else if (phase === 'flight') {
      const { outcome } = this.ships[this.index];
      if (outcome === 'breach') this.base--;
      if (outcome === 'through') this.friends++;
      if (this.wave === 3) this.finalOutcomes.push(outcome);
      this.stage = 'impact';
    } else if (this.index < this.ships.length - 1 && this.base > 0) {
      this.index++;
      this.stage = 'flight';
    } else if (this.wave === 1) {
      this.beginWave(2);
    } else {
      this.screen = this.wave === 2 ? 'hangar-ready' : 'result';
    }
    return true;
  }
}
