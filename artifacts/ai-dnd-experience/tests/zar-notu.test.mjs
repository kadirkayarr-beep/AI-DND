// A2.7 (Task 3): the margin dice note. It says the engine's roll in one sentence, shows the d20 the engine kept (never
// another value), and opens the full check (both dice, the kept one marked, modes, modifiers, total, DC, outcome)
// with a button, not a <details>.
import assert from 'node:assert/strict';
import path from 'node:path';
import { after, before, test } from 'node:test';

process.env.PORT ||= '4197';
process.env.BASE_PATH ||= '/';
delete process.env.REPL_ID;

let vite, React, render, ZarNotu;
before(async () => {
  const { createServer } = await import('vite');
  vite = await createServer({ configFile: path.join(process.cwd(), 'vite.config.ts'),
    server: { middlewareMode: true }, appType: 'custom', logLevel: 'silent' });
  ({ ZarNotu } = await vite.ssrLoadModule('/src/components/kitap/zar-notu.tsx'));
  React = await import('react');
  render = (result) => (async () => (await import('react-dom/server')).renderToStaticMarkup(React.createElement(ZarNotu, { result })))();
});
after(async () => { await vite?.close(); });

const kontrol = { skill: 'Stealth', ability: 'dexterity', d20: 8, proficient: true, ability_modifier: 1, proficiency_modifier: 2,
  total_modifier: 3, total: 11, difficulty: 'medium', dc: 15, outcome: 'failure' };
const zarDegerleri = (html) => [...html.matchAll(/aria-label="d20 zarı: (\d+)"/g)].map((m) => Number(m[1]));

test('failure and success read as one margin sentence beside the engine die', async () => {
  const kotu = await render(kontrol);
  assert.match(kotu, /class="kitap-kenar-metin kitap-kenar"[\s\S]*?Gizlilik zarı 11, zorluk 15\. Başaramadın\./);
  assert.deepEqual(zarDegerleri(kotu), [8]);
  const iyi = await render({ ...kontrol, d20: 17, total: 20, outcome: 'success' });
  assert.match(iyi, /Gizlilik zarı 20, zorluk 15\. Başardın\./);
  assert.deepEqual(zarDegerleri(iyi), [17]);
});

test('the disclosure is a button with aria-expanded; the full check is inside, closed at first; test ids stay', async () => {
  const html = await render(kontrol);
  assert.doesNotMatch(html, /<details|<summary/);
  const dugme = html.match(/<button[^>]*aria-expanded="false"[^>]*aria-controls="([^"]+)"[^>]*>/);
  assert.ok(dugme, 'a closed disclosure button');
  assert.match(html, new RegExp(`id="${dugme[1]}"[^>]*hidden`));
  assert.match(html, /data-testid="skill-check-result"/);
  assert.match(html, /<dt>Zorluk<\/dt><dd>Orta, DC 15<\/dd>/);
  assert.match(html, /<dt>Toplam<\/dt><dd>11<\/dd>/);
  assert.match(html, /<dt>Sonuç<\/dt><dd>Başarısız<\/dd>/);
});

test('advantage [14, 7]: both dice listed, 14 marked as kept, the drawn die shows 14', async () => {
  const html = await render({ ...kontrol, d20: 14, d20_rolls: [14, 7], advantage: true, total: 17 });
  assert.match(html, /Avantaj/);
  assert.match(html, /<span class="skill-check-result__die skill-check-result__die--kept"[^>]*>14<span class="sr-only"> \(tutulan\)<\/span><\/span><span class="skill-check-result__die">7<\/span>/);
  assert.deepEqual(zarDegerleri(html), [14]);
});

test('no d20_rolls: only d20 is shown; equal dice [9, 9]: one marked; no DC: no difficulty in the sentence', async () => {
  const tek = await render(kontrol);
  assert.doesNotMatch(tek, /skill-check-result__die/);
  const esit = await render({ ...kontrol, d20: 9, d20_rolls: [9, 9], disadvantage: true, total: 12 });
  assert.equal((esit.match(/skill-check-result__die--kept/g) ?? []).length, 1);
  assert.match(esit, /Dezavantaj/);
  assert.deepEqual(zarDegerleri(esit), [9]);
  const dcsiz = await render({ ...kontrol, dc: undefined, outcome: undefined });
  assert.match(dcsiz, /Gizlilik zarı 11\.</);
  assert.doesNotMatch(dcsiz, /zorluk/);
});

test('the die never shows a value other than d20, whatever the roll list says', async () => {
  for (const [d20, rolls] of [[3, [3, 19]], [19, [3, 19]], [12, [5, 6]]]) {
    assert.deepEqual(zarDegerleri(await render({ ...kontrol, d20, d20_rolls: rolls, advantage: true })), [d20]);
  }
});
