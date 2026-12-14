import test from 'node:test';
import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';

// Plan part L (decision 16): Dinlen is a button pair (short/long) that sends the same words a player may type.
const controls = await readFile('src/components/rest-controls.tsx', 'utf8');
const column = await readFile('src/pages/game/story-column.tsx', 'utf8');
const karakter = await readFile('src/pages/game/kitap-karakter.tsx', 'utf8');

test('rest controls send the spoken rest phrases through the normal move path', () => {
  // The engine's timed owner reads a rest only when the line names how long it lasts (probed against
  // timed_gameplay.resolve_input: "Kısa dinlenme yapıyorum." alone returns None and no rest happens).
  assert.match(controls, /const SHORT_REST = 'Bir saat kısa dinleniyorum\.'/);
  assert.match(controls, /const LONG_REST = '8 saat uyuyarak uzun dinlenme yapıyorum\.'/);
  assert.match(controls, /data-testid="button-rest-short"/);
  assert.match(controls, /data-testid="button-rest-long"/);
  assert.match(controls, /onSend\(/);
});
test('rest controls are hidden in combat and while down or dead', () => {
  assert.match(controls, /state\.combat\.active/);
  assert.match(controls, /current_hp\s*(<=|===)\s*0|current_hp\s*!==\s*0|death_state/);
});
test('the Karakter page offers rest (K26: only there, no longer in the story column) and disables it, with the reason, while no move can go out', () => {
  assert.match(karakter, /import \{ RestControls \} from '@\/components\/rest-controls'/);
  assert.match(karakter, /<RestControls state=\{state\} onSend=\{onRest\} blocked=\{restBlocked\} \/>/);
  assert.doesNotMatch(column, /RestControls|button-rest-/);
  assert.equal((controls.match(/disabled=\{Boolean\(blocked\)\} aria-describedby=\{blocked \? neden : undefined\}/g) ?? []).length, 2);
});
