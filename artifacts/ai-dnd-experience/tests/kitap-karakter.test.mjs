// A2.10 (target images 03 and 12): the Karakter bookmark. Head with the health seal, spell-slot candles, the two rest
// buttons under them (K26: nowhere else), six handwritten abilities, people here, open jobs with the accept button,
// then everything else the old panel showed under "Ayrıntılar". Server render for content; a real mount on the
// in-memory document for the accept button and the rest buttons.
import assert from 'node:assert/strict';
import { readFileSync, readdirSync } from 'node:fs';
import path from 'node:path';
import { after, before, test } from 'node:test';
import { bul, hepsi, kurBelge } from './helpers/mini-belge.mjs';

process.env.PORT ||= '4197';
process.env.BASE_PATH ||= '/';
delete process.env.REPL_ID;

const { belge } = kurBelge();
let vite, React, createRoot, render, KitapKarakter, QueryClient, QueryClientProvider;
before(async () => {
  const { createServer } = await import('vite');
  vite = await createServer({ configFile: path.join(process.cwd(), 'vite.config.ts'),
    server: { middlewareMode: true, hmr: false, watch: null }, appType: 'custom', logLevel: 'silent' });
  ({ KitapKarakter } = await vite.ssrLoadModule('/src/pages/game/kitap-karakter.tsx'));
  React = await import('react');
  ({ createRoot } = await import('react-dom/client'));
  render = (await import('react-dom/server')).renderToStaticMarkup;
  ({ QueryClient, QueryClientProvider } = await import('@tanstack/react-query'));
});
after(async () => { await vite?.close(); });

const is = (quest_id, title, ek = {}) => ({ quest_id, title, summary: 's', giver: null, recipient: null, place: null, status: 'active',
  objectives: [], result: null, promised_cp: null, record_kind: 'dynamic', raw_status: 'ACTIVE', ...ek });
// A level 5 Paladin as the API sends one; the numbers of target image 03.
const durum = (ek = {}) => ({
  location: 'han', locations: { han: { id: 'han', name: 'Ay Molası Hanı' } },
  character: { name: 'Drago', race: 'Dragonborn', class: 'Paladin', level: 5, xp: 6500, proficiency_bonus: 3, armor_class: 18,
    max_hp: 49, current_hp: 43, strength: 15, dexterity: 14, constitution: 16, intelligence: 10, wisdom: 13, charisma: 9,
    proficient_skills: ['Athletics'], expertise_skills: [], cantrips: [], spells: [], spell_slots_remaining: {} },
  spellcasting: { cantrips: [], prepared: ['Bless'], slots: { 1: 2, 2: 2 }, slot_maximums: { 1: 4, 2: 2 }, slot_turn: null },
  concentration: null,
  inventory: ['Uzun Kılıç [item_1] (kuşanılmış) (ana el)'], wallet: { total_cp: 55 },
  scene: { id: 's', location_id: 'han', npcs: [{ id: 'npc-k', name: 'Keluvarel', role: 'barmen', appearance: '' }], features: [], referents: [] },
  npcs: [{ id: 'npc-uzak', name: 'Uzaktaki', role: 'çoban', location: 'ova' }], features: [], doors: [],
  quests: [{ quest_id: 'q-eski', title: 'Orman yolu', description: 'd', status: 'accepted', giver_npc_id: null, objectives: [] },
    { quest_id: 'q-bitti', title: 'Biten iş', description: 'd', status: 'completed', giver_npc_id: null, objectives: [] }],
  quest_offers: [{ quest_id: 'q-teklif', title: 'Kuyu temizliği', description: 'd', giver_npc_id: null, objectives: [] }],
  quest_log: { active: [is('dyn.sür', 'Mektup teslimi')], offered: [is('dyn.yeni', 'Peynir evinde paket ayırma', { status: 'offered', promised_cp: 46 })],
    done: [is('dyn.son', 'Kapanan iş', { status: 'done' })], let_go: [], trails: [], rumors: [], active_count: 2 },
  combat: { active: false }, death_state: { status: 'active' },
  ...ek,
});
const buyusuz = (ek = {}) => durum({ spellcasting: null, ...ek });

