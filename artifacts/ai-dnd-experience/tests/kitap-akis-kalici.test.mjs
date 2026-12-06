// Task 3 fix round 1 (review item 1): on the desktop a bookmark turns the left page from the left part of the story
// ('sol') into the whole story in one flow ('hepsi') and back. The story's entries must keep their DOM nodes (an opened
// dice note stays open, the ink is not rebuilt), and the box that becomes the follow box must land on the story's end,
// not keep the left page's old scroll. Real mount (react-dom/client) on helpers/mini-belge.mjs, with the real
// Transcript and the real useStoryScroll.
import assert from 'node:assert/strict';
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

let vite, React, createRoot, KitapOyun, Transcript, useStoryScroll;
before(async () => {
  const { createServer } = await import('vite');
  vite = await createServer({ configFile: path.join(process.cwd(), 'vite.config.ts'),
    server: { middlewareMode: true }, appType: 'custom', logLevel: 'silent' });
  ({ KitapOyun } = await vite.ssrLoadModule('/src/pages/game/kitap-oyun.tsx'));
  ({ Transcript } = await vite.ssrLoadModule('/src/components/campaign-transcript.tsx'));
  ({ useStoryScroll } = await vite.ssrLoadModule('/src/pages/game/use-story-scroll.ts'));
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

function Hikaye({ sayfala }) {
  const s = useStoryScroll({ entries: kayitlar, phase: 'adventure', sessionId: 's1', setResultCue() {}, setNewResponseEntryIndex() {} });
  return sayfala({
    islem: React.createElement('span', null, 'islem'),
    akis: (bolum, sonra) => React.createElement(Transcript, { entries: kayitlar, scrollRef: s.attachStory, onScroll: s.handleStoryScroll,
      newResponseEntryIndex: null, onJumpToNewResponse() {}, bolum, sonra }),
    yazma: React.createElement('span', null, 'yazma'),
  });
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
        state: durum, hikaye: (sayfala) => React.createElement(Hikaye, { sayfala }),
        karakter: 'karakter-paneli', canta: 'canta-paneli', dunya: () => 'dunya-paneli', gunluk: 'gunluk-paneli',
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
