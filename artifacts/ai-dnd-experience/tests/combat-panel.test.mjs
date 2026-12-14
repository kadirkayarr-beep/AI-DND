import assert from 'node:assert/strict';
import { readFile, readdir } from 'node:fs/promises';
import path from 'node:path';
import { after, before, test } from 'node:test';

process.env.PORT ||= '4179';
process.env.BASE_PATH ||= '/';
delete process.env.REPL_ID;

let vite;
let renderCombatPanel;
let renderSkillCheckResult;
let renderQuestJournalSection;
let mergeCombatHistory;
let renderActionEconomy;

before(async () => {
  const { createServer } = await import('vite');
  vite = await createServer({
    configFile: path.join(process.cwd(), 'vite.config.ts'),
    server: { middlewareMode: true },
    appType: 'custom',
    logLevel: 'silent',
  });
  const component = await vite.ssrLoadModule('/src/components/combat-panel.tsx');
  const history = await vite.ssrLoadModule('/src/lib/combat-history.ts');
  const skillResult = await vite.ssrLoadModule('/src/components/skill-check-result.tsx');
  const questJournal = await vite.ssrLoadModule('/src/components/quest-journal-section.tsx');
  const economy = await vite.ssrLoadModule('/src/components/action-economy-panel.tsx');
  const React = await import('react');
  const { renderToStaticMarkup } = await import('react-dom/server');
  const { QueryClient, QueryClientProvider } = await import('@tanstack/react-query');
  mergeCombatHistory = history.mergeCombatHistory;
  renderActionEconomy = (state) => renderToStaticMarkup(React.createElement(economy.ActionEconomyPanel, {
    state, targetId: 'npc-test', sending: false, onCommand: () => {},
  }));
  renderCombatPanel = (state, entries = []) => {
    const queryClient = new QueryClient();
    return renderToStaticMarkup(
      React.createElement(
        QueryClientProvider,
        { client: queryClient },
        React.createElement(component.CombatPanel, { state, entries, sessionId: 'test-session' }),
      ),
    );
  };
  renderSkillCheckResult = (result) => renderToStaticMarkup(
    React.createElement(skillResult.SkillCheckResultCard, { result }),
  );
  renderQuestJournalSection = (props) => renderToStaticMarkup(
    React.createElement(questJournal.QuestJournalSection, props),
  );
});

after(async () => {
  await vite?.close();
});

test('action economy displays server resources without creating rolls or budgets', () => {
  const html = renderActionEconomy(makeState({ combat: {
    active: true, current_actor_id: 'player', action_economy: { actors: { player: {
      base_action_spent: true, additional_actions: [], bonus_action_spent: false,
      bonus_action_available: false, bonus_rules: [], reaction_available: true,
      movement_remaining: 17, speed_ft: 30, ready: null, opportunity: null,
      legal_actions: [{ kind: 'attack', legal: false, reason: 'spent' }],
    } } },
  } }));
  assert.match(html, /Eylem: kullanıldı/);
  assert.match(html, /Bonus eylem: uygun yetenek yok/);
  assert.match(html, /Hareket: 17 fit/);
  assert.match(html, /tetikleyici gerekir/);
  assert.doesNotMatch(html, /d20|İsabet|Iska/);
});

test('economy combat history restores nested server attack results once', () => {
  const event = { event_id: 'economy-server-event', turn_index: 7, result: {
    action: 'action_economy', economy_steps: [{ kind: 'attack', result: {
      action: 'attack', outcome: 'miss', attack_roll: 1, attack_bonus: 3,
      attack_total: 4, target_ac: 15, target_name: 'Gromm', damage: 0,
    } }],
  } };
  const entries = mergeCombatHistory([event, event], []);
  assert.equal(entries.length, 1);
  const html = renderCombatPanel(makeState(), entries);
  assert.match(html, /Iska/);
  assert.match(html, /Doğal 1/);
});

function makeState(overrides = {}) {
  const { combat: combatOverrides = {}, ...stateOverrides } = overrides;
  return {
    character: {
      name: 'Arven',
      current_hp: 12,
      max_hp: 14,
      armor_class: 15,
    },
    player_combat_status: 'active',
    death_state: {
      mode: 'CHECKPOINT_ROLLBACK', status: 'conscious', successes: 0,
      failures: 0, terminal: false, last_death_save: null,
    },
    combat: {
      active: false,
      status: 'ended',
      round: 0,
      initiative_order: [],
      current_turn_index: 0,
      current_actor_id: null,
      turn_owner: null,
      participants: [],
      participant_records: [],
      target_id: null,
      end_reason: null,
      ...combatOverrides,
    },
    npcs: [{
      id: 'npc_bandit',
      name: 'Bandit',
      current_hp: 2,
      max_hp: 12,
      armor_class: 13,
      combat_status: 'active',
    }, {
      id: 'npc_wolf',
      name: 'Wolf',
      current_hp: 8,
      max_hp: 8,
      armor_class: 12,
      combat_status: 'active',
    }],
    ...stateOverrides,
  };
}

test('Aasimar ability controls expose uses and the selected Revelation form', () => {
  const state = makeState();
  state.character.species = 'Aasimar';
  state.character.level = 3;
  state.character.species_trait_state = {
    healing_hands_uses_remaining: 1,
    celestial_revelation_uses_remaining: 1,
    active_celestial_form: null,
    celestial_revelation_turns_remaining: 0,
  };

  const html = renderCombatPanel(state);
  assert.match(html, /data-testid="species-action-healing-hands"/);
  assert.match(html, /Göksel Tecelli biçimi/);
  assert.match(html, /data-testid="species-action-celestial-revelation"/);
});

test('Goliath ancestry controls and combat log render the server species effect', () => {
  const state = makeState();
  state.character.species = 'Goliath';
  state.character.level = 5;
  state.character.giant_ancestry = 'fire';
  state.character.species_trait_state = {
    giant_ancestry_uses_remaining: 1,
    giant_ancestry_armed: false,
    large_form_uses_remaining: 1,
    large_form_turns_remaining: 0,
  };
  const entry = {
    id: 'species-attack',
    turnIndex: 1,
    result: {
      action: 'attack',
      outcome: 'hit',
      success: true,
      damage: 8,
      target_name: 'Target',
      species_effects: [{
        trait: 'fire_giant_ancestry',
        damage: 6,
        damage_type: 'fire',
      }],
    },
  };

  const html = renderCombatPanel(state, [entry]);
  assert.match(html, /data-testid="species-action-arm-giant-ancestry"/);
  assert.match(html, /data-testid="species-action-large-form"/);
  assert.match(html, /Ateş Devi kökeni: 6 ateş hasarı/);
});

