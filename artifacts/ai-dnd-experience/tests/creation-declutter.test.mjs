import test from 'node:test';
import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import { readCreationSource } from './helpers/read-creation-source.mjs';

// Plan part A: creation shows choices, not explanations. The level picker stays; its lead-in sentence goes.
const source = readCreationSource();

test('the starting-level block keeps its controls but not the explanatory sentence', () => {
  assert.match(source, /data-testid="starting-level-block"/);
  assert.match(source, /<StartingLevelControl /);
  assert.doesNotMatch(source, /deneyimli başlamak istersen/);
});
