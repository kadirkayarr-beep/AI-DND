# Desloppify puan düşürenler — salt okunur denetim (2026-11-25, main bdbf0e8b)

Puan: overall 63.3 = 100 − 36.7 kayıp. Model, aracın kendi ağırlıklarıyla (core.py) yeniden hesaplandı: 63.29 (araç 63.3) — eşleşiyor.

## Araç kaynaklı (kod sorunu değil)
1. 580 'unused' kaydı deferred ve bayat (son görülme 2026-11-24 16:32; bugün `ruff --select F401` game.py için 'All checks passed'). 417'si game.py `# noqa: F401` yeniden dışa aktarma satırı. Deferred hâlâ başarısız sayılıyor. Etki: Code quality 63.0 → ~86.6, overall ~+1.0. Düzeltme: araç durumu (reopen + rescan), kod değişmez.
2. Desloppify `from game_parts.X import` ve `import adventure.projection` gibi import'ları çözmüyor: orphaned örneklerinin 27/29'u false/partly, test_coverage örneklerinin 10/10'u false/partly. Test health (50.6, −2.06 puan) ve Code quality (orphaned) bundan şişiyor. Düzeltme: tarama kökü/kaynak yolu ayarı, doğrulanmadı.

## Puan kaybı tablosu (overall puanı)

| kayıp | boyut | skor | tür |
|---|---|---|---|
| 7.78 | Mid elegance | 42 | öznel w22 |
| 6.44 | High elegance | 52 | öznel w22 |
| 3.29 | Low elegance | 55 | öznel w12 |
| 2.93 | Design coherence | 52 | öznel w10 |
| 2.32 | File health | 72.2 | mekanik |
| 2.2 | Abstraction fit | 55 | öznel w8 |
| 2.12 | Type safety | 71 | öznel w12 |
| 2.06 | Test health | 50.6 | mekanik |
| 1.54 | Code quality | 63 | mekanik |
| 1.46 | Structure nav | 52 | öznel w5 |
| 1.32 | Contracts | 82 | öznel w12 |
| 0.73 | Logic clarity | 80 | öznel w6 |
| 0.53 | Error consistency | 71 | öznel w3 |
| 0.39 | Naming quality | 68 | öznel w2 |
| 0.38 | Cross-module arch | 38 | öznel w1 |
| 1.31 | diğer 9 küçük boyut |  |  |

## Mekanik bulgular: sayı ve doğrulama oranı (örneklem)

| dedektör | açık | örneklem real/partly/false |
|---|---|---|
| smells | 456 | 5/13/6 |
| structural | 326 | 0/0/0 |
| security | 206 | 0/1/18 |
| test_coverage | 124 | 0/5/5 |
| dict_keys | 112 | 0/0/20 |
| signature | 96 | 0/0/6 |
| orphaned | 29 | 2/16/11 |
| global_mutable_config | 19 | 0/12/7 |
| unused | 7 | 7/0/0 |
| flat_dirs | 5 | 2/3/0 |
| props | 5 | 0/5/0 |
| dupes | 4 | 1/3/0 |
| cycles | 2 | 1/1/0 |
| private_imports | 2 | 2/0/0 |
| facade | 1 | 0/1/0 |

structural (326 'Large file'): sayım, doğrulama gerekmez; 208'i test dosyası.

## Öznel inceleme bulguları (65, hepsi tek tek doğrulandı)

- **abstraction_fitness** [real, large, para/kayıt/GeriAl] _finish_turn and _tf_* helpers pass 19-33 keyword parameters, splitting one function along parameter lists  
  Kanıt: game_parts/turn_finish.py:186 _finish_turn has ~33 kw-only params, sole caller turn.py:881; _tf_build_resolved_turn :10 takes 19 kwargs and renames narration->fallback_response, result->raw_result
- **abstraction_fitness** [real, large, para/kayıt/GeriAl] game_parts modules call their own siblings through the game hub module (~2978 game.X refs) instead of direct imports  
  Kanıt: game_parts/turn_finish.py:192-197 calls game._tf_first_guard/_tf_is_experimental/_tf_campaign_time defined at turn_finish.py:113-173; lore.py:44-56 calls game._empty_lore_authority_context defined at lore.py:24; 2978 game.X refs; game.py:66-356 re-exports with noqa F401. Late binding is likely relied on by monkeypatch tests, so unwinding is risky
- **abstraction_fitness** [real, medium] The entire game module object is passed as an argument (sys.modules['game']) to act as a context bag  
  Kanıt: ai-dnd/game_parts/turn_front.py:705 and turn.py:2058 pass sys.modules["game"]; arrival_narration.py:221 arrive(game,...) uses about 8 members (game._session, _split_sentences_keep_speech, NARRATOR_VOICE, ollama, _extract_json_object, ollama_response_content, finalize_narration, _job_news_line), not 2-3 as claimed, so the narrow protocol is bigger.
- **ai_generated_debt** [partly, medium] Several one-line pass-through wrappers duplicate existing functions without adding logic  
  Kanıt: grounded_action.py:46 fold, everyday_actions.py:39 _fold, grounded_action.py:426 _settlement, local_exploration.py:69 and monster_sense.py:47 _fail are true pass-throughs; but combat_flow.py:1342,1923-1929 wrappers bind game._session() (real session binding) and are re-exported via game.py:284
- **ai_generated_debt** [partly, medium, para/kayıt/GeriAl] api/main.py repeats the same except Exception / put_back / log / refuse_before_commit block across many handlers  
  Kanıt: ai-dnd/api/main.py has 14 'except Exception as error' sites (not ~20); only 9 put_back() and 12 refuse_before_commit(500...). Economic ones at 1121/1167/1181 are near-identical; 1796-1934 repeat a 5-line rollback block (_rollback_session + lore/metadata/journal/memory restore); 1211 and 2017 differ (commit-unconfirmed logic). A full uniform helper does not fit all.
- **api_surface_coherence** [partly, medium] Core campaign/state/undo routes return dict[str, Any] with no response model while sibling routes are typed  
  Kanıt: api/main.py: list_campaigns/create/get/resume/save already have response_model (CampaignSummary, CampaignSessionResponse, CampaignDetailResponse at 856-976) though return annotations are dict; resolve_ambient_event_action (2274) and undo (2083) typed too. Truly untyped (response_model=dict[str, Any]) only read_state 986-992, unresolved/status/abandon action routes 1035-1062; delete_campaign unverified
- **api_surface_coherence** [partly, medium, para/kayıt/GeriAl] economic_step has 7 positional params including an implicit exception-factory callable  
  Kanıt: ai-dnd/api/main.py:1083 nested def economic_step has 7 positional params, record/session/refuse_before_commit typed Any, called once at main.py:1378. True but low value; it is a closure inside the app factory, not a public API. Refactor sits in the money/receipt/undo path.
- **api_surface_coherence** [real, medium] Route registration functions take many Any-typed closure callbacks with inconsistent typing between modules  
  Kanıt: api/routes_quests.py:25-36 eight params typed Any, underscore-named public kwargs; api/routes_level_up.py:98-103 uses Callable types
- **api_surface_coherence** [real, medium] Error details share code/message keys but mix Turkish and English messages and ad hoc extra keys  
  Kanıt: api/main.py:693,701 Turkish messages vs :678,732,771 English; unresolved_action_id extra only at :772
