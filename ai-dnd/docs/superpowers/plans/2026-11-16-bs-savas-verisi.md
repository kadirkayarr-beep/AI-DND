# Combat Screen Engine Data (BS) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking. Every implementer prompt carries `docs/agents/implementer-preamble.md` and the graphify rule from `CLAUDE.md` (run `graphify query "<question>"` against `C:/Users/Kadir/Desktop/AI - DND/graphify-out/graph.json` before the first grep; read raw files only for located lines).

**Goal:** The combat screen gets the engine data it needs: a health word instead of enemy HP numbers on every API surface, a bonus-action list that counts class features and Bonus-Action spells, structured "Yaklaş / Uzaklaş" (approach / withdraw) actions, and a caravan-fight journey that exercises all three.

**Architecture:** One pure rule helper (`monster_combat.health_state`) turns HP into a word; the public projection (`api/serializers.py`) drops enemy HP numbers and adds the word, with one recursive scrub for free-form combat result dicts. Bonus options are assembled in `action_economy.bonus_options` from each class module's existing `projection()` availability, so no rule is duplicated. Approach reuses `combat_lifecycle.approach`; withdraw is a new `combat_lifecycle.withdraw` that spends movement through `action_economy.move` and resolves the 2024 Opportunity Attack through a generalised `combat_lifecycle.opportunity_attack` (extracted from `monster_sense._opportunity_attack`). The player's Disengage action is wired.

**Tech Stack:** Python 3 + FastAPI + Pydantic (strict), unittest; OpenAPI + orval codegen (`lib/api-spec`); React/TS UI (`artifacts/ai-dnd-experience`), node tests; journey runner (`ai-dnd/api/tests/journeys`).

**Spec:** `C:\Users\Kadir\Desktop\AI-DND-b01-isolated\YENIDEN_TASARIM_PLANI_20261113.md` — section "### BS. Savaş ekranının motor verisi", section 5 table "Arayüzün motordan beklediği veriler" (rows 1-3), decision K16 ("Düşman canının sayısı: API yanıtından da kalkar", Kadir 2026-11-13). Facts: `C:\Users\Kadir\Desktop\AI-DND-b01-isolated\a2-hazirlik-20261116\BS_GERCEKLER.md` (spot-checked; corrections are in the Rulings below). Rules: `docs/design/ZAR_KURALLARI_DND2024_20261114.md` (binding; §5.6 Opportunity Attack and Disengage).

