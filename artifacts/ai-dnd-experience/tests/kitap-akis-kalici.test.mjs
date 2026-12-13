// Task 3 fix round 1 (review item 1): on the desktop a bookmark turns the left page from the left part of the story
// ('sol') into the whole story in one flow ('hepsi') and back. The story's entries must keep their DOM nodes (an opened
// dice note stays open, the ink is not rebuilt), and the box that becomes the follow box must land on the story's end,
// not keep the left page's old scroll. Real mount (react-dom/client) on helpers/mini-belge.mjs, with the real
// Transcript and the real useStoryScroll.
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import path from 'node:path';
import { after, before, test } from 'node:test';
import { bul, hepsi, kurBelge } from './helpers/mini-belge.mjs';

process.env.PORT ||= '4199';
process.env.BASE_PATH ||= '/';
delete process.env.REPL_ID;

// A layout: every story box is 300 px tall; its content is 100 px per entry plus 80 px for the action area.
const kutuMu = (o) => /\btranscript-scroll\b/.test(o.getAttribute('class') ?? '');
const { belge } = kurBelge({ stil: (o) => (kutuMu(o) ? { overflowY: 'auto' } : {}) });
belge.olcu = {
  yukseklik: (o) => (kutuMu(o) ? 300 : 0),
  icerik: (o) => (kutuMu(o)
    ? hepsi(o, (n) => /^transcript-(player|narration)-\d+$/.test(n.getAttribute('data-testid') ?? '')).length * 100
      + (bul(o, (n) => n.getAttribute('data-testid') === 'kitap-islem-alani') ? 80 : 0)
    : 0),
};

