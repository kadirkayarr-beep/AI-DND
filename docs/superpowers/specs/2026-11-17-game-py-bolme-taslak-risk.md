# game.py split — RISK-FIRST design

Base: worktree `AI-DND-k2-bolme-tasarim`, origin/main 088011b3, `ai-dnd/game.py` 25 050 lines. No repo file edited, no test run.
Measurement script: `C:\Users\Kadir\AppData\Local\Temp\claude\78777e1330dade8c\ffddfb87-c766-445f-8516-9777998f1be5\scratchpad\risk_measure.py` (read-only, bytecode + AST).

## 0. What I verified in code (drives every choice below)

| Fact | Where | Consequence |
|---|---|---|
| `_ENGINE_FUNCTIONS` keeps only functions with `value.__module__ == __name__` | game.py 24262 | A function moved to another module and re-imported is **not wrapped**: `f(session=...)` and `session.f(...)` (`GameSession.__getattr__`, 24474) stop working. Filter must be widened, proven by a golden list. |
| `_bind_session_engine` replaces every name in `globals()` with `bound` | 24808-24824 | Bare internal calls already go through the wrapper. A call written `game.f(...)` from another module hits the same wrapper: same behaviour. |
| Peers reach game with function-level `import game` + `game.X` | combat_lifecycle 356, dialogue_runtime 210, shop_trade 57, grounded_action 430 ... | The "hub" idiom already exists; the split reuses it, adds no new pattern. |
| game.py is also run as a second instance: `runpy.run_path(game.py, run_name="__main__")` and `exec(source, plain_dict)` | test_regression.py 821, test_sessions.py 4195 | A moved function that reads `game.X` talks to the canonical module, not the second instance. Must be decided up front (owner decision 1). |
| `engine_hash` = sha256 of game.py bytes; written at 695 and 840; no read or compare in production code; one test asserts it is not listed | campaign_store.py 583-587, test_campaign_persistence 305 | Split cannot break loading. Hash stops covering moved code unless widened. |
| 151 of 521 functions are closed pure leaves (3 169 lines): they reference only builtins, stdlib, constants, classes, each other | script | Lowest-risk function batch. |
| 240 functions load `_session` directly (15 551 lines) | script | The bulk is stateful; it needs the hub rule. |
| 1 internal call passes `session=` (`_front_wield`); 0 bare reads of the 22 `_CHARACTER_GLOBALS` names; 0 decorators; 6 functions with non-constant defaults | script | Wrapper and module-class swap are not entangled with function bodies. |
| `sys.modules[__name__]` used in `_local_place_turn`, `_run_player_turn_internal`; `__name__` in `_repair_dilim1_fields`, `_repair_dilim2_fields`; `locals()` in `_run_player_turn_internal` | script | These 4 functions need a hand edit when moved (not mechanical): move last, strongest review. |
| Only non-def top-level statements: 24831 `_bind_session_engine()`, 24832 `initialize_game(...)`, two `if __name__` blocks | script | Import-time order is simple and stays in game.py. |
| Dotted patches: only `game.ollama.chat` (230). Plain-assignment patches in tests: 5 (`character_name`, `current_hp`, `ask_dungeon_master`, `_current_door`, `engine.chat`) | grep | `ollama.chat` patches the ollama module itself: reaches every module. |
| CI runs `scripts/full_python_suite.py --shard N --of 6`; no ruff/vulture/coverage anywhere | ai-dnd-ci.yml 124 | Tools are new dev dependencies. |

Unverified: whether anything depends on `fn.__module__ == "game"`; whether terminal mode is already split-brained today (peers import the canonical `game` while the loop runs in `__main__`); exact wrapped-name count (expected 517); cost of coverage on the suite; whether the game is packaged anywhere that would need the new folder listed.

## 1. Target end state

Package `ai-dnd/game_parts/` (name avoids `engine`, which tests use as an alias for game). Line counts come from recon keyword groups and are rough; the final cut is fixed in stage 0 by a call-graph cluster report.

