// Task 4, fix round 1: the real play screen (GameBrowser) mounted on helpers/mini-belge.mjs with a scripted server. The
// Karakter page's rest buttons, the quest commands of the two pages and the notices: what the player sees after each press.
import assert from 'node:assert/strict';
import path from 'node:path';
import { randomUUID } from 'node:crypto';
import { after, before, test } from 'node:test';
import { bul, hepsi, kurBelge } from './helpers/mini-belge.mjs';
import { kitapPencereSeam } from './helpers/kitap-pencere-seam.mjs';

globalThis.Audio = class { play() { return Promise.resolve(); } pause() {} addEventListener() {} removeEventListener() {} };
process.env.PORT ||= '4203';
process.env.BASE_PATH ||= '/';
delete process.env.REPL_ID;

const depo = () => { const m = new Map(); return { getItem: (k) => m.get(k) ?? null, setItem: (k, v) => { m.set(k, String(v)); }, removeItem: (k) => { m.delete(k); }, clear: () => m.clear() }; };
const sessionStorage = depo();
let genislik = 390;
const { belge } = kurBelge({ genislik: () => genislik, ek: { sessionStorage, localStorage: depo(), crypto: { randomUUID }, scrollTo() {}, location: { href: 'http://x/', search: '', hash: '', pathname: '/' } } });

let vite, React, createRoot, GameBrowser, AppearanceProvider, QueryClient, QueryClientProvider;
before(async () => {
  const { createServer } = await import('vite');
  vite = await createServer({ configFile: path.join(process.cwd(), 'vite.config.ts'),
    server: { middlewareMode: true, hmr: false, watch: null }, appType: 'custom', logLevel: 'silent', plugins: [kitapPencereSeam] });
  GameBrowser = (await vite.ssrLoadModule('/src/pages/game-browser.tsx')).default;
  ({ AppearanceProvider } = await vite.ssrLoadModule('/src/components/appearance-provider.tsx'));
  const { setAuthTokenGetter } = await vite.ssrLoadModule('@workspace/api-client-react/custom-fetch');
  setAuthTokenGetter(() => 'deneme');
  React = await import('react');
  ({ createRoot } = await import('react-dom/client'));
  ({ QueryClient, QueryClientProvider } = await import('@tanstack/react-query'));
});
after(async () => { await vite?.close(); });

const is = (quest_id, title, ek = {}) => ({ quest_id, title, summary: 's', giver: null, recipient: null, place: null, status: 'offered',
  objectives: [], result: null, promised_cp: null, record_kind: 'dynamic', raw_status: 'DISCOVERED', ...ek });
// What a test adds to the server's state (hit points, an adventure under way).
let ekDurum = {};
const durum = (tur) => ({
  campaign_time: { year: 1492, month: 'Mirtul', day: 12, hour: 18, minute: 40, second: 0, day_index: 12, calendar: 'Harptos',
    local_convention: 'Faerûn', time_of_day: 'evening', display: '12 Mirtul 1492 DR', detail: 'Akşam' },
  known_scheduled_events: [], pending_event_decisions: [], journey: null, location: 'avlu',
  scene: { id: 's', location_id: 'avlu', parent_location_id: null, kind: 'yard', visit_revision: 1, activity_revision: 1, last_activity: null,
    ambient_event: null, opening: 'Avlu kapısı kapalı.', player_position: { location_id: 'avlu', kind: 'standing', target_id: null }, npcs: [], features: [], referents: [] },
  conversation: { active: false, interlocutor: null }, world: { environment: 'tavern', time_of_day: 'evening', weather: 'clear' },
  journal: { schema_version: 1, discovered_locations: [], known_npcs: [], notable_events: [], quests: [] },
  locations: { avlu: { id: 'avlu', name: 'Kuzgun Hanı avlusu', type: 'tavern', description: '', parent_location_id: null, exit_location_id: null } },
  character: { name: 'Riven', race: 'human', class: 'rogue', strength: 10, dexterity: 14, constitution: 12, intelligence: 11, wisdom: 13, charisma: 10,
    proficient_skills: [], expertise_skills: [], level: 1, proficiency_bonus: 2, max_hp: 12, current_hp: 12, armor_class: 13, cantrips: [], spells: [], spell_slots_remaining: {}, xp: 0 },
  spellcasting: null, inventory: [], npcs: [], shops: [], features: [], doors: [],
  combat: { active: false, status: 'inactive', round: 0, initiative_order: [], current_turn_index: 0, current_actor_id: null, turn_owner: null, participants: [],
    participant_records: [], target_id: null, end_reason: null },
  death_state: { mode: 'NORMAL', status: 'active', successes: 0, failures: 0, stable: false, dead: false, terminal: false, prone: false },
  player_combat_status: 'active', turn_index: tur, quests: [],
  quest_offers: [{ quest_id: 'q-kuyu', title: 'Kuyu temizliği', description: 'd', giver_npc_id: null, objectives: [] }],
  quest_log: { active: [], offered: [is('dyn.peynir', 'Peynir evinde paket ayırma')], done: [], let_go: [], trails: [], rumors: [], active_count: 0 },
  campaign_adventures: { rumors: [], active: [], completed: [], failed: [], timeline: [], affordances: [] }, known_lore: [], known_factions: [],
  ...ekDurum,
});

const json = (govde, status = 200) => new Response(JSON.stringify(govde), { status, headers: { 'content-type': 'application/json' } });
const bekle = (ms = 25) => new Promise((r) => setTimeout(r, ms));

