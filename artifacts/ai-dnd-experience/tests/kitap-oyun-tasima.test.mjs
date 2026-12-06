// Review fix (Task 2): a bookmark change must not rebuild the action area or the writing field. LevelUpControls,
// ShopControls and SpellPreparationControls keep the player's picks in local state, and the composer keeps focus and
// typing, so both slots must keep one tree position on every bookmark. React is mounted for real (react-dom/client)
// on a small in-memory document: no browser, no extra package.
// Task 3: the two parts now sit in two places of a page (the action area after the last entry inside the story flow,
// the writing field at the page foot, outside the flow); each keeps its own single tree position.
import assert from 'node:assert/strict';
import path from 'node:path';
import { after, before, test } from 'node:test';

process.env.PORT ||= '4195';
process.env.BASE_PATH ||= '/';
delete process.env.REPL_ID;

// ---------- a minimal document, enough for react-dom/client and the Radix tabs ----------
class Dugum {
  constructor(nodeType, nodeName, ownerDocument) {
    this.nodeType = nodeType; this.nodeName = nodeName; this.ownerDocument = ownerDocument;
    this.childNodes = []; this.parentNode = null; this.dinleyiciler = [];
  }
  get firstChild() { return this.childNodes[0] ?? null; }
  get lastChild() { return this.childNodes.at(-1) ?? null; }
  get nextSibling() { const k = this.parentNode?.childNodes; return k ? k[k.indexOf(this) + 1] ?? null : null; }
  get previousSibling() { const k = this.parentNode?.childNodes; return k ? k[k.indexOf(this) - 1] ?? null : null; }
  get parentElement() { return this.parentNode?.nodeType === 1 ? this.parentNode : null; }
  appendChild(c) { c.parentNode?.removeChild(c); this.childNodes.push(c); c.parentNode = this; return c; }
  insertBefore(c, ref) {
    if (!ref) return this.appendChild(c);
    c.parentNode?.removeChild(c);
    this.childNodes.splice(this.childNodes.indexOf(ref), 0, c); c.parentNode = this; return c;
  }
  removeChild(c) { this.childNodes.splice(this.childNodes.indexOf(c), 1); c.parentNode = null; return c; }
  contains(n) { for (let d = n; d; d = d.parentNode) if (d === this) return true; return false; }
  get textContent() { return this.nodeType === 3 ? this.nodeValue : this.childNodes.map((c) => c.textContent).join(''); }
  set textContent(v) {
    if (this.nodeType === 3) { this.nodeValue = v; return; }
    for (const c of [...this.childNodes]) this.removeChild(c);
    if (v !== '' && v != null) this.appendChild(this.ownerDocument.createTextNode(String(v)));
  }
  addEventListener(tur, f) { this.dinleyiciler.push([tur, f]); }
  removeEventListener(tur, f) { this.dinleyiciler = this.dinleyiciler.filter(([t, g]) => t !== tur || g !== f); }
  dispatchEvent() { return true; }
}
class Oge extends Dugum {
  constructor(ad, doc, namespaceURI = 'http://www.w3.org/1999/xhtml') {
    super(1, ad.toUpperCase(), doc);
    this.tagName = this.nodeName; this.namespaceURI = namespaceURI; this.nitelik = new Map();
    const stil = {};
    this.style = Object.assign(stil, { setProperty: (a, d) => { stil[a] = d; }, removeProperty: (a) => { delete stil[a]; } });
  }
  setAttribute(a, d) { this.nitelik.set(a, String(d)); }
  getAttribute(a) { return this.nitelik.has(a) ? this.nitelik.get(a) : null; }
  removeAttribute(a) { this.nitelik.delete(a); }
  hasAttribute(a) { return this.nitelik.has(a); }
  set innerHTML(_v) {}
  focus() { this.ownerDocument.activeElement = this; }
  blur() { if (this.ownerDocument.activeElement === this) this.ownerDocument.activeElement = this.ownerDocument.body; }
  getBoundingClientRect() { return { top: 0, left: 0, right: 0, bottom: 0, width: 0, height: 0 }; }
  getRootNode() { return this.ownerDocument; }
}
class Belge extends Dugum {
  constructor() {
    super(9, '#document', null);
    this.documentElement = this.appendChild(new Oge('html', this));
    this.head = this.documentElement.appendChild(new Oge('head', this));
    this.body = this.documentElement.appendChild(new Oge('body', this));
    this.activeElement = this.body;
  }
  createElement(ad) { return new Oge(ad, this); }
  createElementNS(ns, ad) { return new Oge(ad, this, ns); }
  createTextNode(metin) { const t = new Dugum(3, '#text', this); t.nodeValue = String(metin); return t; }
  createComment(metin) { const t = new Dugum(8, '#comment', this); t.nodeValue = String(metin); return t; }
  getElementById(kimlik) { return bul(this, (n) => n.getAttribute?.('id') === kimlik); }
}
function bul(kok, kosul) {
  for (const c of kok.childNodes) { if (c.nodeType === 1 && kosul(c)) return c; const d = bul(c, kosul); if (d) return d; }
  return null;
}
function hepsi(kok, kosul, sonuc = []) {
  for (const c of kok.childNodes) { if (c.nodeType === 1 && kosul(c)) sonuc.push(c); hepsi(c, kosul, sonuc); }
  return sonuc;
}