**Branch/worktree:** `task/bs-savas-verisi-20261116` in `C:\Users\Kadir\Desktop\AI-DND-k2-bs-savas-verisi` (from origin/main 9f3fe9fa). Single writer. Ledger: the Hat B section of `C:\Users\Kadir\Desktop\AI - DND\.superpowers\sdd\yeniden-tasarim-20261113\progress.md` (the worktree's `.superpowers` is not git-ignored, so nothing is written there).

## Global Constraints

- K16: no remaining or maximum HP number of a non-player creature leaves the API (turn, state, species-action, campaign detail / combat history responses). Damage dealt (`damage`, `hp_damage`, dice) stays visible.
- The player's own numbers (`character.current_hp/max_hp`, the player participant record, attacks whose target is `"player"`) stay.
- Health words (API ids, ASCII): `saglam` (current == max), `yarali` (current > max/2 and < max), `agir_yarali` (0 < current <= max/2, the game's existing bloodied line `current_hp <= max_hp / 2` in `monster_combat.morale`), `dustu` (current == 0). UI labels: "Sağlam", "Yaralı", "Ağır yaralı", "Düştü".
- D&D 2024 only (`ZAR_KURALLARI_DND2024`): Opportunity Attack = target's Reaction, one melee attack, right before the mover leaves reach, only if it sees the mover; Disengage prevents it. No invented rule.
- No old-save migration (owner rule "old saves do not matter"). The save file's `world_state` keeps HP numbers (engine truth); only the public projection changes.
- No browser tests. Tests run only through slots: `bash C:/Users/Kadir/Desktop/AI-DND-TOOLS/slot.sh <N> AI-DND-k2-bs-savas-verisi test <label> <timeout> <modules...>` (modules as separate args; `NOSTAGE=1` archives HEAD). UI: `slot.sh <N> AI-DND-k2-bs-savas-verisi node` — D-306: copy `content/names` into the slot web copy first or expect ~100 false failures (baseline after the copy: only D-078's 6 breaks). Codegen: `slot.sh <N> AI-DND-k2-bs-savas-verisi codegen` (prints `CODEGEN_OK`), then `api.tests.test_contract_parity`.
- Every targeted run adds the fixed neighbour set: `api.tests.test_journey_runner api.tests.test_journey_report api.tests.test_journey_schema api.tests.test_journeys`.
- Every test that starts a new campaign fixes the seed (`api/tests/town_seed.py` `fixed_town`; journeys `campaign_seed`).
- RED test first in every task; tests that pin old behaviour are rewritten at equal strictness and listed in `docs/agents/onay-listesi-20261115.md` (new section 6), boundary shifts marked "gevşetme olabilir". Unmarked loosening, skipping or deleting a test stops the work.
- Off-task findings go to `docs/agents/debt-register.md` as "park"; not fixed in passing. No push, no PR, no merge.

## Rulings (made while planning)

- Ruling: every non-player combat participant is an enemy and gets the word, not numbers — `_start_combat_with_initiative` (game.py) only enrols the target and `hostile`/`combat_role in (enemy, hostile)` NPCs, and `CombatParticipantState.kind` is only `player|npc`; there is no ally or companion side in combat — cost if wrong: a future ally kind needs one `kind` branch in the serializer.
- Ruling: `health_state` is computed from HP alone; the down kind (unconscious / dead / defeated / surrendered / inactive) stays in the existing `status` field and its existing UI words (`combatStatusLabel`: Bilinçsiz, Ölü, Etkisiz, Teslim oldu) — the engine already has the down-state words, so `dustu` only says "at 0 HP" — cost if wrong: one label table.
- Ruling: API carries ASCII ids (`saglam|yarali|agir_yarali|dustu`), the UI maps them to Turkish — enum values stay stable for codegen and tests — cost if wrong: a label change in one TS function.
- Ruling: `health_state(current_hp, max_hp)` lives in `ai-dnd/monster_combat.py` beside the bloodied line and uses the identical comparison `current_hp <= max_hp / 2`; `morale()` is not touched (surgical) — cost if wrong: two copies of one comparison.
- Ruling: every participant record (player too) carries `health_state`; only the player record carries `current_hp`/`max_hp` (omitted, not null, for `kind == "npc"`) — uniform field for the UI, numbers only where allowed — cost if wrong: one optional field.
- Ruling: `world_state.npcs[]` (`GameNpc`) loses `current_hp`/`max_hp` entirely and gains `health_state` (null when the NPC has no HP stats) — every listed NPC is a possible enemy, and the facts file confirmed hp leaks there — cost if wrong: re-adding two nullable fields.
- Ruling: `target_hp_before`/`target_hp_after` stay in `CombatAttackResult` (the player as target uses them) but are scrubbed whenever the dict names a non-player target; the scrub also removes `hp_before`/`hp_after` (Divine Smite, magic) in such dicts — results are free-form nested dicts (`economy_steps: list[dict]`, species `effects`), so one recursive scrub is the only complete guard — cost if wrong: a leak in a dict without a target key (pinned by the sweep test).
- Ruling: no health word is added to attack results; the participant cards carry the current word — YAGNI; results carry no `max_hp` — cost if wrong: one optional field later (A2.1 may ask).
- Ruling: the 5 UI liveness checks (`combat-ui-contract.ts` `retainCombatTarget`, `action-suggestions.ts`, `story-column.tsx` `combatTargets`, `action-economy-panel.tsx` `MagicMissileControl` candidate — missed by the facts file —, `courtyard-help.tsx`) become `status === 'active' && health_state !== 'dustu'` (courtyard: `combat_status === 'active' && health_state !== null && health_state !== 'dustu'`); none is deleted — cost if wrong: a target list off by a down enemy.
- Ruling: T1 is flagged as a save surface: the campaign DB stores the public projection in `campaign_turn_actions.response_json` (replayed byte for byte, `api/persistence/campaign_store.py` `save_campaign`) and in combat history rows (`serialize_combat_history_entry`). No save code changes, but what is stored changes → T1 independent review on Opus (owner rule: never fable); T2-T4 Sonnet review — cost if wrong: one extra Opus review.
- Ruling: the journey runner's `kisi_hp` keeps reading the engine world (`runner.read_observed`, not the API), so existing journeys and `test_journey_runner`/`test_journey_schema` `kisi_hp` tests are untouched — engine truth is not API — cost if wrong: none for K16.
- Ruling: `bonus_rules` keeps its meaning (species only; it gates `species` steps and the Orc dash at `action_economy.py` `dash`); a new `bonus_options` list is added beside it and `bonus_action_available` counts both — changing `bonus_rules` would break those gates and the species buttons — cost if wrong: one rename later.
- Ruling: bonus options counted: species (`bonus_rules`), Rogue `cunning_action_dash`, `cunning_action_disengage`, `steady_aim`; Fighter `second_wind`; Barbarian `activate_rage`, `extend_rage`; Monk `martial_arts_strike`, `flurry_of_blows`, `patient_defense`, `step_of_the_wind`; Paladin `lay_on_hands`, `divine_sense`, `divine_smite`; spells `healing_word`, `quickened_magic_missile`. Not counted (no availability projection exists): the Light-weapon extra attack — park. Action Surge, Uncanny Metabolism, Sacred Weapon are not Bonus Actions in 2024 — cost if wrong: one list entry.
- Ruling: the UI "Bonus eylem" line (`action-economy-panel.tsx`) reads only `resources.bonus_action_available` (its local OR with Quickened and Rage availability is removed, the engine now counts them); no new bonus buttons (class panels already have them; A2.1 designs the list) — cost if wrong: A2.1 adds rendering.
- Ruling: the player's Disengage action is not wired today (dispatch falls to `unsupported_action`; `legal_actions` says "not connected"); only Rogue Cunning Action and Monk Step of the Wind set `disengaging`; the only player-leaving Opportunity Attack is the courtyard Yolcu's (`monster_sense._opportunity_attack`). Minimal rule-faithful withdraw: wire Disengage (Action) and make `withdraw` provoke the target's OA unless disengaging — cost if wrong: withdraw would let the player escape freely (rule break) or never (UX break).
- Ruling: withdraw moves away from the named target only; other enemies' distances are unchanged (the engine has a per-NPC distance, no geometry); an OA comes only from the named target when leaving its 5-ft reach (`old <= 5 < new`, as `monster_routes` and `monster_sense` use) — cost if wrong: a missing OA from a second adjacent enemy (Review Focus 5).
- Ruling: withdraw takes `target_id` and `distance_ft` and refuses (nothing spent) beyond the movement left, like `move`; approach takes `target_id` only and may stop short, like the text path — cost if wrong: one validator.
- Ruling: withdraw from the courtyard Yolcu (`monster_sense.NPC_ID`) is refused with `movement_unavailable` ("use the encounter route"), because its distance is an authored node pair moved only by `/encounter move` — cost if wrong: one scenario cannot withdraw by button.
- Ruling: the OA that drops the player stops the walk in reach (distance unchanged, movement already spent), matching `monster_sense` `/encounter move` — cost if wrong: a rule nuance on spent feet.
- Ruling: the new journey is `97_kervan_savasi.json` (highest numbered scenario is 96), kind "Savaş eylemleri" in `report.py` `_KINDS`; two new expect keys `kisi_durum` (subset map id → word, read from the public state) and `bonus` (sorted ids of available bonus options, read from the public state) — cost if wrong: two schema keys.
- Ruling: the round counter needs no engine change — `state.combat.round` already exists (`CombatStateProjection.round`, OpenAPI `GameCombat.round`) and the UI shows it; the spec's "only the name changes" is a UI label for A2.1, not an API rename — cost if wrong: one additive alias field.
- Ruling: `legal_actions` reports Dodge as "not connected" although the player's Dodge is dispatched — existing mismatch, park (D-register), not fixed here.

## Tests that pin enemy HP numbers (grep 2026-11-16, 12 tests + 3 liveness tests)

Python (API responses; will fail or pass silently after T1):
1-6. `ai-dnd/api/tests/test_campaign_time_edges.py` — 4 assert sites `...["target_hp_after"] == 0` (npc target, killed): `test_interrupted_rest_window_closes_in_real_combat_then_exit_survives_resume_and_replay`; via helper `assert_interrupted_rest_exit_save_failure` (`reject_exit`, `assert_replay`): `test_interrupted_rest_combat_exit_failed_save_rolls_back_then_reopens_retries_and_replays`, `test_expired_interrupted_rest_combat_exit_failed_save_rolls_back_then_reopens_retries_and_replays`; via helper `assert_expired_rest_recovery_save_failure`: `test_expired_interrupted_rest_decision_failed_save_reopens_retries_and_replays`, `test_failed_post_combat_rest_reopens_retries_and_replays_after_another_reopen`, `test_failed_post_combat_rest_fails_again_after_reopen_then_reopens_recovers_and_replays`.
7. `ai-dnd/api/tests/test_combat_lifecycle.py::test_valid_miss_is_canonical_and_replay_survives_resume` (`target_hp_before == target_hp_after` — would pass silently as None == None: must be rewritten).
8. `ai-dnd/api/tests/test_combat_lifecycle.py::test_verified_hit_end_preserves_history_without_extra_time` (`target_hp_after == 0`).
9. `ai-dnd/api/tests/test_species_action_quest_evidence.py::test_radiance_defeat_of_the_bounty_target_completes_and_pays_the_bounty` (species-action response `effects.turn_end[].target_hp_after == [0]`).
JS:
10. `artifacts/ai-dnd-experience/tests/combat-panel.test.mjs` "active panel displays only canonical HP, AC, round, target, and initiative order" (`combat-opponent-npc_bandit-hp` "2 / 12").
11. `artifacts/ai-dnd-experience/tests/dilim0-ui.test.mjs` "the strip shows the round and every side hit points, player first" ("Haydut · Can 7/11 · Ayakta").
12. `artifacts/ai-dnd-experience/tests/dilim0-ui.test.mjs` "the strip reuses the combat panel status words" ("Can 0/11 · Bilinçsiz", "Can \d+/11 · Teslim oldu").
Liveness (hp > 0 → health word): `action-suggestions.test.mjs` "combat suggestions require the player turn and a live target"; `combat-ui-contract.test.mjs` (`retainCombatTarget` dead target, `current_hp: 0`); `courtyard-help.test.mjs` "help is absent without the current observable living encounter" (`npcs[0].current_hp = 0`).
Decided by the T1 run (recorded old-save HTTP dumps; may compare fresh responses with HP-bearing oracles): `test_roadmap_c06_barbarian_level4_http`, `test_roadmap_c06_nondex_asi_http`, `test_roadmap_c10_primal_knowledge_http`, `test_roadmap_c19_font_http`. Not affected (engine dicts or player target, checked): `test_weapon_attack`, `test_death_bounded` (player target), `test_death_system`, `test_species_traits`, root `test_combat*.py`/`test_sessions.py`, `test_event_fields_4c1` (save serializer), `test_campaign_api` (no HP assertion; its fixture gets the new assertions in T1).

## Review Focus

1. A non-player HP number nested in a free-form dict (`economy_steps[].result`, species `effects.turn_end[]`, Dragonborn `targets[]`, `resolution`) reaches the browser → none may; pinned by `test_no_enemy_hp_number_anywhere_in_the_turn_response` (T1).
2. An enemy's attack on the player → the player's "Önce/Sonra" HP window still shows numbers; pinned in `test_enemy_attack_result_hides_enemy_hp_but_keeps_damage` (T1).
3. Odd and tiny maxima (7 HP at 4 and 3; 1/1; 1/2) and exactly half → words follow `current <= max/2`; pinned by `test_health_word_thresholds` (T1).
4. Bonus Action already spent while class options exist → `bonus_action_available` false and the UI line says "kullanıldı"; pinned by `test_bonus_action_spent_closes_every_option` (T2).
5. Withdraw when the OA drops the player, after Disengage, or beyond the movement left → walk stops in reach / no OA / nothing spent; pinned by three T3 tests. A second adjacent enemy does not swing (Ruling) — the reviewer checks the Ruling text is in the ledger.

## File map

- `ai-dnd/monster_combat.py` — add `health_state` (T1).
- `ai-dnd/api/schemas.py` — `CombatParticipantState` (T1), `EconomyStepInput` kinds + validator (T3).
- `ai-dnd/api/serializers.py` — participant projection, `_NPC_FIELDS`, `strip_enemy_hp`, `serialize_combat_result` (T1).
- `ai-dnd/api/main.py` — species-action response passes `strip_enemy_hp` (T1).
- `lib/api-spec/openapi.yaml` + regenerated `lib/api-zod/src/generated/`, `lib/api-client-react/src/generated/` (T1, T3).
- UI: `components/combat-panel.tsx`, `components/combat-status-strip.tsx`, `lib/combat-ui-contract.ts`, `lib/action-suggestions.ts`, `pages/game/story-column.tsx`, `components/courtyard-help.tsx`, `components/action-economy-panel.tsx` (T1 liveness, T2 line, T3 buttons), `artifacts/ai-dnd-web/src/pages/game-browser.tsx` (T1).
- `ai-dnd/action_economy.py` — `bonus_options`, projection (T2); dispatch, Disengage, result narration (T3).
- `ai-dnd/spell_scope.py` — `healing_word_reason` (T2).
- `ai-dnd/combat_lifecycle.py` — `opportunity_attack`, `withdraw` (T3); `ai-dnd/monster_sense.py` — `_opportunity_attack` delegates (T3).
- Journeys: `ai-dnd/api/tests/journeys/{schema.py,runner.py,report.py,scenarios/97_kervan_savasi.json}` (T4).
- New tests: `ai-dnd/api/tests/test_bs_enemy_health.py` (T1), `test_bs_bonus_actions.py` (T2), `test_bs_approach_withdraw.py` (T3); `artifacts/ai-dnd-experience/tests/bs-combat-data.test.mjs` (T1-T3).
- `docs/agents/onay-listesi-20261115.md` new section 6 (T1, T3 if needed).

Order: T1 → T2 → T3 → T4, sequential (T1/T2/T3 share `action-economy-panel.tsx`, `action_economy.py`, `schemas.py`/`openapi.yaml`; overlap rule forbids parallel implementers).

---

### Task 1: Health word; enemy HP numbers leave every API surface (contract change)

Model: implementer Sonnet; independent review **Opus** (save surface Ruling). Slot run label `bs-t1`.

**Files:**
- Modify: `ai-dnd/monster_combat.py`, `ai-dnd/api/schemas.py` (`CombatParticipantState`), `ai-dnd/api/serializers.py` (`_NPC_FIELDS`, `_NPC_NULLABLE_REQUIRED_FIELDS`, `serialize_combat_state`, `serialize_combat_result`, npcs list in `serialize_session_state`), `ai-dnd/api/main.py` (species-action route `resolve_species_trait_action`), `lib/api-spec/openapi.yaml` (`CombatParticipantState`, `GameNpc`, descriptions on `CombatAttackResult`/`CombatTurnResult` `target_hp_*`), generated clients (codegen only), the 7 UI files above, `artifacts/ai-dnd-web/src/pages/game-browser.tsx`.
- Test: create `ai-dnd/api/tests/test_bs_enemy_health.py`, `artifacts/ai-dnd-experience/tests/bs-combat-data.test.mjs`; rewrite the 12 + 3 tests listed above.

**Interfaces:**
- Produces: `monster_combat.health_state(current_hp: int, max_hp: int) -> Literal["saglam","yarali","agir_yarali","dustu"]`; `serializers.strip_enemy_hp(value: Any) -> Any` (returns a scrubbed deep copy; a mapping whose `target_id` or `target` is a str other than `"player"` loses `target_hp_before`, `target_hp_after`, `hp_before`, `hp_after`); participant record field `health_state` (all kinds); `GameNpc.health_state: str | null`. UI: `healthStateLabel(value: string | null | undefined): string | undefined` exported from `components/combat-panel.tsx`; `isLiveEnemy(p: {kind: string; status: string; health_state?: string | null}): boolean` exported from `lib/combat-ui-contract.ts` (used by the 4 participant liveness sites).

- [ ] **Step 1: Write the failing Python tests** in `test_bs_enemy_health.py` (combat via `api.tests.test_combat_lifecycle.ready(api.tests.test_campaign_time.scene())`; HTTP tests reuse the `test_combat_lifecycle` async harness and wrap campaign creation in `fixed_town(self, 1601)`):

```python
def test_health_word_thresholds(self):
    cases = {(10, 10): "saglam", (9, 10): "yarali", (6, 10): "yarali", (5, 10): "agir_yarali",
             (1, 10): "agir_yarali", (0, 10): "dustu", (4, 7): "yarali", (3, 7): "agir_yarali",
             (1, 1): "saglam", (1, 2): "agir_yarali"}
    for (cur, mx), word in cases.items():
        self.assertEqual(monster_combat.health_state(cur, mx), word, (cur, mx))

def test_enemy_health_is_a_state_word_not_a_number(self):
    session, npc = ready(v1.scene())
    npc["current_hp"] = npc["max_hp"] // 2          # engine keeps the number
    session._sync_combat_participant_records(session.world_state["combat"])
    state = serializers.serialize_session_state(session)
    enemy = next(r for r in state["combat"]["participant_records"] if r["id"] == npc["id"])
    player = next(r for r in state["combat"]["participant_records"] if r["id"] == "player")
    self.assertNotIn("current_hp", enemy); self.assertNotIn("max_hp", enemy)
    self.assertEqual(enemy["health_state"], "agir_yarali")
    self.assertEqual((player["current_hp"], player["max_hp"]),
                     (session.character["current_hp"], session.character["max_hp"]))
    listed = next(n for n in state["npcs"] if n["id"] == npc["id"])
    self.assertNotIn("current_hp", listed); self.assertNotIn("max_hp", listed)
    self.assertEqual(listed["health_state"], "agir_yarali")
    self.assertEqual(npc["current_hp"], npc["max_hp"] // 2)   # save truth untouched
```

`test_enemy_attack_result_hides_enemy_hp_but_keeps_damage`: feed `serializers.serialize_combat_result` the mock `action_result` shape of `test_campaign_api.test_attack_turn_returns_only_safe_structured_combat_result` (npc target `target_hp_before: 14, target_hp_after: 7, damage: 7`; `enemy_action` targeting `"player"` with `11 → 9`) plus `economy_steps=[{"kind": "magic", "result": {"target_id": "npc_bandit", "damage": 3, "hp_before": 7, "hp_after": 4}}]` and a Dragonborn-style `{"targets": [{"target_id": "npc_bandit", "target_hp_after": 0, "damage": 5}]}` inside a step; assert: top-level has `damage == 7` and no `target_hp_*`; `enemy_action` keeps `11`/`9`; the magic step result has `damage == 3` and no `hp_before`/`hp_after`; the targets item has `damage == 5` and no `target_hp_after`.

`test_no_enemy_hp_number_anywhere_in_the_turn_response`: one real attack turn through `/api/game/sessions/{sid}/turn` with `combat_action` `{"steps": [{"kind": "attack", "target_id": <npc>}]}` (patch `game.roll_attack`→20, `game.roll_damage`→3), then `GET` campaign detail; walk both JSON bodies recursively and assert: no mapping whose `id`, `target_id` or `target` is a combat NPC id holds any of `current_hp, max_hp, target_hp_before, target_hp_after, hp_before, hp_after`; `state["npcs"][*]` has no `current_hp`/`max_hp`; and `damage == 3` is present in `combat_result`.

`test_species_action_response_hides_enemy_hp`: covered by the rewrite of `test_species_action_quest_evidence` (Step 6), not duplicated.

- [ ] **Step 2: Write the failing UI test** `bs-combat-data.test.mjs` (same render harness as `combat-panel.test.mjs` / `dilim0-ui.test.mjs`): an active fight with player 12/14 and npc `{health_state: 'agir_yarali'}` (no numbers) renders `combat-player-hp` "12 / 14", `combat-opponent-npc_bandit-health` "Ağır yaralı", and no `combat-opponent-npc_bandit-hp`; the status strip renders `Haydut · Ağır yaralı · Ayakta`; `isLiveEnemy` is false for `{kind:'npc', status:'active', health_state:'dustu'}` and for `status:'surrendered'`, true for `{status:'active', health_state:'yarali'}`.

- [ ] **Step 3: Run RED.** `bash C:/Users/Kadir/Desktop/AI-DND-TOOLS/slot.sh <N> AI-DND-k2-bs-savas-verisi test bs-t1-red 1200 api.tests.test_bs_enemy_health api.tests.test_journey_runner api.tests.test_journey_report api.tests.test_journey_schema api.tests.test_journeys` → the 4 new tests FAIL (AttributeError `health_state` / `current_hp` present); neighbours green. Node: copy `content/names` into the slot web copy (D-306), then `slot.sh <N> AI-DND-k2-bs-savas-verisi node` → the new file fails, others at baseline.

- [ ] **Step 4: Implement the engine side.** `monster_combat.health_state` (Ruling thresholds). `CombatParticipantState`: `current_hp: int | None = Field(default=None, ge=0, exclude_if=lambda v: v is None)`, `max_hp: int | None = Field(default=None, ge=1, exclude_if=...)`, `health_state: Literal["saglam","yarali","agir_yarali","dustu"]`, plus a `model_validator(mode="after")`: `kind == "player"` requires both numbers, `kind == "npc"` forbids them. `serialize_combat_state`: project `current_hp`/`max_hp` only for `kind == "player"`, add `health_state` from the record's numbers for every record. `_NPC_FIELDS`/`_NPC_NULLABLE_REQUIRED_FIELDS`: drop `max_hp`, `current_hp`; add `health_state` computed in the npcs list (None unless both are ints). `serialize_combat_result`: apply `strip_enemy_hp` to `projected` (and to `enemy_action`/`enemy_actions`) before `CombatTurnResult.model_validate`. `main.py` species-action route: `result=SpeciesTraitActionResult.model_validate(strip_enemy_hp(result))` (the engine `result` dict itself is not mutated).

- [ ] **Step 5: Contract and codegen.** `openapi.yaml`: `CombatParticipantState` gets `health_state` (string enum, required), `current_hp`/`max_hp` leave `required` with description "player only"; `GameNpc` drops `max_hp`/`current_hp` (properties and required) and gets `health_state` (`[string, 'null']` enum + null, required); `target_hp_before/after` descriptions say "only when the target is the player". Run `bash C:/Users/Kadir/Desktop/AI-DND-TOOLS/slot.sh <N> AI-DND-k2-bs-savas-verisi codegen` → `CODEGEN_OK`.

- [ ] **Step 6: UI and test rewrites.** `combat-panel.tsx`: `healthStateLabel`; `CombatantCard` shows `HealthMetric` for the player and a `HealthWord` (`data-testid={`${testPrefix}-health`}`) for opponents. `combat-status-strip.tsx`: player `Can x/y`, npc `{name} · {healthStateLabel} · {status}`. The 4 participant liveness sites call `isLiveEnemy`; `courtyard-help.tsx` uses the courtyard Ruling; `game-browser.tsx` shows `healthStateLabel(npc.health_state)` instead of `Can: x/y`. Rewrite the 12 + 3 tests at equal strictness: `target_hp_after == 0` → `assertNotIn("target_hp_after", r)` **and** the target's public `health_state == "dustu"` (from the same response's `state.npcs`/participant record; in `reject_exit` from `receipt["response"]["state"]`) **and**, where the test has the session, engine `current_hp == 0`; `before == after` (lifecycle miss) → both keys absent, public word unchanged, engine `current_hp` equal to its value before the turn; species radiance → no `target_hp_after` in each `turn_end` entry and the foe's public `health_state == "dustu"`; JS "2 / 12" → "Ağır yaralı" and `doesNotMatch(/2 \/ 12/)`; strip "Can 7/11" → "Yaralı", "Can 0/11 · Bilinçsiz" → "Düştü · Bilinçsiz", "Can \d+/11 · Teslim oldu" → `(Sağlam|Yaralı|Ağır yaralı) · Teslim oldu`; liveness fixtures get `health_state`, their hp-0 case becomes `health_state: 'dustu'`. Add to `test_campaign_api.test_attack_turn_returns_only_safe_structured_combat_result`: `assertNotIn("target_hp_before", result)` and `result["enemy_action"]["target_hp_after"] == 9`.

- [ ] **Step 7: Run GREEN.** `slot.sh <N> AI-DND-k2-bs-savas-verisi test bs-t1 2400 api.tests.test_bs_enemy_health api.tests.test_contract_parity api.tests.test_campaign_api api.tests.test_campaign_time_edges api.tests.test_combat_lifecycle api.tests.test_species_action_quest_evidence api.tests.test_death_bounded api.tests.test_roadmap_c06_barbarian_level4_http api.tests.test_roadmap_c06_nondex_asi_http api.tests.test_roadmap_c10_primal_knowledge_http api.tests.test_roadmap_c19_font_http api.tests.test_journey_runner api.tests.test_journey_report api.tests.test_journey_schema api.tests.test_journeys` → all PASS. A failing c06/c10/c19 HTTP test is rewritten at equal strictness (oracle compares the word instead of the number) and added to the list. `slot.sh <N> ... node` (after D-306 copy) → only D-078's 6 known breaks. Record wall time in the ledger.

- [ ] **Step 8: Approval list.** Add `## 6. BS (dal task/bs-savas-verisi-20261116): düşman canı sayısı API'den kalktı (K16)` to `docs/agents/onay-listesi-20261115.md`: one row per rewritten test (file::name, what changed); mark the two `dilim0-ui` strip tests and the `combat-panel` HP test "gevşetme olabilir" (a number became a word by design); the Python `== 0 → dustu` rewrites are equal boundary. Write the Rulings of this plan to the ledger.

- [ ] **Step 9: Commit.**

```bash
git add ai-dnd/monster_combat.py ai-dnd/api/schemas.py ai-dnd/api/serializers.py ai-dnd/api/main.py lib/api-spec/openapi.yaml lib/api-zod/src/generated lib/api-client-react/src/generated artifacts/ai-dnd-experience/src artifacts/ai-dnd-web/src/pages/game-browser.tsx ai-dnd/api/tests artifacts/ai-dnd-experience/tests docs/agents/onay-listesi-20261115.md
git commit -m "BS T1: enemy health is a state word; enemy HP numbers leave every API response (K16)"
```

### Task 2: Bonus action list counts class features and Bonus-Action spells

Model: implementer Sonnet; review Sonnet. No contract change (`action_economy` is a free dict). Label `bs-t2`.

**Files:**
- Modify: `ai-dnd/action_economy.py` (`bonus_options`, `projection`), `ai-dnd/spell_scope.py` (`healing_word_reason`), `artifacts/ai-dnd-experience/src/components/action-economy-panel.tsx` (Bonus eylem line; `bonus_options` in the local resource type).
- Test: create `ai-dnd/api/tests/test_bs_bonus_actions.py`; extend `bs-combat-data.test.mjs`.

**Interfaces:**
- Consumes: each module's `projection(session)` availability (`rogue_features.projection` `cunning_action.dash/disengage`, `steady_aim`; `fighter_features.projection` `second_wind.activate`; `barbarian_rage.projection` `activate`, `extend`; `monk_features.projection` `martial_arts_strike`, `flurry_of_blows`, `patient_defense`, `step_of_the_wind`; `paladin_features.projection` `lay_on_hands.activate`, `divine_sense.activate`, `divine_smite.activate`), `sorcery_points.quickened_availability(session)`.
- Produces: `action_economy.bonus_options(session, actor) -> list[dict]`, each `{"id": str, "source": "species"|"class"|"spell", "available": bool, "reason": str | None}`, `[]` for non-player; projection row key `bonus_options`; `bonus_action_available = able and current and not bonus_action_spent and (bool(bonus_rules) or any(o["available"] for o in bonus_options) or any bonus grant remaining)`. `spell_scope.healing_word_reason(session) -> str | None` (returns None when Healing Word can be cast as a Bonus Action now; `bonus_options` leaves out the `healing_word` entry entirely when Healing Word is not prepared).

- [ ] **Step 1: Write the failing tests** (build characters with the existing class fixtures of `test_roadmap_c14_fighter_*`, `test_roadmap_c18_rogue_features`, `test_roadmap_c10_*` rage, the monk and paladin test modules; combat via `ready`):
  - `test_class_bonus_actions_count_as_available`: Human Fighter 1 on its turn → `row["bonus_action_available"] is True`, `{"id": "second_wind", "source": "class", "available": True, "reason": None} in row["bonus_options"]`, `row["bonus_rules"] == []`.
  - `test_each_class_reports_its_bonus_options`: Rogue 2 → ids ⊇ {`cunning_action_dash`, `cunning_action_disengage`}; Barbarian 1 → `activate_rage`; Monk 1 → `martial_arts_strike`; Paladin 1 → `lay_on_hands`; Cleric 1 with Healing Word prepared and a slot → `healing_word` available.
  - `test_bonus_action_spent_closes_every_option`: Fighter after `{"kind": "second_wind", "resource": "bonus"}` → `bonus_action_available is False`, `second_wind` entry `available is False` with a non-empty reason.
  - `test_no_bonus_option_means_not_available`: Human Wizard 1 without Healing Word → `bonus_options == []`, `bonus_action_available is False`.
  - JS (`bs-combat-data.test.mjs`): resources `{bonus_action_available: true, bonus_rules: []}` → "Bonus eylem: hazır"; `{bonus_action_available: false}` with a Quickened projection `available: true` → "uygun yetenek yok".
- [ ] **Step 2: Run RED** `slot.sh <N> ... test bs-t2-red 1200 api.tests.test_bs_bonus_actions <neighbour set>` → new tests FAIL (`KeyError: 'bonus_options'`); node: new cases fail.
- [ ] **Step 3: Implement** `bonus_options` (species entries from `bonus_rules` as `available: True`; class/spell entries only when the module projection is not None and the sub-block exists), `healing_word_reason` (same checks `spell_scope.cast` does for a Bonus-Action spell — prepared, slot of level ≥ 1 left, one-slot-per-turn rule, `bonus_action_spent`, `validate_actor`; existing reason codes only), projection key and formula; UI line 171 reads only `resources.bonus_action_available`.
- [ ] **Step 4: Run GREEN** `slot.sh <N> ... test bs-t2 1800 api.tests.test_bs_bonus_actions api.tests.test_action_economy api.tests.test_roadmap_c19_quickened_http api.tests.test_bs_enemy_health <neighbour set>` → PASS; node → baseline. If an existing test pinned `bonus_action_available False` for a class character (e.g. `test_action_economy.py` line ~32), rewrite at equal strictness and add to approval list section 6 marked "gevşetme olabilir".
- [ ] **Step 5: Commit** `git add ai-dnd/action_economy.py ai-dnd/spell_scope.py artifacts/ai-dnd-experience/src/components/action-economy-panel.tsx ai-dnd/api/tests/test_bs_bonus_actions.py artifacts/ai-dnd-experience/tests/bs-combat-data.test.mjs` (+ any rewritten test and the approval list) → `git commit -m "BS T2: bonus action list counts class features and Bonus-Action spells"`.

### Task 3: Approach and withdraw as structured actions; the player's Disengage

Model: implementer Sonnet; review Sonnet (contract change: `EconomyStepInput`). Label `bs-t3`.

**Files:**
- Modify: `ai-dnd/api/schemas.py` (`EconomyStepInput.kind` Literal + validator), `lib/api-spec/openapi.yaml` (`EconomyStepInput` enum), generated clients, `ai-dnd/action_economy.py` (dispatch branches for `approach`, `withdraw`, `disengage`; `legal_actions` "not connected" set loses `disengage`; result narration beside the `move` branch), `ai-dnd/combat_lifecycle.py` (`opportunity_attack`, `withdraw`), `ai-dnd/monster_sense.py` (`_opportunity_attack` delegates), `artifacts/ai-dnd-experience/src/components/action-economy-panel.tsx` (buttons).
- Test: create `ai-dnd/api/tests/test_bs_approach_withdraw.py`; extend `bs-combat-data.test.mjs`.

**Interfaces:**
- Consumes: `combat_lifecycle.approach(session, target_id, *, named) -> ApproachResult`; `action_economy.move`; `weapon_attack.pair`, `weapon_attack.resolve(..., origin="reaction")`, `weapon_attack.target_sees_attacker`; `monster_capabilities.capabilities`; `spell_scope.opportunity_attacks_blocked`; `action_economy.can_act`, `executing`.
- Produces: `combat_lifecycle.opportunity_attack(session, npc_id: str) -> dict | None` (the checks now in `monster_sense._opportunity_attack`: participant, enemy relationship, `can_act`, Reaction unspent, player not `disengaging`, not blocked, sees the player, has a melee capability; resolves one melee attack and spends the Reaction; returns the `weapon_attack.resolve` result or None); `monster_sense._opportunity_attack(session) -> str | None` keeps its text, built from `opportunity_attack(session, NPC_ID)`. `combat_lifecycle.withdraw(session, target_id: str, distance_ft: int) -> dict` → `{"kind": "withdraw", "target_id", "moved_ft", "distance_ft", "opportunity_attack": dict | None}`. Step kinds `approach` (`target_id` required; result `{"kind": "approach", "target_id", "status": "moved"|"short", "moved_ft", "left_ft"}`), `withdraw` (`target_id`, `distance_ft` ≥ 1 required), `disengage` (no fields; result `{"kind": "disengage"}`).

- [ ] **Step 1: Write the failing tests** (setup: `ready(v1.scene())` with a second hostile `archer` at `distance_ft` 30, or the `06_combat_actions` setup as `test_combat_approach.py` does):
  - `test_approach_and_withdraw_are_structured_actions`: `{"kind": "approach", "target_id": "archer"}` → movement used 25, archer distance 5, narration contains "25 fit ilerlersin; Okçu artık yanında"; then `{"kind": "withdraw", "target_id": "archer", "distance_ft": 5}` with `game.roll_attack`/`roll_d20` patched to miss → archer distance 10, archer `reaction_spent is True`, result `opportunity_attack["hit"] is False`, player movement used 30.
  - `test_withdraw_after_disengage_draws_no_opportunity_attack`: `[{"kind": "disengage"}, {"kind": "withdraw", "target_id": <adjacent>, "distance_ft": 10}]` → `opportunity_attack is None`, target Reaction unspent, base action spent; `legal_actions` row for `disengage` was `legal: True` before.
  - `test_withdraw_beyond_movement_is_refused_and_changes_nothing`: `distance_ft` = speed + 5 → `movement_unavailable`, distance and `movement_used` unchanged, no attack rolled.
  - `test_opportunity_attack_that_drops_the_player_stops_the_walk`: player at 1 HP, OA patched to hit → player unconscious, target distance still 5.
  - `test_approach_needs_a_fight_participant`: unknown `target_id` → `invalid_combat_target`, nothing spent.
  - JS: the panel renders "Yaklaş" (sends `{kind:'approach', target_id}`), "Uzaklaş" (sends `{kind:'withdraw', target_id, distance_ft}`), "Geri çekil" / Disengage (sends `{kind:'disengage'}`, disabled unless `legal('disengage')`); Yaklaş/Uzaklaş disabled without a target or with `movement_remaining <= 0`.
- [ ] **Step 2: Run RED** `slot.sh <N> ... test bs-t3-red 1200 api.tests.test_bs_approach_withdraw <neighbour set>` → FAIL (schema rejects the kinds); node: new cases fail.
- [ ] **Step 3: Implement.** Schema Literal + validator (approach: `target_id` required, no `distance_ft`; withdraw: both required; disengage: no extra field); openapi enum; codegen (`CODEGEN_OK`). Dispatch: `approach` → `combat_lifecycle.approach(session, target_id, named=False)` (`not_a_participant` → `fail("invalid_combat_target", ...)`); narration reuses `_approach_turn`'s words (`"{moved} fit ilerlersin; {name} artık yanında."`, `"{name} zaten yanında."`, short → `refusals.text_for("approach_short", left=...)`). `disengage` → `consume_action(session, "player", "disengage")`, set `ensure(session)["player"]["disengaging"] = True`; narration "Eylemini Disengage'e harcarsın; bu tur hareketin fırsat saldırısı doğurmaz.". `withdraw` per Rulings: refuse the courtyard Yolcu; `old = weapon_attack.pair(session, "player", target_id)["distance_ft"]`; `move(session, "player", distance_ft)`; if `old <= 5 < old + distance_ft` call `opportunity_attack`; if the player can no longer act, keep `old`; else write `old + distance_ft` where `pair()` reads it (the `attack_environment.pairs` entry if present, else the NPC's `distance_ft`); narration `"{distance_ft} fit geri çekilirsin; {name} artık {new} fit uzakta."` plus the OA line. `monster_sense._opportunity_attack` delegates (its D-200 tests must stay green).
- [ ] **Step 4: Run GREEN** `slot.sh <N> ... test bs-t3 2400 api.tests.test_bs_approach_withdraw api.tests.test_combat_approach api.tests.test_combat_move_accuracy api.tests.test_flee_movement_contract api.tests.test_roadmap_c10_fast_movement api.tests.test_contract_parity api.tests.test_action_economy api.tests.test_roadmap_c18_rogue_features api.tests.test_d200_leaving_reach_opportunity_attack api.tests.test_dilim4c_spell_resolvers api.tests.test_roadmap_c15_monk_features <neighbour set>` → PASS; node → baseline.
- [ ] **Step 5: Commit** explicit paths (schemas, openapi, generated dirs, action_economy, combat_lifecycle, monster_sense, panel, the two test files) → `git commit -m "BS T3: approach and withdraw are structured actions; the player's Disengage is wired (2024 OA rule)"`.

### Task 4: Journey scenario 97 "S-kervan" (caravan fight)

Model: implementer Sonnet; review Sonnet. Label `bs-t4`.

**Files:**
- Create: `ai-dnd/api/tests/journeys/scenarios/97_kervan_savasi.json`.
- Modify: `ai-dnd/api/tests/journeys/schema.py` (`EXPECT_KEYS`, validators, `_SUBSET_KEYS` gets `kisi_durum`), `runner.py` (`read_observed` + docstring), `report.py` (`_KINDS` "Savaş eylemleri" gets `"97"`), `ai-dnd/api/tests/test_journey_schema.py` (the documented-keys list and one key test).

**Interfaces:**
- Consumes: public state `combat.participant_records[].health_state` (T1), `combat.action_economy.actors.player.bonus_options` (T2), step kinds `approach` (T3).
- Produces: expect `kisi_durum: {npc_id: word}` (subset; values in the 4 ids) read from `serializers.serialize_session_state(session)["combat"]["participant_records"]` for `kind == "npc"`; expect `bonus: [ids]` = sorted ids with `available: True` from the same state (None outside a fight).

- [ ] **Step 1: Write the failing tests and scenario.** `test_journey_schema`: `test_kisi_durum_and_bonus_are_checked` — a bad word (`"yarı"`) and a non-list `bonus` are rejected naming the key; `check_expect({"kisi_durum": {"okcu": "saglam"}}, {"kisi_durum": {"okcu": "saglam", "x": "dustu"}}) == []`; a wrong word yields `"kisi_durum.okcu: beklenen saglam, gözlenen yarali"`. Scenario `97_kervan_savasi.json`: title "S-kervan: kervan baskını; can sözcükle, yaklaşma ve bonus eylem"; setup copied from `06_combat_actions` (Fighter 3 champion Carius, same campaign_start) with `"seed": 1`, `"campaign_seed": 97`, npcs `yolkesen` "Yol kesen" 40/40 5 ft hostile, `okcu` "Kervan okçusu" 30/30 30 ft hostile, `yarali_baskinci` "Yaralı baskıncı" 9/20 20 ft hostile. Steps: (1) scripted attack on `yolkesen` → `savas: true`, `kisi_durum: {"okcu": "saglam", "yarali_baskinci": "agir_yarali"}`, `yasak_metin: ["30/30", "9/20"]`; (2) `combat_action {"steps": [{"kind": "approach", "target_id": "okcu"}]}` → `hareket: 25`, `gerekli_metin: "artık yanında"`, `bonus: ["second_wind"]`; (3) `combat_action {"steps": [{"kind": "second_wind", "resource": "bonus"}]}` → `gerekli_metin: "İkinci Nefes"`, `bonus: []`; (4) `{"kind": "end_turn"}` → `savas: true`.
- [ ] **Step 2: Run RED** `slot.sh <N> ... test bs-t4-red 1800 api.tests.test_journey_schema api.tests.test_journeys api.tests.test_journey_runner api.tests.test_journey_report` → schema test FAILS (unknown key), scenario 97 fails to load.
- [ ] **Step 3: Implement** the two keys (schema, runner) and `"97"` in `_KINDS`. If the fixed-seed run drops the player before step 3, raise the player's setup HP in the scenario (not the expectations) and note it in the ledger.
- [ ] **Step 4: Run GREEN** same modules plus `api.tests.test_bs_enemy_health api.tests.test_bs_bonus_actions api.tests.test_bs_approach_withdraw` → PASS; report table lists 97 under "Savaş eylemleri".
- [ ] **Step 5: Commit** explicit paths → `git commit -m "BS T4: journey 97 caravan fight (health words, approach, bonus action)"`.

### Closing (after T4)

- [ ] `graphify update .` in the worktree (local only, not committed).
- [ ] Ledger: per-task wall times, Rulings, parks (Dodge `legal_actions` mismatch; Light-weapon extra attack not in `bonus_options`), "oynayış bekliyor" (Kadir's check: in a fight the "Bonus eylem" line matches the buttons; enemy cards show words).
- [ ] Full suite is not run per task; BS is not a gate milestone in the master plan (the engine gate comes after B3a).