/** The play screen at this width, opened from the campaign list, with the scripted server's answers in `yanit`. */
async function oyna(gen, ek = {}, kampanya = 'macera') {
  genislik = gen;
  ekDurum = ek;
  sessionStorage.clear();
  const gecmis = [{ player_message: 'Avluya bakıyorum.', narration: 'Kapı kilitli.', created_at: '2026-10-17T08:00:00Z' }];
  const istekler = [];
  const oturum = () => ({ campaign_id: kampanya, session_id: 'oturum', name: 'Deneme', state: durum(gecmis.length), history: gecmis, combat_history: [] });
  const yanit = {
    turn: (govde) => {
      gecmis.push({ player_message: govde.message, narration: `Yankı: ${govde.message}`, created_at: '2026-10-17T08:05:00Z' });
      return json({ session_id: 'oturum', action_id: govde.action_id, narration: `Yankı: ${govde.message}`, state: durum(gecmis.length), combat_result: null,
        combat_history_entry: null, skill_check_result: null, quest_outcomes: [], level_up: null });
    },
  };
  const onceki = globalThis.fetch;
  globalThis.fetch = async (adres, ayar) => {
    const yol = new URL(String(adres?.url ?? adres), 'http://x').pathname;
    const yontem = ayar?.method ?? 'GET';
    if (yontem !== 'GET') istekler.push(`${yontem} ${yol}`);
    if (yol === '/api/game/campaigns' && yontem === 'GET') return json([{ campaign_id: kampanya, name: 'Deneme', created_at: '2026-10-17T08:00:00Z', updated_at: '2026-10-17T08:00:00Z',
      last_played_at: '2026-10-17T08:00:00Z', save_version: 1, character_name: 'Riven', character_race: 'human', character_class: 'rogue', character_level: 1, location: 'avlu' }]);
    if (yol === `/api/game/campaigns/${kampanya}/resume` || yol === `/api/game/campaigns/${kampanya}`) return json(oturum());
    if (yol === '/api/game/sessions/oturum/state') return yanit.state ? yanit.state() : json(durum(gecmis.length));
    const son = yol.split('/').at(-1);
    if (yontem === 'POST' && yanit[son]) return yanit[son](JSON.parse(String(ayar.body ?? '{}')), yol);
    return json({ detail: { code: 'campaign_error', message: yol } }, 404);
  };
  const kap = belge.body.appendChild(belge.createElement('div'));
  const kok = createRoot(kap);
  const istemci = new QueryClient({ defaultOptions: { queries: { retry: false, gcTime: 0 }, mutations: { retry: false, gcTime: 0 } } });
  const oge = (kimlik) => bul(kap, (n) => n.getAttribute('data-testid') === kimlik);
  const dur = (ms) => React.act(async () => { await bekle(ms); });
  const tikla = async (kimlik) => { const d = oge(kimlik); assert.ok(d, `${kimlik} is drawn`); await React.act(async () => { d.click(); await bekle(); }); };
  // The same control may stand on two pages (a death save: in the story and on Çatışma); this presses the one on that page.
  const sayfada = async (sayfa, kimlik) => { const d = bul(oge(sayfa), (n) => n.getAttribute('data-testid') === kimlik); assert.ok(d, `${kimlik} is drawn on ${sayfa}`); await React.act(async () => { d.click(); await bekle(); }); };
  const gelene = async (kimlik) => { for (let i = 0; i < 80 && !(oge(kimlik) && !oge(kimlik).hasAttribute('disabled')); i += 1) await dur(); assert.ok(oge(kimlik), `${kimlik} comes`); };
  await React.act(async () => {
    kok.render(React.createElement(QueryClientProvider, { client: istemci }, React.createElement(AppearanceProvider, null, React.createElement(GameBrowser))));
    await bekle();
  });
  await gelene('button-continue-session'); await tikla('button-continue-session');
  await gelene(`button-resume-${kampanya}`); await tikla(`button-resume-${kampanya}`);
  await gelene('kitap-sol-sayfa');
  const sekmeler = () => hepsi(kap, (n) => n.getAttribute('role') === 'tab' && /kitap-ayrac/.test(n.className));
  const ayrac = async (etiket) => {
    const tetik = sekmeler().find((n) => n.textContent === etiket);
    const ozellik = tetik[Object.keys(tetik).find((k) => k.startsWith('__reactProps$'))];
    await React.act(async () => { ozellik.onMouseDown({ button: 0, ctrlKey: false, defaultPrevented: false, preventDefault() {} }); await bekle(); });
  };
  const acik = () => sekmeler().find((n) => n.getAttribute('aria-selected') === 'true')?.textContent;
  // What the player can see: on the phone the other page is hidden (kitap-darda-gizli).
  const gorunen = () => hepsi(kap, (n) => n.className.split(' ').includes('kitap-sayfa') && !(gen < 768 && n.className.includes('kitap-darda-gizli'))).map((n) => n.textContent).join('\n');
  const kaldir = async () => { await React.act(async () => kok.unmount()); belge.body.removeChild(kap); globalThis.fetch = onceki; istemci.clear(); };
  // The page reads the server's state again, as it does after a move; the answer is `yanit.state`.
  const durumuOku = () => React.act(async () => { await istemci.refetchQueries({ queryKey: ['/api/game/sessions/oturum/state'] }); await bekle(); });
  return { kap, oge, tikla, sayfada, dur, ayrac, acik, gorunen, istekler, yanit, durumuOku, kaldir };
}


const kapali = (d) => d.hasAttribute('disabled');
const DINLENME = ['button-rest-short', 'button-rest-long'];
const TUR = 'POST /api/game/sessions/oturum/turn';
const YEDEK = 'ai-dnd-turn-context:species:macera:retry';
// A server answer the test lets go when it wants.
const tutulan = () => { let birak; const soz = new Promise((r) => { birak = r; }); return { soz, birak }; };
const hata500 = () => json({ detail: { code: 'campaign_error', message: 'x' } }, 500);
const acik409 = () => json({ detail: { code: 'unresolved_action', unresolved_action_id: 'a-1' } }, 409);

