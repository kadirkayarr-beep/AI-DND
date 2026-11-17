# game.py split — design, angle: TEST INTEGRITY FIRST

Base: worktree `AI-DND-k2-bolme-tasarim`, origin/main 088011b3, `ai-dnd/game.py` 25 050 lines.
Method: brief + recon read; claims below re-checked in the worktree with read-only `ast`/`symtable`/grep scripts (scratchpad `t1.py`..`t4.py`). No repo file changed, no test run. `graphify query` was run first; it returned only generic nodes for these questions, so line reads followed.
Marking: **[V]** = verified by me in the code. **[U]** = unverified.

## 0. What I verified (the facts the design stands on)

| # | Fact | Evidence |
|---|---|---|
| F1 | Wrapper takes only functions whose `__module__ == "game"`, defined before line 24262. A function moved out and re-imported is **not** session-bound: `game.f(session=s)` and `s.f()` stop working. | [V] game.py 24262-24264, 24474-24478 (`GameSession.__getattr__`), 24808-24824 |
| F2 | Session is a ContextVar; nested calls in any module see the same session through `game._session()`. So moved code needs no session parameter. | [V] 24276, 24804-24806 |
| F3 | Patched names: 66 are `def`s in game.py (996 uses); `ollama.chat` 238 (module attribute, global effect); `game.ollama` 12; data `CLASSES`/`RULE_ORDER`/`RACES` 7; `uuid4` 1; builtin `open` 2 (`patch.object(game,'open',create=True)`); 2 non-literal patch targets (`test_job6_compound_trace.py:44`, `test_combat_v2.py:54`). | [V] t1.py + grep (my regex counts `roll_d20` 378; recon counted 283 with a narrower pattern) |
| F4 | **Concrete silent-escape case today:** `test_dialogue_live_context.py:119` patches `game.open` and (by its shape) asserts the file was not opened. If the function that calls `open(` moves, the patch no longer reaches it and the test stays green while testing nothing. Same class: `uuid4` (`test_sessions.py:3065`), `game.ollama`. | [V] lines exist; the assertion body itself [U] |
| F5 | The repo already has a convention for extracted code: 24 non-test modules do a lazy `import game` and call `game.X` (`game.ollama` 14, `game.roll_d20` 10, `game.world_state` 23). | [V] t2.py |
| F6 | `engine_hash` is write-only: written at `campaign_store.py` 695 and 840, never compared in `ai-dnd` Python or in `artifacts`/`lib` TS; two tests only assert it is **not** exposed in listings. | [V] grep |
| F7 | No function in game.py reads a `_CHARACTER_GLOBALS` name (`max_hp`, `current_hp`, ...) as a bare global; no module-level assignment of them. The `__class__` swap only serves outside readers (`game.max_hp`). | [V] t4.py (symtable) |
| F8 | Source-dependent tests: ~9 read game.py text/AST (8 of them contain negative assertions), plus writer-census tests that name the file: `test_coin_writers.py` (frame `co_filename`, money), `test_talk_mode_writers.py`, `test_narration_source_record.py`, `test_combat_v2_authoritative.py`. Tree scanners mostly use `rglob("*.py")`; `test_exits.py:211` uses non-recursive `glob("*.py")`. | [V] list; exact per-test behaviour [U] |
| F9 | Tests run under `unittest` via `scripts/full_python_suite.py`; CI lists only `api/tests/test_*.py`. The 36 root `ai-dnd/test_*.py` files are not in the CI shard list. | [V] `test_full_python_suite.py`, CI yml line 124; whether local `par` runs the root tests [U] |
| F10 | Dynamic leftovers: `locals().get("preparsed_scene_intent")` (22553, inside `_run_player_turn_internal`), `__import__("grounded_action")` (18329), `sys.modules[__name__]` passed out (18618, 23920). | [V] |
| F11 | `scripts/development_archive.py`, `development_checks.py:153`, `security_gate.py`, `campaign_store.py:134` use the game.py path. | [V] |