test('Orc panel presents Adrenaline Rush and Relentless Endurance state', () => {
  const state = makeState();
  state.character.species = 'Orc';
  state.character.species_trait_state = {
    adrenaline_rush_uses_remaining: 2,
    temporary_hit_points: 0,
    relentless_endurance_available: true,
  };

  const html = renderCombatPanel(state);
  assert.match(html, /data-testid="species-action-adrenaline-rush"/);
  assert.match(html, /Amansız Dayanıklılık/);
});

const combatantRecords = {
  player: {
    id: 'player',
    kind: 'player',
    name: 'Arven',
    current_hp: 12,
    max_hp: 14,
    armor_class: 15,
    status: 'active',
    primary_action_available: true,
  },
  npc_bandit: {
    id: 'npc_bandit',
    kind: 'npc',
    name: 'Bandit',
    current_hp: 2,
    max_hp: 12,
    armor_class: 13,
    status: 'active',
    primary_action_available: true,
  },
  npc_wolf: {
    id: 'npc_wolf',
    kind: 'npc',
    name: 'Wolf',
    current_hp: 8,
    max_hp: 8,
    armor_class: 12,
    status: 'active',
    primary_action_available: true,
  },
};

function activeCombat(overrides = {}) {
  const combat = {
    active: true,
    status: 'active',
    round: 1,
    initiative_order: ['player', 'npc_bandit'],
    current_turn_index: 0,
    current_actor_id: 'player',
    turn_owner: 'player',
    participants: ['player', 'npc_bandit'],
    participant_records: [],
    target_id: 'npc_bandit',
    end_reason: null,
    ...overrides,
  };
  const customRecords = new Map(
    (overrides.participant_records ?? []).map((record) => [record.id, record]),
  );
  combat.turn_owner = combat.current_actor_id;
  combat.participant_records = combat.participants.map((id) => ({
    ...combatantRecords[id],
    ...customRecords.get(id),
    is_current_actor: id === combat.current_actor_id,
  }));
  return combat;
}

const criticalExchange = {
  action: 'attack',
  success: true,
  outcome: 'critical_hit',
  target_id: 'npc_bandit',
  target_name: 'Bandit',
  weapon: 'Longsword',
  attack_roll: 20,
  attack_bonus: 4,
  attack_total: 24,
  target_ac: 13,
  critical: true,
  damage: 7,
  target_hp_before: 9,
  target_hp_after: 2,
  target_status: 'active',
  combat_started: true,
  combat_ended: false,
  enemy_actions: [
    {
      action: 'enemy_attack',
      actor: 'npc_bandit',
      actor_name: 'Bandit',
      success: false,
      outcome: 'miss',
      target_id: 'player',
      target_name: 'Arven',
      weapon: 'Dagger',
      attack_roll: 1,
      attack_bonus: 2,
      attack_total: 3,
      target_ac: 15,
      critical: false,
      damage: 0,
      target_hp_before: 12,
      target_hp_after: 12,
      target_status: 'active',
    },
    {
      action: 'enemy_attack',
      actor: 'npc_wolf',
      actor_name: 'Wolf',
      success: true,
      outcome: 'hit',
      target_id: 'player',
      target_name: 'Arven',
      weapon: 'Bite',
      attack_roll: 15,
      attack_bonus: 3,
      attack_total: 18,
      target_ac: 15,
      critical: false,
      damage: 4,
      target_hp_before: 12,
      target_hp_after: 8,
      target_status: 'active',
    },
  ],
  enemy_action: {
    action: 'enemy_attack',
    success: false,
    outcome: 'miss',
    target_id: 'player',
    target_name: 'Arven',
    weapon: 'Dagger',
    attack_roll: 1,
    attack_bonus: 2,
    attack_total: 3,
    target_ac: 15,
    critical: false,
    damage: 0,
    target_hp_before: 12,
    target_hp_after: 12,
    target_status: 'active',
  },
};