// ---- A: the rest buttons on the phone and on two pages ----
test('phone: a rest press opens Hikâye, where the narration comes, and leaves the writing field without focus', async () => {
  const k = await oyna(390);
  try {
    await k.ayrac('Karakter');
    await k.tikla('button-rest-short');
    assert.equal(k.acik(), 'Hikâye');
    await k.dur(60);
    assert.match(k.gorunen(), /Yankı: Bir saat kısa dinleniyorum\./);
    assert.notEqual(belge.activeElement?.getAttribute('id'), 'player-message');
    assert.equal(k.istekler.filter((i) => i === TUR).length, 1);
  } finally { await k.kaldir(); }
});

test('phone: a failed rest press shows the notice and the retry button; back on Karakter the buttons are closed and say why', async () => {
  const k = await oyna(390);
  try {
    k.yanit.turn = () => json({ detail: { code: 'ollama_unavailable', message: 'x' } }, 503);
    await k.ayrac('Karakter');
    await k.tikla('button-rest-long');
    await k.dur(60);
    assert.equal(k.acik(), 'Hikâye');
    assert.match(k.gorunen(), /Dünya şu an sessiz/);
    assert.match(k.gorunen(), /Aynı hamleyi yeniden dene/);
    await k.ayrac('Karakter');
    const neden = k.oge('text-rest-blocked');
    assert.equal(neden?.textContent, 'Önceki hamle henüz doğrulanamadı. Sonucunu Hikâye sayfasından doğrula.');
    for (const kimlik of DINLENME) {
      assert.ok(kapali(k.oge(kimlik)), `${kimlik} is closed`);
      assert.equal(k.oge(kimlik).getAttribute('aria-describedby'), neden.getAttribute('id'));
    }
  } finally { await k.kaldir(); }
});

test('phone: a press refused by a move that got stuck meanwhile opens Hikâye with the reason and sends nothing', async () => {
  const k = await oyna(390);
  try {
    await k.ayrac('Karakter');
    sessionStorage.setItem(YEDEK, '{}'); // written after the page was drawn: the button still looks open
    assert.ok(!kapali(k.oge('button-rest-short')));
    await k.tikla('button-rest-short');
    assert.equal(k.acik(), 'Hikâye');
    assert.match(k.gorunen(), /Tür yeteneği henüz doğrulanamadı/);
    assert.ok(!k.istekler.includes(TUR));
  } finally { await k.kaldir(); }
});

test('two pages: the press stays on Karakter, the left page shows the narration or the notice', async () => {
  const k = await oyna(1280);
  try {
    await k.ayrac('Karakter');
    await k.tikla('button-rest-short');
    await k.dur(60);
    assert.equal(k.acik(), 'Karakter');
    assert.match(k.oge('kitap-sol-sayfa').textContent, /Yankı: Bir saat kısa dinleniyorum\./);
    k.yanit.turn = () => json({ detail: { code: 'ollama_unavailable', message: 'x' } }, 503);
    await k.tikla('button-rest-short');
    await k.dur(60);
    assert.equal(k.acik(), 'Karakter');
    assert.match(k.oge('kitap-sol-sayfa').textContent, /Dünya şu an sessiz/);
  } finally { await k.kaldir(); }
});

test('the rest buttons are closed, with the reason, while a move is on its way and while an Undo runs', async () => {
  const k = await oyna(1280);
  try {
    await k.ayrac('Karakter');
    const asil = k.yanit.turn;
    const hamle = tutulan();
    k.yanit.turn = async (govde) => { await hamle.soz; return asil(govde); };
    await k.tikla('button-rest-short');
    assert.ok(DINLENME.every((kimlik) => kapali(k.oge(kimlik))));
    assert.equal(k.oge('text-rest-blocked')?.textContent, 'Hamlen işleniyor.');
    hamle.birak(); await k.dur(80);
    assert.ok(DINLENME.every((kimlik) => !kapali(k.oge(kimlik))));
    assert.equal(k.oge('text-rest-blocked'), null);
    const geri = tutulan();
    k.yanit.undo = async () => { await geri.soz; return hata500(); };
    await k.tikla('button-undo-last-turn');
    await k.tikla('button-confirm-undo');
    assert.ok(k.istekler.some((i) => i.endsWith('/undo')));
    assert.ok(DINLENME.every((kimlik) => kapali(k.oge(kimlik))));
    assert.equal(k.oge('text-rest-blocked')?.textContent, 'Son hamle geri alınıyor.');
    geri.birak(); await k.dur(60);
  } finally { await k.kaldir(); }
});

// ---- D: the life seal stands once ----
test('two pages: the life seal is in one place on every bookmark', async () => {
  const k = await oyna(1280);
  try {
    for (const [etiket, yer] of [['Hikâye', 'header-character-hp'], ['Karakter', 'text-character-hp'], ['Çanta', 'header-character-hp'], ['Dünya', 'header-character-hp'], ['Günlük', 'header-character-hp']]) {
      await k.ayrac(etiket);
      const muhurler = hepsi(k.kap, (n) => ['header-character-hp', 'text-character-hp'].includes(n.getAttribute('data-testid'))).map((n) => n.getAttribute('data-testid'));
      assert.deepEqual(muhurler, [yer], etiket);
    }
  } finally { await k.kaldir(); }
});

// ---- E, I: one lock for the two quest commands; no message is lost ----
test('while an accept is on its way both pages close their quest buttons, and a second press sends nothing', async () => {
  const k = await oyna(1280);
  try {
    const kabul = tutulan();
    k.yanit.accept = async () => { await kabul.soz; return json({ state: durum(1), outcome: { quest_id: 'q-kuyu' } }); };
    await k.ayrac('Karakter');
    const dugme = k.oge('button-accept-quest-q-kuyu');
    await React.act(async () => { dugme.click(); k.oge('button-accept-quest-dyn.peynir').click(); await bekle(); });
    assert.ok(kapali(k.oge('button-accept-quest-q-kuyu')));
    assert.ok(kapali(k.oge('button-accept-quest-dyn.peynir')));
    await k.ayrac('Günlük');
    assert.ok(kapali(k.oge('button-cancel-quest-q-kuyu')), 'decline waits for the accept');
    assert.deepEqual(k.istekler.filter((i) => /quests/.test(i)), ['POST /api/game/sessions/oturum/quests/q-kuyu/accept']);
    kabul.birak(); await k.dur(60);
    assert.ok(!kapali(k.oge('button-cancel-quest-q-kuyu')));
  } finally { await k.kaldir(); }
});

