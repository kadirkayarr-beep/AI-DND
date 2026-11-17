# game.py split — design "future velocity first"

Base: worktree `AI-DND-k2-bolme-tasarim`, origin/main 088011b3, `ai-dnd/game.py` 25 050 lines.
Angle: move and then break up the turn core first (it is where every dialogue / narration / money / combat / travel slice lands), leaves last. One small safety stage and one pilot come before it, because without them a move can silently disarm tests.

## 0. What I verified in the code (and what I did not)

| Claim | Status |
|---|---|
| `_ENGINE_FUNCTIONS` only takes functions with `value.__module__ == __name__` (game.py ~24262). A function moved out and re-imported is NOT wrapped, so `game.X(session=...)` would raise TypeError | verified (read) |
| `game.X(..., session=...)` is used at 190 call sites on 39 distinct names (top: `initialize_species_trait_state` 32, `finalize_narration` 20, `_resolve_player_death_turn` 15) | verified (AST scan, aliases game/engine/loaded_engine/live_engine) |
| The wrapper only sets a ContextVar; nested code reads it through `_session()`. A moved function that calls `game._session()` sees the right session whether or not it is itself wrapped | verified (read 24804-24831) |
| No function in game.py reads a character global (`max_hp`, `current_hp`, ...) as a bare name; the `_GameModule` proxy only matters for `game.max_hp` attribute access from outside | verified (AST) |
| `engine_hash` is written on insert and update in `campaign_store.py` (583, 695, 840) and never compared in production code; it appears in 5 test files and 4 fixtures | write-only verified by grep; what the 5 tests assert: unverified |
| Extracted modules already call back with a function-level `import game` + `game.X(...)` (dialogue_runtime, grounded_action 26 calls, bold_acts 11, combat_lifecycle 7, ...) — the precedent this design reuses | verified |
| All top patched names are real top-level defs in game.py (`roll_d20` 109, `roll_attack` 4659, `heal_player` 3453, `ask_dungeon_master` 14168, ...) | verified |
| `_run_player_turn_internal`: 8 args, 263 local names, 74 returns, 7 nested defs, 157 top-level statements; biggest blocks 645 (`if` at 23430), 239 (22261), 231 (nested def at 21610), 118, 108 lines; it references 153 distinct game globals (341 references) | verified (AST) |
| Functions reference game top-level names 2 759 times in total — the size of the name-rewrite codemod | verified (AST, approximate scoping) |
| Tests assign or patch `game._DEFAULT_SESSION` in 5 files; `_ACTIVE_SESSION.set/reset` 112 test sites, 8 production sites | verified (regex) |
| `test_regression.py` and `test_legacy_script_isolation.py` run game.py with `runpy` as `__main__` | verified (grep); what they exercise after start: unverified |
| CI runs `python -m unittest` by dotted module name in 6 shards (`scripts/full_python_suite.py`); `api/tests` has no `__init__.py` | verified |
| graphify gave nothing game.py-specific (4 372 nodes, truncated) — same result as the recon | verified |
| Line counts per target module below | rough (1 000-line window sums), ±30 %, unverified |
| Which turn-core blocks touch money / save / Undo | unverified; treated as "yes" for review level |
| Whether BM is already on main | unverified |

## 1. Target end state

New package `ai-dnd/gamecore/` (name free today; `engine` is avoided because tests use `import game as engine`). Flat modules, no sub-packages.