| Module | Holds | ~lines |
|---|---|---|
| `tables.py` | RACES, RACE_FEATURES, CLASSES, CLASS_FEATURES, CLASS_HIT_DICE, SKILLS, CLASS_SKILL_OPTIONS, DIFFICULTY_DC, RANDOM_NAMES | 500 |
| `schemas.py` | INTENT_SCHEMA, NPC_SCHEMA, LOCATION_SCHEMA, WORLD_UPDATE_SCHEMA, DM_RESPONSE_SCHEMA, speech schema, `system_prompt` | 350 |
| `text_rules_a.py`, `text_rules_b.py` | the 151 closed pure helpers + their regex constants | 3 500 |
| `character_rules.py` | character, skill, species, dice | 1 500 |
| `places.py` | local place, tavern, door, travel | 2 400 |
| `intent.py` | parse/normalize/validate intent | 1 400 |
| `dialogue.py`, `lore.py` | NPC talk, names, lore questions | 3 200 |
| `narration.py`, `narration_safety.py` | narrate, finalize, safety decision | 3 100 |
| `living_world_turn.py` | fronts, time, incidents | 2 300 |
| `combat_flow.py` | attack, damage, heal, death | 1 800 |
| `coin.py` | money, shop, trade (money) | 1 000 |
| `savefile.py` | save payload, validate, load, migrate (save) | 1 100 |
| `turn.py` | dispatch, keyed turn, `_run_player_turn_internal` (Undo path) | 3 900 |
| `terminal.py` | terminal loop, `start_terminal_game` | 250 |
| **game.py (stays)** | imports, explicit re-export lines, `world_state`/`messages` seeds, `GameSession` (439 lines, snapshot/restore = Undo), `_restore_in_place`, `_session`, wrapper, `create_session`, module-class swap, the import-time `initialize_game` call | **≤ 1 500** |

- Public facade = `game` itself. All 245 external `game.X` names, 430 import sites and 1 045 patches keep working unchanged. Nobody outside game.py imports `game_parts.*`.
- Out of scope, stated plainly: this plan **moves** code, it does not rewrite it. `_run_player_turn_internal` (2 743 lines) and `_narration_safety_decision` (1 054) move whole. Breaking them up changes logic and is a separate later slice with its own characterisation tests.

## 2. Keeping the 1 045 patches meaningful

**Chosen: the hub rule.** Inside `game_parts/*`, every reference to an engine name is written `game.X` (module top: `import game`). Only stdlib names stay bare. game.py re-exports each moved name with an explicit `from game_parts.x import a, b, c` line placed where the block was.

Why this one:

| Option | Verdict |
|---|---|
| Facade re-export only, bare calls inside new modules | Rejected. `patch("game.roll_d20")` (283 uses) stops reaching moved callers; tests stay green and test nothing. |
| Codemod patch targets to the new modules | Rejected. Rewrites ~1 045 test lines (every one an approval-list item); a name looked up in 5 modules needs 5 patches. |
| Split the file but exec parts into game's namespace | Rejected as end state. Bytecode-identical and zero test change, but no real modules: ruff, vulture, graph tools see undefined names everywhere. Kept as fallback only if the owner refuses decision 1. |
| **Hub rule** | Zero test-patch edits. Attribute lookup at call time, so every patch on `game` reaches moved code. Same wrapper as today. Same idiom peers already use. One rule, checkable by machine. |

Cost, accepted: bodies gain a `game.` prefix (not a pure cut-paste) and coupling to the hub stays (made visible, not removed).

Mechanical proofs. K1-K3 gate every task (seconds); K4 gates every milestone.

| Check | What it proves | Output the owner can read |
|---|---|---|
| **K1 golden surface** (`api/tests/test_engine_surface_golden.py` + JSON): every name in `vars(game)`, its kind, `inspect.signature`, the exact set of `_session_bound` names | No name lost, no wrapper lost, no signature changed | "517/517 wrapped, 0 names missing" |
| **K2 move-equivalence** (`scripts/split_check.py <base> <head>`): for each moved function, `ast.dump` of old body == new body after stripping the `game.` prefix (only for names that existed in base game.py); every function left in game.py identical; module level of parts holds only imports, defs, classes, constants with no `game.` | The move changed nothing but the prefix | "212 moved, 212 identical, 0 changed" |
| **K3 patch-reach, static** (`api/tests/test_engine_patch_reach.py`): AST census of every patch target on game (string targets, `patch.object`, `monkeypatch.setattr`, `setattr`, plain assignment; aliases `engine`, `loaded_engine`, `live_engine`); fails if any part loads an engine name bare, uses `from game import`, or reads `game.<character global>` | Escape is impossible by construction | "70 patched names, 0 bare uses in parts" |
| **K4 patch hit ledger, dynamic** (`scripts/patch_ledger.py`, switched on by an env var in the test slot only): records for each (test, patch target on game) whether the replacement was called. Baseline before the split; diff at every milestone | Direct proof: no patch that used to fire has gone silent | "9 812 patch activations, 0 went from hit to not-hit" |

K4 feasibility is unverified (it hooks `unittest.mock._patch` enter/exit; plain-function replacements need a counting wrapper). If it cannot be built cleanly, K3 plus full suites remain, and that gap goes to the owner.

## 3. Dynamic machinery