for (const [ad, gen, baska, yanit, kalip] of [
  ['phone, Çanta', 390, 'Çanta', hata500, /Görev işlemi kaydedilemedi\. Lütfen yeniden dene\./],
  ['phone, Hikâye', 390, 'Hikâye', hata500, /Görev işlemi kaydedilemedi\. Lütfen yeniden dene\./],
  ['two pages, Dünya', 1280, 'Dünya', acik409, /sonucu henüz kesinleşmemiş bir hamle var/],
]) {
  test(`${ad}: a quest command that fails after its page was left still says so, until it is closed`, async () => {
    const k = await oyna(gen);
    try {
      const kabul = tutulan();
      k.yanit.accept = async () => { await kabul.soz; return yanit(); };
      await k.ayrac('Karakter');
      await k.tikla('button-accept-quest-q-kuyu');
      await k.ayrac(baska);
      assert.doesNotMatch(k.gorunen(), kalip);
      kabul.birak(); await k.dur(60);
      assert.match(k.gorunen(), kalip);
      assert.equal(k.oge('late-quest-message').getAttribute('role'), 'alert');
      await k.tikla('button-close-late-quest-message');
      assert.doesNotMatch(k.gorunen(), kalip);
      // The same again, left open: a new quest command ends the old message.
      await k.ayrac('Karakter');
      const ikinci = tutulan();
      k.yanit.accept = async () => { await ikinci.soz; return yanit(); };
      await k.tikla('button-accept-quest-q-kuyu');
      await k.ayrac(baska); ikinci.birak(); await k.dur(60);
      assert.ok(k.oge('late-quest-message'));
      k.yanit.accept = () => json({ state: durum(1), outcome: { quest_id: 'q-kuyu' } });
      await k.ayrac('Karakter');
      await k.tikla('button-accept-quest-q-kuyu'); await k.dur(40);
      assert.equal(k.oge('quest-command-outcome')?.textContent, 'Görev kabul edildi.');
      assert.equal(k.oge('late-quest-message'), null);
    } finally { await k.kaldir(); }
  });
}

test('a quest command that fails on its own page says so once, there', async () => {
  const k = await oyna(1280);
  try {
    k.yanit.accept = hata500;
    await k.ayrac('Karakter');
    await k.tikla('button-accept-quest-q-kuyu');
    await k.dur(40);
    assert.equal((k.gorunen().match(/Görev işlemi kaydedilemedi/g) ?? []).length, 1);
    assert.ok(k.oge('quest-command-error'));
    assert.equal(k.oge('late-quest-message'), null);
  } finally { await k.kaldir(); }
});

test('"Kabul et": a stored unresolved move stops it with the message and no request; a 409 reply shows the recovery line', async () => {
  const k = await oyna(390);
  try {
    await k.ayrac('Karakter');
    sessionStorage.setItem(YEDEK, '{}');
    await k.tikla('button-accept-quest-q-kuyu');
    assert.equal(k.oge('quest-command-outcome')?.textContent, 'Önceki işlem henüz doğrulanamadı. Önce onun sonucunu doğrula; görev komutu bundan sonra gönderilir.');
    assert.ok(!k.istekler.some((i) => /quests/.test(i)));
    sessionStorage.removeItem(YEDEK);
    k.yanit.accept = acik409;
    await k.tikla('button-accept-quest-q-kuyu');
    await k.dur(40);
    assert.match(k.oge('quest-command-outcome')?.textContent ?? '', /^Bu kampanyada sonucu henüz kesinleşmemiş bir hamle var/);
    assert.equal(k.oge('quest-command-error'), null, 'the refusal is not shown as a save error too');
    assert.equal(k.istekler.filter((i) => /quests/.test(i)).length, 1);
  } finally { await k.kaldir(); }
});

// ---- G: from the journal to the accept button ----
test('Günlük: "Karakter sayfasında kabul et" opens Karakter on that offer\'s accept button, for both kinds of offers', async () => {
  for (const gen of [390, 1280]) {
    const k = await oyna(gen);
    try {
      for (const kimlik of ['q-kuyu', 'dyn.peynir']) {
        await k.ayrac('Günlük');
        assert.equal(k.oge(`button-goto-accept-${kimlik}`)?.textContent, 'Karakter sayfasında kabul et');
        await k.tikla(`button-goto-accept-${kimlik}`);
        assert.equal(k.acik(), 'Karakter');
        assert.equal(belge.activeElement?.getAttribute('data-testid'), `button-accept-quest-${kimlik}`);
      }
      assert.ok(!k.istekler.some((i) => /quests/.test(i)), 'the link accepts nothing itself');
    } finally { await k.kaldir(); }
  }
});

// ---- Task 4b, item 1: a command given on Dünya answers where the player can read it ----
const YOLA_CIK = 'button-explore-begin';
const sessiz503 = () => json({ detail: { code: 'ollama_unavailable', message: 'x' } }, 503);
const baygin = { character: { ...durum(1).character, current_hp: 0 }, death_state: { ...durum(1).death_state, status: 'unconscious' } };

