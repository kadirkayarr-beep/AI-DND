import assert from 'node:assert/strict';
import { readGameBrowserSource } from './helpers/read-game-browser-source.mjs';
import { before, after, test } from 'node:test';
import path from 'node:path';
import { readFile } from 'node:fs/promises';

process.env.PORT ||= '4179';
process.env.BASE_PATH ||= '/';
delete process.env.REPL_ID;
let vite, render, renderCharacterPanel, renderReveal;
before(async () => {
  const { createServer } = await import('vite');
  vite = await createServer({ configFile: path.join(process.cwd(), 'vite.config.ts'),
    server: { middlewareMode: true }, appType: 'custom', logLevel: 'silent',
    plugins: [{ name: 'test-only-spell-surfaces', enforce: 'pre', transform(code, id) {
      if (id.replaceAll('\\', '/').endsWith('/src/pages/game-browser.tsx')) {
        return code + '\nexport { KitapKarakter as TestKitapKarakter, CharacterReveal as TestCharacterReveal };';
      }
    } }] });
  const { SpellcastingPanel } = await vite.ssrLoadModule('/src/components/spellcasting-panel.tsx');
  const { TestKitapKarakter, TestCharacterReveal } = await vite.ssrLoadModule('/src/pages/game-browser.tsx');
  const React = await import('react');
  const { renderToStaticMarkup } = await import('react-dom/server');
  render = (spellcasting) => renderToStaticMarkup(React.createElement(SpellcastingPanel, { spellcasting }));
  const { QueryClient, QueryClientProvider } = await import('@tanstack/react-query');
  renderCharacterPanel = (state) => renderToStaticMarkup(React.createElement(QueryClientProvider, { client: new QueryClient() },
    React.createElement(TestKitapKarakter, { state, sessionId: 's', campaignId: 'c', onRest() {} })));
  renderReveal = (state) => renderToStaticMarkup(React.createElement(TestCharacterReveal, {
    state, onContinue() {}, onBack() {},
  }));
});
after(async () => { await vite?.close(); });
const supplied = () => ({ cantrips: ['Fire Bolt'], prepared: ['Magic Missile'],
  slots: { '1': 0 }, slot_turn: ['hidden-combat-id', 3, 2] });