## 1. Target end state

Package `ai-dnd/game_parts/` (with `__init__.py`, so `test_d053` and `rglob` scanners cover it). Name is a working name. Line counts are estimates from the recon keyword groups; real borders come from the call-graph clustering in task T0.1 **[U]**.

| Module | Holds | ~Lines | Sensitive |
|---|---|---|---|
| `tables.py` | race/class/skill tables, schemas, regex/pattern tuples (pure data) | 1 300 | patched data (CLASSES, RACES, RULE_ORDER) |
| `text_tr.py` | Turkish text helpers, typo normalise, sentence split, name forms | 1 500 | - |
| `dice_checks.py` | `roll_*`, skill checks, species/character rules | 1 500 | 600+ patches land here |
| `world_model.py` | world updates, locations, local places, doors, travel, inventory, quests | 2 800 | - |
| `intent.py` | parse / normalize / validate intent | 1 400 | - |
| `npc_dialogue.py` | NPC reference, smalltalk, speech context | 1 600 | - |
| `lore.py` | lore question answers, unverified-claim checks | 1 600 | - |
| `living_world.py` | fronts, living-world plan, time, incidents | 2 300 | - |
| `economy.py` | coin, shop, trade | 950 | MONEY |
| `save_load.py` | save payload build/validate, load, migrations | 1 900 | SAVE |
| `combat_flow.py` | combat, damage, heal, death | 1 800 | death checkpoint = Undo-adjacent |
| `narration.py` | `ask_dungeon_master`, `finalize_narration`, fallbacks | 1 500 | - |
| `narration_safety.py` | `_narration_safety_decision` (1 054) + helpers | 1 600 | - |
| `new_game.py` | `initialize_game`, system prompt, start helpers | 500 | - |
| `turn.py` | `_dispatch_player_turn`, `_run_player_turn_internal` (2 743, moved whole), `_execute_intent_internal`, keyed turn | 3 900 | Undo / turn rollback |
| **`game.py` (stays)** | imports + explicit re-exports, `GameSession`, ContextVar, `_session`, `_bind_session_engine`, default session, import-time `initialize_game` call, module `__class__` swap, `create_session` | **≤ 1 200** | Undo snapshot code stays untouched |

- **Facade:** `game` stays the only public name. All 430 import sites and 245 `game.X` names keep working. Nobody imports `game_parts.*` directly in this plan.
- **Session core does not move.** `GameSession` (439 lines, snapshot/restore = Undo), `_DEFAULT_SESSION` (231 test refs), `_ACTIVE_SESSION` (120) stay in game.py. Reason: tests rebind and read these on `game`; moving them buys little and touches Undo.
- **Honest limit:** this plan is a physical split. It does not untangle `_run_player_turn_internal`; that needs its own later slice (behaviour risk, different safety net).

## 2. Keeping the ~1 045 patches meaningful

### Options

| Option | Test edits | Silent-escape risk | Verdict |
|---|---|---|---|
| A. Facade re-export + **every call from a part goes through `game.X`** | 0 | none if lint holds (provable) | **chosen** |
| B. Codemod patch targets to new modules | ~1 045 in ~358 files; each is a "test rewrite" for the approval list | high: a name called from two modules needs two patches | rejected |
| C. Write-through facade (`_GameModule.__setattr__` mirrors patches into part modules) | 0 | medium: second hidden mechanism on top of the wrapper; `patch.dict`, `delattr` paths | rejected |
| D. Plain re-export, parts import each other directly | 0 | **maximum**: this is the green-but-empty failure | forbidden |

### Why A
- It is what the repo already does in 24 modules (F5).
- Behaviour stays identical to today: an internal call today resolves a game global, which is the bound wrapper or the test's mock. `game.X(...)` from a part resolves the same dictionary entry at call time. Wrapper, patch and session behave the same.
- The move becomes a mechanical text transform: cut the function, write `game.` in front of every game-level name it uses. That is checkable by script (N5).
- Cost: part modules read `game.roll_d20(...)` instead of `roll_d20(...)`. Removing that prefix later (direct imports + retargeted patches) is a separate, optional, per-module step guarded by the same ledger (N4). Not in this plan.