// gcTime 0: the five-minute cache timers would keep the test process alive.
const oge = (state, ek = {}) => React.createElement(QueryClientProvider, { client: new QueryClient({ defaultOptions: { queries: { gcTime: 0 }, mutations: { retry: false, gcTime: 0 } } }) },
  React.createElement(KitapKarakter, { state, sessionId: 'oturum', campaignId: 'macera', onRest() {}, ...ek }));
const ciz = (state = durum(), ek) => render(oge(state, ek));
const metin = (html) => html.replace(/<[^>]*(>|$)/g, ' ').replace(/\s+/g, ' ');
const yer = (html, kalip) => { const i = html.search(kalip); assert.ok(i >= 0, `${kalip} is on the page`); return i; };
// The block with a test id, up to the next block of the page.
const BLOKLAR = ['karakter-bas', 'karakter-yuvalar', 'rest-controls', 'karakter-nitelikler', 'karakter-yaninda', 'karakter-acik-isler', 'karakter-ayrintilar'];
const blok = (html, kimlik) => {
  const bas = yer(html, new RegExp(`data-testid="${kimlik}"`));
  const sonra = BLOKLAR.map((k) => html.indexOf(`data-testid="${k}"`, bas + 1)).filter((i) => i > bas);
  return html.slice(bas, sonra.length ? Math.min(...sonra) : undefined);
};

test('head: the name, "<race> <class>, <level>. seviye" with the Turkish names, the big seal with the health in handwriting', () => {
  const bas = blok(ciz(), 'karakter-bas');
  assert.match(bas, /<h2[^>]*data-testid="text-character-name"[^>]*>Drago<\/h2>/);
  assert.match(bas, />Ejderdoğan Paladin, 5\. seviye</);
  assert.match(bas, /aria-label="Can mührü: 43 \/ 49 can, 1 çatlak"/);
  assert.match(bas, /kitap-muhur-buyuk/);
  assert.match(bas, /class="kitap-muhur-sayi">43 \/ 49</);
  assert.match(bas, /class="kitap-etiket">can</);
});

test('spell slots: one candle group per slot level, as many candles as the maximum, lit as many as are left, only the level name under it', () => {
  const html = ciz();
  const yuvalar = blok(html, 'karakter-yuvalar');
  assert.match(yuvalar, /<h3[^>]*>Büyü yuvaları<\/h3>/);
  const gruplar = yuvalar.split('class="kitap-yuva"').slice(1);
  assert.equal(gruplar.length, 2);
  const say = (g) => [(g.match(/data-mum="yanan"/g) ?? []).length, (g.match(/data-mum="sonuk"/g) ?? []).length];
  assert.deepEqual(gruplar.map(say), [[2, 2], [2, 0]]);
  assert.deepEqual(gruplar.map((g) => metin(`<i ${g}`).trim()), ['1. seviye', '2. seviye']);
});

test('levels stand in number order and a level without a maximum draws no candle: the slots left are written by hand', () => {
  const spellcasting = { cantrips: [], prepared: [], slots: { 10: 1, 2: 1, 1: 3 }, slot_turn: null };
  const yuvalar = blok(ciz(durum({ spellcasting })), 'karakter-yuvalar');
  assert.doesNotMatch(yuvalar, /data-mum|okunamadı/);
  assert.deepEqual([...yuvalar.matchAll(/class="kitap-el">(\d+)<\/span><span class="kitap-etiket">(\d+)\. seviye/g)].map((m) => [m[2], m[1]]),
    [['1', '3'], ['2', '1'], ['10', '1']]);
});

test('K26: the two rest buttons come right after the candles and before the abilities', () => {
  const html = ciz();
  const sira = BLOKLAR.map((k) => yer(html, new RegExp(`data-testid="${k}"`)));
  assert.deepEqual(sira, [...sira].sort((a, b) => a - b), `order on the page: ${BLOKLAR.join(', ')}`);
  const dinlenme = blok(html, 'rest-controls');
  assert.match(dinlenme, /<button[^>]*data-testid="button-rest-short"[^>]*>Kısa dinlenme<\/button>/);
  assert.match(dinlenme, /<button[^>]*data-testid="button-rest-long"[^>]*>Uzun dinlenme<\/button>/);
});