- **authorization_consistency** [partly, small] Auth middleware skips every path not starting with /api unless local play mode is active  
  Kanıt: api/main.py:601 skips non-/api paths when not local play; true, but FastAPI( at :580 leaves default /docs,/openapi.json and no other non-/api routes found, so only API docs are exposed, no data; local mode authenticates all paths
- **authorization_consistency** [partly, medium] Public-route allowlist is a hand-maintained set of duplicated /api and /api/game alias strings, separate from route registration  
  Kanıt: api/main.py:2580-2591 _PUBLIC_API_PATHS has 5 alias pairs, used at main.py:601. Only 3 pairs (character-options, character-creation-catalog, campaign-start-options) registered in api/routes_catalog.py:16-38; health and logout are registered in main.py:775-787 (same file). Default is fail-closed (forgetting gives 401), so 'two files' and 'silently unauthenticated' are overstated; hand-list duplication is real.
- **authorization_consistency** [real, medium] Route aliasing is half-migrated: older routes keep /api and /api/game, newer ones (spellcasting/prepare, shop) only /api/game  
  Kanıt: routes_level_up.py:104-107 level-up has /api/game and hidden /api alias, shop at :117 only /api/game; routes_spells_read.py:17 and routes_spells_write.py:39 only /api/game; routes_quests.py:134-149 both prefixes
- **contract_coherence** [partly, small, para/kayıt/GeriAl] Getter family disagrees on explicit principal parameter (get_emergence_attempt and get_campaign_detail omit it)  
  Kanıt: campaign_store.py:1109 get_emergence_attempt uses _owner_pair(None) and session_manager.py:464 get_campaign_detail omits principal, as claimed; but _owner_pair (:629) falls back to ambient request principal by documented design (store docstring :221), so it is signature inconsistency, not an owner-scope hole
- **contract_coherence** [partly, small] get_campaign_detail reads like a pure getter but constructs a session and restores a campaign into it  
  Kanıt: ai-dnd/api/session_manager.py:463-476 get_campaign_detail builds a session via _session_factory() and restore_stored_campaign. True, but the session is a throwaway, nothing stored or mutated; single caller api/main.py:932 and no tests reference the name. Naming nit only.
- **convention_outlier** [partly, small] api/schemas.py is the only api module without `from __future__ import annotations` and gives no reason  
  Kanıt: ai-dnd/api/schemas.py:1 has no future import (true, 145 BaseModel classes). But api/__init__.py also lacks it (so 33/35, not 34/35). Also schemas.py:6 and :8 duplicate the same import line (extra smell). Fix is a one-line comment.
- **cross_module_architecture** [real, large, para/kayıt/GeriAl] Root engine modules import api.* while api.* imports game: no consistent dependency direction between engine and api  
  Kanıt: character_progression.py, class_tables.py, hit_dice.py, game_parts/*.py import api.*; api/session_manager.py, api/main.py, api/persistence/campaign_store.py `import game` — both directions exist
- **cross_module_architecture** [real, large, para/kayıt/GeriAl] api layer reaches into game via underscore-private functions  
  Kanıt: api/serializers.py:256,732; session_manager.py:279,540; main.py:1693 call game._underscore names; game.py has ~203 noqa:F401 re-exports
- **cross_module_architecture** [real, large, para/kayıt/GeriAl] game.py builds a module subclass with character-alias properties, swaps sys.modules[__name__].__class__, and runs initialize_game at import  
  Kanıt: game.py:1127-1132 default session + initialize_game at import; game.py:1159 sys.modules[__name__].__class__ = _GameModule (guard at 1158); game.py:1110-1124 wraps engine functions per session
- **cross_module_architecture** [real, large, para/kayıt/GeriAl] character_progression and class_progression/* form a 13-file import cycle managed by late imports  
  Kanıt: ai-dnd/character_progression.py:28-29 imports _barbarian_asi_options/_validate_primal_knowledge from class_progression.barbarian; barbarian.py:203,264 call core._barbarian_asi_options back; game_parts/savefile.py:179 also uses the underscore name. Cycle managed by late import at class_progression/__init__.py:36-40. '13 files' not counted.
- **cross_module_architecture** [real, small] api/tests/town_seed.py (123 importers) late-imports journeys.runner to dodge a cycle through test_campaign_api  
  Kanıt: ai-dnd/api/tests/town_seed.py:17-19 late-imports _campaign_seeded from journeys/runner.py:1245; runner.py:52 imports test_campaign_api. Test-only; 167 test files mention town_seed (claim said ~123).
- **dependency_health** [real, small] starlette imported directly (middleware/responses in tests and smoke scripts) but not declared; relies on fastapi transitive pin  
  Kanıt: pyproject.toml deps (fastapi, httpx, ... no starlette). Imports only in tests/smoke: api/tests/live_neverwinter_canon_smoke.py:204, c06_early_external_fixture_runtime.py:242. No starlette import in production code. uv.lock 1.7.0 claim not verified (lock read blocked).
- **design_coherence** [false, small] dismissed  
  Kanıt: A1.json entry itself is concern_verdict=dismissed (adventure/play.py size); no defect claimed
- **design_coherence** [false, small] dismissed  
  Kanıt: Entry is a dismissed concern, not a defect. Facts hold: api/dnd_2024_rules.py is 1364 lines with 15 top-level def/class; size is data-driven. Nothing to fix.
- **design_coherence** [real, large, para/kayıt/GeriAl] create_app is a 2006-line closure holding all routes; play_turn alone is ~846 lines mixing idempotency, locking, dispatch and persistence  
  Kanıt: api/main.py:559 create_app to ~2565; play_turn at :1234 spans to :2081 (~847 lines); 31 nested defs (claim 43 slightly high)
- **design_coherence** [real, large, para/kayıt/GeriAl] CampaignStore.save_campaign takes 11 params and validates five unrelated payload kinds inline over 287 lines  
  Kanıt: api/persistence/campaign_store.py:735 save_campaign has 10 params (claim says 11) and spans ~289 lines to :1024; file 1951 lines; _initialize 284-493 ~209 lines; get_campaign :1713 ~207 plausible
- **design_coherence** [real, large, para/kayıt/GeriAl] weapon_attack.prepare is a 355-line function doing validation, combat gating, condition checks, weapon resolution and unequip/hand logic  
  Kanıt: weapon_attack.py:401 prepare() runs to 757 (~357 lines), _resolve at 947 runs to ~1237 (~290 lines)
- **design_coherence** [real, small] dismissed  
  Kanıt: Dismissed entry, no claim to check; script ai-dnd/scripts/engine_split/blank_runs.py sys.exit(main()) CLI entry per its own reasoning (file not opened). Nothing to fix
- **design_coherence** [real, small] plan_living_world_turn is 308 lines with repeated early-return dict literals and triplicated procedural-entity collection  
  Kanıt: ai-dnd/game_parts/living_world_turn.py:322 plan_living_world_turn runs to ~629 (about 308 lines); identical early-return dict at lines 328-329, 344-345, 355-356; procedural_before built by three comprehensions at ~361-377 over locations/npcs/shops.
- **error_consistency** [real, small] narration.py validity checks catch Exception and mark the reply invalid without logging  
  Kanıt: game_parts/narration.py:1179 and :1220 bare `except Exception` set valid=False silently; :1318-1319 print() instead of logger
- **error_consistency** [real, small] intent.py classifier fallback returns {'intent':'unknown'} on any Exception and drops the error type  
  Kanıt: game_parts/intent.py:1366-1369 bare except Exception returns unknown, no note_cause; sibling branch at :1360 does call model_phase.note_cause
- **error_consistency** [real, large, para/kayıt/GeriAl] GameError root exists but api/main.py still catches bare Exception at ~19 sites, so input refusals and infrastructure failures are not distinguished  
  Kanıt: api/main.py has 18 `except Exception` (e.g. 1121,1167,1181,1211,1490,2213); no GameInputError/GameInfrastructureError import in api/main.py though game_errors.py:15-19 defines them and intent.py/equipment_economy.py use them
- **error_consistency** [real, small, para/kayıt/GeriAl] grounded_action.py still has several `except Exception` fallbacks that swallow errors with no log (only the quest-event one was fixed)  
  Kanıt: ai-dnd/grounded_action.py:1175 spend() `except Exception: return {}` (campaign time), :1285 _campaign_hour, :1719 knock path `public = {}`, :3421 _decide failure becomes 'defer' silently. No log in any. Quest-event catch at :3708 does log, as claimed.
- **high_level_elegance** [partly, large] game_parts modules named by split history (text_rules_a/b, *_steps, turn_cuts_common) rather than domain capability  
  Kanıt: text_rules_a/b are name-sequenced (920/982 lines) and turn_cuts_common.py is a 1-line constant; but only turn_front.py is 2000+ lines (2077), others 159-791. Tests name modules by path (test_engine_cut_tool.py:406-410, test_engine_parts_pilot.py:84-85) so renames touch tests
- **high_level_elegance** [real, medium] Tests, live smoke scripts, run_tests and acceptance scripts are interleaved with engine modules at ai-dnd root  
  Kanıt: ai-dnd root: 43 test_*/live_*/acceptance_test/run_tests files beside 147 .py (claim said 36; direction holds)
- **high_level_elegance** [real, large] Per-class feature modules live flat at root while class_progression is a package  
  Kanıt: flat root: barbarian_rage/fighter/monk/paladin/rogue_features.py, class_tables.py, dragonborn_breath.py, sorcery_points.py beside class_progression/ package (barbarian.py, fighter.py...)
- **incomplete_migration** [partly, medium, para/kayıt/GeriAl] Legacy catalog-quest code paths stay live though the shipped catalog is empty  
  Kanıt: adventure/models.py:7-12 documents sunset and ties it to catalog path; api/tests/test_legacy_quest_sunset.py pins it; quest_catalog.py:17 CATALOG = () empty. Branch is live code (transitions.py:35, models.py:108), not dead; only the no-date/no-owner point holds
- **incomplete_migration** [real, large, para/kayıt/GeriAl] game.py facade re-exports ~200 names while game_parts modules still import game back  
  Kanıt: game.py has 203 `noqa: F401`; game_parts/combat_flow.py:689 game._migrate_legacy_combat_state; game_parts/character_rules.py:1 `import game`
- **incomplete_migration** [real, small] default_lore_registry is documented deprecated yet used by production pack loading  
  Kanıt: api/lore_authority/registry.py:1191-1198 default_lore_registry docstring says Deprecated; just returns LoreRegistry.empty(). Used in prod at api/lore_authority/pack_loader.py:60,66; exported __init__.py:52,106; 5 test uses.
- **initialization_coupling** [partly, medium] Four modules each keep their own global _cache dict for lazily loaded content JSON, with no shared reset path  
  Kanıt: Four caches exist: capabilities.py:26, character_progression.py:44, class_tables.py:44, feat_rules.py:30. Copy policy differs: character_progression.py:100 returns shared object, class_tables.py:58 and feat_rules.py:37 deepcopy. But the EVIDENCE_ROOT point is wrong: capabilities._manifest (:30-32) caches the fixed _MANIFEST file, not EVIDENCE_ROOT (used only at :65), so test_roadmap_c01.py:44 patch does not stale it. character_progression.table reads classes/ dir, class_tables uses a separate dir (class_tables.py:7).
- **initialization_coupling** [real, medium] api.main builds a full app at import time; callers must set an env flag before importing to avoid a duplicate app  
  Kanıt: api/main.py:2594 import-time create_app() gated by env; api/local_play.py:218 sets flag before import; tests (c06_*_runtime.py:460, real_run.py:216) and .replit/README rely on api.main:app so a fix must keep that entrypoint
- **initialization_coupling** [real, large, para/kayıt/GeriAl] class_progression registry depends on a mid-module circular import and import-time module loop  
  Kanıt: ai-dnd/class_progression/__init__.py:36-40 does 'import character_progression  # noqa: E402,F401' then loops CLASS_MODULES with importlib.import_module at import time; the preceding comment states the order dependency. Same cycle as item 4; fixing it needs the shared-flow extraction.
- **logic_clarity** [real, small, para/kayıt/GeriAl] Control flow branches on str(EquipmentError) text and silently falls through on other errors  
  Kanıt: item_transfers.py:67-69 branches on str(error)=="magic_item_out_of_scope"; other EquipmentError falls through to line 70; :53-54 except EquipmentError: pass on materialize
- **logic_clarity** [real, small] Broad `except Exception: pass` hides failures of the venue-door check and silently changes routing  
  Kanıt: ai-dnd/grounded_action.py:3551-3557 `try: import exploration; if exploration._natural_venue_door_action(...)... except Exception: pass`. _natural_venue_door_action exists at exploration.py:539; exploration.py does not import grounded_action, so a top-level import looks feasible. Overlaps with entry 10 (same site).
- **low_level_elegance** [partly, medium, para/kayıt/GeriAl] Broad except-Exception fail-soft blocks with inline `import logging` are hand-repeated in grounded_action.py, turn_front.py and dialogue.py  
  Kanıt: grounded_action.py:3438 and :3710 inline `import logging` + .exception (true); counts 8/6/7 except Exception match; :3557 bare pass is a documented fail-soft (door probe); handlers already log in the main path, so claim of 'hand-repeated' overstated
- **low_level_elegance** [partly, medium, para/kayıt/GeriAl] Legacy-save and legacy-rule branches remain inside live functions although old saves are declared irrelevant  
  Kanıt: effect_lifecycle.py:82 legacy-save adapter and held_weapon.py:113 inline import exist; but held_weapon's 'legacy sword rule' (:121 _is_sword) is a live rule for non-catalog items, not just save compat; turn.py:~1665 comment is about conversation-memory selection, not a save adapter
- **low_level_elegance** [real, medium, para/kayıt/GeriAl] Legacy `ground_items` list is migrated by a normalizer while other modules still read the legacy key directly  
  Kanıt: places.py:102-121 _normalize_ground_items migrates list to by_location but leaves empty list; intent.py:587,629 and narration.py:994 read world_state['ground_items'] directly; narration.py:832 calls the normalizer
- **mid_level_elegance** [real, medium, para/kayıt/GeriAl] Turn rollback/refuse sequence is copy-pasted across many except handlers in api/main.py  
  Kanıt: api/main.py:1797,1829,1889,1936 each repeat _rollback_session + 5 manual field restores + logger.error + refuse_before_commit; a missed field means partial restore
- **mid_level_elegance** [real, large, para/kayıt/GeriAl] api/main.py mixes routing, snapshot/rollback, commit arbitration and response building in 2.5k lines  
  Kanıt: api/main.py is 2594 lines, 18 except Exception, 9 restore_turn_snapshot refs; put_back/refuse_before_commit choreography repeated at 1111-1216 (economic) and 1335-1407 (turn); routes_*.py modules exist for catalog/level_up/quests/species/spells
- **mid_level_elegance** [real, large, para/kayıt/GeriAl] game_parts modules import the `game` facade and call back into it, creating a circular, global-state handoff  
  Kanıt: ai-dnd/game.py has 203 'noqa: F401' re-export lines; 20+ game_parts modules start with 'import game' (e.g. turn_front.py, combat_flow.py); game_parts/turn_finish.py:11 uses game.ResolvedTurn though it is defined in game_parts/turn.py:29. turn_front uses game._session() 87 times.
- **mid_level_elegance** [real, large, para/kayıt/GeriAl] Step helpers return either a result or game._TURN_FALL_THROUGH, forcing boundary conditionals at every call site  
  Kanıt: game_parts/turn_cuts_common.py:1 `_TURN_FALL_THROUGH = object()`; game_parts/turn_front.py:243,247,283,287,324,352,406,409,438,442 repeat `if _exit is not game._TURN_FALL_THROUGH: return _exit`; turn_finish.py:57,275; turn_dispatch_steps.py:35,64,91,106,138. 94 occurrences repo-wide. Helpers use many keyword-only params (turn_finish.py:274).
- **naming_quality** [partly, large] game_parts modules named by sequence letter or pipeline position (text_rules_a/b, turn_front, turn_finish, *_steps) do not reveal content  
  Kanıt: text_rules_a.py:13-58 does hold Ollama parsing + speech span + environment look, names opaque; but turn_cuts_common.py is a 1-line file, and the 'five *_steps' exist (intent/living_world/narration/turn_dispatch/turn_front); pure rename churn
- **naming_quality** [partly, medium] Generic top-level names run/check/apply used for unrelated entry points  
  Kanıt: Defs exist as named: game_parts/terminal.py:4 run, incidents/attempts.py:165 run, incidents/faction.py:13 apply, scripts/development_checks.py:101 check, scripts/engine_split/cut_check.py:50 check. But all are called module-qualified (terminal.run at game.py:4, attempts.run at incidents/hooks.py:65, faction.apply in tests), so collisions are cosmetic. Low value.
- **naming_quality** [real, small] Helpers in turn_front_steps.py use opaque _fx_ prefix; _fx_skill_check and _fx_check_skill are near-identical names  
  Kanıt: ai-dnd/game_parts/turn_front_steps.py:28 _fx_skill_check and :89 _fx_check_skill; no other module defines _fx_ helpers beyond this file (12 there); prefix unexplained. Names are re-exported in game.py:492-493 and called in turn_front.py:305,323, so rename touches 3 files plus any surface lock JSON.
- **package_organization** [partly, medium, para/kayıt/GeriAl] incidents/ spreads 3215 LOC across 31 small files and reuses names from adventure/  
  Kanıt: incidents/ 31 files, 3215 LOC (exact); rewards.py and projection.py exist in both incidents/ and adventure/ (ls); but small cohesive files are a style choice, duplicate names are minor, low impact
- **package_organization** [partly, large] game_parts/ is an extraction of game.py with generic file names and no independent boundary  
  Kanıt: game_parts/ has 31 files, 24886 LOC (matches). text_rules_a.py (920 lines) and text_rules_b.py (982) have vague names, and turn_cuts_common.py is a 1-line file with only _TURN_FALL_THROUGH. But schemas.py (INTENT_TYPES etc.) and tables.py (RACES etc.) are reasonably named; avg_fan_in 0.0 not rechecked. Subfolder move is a big import churn guarded by engine_split lock tests.
- **package_organization** [real, large, para/kayıt/GeriAl] ai-dnd/ root holds 107 mixed-concern modules; thematic clusters belong in packages  
  Kanıt: ai-dnd/ root has 147 .py files (claim says 107, understated); spell_*/spells.py, *_features.py, equipment_*/weapon_*/gear/held_weapon, npc_*/dialogue_*, world_*/town_* clusters all present flat
- **package_organization** [real, medium] Test files, smoke runners and evidence scripts live beside production modules or reach into them from docs/  
  Kanıt: ~38 test_*.py at ai-dnd root (test_sessions.py, test_shops.py, test_spells_v1.py ...) vs 742 in api/tests; run_tests.py:19-30 TESTS tuple lists them by name; live_*_smoke.py and run_tests.py at root; docs/evidence/qwen-live-replay-20261023/live_qwen_run.py:29-33 imports api.*. Not orphans: moving needs run_tests.py, test_engine_patch_census.py:61 and docs refs updated
- **package_organization** [real, large, para/kayıt/GeriAl] Reciprocal directory edges root<->api, api<->persistence, root<->class_progression show boundary misplacement  
  Kanıt: Root modules import api: character_progression.py:19,414,548; class_tables.py:20; spells.py:13; weapon_attack.py:23,484; hit_dice.py:14 (api.dnd_2024_rules); initiative.py:10 (api.core_resolution); class_progression/*.py import api.dnd_2024_rules (barbarian.py:41, paladin.py:45, sorcerer.py:17). api/persistence/campaign_store.py:18-22,1763 and campaign_validation.py:18-33 import api.* (schemas, campaign_journal, auth). No import-direction test found in api/tests.
- **test_strategy** [partly, large] combat_flow.py and turn_front.py have almost no direct tests  
  Kanıt: ai-dnd/game_parts/combat_flow.py (2209 lines) and turn_front.py (2077 lines): module name appears in only 3 and 2 test files (api/tests/test_engine_parts_pilot.py, test_engine_surface.py, test_talk_mode_writers.py). But combat_flow functions are exercised by name across many tests (start_combat 66 files, resolve_species_trait_action 46, ensure_combat_state 31); turn_front helpers are thinner (many 1-2 files, often only lock JSON). 'Almost no tests' overstates combat_flow.
- **test_strategy** [partly, large, para/kayıt/GeriAl] patch_census lists tests whose patched seams are never called  
  Kanıt: patch_census.json not_called_tests (46 entries) is, per scripts/engine_split/patch_census.py:244-265, tests that patch a game target and assert assert_not_called(). That is a legitimate negative assertion and a documented 'blind spot' lock (api/tests/test_engine_patch_census.py:43,159), not proof the seam is never called. Claim 'seams never called' and 'shrink to empty' misreads it; real risk is only vacuous pass if seam moved.
- **test_strategy** [real, large] Over 100 tests assert on engine source text or use heavy patching, coupling them to file layout  
  Kanıt: api/tests: 133 files use read_text/getsource, 1095 patch( calls; api/tests/engine_sources.py:14 concatenates game.py + game_parts/*.py
- **type_safety** [partly, medium, para/kayıt/GeriAl] Purpose, DealKind and DecisionKind Literals redeclare overlapping money-kind values in separate modules  
  Kanıt: ai-dnd/economic_actions.py:46 Purpose and money_owner.py:26-27 DealKind/DecisionKind overlap (goods/room/tip/gift/paid_before). But they are different concepts, and economic_actions.py:50 already has _KIND_OF mapping purpose to kind (item_gift->item, purchase->goods). DealKind and DecisionKind do overlap and are not derived from one another. Declared in money code, so any change touches money paths.
- **type_safety** [real, small] HEAL_SOURCES tuple and HealSource Literal duplicate the same six values  
  Kanıt: api/schemas.py:477-478 identical six values in tuple and Literal; only test_event_fields_4c1.py:158 uses HEAL_SOURCES
- **type_safety** [real, large, para/kayıt/GeriAl] Core campaign and world state travels as dict[str, Any] or bare dict; no TypedDict shapes exist  
  Kanıt: No TypedDict in non-test code (grep empty); api/session_manager.py:92-107 journal/narrative_memory/turn_action_receipts/refused_actions/undo_checkpoint are dict[str, Any]; savefile.py:882 `world: dict`, effect_lifecycle.py:20, dialogue_runtime.py:29 bare dict; ~1538 dict[str, Any] total incl. tests
- **type_safety** [real, small] Clerk factory builds kwargs in dict[str, object] and then needs two type: ignore[arg-type] comments  
  Kanıt: ai-dnd/api/clerk_auth.py:483 and :491 carry `# type: ignore[arg-type]` on ClerkJwksCache(**cache_arguments) and ClerkSessionVerifier(**verifier_arguments); dicts typed dict[str, object] built conditionally at :469-490.

## Mekanik örneklem ayrıntısı

- cycles [partly] `ai-dnd/incidents/__init__.py` — Import cycle (2 files): ai-dnd/incidents/__init__.py -> ai-dnd/incidents/models.py  
  incidents/__init__.py:3 imports models; models.py:12 'from incidents import versions' re-enters package; benign package-level cycle, no runtime failure seen
- cycles [real] `ai-dnd/character_progression.py` — Import cycle (13 files): ai-dnd/character_progression.py -> ai-dnd/class_progression/__init__.py -> ai-dnd/class_progression/barbarian.py ->  
  class_progression/fighter.py:10 'import character_progression as core' while character_progression.py:28 re-exports from class_progression; documented workaround at class_progression/__init__.py:43-45
- dict_keys [false] `ai-dnd/scripts/development_archive.py` — Dict key "exit_status" overwritten on `self.data` at line 56 (previously set at line 36, never read between)  
  development_archive.py:36 initialises exit_status=None, :56 finish() sets the real code; normal init-then-update, nothing lost
- dict_keys [false] `ai-dnd/monster_perception.py` — Dict key "attacker_sees_target" read at line 55 but never written to `spatial`  
  bounded_encounter.py:143 writes attacker_sees_target into pairs; monster_perception.py:55 uses .get on a pair copy (weapon_attack.py:186 pair()); optional key, spatial={} fallback at :51
- dict_keys [false] `ai-dnd/reports/wave3-local-live-20261006/run_rejected_narration_live.py` — Dict key "ollama_chat_started" written to `evidence_hit` at line 178 but never read  
  run_rejected_narration_live.py:178 dict is stored whole at :198 and dumped to evidence JSON (evidence_rejected_narration_live.json:13); keys are output, not dead. Also an archived evidence script, not production
- dict_keys [false] `ai-dnd/monster_sense.py` — Schema drift: 4/5 dict literals use different key, but ai-dnd/monster_sense.py:152 uses "statblock".  
  monster_sense.py:152 statblock is an intentional field on the NPC record, read at monster_sense.py:73; other literals are different record types, no drift
- dict_keys [false] `ai-dnd/scripts/verify_bounded_encounter_http.py` — Dict key "status" overwritten on `evidence` at line 190 (previously set at line 186, never read between)  
  verify_bounded_encounter_http.py:186 (PASS) and :190 (INTERRUPTED) are in mutually exclusive try/except branches
- dict_keys [false] `ai-dnd/incidents/proposal.py` — Dict key "significance" read at line 84 but never written to `decisions`  
  incidents/rng.py:52 writes significance into decisions; proposal.py:84 uses .get(...) or 'minor' fallback
- dict_keys [false] `ai-dnd/docs/evidence/v02-20261025/faz7_ah_live.py` — Dict key "player_port_8008" written to `header` at line 361 but never read  
  faz7_ah_live.py:361 header is serialised to the output jsonl (out.write_text at :365); output record, not dead. Archived evidence script
- dict_keys [false] `ai-dnd/game_parts/living_world_steps.py` — Schema drift: 36/38 dict literals use different key, but ai-dnd/game_parts/living_world_steps.py:240 uses "outcome".  
  living_world_steps.py:240 adds optional 'outcome' (ambiguous_target) to a clarification result; consumers read keys optionally; not a real schema split
- dict_keys [false] `ai-dnd/api/routes_level_up.py` — Dict key "subclass_options" overwritten on `result` at line 84 (previously set at line 72, never read between)  
  routes_level_up.py:72 is in the Sorcerer branch, :84 in the else branch; mutually exclusive
- dict_keys [false] `ai-dnd/weapon_attack.py` — Dict key "damage" read at line 1047 but never written to `entry`  
  weapon_attack.py:1047 'entry' is the loop variable over species_effects (from _apply_species_on_hit_effects), not the weapon entry dict created at :1005; name collision of the detector
- dict_keys [false] `ai-dnd/docs/evidence/v02-20261025/faz7_ah_live.py` — Dict key "port" written to `header` at line 361 but never read  
  faz7_ah_live.py:361 same header dict written to the jsonl output at :365
- dict_keys [false] `ai-dnd/quest_log.py` — Schema drift: 12/16 dict literals use different key, but ai-dnd/quest_log.py:115 uses "status".  
  quest_log.py:115 api_quest_records builds a quest record that legitimately includes status (lower-case API field); other literals are different shapes
- dict_keys [false] `ai-dnd/weapon_attack.py` — Dict key "mastery" overwritten on `choice` at line 1382 (previously set at line 1372, never read between)  
  weapon_attack.py:1372 sets mastery='none' on 'without mastery' text; :1382 loop deliberately lets a named mastery win (last-wins, not unarmed). Intentional precedence, though an input with both phrases picks the mastery
- dict_keys [false] `ai-dnd/live_phase_c_narrative_smoke.py` — Dict key "create_features" read at line 265 but never written to `updates`  
  live_phase_c_narrative_smoke.py:258-265 updates is the model-supplied world_updates dict (:255); .get('create_features', []) with default and type check; optional model key. Live smoke script
- dict_keys [false] `ai-dnd/reports/wave3-local-live-20261006/run_rejected_narration_live.py` — Dict key "status" written to `evidence_hit` at line 178 but never read  
  run_rejected_narration_live.py:178 evidence_hit stored at :198 and written to evidence JSON; output field
- dict_keys [false] `ai-dnd/game_parts/turn_finish.py` — Schema drift: 3/4 dict literals use different key, but ai-dnd/game_parts/turn_finish.py:86 uses "_procedural_ids_before".  
  turn_finish.py:94 private key is deliberately carried and popped at turn_finish.py:39/:254 and read at resolved_narration.py:150; deliberate transient key
- dict_keys [false] `ai-dnd/spell_scope.py` — Dict key "attack_or_save" overwritten on `result` at line 624 (previously set at line 617, never read between)  
  spell_scope.py:617 is in the attack-spell branch, :624 in the elif SAVE_SPELLS branch; mutually exclusive
- dict_keys [false] `ai-dnd/live_phase_c_narrative_smoke.py` — Dict key "create_locations" read at line 268 but never written to `updates`  
  live_phase_c_narrative_smoke.py:268 same model-supplied dict read with .get default
- dict_keys [false] `ai-dnd/reports/wave3-local-live-20261006/run_rejected_narration_live.py` — Dict key "logged_model_calls" written to `evidence_hit` at line 178 but never read  
  run_rejected_narration_live.py:178-198 same evidence_hit output dict
- dict_keys [false] `ai-dnd/api/campaign_journal.py` — Schema drift: 3/4 dict literals use different key, but ai-dnd/api/campaign_journal.py:419 uses "action".  
  campaign_journal.py:419 event_result for ambient outcome includes action='interact' alongside the same id/status/reason keys; variant of a record, not drift
- dupes [partly] `ai-dnd/docs/evidence/development-runs/package2-closeout-20261005/closeout/verify-http.py` — Exact dupe: request (ai-dnd/docs/evidence/development-runs/package2-closeout-20261005/closeout/verify-http.py:28) <-> request (ai-dnd/docs/e  
  verify-http.py:28 vs closeout-http.py:28 - diff shows files identical, but both are frozen archived evidence with checksums.json; dedupe would break evidence
- dupes [partly] `ai-dnd/docs/evidence/development-runs/package2-closeout-20261005/closeout/verify-http.py` — Exact dupe: create (ai-dnd/docs/evidence/development-runs/package2-closeout-20261005/closeout/verify-http.py:63) <-> create (ai-dnd/docs/evi  
  verify-http.py:63 vs closeout-http.py:63 - identical archived evidence copies
- dupes [partly] `ai-dnd/docs/evidence/development-runs/package2-closeout-20261005/closeout/verify-http.py` — Exact dupe: replay (ai-dnd/docs/evidence/development-runs/package2-closeout-20261005/closeout/verify-http.py:86) <-> replay (ai-dnd/docs/evi  
  verify-http.py:86 vs closeout-http.py:86 - identical archived evidence copies
- dupes [real] `ai-dnd/api/core_resolution.py` — Near dupe: resolve_ability_check (ai-dnd/api/core_resolution.py:200) <-> resolve_saving_throw (ai-dnd/api/core_resolution.py:271) [92%]  
  core_resolution.py:200 and :271 - same 10 params and same _resolve_check call, differing only in resolution_type string
- facade [partly] `ai-dnd/game_parts/__init__.py` — Re-export facade (1 LOC): imports from game (0 importers)  
  game_parts/__init__.py is the single line 'import game', not a re-export facade; importers are submodules (game.py:410 from game_parts.turn_finish); removal may change import order, needs test
- flat_dirs [partly] `ai-dnd/api` — Directory overload: 36 files, 3 child dirs (combined 45) — consider grouping by domain  
  ai-dnd/api has 37 files plus 3 subdirs; mild overload
- flat_dirs [partly] `ai-dnd/incidents` — Directory overload: 31 files, 0 child dirs (combined 31) — consider grouping by domain  
  ai-dnd/incidents has 31 files, one domain package; cohesive, mild
- flat_dirs [partly] `ai-dnd/game_parts` — Directory overload: 31 files, 0 child dirs (combined 31) — consider grouping by domain  
  ai-dnd/game_parts has 31 files, split out of game.py by design; mild
- flat_dirs [real] `ai-dnd/api/tests` — Directory overload: 736 files, 2 child dirs (combined 742) — consider grouping by domain  
  ai-dnd/api/tests holds 739 files in one directory
- flat_dirs [real] `ai-dnd` — Directory overload: 147 files, 0 child dirs (combined 147) — consider grouping by domain  
  ai-dnd root has 169 files (ls count), flat module layout
- global_mutable_config [false] `ai-dnd/docs/evidence/development-runs/package2-closeout-20261005/closeout/verify-http.py` — Module-level mutable 'review' (line 22) modified from 1 site(s)  
  docs/evidence/.../closeout/verify-http.py:22,43 - archived frozen evidence script (checksummed in closeout/checksums.json), not production code
- global_mutable_config [false] `ai-dnd/docs/evidence/development-runs/package2-closeout-20261005/closeout/verify-http.py` — Module-level mutable 'record' (line 19) modified from 1 site(s)  
  verify-http.py:19,105 - same archived evidence script; zone 'production' is a misclassification
- global_mutable_config [false] `ai-dnd/docs/evidence/development-runs/package2-exact-head-06eec068-20261005/closeout/closeout-http.py` — Module-level mutable 'review' (line 22) modified from 1 site(s)  
  closeout-http.py:22,43 - archived evidence script, checksummed
- global_mutable_config [false] `ai-dnd/docs/evidence/development-runs/package2-exact-head-06eec068-20261005/closeout/closeout-http.py` — Module-level mutable 'record' (line 19) modified from 1 site(s)  
  closeout-http.py:19,105 - archived evidence script
- global_mutable_config [false] `ai-dnd/docs/evidence/phase8-expansion/lore-review-v2-2-errata/build_ledger.py` — Module-level mutable 'READERS' (line 29) modified from 1 site(s)  
  build_ledger.py:29,40 - one-shot evidence script, PDF reader memo; not runtime code
- global_mutable_config [false] `ai-dnd/docs/evidence/phase8-expansion/lore-review-v2-2-errata/build_ledger.py` — Module-level mutable 'CACHE' (line 43) modified from 1 site(s)  
  build_ledger.py:43,53 - page-text memo in an evidence script
- global_mutable_config [false] `ai-dnd/docs/evidence/phase8-expansion/lore-review-v2-2-errata/prepare_errata.py` — Module-level mutable 'patches' (line 26) modified from 1 site(s)  
  prepare_errata.py:26,32 - local patch list built by add(); one-shot script
- global_mutable_config [partly] `ai-dnd/api/tests/engine_probe.py` — Module-level mutable '_STACK' (line 27) modified from 2 site(s)  
  engine_probe.py:27,111,118 - install/uninstall push/pop a stack of saved patches; intentional test-probe state, not config
- global_mutable_config [partly] `ai-dnd/api/tests/engine_probe.py` — Module-level mutable '_LINES' (line 28) modified from 2 site(s)  
  engine_probe.py:28,159,165 - registry of monitoring tool ids, popped on stop_lines; deliberate test tooling
- global_mutable_config [partly] `ai-dnd/api/tests/test_contract_parity.py` — Module-level mutable 'app' (line 96) modified from 1 site(s)  
  test_contract_parity.py:96,112 - module-level app set once in setUpModule-style fixture, cleanup registered via addModuleCleanup
- global_mutable_config [partly] `ai-dnd/api/tests/test_gear.py` — Module-level mutable 'w_package_c' (line 31) modified from 1 site(s)  
  test_gear.py:31,38 - None placeholder reassigned via global in setUp each test; style smell, no real shared-state bug
- global_mutable_config [partly] `ai-dnd/api/tests/test_gear.py` — Module-level mutable 'w_no_weapons' (line 32) modified from 1 site(s)  
  test_gear.py:32,39 - same global-in-setUp pattern as w_package_c
- global_mutable_config [partly] `ai-dnd/api/tests/test_roadmap_c01.py` — Module-level mutable '_STATE' (line 24) modified from 2 site(s)  
  test_roadmap_c01.py:24,36-37 - _STATE dict filled in setUpModule/tearDownModule for a temp evidence root; normal fixture
- global_mutable_config [partly] `ai-dnd/capabilities.py` — Module-level mutable '_cache' (line 26) modified from 1 site(s)  
  capabilities.py:26,31 - lazy read-only manifest cache, written once on first read; not config mutation
- global_mutable_config [partly] `ai-dnd/capabilities.py` — Module-level mutable '_RESOLVERS' (line 25) modified from 1 site(s)  
  capabilities.py:25,115 - registry filled by register_resolver; only caller is test_roadmap_c01.py:216, so registry is empty in production (possibly test-only feature)
- global_mutable_config [partly] `ai-dnd/character_progression.py` — Module-level mutable '_cache' (line 44) modified from 1 site(s)  
  character_progression.py:44,99 - lazy per-class JSON file cache
- global_mutable_config [partly] `ai-dnd/class_progression/__init__.py` — Module-level mutable '_REGISTRY' (line 25) modified from 1 site(s)  
  class_progression/__init__.py:25,40,47-48 - registry filled at import by _register, rejects duplicates; intended design
- global_mutable_config [partly] `ai-dnd/class_tables.py` — Module-level mutable '_cache' (line 44) modified from 1 site(s)  
  class_tables.py:44,57 - lazy table cache; table() returns deepcopy (line 59) so callers cannot corrupt it
- global_mutable_config [partly] `ai-dnd/feat_rules.py` — Module-level mutable '_cache' (line 30) modified from 1 site(s)  
  feat_rules.py:30,36 - lazy oracle cache; catalog() returns deepcopy (line 37)
- orphaned [false] `ai-dnd/game_parts/savefile.py` — Orphaned file (1131 LOC): zero importers, not an entry point  
  ai-dnd/game.py:262 and :272 'from game_parts.savefile import ...' (save_game, load_game, etc). Imported by the engine facade.
- orphaned [false] `ai-dnd/game_parts/tables.py` — Orphaned file (391 LOC): zero importers, not an entry point  
  ai-dnd/game.py:86 'from game_parts.tables import RACES, ...'.
- orphaned [false] `ai-dnd/game_parts/turn_finish.py` — Orphaned file (279 LOC): zero importers, not an entry point  
  ai-dnd/game.py:410 'from game_parts.turn_finish import _tf_build_resolved_turn'; also test_engine_cut_tool.py:605.
- orphaned [false] `ai-dnd/game_parts/coin.py` — Orphaned file (232 LOC): zero importers, not an entry point  
  ai-dnd/game.py:175 'from game_parts.coin import ...' (shop/coin helpers); tests test_coin.py.
- orphaned [false] `ai-dnd/game_parts/turn_shop_guards.py` — Orphaned file (179 LOC): zero importers, not an entry point  
  ai-dnd/game.py:454-456 imports _tg_findings_text_exit, _tg_attack_findings_exit, _tg_shop_action_result.
- orphaned [false] `ai-dnd/game_parts/living_world_steps.py` — Orphaned file (486 LOC): zero importers, not an entry point  
  ai-dnd/game.py:479-482 'from game_parts.living_world_steps import _lw_*'.
- orphaned [false] `ai-dnd/game_parts/turn_front_steps.py` — Orphaned file (325 LOC): zero importers, not an entry point  
  ai-dnd/game.py:491-493 'from game_parts.turn_front_steps import _fx_*'.
- orphaned [false] `ai-dnd/influence.py` — Orphaned file (53 LOC): zero importers, not an entry point  
  ai-dnd/economic_actions.py:1883 and :1912 'import influence'; town_knowledge.py:784; api/tests/test_coin_ask_persuasion.py:24. Lazy in-function imports fool the detector. Used for coin asks (money).
- orphaned [false] `ai-dnd/attributed_claims.py` — Orphaned file (20 LOC): zero importers, not an entry point  
  ai-dnd/game.py:46 'import attributed_claims'; game_parts/places.py:2 and :604 attributed_claims.present_claim(...).
- orphaned [false] `ai-dnd/live_narration_smoke.py` — Orphaned file (199 LOC): zero importers, not an entry point  
  Documented entry point: ai-dnd/README.md:180 'run python ai-dnd/live_narration_smoke.py'; LIVE_QWEN_SMOKE.md:30; has __main__; size_lock.json:47 tracks it.
- orphaned [false] `ai-dnd/live_phase_c_narrative_smoke.py` — Orphaned file (443 LOC): zero importers, not an entry point  
  Script with usage line at live_phase_c_narrative_smoke.py:5; sha256-pinned in NARRATIVE_SAFETY_CALIBRATION_V1_2026-09-29.sha256:6; size_lock.json:48. Run by path, not imported.
- orphaned [partly] `ai-dnd/reports/wave3-local-live-20261006/run_wave3_live_acceptance.py` — Orphaned file (455 LOC): zero importers, not an entry point  
  Standalone script with __main__; listed in docs/evidence run.json records and quality_gate/baselines/ruff.json. Frozen historical evidence, never imported; moving or deleting breaks recorded evidence paths.
- orphaned [partly] `ai-dnd/reports/wave3-local-live-20261006/run_weapon_fix_live.py` — Orphaned file (321 LOC): zero importers, not an entry point  
  Standalone __main__ script; named in docs/evidence run.json records. Historical evidence, not dead code in the product sense.
- orphaned [partly] `ai-dnd/reports/wave3-local-live-20261006/run_rejected_narration_live.py` — Orphaned file (229 LOC): zero importers, not an entry point  
  Standalone __main__ script; named in docs/evidence run.json records. Historical evidence.
- orphaned [partly] `ai-dnd/reports/wave3-local-live-20261006/run_wave3_followup.py` — Orphaned file (194 LOC): zero importers, not an entry point  
  Standalone __main__ script; named in docs/evidence run.json records. Historical evidence.
- orphaned [partly] `ai-dnd/docs/evidence/phase8-expansion/lore-review-v2-2-errata/validate_errata.py` — Orphaned file (378 LOC): zero importers, not an entry point  
  __main__ script, listed in lore-review-v2-2-errata/artifact_manifest.json and run.json records. Evidence artifact (probably hash-pinned), not imported.
- orphaned [partly] `ai-dnd/docs/evidence/phase8-expansion/lore-review-v2-2-errata/prepare_errata.py` — Orphaned file (363 LOC): zero importers, not an entry point  
  Evidence-folder script, no __main__ guard; referenced in run.json records. Run by path as a one-off.
- orphaned [partly] `ai-dnd/docs/evidence/phase8-expansion/lore-review-v2-2-errata/build_ledger.py` — Orphaned file (126 LOC): zero importers, not an entry point  
  Evidence-folder one-off script, referenced in run.json records; not imported.
- orphaned [partly] `ai-dnd/docs/evidence/phase8-expansion/lore-review-v2-2/validate_v22.py` — Orphaned file (293 LOC): zero importers, not an entry point  
  Evidence-folder script referenced in run.json records; not imported.
- orphaned [partly] `ai-dnd/docs/evidence/phase8-expansion/lore-review-v2-2-errata-addendum/validate_addendum.py` — Orphaned file (223 LOC): zero importers, not an entry point  
  __main__ script, referenced in run.json records. Evidence artifact.
- orphaned [partly] `ai-dnd/docs/evidence/v02-20261025/faz7_ah_live.py` — Orphaned file (378 LOC): zero importers, not an entry point  
  __main__ script; cited in docs/superpowers/plans/2026-10-26-open-acceptance-causes.md and size_lock.json. Evidence, run by path.
- orphaned [partly] `ai-dnd/docs/evidence/v01-20261025/run_baseline_windows.py` — Orphaned file (79 LOC): zero importers, not an entry point  
  __main__ script cited in docs/superpowers/plans/2026-10-25-dialogue-boundary-contracts.md. Evidence script.
- orphaned [partly] `ai-dnd/docs/evidence/development-runs/package2-closeout-20261005/closeout/verify-http.py` — Orphaned file (203 LOC): zero importers, not an entry point  
  Evidence script named in development-runs run.json records (20261005T14...); not imported, no __main__. Historical record.
- orphaned [partly] `ai-dnd/docs/evidence/development-runs/package2-closeout-20261005/closeout/retain-evidence.py` — Orphaned file (115 LOC): zero importers, not an entry point  
  Evidence script named in development-runs run.json records; historical record.
- orphaned [partly] `ai-dnd/docs/evidence/development-runs/package2-exact-head-06eec068-20261005/closeout/closeout-http.py` — Orphaned file (203 LOC): zero importers, not an entry point  
  Evidence script named in development-runs run.json records; historical record.
- orphaned [partly] `ai-dnd/docs/evidence/development-runs/package2-exact-head-06eec068-20261005/closeout/retain-current-head-closeout.py` — Orphaned file (197 LOC): zero importers, not an entry point  
  Evidence script named in development-runs run.json records; historical record.
- orphaned [partly] `ai-dnd/docs/evidence/development-runs/package2-exact-head-06eec068-20261005/closeout/current-head-ground-loot.py` — Orphaned file (73 LOC): zero importers, not an entry point  
  Evidence script named in run.json records; also has ruff F821 baseline entries in quality_gate/baselines/ruff.json:49-51. Historical record.
- orphaned [real] `ai-dnd/docs/evidence/qwen-live-replay-20261023/live_flow_run.py` — Orphaned file (246 LOC): zero importers, not an entry point  
  No __main__ guard, no reference anywhere in repo (git grep by file name finds nothing). Truly unreferenced evidence leftover; deletion safe but it is archived evidence.
- orphaned [real] `ai-dnd/docs/evidence/qwen-live-replay-20261023/live_qwen_run.py` — Orphaned file (204 LOC): zero importers, not an entry point  
  No __main__ guard, no reference anywhere in repo. Unreferenced evidence leftover.
- private_imports [real] `ai-dnd/character_progression.py` — Cross-module private import: `_barbarian_asi_options` from ai-dnd/class_progression/barbarian.py  
  character_progression.py:28 imports underscore name _barbarian_asi_options defined at class_progression/barbarian.py:164; barbarian.py:203 reads it back via core._barbarian_asi_options
- private_imports [real] `ai-dnd/character_progression.py` — Cross-module private import: `_validate_primal_knowledge` from ai-dnd/class_progression/barbarian.py  
  character_progression.py:29 imports _validate_primal_knowledge defined at class_progression/barbarian.py:31, used at :63 and :323
- props [partly] `ai-dnd/game_parts/turn_finish.py` — Passthrough: _tf_build_resolved_turn (16/19 forwarded, 84%)  
  game_parts/turn_finish.py:10-33 - 19 kwargs mapped 1:1 into game.ResolvedTurn(...); it is a builder, passthrough is by design of the game.py split (called via game.py:410 re-export, turn_finish.py:278)
- props [partly] `ai-dnd/api/core_resolution.py` — Passthrough: resolve_ability_check (10/10 forwarded, 100%)  
  core_resolution.py:200-226 - all 10 params forwarded to _resolve_check; thin typed wrapper by design, adds only resolution_type
- props [partly] `ai-dnd/api/core_resolution.py` — Passthrough: resolve_saving_throw (10/10 forwarded, 100%)  
  core_resolution.py:271-297 - same thin wrapper over _resolve_check
- props [partly] `ai-dnd/api/core_resolution.py` — Passthrough: resolve_skill_check (10/13 forwarded, 77%)  
  core_resolution.py:228-268 - validates skill/proficiency/expertise (real logic) then forwards rest
- props [partly] `ai-dnd/adventure/templates.py` — Passthrough: instantiate (6/7 forwarded, 86%)  
  adventure/templates.py:17-47 - dispatcher by template_id into builders, forwards same 6 kwargs; normal dispatch, MISSING_PERSON special-cased only for no reason (line 18) since it could live in builders dict
- security [false] `ai-dnd/api/lore_authority/models.py` — Hardcoded secret in variable 'DM_SECRET'  
  api/lore_authority/models.py:83 enum member DM_SECRET = "DM_SECRET" is a visibility label, used as VisibilityScope.DM_SECRET (registry.py:530 etc.), no credential.
- security [false] `ai-dnd/api/lore_authority/models.py` — Hardcoded secret in variable 'SECRET_DM_LEVEL_FACT'  
  api/lore_authority/models.py:71 ClaimType enum label SECRET_DM_LEVEL_FACT, a lore claim kind, not a secret.
- security [false] `ai-dnd/api/ollama_adapter.py` — Sensitive data may be logged  
  api/ollama_adapter.py:238 logs only token counts (used, window); name matched 'token' keyword.
- security [false] `ai-dnd/api/model_chain.py` — Sensitive data may be logged  
  api/model_chain.py:568 logs provider name, seconds, thought_tokens count; no secret.
- security [false] `ai-dnd/ambient_event_catalog.py` — [B311] Standard pseudo-random generators are not suitable for security/cryptographic purposes.  
  ambient_event_catalog.py:221 deliberate seeded deterministic RNG (sha256 of campaign_seed/location/turn) for replay; not crypto. Used by living_world.py:18.
- security [false] `ai-dnd/incidents/rng.py` — [B311] Standard pseudo-random generators are not suitable for security/cryptographic purposes.  
  incidents/rng.py:1-17 docstring: replay-safe seeded stream by design; crypto RNG would break replay.
- security [false] `ai-dnd/api/persistence/campaign_store.py` — [B608] Possible SQL injection vector through string-based query construction.  
  campaign_store.py:190-193 table comes from a fixed two-name tuple; values bound with ?. No user input in SQL text.
- security [false] `ai-dnd/api/persistence/campaign_store.py` — [B608] Possible SQL injection vector through string-based query construction.  
  campaign_store.py:1077 interpolates module constant _OWNED_SQL (line 199, literal SQL); params bound via ?.
- security [false] `ai-dnd/docs/evidence/development-runs/package2-closeout-20261005/closeout/retain-evidence.py` — [B404] Consider possible security implications associated with the subprocess module.  
  retain-evidence.py:7 plain import subprocess in archived evidence script under docs/evidence; not product code (zone mislabeled production).
- security [false] `ai-dnd/docs/evidence/development-runs/package2-exact-head-06eec068-20261005/closeout/retain-current-head-closeout.py` — [B108] Probable insecure usage of temp file/directory.  
  retain-current-head-closeout.py:50-51 reads fixed /tmp paths from a past Replit run; archived evidence script, not product code, not writing temp files.
- security [false] `ai-dnd/docs/evidence/development-runs/package2-exact-head-06eec068-20261005/closeout/retain-current-head-closeout.py` — [B108] Probable insecure usage of temp file/directory.  
  retain-current-head-closeout.py:61 reads one fixed /tmp log path; archived evidence, one-off.
- security [false] `ai-dnd/docs/evidence/development-runs/package2-exact-head-06eec068-20261005/closeout/retain-current-head-closeout.py` — [B607] Starting a process with a partial executable path  
  retain-current-head-closeout.py:95 calls git by name with constant args; archived evidence script.
- security [false] `ai-dnd/docs/evidence/v01-20261025/run_baseline_windows.py` — [B603] subprocess call - check for execution of untrusted input.  
  run_baseline_windows.py:53 runs repo-built command list (sys.executable + test names), no shell, no outside input; evidence script.
- security [false] `ai-dnd/docs/evidence/development-runs/package2-exact-head-06eec068-20261005/closeout/closeout-http.py` — [B404] Consider possible security implications associated with the subprocess module.  
  closeout-http.py:8 plain import subprocess; archived evidence script.
- security [false] `ai-dnd/scripts/verify_bounded_encounter_http.py` — [B101] Use of assert detected. The enclosed code will be removed when compiling to optimised byte code.  
  scripts/verify_bounded_encounter_http.py:321 assert is the verification itself in a verify script; not a security guard.
- security [false] `ai-dnd/docs/evidence/development-runs/package2-exact-head-06eec068-20261005/closeout/current-head-ground-loot.py` — [B101] Use of assert detected. The enclosed code will be removed when compiling to optimised byte code.  
  current-head-ground-loot.py:42 assert checking inventory/ground counts in an evidence verifier script; test-style assert.
- security [false] `ai-dnd/docs/evidence/phase8-expansion/lore-review-v2-2/validate_v22.py` — [B607] Starting a process with a partial executable path  
  validate_v22.py:249-250 git rev-parse with constant args in one-off lore-review validator under docs/evidence.
- security [false] `ai-dnd/scripts/development_checks.py` — [B603] subprocess call - check for execution of untrusted input.  
  scripts/development_checks.py:89 git symbolic-ref with constant list, no shell, cwd=repo; dev tooling.
- security [partly] `ai-dnd/grounded_action.py` — [B110] Try, Except, Pass detected.  
  grounded_action.py:3552-3557 bare 'except Exception: pass' around exploration._natural_venue_door_action (a real, silent swallow that hides bugs and calls private fn), but it is a deliberate defer-fallback, low risk.
- signature [false] `ai-dnd/api/tests/test_arrival_wiring.py` — 'turn' has 22 different signatures across 26 files  
  'turn' is a local test helper/method redefined in ~57 test files (e.g. test_campaign_time.py:42, test_economic_room.py:75); independent, not a shared API; variance harmless.
- signature [false] `ai-dnd/api/tests/test_addressed_lines.py` — 'say' has 15 different signatures across 17 files  
  'say' is per-test-file helper (test_roadmap_w06.py:30, test_npc_told.py:126); unrelated local functions.
- signature [false] `ai-dnd/api/tests/prepare_package3_browser.py` — 'prepare' has 11 different signatures across 14 files  
  'prepare' is local test helper in many files (test_action_economy.py:313, test_campaign_api.py:15326); no shared contract.
- signature [false] `ai-dnd/api/session_manager.py` — 'create' has 10 different signatures across 16 files  
  api/session_manager.py:168 SessionManager.create is unrelated to the evidence-script create() functions (verify-http.py:63); different classes, no shared interface.
- signature [false] `ai-dnd/adventure/arcs.py` — 'validate' has 10 different signatures across 14 files  
  adventure/arcs.py:14 validate(raw) is one of many module-level validators (class_tables.py:65, companions.py:19, incidents/state.py:35); per-module functions with different domains, not a polymorphic interface.
- signature [false] `ai-dnd/api/tests/test_combat_approach.py` — 'fight' has 10 different signatures across 12 files  
  'fight' is a per-test-class helper (test_combat_approach.py:38, test_dilim4a_dodge.py:14); local, unrelated.
- smells [false] `ai-dnd/scripts/engine_split/move_check.py` — 1x Except handler silently suppresses error (pass/continue, no log)  
  move_check.py:196-197 except SyntaxError: pass has comment 'reported below'; deliberate, error surfaced later
- smells [false] `ai-dnd/docs/evidence/phase8-expansion/lore-review-v2-2-errata/validate_errata.py` — 1x sys.exit() outside CLI entry point — use exceptions  
  validate_errata.py:377-378 sys.exit(main()) is inside if __name__ == '__main__' CLI entry
- smells [false] `ai-dnd/bounded_encounter.py` — 1x Dead function (body is only pass/return)  
  bounded_encounter.py:61 ensure_required_model is a duck-typed no-op matching adapter interface called at api/main.py:1436 via active_adapter
- smells [false] `ai-dnd/initiative.py` — 1x Parameter annotated as unused/deprecated in comments  
  initiative.py:151 is a comment 'Preserve the public legacy rollers'; roll_actor params session/actor/config all used at :152-160
- smells [false] `ai-dnd/scripts/engine_split/inventory.py` — 1x Function always returns the same constant value  
  inventory.py:469 main() CLI returns 0 at :479 and :491 on success paths; exit-code convention, not a defect
- smells [false] `ai-dnd/scripts/verify_bounded_encounter_http.py` — 1x Magic numbers (>1000 in logic)  
  verify_bounded_encounter_http.py:51 elapsed // 1000 is ns to microsecond conversion; trivial unit constant in script
- smells [partly] `ai-dnd/scripts/development_checks.py` — 4x subprocess call without timeout (can hang forever)  
  development_checks.py:71 check_output and :89 run have no timeout (git, local); :191 Popen is bounded by process.wait(timeout=timeout) at :194; :199 taskkill run has none
- smells [partly] `ai-dnd/docs/evidence/development-runs/package2-exact-head-06eec068-20261005/closeout/retain-current-head-closeout.py` — 1x sys.path mutation at import time (boundary purity leak)  
  retain-current-head-closeout.py:10 sys.path.insert exists, but file is archived one-shot evidence script under docs/evidence, not importable production code
- smells [partly] `ai-dnd/test_validate.py` — 1x Empty except block (except: pass)  
  test_validate.py:18-19 except Exception: pass around stdout.reconfigure; real empty except but harmless console-encoding best effort in an ad hoc script
- smells [partly] `ai-dnd/docs/evidence/development-runs/package2-exact-head-06eec068-20261005/closeout/current-head-ground-loot.py` — 1x eval()/exec() usage  
  current-head-ground-loot.py:5 exec(compile(...)) of local .local/closeout-http.py helpers; real exec, but archived evidence script reading own local file, no untrusted input
- smells [partly] `ai-dnd/scripts/run_regression_evidence.py` — 1x traceback.print_exc() bypasses structured logging  
  run_regression_evidence.py:276 traceback.print_exc() is real, but line 275 already stores format_exc into evidence; print is CLI stderr echo
- smells [partly] `ai-dnd/adventure/deadlines.py` — 2x Loose type annotation — use specific types  
  deadlines.py:8,37 arm(world, quest) / close_missed have no annotations at all (untyped dict params), not loose Any; weak typing claim true in spirit
- smells [partly] `ai-dnd/docs/evidence/development-runs/package2-exact-head-06eec068-20261005/closeout/closeout-http.py` — 2x Non-atomic file write (use temp+rename for safety)  
  closeout-http.py:25-26 write_text non-atomic checkpoint; real but archived evidence script, no game state
- smells [partly] `ai-dnd/api/clerk_auth.py` — 1x Too many optional params — consider a config object  
  clerk_auth.py:81-90 ClerkSessionVerifier.__init__ has 6 keyword-only optionals; keyword-only and config-like, mild sprawl
- smells [partly] `ai-dnd/docs/evidence/qwen-live-replay-20261023/live_flow_run.py` — 2x Hardcoded URL in source code  
  live_flow_run.py:24,122 http://127.0.0.1 loopback Ollama/test server URL; local evidence script, intentional
- smells [partly] `ai-dnd/name_catalog.py` — 1x lru_cache on function that reads mutable global state  
  name_catalog.py:29 _pools lru_cache reads static JSON in content/world/catalog; no runtime mutation, no cache_clear; only stale if files change in process or on a transient read failure caches {} forever (:34-36)
- smells [partly] `ai-dnd/adventure/director.py` — 2x Function-level import (possible circular import workaround)  
  director.py:167 import living_world, :246 from adventure.evidence import _downed_npcs inside functions; likely cycle avoidance, imports private _downed_npcs
- smells [partly] `ai-dnd/api/tests/live_incident_long_smoke.py` — 3x Broad except — check library exceptions before narrowing  
  live_incident_long_smoke.py:183,199,207 except Exception each converted to BLOCKED/FAIL JSON emit; reported not swallowed, live smoke script
- smells [partly] `ai-dnd/api/lore_authority/registry.py` — 2x Global keyword usage  
  registry.py:1219-1230 _freeze_guard memoizes in module global _FREEZE_GUARD with global statement; real lazy-singleton, not thread-guarded
- smells [real] `ai-dnd/api/persistence/campaign_store.py` — 3x Monster function (>150 LOC)  
  campaign_store.py:284 _initialize (206 LOC), :735 save_campaign (286), :1713 get_campaign (206) measured by AST
- smells [real] `ai-dnd/api/lore_authority/campaign_catalog.py` — 1x High cyclomatic complexity (>12 decision points)  
  campaign_catalog.py:74 from_mapping many validation branches (isinstance/len/set checks); validator, complexity genuine though linear
- smells [real] `ai-dnd/class_progression/rogue.py` — 3x Constant defined identically in multiple modules  
  rogue.py:16-18 SUBCLASS_LEVEL/FIRST_ASI_LEVEL/LAST_LEVEL identical in fighter.py:16-18, monk.py:17-19, paladin.py:19-21, prepared_caster.py:22-24
- smells [real] `ai-dnd/test_sessions.py` — 7x Deeply nested inner functions — extract to module level  
  test_sessions.py:2315,2450,2602,2771,3286,3325,3546 nested inner functions in tests (not re-verified line by line); test-only style issue
- smells [real] `ai-dnd/acceptance_test.py` — 2x Comparison to True/False with == / != (use `is`)  
  acceptance_test.py:233,275 door.get('open') == True; works but non-idiomatic, true for non-bool truthy-1 too
- test_coverage [false] `ai-dnd/class_progression/barbarian.py` — Untested module (442 LOC, 0 importers)  
  character_progression.py imports it; api/tests/test_roadmap_c06_barbarian*.py (several) exercise barbarian progression via game
- test_coverage [false] `ai-dnd/adventure/projection.py` — Untested module (129 LOC, 0 importers)  
  imported by api/main.py:44, routes_quests.py:7, serializers.py:28; tests import it directly: test_adventure_phase8.py:12, test_adventure_session.py:544
- test_coverage [false] `ai-dnd/adventure/rewards.py` — Untested module (89 LOC, 0 importers)  
  adventure/play.py:15 and incidents/hooks.py import it; rewards.apply_plan (rewards.py:12) exercised by test_adventure_phase8.py, test_adventure_session.py, test_coin_writers.py, test_dilim4b_adventure_xp.py
- test_coverage [false] `ai-dnd/scripts/engine_split/sensitivity.py` — Untested module (114 LOC, 0 importers)  
  scripts/engine_split/move_check.py imports it; api/tests/test_engine_sensitivity.py:14 imports classify, is_sensitive, main from it
- test_coverage [false] `ai-dnd/class_progression/__init__.py` — Untested module (48 LOC, 0 importers)  
  imported by character_progression.py and sibling class modules (barbarian/cleric/fighter/monk); exercised by test_cleric.py, test_base.py and barbarian tests
- test_coverage [partly] `ai-dnd/api/routes_quests.py` — Untested critical module (153 LOC, 0 importers) — high blast radius  
  api/main.py imports it; accept/cancel routes hit over HTTP in api/tests/test_campaign_api.py:9939-10053 and test_contract_parity.py. No dedicated test file, but not untested
- test_coverage [partly] `ai-dnd/game_parts/places.py` — Untested critical module (1637 LOC, 0 importers) — high blast radius  
  game.py imports it (facade); 0 direct importers is detector artefact; covered indirectly via game (test_campaign_api, journeys/runner, engine_split_locks surface). No dedicated unit test file
- test_coverage [partly] `ai-dnd/game_parts/turn_front.py` — Untested critical module (2077 LOC, 0 importers) — high blast radius  
  game.py imports it; guarded by api/tests/test_engine_parts_pilot.py:86 / test_engine_surface.py and every turn test through game; no dedicated unit test for its 2077 LOC
- test_coverage [partly] `ai-dnd/api/routes_spells_write.py` — Untested critical module (161 LOC, 0 importers) — high blast radius  
  api/main.py imports it; route /spellcasting/prepare (routes_spells_write.py:39) tested in test_d039_spellbook_choice.py, test_d107_open_action_gate.py, test_contract_parity.py; no dedicated file
- test_coverage [partly] `ai-dnd/game_parts/combat_flow.py` — Untested critical module (2209 LOC, 0 importers) — high blast radius  
  game.py imports it; covered via test_engine_parts_pilot.py, test_engine_surface.py, test_talk_mode_writers.py and all combat tests through game; no dedicated unit test for its 2209 LOC
- unused [real] `ai-dnd/api/tests/live_playable_living_world_v1_1_smoke.py` — Unused vars: detail_after  
  live_playable_living_world_v1_1_smoke.py:724 assigned, only occurrence of detail_after besides the line-721 detail_after_response
- unused [real] `ai-dnd/api/tests/live_playable_living_world_v1_1_smoke.py` — Unused vars: look  
  live_playable_living_world_v1_1_smoke.py:827 'look = play(...)' result never read (call has side effects, keep call)
- unused [real] `ai-dnd/api/tests/test_grounded_instrument_target.py` — Unused vars: out  
  test_grounded_instrument_target.py:44 'out=await self.turn(...)' never read afterwards (line 45 uses before/self.world)
- unused [real] `ai-dnd/api/tests/test_town_knowledge.py` — Unused vars: world  
  test_town_knowledge.py:443 'world = await self.heard()' never used in that test (lines 444-447)
- unused [real] `ai-dnd/test_regression.py` — Unused vars: result  
  test_regression.py:194 'result = run_turn(...)' not read; call is the side effect
- unused [real] `ai-dnd/test_regression.py` — Unused vars: result  
  test_regression.py:533 'result = run_turn(...)' not read before assert at 535
- unused [real] `ai-dnd/test_regression.py` — Unused vars: result  
  test_regression.py:555 'result = run_turn(...)' not read after the pickup attempt