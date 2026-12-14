import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import vm from 'node:vm';
import { test } from 'node:test';
import ts from 'typescript';
import { readGameBrowserSource } from './helpers/read-game-browser-source.mjs';

// D-574 (save flow): the Save button's handler is characterised here (browserless, the real closure run in a vm), then it lives in
// src/pages/game/use-save-campaign.ts and GameBrowser only mounts it.
const source = readGameBrowserSource();
const ast = ts.createSourceFile('game-browser.tsx', source, ts.ScriptTarget.Latest, true, ts.ScriptKind.TSX);
let found;
(function visit(node) {
  if (ts.isVariableDeclaration(node) && node.name.getText(ast) === 'handleSave') found = node;
  ts.forEachChild(node, visit);
})(ast);
assert.ok(found, 'handleSave exists');
const code = ts.transpileModule(`globalThis.save = ${found.initializer.getText(ast)};`, { compilerOptions: { target: ts.ScriptTarget.ES2022 } }).outputText;

// Objects made inside the vm have another Object.prototype; compare them by their JSON.
const plain = (value) => JSON.parse(JSON.stringify(value));

function harness({ campaignId = 'campaign-a', isPending = false } = {}) {
  const calls = { mutate: [], notices: [], late: [], invalidated: [] };
  const openCampaign = { current: campaignId };
  const env = {
    campaignId,
    openCampaign,
    saveCampaign: { isPending, mutate(variables, options) { calls.mutate.push({ variables, options }); } },
    setNotice(value) { calls.notices.push(value); },
    onLateFailure(value) { calls.late.push(value); },
    queryClient: { invalidateQueries(query) { calls.invalidated.push(query); return Promise.resolve(); } },
    getGetCampaignsQueryKey: () => ['campaigns'],
    friendlyError: (error, fallback) => `${fallback}|${error.message}`,
  };
  vm.runInNewContext(code, env);
  return { calls, save: env.save, openCampaign };
}

test('save does nothing without a campaign or while a save is already running', () => {
  for (const options of [{ campaignId: '' }, { isPending: true }]) {
    const h = harness(options);
    h.save();
    assert.deepEqual(h.calls.mutate, []);
    assert.deepEqual(h.calls.notices, []);
  }
});

test('save sends the campaign id once, then says it was saved and refreshes the campaign list', () => {
  const h = harness();
  h.save();
  assert.equal(h.calls.mutate.length, 1);
  assert.deepEqual(plain(h.calls.mutate[0].variables), { campaignId: 'campaign-a' });
  assert.deepEqual(h.calls.notices, []);
  h.calls.mutate[0].options.onSuccess();
  assert.deepEqual(plain(h.calls.notices), [{ tone: 'success', title: 'Macera kaydedildi', detail: 'Yolculuğunun izleri güvenle saklandı.' }]);
  assert.deepEqual(plain(h.calls.invalidated), [{ queryKey: ['campaigns'] }]);
});

test('a failed save shows the friendly error and refreshes nothing', () => {
  const h = harness();
  h.save();
  h.calls.mutate[0].options.onError(new Error('boom'));
  assert.deepEqual(h.calls.late, []);
  assert.deepEqual(plain(h.calls.notices), [{ tone: 'error', title: 'Kayıt tamamlanamadı', detail: 'Macera güvenli biçimde kaydedilemedi.|boom' }]);
  assert.deepEqual(h.calls.invalidated, []);
});

test('a save answer that comes after another campaign was opened, or none, never reads as that campaign\'s own', () => {
  for (const now of ['campaign-b', '']) {
    for (const answer of ['onSuccess', 'onError']) {
      const h = harness();
      h.save();
      h.openCampaign.current = now;
      h.calls.mutate[0].options[answer](new Error('boom'));
      assert.deepEqual(h.calls.notices, [], `${answer} with ${now || 'no campaign'} open`);
      // A late success is silent. A late failure is never lost: the page says it, and says which campaign it was not.
      assert.deepEqual(plain(h.calls.late), answer === 'onSuccess' ? [] : [{ tone: 'error', title: 'Önceki maceranın kaydı tamamlanamadı', detail: 'Macera güvenli biçimde kaydedilemedi.|boom' }]);
      // The save itself is real, so the campaign list is still read again.
      assert.equal(h.calls.invalidated.length, answer === 'onSuccess' ? 1 : 0);
    }
  }
});

test('the save flow lives in its own hook and GameBrowser keeps no save mutation of its own', async () => {
  const hook = await readFile(new URL('../src/pages/game/use-save-campaign.ts', import.meta.url), 'utf8');
  assert.match(hook, /export function useSaveCampaignAction\(/);
  assert.match(hook, /saveCampaign\.mutate\(/);
  assert.match(hook, /openCampaign\.current = campaignId;/, 'the open campaign is followed on every render');
  const page = await readFile(new URL('../src/pages/game-browser.tsx', import.meta.url), 'utf8');
  assert.match(page, /useSaveCampaignAction\(/);
  assert.match(page, /onLateFailure: \(next\) => setNotice\(\(current\) => \(current\?\.retry \|\| current\?\.recover \|\| current\?\.recheck \? current : next\)\)/, 'a late failure goes to the page notice and never hides the notice of an uncertain turn');
  assert.doesNotMatch(page, /saveCampaign\.mutate\(|useSaveCampaign\(\)/);
});