### The safety net (built and proven before the first real move)

| ID | Check | Kind | Proves |
|---|---|---|---|
| N1 | **Facade manifest test.** Frozen file listing every top-level game name and kind (session-bound function / class / data / module). Test: bound-function set is equal and each has `_session_bound`; other names exist with same kind. Shrinks only through the approval list. | unittest, CI | no re-export or wrapper is lost (F1) |
| N2 | **Patch-target audit test.** AST scan of all tests (api/tests and root) for `patch("game.X")`, `patch.object(game,"X")`, `setattr(game,"X")`. Each X must be in the manifest, or in a short explicit list of builtins/imports (`open`, `uuid4`, `ollama`). Non-literal targets: frozen allow-list of 2. `patch("game_parts...")` is forbidden. Output: the **patch surface** set. | unittest, CI | every patch target is known; nothing new hides |
| N3 | **Routing lint test** over `game_parts/*.py` (stdlib `ast` + `symtable`, no new dependency): (a) only `import game`; no `from game import`, no imports between parts; (b) no bare reference to any manifest name or patch-surface name (including `open`, `uuid4`, `ollama`); (c) every global name used in a function is a builtin or a module-level import of that part (no dangling name); (d) `game.` attribute access only inside function bodies, never at module level, in default arguments or decorators; (e) top-level names unique across game.py and all parts. | unittest, CI | static proof: a patch on `game.X` reaches every caller, because no caller holds another binding |
| N4 | **Patch-hit ledger** (dev-only script, not CI). Runs the suite with `unittest.mock._patch.__enter__/__exit__` instrumented; records per (test id, target) whether the mock was called. Baseline on the pre-move commit, both flag settings. At each milestone: diff must contain zero "called before, not called now". Non-Mock replacements are recorded as "unknown" and counted. | script | dynamic proof; catches what N3 cannot (aliases stored at runtime) |
| N5 | **Move-equivalence script**, run by implementer and again by reviewer per move: AST of each moved function at base vs. after, with `game.X` normalised back to `X`, must be identical; game.py diff must be deletions plus import lines only. Output goes into the ledger. | script | the move changed no logic; review of 1 500 moved lines is a proof, not reading |
| N6 | **Source readers re-pointed first.** One helper `api/tests/engine_sources.py` returns game.py plus all part files. The ~9 text/AST readers and the 4 writer-census tests use it. Done while `game_parts` is empty, so results are unchanged. Each rewritten test gets a planted-violation proof (banned text placed in a temp part file makes it fail). | unittest + approval list | negative source assertions cannot go vacuous (F8) |
| N7 | **Coverage baseline** (dev-only): per-function executed-line counts for game.py before; same functions after the split must show the same counts at M3 and at the end. | script | tests still execute the same code |

**Net self-test (mandatory, task T0.5):** move one tiny pure function as a pilot, then plant three faults in a scratch commit: a bare call to a patched name, a missing re-export, a banned string in a part. N3, N1 and N6 must each go red. A net that was never seen red is not trusted.

Limits, stated: N4 uses a private `unittest.mock` API (pin to Python 3.13, dev-only). Whether it can run inside `slot.sh`/`par` without changes is **[U]**. Its overhead is **[U]**; if small, the milestone full run and the ledger run are the same run.

## 3. The dynamic machinery