let genislik = 1280;
const belge = new Belge();
class HTMLElement {}
class HTMLIFrameElement {}
const pencere = {
  document: belge, navigator: { userAgent: 'node' },
  get innerWidth() { return genislik; }, innerHeight: 900,
  matchMedia: () => ({ matches: false, addEventListener() {}, removeEventListener() {}, addListener() {}, removeListener() {} }),
  getComputedStyle: () => ({ animationName: 'none', display: 'block', getPropertyValue: () => '' }),
  localStorage: { getItem: () => null, setItem() {}, removeItem() {} },
  addEventListener() {}, removeEventListener() {},
  setTimeout, clearTimeout, requestAnimationFrame: (f) => setTimeout(f, 0), cancelAnimationFrame: clearTimeout,
  HTMLElement, HTMLIFrameElement, Node: Dugum,
};
belge.defaultView = pencere;
Object.assign(globalThis, {
  window: pencere, document: belge, HTMLElement, HTMLIFrameElement, getComputedStyle: pencere.getComputedStyle,
  requestAnimationFrame: pencere.requestAnimationFrame, cancelAnimationFrame: pencere.cancelAnimationFrame,
  IS_REACT_ACT_ENVIRONMENT: true,
});
// ---------- end of the document ----------

let vite, React, createRoot, KitapOyun;
before(async () => {
  const { createServer } = await import('vite');
  vite = await createServer({ configFile: path.join(process.cwd(), 'vite.config.ts'),
    server: { middlewareMode: true }, appType: 'custom', logLevel: 'silent' });
  ({ KitapOyun } = await vite.ssrLoadModule('/src/pages/game/kitap-oyun.tsx'));
  React = await import('react');
  ({ createRoot } = await import('react-dom/client'));
});
after(async () => { await vite?.close(); });

const durum = {
  campaign_time: { year: 1492, month: 'Mirtul', day: 12, hour: 18, minute: 40, second: 0, day_index: 12, calendar: 'Harptos',
    local_convention: 'Faerûn', time_of_day: 'evening', display: '12 Mirtul 1492 DR', detail: 'Akşam' },
  world: { environment: 'tavern', time_of_day: 'evening', weather: 'clear' },
  location: 'courtyard',
  locations: { courtyard: { id: 'courtyard', name: 'Kuzgun Hanı avlusu', type: 'tavern', description: '', parent_location_id: null, exit_location_id: null } },
  character: { name: 'Riven', race: 'human', class: 'rogue', level: 1, max_hp: 12, current_hp: 12 },
  spellcasting: null,
  turn_index: 18,
};

// A child with local state, like LevelUpControls' picks or the composer's draft: it counts its mounts.
function prob() {
  const kurulum = { islem: 0, yazma: 0 };
  const ayarla = {};
  function Prob({ ad }) {
    const [deger, setDeger] = React.useState('bos');
    React.useEffect(() => { kurulum[ad] += 1; ayarla[ad] = setDeger; }, [ad]);
    return React.createElement('span', { 'data-prob': ad }, deger);
  }
  return { kurulum, ayarla, Prob };
}