| Item | Handling |
|---|---|
| `globals()` bound wrapper | Stays in game.py. One-line widening: `value.__module__ == __name__ or value.__module__ in _PART_MODULES` (explicit tuple, so the functions game.py already imports from other modules stay unwrapped as today). K1 pins the wrapped set before and after. Strongest-model review (session binding sits under save and Undo). |
| Module `__class__` swap | Untouched, stays in game.py. Parts may not read `game.<character global>` (K3); today no function does (measured 0). |
| Import-time `initialize_game(...)` | The call stays at the same place in game.py, after all part imports and after `_bind_session_engine()`. Parts run no game access at import (K2 module-level rule). The 6 non-constant defaults are checked by hand in their task. |
| Import order / cycle | `game_parts/__init__.py` contains `import game`, so any first import order ends with game fully loaded. A subprocess test imports each part first. |
| Second instances (`__main__`, plain exec) | Decision 1. Recommended: the terminal loop moves to `game_parts/terminal.py`; the `__main__` guard becomes "import the canonical game, run its terminal main". `test_terminal_skill_command` and `test_exec_namespace_scalars_are_not_a_state_input` are rewritten against the real module with equal strictness, flagged "gevşetme olabilir", approval list. |
| `sys.modules[__name__]`, `__name__`, `locals()` (4 functions) | `sys.modules[__name__]` becomes `game` by hand. K2 flags these as non-mechanical; they are listed in the review brief. |
| Source-reading tests (51 files) | Stage 0 census in four classes: whole-text scan, `getsource(game.fn)` (keeps working: `inspect` follows `__wrapped__`), AST of `game.__file__`, `("game.py", name)` call-site tables. One helper `engine_source_files()` returns game.py + parts; text and AST scans read through it (a superset, not looser). Call-site tables are updated in the task that moves the function. All go on the approval list. |
| `engine_hash` | Widen to sha256 over game.py + sorted `game_parts/*.py`, red test first, strongest-model review (save code). Nothing compares it, so loading cannot break. |
| Path guards | `scripts/development_archive.py`, `development_checks.py`, `security_gate.py`, `test_development_tooling.py` get `ai-dnd/game_parts/` beside `ai-dnd/game.py`. |

## 4. Stages and tasks

Every task: red test or checker first; K1+K2+K3; targeted tests = test modules that reference a moved name (list produced by `split_check.py`) + the fixed neighbour set (`test_journey_runner`, `test_journey_report`, `test_journey_schema`, `test_journeys`); one implementer, one independent reviewer. "Strong" = independent review on the strongest model. Milestone = full suite flag off, then flag on (never together), K4 diff, PR, CI green, owner approves merge.

| Stage | Tasks | Content | Review | Milestone |
|---|---|---|---|---|
| **S0 safety net** (no engine change) | 7 | K1 golden; K2 checker + self-test; K3 census test; K4 ledger + baseline; source-reading census + helper; size ratchet test (game.py may not grow); call-graph cluster report fixing the final cut; coverage baseline | normal | **M0** (also the K4 and coverage baseline) |
| **S1 one instance** | 2 | terminal loop to `terminal.py`, `__main__` guard delegates; rewrite the 2 instance tests | normal + approval list | — |
| **S2 data leaves** | 3 | `tables.py`; `schemas.py`; path guards. Plain re-export; identity asserted (`game.RACES is tables.RACES`). Patched constants (`RULE_ORDER`) and the session seeds stay in game.py | normal | **M1** |
| **S3 wrapper + hash** | 2 | widen `_ENGINE_FUNCTIONS` filter with an empty `_PART_MODULES`; widen `engine_hash` | **Strong** (session, save) | — |
| **S4 pure leaves** | 4 | 151 closed functions into `text_rules_a/b.py`, ~800 lines per task | normal | **M2** (measure suite duration: `game.` lookups pass through `_GameModule.__getattribute__`) |
| **S5a low blast** | 5 | `character_rules`, `places`, `intent`, `dialogue`, `lore` | normal | — |
| **S5b narration** | 3 | `narration`, `narration_safety`, `living_world_turn` | normal | **M3** + owner plays 10 min |
| **S5c money/save** | 3 | `combat_flow`; `coin` (money); `savefile` (save) | **Strong** for coin and savefile | **M4** |
| **S5d turn core** | 2 | `_dispatch_player_turn` and keyed turn; `_run_player_turn_internal` (the hand-edit functions) | **Strong** (Undo path) | — |
| **S6 close** | 4 | size budgets to final values; import-rule test; CLAUDE.md line + preamble item; dead-code evidence report; `graphify update .` | normal | **M5** + whole-branch review (strongest) + owner plays 10 min |

- 35 tasks, 6 milestones, 6 PRs. Each stage is its own branch off the latest main, so no long-lived branch.
- A task that fails K2 with a "changed" count above 0 is not fixed forward: the move is redone.
- No dead code is deleted and no function is renamed, reordered or reformatted inside a move task; mixing would void K2.

## 5. Tooling verdict

