// Review fix (Task 2): a bookmark change must not rebuild the action area or the writing field. LevelUpControls,
// ShopControls and SpellPreparationControls keep the player's picks in local state, and the composer keeps focus and
// typing, so both slots must keep one tree position on every bookmark. React is mounted for real (react-dom/client)
// on a small in-memory document: no browser, no extra package.
// Task 3: the two parts now sit in two places of a page (the action area after the last entry inside the story flow,
// the writing field at the page foot, outside the flow); each keeps its own single tree position.
import assert from 'node:assert/strict';
import path from 'node:path';
import { after, before, test } from 'node:test';
import { bul, hepsi, kurBelge } from './helpers/mini-belge.mjs';

process.env.PORT ||= '4195';
process.env.BASE_PATH ||= '/';
delete process.env.REPL_ID;

// The minimal document lives in helpers/mini-belge.mjs (shared with kitap-akis-kalici and use-dikte).
let genislik = 1280;
const { belge } = kurBelge({ genislik: () => genislik });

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
      karakter: () => 'karakter-paneli', canta: 'canta-paneli', dunya: () => 'dunya-paneli', gunluk: () => 'gunluk-paneli',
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
