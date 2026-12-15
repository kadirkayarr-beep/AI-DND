# BS facts (combat screen engine data) - worktree AI-DND-k2-bs-savas-verisi, origin/main 9f3fe9fa

Note: `.superpowers` is NOT git-ignored in the worktree (`git check-ignore` rc=1), so this file is written here instead.
The worktree has no graphify-out; the main-folder graph was queried (coarse, file-level nodes only), then raw lines were read.
Paths are relative to the worktree root. Line numbers are from origin/main 9f3fe9fa.

## 1. Participant health as a state word

### Today
- Schema: ai-dnd/api/schemas.py:332 class CombatParticipantState (extra="forbid"): id, kind (player|npc), name,
  current_hp int ge=0 (:338), max_hp int ge=1 (:339), armor_class, status (str), primary_action_available, is_current_actor.
  Used as participant_records in CombatStateProjection (schemas.py:346, field :358).
- Engine record: ai-dnd/game.py:3770 _combat_record_for_actor. Player branch :3773-3788. NPC branch :3790-3815: ensure_npc_enemy_stats(npc),
  hp read at :3798-3799, written clamped at :3812-3813; status = npc combat_status, "inactive" if relocated (:3804), "surrendered" (:3806).
  Records rebuilt by game.py:3925 _sync_combat_participant_records (called from action_economy.py:233/319/1075 and class_progression/*.py) and stored in
  world_state.combat.participant_records (saved state; also holds `initiative`).
- Serializer: ai-dnd/api/serializers.py:358 serialize_combat_state. participant_records built at :379-403 via _project_fields(record, ("id","kind","name",
  "current_hp","max_hp","armor_class","status","primary_action_available")) (hp at :392-393) plus is_current_actor (:399), public name via _public_combat_name.
  No player/npc distinction: every participant gets numeric hp.
- OTHER API paths that leak enemy hp numbers (K16 says the number must vanish from the API response, so these count too):
  a) world_state.npcs[].current_hp/max_hp: serializers.py:85-98 _NPC_FIELDS (hp :94-95), nullable list :100-107, projected at serializers.py:849.
     OpenAPI GameNpc (lib/api-spec/openapi.yaml:6533; max_hp :6561, current_hp :6565, integer|null, listed in required).
  b) Attack/turn results: CombatAttackResult.target_hp_before/target_hp_after (schemas.py:451-452), allowlisted serializers.py:146-147; produced at
     game.py:4872, 4887, 5783, 5845-5846, action_economy.py:1105 (magic), dragonborn_breath.py:163. Some of these are the PLAYER as target (game.py:4887, 5845).
     OpenAPI CombatAttackResult :3845, CombatTurnResult :3998.
  c) Not checked in depth: bounded_encounter.public_projection, scene projections, narration/log text that prints hp.
- No state-word helper exists in Python for the API. grep bloodied/wounded/yarali (non-test): only ai-dnd/monster_combat.py:150 (requires_bloodied:
  current_hp > max_hp/2 blocks the capability) and :217 (bloodied = current_hp <= max_hp/2) used by morale() :217-228. So the single threshold in code is 1/2 max_hp.
  No "agir yarali" threshold anywhere, no Turkish word helper. Tests: tests/test_monster_combat.py:446, 452. Other "yarali"/"wounded" hits are unrelated
  (adventure/encounters.py wounded_traveler recipe, dnd_2024_rules.py spell text).
- UI consumers of ENEMY current_hp/max_hp (artifacts/ai-dnd-experience/src):
  - components/combat-panel.tsx:512 combatants = participant_records; :561-567 CombatantCard currentHp/maxHp; :170-200 CombatantCard -> :200 HealthMetric;
    :133-147 HealthMetric (renders nothing when not numbers). Main numeric bar for enemy and player.
  - combat-panel.tsx:271, 348-349 shows result.target_hp_before / target_hp_after ("Once/Sonra").
  - components/combat-status-strip.tsx:15 text "name . Can cur/max . status" for every participant.
  - lib/combat-ui-contract.ts:7 (type current_hp: number), :20 liveness check current_hp > 0.
  - lib/action-suggestions.ts:56-59 filters by current_hp > 0.
  - pages/game/story-column.tsx:131-134 combatTargets filter current_hp > 0.
  - components/courtyard-help.tsx:19 npc.current_hp null/<=0 (world_state npc, not participant_records).
  - action-economy-panel.tsx:77, species-trait-controls.tsx:58, campaign-context-panel.tsx:13 use id/kind/status/name only (no hp).
  - artifacts/ai-dnd-web/src/pages/game-browser.tsx:259-262 (older web app) prints "Can: npc.current_hp/npc.max_hp".
  - Player-only uses (may stay numeric): character-panel.tsx:51/55, session-chrome.tsx:39/46, world-panels.tsx:124, character-reveal.tsx:105, rest-controls.tsx,
    death-recovery-controls.tsx, species-trait-controls.tsx (lay on hands etc.), pages/game-browser.tsx:1330.
  - Generated clients carrying the fields: lib/api-zod/src/generated/types/combatParticipantState.ts (+zod), lib/api-client-react/src/generated/api.schemas.ts.
  - JS tests with participant/npc hp fixtures (artifacts/ai-dnd-experience/tests): action-suggestions, combat-panel, combat-ui-contract, conditional-renderers,
    courtyard-help, turn-reconciliation, roadmap-r02, roadmap-c06-*, roadmap-c10-rage-ui, roadmap-c14-fighter-ui, roadmap-c19-quickened-ui, spellcasting-panel,
    d233-breath-weapon-ui, d154, d188, dilim0-ui, rest-controls, character-identity-suggestion + fixtures play-screen-fixture/main.tsx, r03-fixture/main.tsx,
    c06-level4-fixture/main.tsx (24 test files in total matched current_hp/max_hp).
- Python tests. Most current_hp/max_hp hits in ai-dnd/api/tests are on in-memory session/npc dicts, NOT API bodies, and would not break if only the serializer changes.
  - 16 files read participant_records: live_neverwinter_combat_gate.py, test_action_economy.py:40, test_campaign_persistence.py:172, test_d120_mass_spell_names.py:32-59,
    test_d217_economy_combat_ended.py, test_dilim4b_combat_xp.py, test_dilim4c_4b_review_fixes.py:67, test_dilim4c_surrender_routes.py:28,
    test_dilim4c_surrender_spells_http.py:38, test_dilim4c_surrender_state.py, test_event_fields_4c1.py, test_initiative.py, test_last_play_blockers.py:62-92,
    test_play_consequences.py:103, test_roadmap_c06_barbarian_level4.py, test_roadmap_c06_dex_asi.py. Mostly session.world_state (internal).
  - Likely API-body hp assertions: test_event_fields_4c1.py:196-211 (diff paths /world_state/npcs/N/current_hp and /world_state/combat/participant_records/N/current_hp
    computed from session.serialize_game_state() - check whether that function goes through api/serializers or is the save serializer),
    test_campaign_api.py (43 hp lines, many are request fixtures), test_weapon_attack.py:169-171 (result target_hp_before/after), test_combat_lifecycle.py:251,279,300.
  - target_hp_* assertion counts: 8 files / 28 occurrences: test_campaign_api 4, test_campaign_time_edges 4, test_combat_lifecycle 3, test_death_bounded 1,
    test_death_system 1, test_species_action_quest_evidence 1, test_species_traits 2, test_weapon_attack 12.
  - Honest count: about 4-6 test files assert enemy hp numbers in API bodies (event_fields_4c1, campaign_api, plus the receipts below, contract parity) and ~8 assert
    target_hp_*; grep cannot separate API-body from session-dict reads, so run the suite after the change for the exact list.
  - JSON receipts with participant_records hp: api/tests/fixtures/c06_checkpoint13_con_asi_receipt.json, c06_pre_barbarian4_http_receipts.json,
    c10_pre_primal_http_receipt.json, c19_checkpoint12_adopted_receipt.json (recorded HTTP bodies); f3_wizard_save.json and lr00_p6_human_world.json are saves (internal).
  - Contract guard: api/tests/test_contract_parity.py (schemas.py vs openapi/zod) must stay green. Journey runner reads npc hp from the session (runner.py:770 kisi_hp): unaffected.

### What would need to change
1. schemas.py:332: add a state-word field (e.g. health_state Literal saglam/yarali/agir_yarali, or a Turkish display string) and make current_hp/max_hp optional
   (player only) or remove them for npc. extra="forbid": schema and serializer must change together.
2. New helper (none exists). Only precedent threshold: bloodied = hp <= max/2 (monster_combat.py:217). Suggested cutoffs (owner must confirm): >50% saglam,
   >25% and <=50% yarali, <=25% agir yarali; dead/unconscious/defeated from status.
3. serializers.py:379-403: for kind "npc" drop hp numbers, add the word; keep player numbers. Also drop npc hp from _NPC_FIELDS (:94-95, :103-104) and make GameNpc
   not require them (openapi.yaml:6561-6568 + required). Remove/word-ify target_hp_before/after for npc targets (serializers.py:146-147, schemas.py:451-452).
4. openapi.yaml: CombatParticipantState (:6926-6967), GameNpc (:6533-6600), CombatAttackResult (:3845), CombatTurnResult (:3998). Then codegen (section 5).
5. UI: CombatantCard/HealthMetric (combat-panel.tsx:133-200, :561-567), combat-status-strip.tsx:15, combat-panel.tsx:271/348-349; liveness checks
   current_hp > 0 in combat-ui-contract.ts:20, action-suggestions.ts:59, story-column.tsx:134, courtyard-help.tsx:19 must become status === 'active' (record already has status);
   ai-dnd-web game-browser.tsx:262. Update about 15-24 JS tests/fixtures.
6. Python tests to adjust: test_event_fields_4c1 diff paths, target_hp_* asserts that go through the public serializer, the 4 recorded receipts, contract parity.

## 2. Yaklas / Uzaklas (approach / withdraw)

### Today
- Structured step kinds: ai-dnd/api/schemas.py:41-47 EconomyStepInput.kind Literal: attack, continue_attack, move, dash, ready, react, decline_reaction, end_turn, species,
  disengage, dodge, help, hide, influence, magic, search, study, utilize, convert_spell_slot, activate_rage, extend_rage, second_wind, action_surge, lay_on_hands,
  divine_smite, divine_sense, cunning_action, steady_aim, uncanny_dodge, martial_arts_strike, flurry_of_blows, flurry_strike, patient_defense, step_of_the_wind,
  uncanny_metabolism, set_deflect_attacks. NO "approach", NO "withdraw"/"retreat". Fields: target_id (:49), distance_ft (:50), cunning_option dash|disengage (:63);
  cunning_strike "withdraw" (:64) is the Rogue Cunning Strike option, unrelated. action_economy.py:19 ACTION_TYPES has dash, disengage, dodge, help, hide, influence.
- Dispatch: action_economy.py:992-993 move -> move(session,"player",distance_ft); :994 dash; :996 dodge; results mapped at :1162-1164.
  move() (:535-549) only spends movement feet, calls bounded_encounter.unlocated_move and publish_event("actor_moves"). It takes no target, has no direction,
  and does NOT change any enemy distance. disengage handled around :404-406. Bonus-resource gate at :969 does not list disengage.
  Opportunity-attack/route logic (:425-523 monster_routes, resolve_monster_route) serves monsters only.
- Approach exists ONLY as text-derived: ai-dnd/combat_lifecycle.py:580 approach(session, target_id, *, named) -> ApproachResult (:563-569 status moved/short/which/not_a_participant).
  Moves distance-5 ft capped by remaining movement, calls action_economy.move (:610), lowers target distance_ft (:611-612).
  Entries: game.py:19250 _approach_turn (refusal "approach_short" :19261) called from game.py:16221-16226; front reading sets intent=travel, action="approach",
  _front_approach=person_id at game.py:19523-19524 (front_proposal.py:659 resets it). Comments game.py:10219, 10339, 20766; text variants game.py:18116-18290.
  Tests: api/tests/test_combat_approach.py (docstring :1-3; _TO_THE_ARCHER :17, _TO_THE_RIVAL :19 -> which-one question; uses journey scenario 06_combat_actions.json setup).
  Related: test_combat_move_accuracy.py, test_flee_movement_contract.py, test_roadmap_c10_fast_movement.py.
  No withdraw/retreat path for the player (structured or text) was found.
- UI: artifacts/ai-dnd-experience/src/components/action-economy-panel.tsx:218-220 (inside the "Diger eylemler" details): distance input aria-label "Hareket mesafesi" and
  button "Hareket et" -> send(moveSentence(distanceValue), { kind: 'move', distance_ft: distanceValue }). Ready move :231-233. Dash :197-198 { kind: 'dash' }.
  No Yaklas/Uzaklas buttons. combat-panel.tsx:437 renders move/dash in the log.

### What would need to change
- Add structured kinds "approach" (target_id required; Python computes distance by reusing combat_lifecycle.approach) and "withdraw" (new Python: move away, raise the
  target distance, handle opportunity attack and Disengage). Touch: schemas.py:43 Literal + validator, openapi EconomyStepInput enum, action_economy.py:19 ACTION_TYPES,
  :969, :992 dispatch, :1162 result mapping, projection legal_actions (:730-739), UI buttons beside "Hareket et" (or the primary row) sending {kind:'approach', target_id} / {kind:'withdraw', target_id}.
  _approach_turn also writes narration/refusals; the structured path should return a receipt step like move.

## 3. Bonus action list

### Today
- ai-dnd/action_economy.py:108-123 bonus_rules(session, actor): [] for non-player; for the player ONLY species abilities: adrenaline_rush (Orc :114), celestial_revelation
  (Aasimar lvl>=3 :116), large_form (Goliath lvl>=5 :119), cloud_jaunt (Goliath cloud ancestry :121). Confirmed: no class bonus action is counted.
- Reaches API via action_economy.py:707 projection: per-actor row has bonus_action_available (:717 = able and current and not bonus_action_spent and
  bool(bonus_rules or any bonus_grants remaining)) and bonus_rules (:718). Returned at serializers.py:857 "action_economy": game.action_economy.projection(session)
  (state.combat.action_economy, free-form dict[str, Any], schemas.py:361; allowlist serializers.py:318). So a Rogue/Monk/Fighter/Barbarian/Paladin with no species bonus and no
  bonus grant gets bonus_action_available=false and bonus_rules=[].
- UI: action-economy-panel.tsx:199-202 renders one button per resources.bonus_rules entry, hard-coded labels for the 4 species ids only, disabled unless bonus_action_available.
  Class bonuses have separate panels: RogueControl, FighterControl, PaladinControl, MonkControl, RageControl, MagicMissileControl (action-economy-panel.tsx:206-214), driven by
  state.character.<class> projections (serializers.py:682-699).
- Class bonus actions in code (each with its own availability+reason, none in bonus_rules):
  - Rogue Cunning Action dash/disengage: rogue_features.py:409 cunning_action; steady_aim :427; reason :399; projection :476. Kinds cunning_action, steady_aim.
  - Fighter Second Wind: fighter_features.py:124-125 reason, :236 consume_feature_bonus, :279 validator (resource "bonus"), projection :284, activate.available :300.
    Action Surge is an extra ACTION grant (fighter_features.py:265), not bonus.
  - Barbarian Rage: barbarian_rage.py:144 reason, :156 projection, :175 activate, :190 extend, :206 step validation.
  - Monk: monk_features.py:41 STEP_KINDS, :385-408 bonus checks, :461 economy.grant(... "flurry_of_blows", ["attack"], resource="bonus"), :432 _flurry_grant, :646 projection;
    kinds martial_arts_strike, flurry_of_blows, flurry_strike, patient_defense, step_of_the_wind, uncanny_metabolism, set_deflect_attacks.
  - Paladin: paladin_features.py:188-202, :290, :441 bonus reasons, :550 projection; lay_on_hands, divine_smite, divine_sense (explicit Bonus Action, schemas.py:90-96).
  - Spells with Bonus Action casting time: only spell_scope.py:47 BONUS_ACTION_SPELLS = {"Healing Word"} (used :468-476, :564); plus Quickened Spell metamagic
    (spell_scope.py:476; sorcery_points.quickened_availability -> rows[actor]["quickened_spell"], action_economy.py:725-729). No general table of bonus-casting-time spells.
  - Engine gate for kinds allowed with resource "bonus": action_economy.py:969 (dash, attack, activate_rage, extend_rage, second_wind, lay_on_hands, divine_smite, divine_sense,
    cunning_action, steady_aim). Note monk bonus kinds are handled by monk_features.STEP_KINDS, not via this gate list.
  - bonus grants (grant() :263-275) used only by monk flurry. Bonus-spent sites: action_economy.py:157, 318, 346, 354, 395, 806; game.py:4761.
- Counted in bonus_rules: species only. Implemented elsewhere, NOT in bonus_rules: rogue, monk, paladin, fighter second wind, barbarian rage, Healing Word, Quickened Spell.

### What would need to change
- Make bonus_rules (or a new bonus_options list on the projection) include class and spell entries as {id, label_tr, available, reason}, reusing each module's existing availability
  function (rogue_features:399/476, fighter_features:284-300, barbarian_rage:144-156, monk_features:385-408/646, paladin_features:188-290/550, spell_scope BONUS_ACTION_SPELLS) plus species.
  bonus_action_available (:717) must be true when any option is available. action_economy is a free dict so no schema break, but the UI (labels hard-coded at :199-202) and
  JS tests need updates. Decide whether the list replaces or only summarises the existing class panels (risk of duplicate buttons).

## 4. Round counter
- Yes. API path state.combat.round (JSON combat.round), int >= 0. schemas.py:352 CombatStateProjection.round Field(ge=0); serializers.py:371 "round": combat.get("round", 0);
  allowlist serializers.py:169; OpenAPI GameCombat.round lib/api-spec/openapi.yaml:6990-6991 (required :7025). Also CombatTurnResult.round int|None (schemas.py:485) and the
  request context combat_round (schemas.py:290, ge=1 strict). UI already shows it: combat-panel.tsx:556 ("Tur", data-testid combat-round), combat-status-strip.tsx:13,
  world-panels.tsx:142, campaign-context-panel.tsx:37 ("Raunt"). No change needed.

## 5. OpenAPI / codegen
- Sections in lib/api-spec/openapi.yaml: CombatAttackResult :3845, CombatTurnResult :3998, GameNpc :6533 (hp :6561-6568), CombatParticipantState :6926-6967,
  GameCombat :6968-7034 (round :6990, participant_records :7010). EconomyStepInput also lives in the yaml (grep before editing).
- Codegen: lib/api-spec/package.json script "codegen" = `orval --config ./orval.config.ts && pnpm -w run typecheck:libs` (orval ^8.30.0). Outputs: lib/api-zod/src/generated/ and
  lib/api-client-react/src/generated/api.schemas.ts + api.ts.
- Slot wrapper: `bash /c/Users/Kadir/Desktop/AI-DND-TOOLS/slot.sh N WT codegen` (slot.sh:5,17,24) runs slot_web.sh "$R" /mnt/c/Users/Kadir/Desktop/$WT codegen in WSL Ubuntu-24.04;
  refuses if the slot has no $R/web. Codegen mode (slot_web.sh:39-48): relinks the slot's Linux orval, runs `pnpm codegen` in lib/api-spec, replaces
  lib/api-zod/src/generated in the worktree and copies lib/api-client-react/src/generated/api.schemas.ts + api.ts back, prints CODEGEN_OK.
  Example: bash /c/Users/Kadir/Desktop/AI-DND-TOOLS/slot.sh <N> AI-DND-k2-bs-savas-verisi codegen. Then run test_contract_parity.py.

## 6. Journey scenarios
- Dir ai-dnd/api/tests/journeys/scenarios/*.json (runner.py, schema.py; steps carry combat_action: schema.py:62/234, sent at runner.py:1196).
- Combat-covering: 05_greatsword, 06_combat_actions (main one; setup reused by test_combat_approach.py), 10_death, 20_xp_after_win, 21_spell_target_in_melee,
  22_one_counter_per_move, 22b_counter_told_in_order, 23_no_shop_in_combat, 33_killing_in_a_fight, 42_ingilizce_kavga, 44_savas_xp_bir_kez (fight XP), 43_kalkan_geri_tak (shield),
  rc14_english_fight_real, rc16_combat_xp_real, rc4_headbutt_start, rc8b_out_of_inn_real. Scenarios 06, 10, 20-23, 33, 42, 44 contain hp/participant strings (2-5 hits each).
- "S-kervan": NOT present. No S-* scenario file exists; naming is numeric (01..96) and rcN. "kervan" appears only incidentally in 17_refused_gift_not_charged.json and
  27_no_silent_gift.json (and some Python tests), not as a caravan scenario.