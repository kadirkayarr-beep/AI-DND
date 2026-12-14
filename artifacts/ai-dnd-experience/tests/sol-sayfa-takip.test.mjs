// Task 8 fix round 1 (I1, I2): the left page of two follows its end; only the reader's own move stops it.
// Browserless: the production function runs on a fake box whose scroll events are queued like the browser's.
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { test } from 'node:test';
import ts from 'typescript';
import { solSayfayiTakipEt } from '../src/pages/game/sol-sayfa-takip.ts';

function kutuYap({ yukseklik = 300, genislik = 600, icerik = 1000, yer } = {}) {
  const dinleyiciler = {}; const bekleyen = [];
  let ust = 0; let gozcu = null;
  const sirala = () => { if (!bekleyen.length) bekleyen.push(1); }; // one scroll event per frame, as in the browser
  const kutu = {
    clientHeight: yukseklik, clientWidth: genislik, scrollHeight: icerik, firstElementChild: null,
    get scrollTop() { return ust; },
    set scrollTop(deger) { const yeni = Math.max(0, Math.min(deger, kutu.scrollHeight - kutu.clientHeight)); if (yeni !== ust) { ust = yeni; sirala(); } },
    addEventListener(tur, geriCagri) { dinleyiciler[tur] = geriCagri; }, removeEventListener() {},
  };
  globalThis.ResizeObserver = class { constructor(geriCagri) { gozcu = geriCagri; } observe() {} disconnect() {} };
  const durdur = solSayfayiTakipEt(kutu, yer);
  return {
    kutu, durdur,
    // Layout changed by script; the browser clamps the position (which queues a scroll event) but runs no observer yet.
    boyut(yukseklikYeni = kutu.clientHeight, genislikYeni = kutu.clientWidth, icerikYeni = kutu.scrollHeight) {
      kutu.clientHeight = yukseklikYeni; kutu.clientWidth = genislikYeni; kutu.scrollHeight = icerikYeni;
      const sinir = Math.max(0, icerikYeni - yukseklikYeni);
      if (ust > sinir) { ust = sinir; sirala(); }
    },
    scrollOlaylari() { while (bekleyen.length) { bekleyen.pop(); dinleyiciler.scroll?.(); } },
    gozcuCalistir() { gozcu?.([]); },
    // A frame: queued scroll events first, then the observer.
    kare() { this.scrollOlaylari(); this.gozcuCalistir(); },
    okuyucu(ustYeni) { kutu.scrollTop = ustYeni; this.scrollOlaylari(); },
    sonda() { return kutu.scrollTop + kutu.clientHeight >= kutu.scrollHeight - 1; },
  };
}

test('successiveResizesKeepTheEnd: a box narrowed in 30 quick steps still rests on its last line', () => {
  const k = kutuYap();
  assert.equal(k.sonda(), true);
  for (let adim = 0; adim < 30; adim += 1) { k.boyut(300, 600 - (adim + 1) * 16, 1000 + (adim + 1) * 37); k.kare(); }
  assert.equal(k.sonda(), true, `ended ${k.kutu.scrollHeight - k.kutu.clientHeight - k.kutu.scrollTop} px off the end`);
});

test('growthBeforeTheQueuedScrollKeepsTheEnd: text that grows before the scroll event arrives does not stop the following', () => {
  const k = kutuYap();
  k.boyut(300, 600, 1400); k.gozcuCalistir(); // follows to the end; its scroll event is queued
  k.boyut(300, 600, 1900); // grows again before that event arrives
  k.kare();
  assert.equal(k.sonda(), true, `ended ${k.kutu.scrollHeight - k.kutu.clientHeight - k.kutu.scrollTop} px off the end`);
});

test('openedNoteKeepsThePlace: a reader who scrolled up stays where they are when a dice note opens', () => {
  const k = kutuYap();
  k.okuyucu(300);
  k.boyut(300, 600, 1250); k.kare();
  assert.equal(k.kutu.scrollTop, 300);
});

// Task 8 fix round 2 (F1): one ArrowUp (about 40 px) is a reader; a note or a turn must not move them.
test('aReaderOneKeyPressUpKeepsThePlace: 40 px above the end, a note opens and a new turn arrives', () => {
  const k = kutuYap();
  k.okuyucu(660); // 40 px above the end of 1000
  k.boyut(300, 600, 1150); k.kare(); // a dice note opens: the page grows 150 px
  assert.equal(k.kutu.scrollTop, 660, 'the opened note does not move the reader');
  k.boyut(300, 600, 1330); k.kare(); // a new turn moves lines onto the page
  assert.equal(k.kutu.scrollTop, 660, 'the new turn does not move the reader');
});

// Task 8 fix round 2 (F4): the left page is rebuilt by a bookmark round trip; a reader who had scrolled up keeps the place.
test('leftPageKeepsThePlaceOnABookmarkRoundTrip: a reader returns to their place, one at the end to the end', () => {
  const yer = { current: null };
  const a = kutuYap({ yer });
  a.okuyucu(300); a.durdur();
  const b = kutuYap({ yer });
  assert.equal(b.kutu.scrollTop, 300, 'the place is kept');
  b.okuyucu(700); // back at the end
  b.durdur();
  const c = kutuYap({ yer });
  assert.equal(c.sonda(), true, 'a reader who finished reading returns to the end');
});

test('typeSizeChangeKeepsTheEnd: a bigger type size at the end stays at the end', () => {
  const k = kutuYap();
  k.boyut(300, 600, 1400); k.kare();
  assert.equal(k.sonda(), true);
});

test('newTurnKeepsAReaderAndCarriesTheOneAtTheEnd', () => {
  const geride = kutuYap();
  geride.okuyucu(200);
  geride.boyut(300, 600, 1180); geride.kare(); // a new turn moves two lines onto the left page
  assert.equal(geride.kutu.scrollTop, 200, 'the reader of earlier lines is not thrown to the end');
  const sonda = kutuYap();
  sonda.boyut(300, 600, 1180); sonda.kare();
  assert.equal(sonda.sonda(), true, 'a reader at the end is carried along');
});

test('theEffectDoesNotRestartOnEveryTurn: the left page effect depends on the page role only, not on the split', () => {
  const kaynak = readFileSync(new URL('../src/components/campaign-transcript.tsx', import.meta.url), 'utf8');
  const ast = ts.createSourceFile('campaign-transcript.tsx', kaynak, ts.ScriptTarget.Latest, true, ts.ScriptKind.TSX);
  let bagimlilik; let bulundu = false;
  const gez = (dugum) => {
    if (ts.isCallExpression(dugum) && dugum.expression.getText(ast) === 'useLayoutEffect' && (dugum.arguments[0]?.getText(ast) ?? '').includes('solSayfayiTakipEt')) { bulundu = true; bagimlilik = dugum.arguments[1]?.getText(ast); }
    ts.forEachChild(dugum, gez);
  };
  gez(ast);
  assert.ok(bulundu, 'the left page effect uses solSayfayiTakipEt');
  assert.equal(bagimlilik, '[bolum]');
});