let vite, React, createRoot, KitapOyun, Transcript, useStoryScroll, ZarNotlari;
before(async () => {
  const { createServer } = await import('vite');
  vite = await createServer({ configFile: path.join(process.cwd(), 'vite.config.ts'),
    server: { middlewareMode: true }, appType: 'custom', logLevel: 'silent' });
  ({ KitapOyun } = await vite.ssrLoadModule('/src/pages/game/kitap-oyun.tsx'));
  ({ Transcript } = await vite.ssrLoadModule('/src/components/campaign-transcript.tsx'));
  ({ useStoryScroll } = await vite.ssrLoadModule('/src/pages/game/use-story-scroll.ts'));
  // StoryColumn wraps its pages in ZarNotlari (the open notes of this campaign's play screen); this harness does the same.
  React = await import('react');
  ({ createRoot } = await import('react-dom/client'));
  ZarNotlari = (await vite.ssrLoadModule('/src/components/kitap/zar-notu.tsx')).ZarNotlari ?? React.Fragment;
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
const zar = { skill: 'Stealth', ability: 'dexterity', d20: 14, proficient: true, ability_modifier: 1, proficiency_modifier: 2,
  total_modifier: 3, total: 17, difficulty: 'medium', dc: 15, outcome: 'success' };
// Players at 1, 3 and 5: the right page starts at the second-to-last player (3), the left page holds 0-2.
const kayitlar = [
  { kind: 'narration', text: 'Avluda yağmur var.', skillCheckResult: zar },
  { kind: 'player', text: 'Kapıya yaklaşıyorum.', mode: 'do' },
  { kind: 'narration', text: 'Kapı kilitli.' },
  { kind: 'player', text: 'Kim var orada?', mode: 'say' },
  { kind: 'narration', text: 'Bir ses cevap verir.' },
  { kind: 'player', text: 'İçeri giriyorum.', mode: 'do' },
  { kind: 'narration', text: 'Han sıcak ve kalabalık.' },
];

function Hikaye({ sayfala, kayitlar }) {
  const s = useStoryScroll({ entries: kayitlar, phase: 'adventure', sessionId: 's1', setResultCue() {}, setNewResponseEntryIndex() {} });
  return React.createElement(ZarNotlari, null, sayfala({
    islem: React.createElement('span', null, 'islem'),
    akis: (bolum, sonra) => React.createElement(Transcript, { entries: kayitlar, scrollRef: s.attachStory, onScroll: s.handleStoryScroll,
      newResponseEntryIndex: null, onJumpToNewResponse() {}, bolum, sonra }),
    yazma: React.createElement('span', null, 'yazma'),
  }));
}

test('desktop: Hikâye, Karakter, Hikâye keeps the left entries and an opened dice note; the follow box lands on the end', async () => {
  const kap = belge.body.appendChild(belge.createElement('div'));
  const kok = createRoot(kap);
  const tid = (ad) => bul(kap, (n) => n.getAttribute('data-testid') === ad);
  const ayracSec = async (etiket) => {
    const tetik = hepsi(kap, (n) => n.getAttribute('role') === 'tab').find((n) => n.textContent === etiket);
    const ozellik = tetik[Object.keys(tetik).find((k) => k.startsWith('__reactProps$'))];
    await React.act(async () => { ozellik.onMouseDown({ button: 0, ctrlKey: false, defaultPrevented: false, preventDefault() {} }); });
    assert.equal(tetik.getAttribute('aria-selected'), 'true', `${etiket} is open`);
  };
  try {
    await React.act(async () => {
      kok.render(React.createElement(KitapOyun, {
        state: durum, hikaye: (sayfala) => React.createElement(Hikaye, { sayfala, kayitlar }),
        karakter: () => 'karakter-paneli', canta: 'canta-paneli', dunya: () => 'dunya-paneli', gunluk: () => 'gunluk-paneli',
        kaydet() {}, kaydediliyor: false, kayit: { kimlik: 0 }, kayitKapat() {}, anaEkran() {},
      }));
    });
    const sol = tid('kitap-sol-sayfa');
    const ilk = tid('transcript-narration-0');
    const ikinci = tid('transcript-narration-2');
    assert.ok(sol.contains(ilk) && sol.contains(ikinci), 'the left page holds entries 0-2');
    const dugme = bul(ilk, (n) => n.getAttribute('aria-controls'));
    await React.act(async () => { dugme.click(); });
    assert.equal(dugme.getAttribute('aria-expanded'), 'true', 'the dice note is open');

    await ayracSec('Karakter');
    const kutu = tid('transcript-scroll');
    assert.ok(sol.contains(kutu), 'the story is one flow on the left page');
    assert.equal(tid('transcript-narration-0'), ilk, 'entry 0 keeps its node');
    assert.equal(tid('transcript-narration-2'), ikinci, 'entry 2 keeps its node');
    assert.equal(bul(ilk, (n) => n.getAttribute('aria-controls')), dugme, 'the dice note keeps its node');
    assert.equal(dugme.getAttribute('aria-expanded'), 'true', 'and stays open');
    assert.equal(kutu.scrollHeight, 7 * 100 + 80, 'all seven entries and the action area are in the flow');
    assert.equal(kutu.scrollTop, kutu.scrollHeight - kutu.clientHeight, 'the follow box rests on the end of the story');

    await ayracSec('Hikâye');
    assert.equal(tid('transcript-narration-0'), ilk, 'back on Hikâye: entry 0 still the same node');
    assert.equal(tid('transcript-narration-2'), ikinci);
    assert.equal(dugme.getAttribute('aria-expanded'), 'true', 'the dice note is still open');
    const sag = tid('transcript-scroll');
    assert.ok(tid('kitap-sag-sayfa').contains(sag), 'the right page follows again');
    assert.equal(sag.scrollTop, sag.scrollHeight - sag.clientHeight, 'at its end');
  } finally {
    await React.act(async () => kok.unmount());
    belge.body.removeChild(kap);
  }
});

// Fix round 2 (re-review of finding 1): the right page holds the latest exchange, the likeliest place for a dice note
// the player just opened. Its entries move to the left flow when Karakter opens (another tree), so they remount; what
// they hold locally (the note's open state, whether the ink was already written) lives outside the entry.
test('desktop: a dice note opened on the right page stays open in the left flow and back; written ink never replays', async () => {
  // Fresh entry objects (the ink memory is per entry); the last narration is a new answer with its own dice check.
  const yeni = kayitlar.map((k) => ({ ...k }));
  yeni[6] = { ...yeni[6], skillCheckResult: { ...zar, skill: 'Insight', ability: 'wisdom', d20: 11, total: 14, outcome: 'failure' } };
  const kap = belge.body.appendChild(belge.createElement('div'));
  const kok = createRoot(kap);
  const tid = (ad) => bul(kap, (n) => n.getAttribute('data-testid') === ad);
  const ayracSec = async (etiket) => {
    const tetik = hepsi(kap, (n) => n.getAttribute('role') === 'tab').find((n) => n.textContent === etiket);
    const ozellik = tetik[Object.keys(tetik).find((k) => k.startsWith('__reactProps$'))];
    await React.act(async () => { ozellik.onMouseDown({ button: 0, ctrlKey: false, defaultPrevented: false, preventDefault() {} }); });
    assert.equal(tetik.getAttribute('aria-selected'), 'true', `${etiket} is open`);
  };
  const not = () => {
    const satir = tid('transcript-narration-6');
    const dugme = bul(satir, (n) => n.getAttribute('aria-controls'));
    const ayrinti = bul(satir, (n) => n.getAttribute('id') === dugme.getAttribute('aria-controls'));
    return { satir, dugme, ayrinti, metin: bul(satir, (n) => n.nodeName === 'P') };
  };
  const acikMi = (etiket) => {
    const { dugme, ayrinti } = not();
    assert.equal(dugme.getAttribute('aria-expanded'), 'true', `${etiket}: the note is open`);
    assert.equal(ayrinti.hasAttribute('hidden'), false, `${etiket}: its detail is shown`);
    assert.equal(dugme.textContent, 'Ayrıntıyı kapat');
  };
  const ciz = (liste) => React.act(async () => {
    kok.render(React.createElement(KitapOyun, {
      state: durum, hikaye: (sayfala) => React.createElement(Hikaye, { sayfala, kayitlar: liste }),
      karakter: () => 'karakter-paneli', canta: 'canta-paneli', dunya: () => 'dunya-paneli', gunluk: () => 'gunluk-paneli',
      kaydet() {}, kaydediliyor: false, kayit: { kimlik: 0 }, kayitKapat() {}, anaEkran() {},
    }));
  });
  try {
    // The story so far, then one turn arrives (the player line and the answer): the answer is written in ink.
    await ciz(yeni.slice(0, 5));
    await ciz(yeni);
    assert.ok(tid('kitap-sag-sayfa').contains(not().satir), 'entry 6 is on the right page');
    assert.match(not().metin.getAttribute('class'), /\bink-fresh\b/, 'the live answer is written in ink once');
    await React.act(async () => { not().dugme.click(); });
    acikMi('right page');

    await ayracSec('Karakter');
    assert.ok(tid('kitap-sol-sayfa').contains(not().satir), 'entry 6 is now in the left flow');
    acikMi('Karakter, left flow');
    assert.doesNotMatch(not().metin.getAttribute('class'), /\bink-fresh\b/, 'the written answer is not written again');

    await ayracSec('Hikâye');
    assert.ok(tid('kitap-sag-sayfa').contains(not().satir), 'entry 6 is back on the right page');
    acikMi('back on Hikâye');
    assert.doesNotMatch(not().metin.getAttribute('class'), /\bink-fresh\b/);

    // Closing still works and is remembered the same way.
    await React.act(async () => { not().dugme.click(); });
    await ayracSec('Karakter');
    assert.equal(not().dugme.getAttribute('aria-expanded'), 'false', 'a closed note stays closed');
  } finally {
    await React.act(async () => kok.unmount());
    belge.body.removeChild(kap);
  }
});

// Fix round 3 (re-review): after every turn, an Undo or a cache read the screen rebuilds every entry object (and every
// check) from the server's history. An open note is the player's, keyed by its place in the story and its own check,
// so it stays open through the rebuild; a different turn that later takes the same place starts with its note closed.
test('desktop: open notes stay open when the entries are rebuilt; a different turn at the same place starts closed', async () => {
  const kontrolA = { ...zar, skill: 'Insight', ability: 'wisdom', d20: 11, total: 14, outcome: 'failure' };
  const kontrolB = { ...zar, skill: 'Athletics', ability: 'strength', d20: 3, total: 6, dc: 12, outcome: 'failure' };
  const ilk = JSON.parse(JSON.stringify(kayitlar)); // no object shared with the tests above
  ilk[6] = { ...ilk[6], skillCheckResult: { ...zar, skill: 'Perception', ability: 'wisdom', d20: 9, total: 12 } };
  // Entry 4 is on the right page now; when the next turn arrives the split moves and it goes to the left page.
  ilk[4] = { ...ilk[4], skillCheckResult: { ...zar, skill: 'Persuasion', ability: 'charisma', d20: 16, total: 19 } };
  const tur = (soz, anlati, kontrol) => [{ kind: 'player', text: soz, mode: 'do' }, { kind: 'narration', text: anlati, skillCheckResult: kontrol }];
  // The server's history, read again: every object new (JSON), and one turn more.
  const yeniden = (liste, ...ek) => [...JSON.parse(JSON.stringify(liste)), ...ek];
  const kap = belge.body.appendChild(belge.createElement('div'));
  const kok = createRoot(kap);
  const tid = (ad) => bul(kap, (n) => n.getAttribute('data-testid') === ad);
  const ayracSec = async (etiket) => {
    const tetik = hepsi(kap, (n) => n.getAttribute('role') === 'tab').find((n) => n.textContent === etiket);
    const ozellik = tetik[Object.keys(tetik).find((k) => k.startsWith('__reactProps$'))];
    await React.act(async () => { ozellik.onMouseDown({ button: 0, ctrlKey: false, defaultPrevented: false, preventDefault() {} }); });
  };
  const dugme = (i) => bul(tid(`transcript-narration-${i}`), (n) => n.getAttribute('aria-controls'));
  const durum_ = (i) => dugme(i).getAttribute('aria-expanded');
  const ciz = (liste) => React.act(async () => {
    kok.render(React.createElement(KitapOyun, {
      state: durum, hikaye: (sayfala) => React.createElement(Hikaye, { sayfala, kayitlar: liste }),
      karakter: () => 'karakter-paneli', canta: 'canta-paneli', dunya: () => 'dunya-paneli', gunluk: () => 'gunluk-paneli',
      kaydet() {}, kaydediliyor: false, kayit: { kimlik: 0 }, kayitKapat() {}, anaEkran() {},
    }));
  });
  try {
    await ciz(ilk);
    assert.ok(tid('kitap-sol-sayfa').contains(tid('transcript-narration-0')) && tid('kitap-sag-sayfa').contains(tid('transcript-narration-6')));
    await React.act(async () => { dugme(0).click(); });
    await React.act(async () => { dugme(4).click(); });
    await React.act(async () => { dugme(6).click(); });
    assert.equal(durum_(0), 'true'); assert.equal(durum_(4), 'true'); assert.equal(durum_(6), 'true');
    assert.ok(tid('kitap-sag-sayfa').contains(tid('transcript-narration-4')), 'entry 4 starts on the right page');
    // The bookmark round trip still keeps both.
    await ayracSec('Karakter'); await ayracSec('Hikâye');
    assert.equal(durum_(0), 'true', 'left note after the bookmarks'); assert.equal(durum_(6), 'true', 'right note after the bookmarks');

    // The next turn arrives: the whole history is rebuilt from the server.
    const ikinci = yeniden(ilk, ...tur('Masaya oturuyorum.', 'Hancı bakar.', kontrolA));
    await ciz(ikinci);
    assert.equal(durum_(0), 'true', 'left note open after the rebuild');
    assert.equal(durum_(6), 'true', 'right note open after the rebuild');
    assert.ok(tid('kitap-sol-sayfa').contains(tid('transcript-narration-4')), 'the new turn moved entry 4 to the left page');
    assert.equal(durum_(4), 'true', 'a note that changed page with the new turn is still open');
    // A bookmark round trip on the rebuilt objects keeps them too.
    await ayracSec('Karakter'); await ayracSec('Hikâye');
    assert.equal(durum_(0), 'true'); assert.equal(durum_(4), 'true'); assert.equal(durum_(6), 'true');
    assert.equal(durum_(8), 'false', 'the new turn starts closed');
    await React.act(async () => { dugme(8).click(); });
    assert.equal(durum_(8), 'true');

    // Undo of that turn, then a different turn at the same place: its note starts closed; the older notes stay open.
    await ciz(yeniden(ilk));
    assert.equal(tid('transcript-narration-8'), null, 'the undone entry is gone');
    await ciz(yeniden(ilk, ...tur('Kapıya dönüyorum.', 'Kapı ağır.', kontrolB)));
    assert.equal(durum_(8), 'false', 'a different turn at index 8 starts with its note closed');
    assert.equal(durum_(0), 'true'); assert.equal(durum_(6), 'true');
  } finally {
    await React.act(async () => kok.unmount());
    belge.body.removeChild(kap);
  }
});

test('StoryColumn holds the open notes for this campaign only: one ZarNotlari above both pages, keyed by the campaign', () => {
  const kolon = readFileSync(new URL('../src/pages/game/story-column.tsx', import.meta.url), 'utf8');
  assert.match(kolon, /if \(sayfala\) return <ZarNotlari key=\{campaignId\}>\{sayfala\(\{ islem, akis, yazma \}\)\}<\/ZarNotlari>;/);
  const not = readFileSync(new URL('../src/components/kitap/zar-notu.tsx', import.meta.url), 'utf8');
  assert.doesNotMatch(not, /WeakMap/, 'no module-wide memory: nothing outlives the play screen or leaks between campaigns');
});