| Item | Decision | Check |
|---|---|---|
| `globals()` bound wrapper | Stays in game.py. One-line predicate change in T0.5: wrap functions whose `__module__` is `game` **or starts with `game_parts.`**. Re-exports are explicit `from game_parts.x import a, b` lines placed **before** line 24262, so the existing tuple picks them up. No star imports. | N1 (set equality + `_session_bound`) |
| Late-defined, unwrapped names (`_restore_in_place`, `_session`, `_bind_session_engine`, `create_session`) | Stay in game.py, unchanged. | N1 kinds |
| Module `__class__` swap | Stays, untouched. Parts never need it (F7). | existing tests |
| Import-time `initialize_game(creation_choice="2")` | Call stays at the same place and order in game.py; the function body moves to `new_game.py` late (T4.3). Parts must not touch `game.` at import time (N3d), so the half-loaded module during the circular import is safe. | N3d; new test "fresh import leaves a complete default session" (determinism of that state **[U]**) |
| Circular import | Parts do top-level `import game`; game.py imports parts. Safe because attribute use is at call time only. `python game.py` as `__main__` would load a second copy; existing lazy-import modules already have this hazard **[U]**. Fix: terminal loop (182 lines) leaves game.py — owner decision 1. | N3d |
| `sys.modules[__name__]` passed out (18618, 23920) | In a part this becomes `game`. Same object. | N5 special-case, reviewer note |
| `locals().get(...)` at 22553, `__import__("grounded_action")` | Move unchanged inside their functions. Parked in the debt register; they break only if the turn function is later decomposed. | N5 |
| Source-reading tests | N6, before any move. Writer-census tests (`test_coin_writers` = money) are boundary redefinitions: approval list, flagged "gevşetme olabilir", strongest-model review for the coin one. | planted-violation proof |
| `engine_hash` | After the split, hashing only game.py would hash a rarely-changing facade: a value that looks alive and means nothing. Change `_engine_hash()` to sha256 over game.py + sorted `game_parts/*.py` bytes. Red test first: "changing a part file changes the hash". Never compared anywhere (F6); old saves do not matter (owner rule). SAVE-touching: strongest-model review. | new test in `test_campaign_persistence` |
| Path users (F11) | `development_archive.py`, `development_checks.py`, `security_gate.py` get `game_parts/` added where they protect or check game.py. | their existing tests, extended |

## 4. Stages and tasks

Each task: one implementer + one reviewer; targeted tests + fixed neighbour set (`test_journey_runner`, `test_journey_report`, `test_journey_schema`, `test_journeys`) + N1/N2/N3 tests; N5 output in the ledger for move tasks. "Strong" = independent review on the strongest model (Opus, per owner rule "no fable").

| Task | Content | Extra verification | Review |
|---|---|---|---|
| **S0 Safety net (no logic moves)** | | | |
| T0.1 | Inventory scripts: manifest, patch surface, call-graph clusters → final module borders; commit manifest fixture + N1 | N1 green on unchanged game.py | normal |
| T0.2 | N2 patch-target audit test | planted unknown target → red | normal |
| T0.3 | N6: `engine_sources.py`, re-point source readers and writer-census tests | planted-violation proof per test; approval list entries | **Strong** (coin census) |
| T0.4 | `engine_hash` over the file set | red test first | **Strong** (save) |
| T0.5 | Empty `game_parts/`, wrapper predicate, N3 lint, pilot move of one pure function, net self-test with 3 planted faults | all three nets seen red, then green | **Strong** (wrapper = every engine call) |
| T0.6 | N4 ledger tool + N7 coverage; baselines on the pilot commit, both flags | baseline files stored outside the repo or under `.local/` | normal |
| T0.7 | Terminal loop out of game.py (only if owner says so) | - | normal |
| **M0** | full suite flag off + on, CI green, PR | | |
| **S1 Leaves** | | | |
| T1.1 | `tables.py` (data). Mutable tables keep object identity via re-export; patched data read as `game.CLASSES` etc. | the 7 data-patch tests named and run | normal |
| T1.2 | `text_tr.py` | - | normal |
| T1.3 | `dice_checks.py` (`roll_d20`, `roll_attack`, ...: the acid test, 600+ patches) | targeted: 10 heaviest roll-patching test files | normal |
| **M1** | full off + on, **N4 diff = 0**, CI, PR | | |
| **S2 Rule domains** | T2.1 `world_model`, T2.2 `intent`, T2.3 `npc_dialogue`, T2.4 `lore`, T2.5 `living_world` | per task: tests that patch names in that module (list from N2) | normal |
| **M2** | full off + on, N4 diff, CI, PR | | |
| **S3 Money / save / combat** | | | |
| T3.1 | `economy.py` | coin-writer census, K2 tests | **Strong** |
| T3.2 | `save_load.py` (`open`, `uuid4` routed through `game.`; the two `game.open` tests named and checked by hand) | save/load round-trip tests | **Strong** |
| T3.3 | `combat_flow.py` (death checkpoint restore) | death/Undo tests | **Strong** |
| **M3** | full off + on, N4 diff, **N7 coverage equality**, CI, PR | | |
| **S4 Narration and turn** | T4.1 `narration`, T4.2 `narration_safety`, T4.3 `new_game`, T4.4 `turn` | T4.4: zero-tolerance journeys | T4.4 **Strong** (turn rollback/Undo); others normal |
| **M4** | full off + on, N4 diff, CI, PR | | |
| **S5 Locks** | | | |
| T5.1 | Size budget test (section 6) | planted oversize → red | normal |
| T5.2 | Dead-code report for the owner (section 5) | no deletion | normal |
| T5.3 | CLAUDE.md rule, GLOSSARY/ADR entry, `docs/design/INDEX.md` | - | normal |
| T5.4 | Whole-branch review on the strongest model; N4 + N7 final; morning summary | full off + on, CI | **Strong** |
| **Gate** | Owner plays ≥ 10 minutes | | |

