import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { test } from 'node:test';

const scripts = JSON.parse(readFileSync(new URL('../package.json', import.meta.url), 'utf8')).scripts;
const standard = scripts['test:standard'].split(/\s+/);

for (const name of ['creation-summary', 'creation-step-order', 'step-dice', 'creation-declutter', 'standard-wiring', 'no-legacy-ui', 'story-layout-explains', 'kitap-hikaye', 'zar-notu', 'use-dikte', 'kitap-akis-kalici', 'death-tally', 'kitap-karakter', 'kitap-canta', 'kitap-oyun-ekrani']) {
  test(`test:standard runs ${name}`, () => {
    assert.ok(standard.includes(`tests/${name}.test.mjs`), `${name} is missing from test:standard`);
  });
}