for (const [ad, ek, git, dugme] of [
  ['Dünya, an exploration command', {}, [], YOLA_CIK],
  ['Çatışma, a death save', baygin, ['tab-combat'], 'button-death-wait'],
]) {
  const varis = async (gen) => { const k = await oyna(gen, ek); await k.ayrac('Dünya'); for (const t of git) await k.tikla(t); return k; };

  test(`phone, ${ad}: the press opens Hikâye with the narration, and the writing field stays without focus`, async () => {
    const k = await varis(390);
    try {
      await k.sayfada('kitap-ayrac-dunya', dugme); await k.dur(60);
      assert.equal(k.acik(), 'Hikâye');
      assert.match(k.gorunen(), /Yankı: /);
      assert.notEqual(belge.activeElement?.getAttribute('id'), 'player-message');
      assert.equal(k.istekler.filter((i) => i === TUR).length, 1);
    } finally { await k.kaldir(); }
  });

  test(`phone, ${ad}: a failed press shows its notice with the retry button`, async () => {
    const k = await varis(390);
    try {
      k.yanit.turn = sessiz503;
      await k.sayfada('kitap-ayrac-dunya', dugme); await k.dur(60);
      assert.equal(k.acik(), 'Hikâye');
      assert.match(k.gorunen(), /Dünya şu an sessiz/);
      assert.match(k.gorunen(), /Aynı hamleyi yeniden dene/);
    } finally { await k.kaldir(); }
  });

  test(`phone, ${ad}: a refused press shows why and sends nothing`, async () => {
    const k = await varis(390);
    try {
      sessionStorage.setItem(YEDEK, '{}');
      await k.sayfada('kitap-ayrac-dunya', dugme); await k.dur(40);
      assert.equal(k.acik(), 'Hikâye');
      assert.match(k.gorunen(), /Tür yeteneği henüz doğrulanamadı/);
      assert.ok(!k.istekler.includes(TUR));
    } finally { await k.kaldir(); }
  });

  test(`two pages, ${ad}: the press stays on Dünya and the left page shows the notice`, async () => {
    const k = await varis(1280);
    try {
      k.yanit.turn = sessiz503;
      await k.sayfada('kitap-ayrac-dunya', dugme); await k.dur(60);
      assert.equal(k.acik(), 'Dünya');
      assert.match(k.oge('kitap-sol-sayfa').textContent, /Dünya şu an sessiz/);
    } finally { await k.kaldir(); }
  });
}

test('Dünya: an exploration command is closed while an Undo runs (the press would be dropped without a word)', async () => {
  const k = await oyna(1280);
  try {
    await k.ayrac('Karakter'); await k.tikla('button-rest-short'); await k.dur(60);
    await k.ayrac('Dünya');
    const geri = tutulan();
    k.yanit.undo = async () => { await geri.soz; return hata500(); };
    await k.tikla('button-undo-last-turn');
    await k.tikla('button-confirm-undo');
    assert.ok(k.istekler.some((i) => i.endsWith('/undo')));
    assert.ok(kapali(k.oge(YOLA_CIK)));
    geri.birak(); await k.dur(60);
  } finally { await k.kaldir(); }
});

// The server's character with this added: each test starts from the fixture's own character.
const kisi = (ek) => { ekDurum = {}; return { ...durum(1).character, ...ek }; };
const ORK = () => ({ character: kisi({ race: 'Orc', species: 'Orc', species_trait_state: { adrenaline_rush_uses_remaining: 2 } }) });

// ---- Item 7: the rest buttons follow the species card at once ----
for (const [ad, son, yanitla] of [
  ['the server proves it was never applied', 'abandon', (_, yol) => json({ action_id: yol.split('/').at(-2), state: 'not_applied', detail: { code: 'abandoned', not_applied: true } })],
  ['a retry is refused', 'retry', null],
]) {
  test(`two pages: a species action that is stuck closes the rest buttons, and they open when ${ad}`, async () => {
    const k = await oyna(1280, ORK());
    const geldi = async (sekme) => { await k.ayrac(sekme); if (sekme === 'Dünya') await k.tikla('tab-combat'); };
    try {
      k.yanit['species-actions'] = hata500;
      await geldi('Dünya');
      await k.tikla('species-action-adrenaline-rush'); await k.dur(40);
      assert.ok(k.oge('species-action-retry'), 'the action is stuck');
      await geldi('Karakter');
      for (const kimlik of DINLENME) assert.ok(kapali(k.oge(kimlik)), `${kimlik} is closed`);
      assert.match(k.oge('text-rest-blocked')?.textContent ?? '', /^Tür yeteneği henüz doğrulanamadı/);
      await geldi('Dünya');
      if (yanitla) k.yanit[son] = yanitla; else k.yanit['species-actions'] = () => json({ detail: { code: 'campaign_error', message: 'x' } }, 409);
      await k.tikla(`species-action-${son}`); await k.dur(40);
      assert.ok(!k.oge('species-action-retry'), 'settled');
      await geldi('Karakter');
      assert.equal(k.oge('text-rest-blocked')?.textContent ?? '', '');
      for (const kimlik of DINLENME) assert.ok(!kapali(k.oge(kimlik)), `${kimlik} is open`);
    } finally { await k.kaldir(); }
  });
}

// ---- Task 4c: the Hit Dice on Karakter, against a scripted engine that opens and closes its own window ----
const ZAR_YOLU = 'POST /api/game/sessions/oturum/species-actions';
const zarDurumu = (remaining, open, current_hp) => ({ character: kisi({ current_hp, hit_dice: { die: 8, remaining, total: 3, open } }) });
/** One spent die: the engine's reply, after which the state reads `sonra`. */
const zarYaniti = (govde, sonra, [zar, can]) => {
  ekDurum = sonra;
  const kalan = sonra.character.hit_dice.remaining;
  return json({ session_id: 'oturum', action_id: govde.action_id, state: durum(1), result: { action: 'spend_hit_die', message: 'x',
    effects: { dice: [zar], modifier: 1, healing: can, heal_source: 'rest', current_hp: sonra.character.current_hp, remaining: kalan, hit_dice: { die: 8, remaining: kalan, total: 3, can_spend: kalan > 0 } } } });
};
const ZAR_DUGME = 'species-action-spend-hit-die';
const yazi = (k, kimlik) => k.oge(kimlik)?.textContent ?? '';

