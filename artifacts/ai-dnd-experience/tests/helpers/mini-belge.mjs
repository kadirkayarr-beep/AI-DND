// A minimal in-memory document, enough for react-dom/client and the Radix tabs: no browser, no extra package.
// Shared by the real-mount tests (kitap-oyun-tasima, kitap-akis-kalici, use-dikte). `kurBelge` installs it as the
// global window/document; `olcu` lets a test give elements a layout (scroll box sizes) and a computed style.
// The CI gate runs every script with NODE_ENV=production, and React's production build has no `act`. Every test that
// mounts for real imports this file before it loads React, so the development build is chosen here.
process.env.NODE_ENV = 'test';

class Dugum {
  constructor(nodeType, nodeName, ownerDocument) {
    this.nodeType = nodeType; this.nodeName = nodeName; this.ownerDocument = ownerDocument;
    this.childNodes = []; this.parentNode = null; this.dinleyiciler = [];
  }
  get firstChild() { return this.childNodes[0] ?? null; }
  get lastChild() { return this.childNodes.at(-1) ?? null; }
  get children() { return this.childNodes.filter((c) => c.nodeType === 1); }
  get firstElementChild() { return this.children[0] ?? null; }
  get lastElementChild() { return this.children.at(-1) ?? null; }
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
  // Only the `[data-testid="..."]` form the production code uses.
  querySelector(secici) {
    const kimlik = /\[data-testid="([^"]+)"\]/.exec(secici)?.[1];
    return kimlik ? bul(this, (n) => n.getAttribute('data-testid') === kimlik) : null;
  }
}
class Oge extends Dugum {
  constructor(ad, doc, namespaceURI = 'http://www.w3.org/1999/xhtml') {
    super(1, ad.toUpperCase(), doc);
    this.tagName = this.nodeName; this.namespaceURI = namespaceURI; this.nitelik = new Map(); this.ust = 0;
    const stil = {};
    this.style = Object.assign(stil, { setProperty: (a, d) => { stil[a] = d; }, removeProperty: (a) => { delete stil[a]; } });
  }
  setAttribute(a, d) { this.nitelik.set(a, String(d)); }
  getAttribute(a) { return this.nitelik.has(a) ? this.nitelik.get(a) : null; }
  removeAttribute(a) { this.nitelik.delete(a); }
  hasAttribute(a) { return this.nitelik.has(a); }
  get className() { return this.getAttribute('class') ?? ''; }
  set className(v) { this.setAttribute('class', v); }
  set innerHTML(_v) {}
  focus() { this.ownerDocument.activeElement = this; }
  blur() { if (this.ownerDocument.activeElement === this) this.ownerDocument.activeElement = this.ownerDocument.body; }
  click() { const p = this[Object.keys(this).find((k) => k.startsWith('__reactProps$'))]; p?.onClick?.({ detail: 1, preventDefault() {}, currentTarget: this }); }
  getBoundingClientRect() { return { top: 0, left: 0, right: 0, bottom: 0, width: 0, height: 0 }; }
  getRootNode() { return this.ownerDocument; }
  scrollIntoView() {}
  get clientHeight() { return this.ownerDocument.olcu.yukseklik(this); }
  get clientWidth() { return this.ownerDocument.olcu.yukseklik(this) ? 375 : 0; }
  get scrollHeight() { return Math.max(this.ownerDocument.olcu.icerik(this), this.clientHeight); }
  get scrollTop() { return this.ust; }
  set scrollTop(v) { this.ust = Math.max(0, Math.min(v, this.scrollHeight - this.clientHeight)); }
}
class Belge extends Dugum {
  constructor() {
    super(9, '#document', null);
    this.olcu = { yukseklik: () => 0, icerik: () => 0 };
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
export function bul(kok, kosul) {
  for (const c of kok.childNodes) { if (c.nodeType === 1 && kosul(c)) return c; const d = bul(c, kosul); if (d) return d; }
  return null;
}
export function hepsi(kok, kosul, sonuc = []) {
  for (const c of kok.childNodes) { if (c.nodeType === 1 && kosul(c)) sonuc.push(c); hepsi(c, kosul, sonuc); }
  return sonuc;
}

/** Installs the document as the global window/document. `genislik()` is read on every innerWidth. */
export function kurBelge({ genislik = () => 1280, stil = () => ({}), ek = {} } = {}) {
  const belge = new Belge();
  class HTMLElement {}
  class HTMLIFrameElement {}
  const getComputedStyle = (oge) => ({ animationName: 'none', display: 'block', getPropertyValue: () => '', ...stil(oge) });
  const pencere = {
    document: belge, navigator: { userAgent: 'node' },
    get innerWidth() { return genislik(); }, innerHeight: 900,
    matchMedia: () => ({ matches: false, addEventListener() {}, removeEventListener() {}, addListener() {}, removeListener() {} }),
    getComputedStyle,
    localStorage: { getItem: () => null, setItem() {}, removeItem() {} },
    addEventListener() {}, removeEventListener() {},
    setTimeout, clearTimeout, requestAnimationFrame: (f) => setTimeout(f, 0), cancelAnimationFrame: clearTimeout,
    HTMLElement, HTMLIFrameElement, Node: Dugum,
    ...ek,
  };
  belge.defaultView = pencere;
  Object.assign(globalThis, {
    window: pencere, document: belge, HTMLElement, HTMLIFrameElement, getComputedStyle,
    requestAnimationFrame: pencere.requestAnimationFrame, cancelAnimationFrame: pencere.cancelAnimationFrame,
    IS_REACT_ACT_ENVIRONMENT: true,
  });
  return { belge, pencere };
}