test('missing and null legacy projections grant nothing and render no invented state', () => {
  assert.equal(render(undefined), '');
  assert.equal(render(null), '');
});
test('renders exact supplied lists, zero slots and turn values without technical identity', () => {
  const html = render(supplied());
  // Plan part L (decision 15): the Turkish table shows Turkish names; the ids stay English in the state.
  assert.match(html, /Ateş Oku/);
  assert.match(html, /Sihirli Füze/);
  assert.doesNotMatch(html, /Fire Bolt|Magic Missile/);
  assert.match(html, /data-testid="spell-slots-1">0</);
  assert.match(html, /Raunt 3 · Sıra 2/);
  assert.doesNotMatch(html, /hidden-combat-id|Python|API|Qwen|backend/);
});
test('a spell without a Turkish entry shows its original name marked lang="en"', () => {
  const html = render({ ...supplied(), cantrips: ['Zzz Unlisted Spell'] });
  assert.match(html, /<li class="status-pill" lang="en">Zzz Unlisted Spell<\/li>/);
  assert.doesNotMatch(render(supplied()), /lang="en"/);
});
test('empty prepared list stays empty and does not infer from cantrips', () => {
  const value = supplied(); value.prepared = []; value.slot_turn = null;
  const html = render(value);
  assert.match(html, /Hazırlanmış büyü yok/);
  assert.doesNotMatch(html, /Magic Missile|Sihirli Füze|spell-slot-turn/);
});
test('rerenders new authoritative slots without mutation or casting controls', () => {
  const value = supplied(); const before = JSON.stringify(value);
  assert.match(render(value), /spell-slots-1">0</);
  assert.equal(JSON.stringify(value), before);
  const next = { ...value, slots: { '1': 1 } };
  assert.match(render(next), /spell-slots-1">1</);
  assert.doesNotMatch(render(next), /<button|<input|<select/);
});
test('panel has no local state, requests, legality calculation or resource consumption', async () => {
  const source = await readFile('src/components/spellcasting-panel.tsx', 'utf8');
  assert.doesNotMatch(source, /useState|useReducer|localStorage|fetch\(|\.mutate|slots\s*\[.*\]\s*=|CLASS_DEFINITIONS/);
  const page = readGameBrowserSource();
  assert.match(page, /karakter=\{\(hikayeyeGec, gecUyari\) => <KitapKarakter state=\{state\} sessionId=\{sessionId\} campaignId=\{campaignId\} catalog=\{characterCatalogQuery\.data\} decisionScope=\{decisionScope\} conversionBlocked=\{turnSending \|\| undoBusy \|\| Boolean\(blockingMutation\(\)\)\} onCommand=\{\(text, command\) => \{ submitTurn\(text, command, 'do'\); hikayeyeGec\(\); \}\} onRest=\{\(text\) => \{ submitTurn\(text, undefined, 'do'\); hikayeyeGec\(\); \}\} restBlocked=\{restBlocked\} onLateQuestFailure=\{gecUyari\} \/>\}/);
  assert.match(page, /<SpellcastingPanel spellcasting=\{state\.spellcasting\} \/>/);
  assert.doesNotMatch(page, /spellcasting=\{\{|spell_slots_remaining|CLASS_DEFINITIONS|slots\s*\[.*\]\s*=/);
});

function surfaceState(spellcasting) {
  return {
    campaign_time: {
      year: 1492, month: 'Mirtul', day: 12, hour: 18, minute: 40, second: 0,
      day_index: 12, calendar: 'Harptos', local_convention: 'Faerûn',
      time_of_day: 'evening', display: '12 Mirtul 1492 DR', detail: 'Akşam',
    },
    character: {
      name: 'Yolcu', race: 'human', class: 'rogue',
      strength: 10, dexterity: 14, constitution: 12, intelligence: 11, wisdom: 13, charisma: 10,
      proficient_skills: ['Stealth'], expertise_skills: [], level: 1, proficiency_bonus: 2,
      max_hp: 12, current_hp: 12, armor_class: 13, cantrips: [], spells: [],
      spell_slots_remaining: {}, xp: 0,
    },
    spellcasting,
    inventory: ['Kısa kılıç'],
    location: 'han', locations: {}, scene: null, npcs: [], features: [], doors: [], quests: [], quest_offers: [], combat: { active: false },
  };
}

function spellPanels(html) {
  return html.match(/data-testid="panel-spellcasting"/g) ?? [];
}

test('open character panel and reveal each show one supplied spell panel', () => {
  const spells = supplied();
  spells.slots = { '1': 2 };
  spells.slot_maximums = { '1': 2 };
  const state = surfaceState(spells);
  const before = JSON.stringify(state);
  const panel = renderCharacterPanel(state);
  const reveal = renderReveal(state);
  assert.equal(JSON.stringify(state), before);
  for (const html of [panel, reveal]) {
    assert.equal(spellPanels(html).length, 1);
    assert.equal((html.match(/aria-label="Büyüler ve büyü yuvaları"/g) ?? []).length, 1);
    assert.match(html, /Ateş Oku/);
    assert.match(html, /Sihirli Füze/);
    assert.doesNotMatch(html, /Fire Bolt|Magic Missile/);
    assert.match(html, /Raunt 3 · Sıra 2/);
    assert.doesNotMatch(html, /hidden-combat-id/);
    const section = html.slice(html.indexOf('data-testid="panel-spellcasting"'), html.indexOf('</section>', html.indexOf('data-testid="panel-spellcasting"')));
    assert.doesNotMatch(section, /<button|<input|<select/);
  }
  // Task 4: the open panel shows the slots left once, as candles (here 2 lit of 2); the reveal keeps the number list.
  assert.match(reveal, /data-testid="spell-slots-1">2</);
  assert.equal((panel.match(/1\. seviye: kalan yuva 2 \/ 2/g) ?? []).length, 1);
  assert.equal((panel.match(/data-mum="yanan"/g) ?? []).length, 2);
  assert.doesNotMatch(panel, /data-testid="spell-slots/);
  assert.match(panel, /data-testid="panel-character-column"/);
  assert.match(reveal, /data-testid="screen-character-reveal"/);
  assert.equal(state.character.cantrips.length, 0);
  const emptyPanel = renderCharacterPanel(surfaceState(null));
  const emptyReveal = renderReveal(surfaceState(null));
  assert.equal(spellPanels(emptyPanel).length, 0);
  assert.equal(spellPanels(emptyReveal).length, 0);
  assert.match(emptyPanel, /data-testid="panel-character-column"/);
});
// D-065: the held Concentration (`GameState.concentration`, D-073) is a read-only row of the open character panel.
const BLESS = { spell_id: 'Bless', slot_level: 1, started_round: 2, targets: ['player'] };
function concentrationRow(html) {
  const start = html.indexOf('data-testid="spell-concentration-row"');
  return start < 0 ? null : html.slice(start, html.indexOf('</dd>', start));
}

test('D-065: the character panel shows the held Concentration read only, and an undone cast shows none', () => {
  const held = { ...surfaceState(supplied()), concentration: BLESS };
  const before = JSON.stringify(held);
  const panel = renderCharacterPanel(held);
  assert.equal(JSON.stringify(held), before);
  const row = concentrationRow(panel);
  assert.ok(row, 'the held spell has a Concentration row');
  assert.match(row, /Kutsama \(Bless\)/);
  assert.match(row, /1\. seviye yuva/);
  assert.match(row, /Raunt 2/);
  assert.doesNotMatch(row, /player|combat/);
  const section = panel.slice(panel.indexOf('data-testid="panel-spellcasting"'), panel.indexOf('</section>', panel.indexOf('data-testid="panel-spellcasting"')));
  assert.match(section, /Konsantrasyon/);
  assert.doesNotMatch(section, /<button|<input|<select/);
  // The Undo response's state carries `concentration: null` (D-073): the same panel then shows nothing held.
  const undone = renderCharacterPanel({ ...surfaceState(supplied()), concentration: null });
  const emptyRow = concentrationRow(undone);
  assert.ok(emptyRow, 'a caster with nothing held still has the row');
  assert.match(emptyRow, /Yok/);
  assert.doesNotMatch(emptyRow, /Bless|Kutsama/);
  // A state without the field (older fixture) invents nothing.
  assert.equal(concentrationRow(renderCharacterPanel(surfaceState(supplied()))), null);
  assert.equal(concentrationRow(renderReveal({ ...surfaceState(supplied()), concentration: BLESS })), null);
});