Rules for every move task:
- Red first: before the move, N3 is shown red on a deliberately wrong draft of the new module (bare call), then fixed. That is the "red test" for a move.
- One module per task, one commit; nothing else in the diff (no renames, no reformatting, no "while I am here").
- game.py edits by other work are frozen while a stage is open (section 7).
- A targeted failure elsewhere is traced to its commit; no "it was already broken".

## 5. Tooling verdict

| Tool | Verdict | When | Limits |
|---|---|---|---|
| **stdlib `ast`/`symtable` tests** (N1-N3, size budget) | **Yes, in CI.** No new dependency; these are the real locks. | S0 | - |
| **coverage.py** | **Yes, dev-only** (pinned, not a runtime dependency, not in CI). | S0 baseline, M3, end | Slows the run **[U]** how much; API threads/subprocess config **[U]**. Report only. |
| **ruff** | **Yes, dev-only, narrow.** Rules F821 (undefined name), F401, F811 on `game.py` + `game_parts/` only. No formatter, **no `--fix`** (conflicts with "cerrahi değişiklik"). Second opinion to N3c, not the lock. | S0 onward, local | Blind with star imports (banned anyway). Not in CI in this plan. |
| **vulture** | **Yes, once, dev-only, report only.** | T5.2 | Every manifest name is reachable through `session.X` and `game.X`, so vulture alone proves nothing here. |
| **import-linter** | **No.** Needs a packaged layout; `ai-dnd` is a flat path dir (fit **[U]**). The three rules needed are ~40 lines of stdlib AST in N3. | - | - |
| **desloppify** | **No.** Installs code + hooks and tells the agent to follow its loop over its own analysis; conflicts with the owner's rule on unverified skills/hooks and with minimal, surgical change. | - | - |
| pyrefly | Already named in `pyproject.toml`; whether anyone runs it is **[U]**. Not relied on. | - | - |

**Dead-code proof (T5.2).** A function is reported as dead only if all four hold:
1. no reference by name outside its definition in the whole repo (ai-dnd, artifacts, lib, scripts, tools, scenario JSON, docs) — recon scanned only `ai-dnd`;
2. zero executed lines in the coverage run with the flag off **and** on;
3. not reachable dynamically: not in any `getattr(game, ...)`/`session.<name>` string pattern (recon found 2 `getattr` sites);
4. vulture agrees.
Output: one table for the owner (name, lines, what it did, last commit that touched it, risk if removed). Start list: the 5 recon candidates (44 lines). Nothing is deleted without his yes; deletion is its own small task with a red-green test where a caller could exist.

