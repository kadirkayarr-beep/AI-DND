// A2.5 (Task 3): dictation through the browser's own Web Speech API, started only by the player. No API: no button.
// Final results only are added to the draft; a refused microphone and any other error read as one plain sentence.
import assert from 'node:assert/strict';
import path from 'node:path';
import { after, before, test } from 'node:test';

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
  constructor() { SahteTanima.son = this; this.basladi = 0; this.durdu = 0; }
  start() { this.basladi += 1; }
  stop() { this.durdu += 1; }
  abort() { this.durdu += 1; }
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
