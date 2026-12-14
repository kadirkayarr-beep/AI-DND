// A2.6, A2.8: the play screen in the book shell (bookmarks, page heads, desk row), rendered server side with the play
// fixture's state (tests/play-screen-fixture/main.tsx), and the html attributes the book keeps while it is open.
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import path from 'node:path';
import vm from 'node:vm';
import { after, before, test } from 'node:test';
import ts from 'typescript';
import { kitapAyarSeam } from './helpers/kitap-ayar-seam.mjs';

process.env.PORT ||= '4194';
process.env.BASE_PATH ||= '/';
delete process.env.REPL_ID;

let vite, React, render, KitapOyun, sunum;
before(async () => {
  const { createServer } = await import('vite');
  vite = await createServer({ configFile: path.join(process.cwd(), 'vite.config.ts'),
    server: { middlewareMode: true }, appType: 'custom', logLevel: 'silent', plugins: [kitapAyarSeam] });
  ({ KitapOyun } = await vite.ssrLoadModule('/src/pages/game/kitap-oyun.tsx'));
  sunum = await vite.ssrLoadModule('/src/lib/campaign-presentation.ts');
  React = await import('react');
  render = (await import('react-dom/server')).renderToStaticMarkup;
});
after(async () => { await vite?.close(); });

// The play fixture's state, only the fields the book reads.
const durum = (vakit = 'evening') => ({
  campaign_time: { year: 1492, month: 'Mirtul', day: 12, hour: 18, minute: 40, second: 0, day_index: 12, calendar: 'Harptos',
    local_convention: 'Faerûn', time_of_day: vakit, display: '12 Mirtul 1492 DR', detail: 'Akşam' },
  world: { environment: 'tavern', time_of_day: vakit, weather: 'clear' },
  location: 'courtyard',
  locations: { courtyard: { id: 'courtyard', name: 'Kuzgun Hanı avlusu', type: 'tavern', description: 'Islak taş avlu.', parent_location_id: null, exit_location_id: null } },
  character: { name: 'Riven', race: 'human', class: 'rogue', level: 1, max_hp: 12, current_hp: 12 },
  spellcasting: { cantrips: ['Fire Bolt'], prepared: ['Magic Missile'], slots: { 1: 2 }, slot_turn: null },
  turn_index: 18,
});

const ciz = (state = durum()) => render(React.createElement(KitapOyun, {
  state,
  hikaye: (sayfala) => sayfala({
    islem: React.createElement('p', null, 'islem-parcasi'),
    // Task 3: the transcript comes per page; `sonra` (the action area's slot) follows its last entry.
    akis: (bolum, sonra) => React.createElement(React.Fragment, null, React.createElement('p', null, `akis-${bolum}`), sonra),
    yazma: React.createElement('p', null, 'yazma-parcasi'),
  }),
  karakter: () => 'karakter-paneli', canta: 'canta-paneli', dunya: () => 'dunya-paneli', gunluk: () => 'gunluk-paneli',
  sonHamle: React.createElement('p', null, 'son-hamle'),
  kaydet() {}, kaydediliyor: false, kayit: { kimlik: 0 }, kayitKapat() {}, anaEkran() {},
}));

// Page slot by test id: from its opening tag to the next page slot (or the end).
const sayfa = (html, kimlik) => {
  const bas = html.indexOf(`data-testid="${kimlik}"`);
  assert.ok(bas >= 0, `${kimlik} is rendered`);
  const sonraki = ['kitap-sol-sayfa', 'kitap-sag-sayfa'].map((k) => html.indexOf(`data-testid="${k}"`, bas + 1)).filter((i) => i > bas);
  return html.slice(bas, sonraki.length ? Math.min(...sonraki) : undefined);
};

function penceredeKaranlik(f) {
  const onceki = globalThis.window;
  globalThis.window = { localStorage: { getItem: (k) => (k === 'unwritten-kitap-ayar-v1' ? JSON.stringify({ gorunum: 'karanlik' }) : null), setItem() {} } };
  try { return f(); } finally { if (onceki === undefined) delete globalThis.window; else globalThis.window = onceki; }
}