test('inactive combat renders without invented round, target, or roll data', () => {
  const html = renderCombatPanel(makeState());

  assert.match(html, /data-testid="combat-idle-state"/);
  assert.match(html, /Çatışma yok/);
  assert.doesNotMatch(html, /data-testid="combat-round"/);
  assert.doesNotMatch(html, /data-testid="combat-opponent"/);
  assert.doesNotMatch(html, /data-testid="combat-entry-/);
});

// D-282 (Kadir, 2026-11-16): the difficulty row names the label and the number; the DC shows nowhere else on the card.
const withoutDifficultyRow = (html) => html.replace(/<div><dt>Zorluk<\/dt><dd>[^<]*<\/dd><\/div>/, '');
test('skill result cards render canonical values and the DC only in the difficulty row', () => {
  const cases = [
    ['Persuasion', 'charisma'],
    ['Deception', 'charisma'],
    ['Acrobatics', 'dexterity'],
    ['Survival', 'wisdom'],
  ];

  for (const [skill, ability] of cases) {
    const result = {
      skill,
      ability,
      d20: 12,
      proficient: false,
      ability_modifier: 1,
      proficiency_modifier: 0,
      total_modifier: 1,
      total: 13,
      difficulty: 'medium',
      dc: 15,
      outcome: 'failure',
    };
    const html = renderSkillCheckResult(result);

    assert.match(html, /data-testid="skill-check-result"/);
    assert.match(html, /zar kontrolü/i, 'the card should have a named disclosure control');
    const abilityLabels = { strength: 'KUV', dexterity: 'ÇEV', constitution: 'DAY', intelligence: 'ZEK', wisdom: 'BİL', charisma: 'KAR' };
    assert.ok(html.includes(`<dt>Yetenek · ${abilityLabels[ability]}</dt>`));
    assert.ok(html.includes('<dt>Yeterlilik bonusu</dt>'));
    assert.ok(html.includes('<dt>Toplam</dt>'));
    assert.ok(html.includes('>13<'));
    assert.ok(html.includes('Orta'));
    // Task 3: the card is the panel a margin dice note opens (zar-notu.test.mjs: a button with aria-expanded), not a <details>.
    assert.ok(!html.includes('<details'));
    assert.ok(!html.includes('<summary'));
    assert.match(html, /role="group" aria-label="[^"]+ zar kontrolü"/);
    assert.ok(html.includes('<dt>Zorluk</dt><dd>Orta, DC 15</dd>'));
    assert.ok(!withoutDifficultyRow(html).includes('DC'));
    assert.ok(!html.includes('<dt>PROF</dt>'));
    assert.ok(!html.includes('<dt>TOTAL</dt>'));
    assert.ok(!html.includes('<dt>STR</dt>'));
  }
});

test('advantage rolls and explicit modes are shown faithfully; missing values and criticals are not invented', () => {
  const html = renderSkillCheckResult({
    skill: 'Stealth',
    ability: 'dexterity',
    d20: 17,
    d20_rolls: [4, 17],
    advantage: true,
    disadvantage: true,
    proficient: true,
    expertise: true,
    ability_modifier: 2,
    proficiency_modifier: 3,
    total_modifier: 5,
    total: 22,
    difficulty: 'hard',
    dc: 27,
    outcome: 'success',
    critical: true,
  });

  assert.match(html, /Başarılı/);
  assert.match(html, /Atılan zarlar/);
  assert.match(html, />4</);
  assert.match(html, />17</);
  assert.match(html, /Avantaj · Dezavantaj|Avantaj.*Dezavantaj/);
  assert.match(html, /Uzmanlık/);
  assert.match(html, /Zor/);
  assert.ok(html.includes('<dt>Zorluk</dt><dd>Zor, DC 27</dd>'));
  assert.doesNotMatch(withoutDifficultyRow(html), /DC|27|kritik/i);

  const incomplete = renderSkillCheckResult({
    skill: 'Stealth',
    ability: 'dexterity',
    proficient: false,
    difficulty: 'medium',
    outcome: 'failure',
  });
  assert.match(incomplete, /Başarısız/);
  assert.match(incomplete, /Orta/);
  assert.doesNotMatch(incomplete, />0</);
  assert.doesNotMatch(incomplete, /DC/);
});

test('active panel displays only canonical HP, AC, round, target, and initiative order', () => {
  const state = makeState({
    combat: activeCombat({
      round: 2,
      initiative_order: ['npc_bandit', 'player'],
      current_turn_index: 0,
      current_actor_id: 'npc_bandit',
      participants: ['player', 'npc_bandit'],
      target_id: 'npc_bandit',
    }),
  });
  const html = renderCombatPanel(state);

  assert.match(html, /data-testid="combat-player-hp"[^>]*>[\s\S]*?12 \/ 14/);
  assert.match(html, /data-testid="combat-player-ac"[^>]*>[\s\S]*?15/);
  assert.match(html, /data-testid="combat-opponent-npc_bandit-name">Bandit/);
  assert.match(html, /data-testid="combat-opponent-npc_bandit-hp"[^>]*>[\s\S]*?2 \/ 12/);
  assert.match(html, /data-testid="combat-opponent-npc_bandit-ac"[^>]*>[\s\S]*?13/);
  assert.match(html, /data-testid="combat-round">Tur 2/);
  assert.match(html, /data-testid="combat-initiative-0"[^>]*>[\s\S]*?Bandit/);
  assert.match(html, /data-testid="combat-initiative-1"[^>]*>[\s\S]*?Arven/);
  assert.match(html, /Sıra: Bandit/);
  assert.doesNotMatch(html, /Sıra indeksi/);
  assert.doesNotMatch(html, /Atış toplamı: \d+/);
});

test('structured critical and multi-enemy results show returned rolls, modifiers, and damage', () => {
  const state = makeState({
    combat: activeCombat({
      round: 1,
      initiative_order: ['player', 'npc_bandit', 'npc_wolf'],
      current_turn_index: 0,
      participants: ['player', 'npc_bandit', 'npc_wolf'],
      target_id: 'npc_bandit',
    }),
  });
  const html = renderCombatPanel(state, [{ id: '6', turnIndex: 6, result: criticalExchange }]);

  assert.match(html, /data-testid="combat-entry-6-roll">[\s\S]*?<strong>20<\/strong>/);
  assert.match(html, /data-testid="combat-entry-6-bonus">[\s\S]*?<strong>4<\/strong>/);
  assert.match(html, /data-testid="combat-entry-6-total">[\s\S]*?<strong>24<\/strong>/);
  assert.match(html, /data-testid="combat-entry-6-target-ac">[\s\S]*?<strong>13<\/strong>/);
  assert.match(html, /Kritik/);
  assert.match(html, /İsabet/);
  assert.match(html, /Doğal 20/);
  assert.match(html, /data-testid="combat-entry-6-damage"[^>]*>[\s\S]*?7/);
  assert.match(html, /data-testid="combat-entry-6-enemy-0-enemy-roll">[\s\S]*?<strong>1<\/strong>/);
  assert.match(html, /data-testid="combat-entry-6-enemy-0-enemy-total">[\s\S]*?<strong>3<\/strong>/);
  assert.match(html, /data-testid="combat-entry-6-enemy-1-enemy-roll">[\s\S]*?<strong>15<\/strong>/);
  assert.match(html, /data-testid="combat-entry-6-enemy-1-enemy-total">[\s\S]*?<strong>18<\/strong>/);
  assert.match(html, /Bandit/);
  assert.match(html, /Wolf/);
  assert.match(html, /Iska/);
  assert.match(html, /Doğal 1/);
  assert.match(html, /data-testid="combat-entry-6-enemy-1-enemy-damage"[^>]*>[\s\S]*?4/);
  assert.match(html, /data-testid="combat-log-entry-6-started"/);
  assert.doesNotMatch(html, /critical_hit/);
});

test('ended state follows Python result while active canonical state takes precedence', () => {
  const endedEntry = {
    id: '7',
    turnIndex: 7,
    result: {
      ...criticalExchange,
      combat_started: false,
      combat_ended: true,
      end_reason: 'target_defeated',
    },
  };
  const endedHtml = renderCombatPanel(makeState(), [endedEntry]);
  assert.match(endedHtml, /data-testid="combat-ended-state"/);
  assert.match(endedHtml, /Rakip etkisiz hale getirildi/);
  assert.match(endedHtml, /data-testid="combat-log-entry-7-ended"/);

  const activeHtml = renderCombatPanel(makeState({
    combat: activeCombat({
      round: 3,
      initiative_order: ['player', 'npc_bandit'],
      current_turn_index: 0,
      target_id: 'npc_bandit',
    }),
  }), [endedEntry]);
  assert.match(activeHtml, /data-testid="combat-player"/);
  assert.doesNotMatch(activeHtml, /data-testid="combat-ended-state"/);
});

test('resumed combat history renders returned cards once per stable event ID', () => {
  const event = {
    event_id: '00000000-0000-4000-8000-000000000006',
    turn_index: 6,
    result: criticalExchange,
  };
  const restored = mergeCombatHistory([event, event, null, {
    event_id: '',
    turn_index: 7,
    result: criticalExchange,
  }]);
  const html = renderCombatPanel(makeState(), restored);

  assert.equal(restored.length, 1);
  assert.equal(restored[0].id, event.event_id);
  assert.match(html, /data-testid="combat-log-entry-00000000-0000-4000-8000-000000000006"/);
  assert.match(html, /data-testid="combat-entry-00000000-0000-4000-8000-000000000006-roll">[\s\S]*?<strong>20<\/strong>/);

  const appended = mergeCombatHistory([event], restored);
  assert.equal(appended.length, 1);
  assert.equal(appended[0].turnIndex, 6);
});

test('D-140: an undone combat row keeps its evidence and is marked undone, like its story turn', () => {
  const standing = { event_id: '00000000-0000-4000-8000-000000000007', turn_index: 7, result: criticalExchange };
  const undone = { event_id: '00000000-0000-4000-8000-000000000008', turn_index: 8, result: criticalExchange, undone: true };
  const restored = mergeCombatHistory([standing, undone, { ...standing, event_id: '00000000-0000-4000-8000-000000000009', undone: 'yes' }]);
  assert.deepEqual(restored.map((entry) => entry.undone ?? false), [false, true, false], 'only a literal true marks a row');
  assert.equal(mergeCombatHistory([], restored)[1].undone, true, 'a local merge keeps the server mark');
  const html = renderCombatPanel(makeState(), restored);
  assert.match(html, /class="combat-entry transcript-undone" data-testid="combat-log-entry-00000000-0000-4000-8000-000000000008"/);
  assert.match(html, /data-testid="combat-log-entry-00000000-0000-4000-8000-000000000008-undone">Geri alındı</);
  assert.doesNotMatch(html, /combat-log-entry-00000000-0000-4000-8000-000000000007-undone/);
  assert.match(html, /class="combat-entry" data-testid="combat-log-entry-00000000-0000-4000-8000-000000000007"/);
  assert.match(html, /data-testid="combat-entry-00000000-0000-4000-8000-000000000008-roll">[\s\S]*?<strong>20<\/strong>/, 'the roll is still shown');
});

test('result animation is brief and disabled for reduced motion', async () => {
  const css = await readFile(
    path.join(process.cwd(), 'src/components/combat-panel.css'),
    'utf8',
  );
  assert.match(css, /@keyframes combat-result-reveal/);
  assert.match(css, /@media \(prefers-reduced-motion: reduce\)/);
  assert.match(css, /\.combat-result-die \{ animation: none; \}/);
});

test('quest journal remains empty and shows no commands without server offers', () => {
  const html = renderQuestJournalSection({
    quests: [],
    offers: [],
    knownNpcs: [],
    onCancel() {},
    cancelPending: false,
    hasError: false,
  });

  assert.match(html, /data-testid="empty-journal-quests"/);
  assert.doesNotMatch(html, /button-accept-quest-/);
  assert.doesNotMatch(html, /button-cancel-quest-/);
});

test('quest offers render server-owned giver, objectives and the decline command; the accept command stands on the Karakter page', () => {
  const html = renderQuestJournalSection({
    quests: [],
    offers: [{
      quest_id: 'quest.forest',
      title: 'The Forest Path',
      description: 'Reach the forest.',
      giver_npc_id: 'npc_mira',
      objectives: [{
        objective_id: 'visit-forest',
        description: 'Visit the forest twice.',
        kind: 'visit_location',
        target: 'forest',
        required_count: 2,
      }],
    }],
    knownNpcs: [{ npc_id: 'npc_mira', name: 'Mira' }],
    onCancel() {},
    cancelPending: false,
    hasError: false,
  });

  assert.match(html, /The Forest Path/);
  assert.match(html, /Reach the forest/);
  assert.match(html, /Görevi veren: Mira/);
  assert.match(html, /Visit the forest twice/);
  assert.doesNotMatch(html, /visit_location/);
  assert.doesNotMatch(html, /button-accept-quest-|Kabul et/, 'one accept button on screen: kitap-karakter.test.mjs');
  assert.match(html, /<button[^>]*data-testid="button-goto-accept-quest\.forest"[^>]*>Karakter sayfasında kabul et<\/button>/);
  assert.match(html, /data-testid="button-cancel-quest-quest\.forest"/);
  assert.equal((html.match(/data-quest-id="quest\.forest"/g) ?? []).length, 1);
});

test('accepted quest progress and cancellation use canonical returned state', () => {
  const html = renderQuestJournalSection({
    quests: [{
      quest_id: 'quest.forest',
      title: 'The Forest Path',
      description: 'Reach the forest.',
      status: 'accepted',
      giver_npc_id: 'npc_mira',
      objectives: [{
        objective_id: 'visit-forest',
        description: 'Visit the forest twice.',
        status: 'active',
        progress: 1,
        required_count: 2,
      }],
    }],
    offers: [],
    knownNpcs: [{ npc_id: 'npc_mira', name: 'Mira' }],
    onCancel() {},
    cancelPending: false,
    hasError: false,
    commandNotice: 'Görev kabul edildi.',
  });

  assert.match(html, /Sürüyor/);
  assert.match(html, /Visit the forest twice/);
  assert.doesNotMatch(html, /1\/2/);
  assert.match(html, /data-testid="quest-command-outcome"/);
  assert.match(html, /Görev kabul edildi/);
  assert.match(html, /data-testid="button-cancel-accepted-quest-quest\.forest"/);
  assert.match(html, /Görevi iptal et/);
});

test('campaign adventures show rumor, clue, and outcome labels without internal ids', () => {
  const html = renderQuestJournalSection({
    quests: [],
    offers: [],
    knownNpcs: [],
    onCancel() {},
    cancelPending: false,
    hasError: false,
    adventures: {
      rumors: [
        { label: 'Söylenti', text: 'Depoda bir ses duyulmuş.' },
        { label: 'İpucu', text: 'Bir iz bul.' },
      ],
      active: [{ title: 'Kayıp kişi', summary: 'Bir muhafız kayıp.', objectives: ['Söylentiyi dinle'] }],
      completed: [{ title: 'Kayıp kişi', summary: 'Ulaşıldı.', label: 'Doğrulandı', objectives: [] }],
      failed: [{ title: 'Eski iz', summary: 'Süre doldu.', objectives: [] }],
      timeline: ['Marek kayıp muhafız hakkında konuştu.'],
      affordances: ['İz ara'],
    },
  });
  assert.match(html, /Söylenti/);
  assert.match(html, /İpucu/);
  assert.match(html, /Depoda bir ses duyulmuş/);
  assert.match(html, /Söylentiyi dinle/);
  assert.match(html, /Doğrulandı/);
  assert.match(html, /Sonuçsuz/);
  assert.doesNotMatch(html, /MISSING_PERSON|template_version|objective_id|opportunity:/);
});
test('combat event terms are Turkish with original names on hover', () => {
  const event = { event_id: 'hover-economy', turn_index: 1, result: { action: 'action_economy', economy_steps: [{kind:'dash', resource:'bonus',movement_added_ft:30},{kind:'move',distance_ft:5,movement_cost_ft:5},{kind:'ready'},{kind:'react'},{kind:'decline_reaction'},{kind:'continue_attack'}] } };
  const html = renderCombatPanel(makeState(), mergeCombatHistory([event], []));
  for (const title of ['Dash / Bonus Action / feet','feet','Ready / Action','Ready / Reaction','Reaction','Attack / Action']) assert.ok(html.includes(`title="${title}"`), title);
});

test('D-147: a spell step is not logged as an attack, and a fight a spell ended reads as ended', () => {
  const event = { event_id: 'd147-spell', turn_index: 4, result: {
    action: 'action_economy', combat_id: 'combat-d147', economy_steps: [
      { kind: 'magic', result: { spell_id: 'Cure Wounds', target_id: 'player', healing: 7, heal_source: 'spell' } },
      { kind: 'end_concentration', result: { spell_id: 'Bless' } },
      { kind: 'dodge' },
      { kind: 'second_wind', result: { healing: 5 } },
    ],
  } };
  const entries = mergeCombatHistory([event], []);
  const ended = renderCombatPanel(makeState({ combat: { combat_id: 'combat-d147', end_reason: 'target_defeated' } }), entries);
  assert.ok(!ended.includes(`${'Saldırı'} Eylem çözüldü`), 'no attack label on a non-attack step');
  assert.ok(!ended.includes('title="Attack / Action"'), 'no attack hover on a non-attack step');
  assert.match(ended, /Büyü · Yara İyileştirme \(Cure Wounds\) · \+7 can/);
  assert.match(ended, /data-testid="combat-status"[^>]*>(?:<[^>]+>)*Sona erdi/);
  assert.match(ended, /data-testid="combat-end-reason">Rakip etkisiz hale getirildi/);

  const otherFight = renderCombatPanel(makeState({ combat: { combat_id: 'combat-later', end_reason: 'target_defeated' } }), entries);
  assert.match(otherFight, /data-testid="combat-status"[^>]*>(?:<[^>]+>)*Pasif/);

  const attack = renderCombatPanel(makeState(), mergeCombatHistory([{ event_id: 'd147-attack', turn_index: 5, result: {
    action: 'action_economy', economy_steps: [{ kind: 'attack', result: { action: 'attack', outcome: 'miss', target_name: 'Gromm' } }],
  } }], []));
  assert.ok(attack.includes('Saldırı Eylem çözüldü'), 'an attack step keeps its label');
});

// Every reason the engine closes a fight with, read from its source, so a new one without a Turkish line fails here.
test('a fight names why it ended in Turkish for every reason the engine has, and never prints a raw id', async () => {
  const root = process.env.AI_DND_SERVER_ROOT || path.resolve('../../ai-dnd');
  const files = ['combat_lifecycle.py', 'monster_combat.py', ...(await readdir(path.join(root, 'game_parts'))).filter((name) => name.endsWith('.py')).map((name) => `game_parts/${name}`)];
  const reasons = new Set();
  for (const file of files) {
    const source = await readFile(path.join(root, file), 'utf8');
    for (const m of source.matchAll(/end_combat\((?:reason=)?"([a-z_]+)"|end_reason(?:"\])?\s*=\s*"([a-z_]+)"/g)) reasons.add(m[1] ?? m[2]);
    for (const line of source.matchAll(/^ *reason = "[a-z_]+" if .*$/gm)) {
      if (line[0].includes('"target_defeated"')) for (const m of line[0].matchAll(/"([a-z_]+)"/g)) reasons.add(m[1]);
    }
  }
  for (const known of ['player_fled', 'stood_down', 'location_changed', 'parley_accepted', 'opponents_relocated', 'participants_left', 'player_dead', 'player_stable', 'target_defeated', 'combat_ended']) {
    assert.ok(reasons.has(known), `${known} was read from the engine`);
  }
  const draw = (reason) => renderCombatPanel(makeState({ combat: { combat_id: 'combat-r', end_reason: reason } }), mergeCombatHistory([
    { event_id: 'r-1', turn_index: 3, result: { action: 'attack', outcome: 'hit', combat_id: 'combat-r', combat_ended: true, end_reason: reason } }], []));
  const said = new Map();
  for (const reason of reasons) {
    const html = draw(reason);
    const label = html.match(/data-testid="combat-end-reason">([^<]*)</)?.[1];
    assert.ok(label && !label.includes('_'), `${reason}: ${label}`);
    assert.ok(!html.includes(reason), `${reason} shows raw`);
    assert.ok(html.includes(`<strong>${label}</strong>`), `${reason}: the log line says the same`);
    said.set(label, reason);
  }
  assert.equal(said.size, reasons.size, 'each reason has its own line');
  const unknown = draw('some_new_reason');
  assert.ok(!unknown.includes('some_new_reason'));
  assert.ok(!unknown.includes('combat-end-reason') && !unknown.includes('<strong></strong>'), 'no empty line either');
  assert.match(unknown, /Çatışma sona erdi/);
});

test('a spell names itself in Turkish in the log, with the kind of roll it made', () => {
  const cast = (fields) => renderCombatPanel(makeState(), [{ id: 'b1', turnIndex: 2, result: { action: 'cast', outcome: 'hit', ...fields } }])
    .match(/data-testid="combat-entry-b1-spell">([\s\S]*?)<\/div>/)?.[1].replace(/<!-- -->/g, '');
  assert.equal(cast({ spell: 'Sacred Flame', attack_or_save: 'save', slot_spent: false }), 'Kutsal Alev (Sacred Flame) · kurtarma zarı · yuva harcanmadı');
  assert.equal(cast({ spell: 'Fire Bolt', attack_or_save: 'attack' }), 'Ateş Oku (Fire Bolt) · büyü saldırısı');
  assert.equal(cast({ spell: 'Fire Bolt', attack_or_save: 'some_new_kind' }), 'Ateş Oku (Fire Bolt)');
});

// D-065 (D-052's event line): the enemy hit's `concentration_check` (the engine's own save) is shown on its card.
test('D-065: an enemy hit shows the Concentration save it caused, on both log paths, without inventing one', () => {
  const hit = (check) => ({ action: 'enemy_attack', actor: 'npc_bandit', actor_name: 'Bandit', success: true, outcome: 'hit',
    target_id: 'player', target_name: 'Arven', attack_roll: 15, attack_bonus: 3, attack_total: 18, target_ac: 13, damage: 6,
    ...(check === undefined ? {} : { concentration_check: check }) });
  const broken = { spell_id: 'Bless', kept: false, dc: 10, roll: 4, total: 6 };
  const freeText = renderCombatPanel(makeState(), [{ id: 'c1', turnIndex: 1, result: { ...criticalExchange, enemy_actions: [hit(broken)] } }]);
  assert.match(freeText, /data-testid="combat-entry-c1-enemy-0-enemy-concentration"[^>]*>[^<]*Konsantrasyon bozuldu · Kutsama \(Bless\) · Kurtarma 6 \/ DC 10</);

  const kept = { spell_id: 'Bless', kept: true, dc: 10, roll: 9, total: 12, bless_roll: 3 };
  const economy = renderCombatPanel(makeState(), mergeCombatHistory([{ event_id: 'd065-turn', turn_index: 2, result: {
    action: 'action_economy', economy_steps: [{ kind: 'end_turn', enemy_actions: [hit(kept)] }],
  } }], []));
  assert.match(economy, /data-testid="combat-entry-d065-turn-0-0-enemy-concentration"[^>]*>[^<]*Konsantrasyon korundu · Kutsama \(Bless\) · Kurtarma 12 \/ DC 10 · Kutsama zarı \+3</);

  const downed = renderCombatPanel(makeState(), [{ id: 'c3', turnIndex: 3, result: { ...criticalExchange,
    enemy_actions: [hit({ spell_id: 'Bless', kept: false, reason: 'incapacitated' })] } }]);
  assert.match(downed, /data-testid="combat-entry-c3-enemy-0-enemy-concentration"[^>]*>[^<]*Konsantrasyon bitti · Kutsama \(Bless\) · bilincini yitirdin</);
  assert.doesNotMatch(downed, /Kurtarma undefined|DC undefined|incapacitated/);

  const none = renderCombatPanel(makeState(), [{ id: 'c4', turnIndex: 4, result: { ...criticalExchange, enemy_actions: [hit(undefined), hit(null)] } }]);
  assert.doesNotMatch(none, /-concentration"|Konsantrasyon/);
});

// Task 5: every roll the engine made is on the card: both d20s, the damage dice, the saving throw, the initiative counts.
test('Task 5: advantage and disadvantage show both d20s with the kept one marked', () => {
  const swing = (mode, rolls, kept) => ({ action: 'attack', success: true, outcome: 'hit', target_name: 'Bandit',
    attack_roll: kept, attack_rolls: rolls, attack_roll_mode: mode, attack_bonus: 5, attack_total: kept + 5, target_ac: 12 });
  const advantage = renderCombatPanel(makeState(), [{ id: 'a1', turnIndex: 1, result: swing('advantage', [4, 15], 15) }]);
  assert.match(advantage, /data-testid="combat-entry-a1-d20s"[^>]*>Avantaj:/);
  assert.match(advantage, /<span>d20 4<\/span>/);
  assert.match(advantage, /<strong class="combat-d20-kept" data-kept="true">d20 15<span class="sr-only"> \(tutulan\)<\/span><\/strong>/);
  assert.doesNotMatch(advantage, /d20 4<span class="sr-only">/);
  assert.doesNotMatch(advantage, /data-kept="true">d20 4</);
  const disadvantage = renderCombatPanel(makeState(), [{ id: 'a2', turnIndex: 2, result: swing('disadvantage', [15, 4], 4) }]);
  assert.match(disadvantage, /data-testid="combat-entry-a2-d20s"[^>]*>Dezavantaj:/);
  assert.match(disadvantage, /data-kept="true">d20 4</);
  const normal = renderCombatPanel(makeState(), [{ id: 'a3', turnIndex: 3, result: swing('normal', [12], 12) }]);
  assert.doesNotMatch(normal, /-d20s"|Avantaj|Dezavantaj/);
});

test('Task 5: damage shows its dice and modifier, and a critical says the dice were doubled', () => {
  const hit = { action: 'attack', success: true, outcome: 'hit', target_name: 'Bandit', attack_roll: 15, attack_bonus: 5,
    attack_total: 20, target_ac: 12, critical: false, damage: 12, damage_rolls: [4, 5], damage_modifier: 3 };
  const plain = renderCombatPanel(makeState(), [{ id: 'd1', turnIndex: 1, result: hit }]);
  assert.match(plain, /data-testid="combat-entry-d1-damage-dice"[^>]*>4 \+ 5, \+3 = 12/);
  assert.doesNotMatch(plain, /Kritik: zarlar/);
  const critical = renderCombatPanel(makeState(), [{ id: 'd2', turnIndex: 2, result: { ...hit, outcome: 'critical_hit',
    critical: true, damage: 17, damage_rolls: [4, 5, 2, 3] , damage_modifier: 3 } }]);
  assert.match(critical, /4 \+ 5 \+ 2 \+ 3, \+3 = 17 · Kritik: zarlar iki katına çıktı/);
  const negative = renderCombatPanel(makeState(), [{ id: 'd3', turnIndex: 3, result: { ...hit, damage: 5, damage_rolls: [6], damage_modifier: -1 } }]);
  assert.match(negative, />6, −1 = 5</);
  // Reduced damage shows the full sum and the reason the engine recorded; the reason is never worked out here.
  const resisted = renderCombatPanel(makeState(), [{ id: 'd4', turnIndex: 4, result: { ...hit, damage: 6, damage_adjustments: ['resistance'] } }]);
  assert.match(resisted, /data-testid="combat-entry-d4-damage-dice"[^>]*>4 \+ 5, \+3 = 12, direnç: 6</);
});

test('Task 5: immunity, vulnerability and a flat reduction each name their reason beside the full sum', () => {
  const hit = { action: 'attack', success: true, outcome: 'hit', target_name: 'Bandit', attack_roll: 15, attack_bonus: 5,
    attack_total: 20, target_ac: 12, critical: false, damage_rolls: [4, 5], damage_modifier: 3 };
  const line = (id, extra) => renderCombatPanel(makeState(), [{ id, turnIndex: 1, result: { ...hit, ...extra } }]);
  assert.match(line('i1', { damage: 0, damage_adjustments: ['immunity'] }), />4 \+ 5, \+3 = 12, bağışıklık: 0</);
  assert.match(line('i2', { damage: 24, damage_adjustments: ['vulnerability'] }), />4 \+ 5, \+3 = 12, zayıflık: 24</);
  assert.match(line('i3', { damage: 10, damage_adjustments: ['flat_reduction'] }), />4 \+ 5, \+3 = 12, hasar azaltma: 10</);
  assert.match(line('i4', { damage: 5, damage_adjustments: ['flat_reduction', 'resistance'] }), />4 \+ 5, \+3 = 12, hasar azaltma \+ direnç: 5</);
});

test('Task 5: dice that do not add up to the damage and name no reason are not shown', () => {
  const hit = { action: 'attack', success: true, outcome: 'hit', target_name: 'Bandit', attack_roll: 15, attack_bonus: 5,
    attack_total: 20, target_ac: 12, damage: 6, damage_rolls: [4, 5], damage_modifier: 3 };
  for (const [id, extra] of [['h1', {}], ['h2', { damage_adjustments: [] }], ['h3', { damage_adjustments: ['moonlight'] }]]) {
    const html = renderCombatPanel(makeState(), [{ id, turnIndex: 1, result: { ...hit, ...extra } }]);
    assert.doesNotMatch(html, new RegExp(`combat-entry-${id}-damage-dice`));
    assert.doesNotMatch(html, /4 \+ 5|undefined|NaN/);
  }
});

test('Task 5: an economy attack step and the enemy blow after it show their dice', () => {
  const swing = { action: 'attack', success: true, outcome: 'hit', target_name: 'Bandit', attack_roll: 15, attack_rolls: [4, 15],
    attack_roll_mode: 'advantage', attack_bonus: 5, attack_total: 20, target_ac: 12, damage: 12, damage_rolls: [4, 5], damage_modifier: 3 };
  const blow = { action: 'enemy_attack', success: true, outcome: 'hit', actor_name: 'Bandit', attack_roll: 3, attack_rolls: [3, 11],
    attack_roll_mode: 'disadvantage', attack_total: 8, damage: 4, damage_rolls: [3], damage_modifier: 1 };
  const html = renderCombatPanel(makeState(), [{ id: 'e1', turnIndex: 1, result: { action: 'action_economy',
    economy_steps: [{ kind: 'attack', result: swing }, { kind: 'end_turn', enemy_actions: [blow] }] } }]);
  assert.match(html, /data-testid="combat-entry-e1-0-d20s"[^>]*>Avantaj:/);
  assert.match(html, /data-testid="combat-entry-e1-0-damage-dice"[^>]*>4 \+ 5, \+3 = 12</);
  assert.match(html, /data-testid="combat-entry-e1-1-0-enemy-d20s"[^>]*>Dezavantaj:/);
  assert.match(html, /data-testid="combat-entry-e1-1-0-enemy-damage-dice"[^>]*>3, \+1 = 4</);
});

test('Task 5: a grapple, a shove or a spell save shows the save the engine rolled', () => {
  const save = { action: 'attack', success: true, outcome: 'hit', target_name: 'Bandit', save_roll: 7, save_total: 12, save_dc: 13 };
  const full = renderCombatPanel(makeState(), [{ id: 's1', turnIndex: 1, result: save }]);
  assert.match(full, /data-testid="combat-entry-s1-save"[^>]*>Kurtarma: d20 7, toplam 12, zorluk 13</);
  // A spell goes through the action economy: its save rides on the turn and is shown under the spell step.
  const spell = renderCombatPanel(makeState(), [{ id: 's2', turnIndex: 2, result: { action: 'action_economy', spell: 'Toll the Dead',
    attack_or_save: 'save', save_roll: 3, save_total: 5, save_dc: 13, economy_steps: [{ kind: 'magic', result: { spell_id: 'Toll the Dead' } }] } }]);
  assert.match(spell, /data-testid="combat-entry-s2-0-save"[^>]*>Kurtarma: d20 3, toplam 5, zorluk 13</);
  const noSave = renderCombatPanel(makeState(), [{ id: 's4', turnIndex: 4, result: { action: 'action_economy',
    economy_steps: [{ kind: 'magic', result: { spell_id: 'Magic Missile' } }] } }]);
  assert.doesNotMatch(noSave, /Kurtarma:|undefined|NaN/);
  const partial = renderCombatPanel(makeState(), [{ id: 's3', turnIndex: 3, result: { ...save, save_total: undefined, save_dc: null } }]);
  assert.match(partial, />Kurtarma: d20 7</);
  assert.doesNotMatch(partial, /toplam|zorluk|undefined|NaN/);
});

test('Task 5: a result with none of the new fields shows nothing extra', () => {
  const html = renderCombatPanel(makeState(), [{ id: 'n1', turnIndex: 1, result: { ...criticalExchange } }]);
  assert.doesNotMatch(html, /-d20s"|-damage-dice"|-save"|Avantaj|Dezavantaj|Kurtarma:|Kritik: zarlar|undefined|NaN/);
  const empty = renderCombatPanel(makeState(), [{ id: 'n2', turnIndex: 2, result: { ...criticalExchange, attack_rolls: [20],
    damage_rolls: [], damage_modifier: null, save_roll: null, attack_roll_mode: null } }]);
  assert.doesNotMatch(empty, /-d20s"|-damage-dice"|-save"|undefined|NaN/);
});

test('Task 5: the initiative strip shows the count the engine rolled beside each name, and nothing when there is none', () => {
  const state = makeState({ combat: activeCombat({ participant_records: [{ id: 'player', initiative: 18 }, { id: 'npc_bandit', initiative: 7 }] }) });
  const html = renderCombatPanel(state, []);
  assert.match(html, /data-testid="combat-initiative-total-0"[^>]*>18</);
  assert.match(html, /data-testid="combat-initiative-total-1"[^>]*>7</);
  const bare = renderCombatPanel(makeState({ combat: activeCombat() }), []);
  assert.doesNotMatch(bare, /combat-initiative-total|undefined|NaN/);
});

test('Task 5: the death save readout shows the d20 the engine rolled and invents no modifier', () => {
  const html = renderCombatPanel(makeState(), [{ id: 'x1', turnIndex: 1, result: { action: 'death_save',
    death_save: { roll: 12, outcome: 'success', successes: 1, failures: 0, stable: false, dead: false, prone: false } } }]);
  assert.match(html, /Ölüm kurtarma zarı · d20: 12/);
  assert.doesNotMatch(html, /bitkinlik|undefined|NaN/);
});

test('Task 6: a death save under exhaustion shows the d20, the penalty and the total; with no penalty, or on an old result, nothing is added', () => {
  const entry = (extra) => [{ id: 'x1', turnIndex: 1, result: { action: 'death_save',
    death_save: { roll: 11, outcome: 'failure', successes: 0, failures: 1, stable: false, dead: false, prone: false, ...extra } } }];
  const html = renderCombatPanel(makeState(), entry({ modifier: -2, total: 9 }));
  assert.match(html, /data-testid="combat-entry-x1-death-save-total"[^>]*>d20 11, Tükenmişlik −2 · toplam 9</);
  assert.match(html, /Ölüm kurtarma zarı · d20: 11/);
  // A negative total uses the same typographic minus as the modifier, never an ASCII hyphen.
  const low = renderCombatPanel(makeState(), entry({ roll: 2, modifier: -10, total: -8 }));
  assert.match(low, /d20 2, Tükenmişlik −10 · toplam −8</);
  assert.doesNotMatch(low, /toplam -8/);
  for (const extra of [{ modifier: 0, total: 11 }, {}, { modifier: -2 }, { total: 9 }]) {
    assert.doesNotMatch(renderCombatPanel(makeState(), entry(extra)), /death-save-total|Tükenmişlik|undefined|NaN/, JSON.stringify(extra));
  }
});

test('Task 5: a monk strike, a cleave and the blows after a reaction or a declined one show their dice', () => {
  const swing = (roll, die) => ({ action: 'attack', success: true, outcome: 'hit', target_name: 'Bandit', attack_roll: roll, attack_rolls: [roll],
    attack_roll_mode: 'normal', attack_bonus: 5, attack_total: roll + 5, target_ac: 12, damage: die + 3, damage_rolls: [die], damage_modifier: 3 });
  const blow = (die) => ({ action: 'enemy_attack', success: true, outcome: 'hit', actor_name: 'Bandit', attack_roll: 9, attack_rolls: [9],
    attack_roll_mode: 'normal', attack_total: 12, damage: die, damage_rolls: [die], damage_modifier: 0 });
  const html = renderCombatPanel(makeState(), [{ id: 'm1', turnIndex: 1, result: { action: 'action_economy', economy_steps: [
    { kind: 'martial_arts_strike', result: { attack: swing(15, 4) } },
    { kind: 'attack', result: { ...swing(12, 5), cleave_attack: swing(11, 6) } },
    { kind: 'react', response: swing(10, 2), enemy_actions: [blow(3)] },
    { kind: 'decline_reaction', enemy_actions: [blow(1)] },
  ] } }]);
  assert.match(html, /data-testid="combat-entry-m1-0-damage-dice"[^>]*>4, \+3 = 7</);
  assert.match(html, /data-testid="combat-entry-m1-1-damage-dice"[^>]*>5, \+3 = 8</);
  assert.match(html, /data-testid="combat-entry-m1-1-cleave-damage-dice"[^>]*>6, \+3 = 9</);
  assert.match(html, /data-testid="combat-entry-m1-2-damage-dice"[^>]*>2, \+3 = 5</);
  assert.match(html, /data-testid="combat-entry-m1-2-0-enemy-damage-dice"[^>]*>3 = 3</);
  assert.match(html, /data-testid="combat-entry-m1-3-0-enemy-damage-dice"[^>]*>1 = 1</);
});

test('Task 4b: the initiative strip names a fallen enemy that has left the people list, never its id', () => {
  // The engine keeps a dead combatant in initiative_order and participant_records, and takes it out of state.npcs.
  const state = makeState({ combat: activeCombat({ initiative_order: ['player', 'npc_kurt', 'npc_bandit'], participants: ['player', 'npc_kurt', 'npc_bandit'],
    participant_records: [{ id: 'npc_kurt', kind: 'npc', name: 'Boz kurt', current_hp: 0, max_hp: 11, armor_class: 12, status: 'dead', primary_action_available: false }] }) });
  const html = renderCombatPanel(state, []);
  assert.match(html, /data-testid="combat-initiative-1"[^>]*>[\s\S]*?Boz kurt/);
  assert.doesNotMatch(html.replace(/data-testid="[^"]*"/g, ''), /npc_kurt/);
});
