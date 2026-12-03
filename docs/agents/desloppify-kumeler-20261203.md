# desloppify mechanical clusters (D-598), 2026-12-03

Source: state-python.json (scan 2026-11-25), open items, detector != review: 2746. Checked against code at d5f12d44.
Decision: FIX = fixed here, FALSE = reasoned false alarm (owner S38 a), DEFER = real, needs design (named).
The scan is stale in places: `dialogue_jobs.py` "destination" no longer exists; `text_rules_a.py` `import game` is used (`game.ascii_fold`).

| Cluster | Count | Decision | Reason | Fixed |
|---|---|---|---|---|
| unused (vars/imports) | 56 | FIX 49 test vars; FALSE 7 | 49 test-zone unused vars = ruff F841 baseline rows; fixed in 33 test/smoke files (call kept, binding dropped). The 7 "production" ones: 5 are evidence/report scripts (frozen), 1 stale, 1 false (`game` is used) | yes |
| ruff F541/F811/F821 not in scan | 12 | FIX 11 | f-strings without placeholders (9), missing `Any` import (F821), duplicate `patch` import, dead `talk_calls = None`. Left: `test_economic_dialogue.py` (economic) and `test_persistence_idempotency.py` (save) per the money/save rule | yes |
| orphaned | 20 | FALSE | 18 are frozen evidence/report scripts under docs/evidence and reports/ (no deletion of evidence; run by hand). `live_narration_smoke.py` and `live_phase_c_narrative_smoke.py` are entry-point scripts pinned by `test_ci_discovery_guards` / `test_layering` | no |
| security B101 assert | 101 | FALSE | All in 5 docs/evidence closeout scripts. No assert in game code (checked all file names) | no |
| security B108/B603/B607/B404/B310 | 38 | FALSE | Same evidence scripts (temp paths, fixed git/curl calls, file:// of own evidence) | no |
| security hardcoded secret | 3 | FALSE | `SECRET_DM_LEVEL_FACT`, `DISCOVERABLE_SECRET`, `DM_SECRET` in lore_authority/models.py are visibility labels, not credentials | no |
| security "sensitive data logged" | 2 | DEFER | ollama_adapter.py / model_chain.py: needs a look at what is logged; model-chain code, not mechanical | no |
| dupes | 5 | FALSE | 3 in evidence scripts; `_reply` in local_exploration/monster_sense differs by module `KEY` (module-local); `resolve_ability_check`/`resolve_saving_throw` near-dupe in core_resolution is dice code (D-249 area), not touched | no |
| single_use | 2 | FALSE | game_parts/turn_finish.py, coin.py are engine-split parts imported only by game.py by design. coin.py is money | no |
| facade | 1 | FALSE | game_parts/__init__.py is the one-line loader, pinned by test_game_header_f401_gate | no |
| props (passthrough) | 7 | DEFER-ARCH | game_parts forwarders (`_tf_build_resolved_turn` etc.), follow the engine design (D-599) | no |
| cycles | 4 | DEFER-ARCH | character_progression <-> class_progression and game/game_parts cycles; engine design (D-599) | no |
| private_imports | 988 | DEFER-ARCH | cross-module `_name` imports across the engine split; engine design (D-599) | no |
| structural (large file) | 331 | DEFER-ARCH | 210 test, 112 production; size budgets in test_engine_size_budget / test_quality_size_budget already pin them | no |
| responsibility_cohesion | 38 | DEFER-ARCH | split of mixed modules, needs design | no |
| flat_dirs | 5 | FALSE/DEFER | api/tests has 747 files; moving tests churns the patch census and CI paths for no behaviour gain | no |
| global_mutable_config | 27 | DEFER | 10 test, 17 production module caches; each needs a lifetime decision (several are save/session caches) | no |
| smells: silent except | 19 | DEFER | 12 files; most in money/save (equipment_economy, item_transfers, campaign_store) so no FIX here; each site needs its own pinned test | no |
| smells: broad except 38, monster fn 22, nested fn 22, optional params 21, class mutable default 18, constant dupes 21, sys.path mutation 24 | ~490 total smells | DEFER | style/size smells; sys.path is in test/live scripts (needed to run from the folder); the rest follow refactor waves | no |
| dict_keys | 363 | FALSE/DEFER | 139 "schema drift" and "overwritten key" findings on world-state dicts that are written by one function and read by another (dynamic paths the AST scan cannot follow); real check is the JSON/round-trip tests. Not mechanical | no |
| signature | 141 | FALSE | `turn`, `say`, `create` ... are test helper names reused per test file by design (112 are test zone) | no |
| test_coverage | 121 | FALSE | "untested" because the scan counts only direct importers; 20 are scripts, most others are covered through game/API tests (journeys). Coverage gate is the quality gate's own measure | no |
| strategy | 3 | FALSE | advice rows, not code (money/save cluster rule already followed here) | no |

Ruff baseline shrank (52 rows removed: scripts/quality_gate/baselines/ruff.json). Pyright pydiff: no UP.
