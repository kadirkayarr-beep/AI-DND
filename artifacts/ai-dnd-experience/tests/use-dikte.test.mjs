// A2.5 (Task 3): dictation through the browser's own Web Speech API, started only by the player. No API: no button.
// Final results only are added to the draft; a refused microphone and any other error read as one plain sentence.
import assert from 'node:assert/strict';
import path from 'node:path';
import { after, before, test } from 'node:test';
import { kurBelge } from './helpers/mini-belge.mjs';

process.env.PORT ||= '4198';
process.env.BASE_PATH ||= '/';
delete process.env.REPL_ID;

// Test-only seam: the inner pieces of use-dikte.ts the app does not import (exported they would be unused for knip).
const seam = {
  name: 'use-dikte-test-seam', enforce: 'pre',
  transform(code, id) {
    if (id.replaceAll('\\', '/').endsWith('/src/lib/use-dikte.ts')) return `${code}\nexport { tanimaSinifi, dikteBaslat };`;
    return undefined;
  },
};

// The hook-level tests mount for real (react-dom/client) on the minimal document; SpeechRecognition is set per test.
const { belge, pencere } = kurBelge();

let vite, React, render, dikte;
before(async () => {
  const { createServer } = await import('vite');
  vite = await createServer({ configFile: path.join(process.cwd(), 'vite.config.ts'),
    server: { middlewareMode: true }, appType: 'custom', logLevel: 'silent', plugins: [seam] });
  dikte = await vite.ssrLoadModule('/src/lib/use-dikte.ts');
  React = await import('react');
  render = (await import('react-dom/server')).renderToStaticMarkup;
});
after(async () => { await vite?.close(); });

class SahteTanima {
  static son = null;
  static hepsi = [];
  constructor() { SahteTanima.son = this; SahteTanima.hepsi.push(this); this.basladi = 0; this.durdu = 0; this.kesildi = 0; }
  start() { this.basladi += 1; }
  stop() { this.durdu += 1; }
  abort() { this.kesildi += 1; }
  sonuc(parcalar) {
    const results = parcalar.map(([metin, isFinal]) => Object.assign([{ transcript: metin }], { isFinal }));
    this.onresult?.({ resultIndex: 0, results });
  }
}

test('no API: destek is false and nothing starts (the microphone button is not rendered)', () => {
  assert.equal(dikte.tanimaSinifi(undefined), null);
  assert.equal(dikte.tanimaSinifi({}), null);
  assert.equal(dikte.tanimaSinifi({ webkitSpeechRecognition: SahteTanima }), SahteTanima);
  let goru;
  function Prob() { goru = dikte.useDikte(() => {}); return null; }
  render(React.createElement(Prob));
  assert.equal(goru.destek, false);
  assert.equal(goru.dinliyor, false);
  assert.equal(goru.hata, null);
});

test('a fake recognition in Turkish: only final results reach ekle', () => {
  const eklenen = [];
  const t = dikte.dikteBaslat(SahteTanima, { ekle: (m) => eklenen.push(m), hata() {}, bitti() {} });
  assert.equal(t.lang, 'tr-TR');
  assert.equal(t.interimResults, false);
  assert.equal(t.basladi, 1);
  t.sonuc([['kapıyı ara', false]]);
  t.sonuc([['kapıyı aralıyorum', true]]);
  assert.deepEqual(eklenen, ['kapıyı aralıyorum']);
});

test('errors: a refused microphone and any other error have their exact sentence; the end is reported', () => {
  const hatalar = []; let bitti = 0;
  const t = dikte.dikteBaslat(SahteTanima, { ekle() {}, hata: (m) => hatalar.push(m), bitti: () => { bitti += 1; } });
  t.onerror({ error: 'not-allowed' });
  t.onerror({ error: 'service-not-allowed' });
  t.onerror({ error: 'network' });
  t.onend();
  assert.deepEqual(hatalar, ['Mikrofon izni verilmedi.', 'Mikrofon izni verilmedi.', 'Ses alınamadı.']);
  assert.equal(bitti, 1);
});

