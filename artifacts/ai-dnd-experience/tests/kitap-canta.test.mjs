// A2.10 (target image 04): the Çanta bookmark. The inventory as dotted-leader lines, what is worn apart from what is
// carried when the API marks it, and the purse in handwriting. Nothing here is counted or named beyond the state.
import assert from 'node:assert/strict';
import path from 'node:path';
import { after, before, test } from 'node:test';

process.env.PORT ||= '4198';
process.env.BASE_PATH ||= '/';
delete process.env.REPL_ID;

let vite, React, render, KitapCanta, coinText;
before(async () => {
  const { createServer } = await import('vite');
  vite = await createServer({ configFile: path.join(process.cwd(), 'vite.config.ts'),
    server: { middlewareMode: true, hmr: false, watch: null }, appType: 'custom', logLevel: 'silent' });
  ({ KitapCanta } = await vite.ssrLoadModule('/src/pages/game/kitap-canta.tsx'));
  ({ coinText } = await vite.ssrLoadModule('/src/lib/coins.ts'));
  React = await import('react');
  render = (await import('react-dom/server')).renderToStaticMarkup;
});
after(async () => { await vite?.close(); });

const ciz = (inventory, wallet = { total_cp: 1055 }) => render(React.createElement(KitapCanta, { state: { inventory, wallet } }));
const gruplar = (html) => [...html.matchAll(/<h3[^>]*>([^<]+)<\/h3>/g)].map((m) => m[1]);
// Every row as [name, right side]; a row without a right side has null there.
const satirlar = (html) => html.split('<li').slice(1).map((s) => [/class="kitap-esya-adi">([^<]+)</.exec(s)?.[1], /class="kitap-esya-durum">([^<]+)</.exec(s)?.[1] ?? null]);

const ESYA = ['Uzun Kılıç [item_1] (kuşanılmış) (ana el)', 'Kalkan [item_2] (kuşanılmış) (ikinci el)', 'Torch [item_3]', '10 Dart [item_4]', 'Torch [item_5]'];

test('head: "Çanta" with the side text "Taşıdığın her şey"', () => {
  assert.match(ciz(ESYA), /<h2[^>]*>Çanta<\/h2><div class="kitap-bolum-yan">Taşıdığın her şey<\/div>/);
});

test('worn things stand under "Üstünde" with their state, the rest under "Çantada"; the same thing twice is one line with its count', () => {
  const html = ciz(ESYA);
  assert.deepEqual(gruplar(html), ['Üstünde', 'Çantada', 'Kese']);
  assert.deepEqual(satirlar(html), [['Uzun Kılıç', 'kuşanılmış'], ['Kalkan', 'kuşanılmış'], ['Meşale', '2'], ['10 Dart', null]]);
  assert.doesNotMatch(html, /\[item_|ana el|ikinci el|Torch/);
  assert.equal((html.match(/class="kitap-noktali"/g) ?? []).length, 3, 'the dotted leader runs to the right side text');
});

test('two worn things of one name stay two lines', () => {
  assert.deepEqual(satirlar(ciz(['Hançer [item_1] (kuşanılmış) (ana el)', 'Hançer [item_2] (kuşanılmış) (ikinci el)'])),
    [['Hançer', 'kuşanılmış'], ['Hançer', 'kuşanılmış']]);
});

test('nothing marked as worn: one list without group names; only worn things: no empty "Çantada"', () => {
  const tek = ciz(['Kısa kılıç', 'Bira [item_6]']);
  assert.deepEqual(gruplar(tek), ['Kese']);
  assert.deepEqual(satirlar(tek), [['Kısa kılıç', null], ['Bira', null]]);
  assert.deepEqual(gruplar(ciz([ESYA[0]])), ['Üstünde', 'Kese']);
});

test('Kese: the wallet in handwriting, exactly the coin formatter\'s words; no wallet, no purse; no "Son değişiklik" note', () => {
  const html = ciz(ESYA);
  assert.equal(/data-testid="text-inventory-purse"[^>]*>([^<]*)</.exec(html)?.[1], coinText(1055));
  assert.match(html, /<p class="[^"]*kitap-el[^"]*" data-testid="text-inventory-purse"/);
  assert.doesNotMatch(html, /Son değişiklik/);
  assert.doesNotMatch(ciz(ESYA, null), /Kese|text-inventory-purse/);
  assert.match(ciz(ESYA, { total_cp: 0 }), /text-inventory-purse/, 'an empty purse is a fact, it is shown');
});

test('target 04: what is left of the page is ruled, and a screen reader does not meet it', () => {
  assert.match(ciz(ESYA), /text-inventory-purse[\s\S]*<div class="kitap-cizgili" aria-hidden="true"><\/div><\/section>$/);
});

test('empty inventory: "Çanta boş" on ruled lines, the purse still there', () => {
  const html = ciz([]);
  assert.match(html, /role="group" aria-label="Çanta boş"/);
  assert.match(html, /class="kitap-etiket">Çanta boş</);
  assert.doesNotMatch(html, /<li/);
  assert.match(html, /text-inventory-purse/);
});