| Tool | Verdict | When | Limits |
|---|---|---|---|
| **ruff** | Add, dev-only, pinned | S0 | Check-only, never `--fix`, never `format`. Scope `game.py` + `game_parts/`. Rules F821 (undefined name: a missed name in a moved body otherwise crashes only when that line runs), F811, F401. Local gate from S4; CI step only after M5. |
| **coverage.py** | Add, dev-only, pinned, local only | M0 and M5 | Line coverage, one full run per flag. Used as dead-code evidence and to list never-executed engine lines. Not a gate, not in CI. Slowdown unverified. |
| **vulture** | Add, dev-only, one-off report | S6 | Whole repo incl. tests, min-confidence 60. Whitelist is needed because `session.<name>` reaches every wrapped function through `__getattr__`. Output is a candidate list, never a deletion list. |
| **import-linter** | No | — | Flat `sys.path` layout, hub cycle by design: contracts would be empty. A 30-line AST test does the job: only game.py imports `game_parts.*`; parts import stdlib + `game` only; no `from game import`. |
| **desloppify** | No | — | Installs code and hooks and tells the agent to follow its instructions; conflicts with "no unverified skills/hooks" and with surgical change. |

Dead code proof. A function goes to the owner only if all four agree: (1) no reference in any repo file, including `artifacts/`, `scripts/`, `tools/`, JSON and templates; (2) not reachable as `session.<name>` or through a `getattr` string; (3) zero coverage hits in the full suite, both flags; (4) vulture lists it. Result: one table in the decision list (name, lines, plain-Turkish "what it did", evidence, recommendation). Deletion is a separate small PR after M5, only on the owner's yes. Today's candidates: 5 functions, 44 lines (recon section 7).

## 6. Stopping regrowth

- `api/tests/test_engine_size_budget.py` + `engine_size_budget.json`: game.py ≤ 1 500 lines; each part ≤ 2 500; `turn.py`, `narration_safety.py` frozen at their size on arrival (may only shrink). Functions over 150 lines sit on a frozen list with their current length; no new entries, no growth.
- game.py name allow-list (from K1): a new top-level def in game.py fails the test.
- Import-rule test (section 5) and K3 stay permanently; K2 and K4 retire after M5.
- CLAUDE.md, one line, owner-approved: "game.py'ye yeni işlev eklenmez; yeni kod ilgili `game_parts` modülüne ya da kendi modülüne girer. Boyut bütçesi yalnız Kadir'in onayıyla yükseltilir." Same line as a checklist item in `docs/agents/implementer-preamble.md`.

## 7. Sequencing, size, risks, owner decisions

- Start only after BM is merged and the owner's BM play gate is passed. UI work (A2.2 B, v0) can run in parallel: it does not touch game.py.
- Freeze: no feature or bug-fix edits to game.py or `game_parts/` while a stage branch is open; urgent fixes land between stages. A moved block and an edited block cannot be merged safely by machine.
- Size: 35 tasks, about 8-10 sessions; 12 full-suite runs (~30 min each) plus the ledger and coverage runs.

| Risk | Mitigation |
|---|---|
| A patch silently stops applying | Hub rule + K3 per task + K4 per milestone |
| A moved function loses `session=` | K1 pinned wrapped set; explicit `_PART_MODULES` |
| Missed `game.` prefix, NameError only on a rare path | ruff F821 + K2 name check |
| Second instance (`__main__`, exec) diverges | S1 before any function moves; decision 1 |
| Hand edits in the 4 special functions | Moved last, listed in the review brief, strongest review |
| Something depends on `fn.__module__ == "game"` (unverified) | grep task in S0; K1 records `__module__` |
| Slower suite from `game.` lookups | Measure at M2; stop and report if over +10 % |
| Import cycle on unusual import order | `game_parts/__init__` imports game; subprocess import test per part |
| Save or Undo regression | S3, coin, savefile, turn on strongest review; zero-tolerance journeys in every milestone |
| Source-reading tests go blind | Census + helper in S0; table updates in the moving task; approval list |
| Long plan drifts from main | One short branch and PR per stage |

Decisions only the owner can make:

1. **Terminal play and second copies.** Accept that `python game.py` and the two tests that load a second copy of the engine are changed to use the single real module (2 tests rewritten, approval list)? Without this the hub rule is unsafe and only the weaker "same namespace, more files" fallback remains.
2. **Freeze.** Accept no game.py feature work while a stage branch is open (about 8-10 sessions in total, with gaps between stages)?
3. **Tools.** Approve installing ruff, coverage and vulture as pinned dev-only pip packages (no hooks, no auto-fix)? Desloppify stays out.
4. **Scope.** Accept that this plan only moves code, and that breaking up the giant functions (the 2 743-line turn function first) is a separate later slice?
5. **Cadence.** Six PRs, each needing a merge approval; 10-minute play at M3 and M5 only. Accept, or play at every milestone?