for (const gen of [390, 1280]) {
  test(`${gen}px: the player spends a Hit Die, sees the roll on Karakter, decides again, and the button goes with the window`, async () => {
    const k = await oyna(gen, zarDurumu(2, true, 3));
    try {
      const govdeler = [];
      const yanitlar = [[zarDurumu(1, true, 8), [4, 5]], [zarDurumu(0, false, 11), [2, 3]]];
      k.yanit['species-actions'] = (govde) => { govdeler.push(govde); return zarYaniti(govde, ...yanitlar.shift()); };
      await k.ayrac('Karakter');
      assert.equal(yazi(k, ZAR_DUGME), 'Can zarı harca · d8 · 2 / 3 zar');
      await k.tikla(ZAR_DUGME); await k.dur(60);
      assert.equal(k.acik(), 'Karakter', 'the result shows here');
      assert.equal(yazi(k, 'species-action-hit-dice-receipt'), 'd8 zarı: 4, Dayanıklılık +1 · 5 can yenilendi · 1 / 3 zar kaldı');
      assert.match(yazi(k, 'text-character-hp'), /8 \/ 12/);
      assert.equal(yazi(k, ZAR_DUGME), 'Can zarı harca · d8 · 1 / 3 zar');
      assert.ok(!kapali(k.oge(ZAR_DUGME)));
      await k.tikla(ZAR_DUGME); await k.dur(60);
      assert.ok(!k.oge(ZAR_DUGME), 'the window is closed');
      assert.equal(yazi(k, 'species-action-hit-dice-receipt'), 'd8 zarı: 2, Dayanıklılık +1 · 3 can yenilendi · 0 / 3 zar kaldı');
      assert.deepEqual(govdeler.map((g) => g.action), ['spend_hit_die', 'spend_hit_die']);
      assert.notEqual(govdeler[0].action_id, govdeler[1].action_id);
      assert.ok(!k.istekler.includes(TUR), 'a spent die is no turn');
      assert.ok(!k.oge('species-action-retry'));
    } finally { await k.kaldir(); }
  });
}

test('while the die rolls the page closes its buttons and says why, without calling the action stuck', async () => {
  const k = await oyna(390, zarDurumu(2, true, 3));
  try {
    const zar = tutulan();
    k.yanit['species-actions'] = async (govde) => { await zar.soz; return zarYaniti(govde, zarDurumu(1, true, 8), [4, 5]); };
    await k.ayrac('Karakter'); await k.tikla(ZAR_DUGME);
    for (const kimlik of [ZAR_DUGME, ...DINLENME]) assert.ok(kapali(k.oge(kimlik)), `${kimlik} is closed`);
    assert.equal(yazi(k, 'text-rest-blocked'), 'Can zarın atılıyor.');
    assert.ok(!k.oge('species-action-retry'));
    await k.tikla(ZAR_DUGME);
    zar.birak(); await k.dur(80);
    assert.equal(k.istekler.filter((i) => i === ZAR_YOLU).length, 1, 'a second press sends nothing');
    for (const kimlik of [ZAR_DUGME, ...DINLENME]) assert.ok(!kapali(k.oge(kimlik)), `${kimlik} is open again`);
    assert.equal(yazi(k, 'text-rest-blocked'), '');
  } finally { await k.kaldir(); }
});

test('phone: a refused spend says so on Karakter, the page reads the state again and the closed offer goes', async () => {
  const k = await oyna(390, zarDurumu(2, true, 3));
  try {
    k.yanit['species-actions'] = () => { ekDurum = zarDurumu(2, false, 3); return json({ detail: { code: 'species_action_unavailable', message: 'x' } }, 409); };
    await k.ayrac('Karakter'); await k.tikla(ZAR_DUGME); await k.dur(80);
    assert.equal(k.acik(), 'Karakter');
    assert.equal(yazi(k, 'species-action-failure'), 'Bu seçim uygulanmadı. Durumunu kontrol edip başka bir seçim yapabilirsin.');
    assert.ok(!k.oge(ZAR_DUGME), 'the server closed the window: the button does not stay');
    assert.ok(!k.oge('species-action-retry'));
    for (const kimlik of DINLENME) assert.ok(!kapali(k.oge(kimlik)), `${kimlik} is open`);
  } finally { await k.kaldir(); }
});

test('a spend without an answer is stuck on Karakter with its ways out; the retry sends the same action once more', async () => {
  const k = await oyna(390, zarDurumu(2, true, 3));
  try {
    const govdeler = [];
    k.yanit['species-actions'] = (govde) => { govdeler.push(govde); return hata500(); };
    await k.ayrac('Karakter'); await k.tikla(ZAR_DUGME); await k.dur(60);
    assert.equal(k.acik(), 'Karakter');
    assert.match(yazi(k, 'species-action-failure'), /Aynı işlemi yeniden dene/);
    assert.equal(yazi(k, 'text-rest-blocked'), 'Can zarının sonucu henüz doğrulanmadı.');
    for (const kimlik of ['species-action-retry', 'species-action-check', 'species-action-abandon']) assert.ok(k.oge(kimlik), kimlik);
    assert.ok(kapali(k.oge(ZAR_DUGME)));
    // Leaving and coming back loses nothing: the stored action is the same one.
    await k.ayrac('Hikâye'); await k.ayrac('Karakter');
    k.yanit['species-actions'] = (govde) => { govdeler.push(govde); return zarYaniti(govde, zarDurumu(1, true, 8), [4, 5]); };
    await k.tikla('species-action-retry'); await k.dur(60);
    assert.equal(govdeler.length, 2);
    assert.deepEqual(govdeler[0], govdeler[1]);
    assert.ok(!k.oge('species-action-retry'));
    assert.match(yazi(k, 'species-action-hit-dice-receipt'), /^d8 zarı: 4/);
    for (const kimlik of DINLENME) assert.ok(!kapali(k.oge(kimlik)), `${kimlik} is open`);
  } finally { await k.kaldir(); }
});

