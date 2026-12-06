// Book settings store and story-hour theme mapping (pure functions; the two hooks are thin wrappers over them).
import assert from 'node:assert/strict';
import path from 'node:path';
import { after, before, test } from 'node:test';
import { kitapAyarSeam } from './helpers/kitap-ayar-seam.mjs';

process.env.PORT ||= '4193';
process.env.BASE_PATH ||= '/';
delete process.env.REPL_ID;

let vite, m;
before(async () => {
  const { createServer } = await import('vite');
  vite = await createServer({ configFile: path.join(process.cwd(), 'vite.config.ts'),
    server: { middlewareMode: true }, appType: 'custom', logLevel: 'silent', plugins: [kitapAyarSeam] });
  m = await vite.ssrLoadModule('/src/lib/kitap-ayar.ts');
});
after(async () => { await vite?.close(); });

const depo = (ham) => ({ getItem: (k) => (k === m.KITAP_AYAR_ANAHTARI ? ham : null) });

test('hikayeSaati maps engine time of day', () => {
  assert.equal(m.hikayeSaati('dawn'), 'gunduz');
  assert.equal(m.hikayeSaati('day'), 'gunduz');
  assert.equal(m.hikayeSaati('evening'), 'gece');
  assert.equal(m.hikayeSaati('night'), 'gece');
  assert.equal(m.hikayeSaati('midnight-ish'), 'gece');
  assert.equal(m.hikayeSaati(null), 'gece');
  assert.equal(m.hikayeSaati(undefined), 'gece');
});

test('unwTemasi: only karanlik is night', () => {
  assert.equal(m.unwTemasi('gunduz'), 'day');
  assert.equal(m.unwTemasi('gece'), 'day');
  assert.equal(m.unwTemasi('karanlik'), 'night');
});

test('kitapAyariOku falls back per field and never throws', () => {
  assert.equal(m.KITAP_AYAR_ANAHTARI, 'unwritten-kitap-ayar-v1');
  assert.deepEqual(m.VARSAYILAN_KITAP_AYARI,
    { gorunum: 'saat', duzen: 'iki-sayfa', el: 'b', boy: 'normal', lambaKaranlikta: false, efektKapali: false });
  assert.deepEqual(m.kitapAyariOku(depo(null)), m.VARSAYILAN_KITAP_AYARI);
  assert.deepEqual(m.kitapAyariOku(depo('{"gorunum":"mor","el":"c"}')), { ...m.VARSAYILAN_KITAP_AYARI, el: 'c' });
  assert.deepEqual(m.kitapAyariOku(depo('not json')), m.VARSAYILAN_KITAP_AYARI);
  assert.deepEqual(m.kitapAyariOku(depo('null')), m.VARSAYILAN_KITAP_AYARI);
  assert.deepEqual(m.kitapAyariOku(depo('{"lambaKaranlikta":"yes"}')), m.VARSAYILAN_KITAP_AYARI);
  assert.deepEqual(m.kitapAyariOku({ getItem() { throw new Error('boom'); } }), m.VARSAYILAN_KITAP_AYARI);
});

test('kitapAyariYaz round trips and swallows storage errors', () => {
  const kutu = {};
  const deger = { gorunum: 'karanlik', duzen: 'karakter-acik', el: 'a', boy: 'buyuk', lambaKaranlikta: true, efektKapali: true };
  m.kitapAyariYaz(deger, { setItem: (k, v) => { kutu[k] = v; } });
  assert.deepEqual(m.kitapAyariOku(depo(kutu[m.KITAP_AYAR_ANAHTARI])), deger);
  assert.doesNotThrow(() => m.kitapAyariYaz(deger, { setItem() { throw new Error('quota'); } }));
});

test('kokNitelikleri gives the html attribute map', () => {
  const a = { ...m.VARSAYILAN_KITAP_AYARI, el: 'c', boy: 'buyuk', efektKapali: true };
  assert.deepEqual(m.kokNitelikleri('karanlik', a),
    { 'data-kitap-tema': 'karanlik', 'data-kitap-el': 'c', 'data-kitap-boy': 'buyuk', 'data-kitap-efekt': 'kapali', 'data-unw-theme': 'night' });
  assert.deepEqual(m.kokNitelikleri('gunduz', m.VARSAYILAN_KITAP_AYARI),
    { 'data-kitap-tema': 'gunduz', 'data-kitap-el': 'b', 'data-kitap-boy': 'normal', 'data-kitap-efekt': 'acik', 'data-unw-theme': 'day' });
});
