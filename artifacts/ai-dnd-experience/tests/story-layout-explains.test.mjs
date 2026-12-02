import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { test } from 'node:test';
import ts from 'typescript';

// D-617: layoutExplainsPosition edge cases (browserless; the function is cut out of use-story-scroll.ts).
const text = readFileSync('src/pages/game/use-story-scroll.ts', 'utf8');
const start = text.indexOf('const layoutExplainsPosition = (');
const end = text.indexOf('\n  };', start) + 4;
assert.ok(start > 0 && end > start, 'function found');
const body = text.slice(start, end).replace('const layoutExplainsPosition =', 'return');
const fn = new Function(ts.transpileModule(`(() => { ${body.replace(/;$/, '')}; })()`, { compilerOptions: { target: ts.ScriptTarget.ES2022 } }).outputText.replace(/^\(\(\) =>/, 'return (() =>'));
const explains = fn();
const base = { width: 300, height: 200, contentHeight: 1000 };

test('a: unchanged layout never explains a move', () => {
  assert.equal(explains(base, { ...base, top: 800 }), false);
});
test('b: view at the bottom after a change is explained; distance equal to the allowance still is, one more is not', () => {
  assert.equal(explains(base, { ...base, contentHeight: 1100, top: 900 }), true);
  assert.equal(explains(base, { ...base, contentHeight: 1100, top: 800 }), true, 'distance 100 equals allowance 100');
  assert.equal(explains(base, { ...base, contentHeight: 1100, top: 799 }), false, 'distance 101');
});
test('c: width-only change allows no distance; height and content changes add up in absolute value', () => {
  assert.equal(explains(base, { ...base, width: 320, top: 800 }), true);
  assert.equal(explains(base, { ...base, width: 320, top: 799 }), false);
  assert.equal(explains(base, { ...base, height: 150, contentHeight: 1050, top: 800 }), true, 'allowance 50 + 50 = 100: distance 100');
  assert.equal(explains(base, { ...base, height: 150, contentHeight: 1050, top: 799 }), false);
});
