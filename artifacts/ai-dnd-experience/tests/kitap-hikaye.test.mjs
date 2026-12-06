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
    karakter: 'k', canta: 'c', dunya: () => 'd', gunluk: 'g', kaydet() {}, kaydediliyor: false, kayit: { kimlik: 0 }, kayitKapat() {}, anaEkran() {},
  }));
  const sag = html.slice(html.indexOf('data-testid="kitap-sag-sayfa"'));
  const sol = html.slice(html.indexOf('data-testid="kitap-sol-sayfa"'), html.indexOf('data-testid="kitap-sag-sayfa"'));
  assert.ok(sag.includes(uzun), 'the long narration is on the right page');
  assert.ok(!sol.includes(uzun));
  const css = readFileSync(new URL('../src/pages/game/kitap-oyun.css', import.meta.url), 'utf8');
  assert.match(css, /\.kitap-oyun \.transcript-scroll \{[^}]*overflow-y: auto/);
  assert.match(css, /\.kitap-oyun-sayfa \{[^}]*overflow: hidden/);
});
