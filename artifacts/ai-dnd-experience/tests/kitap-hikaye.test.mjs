// A2.7 (Task 3): the story in the book's voice. Where the right page starts (hikayeBol), the margin dice sentence
// (zarNotuMetni), the writing-mode mapping, and the transcript as book text: the player's hand, margin notes, struck
// undone lines, global test ids on both pages, a long narration kept inside its page.
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import path from 'node:path';
import { after, before, test } from 'node:test';

process.env.PORT ||= '4196';
process.env.BASE_PATH ||= '/';
delete process.env.REPL_ID;

let vite, React, render, hikaye, Transcript, KitapOyun;
before(async () => {
  const { createServer } = await import('vite');
  vite = await createServer({ configFile: path.join(process.cwd(), 'vite.config.ts'),
    server: { middlewareMode: true }, appType: 'custom', logLevel: 'silent' });
  hikaye = await vite.ssrLoadModule('/src/lib/kitap-hikaye.ts');
  ({ Transcript } = await vite.ssrLoadModule('/src/components/campaign-transcript.tsx'));
  ({ KitapOyun } = await vite.ssrLoadModule('/src/pages/game/kitap-oyun.tsx'));
  React = await import('react');
  render = (await import('react-dom/server')).renderToStaticMarkup;
});
after(async () => { await vite?.close(); });

const p = (text, extra = {}) => ({ kind: 'player', text, ...extra });
const n = (text, extra = {}) => ({ kind: 'narration', text, ...extra });

test('hikayeBol: the right page starts at the second-to-last player line, the only one, or nowhere', () => {
  assert.deepEqual(hikaye.hikayeBol([]), { sagIlk: 0 });
  assert.deepEqual(hikaye.hikayeBol([n('açılış')]), { sagIlk: 1 }, 'no player line: everything on the left');
  assert.deepEqual(hikaye.hikayeBol([n('açılış'), p('bir'), n('a')]), { sagIlk: 1 }, 'one player line: it opens the right page');
  assert.deepEqual(hikaye.hikayeBol([n('açılış'), p('bir'), n('a'), p('iki'), n('b')]), { sagIlk: 1 });
  const bes = [n('açılış'), p('1'), n('a'), p('2'), n('b'), p('3'), n('c'), p('4'), n('d'), p('5'), n('e')];
  assert.deepEqual(hikaye.hikayeBol(bes), { sagIlk: 7 }, 'five player lines: the fourth opens the right page');
  // A turn still waiting for its answer ends in a player line: that line and the one before it are on the right.
  assert.deepEqual(hikaye.hikayeBol([n('açılış'), p('1'), n('a'), p('2'), n('b'), p('3')]), { sagIlk: 3 });
});

const kontrol = { skill: 'Perception', ability: 'wisdom', d20: 14, proficient: true, ability_modifier: 2, proficiency_modifier: 2,
  total_modifier: 4, total: 18, difficulty: 'medium', dc: 15, outcome: 'success' };

test('zarNotuMetni: the exact Turkish sentence for success, failure and a roll without a difficulty', () => {
  assert.equal(hikaye.zarNotuMetni(kontrol), 'Algı zarı 18, zorluk 15. Başardın.');
  assert.equal(hikaye.zarNotuMetni({ ...kontrol, total: 9, outcome: 'failure' }), 'Algı zarı 9, zorluk 15. Başaramadın.');
  assert.equal(hikaye.zarNotuMetni({ ...kontrol, dc: undefined, outcome: undefined }), 'Algı zarı 18.');
});

test('KIP_ESLEME maps the turn modes to the writing field modes', () => {
  assert.deepEqual(hikaye.KIP_ESLEME, { do: 'yap', say: 'soyle', ask_dm: 'sor' });
  assert.deepEqual(hikaye.HAMLE_TURU, { yap: 'do', soyle: 'say', sor: 'ask_dm' });
});