test('a class without spells has no "Büyü yuvaları" at all; its rest buttons stand directly under the head', () => {
  for (const state of [buyusuz(), durum({ spellcasting: { cantrips: [], prepared: [], slots: {}, slot_maximums: {}, slot_turn: null } })]) {
    const html = ciz(state);
    assert.doesNotMatch(html, /Büyü yuvaları|data-mum|karakter-yuvalar/);
    const arada = html.slice(yer(html, /data-testid="karakter-bas"/), yer(html, /data-testid="rest-controls"/));
    assert.doesNotMatch(arada, /data-testid="(?!karakter-bas|text-character-)[^"]*"/, 'nothing between the head and the rest buttons');
    assert.match(html, /button-rest-short/);
    assert.match(html, /button-rest-long/);
  }
});

// Every way a .tsx file can draw a rest button: the kit's component, its test id, the engine's request kind, or the words on
// the button ("Kısa dinlen · 1 saat", "Uzun dinlenme"); "uzun dinlenmede yenilenir" in a sentence is not a button.
const DINLENME_DUGMESI = /<RestControls\b|button-rest-|['"](?:short|long)_rest['"]|(?:Kısa|Uzun) dinlen(?:me)?(?=\s*[<·{])/g;

test('K26: the rest buttons are drawn in one place of the whole game screen', () => {
  const kok = new URL('../src/', import.meta.url);
  const cizen = readdirSync(kok, { recursive: true }).map((ad) => ad.replaceAll('\\', '/')).filter((ad) => /\.tsx$/.test(ad))
    .flatMap((ad) => (readFileSync(new URL(ad, kok), 'utf8').match(DINLENME_DUGMESI) ?? []).map((iz) => `${ad.split('/').at(-1)}: ${iz}`));
  assert.deepEqual(cizen.sort(), [
    'kitap-karakter.tsx: <RestControls',
    'rest-controls.tsx: Kısa dinlenme', 'rest-controls.tsx: Uzun dinlenme', 'rest-controls.tsx: button-rest-', 'rest-controls.tsx: button-rest-',
  ]);
});

test('K26: the Hit Dice are spent in one place, under the rest buttons, from the engine\'s own offer', () => {
  const kok = new URL('../src/', import.meta.url);
  const harcayan = readdirSync(kok, { recursive: true }).map((ad) => ad.replaceAll('\\', '/')).filter((ad) => /\.tsx$/.test(ad) && /action: ['"]spend_hit_die['"]/.test(readFileSync(new URL(ad, kok), 'utf8')));
  assert.deepEqual(harcayan, ['components/hit-dice-controls.tsx']);
  const html = ciz(zarli());
  const sira = ['button-rest-short', 'button-rest-long', 'hit-dice-controls', 'karakter-nitelikler'].map((k) => yer(html, new RegExp(`data-testid="${k}"`)));
  assert.deepEqual(sira, [...sira].sort((a, b) => a - b));
  assert.doesNotMatch(html.slice(sira[1], sira[2]), /data-testid="(?!button-rest-long)/, 'nothing between the rest buttons and the Hit Dice');
});

// The engine's offer on the character: `open` only while it would take a die.
const zarli = (zar = {}, ek = {}) => durum({ character: { ...durum().character, hit_dice: { die: 10, remaining: 2, total: 5, open: true, ...zar } }, ...ek });
const ZAR = /<button([^>]*)data-testid="species-action-spend-hit-die"[^>]*>(.*?)<\/button>/;

test('Hit Dice: the button names the die and the dice left, and one line says it cannot be undone', () => {
  const html = ciz(zarli());
  const [, nitelik, yazi] = html.match(ZAR);
  assert.equal(metin(yazi), 'Can zarı harca · d10 · 2 / 5 zar');
  assert.doesNotMatch(nitelik, /disabled=""/);
  assert.match(html, /data-testid="hit-dice-undo-note">Harcanan zar geri alınamaz; önceki turun Geri Al hakkı da kapanır\.</);
  assert.match(ciz(zarli(), { restBlocked: 'Hamlen işleniyor.' }).match(ZAR)[1], /disabled=""/, 'closed while no action can go out');
});

test('Hit Dice: nothing is drawn while the window is closed, without dice, or when the server sends no offer', () => {
  for (const state of [durum(), zarli({ open: false }), zarli({ remaining: 0 }), zarli({ open: undefined })]) {
    assert.doesNotMatch(ciz(state), /hit-dice|spend-hit-die|Can zarı/);
  }
});

test('rest buttons: closed with the reason under them while a move is on its way, gone in combat and while down or dead', () => {
  assert.match(ciz(durum(), { restBlocked: 'Hamlen işleniyor.' }), /data-testid="text-rest-blocked">Hamlen işleniyor\.</);
  assert.equal((ciz(durum(), { restBlocked: 'Hamlen işleniyor.' }).match(/<button[^>]*disabled=""[^>]*data-testid="button-rest-/g) ?? []).length, 2);
  assert.equal((ciz().match(/<button[^>]*disabled=""[^>]*data-testid="button-rest-/g) ?? []).length, 0);
  const yarali = durum().character;
  for (const ek of [{ combat: { active: true } }, { character: { ...yarali, current_hp: 0 } }, { death_state: { status: 'dead' } }]) {
    assert.doesNotMatch(ciz(durum(ek)), /button-rest-/);
  }
});

test('six abilities: the score in handwriting, the full Turkish name under it, in the rule order', () => {
  const nitelikler = blok(ciz(), 'karakter-nitelikler');
  const ciftler = [...nitelikler.matchAll(/<dt[^>]*>([^<]+)<\/dt><dd class="kitap-el">(\d+)<\/dd>/g)].map((m) => [m[1], m[2]]);
  assert.deepEqual(ciftler, [['Kuvvet', '15'], ['Çeviklik', '14'], ['Dayanıklılık', '16'], ['Zekâ', '10'], ['Bilgelik', '13'], ['Karizma', '9']]);
});

test('Yanında: the people of the scene with their role, nobody from elsewhere; empty: "Yanında kimse yok"', () => {
  const dolu = blok(ciz(), 'karakter-yaninda');
  assert.match(dolu, /<h3[^>]*>Yanında<\/h3>/);
  assert.deepEqual([...dolu.matchAll(/<li[^>]*>(.*?)<\/li>/g)].map((m) => m[1].replace(/<[^>]+>/g, '')), ['Keluvarel, barmen']);
  assert.doesNotMatch(dolu, /Uzaktaki|kimse yok/);
  const bos = blok(ciz(durum({ scene: { id: 's', location_id: 'han', npcs: [], features: [], referents: [] } })), 'karakter-yaninda');
  assert.match(bos, /class="kitap-etiket">Yanında kimse yok</);
  assert.match(bos, /kitap-cizgili/);
  assert.doesNotMatch(bos, /<li/);
});

test('a person without a role is only the name, no loose comma', () => {
  const html = blok(ciz(durum({ scene: { id: 's', location_id: 'han', npcs: [{ id: 'n', name: 'Tuna', role: '', appearance: '' }], features: [], referents: [] } })), 'karakter-yaninda');
  assert.deepEqual([...html.matchAll(/<li[^>]*>(.*?)<\/li>/g)].map((m) => m[1].replace(/<[^>]+>/g, '')), ['Tuna']);
});

test('Açık işler: the accepted jobs first, then each offer with the margin note and its accept button; finished jobs stay out', () => {
  const isler = blok(ciz(), 'karakter-acik-isler');
  assert.match(isler, /<h3[^>]*>Açık işler<\/h3>/);
  const satirlar = isler.split('<li').slice(1);
  const ad = (s) => /class="kitap-is-adi">([^<]+)</.exec(s)?.[1];
  assert.deepEqual(satirlar.map(ad), ['Orman yolu', 'Mektup teslimi', 'Kuyu temizliği', 'Peynir evinde paket ayırma']);
  // The pay stands before the note when the API gives one (46 copper in the fixture); no pay, no figure.
  const teklif = satirlar.map((s) => [/kitap-kenar-simge[\s\S]*?<span>([^<]+)<\/span>/.exec(s)?.[1], /data-testid="button-accept-quest-([^"]+)"[^>]*>Kabul et</.exec(s)?.[1]]);
  assert.deepEqual(teklif, [[undefined, undefined], [undefined, undefined], ['Henüz kabul etmedin.', 'q-teklif'], ['0 altın 4 gümüş 6 bakır. Henüz kabul etmedin.', 'dyn.yeni']]);
  assert.doesNotMatch(isler, /Biten iş|Kapanan iş|button-cancel/);
});

test('no job and no offer: "Açık iş yok"', () => {
  const bos = blok(ciz(durum({ quests: [], quest_offers: [], quest_log: { active: [], offered: [], done: [], let_go: [], trails: [], rumors: [], active_count: 0 } })), 'karakter-acik-isler');
  assert.match(bos, /class="kitap-etiket">Açık iş yok</);
  assert.doesNotMatch(bos, /<li|<button/);
});

test('Ayrıntılar holds what the old panel showed beside the head: armour, proficiency, hands, XP, purse, skills, identity, spells', () => {
  const html = ciz();
  const ayrinti = blok(html, 'karakter-ayrintilar');
  assert.match(ayrinti, /<h3[^>]*>Ayrıntılar<\/h3>/);
  const yazi = metin(ayrinti);
  for (const kalip of [/Zırh 18/, /Ustalık \+3/, /Ana el Uzun Kılıç/, /İkinci el boş/, /Deneyim/, /Kese: 0 altın 5 gümüş 5 bakır/, /Atletizm/, /Kimlik/, /Hazırlanmış büyüler/, /Kutsama/, /Konsantrasyon/]) {
    assert.match(yazi, kalip);
  }
  assert.equal((html.match(/data-testid="panel-character"/g) ?? []).length, 1);
  assert.equal((html.match(/data-testid="panel-spellcasting"/g) ?? []).length, 1);
});

test('each fact stands once: the slots are the candles, the health the seal, the abilities the handwriting; the old titles are gone', () => {
  const html = ciz();
  assert.doesNotMatch(html, /YOLCU|Yolcu kaydı|ZIRH|USTALIK|Notların/);
  const ayrinti = blok(html, 'karakter-ayrintilar');
  assert.doesNotMatch(ayrinti, /43 \/ 49|Can durumu|spell-slots|Kalan büyü yuvaları|KUV|Yetenekler/);
});

test('headings go down one level at a time, the housed panels included', () => {
  const duzeyler = [...ciz().matchAll(/<h([1-6])\b/g)].map((m) => Number(m[1]));
  assert.equal(duzeyler[0], 2);
  duzeyler.reduce((onceki, d) => { assert.ok(d <= onceki + 1, `h${onceki} is followed by h${d}: ${duzeyler}`); return d; });
  const ayrinti = blok(ciz(), 'karakter-ayrintilar');
  assert.match(ayrinti, /<h4[^>]*>Büyüler<\/h4>/);
  assert.doesNotMatch(ayrinti, /<h2\b/);
});

// ---- the buttons do their work (real mount) ----
async function kur(state, ek) {
  const kap = belge.body.appendChild(belge.createElement('div'));
  const kok = createRoot(kap);
  await React.act(async () => { kok.render(oge(state, ek)); });
  const tikla = async (kimlik) => {
    const dugme = bul(kap, (n) => n.getAttribute('data-testid') === kimlik);
    assert.ok(dugme, `${kimlik} is drawn`);
    await React.act(async () => { dugme.click(); await new Promise((r) => setTimeout(r, 20)); });
  };
  return { kap, tikla, kaldir: async () => { await React.act(async () => kok.unmount()); belge.body.removeChild(kap); } };
}

test('the rest buttons send the phrases the engine reads', async () => {
  const giden = [];
  const k = await kur(buyusuz(), { onRest: (m) => giden.push(m) });
  try {
    await k.tikla('button-rest-short');
    await k.tikla('button-rest-long');
    assert.deepEqual(giden, ['Bir saat kısa dinleniyorum.', '8 saat uyuyarak uzun dinlenme yapıyorum.']);
  } finally { await k.kaldir(); }
});

test('"Kabul et" sends the accept command of that job once and says so; a refused command says it was not saved', async () => {
  const onceki = globalThis.fetch;
  const istekler = [];
  let cevap = () => new Response(JSON.stringify({ state: buyusuz(), outcome: { quest_id: 'dyn.yeni' } }), { status: 200, headers: { 'content-type': 'application/json' } });
  globalThis.fetch = async (adres, ayar) => { istekler.push([ayar?.method, String(adres?.url ?? adres)]); return cevap(); };
  const k = await kur(buyusuz());
  try {
    const { setAuthTokenGetter } = await vite.ssrLoadModule('@workspace/api-client-react/custom-fetch');
    setAuthTokenGetter(() => 'deneme');
    await k.tikla('button-accept-quest-dyn.yeni');
    assert.deepEqual(istekler, [['POST', '/api/game/sessions/oturum/quests/dyn.yeni/accept']]);
    const bildirim = () => hepsi(k.kap, (n) => ['status', 'alert'].includes(n.getAttribute('role'))).map((n) => n.textContent);
    assert.deepEqual(bildirim(), ['Görev kabul edildi.']);
    cevap = () => new Response(JSON.stringify({ detail: { code: 'campaign_error', message: 'x' } }), { status: 500, headers: { 'content-type': 'application/json' } });
    await k.tikla('button-accept-quest-q-teklif');
    assert.ok(bildirim().includes('Görev işlemi kaydedilemedi. Lütfen yeniden dene.'), bildirim().join('|'));
    assert.ok(!bildirim().includes('Görev kabul edildi.'), 'the old success line does not stand beside the error');
  } finally { await k.kaldir(); globalThis.fetch = onceki; }
});

test('source contract: no hand-written colour, no raw select, checkbox or radio in the files of the two pages', () => {
  for (const ad of ['pages/game/kitap-karakter.tsx', 'pages/game/kitap-canta.tsx', 'pages/game/kitap-oyun.css', 'components/rest-controls.tsx', 'components/character-panel.tsx']) {
    const kaynak = readFileSync(new URL(`../src/${ad}`, import.meta.url), 'utf8');
    assert.doesNotMatch(kaynak, /#[0-9a-fA-F]{3,8}\b|rgba?\(|hsla?\(/, `${ad} has no colour code`);
    assert.doesNotMatch(kaynak, /<select|type="(checkbox|radio)"/, `${ad} has no raw control`);
  }
});

test('Part A of Task 6: the Hit Dice answer is kept per campaign scope and is read back only for the same scope', () => {
  const kaynak = readFileSync(new URL('../src/lib/use-species-action.ts', import.meta.url), 'utf8');
  assert.match(kaynak, /const scope = `species:\$\{campaignId \|\| sessionId\}`;/);
  assert.match(kaynak, /lastAnswers\.get\(scope\)/, 'a new page starts from the answer of its own scope');
  assert.match(kaynak, /const feedback = held\?\.scope === scope \? held\.answer : null;/, 'an answer held for another campaign is never shown');
  assert.match(readFileSync(new URL('../src/pages/game/kitap-karakter.tsx', import.meta.url), 'utf8'), /useSpeciesAction\(sessionId, campaignId, true\)/, 'only the Hit Dice remember; the species card keeps its old behaviour');
  const pending = readFileSync(new URL('../src/lib/pending-action.ts', import.meta.url), 'utf8');
  assert.doesNotMatch(pending, /species-trait-controls\.tsx/, 'the owner of the stored action is use-species-action.ts');
});
