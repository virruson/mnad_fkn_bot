import assert from 'node:assert/strict';
import test from 'node:test';
import { Level } from '../games/model_defense/web/level.mjs';

const PAIRS = [
  ['blueEnemy', 'redFriend', true, true, 2, 6, 'Турель распознала корабли новых цветов.'],
  ['blueEnemy', 'redEnemy', true, false, 2, 3, 'Враги перехвачены. Свои все еще сбиты.'],
  ['blueEnemy', 'blueFriend', true, false, 2, 3, 'Враги перехвачены. Свои все еще сбиты.'],
  ['redFriend', 'redEnemy', false, true, 0, 6, 'Свои прошли. Враги прорвались.'],
  ['redFriend', 'blueFriend', false, true, 0, 6, 'Свои прошли. Враги прорвались.'],
  ['redEnemy', 'blueFriend', false, false, 0, 3, 'Попробуйте примеры, на которых турель ошиблась.'],
];

function until(level, screen) {
  const events = [];
  for (let frame = 0; frame < 60 && level.screen !== screen; frame++) {
    const changed = level.tick(10000);
    if (changed && level.screen === 'wave' && level.stage === 'impact') {
      events.push([level.wave, level.index, level.ships[level.index].outcome, level.base, level.friends]);
    }
  }
  assert.equal(level.screen, screen);
  return events;
}

function enterHangar() {
  const game = new Level();
  game.start();
  assert.deepEqual(until(game, 'hangar-ready'), [
    [1, 0, 'intercept', 3, 0],
    [1, 1, 'through', 3, 1],
    [1, 2, 'intercept', 3, 1],
    [1, 3, 'through', 3, 2],
    [2, 0, 'breach', 2, 2],
    [2, 1, 'through', 2, 3],
    [2, 2, 'friendlyFire', 2, 3],
  ]);
  assert.equal(game.tick(10000), false);
  game.enterHangar();
  return game;
}

for (const [first, second, enemiesStopped, friendsPassed, expectedBase, expectedFriends, summary] of PAIRS) {
  for (const pair of [[first, second], [second, first]]) {
    test(pair.join(' + '), () => {
      const game = enterHangar();
      for (const id of pair) assert.equal(game.select(id), 'changed');
      assert.equal(game.train(), true);
      assert.equal(game.train(), false);
      let base = 2;
      let friends = 3;
      const expectedEvents = [false, true, false, false, true].map((enemy, index) => {
        if (enemy && !enemiesStopped) base--;
        if (!enemy && friendsPassed) friends++;
        const outcome = enemy ? (enemiesStopped ? 'intercept' : 'breach')
          : (friendsPassed ? 'through' : 'friendlyFire');
        return [3, index, outcome, base, friends];
      });
      const events = until(game, 'result');
      assert.deepEqual(events, expectedEvents);
      assert.deepEqual([game.base, game.friends, game.summary], [expectedBase, expectedFriends, summary]);
      assert.equal(game.tick(10000), false);
    });
  }
}

test('ангар принимает ровно два примера и сохраняет пару при третьем нажатии', () => {
  const game = enterHangar();
  assert.equal(game.train(), false);
  assert.equal(game.select('blueEnemy'), 'changed');
  assert.equal(game.train(), false);
  game.select('redFriend');
  assert.equal(game.select('redEnemy'), 'full');
  assert.deepEqual([...game.selected], ['blueEnemy', 'redFriend']);
  game.select('redFriend');
  assert.equal(game.select('redEnemy'), 'changed');
  assert.equal(game.train(), true);
  assert.equal(game.select('blueEnemy'), 'ignored');
  assert.deepEqual([...game.selected], ['blueEnemy', 'redEnemy']);
});

test('пауза сохраняет полет и последнее попадание до продолжения', () => {
  const game = new Level();
  game.start();
  game.tick(10000);
  game.tick(2600);
  const position = game.progress;
  game.paused = true;
  assert.equal(game.tick(10000), false);
  assert.equal(game.progress, position);
  assert.deepEqual([game.base, game.friends, game.index, game.stage], [3, 0, 0, 'flight']);
  game.paused = false;
  assert.equal(game.tick(4200), true);
  assert.equal(game.stage, 'impact');
  game.paused = true;
  assert.equal(game.tick(10000), false);
  assert.equal(game.stage, 'impact');
  game.paused = false;
  assert.equal(game.tick(2200), true);
  assert.equal(game.index, 1);
});

test('повтор уровня очищает результат и выбор', () => {
  const game = enterHangar();
  game.select('redEnemy');
  game.select('blueFriend');
  game.train();
  until(game, 'result');
  game.reset();
  assert.deepEqual(
    [game.screen, game.wave, game.base, game.friends, game.selected.size, game.index, game.finalOutcomes.length],
    ['start', 1, 3, 0, 0, 0, 0],
  );
});