test('five bookmarks are Radix tabs with the exact labels, Hikâye open by default', () => {
  const html = ciz();
  const ayraclar = [...html.matchAll(/<button[^>]*role="tab"[^>]*>([^<]*)<\/button>/g)].map((m) => m[1]);
  assert.deepEqual(ayraclar, ['Hikâye', 'Karakter', 'Çanta', 'Dünya', 'Günlük']);
  assert.match(html, /<button[^>]*role="tab"[^>]*aria-selected="true"[^>]*>Hikâye</);
  assert.match(html, /role="tablist"[^>]*aria-label="Defter ayraçları"/);
  assert.match(html, /data-testid="kitap-ayrac-hikaye"/);
});

test('left page head: the place name with the campaign date beside it', () => {
  const state = durum();
  const sol = sayfa(ciz(state), 'kitap-sol-sayfa');
  assert.match(sol, /data-testid="header-location"[^>]*>Kuzgun Hanı avlusu</);
  assert.match(sol, /data-testid="text-neutral-atmosphere"/, 'the date keeps its test id');
  const tarih = sunum.campaignDateLabel(state.campaign_time);
  assert.ok(tarih, 'the fixture date has a label');
  assert.ok(sol.includes(tarih), 'the date label sits in the left page head');
  assert.match(sol, /akis-sol/, 'two pages: the left page shows the lines before the right page');
});

test('right page head on Hikâye: "<name>, <level>. seviye" with the status strip; the story flow, the action area in it, then the writing field and the undo row', () => {
  const sag = sayfa(ciz(), 'kitap-sag-sayfa');
  assert.match(sag, />Riven, 1\. seviye</);
  assert.match(sag, /data-testid="header-character-hp"/);
  assert.match(sag, /aria-label="Durum: can 12 \/ 12"/);
  assert.match(sag, /class="kitap-oyun-akis"><p>akis-sag<\/p><div class="kitap-hikaye-yuva" data-yuva="islem"><div class="kitap-islem-alani" data-testid="kitap-islem-alani"><p>islem-parcasi<\/p><\/div><\/div><\/div>/,
    'the action area follows the last entry inside the right page flow');
  assert.match(sag, /<\/div><div class="kitap-hikaye-yuva" data-yuva="yazma"><div class="kitap-yazma-alani" data-testid="kitap-yazma-alani"><p>yazma-parcasi<\/p><p>son-hamle<\/p><\/div><\/div>/,
    'the writing field at the page foot, the undo row under it');
});

test('the status strip shows the slot candles once the engine sends their maximums (Task 5), and none without them', () => {
  const state = durum();
  state.spellcasting.slot_maximums = { 1: 3 };
  const sag = sayfa(ciz(state), 'kitap-sag-sayfa');
  assert.match(sag, /aria-label="Durum: can 12 \/ 12; 1\. seviye: kalan yuva 2 \/ 3"/);
  assert.equal((sag.match(/data-mum="yanan"/g) ?? []).length, 2);
  assert.equal((sag.match(/data-mum="sonuk"/g) ?? []).length, 1);
  assert.doesNotMatch(ciz(), /data-mum/);
});

test('the turn count is the page number, once', () => {
  const html = ciz();
  const numaralar = [...html.matchAll(/class="kitap-sayfa-no"[^>]*>([^<]*)</g)].map((m) => m[1]);
  assert.deepEqual(numaralar, ['18']);
  assert.match(sayfa(html, 'kitap-sag-sayfa'), /class="kitap-sayfa-no"/);
});

test('the page number stands in the page\'s bottom margin, below all content: outside the clipped slot, and the margin is taller than the number', () => {
  // The slot (.kitap-oyun-sayfa) ends where the page margin begins; the number is its next sibling on the page.
  const html = ciz();
  const acilan = (html.slice(html.indexOf('data-testid="kitap-sag-sayfa"'), html.indexOf('class="kitap-sayfa-no"')).match(/<div\b/g) ?? []).length;
  const kapanan = (html.slice(html.indexOf('data-testid="kitap-sag-sayfa"'), html.indexOf('class="kitap-sayfa-no"')).match(/<\/div>/g) ?? []).length;
  assert.equal(kapanan, acilan + 1, 'the slot is closed before the number');
  const oku = (ad) => readFileSync(new URL(`../src/${ad}`, import.meta.url), 'utf8').replace(/\/\*[\s\S]*?\*\//g, '');
  const no = /\.kitap-sayfa-no \{([^}]*)\}/.exec(oku('components/kitap/kitap.css'))[1];
  const alt = Number(/bottom:\s*(\d+)px/.exec(no)[1]);
  assert.match(no, /line-height:\s*1;/);
  const simge = oku('index.css');
  const boylar = [...simge.matchAll(/--sayfa-no-boy:\s*(\d+)px/g)].map((m) => Number(m[1]));
  const paylar = [...simge.matchAll(/--sayfa-ic(?:-sag|-tek)?:\s*\d+px \d+px (\d+)px/g)].map((m) => Number(m[1]));
  assert.ok(paylar.length >= 5 && boylar.length === 2, `${paylar} / ${boylar}`);
  assert.ok(Math.min(...paylar) >= alt + Math.max(...boylar), `bottom margins ${paylar} hold ${alt}px + ${boylar}px`);
});