async function kur(gen) {
  genislik = gen;
  const { kurulum, ayarla, Prob } = prob();
  const kap = belge.body.appendChild(belge.createElement('div'));
  const kok = createRoot(kap);
  await React.act(async () => {
    kok.render(React.createElement(KitapOyun, {
      state: durum,
      hikaye: (sayfala) => sayfala({
        islem: React.createElement(Prob, { ad: 'islem' }),
        akis: (bolum, sonra) => React.createElement('div', { 'data-akis': bolum }, React.createElement('p', null, 'akis'), sonra),
        yazma: React.createElement(Prob, { ad: 'yazma' }),
      }),
      karakter: 'karakter-paneli', canta: 'canta-paneli', dunya: () => 'dunya-paneli', gunluk: 'gunluk-paneli',
      kaydet() {}, kaydediliyor: false, kayit: { kimlik: 0 }, kayitKapat() {}, anaEkran() {},
    }));
  });
  const ayracSec = async (etiket) => {
    const tetik = hepsi(kap, (n) => n.getAttribute('role') === 'tab').find((n) => n.textContent === etiket);
    assert.ok(tetik, `${etiket} bookmark is rendered`);
    const ozellik = tetik[Object.keys(tetik).find((k) => k.startsWith('__reactProps$'))];
    await React.act(async () => { ozellik.onMouseDown({ button: 0, ctrlKey: false, defaultPrevented: false, preventDefault() {} }); });
    assert.equal(tetik.getAttribute('aria-selected'), 'true', `${etiket} is open`);
  };
  const sayfa = (ad) => bul(kap, (n) => n.getAttribute('data-testid') === ad);
  const probDugumu = (ad) => bul(kap, (n) => n.getAttribute('data-prob') === ad);
  // The story flow a node sits in (the page's transcript), or null when it is outside every flow.
  const akisi = (d) => { for (let n = d; n; n = n.parentNode) if (n.getAttribute?.('data-akis')) return n; return null; };
  const kaldir = async () => { await React.act(async () => kok.unmount()); belge.body.removeChild(kap); };
  return { kurulum, ayarla, ayracSec, sayfa, probDugumu, akisi, kaldir };
}

for (const [ad, gen] of [['desktop, two pages', 1280], ['phone, one page', 390]]) {
  test(`${ad}: Hikâye, Karakter, Hikâye keeps the action area and the writing field mounted with their state`, async () => {
    const k = await kur(gen);
    try {
      await React.act(async () => { k.ayarla.islem('secim-yarim'); k.ayarla.yazma('taslak'); });
      // Where each part sits: the action area inside the page's story flow, the writing field outside it (page foot).
      const yerinde = (sayfaAdi, bolum) => {
        const sayfa = k.sayfa(sayfaAdi);
        const islemAkisi = k.akisi(k.probDugumu('islem'));
        assert.ok(sayfa.contains(k.probDugumu('islem')), `action area on ${sayfaAdi}`);
        assert.equal(islemAkisi?.getAttribute('data-akis'), bolum, `action area inside the ${bolum} story flow`);
        assert.ok(sayfa.contains(islemAkisi), 'that flow is on the same page');
        assert.ok(sayfa.contains(k.probDugumu('yazma')), `writing field on ${sayfaAdi}`);
        assert.equal(k.akisi(k.probDugumu('yazma')), null, 'the writing field is outside the scrolling flow');
      };
      if (gen >= 768) yerinde('kitap-sag-sayfa', 'sag'); else yerinde('kitap-sol-sayfa', 'hepsi');
      // The story's parts stay on screen with the left page (one flow) while the bookmark shows its panel.
      await k.ayracSec('Karakter');
      yerinde('kitap-sol-sayfa', 'hepsi');
      await k.ayracSec('Hikâye');
      if (gen < 768) yerinde('kitap-sol-sayfa', 'hepsi'); else yerinde('kitap-sag-sayfa', 'sag');
      assert.deepEqual(k.kurulum, { islem: 1, yazma: 1 }, 'each slot mounted once');
      assert.equal(k.probDugumu('islem').textContent, 'secim-yarim');
      assert.equal(k.probDugumu('yazma').textContent, 'taslak');
    } finally { await k.kaldir(); }
  });
}
