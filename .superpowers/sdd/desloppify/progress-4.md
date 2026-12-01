# progress-4 (round 4: mechanical score)
Start: overall 62.4 / objective 75.0 / strict 62.3 (from `status`, last scan).
Ruling: test files named test_<module>.py (desloppify maps tests to modules by that name) — tool's only reliable mapping; modules whose basename is not unique (models, state, projection, rewards, __init__) are skipped — cost if wrong: coverage items stay open.
Ruling: pure-logic tests build plain dict worlds or use game.create_session (engine level, not a campaign), so fixed_town is not needed — none of the new tests creates a campaign.
## test_coverage done
batch1: arbiter, faction, deadlines, awareness, pack_loader, envelope, gate, coin, routes_catalog, opening_narrative (10 modules, 10 test files)
Park: incidents/profiles.load returns dict(spec), a shallow copy; nested lists (roles, categories) are shared with PROFILES. Not changed (behaviour).
## security (224 -> 3 open)
Fixed (2 real, outside money/save): npc_statements sha1 usedforsecurity=False (ids pinned by test_npc_statements); narrative_memory budget asserts -> raise AssertionError (test_narrative_budget_guard: red under python -O before, green after).
False positive (221 incl. 141 archived docs/evidence scripts, 46 scripts/ + run_tests.py dev tooling, 15 campaign_store B608 f-strings built only from constants/placeholders, 11 B311 game dice, 3 enum "secret" names, 2 token-count logs, 1 noncaster `extra=`): resolved with precise notes.
Ruling: docs/evidence archive scripts counted as false positives (not imported, not shipped; .github does not call them) — scripts are history, deleting them is not ours — cost if wrong: strict score loses nothing, a real flaw in an archive script would stay unfixed.
Left open (skip): grounded_action.py B110 try/except/pass around exploration._natural_venue_door_action (fix would change error behaviour; park), import cycles character_progression/class_progression and incidents/__init__<->models (architecture; park).
Opus queue: none new (campaign_store B608 are false positives, no code change).

## Smells and end of round 4
- Fixed: unused_loop_var in 4 tests (hooks_are_found, lasting_consequences, shop_trade, variety_data).
- Skipped, with reason: game.py raise_without_from (save path, Opus queue); bool_comparison (== True to is True could change truthy behaviour); acceptance_test.py (CRLF file, sed rewrites line endings); the rest of the smells need design work (Big-refactor queue).
- RESULT exit=0 Ran 770 tests (slot 9, d4final).
- Final scan: overall 62.7, strict 62.4, objective 76.2.