// ---- Part A of Task 6: the receipt outlives a bookmark change, the undo line stays with it, a stuck spend is named ----
test('the spend receipt and the undo line stay when the player leaves Karakter and comes back, and go with the next turn', async () => {
  const k = await oyna(390, zarDurumu(1, true, 3));
  try {
    const asil = k.yanit.turn;
    k.yanit['species-actions'] = (govde) => zarYaniti(govde, zarDurumu(0, false, 8), [4, 5]);
    await k.ayrac('Karakter'); await k.tikla(ZAR_DUGME); await k.dur(60);
    const makbuz = 'd8 zarı: 4, Dayanıklılık +1 · 5 can yenilendi · 0 / 3 zar kaldı';
    assert.equal(yazi(k, 'species-action-hit-dice-receipt'), makbuz);
    assert.ok(!k.oge(ZAR_DUGME), 'the last die is spent');
    assert.equal(yazi(k, 'hit-dice-undo-note'), 'Harcanan zar geri alınamaz; önceki turun Geri Al hakkı da kapanır.', 'the server still refuses Geri Al, so the line stays with the receipt');
    await k.ayrac('Hikâye'); await k.ayrac('Karakter');
    assert.equal(yazi(k, 'species-action-hit-dice-receipt'), makbuz, 'the receipt survives a bookmark change');
    assert.ok(k.oge('hit-dice-undo-note'));
    k.yanit.turn = (govde) => { ekDurum = zarDurumu(0, false, 8); return asil(govde); };
    await k.tikla('button-rest-short'); await k.dur(80);
    await k.ayrac('Karakter');
    assert.ok(!k.oge('hit-dice-controls'), 'the next turn takes the receipt and the line away');
  } finally { await k.kaldir(); }
});

test('the spend receipt belongs to its campaign: another campaign at the same turn shows none, the first shows it again', async () => {
  const makbuz = 'd8 zarı: 4, Dayanıklılık +1 · 5 can yenilendi · 0 / 3 zar kaldı';
  const ilk = await oyna(390, zarDurumu(1, true, 3), 'macera-a');
  try {
    ilk.yanit['species-actions'] = (govde) => zarYaniti(govde, zarDurumu(0, false, 8), [4, 5]);
    await ilk.ayrac('Karakter'); await ilk.tikla(ZAR_DUGME); await ilk.dur(60);
    assert.equal(yazi(ilk, 'species-action-hit-dice-receipt'), makbuz);
  } finally { await ilk.kaldir(); }
  const baska = await oyna(390, zarDurumu(0, false, 8), 'macera-b');
  try {
    await baska.ayrac('Karakter');
    assert.ok(!baska.oge('species-action-hit-dice-receipt'), 'no receipt from another campaign');
    assert.ok(!baska.oge('hit-dice-undo-note'), 'no undo line from another campaign');
  } finally { await baska.kaldir(); }
  const yine = await oyna(390, zarDurumu(0, false, 8), 'macera-a');
  try {
    await yine.ayrac('Karakter');
    assert.equal(yazi(yine, 'species-action-hit-dice-receipt'), makbuz, 'the first campaign still has its receipt');
  } finally { await yine.kaldir(); }
});

test('phone: a stuck Hit Die spend is named on Hikâye and points at Karakter, where its way out is', async () => {
  const k = await oyna(390);
  try {
    await k.ayrac('Karakter');
    sessionStorage.setItem(YEDEK, JSON.stringify({ action: 'spend_hit_die', action_id: 'a-1' }));
    await k.tikla('button-rest-short');
    assert.equal(k.acik(), 'Hikâye');
    assert.match(k.gorunen(), /Can zarının sonucu henüz doğrulanamadı/);
    assert.match(k.gorunen(), /Karakter sayfasında/);
    assert.doesNotMatch(k.gorunen(), /Tür yeteneği/);
    assert.ok(!k.istekler.includes(TUR));
  } finally { await k.kaldir(); }
});

test('two pages: the rest turn brings the offer, and the next turn takes the roll and the offer away', async () => {
  const k = await oyna(1280, zarDurumu(3, false, 3));
  try {
    const asil = k.yanit.turn;
    await k.ayrac('Karakter');
    assert.ok(!k.oge(ZAR_DUGME), 'no rest yet');
    k.yanit.turn = (govde) => { ekDurum = zarDurumu(3, true, 3); return asil(govde); };
    await k.tikla('button-rest-short'); await k.dur(80);
    assert.equal(yazi(k, ZAR_DUGME), 'Can zarı harca · d8 · 3 / 3 zar');
    // The state carries the turn number the server is at; the spend does not move it.
    k.yanit['species-actions'] = (govde) => { const y = zarYaniti(govde, zarDurumu(2, true, 8), [4, 5]); return y; };
    await k.tikla(ZAR_DUGME); await k.dur(60);
    assert.match(yazi(k, 'species-action-hit-dice-receipt'), /^d8 zarı: 4/);
    k.yanit.turn = (govde) => { ekDurum = zarDurumu(2, false, 8); return asil(govde); };
    await k.tikla('button-rest-short'); await k.dur(80);
    assert.ok(!k.oge('hit-dice-controls'), 'the roll belongs to the turn it was made in');
  } finally { await k.kaldir(); }
});