// Fix round 1 (review): the hook itself, mounted. `kapali` is the writing field being unavailable: a turn is sending or
// death closed the field (story-column passes `sending || writingClosed`); listening stops then.
async function kur(ekle = () => {}, kapali = false) {
  const { createRoot } = await import('react-dom/client');
  pencere.SpeechRecognition = SahteTanima;
  SahteTanima.hepsi = [];
  const goru = { son: null };
  function Prob({ kapali: k }) { goru.son = dikte.useDikte(ekle, k); return null; }
  const kap = belge.body.appendChild(belge.createElement('div'));
  const kok = createRoot(kap);
  const ciz = (k) => React.act(async () => { kok.render(React.createElement(Prob, { kapali: k })); });
  await ciz(kapali);
  return {
    goru, ciz,
    act: (f) => React.act(async () => { f(); }),
    kaldir: async () => { await React.act(async () => kok.unmount()); belge.body.removeChild(kap); delete pencere.SpeechRecognition; },
  };
}

test('hook: two starts in one tick make one recognition; Kapat stops it', async () => {
  const h = await kur();
  try {
    assert.equal(h.goru.son.destek, true);
    await h.act(() => { h.goru.son.degistir(true); h.goru.son.degistir(true); });
    assert.equal(SahteTanima.hepsi.length, 1, 'one instance');
    assert.equal(h.goru.son.dinliyor, true);
    await h.act(() => h.goru.son.degistir(false));
    assert.equal(SahteTanima.hepsi[0].durdu, 1, 'stopped');
    assert.equal(h.goru.son.dinliyor, false);
  } finally { await h.kaldir(); }
});

test('hook: leaving the page aborts a running recognition', async () => {
  const h = await kur();
  await h.act(() => h.goru.son.degistir(true));
  const t = SahteTanima.son;
  await h.kaldir();
  assert.equal(t.kesildi, 1, 'aborted on unmount');
});

test('hook: words, an error or an end from a stopped recognition change nothing', async () => {
  const eklenen = [];
  const h = await kur((m) => eklenen.push(m));
  try {
    await h.act(() => h.goru.son.degistir(true));
    const eski = SahteTanima.son;
    await h.act(() => h.goru.son.degistir(false));
    await h.act(() => h.goru.son.degistir(true));
    const yeni = SahteTanima.son;
    assert.notEqual(eski, yeni);
    await h.act(() => { eski.sonuc([['eski söz', true]]); eski.onerror({ error: 'network' }); eski.onend(); });
    assert.deepEqual(eklenen, [], 'the stale words are not added');
    assert.equal(h.goru.son.hata, null, 'the stale error is not shown');
    assert.equal(h.goru.son.dinliyor, true, 'the stale end does not switch the live one off');
    await h.act(() => yeni.sonuc([['yeni söz', true]]));
    assert.deepEqual(eklenen, ['yeni söz']);
  } finally { await h.kaldir(); }
});

test('hook: a send starting (or death closing the field) stops listening; no words reach the draft after it', async () => {
  const eklenen = [];
  const h = await kur((m) => eklenen.push(m));
  try {
    await h.act(() => h.goru.son.degistir(true));
    const t = SahteTanima.son;
    await h.ciz(true);
    assert.equal(t.durdu, 1, 'stopped when the field became unavailable');
    assert.equal(h.goru.son.dinliyor, false);
    await h.act(() => t.sonuc([['geç kalan söz', true]]));
    assert.deepEqual(eklenen, [], 'nothing is added after the stop');
    await h.act(() => h.goru.son.degistir(true));
    assert.equal(SahteTanima.hepsi.length, 1, 'no new start while the field is unavailable');
  } finally { await h.kaldir(); }
});

test('story-column passes the closed state: a send or death stops dictation', async () => {
  const { readFile } = await import('node:fs/promises');
  const column = await readFile('src/pages/game/story-column.tsx', 'utf8');
  assert.match(column, /const dikte = useDikte\(\(words\) => \{[\s\S]*?\}, sending \|\| writingClosed\);/);
});