const akisProps = { scrollRef: { current: null }, onScroll() {}, newResponseEntryIndex: null, onJumpToNewResponse() {} };
const ciz = (entries, extra = {}) => render(React.createElement(Transcript, { entries, ...akisProps, ...extra }));

test('player lines are the hand: no label row, say in quotes, ask_dm with a margin note, display text kept', () => {
  const html = ciz([n('Açılış.'), p('Kapıya bakıyorum.', { mode: 'do' }), n('Kapı kilitli.'), p('Kim var orada?', { mode: 'say' }),
    n('Ses yok.'), p('Kapı kilitli mi?', { mode: 'ask_dm' }), n('Evet.'), p('/travel continue')]);
  assert.match(html, /<p class="kitap-soz">Kapıya bakıyorum\.<\/p>/);
  assert.match(html, /<p class="kitap-soz">“Kim var orada\?”<\/p>/);
  assert.match(html, /<p class="kitap-soz">Kapı kilitli mi\?<\/p>[\s\S]*?Anlatıcıya sordun\./);
  assert.match(html, /Yolculuğa devam ediyorum\./);
  assert.doesNotMatch(html, /\/travel/);
  assert.doesNotMatch(html, /Hamlen|Söyledin|Önceki sözün|player-label/);
});

test('narration is book text: the first one has the drop cap; a dice check gets its margin note with the engine die', () => {
  const html = ciz([n('Açılış.'), p('Bakıyorum.'), n('Bir iz görüyorsun.', { skillCheckResult: kontrol })]);
  assert.equal((html.match(/kitap-ilk/g) ?? []).length, 1);
  assert.match(html, /data-testid="transcript-narration-0"[^>]*>[\s\S]*?class="[^"]*kitap-p[^"]*kitap-ilk/);
  assert.match(html, /data-testid="transcript-narration-2"[\s\S]*Algı zarı 18, zorluk 15\. Başardın\./);
  assert.match(html, /aria-label="d20 zarı: 14"/);
});

test('an undone line is struck through with "Geri alındı."; the undo row is a margin note', () => {
  const html = ciz([n('Açılış.'), p('Bira istiyorum.', { undone: true }), n('Bira geliyor.', { undone: true }),
    p('↶ Son turu geri al', { undoNote: true }), n('Son tur geri alındı.', { undoNote: true })]);
  assert.match(html, /<p class="kitap-soz kitap-soz-silik">Bira istiyorum\.<\/p>/);
  assert.match(html, /data-testid="transcript-undone-1">Geri alındı\.</);
  assert.match(html, /data-testid="transcript-undone-2">Geri alındı\.</);
  assert.match(html, /data-testid="transcript-narration-2"[^>]*>[\s\S]*?kitap-soz-silik/);
  assert.match(html, /data-testid="transcript-player-3"[\s\S]*?kitap-kenar[\s\S]*?Son turu geri aldın\./);
  assert.doesNotMatch(html, /↶/);
});

test('two pages: each half keeps the global entry index in its test ids', () => {
  const entries = [n('a'), p('1'), n('b'), p('2'), n('c'), p('3'), n('d')];
  const sol = ciz(entries, { bolum: 'sol' });
  const sag = ciz(entries, { bolum: 'sag' });
  for (const i of [0, 1, 2]) assert.match(sol, new RegExp(`data-testid="transcript-(player|narration)-${i}"`));
  assert.doesNotMatch(sol, /transcript-(player|narration)-[3-6]"/);
  for (const i of [3, 4, 5, 6]) assert.match(sag, new RegExp(`data-testid="transcript-(player|narration)-${i}"`));
  assert.doesNotMatch(sag, /transcript-(player|narration)-[0-2]"/);
  assert.doesNotMatch(sol, /data-testid="transcript-scroll"/, 'the left half is not the follow box');
  assert.match(sag, /data-testid="transcript-scroll"/);
  assert.match(ciz(entries, { bolum: 'sag', sonra: React.createElement('i', null, 'islem-yeri') }), /transcript-narration-6"[\s\S]*islem-yeri/,
    'the action area follows the last entry inside the right page flow');
});

const durum = { campaign_time: { year: 1492, month: 'Mirtul', day: 12, hour: 18, minute: 40, second: 0, day_index: 12, calendar: 'Harptos',
  local_convention: 'Faerûn', time_of_day: 'evening', display: '12 Mirtul 1492 DR', detail: 'Akşam' },
  world: { environment: 'tavern', time_of_day: 'evening', weather: 'clear' }, location: 'courtyard',
  locations: { courtyard: { id: 'courtyard', name: 'Kuzgun Hanı avlusu', type: 'tavern', description: '', parent_location_id: null, exit_location_id: null } },
  character: { name: 'Riven', race: 'human', class: 'rogue', level: 1, max_hp: 12, current_hp: 12 }, spellcasting: null, turn_index: 4 };

test('a 2 500-character narration stays inside the right page: the flow scrolls, the page slot clips', () => {
  const uzun = 'Ş'.repeat(2500);
  const entries = [n('a'), p('1'), n('b'), p('2'), n(uzun)];
  const html = render(React.createElement(KitapOyun, {
    state: durum, hikaye: (sayfala) => sayfala({
      islem: 'islem', yazma: 'yazma',
      akis: (bolum, sonra) => React.createElement(Transcript, { entries, ...akisProps, bolum, sonra }),
    }),
    karakter: () => 'k', canta: 'c', dunya: () => 'd', gunluk: () => 'g', kaydet() {}, kaydediliyor: false, kayit: { kimlik: 0 }, kayitKapat() {}, anaEkran() {},
  }));
  const sag = html.slice(html.indexOf('data-testid="kitap-sag-sayfa"'));
  const sol = html.slice(html.indexOf('data-testid="kitap-sol-sayfa"'), html.indexOf('data-testid="kitap-sag-sayfa"'));
  assert.ok(sag.includes(uzun), 'the long narration is on the right page');
  assert.ok(!sol.includes(uzun));
  const css = readFileSync(new URL('../src/pages/game/kitap-oyun.css', import.meta.url), 'utf8');
  assert.match(css, /\.kitap-oyun \.transcript-scroll \{[^}]*overflow-y: auto/);
  assert.match(css, /\.kitap-oyun-sayfa \{[^}]*overflow: hidden/);
});

// ---------- Fix round 1 ----------
// CSS contract over the book's play CSS, the kit and the global sheet: which declarations apply at a given width.
const { createRequire } = await import('node:module');
const postcss = createRequire(createRequire(import.meta.url).resolve('vite'))('postcss');
const sayfaCss = postcss.parse(['../src/index.css', '../src/components/kitap/kitap.css', '../src/pages/game/kitap-oyun.css']
  .map((d) => readFileSync(new URL(d, import.meta.url), 'utf8')).join('\n'));
function stil(secici, gen) {
  const out = {};
  sayfaCss.walkRules((kural) => {
    if (!kural.selectors.includes(secici)) return;
    for (let p = kural.parent; p; p = p.parent) {
      if (p.type !== 'atrule' || p.name !== 'media') continue;
      const min = p.params.match(/min-width:\s*(\d+)px/), max = p.params.match(/max-width:\s*(\d+)px/);
      if ((min && gen < +min[1]) || (max && gen > +max[1]) || /prefers-|hover|pointer|max-height/.test(p.params)) return;
    }
    kural.walkDecls((d) => { out[d.prop] = d.value; });
  });
  return out;
}

test('phone (390 and 375 wide): the book fills the play root exactly, with no floor that can push it past the root', () => {
  for (const gen of [390, 375]) {
    assert.equal(stil('.kitap-oyun', gen).height, 'calc(100dvh - var(--player-account-lane) - var(--keyboard-inset, 0px))', `${gen}: the root ends above the account lane`);
    // desk top padding + book + desk bottom padding = the root (without the keyboard inset: then the root scrolls the book).
    assert.equal(stil('.kitap-masa', gen).padding, 'var(--masa-ust-bosluk) 5px 5px');
    assert.equal(stil('.kitap-oyun .kitap-cilt', gen).height, 'calc(100dvh - var(--player-account-lane) - var(--masa-ust-bosluk) - 5px)', `${gen}: the book is the root minus the desk paddings`);
    assert.equal(stil('.kitap-oyun .kitap-cilt', gen)['min-height'], '0', `${gen}: no 600px floor (a 667px phone is shorter)`);
  }
  // 391-767: the root is the full screen and the kit's book is the screen minus the same desk paddings; no floor either.
  assert.equal(stil('.kitap-oyun', 600).height, 'calc(100dvh - var(--keyboard-inset, 0px))');
  assert.equal(stil('.kitap-cilt', 600).height, 'calc(100dvh - var(--masa-ust-bosluk) - 5px)');
  assert.equal(stil('.kitap-oyun .kitap-cilt', 600)['min-height'], '0');
  // The page slot fills what is left of its page and clips; it sets no height of its own.
  const sayfa = stil('.kitap-oyun-sayfa', 390);
  assert.equal(sayfa['min-height'], '0');
  assert.equal(sayfa.height, undefined);
  assert.equal(sayfa.overflow, 'hidden');
});

test('one text column (up to 1179px): a margin row keeps its note in that column; two columns from 1180px', () => {
  assert.equal(stil('.kitap-satir-kenarda > .kitap-kenar-metin', 390)['grid-column'], '1');
  assert.equal(stil('.kitap-satir-kenarda > .kitap-kenar-metin', 900)['grid-column'], '1');
  assert.equal(stil('.kitap-satir-kenarda > .kitap-kenar-metin', 1440)['grid-column'], '2');
});

test('the last turn Undo is a 44px tap target on the phone, compact on the desktop, with no inline size', () => {
  // The phone rule is more specific than the 32px base (index.css), so it wins by specificity, not by file order.
  assert.equal(stil('.kitap-oyun .last-turn-undo', 390)['min-height'], '44px');
  assert.equal(stil('.kitap-oyun .last-turn-undo', 390)['min-width'], '44px');
  assert.equal(stil('.kitap-oyun .last-turn-undo', 1440)['min-height'], undefined, 'the desktop keeps the compact size');
  assert.equal(stil('.last-turn-undo', 1440)['min-height'], '32px');
  assert.equal(stil('.last-turn-undo', 390)['min-height'], '32px', 'no bare phone rule left to win by file order');
  const kaynak = readFileSync(new URL('../src/components/last-turn-bar.tsx', import.meta.url), 'utf8');
  assert.match(kaynak, /className="dnd-button secondary last-turn-undo"/);
  assert.doesNotMatch(kaynak, /minHeight: 32/);
});

test('over the 4000 cap Gönder is off (the field stays open to shorten it); at the cap it is on', async () => {
  const { YazmaAlani } = await vite.ssrLoadModule('/src/components/kitap/yazma-alani.tsx');
  const ciz = (ek) => render(React.createElement(YazmaAlani, { kip: 'yap', kipDegisince() {}, metin: 'metin', metinDegisince() {}, gonder() {},
    mikrofonDestegi: false, gonderKimligi: 'button-send-turn', ...ek }));
  assert.match(ciz({ gonderKapali: true }), /<button[^>]*disabled=""[^>]*data-testid="button-send-turn"/);
  assert.doesNotMatch(ciz({ gonderKapali: true }), /<textarea[^>]* disabled=""/, 'the field itself stays open');
  assert.doesNotMatch(ciz({}), /<button[^>]*disabled=""[^>]*data-testid="button-send-turn"/);
  const kolon = readFileSync(new URL('../src/pages/game/story-column.tsx', import.meta.url), 'utf8');
  assert.match(kolon, /gonderKapali=\{message\.length > MESAJ_SINIRI\}/);
});

test('the length note: shown near and over the cap; a screen reader hears it once per state, not per keystroke', () => {
  const u = hikaye.uzunlukUyarisi;
  assert.deepEqual(u(100, 4000), { gorunen: null, duyuru: '' });
  assert.equal(u(3800, 4000).gorunen, 'Sınıra yaklaştın: 3800 / 4000 karakter.');
  assert.equal(u(3850, 4000).duyuru, u(3999, 4000).duyuru, 'typing near the cap changes nothing to announce');
  assert.equal(u(4000, 4000).duyuru, 'Sınıra yaklaştın.');
  assert.equal(u(4001, 4000).gorunen, 'Metin 4000 karakteri geçiyor (4001); göndermek için kısalt.');
  assert.equal(u(4001, 4000).duyuru, u(4500, 4000).duyuru);
  assert.notEqual(u(4001, 4000).duyuru, u(3999, 4000).duyuru, 'near, then over: announced again');
  const kolon = readFileSync(new URL('../src/pages/game/story-column.tsx', import.meta.url), 'utf8');
  assert.match(kolon, /<p className="kitap-kenar-metin" data-testid="text-message-count">\{uzunluk\.gorunen\}<\/p>/, 'the visible note is not a live region');
  assert.match(kolon, /<span className="sr-only" role="status" data-testid="status-message-length">\{uzunluk\.duyuru\}<\/span>/);
});

// Part A of Task 6: a species action is saved with its id as the player's line; the page shows a Turkish sentence for it.
test('every species action id the API accepts has a Turkish line in the story, and the raw id never shows', async () => {
  const schemas = readFileSync(path.join(process.env.AI_DND_SERVER_ROOT || path.resolve('../../ai-dnd'), 'api/schemas.py'), 'utf8');
  const block = schemas.match(/class SpeciesTraitActionRequest\(BaseModel\):[\s\S]*?action: Literal\[([\s\S]*?)\]/);
  assert.ok(block, 'the accepted action list was not found in schemas.py');
  const ids = [...block[1].matchAll(/"([a-z][a-z0-9_]*)"/g)].map((m) => m[1]);
  assert.ok(ids.length >= 15 && ids.includes('spend_hit_die'), `read ${ids.length} ids`);
  const { speciesActionLine } = await vite.ssrLoadModule('/src/lib/species-action-lines.ts');
  // The list itself is private to its file: its keys are read from the source, its lines through the app's own function.
  const kaynak = readFileSync(new URL('../src/lib/species-action-lines.ts', import.meta.url), 'utf8');
  const anahtarlar = [...kaynak.matchAll(/^  ([a-z][a-z0-9_]*): '/gm)].map((m) => m[1]);
  assert.deepEqual(anahtarlar.sort(), [...ids].sort(), 'a new id needs its Turkish line (and a removed one loses it)');
  for (const id of ids) {
    const satir = speciesActionLine(id);
    assert.equal(typeof satir, 'string', `${id} has a line`);
    const html = ciz([n('Açılış.'), p(id)]);
    assert.doesNotMatch(html, new RegExp(`>${id}<`), `${id} shows raw`);
    assert.ok(html.includes(satir.replace(/'/g, '&#x27;')), `${id}: ${satir}`);
    assert.doesNotMatch(satir, /[a-z]+_[a-z_]+|Hit Point/, `${id}: no raw id or English die word in the line`);
  }
  assert.match(ciz([n('Açılış.'), p('spend_hit_die')]), /Bir can zarı harcıyorum\./);
  assert.match(ciz([n('Açılış.'), p('short_rest likes tea')]), /short_rest likes tea/, 'only the exact id is translated');
});