## 6. Stopping regrowth

- **Size budget test** `api/tests/test_engine_size_budget.py` (ratchet, CI):
  - `game.py` ≤ 1 200 lines;
  - each part ≤ 2 500 lines; listed exceptions (`turn.py`, `world_model.py`) frozen at their landing size, may only go down;
  - no new function over 150 lines; today's giants listed with ceilings equal to their current length.
  - Raising any number = approval-list entry.
- **Import rules** = N3, permanent. N1/N2 permanent.
- **CLAUDE.md, two lines:** "New engine code goes into the fitting `game_parts` module or its own module, never into game.py; game.py only re-exports and holds the session. Inside `game_parts`, call engine names as `game.X`; the size and routing tests are not loosened without the owner."
- Debt-register rows: the 2 743-line turn function, `locals()` lookup, the `game.` prefix style (removal plan), root tests outside CI.

## 7. Sequencing, size, risks, owner decisions

**Sequencing**
- Start only after BM is merged to main and the owner's play gate for BM is passed. Branch off fresh origin/main in its own worktree.
- No project-wide feature freeze. **game.py freeze per stage**: while a stage is open (target: one working day each), no other branch edits game.py or `game_parts/`. Other files are free. Between stages feature work may land; the next stage rebases first and regenerates nothing by hand (manifest changes go through the normal test).
- One PR per stage (6 PRs: S0-S5). Small PRs keep CI evidence per step and make a bad stage revertable alone.

**Size (estimate)**
- 23 tasks (S0: 7, S1: 3, S2: 5, S3: 3, S4: 4, S5: 4 minus T0.7 if declined), 7 Strong reviews.
- 6 milestones × 2 full local runs ≈ 6 hours of suite time, never two at once; plus N4/N7 runs if they cannot share the milestone run **[U]**.
- Roughly 8-10 sessions.

**Risks**

| Risk | Mitigation |
|---|---|
| Moved function escapes a patch; test green, tests nothing | N3 static proof + N4 dynamic diff; net self-test |
| Lost session binding on a re-export | N1 set equality; wrapper predicate reviewed Strong |
| Negative source assertion goes vacuous | N6 before any move, planted-violation proof |
| Circular import breaks at import time | N3d; pilot move proves the pattern before volume |
| Edit lost when a moved block was changed on another branch | per-stage game.py freeze; N5 runs against the stage base after rebase |
| Hidden behaviour change inside a "pure move" | N5 AST equivalence; N7 coverage equality; zero-tolerance journeys at T4.4 |
| N4 relies on private mock API / does not fit slot.sh | it is a second line; N3 is the lock. If N4 cannot run, say so in the ledger and keep N7 |
| `game.` attribute access is slower (module `__getattribute__` is Python-level) | expected negligible next to model calls **[U]**; measure suite time at M1 |
| Module borders from keyword groups are wrong | T0.1 call-graph clustering fixes borders before any move; a function may be re-homed later at near-zero cost because callers use `game.X` |
| Flaky suites blur milestone evidence | repo rule: pin seed, rerun; not bisect |

**Decisions only the owner can make**
1. Terminal play mode (`python game.py`, 182 lines): retire it, or keep it as a small separate file. (It is the cause of the double-load hazard.)
2. Timing: start after BM merge + BM play gate, with a one-day game.py freeze per stage — yes/no.
3. Merge rhythm: six small PRs (six approvals) or one large PR at the end. Recommendation: six.
4. Dev-only tools ruff, vulture, coverage.py (pip packages, no hooks, not shipped) — allow; desloppify — decline.
5. After the split: delete the proven-dead list or keep it; and whether the next slice is the real untangling of the 2 743-line turn function (this plan makes it safe to start, it does not do it).