| Module | Holds (today's region) | ~lines | Order |
|---|---|---|---|
| `gamecore/dice.py` | `roll_d20` and the small dice helpers (line ~106-125) — pilot | 30 | S1 |
| `gamecore/turn_pipeline.py` | `_run_player_turn_internal`, `_narrate_resolved_turn`, small neighbours (21k) | 3 200, then split | S2-S3 |
| `gamecore/turn_phases_*.py` (3-5 files) | phases cut out of the monster in S3 (names chosen from the blocks, e.g. `turn_phases_scene`, `turn_phases_resolution`, `turn_phases_commit`) | 400-800 each | S3 |
| `gamecore/turn_dispatch.py` | `_dispatch_player_turn`, `_run_player_turn_keyed/_owned`, `_local_place_turn`, `_everyday_action_turn` (18k, 20k) | 1 500 | S2 |
| `gamecore/narrator.py` | `ask_dungeon_master`, `finalize_narration`, prompt context, fallbacks (14k-15k) | 1 800 | S4 |
| `gamecore/narration_safety.py` | `_narration_safety_decision` + helpers (11k) | 1 400 | S4 |
| `gamecore/lore_guard.py` | lore claim checks, `_supported_lore_question_response` (12k-13k) | 1 800 | S4 |
| `gamecore/intent.py` | `parse_player_intent`, `normalize_intent`, `validate_intent`, NPC speech context (9k-10k) | 1 900 | S5 |
| `gamecore/intent_exec.py` | `_execute_intent_internal`, travel commit, observation (16k) | 1 000 | S5 |
| `gamecore/world_turn.py` | `plan_living_world_turn`, local tavern/merchant, smalltalk (17k) | 1 000 | S5 |
| `gamecore/front_steps.py` | `_front_*`, `_hand_over_coin`, `_the_rest_of_the_line` (19k-20k) | 1 500 | S5 (money) |
| `gamecore/combat_flow.py` | damage, death, initiative, enemy turns (3k, 5k) | 1 900 | S6 |
| `gamecore/species_actions.py` | `resolve_species_trait_action` and species effects (4k) | 1 000 | S6 |
| `gamecore/world_model.py` | world-update validation, NPC reference, features (6k) | 1 000 | S7 |
| `gamecore/world_context.py` | `build_world_context`, NPC memory, campaign time, threads (7k-8k) | 2 000 | S7 |
| `gamecore/save_state.py` | serialize, `_validate_save_payload`, `load_game`, migrations (2k) | 1 000 | S8 (save) |
| `gamecore/character_setup.py` | stat/skill choice, HP, AC, skill check, `initialize_game` body (0k, 15k) | 900 | S8 |
| `gamecore/rules_data.py`, `gamecore/schemas.py` | RACES..DIFFICULTY_DC; INTENT/NPC/WORLD_UPDATE/DM schemas | 450 + 250 | S8 |

What stays in `game.py` (target ≤ 1 500 lines):
- stdlib and sibling imports; one generated, explicit re-export block per gamecore module (`from gamecore.narrator import (a, b, ...)`), so "where does X live" is answered by one grep;
- `GameSession`, `_ACTIVE_SESSION`, `_DEFAULT_SESSION`, `_session`, `_restore_in_place`, `_bind_session_engine`, `create_session`, `_CHARACTER_GLOBALS`, the `_GameModule` class swap, the import-time `initialize_game(...)` call, the `__main__` terminal entry.
- Reason for keeping the session core: 231 test references to `_DEFAULT_SESSION`, 5 files assign/patch it, 112 `_ACTIVE_SESSION.set` sites, and `GameSession` snapshot/restore is Undo. Moving it buys no feature speed.

Public facade: `import game` stays the only supported entry for the API, the 34 non-test modules and all tests. Every name game.py exposes today stays reachable as `game.X` with the same wrapping. `gamecore.*` is internal; nothing outside `gamecore/` and `game.py` imports it (rule test, section 6).

Rejected: splitting game.py into source fragments executed into one namespace. It keeps every patch working with zero body edits, but it is not a real module boundary, hides coupling and still breaks the source-reading tests.

## 2. Keeping the ~1 045 patches meaningful

Chosen: **facade re-export + seam names always looked up through `game`**, with a codemod for the bodies and two mechanical checks. No codemod of test patch targets.

Why not retarget the patches: `patch("game.roll_d20")` (283 uses) works today because every caller resolves the name in one namespace. After a split the name is looked up in many modules, so one patch would become N patches per test. Routing through the facade keeps "one seam, one patch" and leaves 358 test files untouched.

Rules for code inside `gamecore/`:
1. A name defined in the same module, and not a seam, is called directly.
2. Any other former game.py global is written `game.X` (module attribute, resolved at call time). `game.X` is the session-wrapped function, exactly what a bare name inside game.py resolves to today, so behaviour is the same.
3. A **seam name** (anything a test patches, assigns or `setattr`s on game) is always written `game.X`, even inside its own defining module.
4. Third-party seams stay module-attribute calls (`ollama.chat(...)`), never `from ollama import chat` — `patch("game.ollama.chat")` patches the ollama module itself (218 uses), so it keeps working wherever the call lives.
5. `gamecore/__init__.py` does `import game`; each gamecore module has a module-level `import game` and no top-level statement that reads `game.` (only defs, constants, imports). This should make both import orders work (unverified until the S1 pilot proves it in a fresh interpreter).

Wrapper: `_ENGINE_FUNCTIONS` filter becomes `value.__module__ in _ENGINE_MODULES` (`__name__` plus an explicit tuple of gamecore module names). The re-export blocks sit above that line, so moved functions are wrapped into game's namespace as before.

Mechanical proof that no patch silently stops applying:

| Check | What it proves | When |
|---|---|---|
| `test_patch_seams` (static, AST, new, browserless) — derives the seam set from all test files (`patch("game.X")`, `patch.object(game, "X")`, `setattr`, `game.X = ...`, aliases), then fails if any gamecore module loads a seam as a bare name, imports it with `from ... import`, or reaches it through any base other than `game` | no call site can bypass a patched name; new patches are covered automatically | every task (fast set) and CI |
| `test_game_facade_frozen` — frozen list of every top-level name of today's game.py; asserts each still exists on `game`, and every name wrapped today still has `_session_bound` | no name lost, no wrapper lost | every task and CI |
| Patch-hit census (dynamic, dev script) — a runner that wraps `unittest.mock._patch.__exit__` and logs, per test file and target, how many patches were entered and how many mock replacements were actually called; diff against the baseline, any drop is red | a patch that used to intercept calls still does | milestones (rides on the full run) |
| `move_check` (dev script) — for each moved def: strip the inserted `game.` prefixes, compare `ast.dump` against the def in `git show <base>:ai-dnd/game.py`; also run ruff F821 on the new module | the move is a pure move, no undefined name | every move task, and again on fresh main just before merge |

Limits: the census only counts `Mock` replacements (plain-function replacements are covered by the static rule only); `_patch.__exit__` is a private unittest API (pilot in S0, unverified).

## 3. Dynamic machinery

| Item | Handling |
|---|---|
| `globals()` bound wrapper | Stays in game.py. One change: module registry filter (section 2). Red test first: `game.<moved fn>(session=s)` works and binds `s`. Strongest-model review (session identity = save/Undo correctness) |
| Module `__class__` swap | Stays, untouched. Safe because no function reads character globals as bare names (verified); codemod refuses to rewrite any `_CHARACTER_GLOBALS` name |
| Import-time `initialize_game` | The call stays at the bottom of game.py, after binding. Gamecore modules may not call into game at import time (rule test) |
| `sys.modules[__name__]` passed to `arrival_narration.arrive` (18618, ~23920) | Becomes `game` in moved code — same object when game is imported normally |
| game.py run as `__main__` (runpy tests, terminal play) | Under `__main__`, `import game` from gamecore would load a second copy. S0 task with red test: early in game.py register the running module under the name `game` when `__name__ == "__main__"`. The existing 34 modules have the same latent issue today (unverified whether any test hits it) |
| `locals().get("preparsed_scene_intent")` (22553, inside the monster) | Harmless for the pure move (S2). In S3 it is replaced by an explicit variable before any block around it is extracted; own red test |
| Source-reading tests (51 files mention game.py / `__file__` / `getsource`) | S0: one test helper `api/tests/engine_source.py` (`ENGINE_FILES` = game.py + `gamecore/*.py`, `engine_source_text()`); the tests that scan "the engine" switch to it. Wider scan, same assertions = equal strictness; each rewrite goes on the approval list. Tests that pin exact (file, call site) pairs (`test_talk_mode_writers`, `test_refusal_census`, `test_narration_source_record`) are updated in the task that moves that call site, flagged "gevşetme olabilir" only if a boundary moves. `getsource(game._dm_prompt_note)` keeps working through `functools.wraps` |
| `engine_hash` | S0: hash over the sorted bytes of game.py + `gamecore/*.py`. Write-only today, old saves do not matter, but it is save code: red test + strongest-model review. Also re-check `scripts/development_archive.py`, `development_checks.py`, `security_gate.py` path lists (protect `gamecore/` too) |
| `fn.__module__ == "game"` checks elsewhere | unverified; scanned in S0 |

## 4. Stages and tasks

Every task: red test or check first; fast set = new tests + `test_patch_seams` + `test_game_facade_frozen` + size budget test + neighbour set (`api.tests.test_journey_runner`, `test_journey_report`, `test_journey_schema`, `test_journeys`); targeted set = every test file that names a moved function (picked by script); `move_check`; one implementer + one reviewer. One short-lived branch and PR per stage (S3: per task group), CI green before the next stage. "Strong" = independent review on the strongest model (Opus; fable is banned by owner rule).

| Stage | Tasks | Verification beyond the fast set | Review |
|---|---|---|---|
| **S0 Safety net** (no function moves) | 0.1 baseline: full suite flag off and on + census baseline + coverage baseline. 0.2 `test_game_facade_frozen` + `test_patch_seams` (passes trivially, proves the scanner finds all 70 names / 1 045 uses). 0.3 size budget test (section 6). 0.4 wrapper registry + `__main__` alias. 0.5 `engine_source` helper + source-reading test rewrites. 0.6 `engine_hash` + script path lists. 0.7 codemod + `move_check` + census scripts under `ai-dnd/scripts/` (dev-only), ruff pinned | 0.1 is the milestone run. 0.4-0.6: targeted + CI | 0.4, 0.6 strong; 0.5 approval list |
| **S1 Pilot** | 1.1 move dice (`roll_d20` = most patched name, 283) to `gamecore/dice.py`; prove both import orders in a fresh interpreter | **Full suite off + on, census diff = 0 drops.** This is the go / no-go for the whole method | strong (method gate) |
| **S2 Turn core out, unchanged** | 2.1 `turn_pipeline.py` (monster + `_narrate_resolved_turn`). 2.2 `turn_dispatch.py`. 2.3 update pinned call-site tests for the moved sites | journeys, turn / undo / money test modules that name the moved functions; CI | strong (turn runner carries commit, receipts, Undo — unverified which lines, assumed yes) |
| **S3 Break the monster** | 3.1 dev script listing, per top-level block, names read-before-write and written-then-read-after (inputs / outputs). 3.2 lift the 7 nested defs to module level with explicit parameters (231-line one first). 3.3 replace `locals().get(...)`. 3.4-3.8 extract the blocks of 645, 239, 118, 108 lines and the next largest as functions returning "final result or None"; only blocks with few outputs (≤ 5) are cut, the rest wait. 3.9 lower the budget allowlist | each task: journeys + zero-tolerance set + targeted; **full suite off + on at the end of S3**; census diff | every task strong |
| **S4 Narration** | 4.1 `narrator.py`. 4.2 `narration_safety.py`. 4.3 `lore_guard.py`. 4.4 (optional, owner decision 4) cut `_narration_safety_decision` (1 054 lines, 72 returns) with the S3 method | targeted + CI | normal; 4.4 strong |
| **S5 Intent, front, world turn** | 5.1 `intent.py`. 5.2 `intent_exec.py`. 5.3 `world_turn.py`. 5.4 `front_steps.py` | targeted + CI; **full suite off + on after S5** (flag is the front-proposal flag) | 5.4 strong (coin); 5.2 strong if travel commit writes money or save (unverified) |
| **S6 Combat** | 6.1 `combat_flow.py`. 6.2 `species_actions.py`. 6.3 pinned tests (`test_combat_v2_authoritative`, `test_refusal_census`) | targeted + CI | 6.1 strong (death checkpoint capture / restore) |
| **S7 World** | 7.1 `world_model.py`. 7.2 `world_context.py` | targeted + CI | normal |
| **S8 Save and leaves** | 8.1 `save_state.py`. 8.2 `character_setup.py`. 8.3 `rules_data.py` + `schemas.py` | targeted (save / load / campaign persistence) + CI | 8.1 strong |
| **S9 Close** | 9.1 vulture + coverage + reference scan → dead-code table for the owner. 9.2 final budgets, CLAUDE.md rule, preamble item. 9.3 whole-branch-equivalent review of the end state | **full suite off + on**, census, CI; owner play ≥ 10 min | 9.3 strong |

Full-suite milestones (both flag settings, never two at once): S0.1, S1, end of S3, end of S5, S9. Every stage PR also gets the CI run (all Python tests, 6 shards; which flag setting CI uses: unverified).

## 5. Tooling verdict

| Tool | Verdict | Limits |
|---|---|---|
| ruff | **Add in S0**, dev-only, pinned, not at the end as the outside plan says: F821 (undefined name) is the cheapest proof that a moved body has no dangling reference | Rules F821, F811, F822, F401 only; scope `game.py` + `gamecore/`; F401 ignored for game.py (re-exports); no formatter, no `--fix`, no repo-wide run. CI step only after owner approval at S9 |
| coverage.py | **Add**, dev-only, milestones only | Run at S0.1 and S9 inside the full runs (both flags, combined). Slow-down unverified. S0 result also marks moved functions with zero coverage for extra review. Never in the per-task loop, never in CI |
| vulture | **Use once in S9**, dev-only, report only | Whitelist = frozen facade list + seam set + API handlers. Never deletes, never in CI |
| import-linter | **No.** The layout is flat with function-level `import game`; the two rules needed (nothing imports `gamecore` except game.py; gamecore modules reach each other only through `game`) are a ~40-line AST test that the seam test already needs |
| desloppify | **No.** Installs code and hooks and overrides the agent's own analysis; conflicts with the owner's "no unverified skills / hooks / npx" and surgical-change rules |

Dead code: a function is put to the owner only if all four hold — vulture flags it; no reference by name anywhere in the repo including `artifacts/`, `scripts/`, `tools/`; zero coverage in both flag runs; no dynamic path (`getattr`, `__import__`, `globals()` scan). Output: one table (name, lines, last commit, the four evidences). Known size today: 5 functions, 44 lines — small; do not expect a big win. Deletion is a separate PR after the owner says yes; nothing is deleted during moves.

## 6. Stopping regrowth

- `api/tests/test_engine_size_budget.py` + `ai-dnd/engine_budget.json`: max lines per file (game.py starts at today's size, lowered in every move task; gamecore modules 2 500, except `turn_pipeline.py` until S3 ends), max function length 150 for new functions, an allowlist of today's oversize functions with their current sizes. Ratchet: the test also fails if a budget is more than 50 lines above the real size, so budgets can only follow the code down.
- `test_gamecore_import_rules`: only game.py imports `gamecore.*`; gamecore modules have no import-time call into game; no `from game import`.
- `test_patch_seams` stays forever (new tests keep patching `game.X`; new engine code keeps calling seams through `game`).
- CLAUDE.md (owner approves the text): no new function in game.py; new engine code goes to a gamecore module; a budget is raised only with Kadir's approval and a debt-register row. Same line in `docs/agents/implementer-preamble.md`.

## 7. Sequencing, size, risks, owner decisions

Sequencing
- Start after BM is on main and the owner's BM play gate is done. S0 changes no behaviour and can start earlier in its own worktree.
- No general feature freeze. One hard rule: while a stage is open, no other worktree edits the functions it moves (a moved block plus a concurrent edit loses the edit silently in conflict resolution). Stages are kept to one or two days; `move_check` is re-run on fresh main before merge. S2-S3 need a real turn-runner freeze.
- After S3 feature slices can resume in the turn core; S4-S8 can interleave with feature work, one cluster at a time, preferably the cluster the next feature needs.

Size (estimate, unverified): about 40 tasks — S0 7, S1 1, S2 3, S3 9, S4 4, S5 4, S6 3, S7 2, S8 3, S9 3; 12-16 sessions; 5 full-suite milestones ≈ 5 hours of test time.

| Risk | Mitigation |
|---|---|
| A patch silently stops intercepting | Static seam test every task + census diff at milestones; S1 pilot on the most patched name is the gate |
| Session wrapper lost on a moved function (190 `session=` call sites) | Registry change in S0 with red test; frozen `_session_bound` list |
| Import cycle / import-order failure | Rule 5 in section 2; fresh-interpreter test in S1 for both orders |
| S3 changes behaviour (263 locals, 74 returns) | Inputs / outputs computed by script, small-output blocks only, one block per task, strong review each, full suites + owner play after S3 |
| Concurrent edits lost during a move | Hot-zone rule, short PRs, `move_check` against fresh main |
| Terminal mode loads a second game copy | S0 alias + red test; or retire terminal mode (owner decision 5) |
| Many `game.X` prefixes make engine code noisier; facade stays a hub | Accepted for now: files become small and bounded. Removing the prefix for non-seam names is a later, per-cluster option, not part of this plan |
| Source-reading test rewrites loosen a guard | Shared helper widens the scan; every rewrite on the approval list |
| Memory / time: 5 milestone double runs | Never two full suites at once; pure-move tasks use targeted sets + CI |

Decisions only the owner can make
1. Add ruff, coverage.py and vulture as pinned dev-only tools (not runtime dependencies)? Recommended: yes.
2. Play gate cadence: play after S3 (the only stage that rewrites logic) and at the end, instead of after all ten stages? Recommended: yes.
3. Turn-runner freeze during S2-S3 (no feature work inside the turn core for those sessions)? Recommended: yes.
4. How deep to cut: stop at "no function above ~400 lines in the turn core" (S3 only), or also cut `_narration_safety_decision` and the other 500-line functions now (S4.4 and similar)? Recommended: S3 now, the others when a feature needs them.
5. Terminal mode (`python game.py`, 182 lines, still tested through runpy): keep it, or retire it? And at S9: which dead-code candidates to delete, and the CLAUDE.md rule text.
