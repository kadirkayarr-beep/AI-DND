import assert from 'node:assert/strict';
import { readdirSync, readFileSync, statSync } from 'node:fs';
import path from 'node:path';
import { test } from 'node:test';

// D-164: raw <select> elements are being replaced by the design-system Select (components/ui/select.tsx).
// The allowlist is the measured remainder (57 on 2026-12-02). It only shrinks: a count may go down, never up,
// and a new file with a raw select fails. A replaced file is removed from the list.
const REMAINING = {
  'components/action-economy-panel.tsx': 4, 'components/asi-choice-picker.tsx': 1, 'components/barbarian-starting-creation.tsx': 3,
  'components/caster-level-up.tsx': 3, 'components/creation-steps/abilities-step.tsx': 3, 'components/creation-steps/background-step.tsx': 1,
  'components/creation-steps/equipment-step.tsx': 1, 'components/creation-steps/identity-step.tsx': 6, 'components/creation-steps/review-step.tsx': 1,
  'components/level-up-controls.tsx': 6, 'components/monk-controls.tsx': 2, 'components/paladin-controls.tsx': 1,
  'components/paladin-level-up.tsx': 4, 'components/paladin-starting-creation.tsx': 5, 'components/prepared-caster-starting-creation.tsx': 1,
  'components/rogue-controls.tsx': 1, 'components/shop-panel.tsx': 2, 'components/simple-class-starting-creation.tsx': 2,
  'components/sorcerer-starting-creation.tsx': 1, 'components/species-trait-controls.tsx': 5, 'components/spell-slot-conversion-choice.tsx': 1,
  'pages/game/story-column.tsx': 3,
};
const src = path.join(process.cwd(), 'src');
const walk = (dir) => readdirSync(dir).flatMap((n) => { const f = path.join(dir, n); return statSync(f).isDirectory() ? walk(f) : [f]; });

test('noRawSelectOrLegacyClass: raw <select> count per file never exceeds the shrinking allowlist', () => {
  const found = {};
  for (const file of walk(src).filter((f) => /\.tsx$/.test(f))) {
    const n = (readFileSync(file, 'utf8').match(/<select[\s>]/g) ?? []).length;
    if (n) found[path.relative(src, file).replaceAll(path.sep, '/')] = n;
  }
  const over = Object.entries(found).filter(([f, n]) => n > (REMAINING[f] ?? 0));
  assert.deepEqual(over, [], 'new or more raw <select>: use components/ui/select.tsx');
  const stale = Object.entries(REMAINING).filter(([f, n]) => (found[f] ?? 0) < n);
  assert.deepEqual(stale, [], 'allowlist is larger than the code: shrink it');
});