// ---- C: the housed cards and buttons wear the page's look ----
const yorumsuz = (ad) => readFileSync(new URL(`../src/${ad}`, import.meta.url), 'utf8').replace(/\/\*[\s\S]*?\*\//g, '');
const kitapKurali = (kalip) => { const m = new RegExp(`(^|\\n)\\s*(\\.kitap-oyun ${kalip}[^{]*)\\{([^}]*)\\}`).exec(yorumsuz('pages/game/kitap-oyun.css')); assert.ok(m, `.kitap-oyun ${kalip} rule`); return { secici: m[2], govde: m[3] }; };

test('no capital label inside the book: every rule that capitalises a label of the play screen is undone there', () => {
  // The opening and creation screens are not in the book; every other capitalising rule must be named in the book's rule.
  const disarida = /^\.(brand-subtitle|tavern-note|text-button)\b/;
  const buyukler = ['index.css', 'components/combat-panel.css'].flatMap((ad) => [...yorumsuz(ad).matchAll(/([^{}]+)\{[^{}]*text-transform:\s*uppercase/g)].map((m) => m[1].trim()))
    .filter((secici) => !disarida.test(secici));
  assert.ok(buyukler.includes('.dnd-button') && buyukler.includes('.combat-overline'), buyukler.join(' | '));
  const { secici, govde } = kitapKurali(':is\\(\\.dnd-kicker');
  assert.match(govde, /text-transform:\s*none/);
  assert.match(govde, /letter-spacing:\s*normal/);
  for (const b of buyukler) assert.ok(secici.includes(b), `${b} is undone in the book`);
});

test('the capitals-only face (Cinzel) stays out of the book', () => {
  const disarida = /^\.(brand-name|opening-meta|tavern-title|story-divider|reveal-|stat-value|dnd-display)/;
  const kullanan = ['index.css', 'components/combat-panel.css', 'components/unwritten-play.css'].flatMap((ad) => [...yorumsuz(ad).matchAll(/([^{}]+)\{[^{}]*Cinzel[^{}]*\}/g)].map((m) => m[1].trim()))
    .filter((secici) => !disarida.test(secici));
  assert.ok(kullanan.includes('.combat-panel h2') && kullanan.includes('.character-badge'), kullanan.join(' | '));
  const { secici, govde } = kitapKurali(':is\\(\\.combat-panel \\*');
  assert.match(govde, /font-family:\s*inherit/);
  for (const k of kullanan) assert.ok(k.startsWith('.combat-') || secici.includes(k), `${k} wears the book's face`);
});

test('a closed choice of the line group is dashed under the word, not boxed', () => {
  assert.match(yorumsuz('components/kitap/kitap.css'), /\.kitap-secici-cizgi \.kitap-secenek:disabled \{ border-style: none none dashed; \}/);
});

test('no label is typed in capitals in the panels of the book', () => {
  for (const ad of ['combat-panel', 'combat-status-strip', 'ambient-event-actions', 'species-trait-controls']) {
    const kaynak = yorumsuz(`components/${ad}.tsx`);
    const yazilar = [...kaynak.matchAll(/>([^<>{}]+)<|'([^'\n]+)'|"([^"\n]+)"/g)].map((m) => (m[1] ?? m[2] ?? m[3]).trim());
    // Codes of the engine (BLUE, NO_EFFECT, HIT…) are plain ASCII; a Turkish label, or a word between two tags, is text.
    assert.deepEqual(yazilar.filter((y) => /^[A-ZÇĞİÖŞÜ0-9 ·']{4,}$/.test(y) && /[ÇĞİÖŞÜ ]/.test(y)), [], ad);
  }
  assert.doesNotMatch(yorumsuz('components/combat-panel.tsx'), />HASAR<|>ZIRH<|'YOLCU'|'CAN'|'ISKA'|"BONUS"|"TOPLAM"/);
});

test('cards lie on the page: no surface, box or shadow, a thin rule above; buttons are the kit\'s quiet or filled button; the old names read the page\'s ink', () => {
  const kart = kitapKurali(':is\\(\\.dnd-card');
  for (const ad of ['.dnd-card', '.level-up-card', '.death-card', '.notice', '.ambient-event-panel', '.combat-transition-banner', '.command-combat-turn-note', '.active-interlocutor', '.combat-status-strip', '.combat-panel', '.state-panel']) {
    assert.ok(kart.secici.includes(ad), `${ad} is a card`);
  }
  assert.match(kart.govde, /border:\s*0;\s*border-top:\s*1px solid var\(--cizgi\)/);
  assert.match(kart.govde, /background:\s*none/);
  assert.match(kart.govde, /box-shadow:\s*none/);
  const dugme = kitapKurali(':is\\(\\.dnd-button, \\.action-suggestion');
  // The last turn's Undo alone keeps its compact desktop size (kitap-hikaye.test.mjs pins it).
  assert.match(kitapKurali(':is\\(\\.dnd-button:not\\(\\.last-turn-undo\\), \\.action-suggestion').govde, /min-height:\s*var\(--dokunma\)/);
  assert.match(dugme.govde, /border:\s*1px solid var\(--cizgi\)/);
  const ad = /\.kitap-oyun \{([^}]*--unw-text:[^}]*)\}/.exec(yorumsuz('pages/game/kitap-oyun.css'))?.[1] ?? '';
  for (const [eski, yeni] of [['text', 'murekkep'], ['text-soft', 'soluk'], ['accent-light', 'murekkep'], ['border', 'cizgi'], ['surface', 'sayfa'], ['surface-sunken', 'sayfa'], ['danger-text', 'murekkep']]) {
    assert.match(ad, new RegExp(`--unw-${eski}:\\s*var\\(--${yeni}\\);`));
  }
});

test('the old chrome is gone: no notebook number, no "GERÇEK KAMPANYA", no "YANINDA"', () => {
  const html = ciz();
  assert.doesNotMatch(html, /Defter numarası|GERÇEK KAMPANYA|YANINDA/);
});

test('desk row: Ayarlar, Kaydet and Ana ekrana dön buttons, before the bookmarks', () => {
  const html = ciz();
  const sekmeler = html.indexOf('role="tablist"');
  const masa = html.slice(0, sekmeler);
  assert.match(masa, /<button[^>]*>[\s\S]*?Ayarlar<\/span><\/button>/);
  assert.match(masa, /<button[^>]*data-testid="button-save-campaign"[^>]*>[\s\S]*?Kaydet<\/span><\/button>/);
  assert.match(masa, /<button[^>]*data-testid="button-new-session"[^>]*>[\s\S]*?Ana ekrana dön<\/span><\/button>/);
  assert.match(masa, /aria-label="Gündüze çevir"/, 'evening is the night page, so the theme button offers day');
  assert.equal((html.match(/class="kitap-kayit"/g) ?? []).length, 1, 'one save notice');
  assert.match(masa, /class="kitap-kayit"/, 'on the desktop the save notice sits in the desk row');
});

test('theme follows the story hour by default and the reader\'s fixed choice when set', () => {
  assert.match(ciz(durum('day')), /data-kitap-tema="gunduz"/);
  assert.doesNotMatch(ciz(durum('day')), /data-kitap-tema="(gece|karanlik)"/);
  assert.match(ciz(durum('night')), /data-kitap-tema="gece"/);
  assert.doesNotMatch(ciz(durum('night')), /data-kitap-tema="(gunduz|karanlik)"/);
  const karanlik = penceredeKaranlik(() => ciz(durum('day')));
  assert.match(karanlik, /data-kitap-tema="karanlik"/);
  assert.doesNotMatch(karanlik, /data-kitap-tema="(gunduz|gece)"/);
  assert.match(karanlik, /aria-label="Hikâyenin saatine dön"/, 'a fixed look offers the way back to the story hour');
});

const kaynak = (ad) => readFileSync(new URL(`../src/pages/game/${ad}`, import.meta.url), 'utf8');

// The server render is the desktop layout; the phone branch is read from the source. The phone's Kaydet sits in the
// settings sheet, so its result shows there too: one notice, in the sheet on the phone and on the desk otherwise.
test('phone: the save result shows in the settings sheet beside Kaydet, not on the desk behind the sheet', () => {
  const metin = kaynak('kitap-oyun.tsx');
  assert.match(metin, /\{darEkran \? <div className="kitap-oyun-sayfa-dugmeleri">\{kayitDugmeleri\('ikinci'\)\}\{kayitBildirimi\}<\/div> : null\}/);
  assert.match(metin, /\{darEkran \? null : kayitBildirimi\}/);
  assert.equal((metin.match(/<KayitBildirimi /g) ?? []).length, 1);
});

test('source contract: no hand-written colour, no raw select or checkbox in the book play screen', () => {
  for (const ad of ['kitap-oyun.tsx', 'kitap-oyun.css']) {
    const metin = kaynak(ad);
    assert.doesNotMatch(metin, /#[0-9a-fA-F]{3,8}\b|rgba?\(/, `${ad} has no colour code`);
    assert.doesNotMatch(metin, /<select|type="checkbox"|type="radio"/, `${ad} has no raw control`);
  }
});

// Reviewer point (Task 1): useKitapKok writes the book attributes on <html> while the book is open, keeps data-unw-theme
// on the book's side after the appearance provider rewrites it, and gives the old theme back when the book closes.
test('useKitapKok: attributes on <html> while mounted, data-unw-theme follows unwTemasi, the old theme returns on unmount', async () => {
  const m = await vite.ssrLoadModule('/src/lib/kitap-ayar.ts');
  const kodu = readFileSync(new URL('../src/lib/kitap-ayar.ts', import.meta.url), 'utf8');
  const ast = ts.createSourceFile('kitap-ayar.ts', kodu, ts.ScriptTarget.Latest, true);
  const kanca = ast.statements.find((n) => ts.isFunctionDeclaration(n) && n.name?.text === 'useKitapKok');
  const etkiler = [];
  (function gez(n) {
    if (ts.isCallExpression(n) && n.expression.getText(ast) === 'useEffect') etkiler.push({ kod: n.arguments[0].getText(ast), herCizimde: n.arguments.length < 2 });
    ts.forEachChild(n, gez);
  })(kanca);
  assert.ok(etkiler.length > 0, 'the hook uses effects');
  const nitelik = new Map([['data-unw-theme', 'night'], ['lang', 'tr']]);
  const kok = { setAttribute: (a, d) => nitelik.set(a, String(d)), getAttribute: (a) => nitelik.get(a) ?? null, removeAttribute: (a) => nitelik.delete(a) };
  const ayar = { gorunum: 'saat', duzen: 'iki-sayfa', el: 'c', boy: 'buyuk', lambaKaranlikta: false, efektKapali: true };
  const baglam = vm.createContext({ document: { documentElement: kok }, kokNitelikleri: m.kokNitelikleri, unwTemasi: m.unwTemasi, tema: 'gece', ayar });
  const calistir = (liste) => liste.map((e) => vm.runInContext(`(${ts.transpileModule(e.kod, {}).outputText.replace(/;\s*$/, '')})()`, baglam));
  const temizlikler = calistir(etkiler); // mount: every effect runs once, in order
  assert.equal(nitelik.get('data-kitap-tema'), 'gece');
  assert.equal(nitelik.get('data-kitap-el'), 'c');
  assert.equal(nitelik.get('data-kitap-boy'), 'buyuk');
  assert.equal(nitelik.get('data-kitap-efekt'), 'kapali');
  assert.equal(nitelik.get('data-unw-theme'), m.unwTemasi('gece'));
  // The appearance provider rewrites the old theme when a reading setting changes; the book's next render wins again.
  nitelik.set('data-unw-theme', 'night');
  calistir(etkiler.filter((e) => e.herCizimde)); // a re-render runs only the effects without a dependency list
  assert.equal(nitelik.get('data-unw-theme'), m.unwTemasi('gece'));
  for (const t of temizlikler) if (typeof t === 'function') t();
  for (const a of ['data-kitap-tema', 'data-kitap-el', 'data-kitap-boy', 'data-kitap-efekt']) assert.equal(nitelik.has(a), false, `${a} is removed`);
  assert.equal(nitelik.get('data-unw-theme'), 'night', 'the old theme is back');
  assert.equal(nitelik.get('lang'), 'tr', 'other attributes are untouched');
});

// ---- Task 4b ----
const kuralGovdesi = (dosya, secici) => { const s = yorumsuz(dosya); const i = s.indexOf(`${secici} {`); assert.ok(i >= 0, `${dosya}: ${secici}`); return s.slice(s.indexOf('{', i) + 1, s.indexOf('}', i)); };

test('high contrast: the quiet ink and the pale rule become ink wherever the book sets its theme, so every card rule, button border and label follows', () => {
  const css = yorumsuz('pages/game/kitap-oyun.css');
  const kural = /(:root\[data-unw-contrast="high"\][^{}]*\[data-kitap-tema\][^{}]*)\{([^}]*)\}/.exec(css);
  assert.ok(kural, 'a high-contrast rule on [data-kitap-tema]');
  const seciciler = kural[1].split(',').map((s) => s.trim());
  // The theme stands on the play screen, again on the desk inside it, and on <html> for the windows drawn outside the book.
  assert.deepEqual(seciciler.sort(), [':root[data-unw-contrast="high"] [data-kitap-tema]', ':root[data-unw-contrast="high"][data-kitap-tema]']);
  assert.match(kural[2], /--soluk:\s*var\(--murekkep\);/);
  assert.match(kural[2], /--cizgi:\s*var\(--murekkep\);/);
  // The housed panels' old names keep reading the book's names, so they need no copy of the rule.
  assert.match(css, /--unw-text-soft:\s*var\(--soluk\);/);
  assert.match(css, /--unw-border:\s*var\(--cizgi\);/);
  // A life bar is drawn with the rule's colour behind the ink: with both in ink it would always look full.
  const cubuk = /:root\[data-unw-contrast="high"\] \.kitap-oyun :is\(\.combat-health-track, \.health-track\) \{([^}]*)\}/.exec(css)?.[1] ?? '';
  assert.match(cubuk, /background:\s*none/);
  // combat-panel.css mixes the species card's rules and list frames paler; in the book they are the page's rule.
  assert.match(kitapKurali(':is\\(\\.species-trait-group').govde, /border-color:\s*var\(--cizgi\)/);
  assert.match(cubuk, /outline:\s*1px solid var\(--murekkep\)/);
});

test('the inner tabs of Dünya are 44px targets', () => {
  assert.match(kuralGovdesi('index.css', '.world-tabs button'), /min-height:\s*44px/);
});

test('the level-up form: one field per row with space between, its lists as wide as the page and 44px high', () => {
  const form = kitapKurali('\\[data-testid="level-up-choices"\\]').govde;
  assert.match(form, /display:\s*flex/); assert.match(form, /flex-direction:\s*column/); assert.match(form, /gap:\s*var\(--bosluk-3\)/);
  const etiket = kitapKurali('\\[data-testid="level-up-choices"\\] label').govde;
  assert.match(etiket, /display:\s*flex/); assert.match(etiket, /flex-direction:\s*column/);
  const liste = kitapKurali('\\[data-testid="level-up-choices"\\] select').govde;
  assert.match(liste, /width:\s*100%/); assert.match(liste, /min-height:\s*var\(--dokunma\)/);
});

test('two pages, Çanta, Dünya and Günlük: place, date and life stand in one line of the left head', () => {
  const s = yorumsuz('components/kitap/kitap.css');
  const genis = [...s.matchAll(/@media \(min-width: 1180px\) \{([\s\S]*?)\n\}/g)].map((m) => m[1]).join('\n');
  assert.match(genis, /\.kitap-bolum-yan-sira \{[^}]*flex-wrap:\s*nowrap/);
  assert.match(genis, /\.kitap-bolum-2:has\(\.kitap-bolum-yan-sira\) > \.kitap-bolum-yan \{[^}]*flex:\s*0 0 auto/);
  assert.match(genis, /\.kitap-bolum-2:has\(\.kitap-bolum-yan-sira\) \.kitap-bolum-baslik \{[^}]*font-size:\s*clamp\(20px,[^;]*var\(--baslik-boy\)\)/);
  for (const parca of ['header-location', 'text-neutral-atmosphere', 'header-character-hp']) assert.match(ciz(), new RegExp(`data-testid="${parca}"`));
});

// Outside the open book the --bosluk tokens do not exist (they sit under [data-kitap-tema]); the padding needs the root's.
test('the waiting and error screen has its padding from the root spacing tokens, and its buttons are 44px targets', () => {
  const govde = kuralGovdesi('pages/game/kitap-oyun.css', '.kitap-oyun-bekle');
  assert.match(govde, /padding:\s*var\(--unw-space-\d\)/);
  assert.doesNotMatch(govde, /--bosluk/);
  assert.match(kuralGovdesi('pages/game/kitap-oyun.css', '.kitap-oyun-bekle .dnd-button'), /min-height:\s*44px/);
});