// ---- Item 8: a save error and the way out of an uncertain move stand together ----
test('a failed save leaves the notice with the retry button in place and says its reason beside it', async () => {
  const k = await oyna(1280);
  try {
    const asil = k.yanit.turn;
    const sol = () => k.oge('kitap-sol-sayfa').textContent;
    k.yanit.turn = sessiz503; k.yanit.save = hata500;
    await k.ayrac('Karakter'); await k.tikla('button-rest-short'); await k.dur(60);
    await k.tikla('button-save-campaign'); await k.dur(40);
    assert.ok(k.istekler.some((i) => i.endsWith('/save')));
    assert.match(sol(), /Kayıt tamamlanamadı/);
    assert.match(sol(), /Dünya şu an sessiz/);
    for (const kimlik of ['button-retry-turn', 'button-check-action', 'button-abandon-action']) assert.ok(k.oge(kimlik), kimlik);
    // The next move that goes out ends the old save's reason, as it always did.
    const hamle = tutulan();
    k.yanit.turn = async (govde) => { await hamle.soz; return asil(govde); };
    await k.tikla('button-retry-turn');
    assert.doesNotMatch(sol(), /Kayıt tamamlanamadı/);
    hamle.birak(); await k.dur(80);
    assert.match(sol(), /Yankı: Bir saat kısa dinleniyorum\./);
    assert.doesNotMatch(sol(), /Kayıt tamamlanamadı|Dünya şu an sessiz/);
  } finally { await k.kaldir(); }
});

test('a good save ends the reason of the failed one; a new failure says it again', async () => {
  const k = await oyna(1280);
  try {
    const sol = () => k.gorunen(); // on Hikâye the notices stand after the last entry, on the right page
    k.yanit.save = hata500;
    await k.tikla('button-save-campaign'); await k.dur(40);
    assert.match(sol(), /Kayıt tamamlanamadı/);
    k.yanit.save = () => json({ campaign_id: 'macera', saved: true });
    await k.tikla('button-save-campaign'); await k.dur(40);
    assert.doesNotMatch(sol(), /Kayıt tamamlanamadı/);
    k.yanit.save = hata500;
    await k.tikla('button-save-campaign'); await k.dur(40);
    assert.equal((sol().match(/Kayıt tamamlanamadı/g) ?? []).length, 1);
  } finally { await k.kaldir(); }
});

// ---- A failed state read: the error card keeps Save and the way home ----
test('a failed state read leaves the player Kaydet and Ana ekrana dön beside Tekrar dene', async () => {
  const k = await oyna(1280);
  try {
    k.yanit.state = hata500;
    await k.durumuOku();
    const kart = k.oge('error-session-state');
    assert.ok(kart, 'the error card is up');
    const kartta = (kimlik) => bul(kart, (n) => n.getAttribute('data-testid') === kimlik);
    for (const [kimlik, etiket] of [['button-retry-session-state', 'Tekrar dene'], ['button-save-campaign', 'Kaydet'], ['button-new-session', 'Ana ekrana dön']]) {
      assert.equal(kartta(kimlik)?.textContent.trim(), etiket, kimlik);
      assert.equal(kartta(kimlik).getAttribute('type'), 'button', kimlik);
    }
    k.yanit.save = hata500;
    await k.tikla('button-save-campaign'); await k.dur(40);
    assert.ok(k.istekler.includes('POST /api/game/campaigns/macera/save'));
    assert.match(k.oge('error-session-state').textContent, /Kayıt tamamlanamadı/);
    k.yanit.save = () => json({ campaign_id: 'macera', saved: true });
    await k.tikla('button-save-campaign'); await k.dur(40);
    assert.match(k.oge('error-session-state').textContent, /Kaydedildi/);
    assert.doesNotMatch(k.oge('error-session-state').textContent, /Kayıt tamamlanamadı/);
    // The state comes back: the book is open again and does not repeat the save it already told.
    k.yanit.state = undefined;
    await k.tikla('button-retry-session-state'); await k.dur(40);
    assert.ok(k.oge('kitap-sol-sayfa'), 'the book is open again');
    assert.doesNotMatch(k.kap.textContent, /Kaydedildi/);
    k.yanit.state = hata500;
    await k.durumuOku();
    await k.tikla('button-new-session');
    assert.ok(!k.oge('error-session-state'));
    assert.ok(k.oge('button-continue-session'), 'the home screen is open');
  } finally { await k.kaldir(); }
});

// ---- The phone's save result in the settings sheet ----
test('phone: "Kaydedildi" told in the settings sheet is not told again when the sheet is opened later; an error stays', async () => {
  const k = await oyna(390);
  try {
    const ac = async () => { const d = bul(k.kap, (n) => n.tagName === 'BUTTON' && n.textContent === 'Ayarlar'); assert.ok(d, 'Ayarlar is drawn'); await React.act(async () => { d.click(); await bekle(); }); };
    const sayfa = () => bul(k.kap, (n) => n.getAttribute('role') === 'dialog')?.textContent;
    k.yanit.save = () => json({ campaign_id: 'macera', saved: true });
    await ac(); await k.tikla('button-save-campaign'); await k.dur(40);
    assert.match(sayfa(), /Kaydedildi/);
    await k.tikla('pencere-kapat');
    assert.equal(sayfa(), undefined, 'the sheet is closed');
    await ac();
    assert.match(sayfa(), /Ana ekrana dön/, 'the sheet is open again');
    assert.doesNotMatch(sayfa(), /Kaydedildi/);
    k.yanit.save = hata500;
    await k.tikla('button-save-campaign'); await k.dur(40);
    assert.match(sayfa(), /Kaydedilemedi/);
    await k.tikla('pencere-kapat'); await ac();
    assert.match(sayfa(), /Kaydedilemedi/, 'a failed save waits until the player closes it or tries again');
  } finally { await k.kaldir(); }
});

test('Dünya: the closed row of the optional tools reads as two parts, not as one run-on word', async () => {
  const k = await oyna(1280);
  try {
    await k.ayrac('Dünya');
    const satir = bul(k.oge('world-experimental'), (n) => n.tagName === 'SUMMARY');
    assert.equal(satir.textContent, 'Keşif ve yolculuk · isteğe bağlı araçlar');
  } finally { await k.kaldir(); }
});
