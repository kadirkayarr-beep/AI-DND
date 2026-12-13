import assert from 'node:assert/strict';
import { before, after, test } from 'node:test';
import { readFile } from 'node:fs/promises';
import path from 'node:path';

// D-154: while the engine would take a Hit Die (character.hit_dice.open) the Karakter page shows the offer, a button that
// sends spend_hit_die, and a receipt with the rolled die, the Constitution modifier and the healing.
let stateLib, vite;
before(async () => {
  process.env.PORT ||= '4187'; process.env.BASE_PATH ||= '/';
  const { createServer } = await import('vite');
  vite = await createServer({ configFile: path.join(process.cwd(), 'vite.config.ts'), server: { middlewareMode: true }, appType: 'custom', logLevel: 'silent' });
  stateLib = await vite.ssrLoadModule('/src/lib/species-trait-state.ts');
});
after(async () => await vite?.close());

test('hit dice offer is read only from an open window with dice left', () => {
  const read = stateLib.readHitDiceOffer;
  assert.deepEqual(read({ die: 8, remaining: 2, total: 3, open: true }), { die: 8, remaining: 2, total: 3 });
  assert.equal(read({ die: 8, remaining: 0, total: 3, open: true }), null);
  assert.equal(read({ die: 8, remaining: 2, total: 3, open: false }), null);
  assert.equal(read({ die: 8, remaining: 2, total: 3 }), null);
  assert.equal(read({ die: '8', remaining: 2, total: 3, open: true }), null);
  assert.equal(read({}), null);
  assert.equal(read(null), null);
  assert.equal(read(undefined), null);
});

test('hit dice receipt names the die, the roll, the modifier, the healing and the dice left', () => {
  const text = (ek) => stateLib.hitDiceReceiptText({ dice: [5], modifier: 2, healing: 7, remaining: 1, hit_dice: { die: 8, remaining: 1, total: 3, can_spend: true }, ...ek });
  assert.equal(text(), 'd8 zarı: 5, Dayanıklılık +2 · 7 can yenilendi · 1 / 3 zar kaldı');
  assert.equal(text({ dice: [1], modifier: -3, healing: 1 }), 'd8 zarı: 1, Dayanıklılık −3 · 1 can yenilendi (en az 1) · 1 / 3 zar kaldı');
  assert.equal(text({ dice: [8], healing: 4 }), 'd8 zarı: 8, Dayanıklılık +2 · 4 can yenilendi (canın doldu) · 1 / 3 zar kaldı');
  assert.equal(text({ modifier: undefined }), 'd8 zarı: 5 · 7 can yenilendi · 1 / 3 zar kaldı', 'a receipt stored before the modifier was sent');
  assert.equal(stateLib.hitDiceReceiptText({ healing: 7 }), null);
});

test('the controls send spend_hit_die from a button', async () => {
  const source = await readFile('src/components/hit-dice-controls.tsx', 'utf8');
  assert.match(source, /data-testid="species-action-spend-hit-die"/);
  assert.match(source, /send\(\{ action: 'spend_hit_die' \}\)/);
});
