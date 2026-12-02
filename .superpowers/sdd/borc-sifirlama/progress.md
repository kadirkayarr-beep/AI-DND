# SDD ledger — plan: docs/superpowers/plans/2026-11-26-borc-sifirlama-plani.md

## G0.1 — Kadir answers applied (2026-11-26, "Hepsi öneri")
- Answers written to docs/agents/borc-sorulari-20261126.md (S1..S39).
- Closed (27): wontfix (Kadir, S2-S9): D-320, D-021, D-343, D-404, D-424, D-327, D-246, D-168. ertelendi S10/S11: D-149, D-307. ertelendi S12 (17): D-312, D-315, D-029, D-022, D-025, D-026, D-014, D-009, D-169, D-271, D-042, D-048, D-050, D-058, D-358, D-066, D-023.
- Noted, still open (29): D-024 (S1, waits Jarvis PHB p.376), D-177, D-262, D-263, D-260 (G1.3), D-530 (G1.8), D-592 (S18 b; closes in G1.8 per Ruling), D-425, D-419, D-012, D-498, D-403, D-451, D-349, D-536, D-445, D-490, D-544, D-286, D-287, D-253, D-381, D-382, D-310, D-589, D-591, D-600, D-598, D-599.
- Open count (plan definition, 284 before): 284 -> 257 (D-023 also leaves the hand list because it is now ertelendi). Script count says 258 with D-023 still hand-listed.
- Ruling: S24-S30 rows get a note only, closed in their own G2.x/G3.x tasks — G0.1 scope is S1-S12 — wrong costs a one-line status edit.
Task G0.3: complete
Task G0.2: complete (branch task/borc-g02-20261126, head 53d1b301, merge none: branch had no commits and was already an ancestor of the wave branch)
- Ruling: D-086 closed on the plan's already_fixed basis (revert confirmed); CI trigger stays unknown, noted in the cell — wrong costs a one-line status edit. D-517 stays "kısmen" (verifier: remainder is live by design). Park: plan G0.2 names nonexistent module test_turn_core_route (real: test_engine_parts_pilot.TurnCoreRoute).
Task G0.5: complete (branch task/borc-g05-20261126, head 404f8f36, merge cc33008c)
Task G0.4: complete (branch task/borc-g04-20261126, head cc33008c, merge none: branch head already an ancestor of the wave branch; measurement file olcum-g04.md, D-302 closed per R-D078)
Task G1.4: complete (branch task/borc-g14-20261126, head 4790fd35, merge a6b2acc8)
Task G1.1: complete (branch task/borc-g11-20261126, head 510a64a6, merge d6a05637)
- Ruling: D-531 closed by G1.4 although create_app is still 477 lines — plan G1.4 owns D-531, Opus review approved the split, remaining routes are cohesive app wiring — if wrong, reopen as a size row in a later wave.
- Ruling: flag-on runs in round 1 for G0.2, G1.1, G1.4 used labels without the fon token, so they ran flag-off; G1.1 and G1.4 rechecked flag-on in round 2 Recheck; G0.2 had no code change.
Task G1.5: complete (branch task/borc-g15-20261126, head 91935555, merge 1ab4a501)
Task G1.2: complete (branch task/borc-g12-20261126, head f6f59c4d, merge 3f65ba71)
Task G1.6: complete (branch task/borc-g16-20261126, head a336aa12, merge 79390bba)
Task G1.7: complete (branch task/borc-g17-20261126, head 485f3bb6, merge f97afe77)
Task G1.3: complete (branch task/borc-g13-20261126, head 08ecabab, merge 322eb7ec)
Task G1.8: complete (branch task/borc-g18-20261126, head 1e978cdc, merge 5886f800)
Task DK1.1: complete (branch task/borc-dk11-20261126, head d827a075, merge a8212fef)
Task DK1.2: complete (branch task/borc-dk12-20261126, head d5aa5402, merge ffd9213a)
Task DK1.A: complete (branch task/borc-dk1a-20261126, head b0596a63015556a5477536b9e6e03fadd5c9116d, merge 2d6e77bc8ffe553804ba75689725753faa40aea0)

Task DK1.B: complete (branch task/borc-dk1b-20261126, head 1ce42a4bf57137b82a7e3447b18fe03b5d93aa35, merge 205f151af75a8d568b7755046f61231c783c9f5a)

## DK1 fix (wf_14daa5f5-5e2) — 2026-11-26
- Regate green: K2 all exit 0/allowed, K4 only 2 lines, neither real growth (test_front_voice pyright 88 = main's own 88; skylos no result, out of DK1 scope). K5 green both flags (869/457/114).
- Pyright measured like-for-like vs origin/main: main 15176, wave 15142 (report gate-20261126-dalga1/pyright-method.md). DK1 +78 was mostly env artifact.
- dilim0-ui CRLF failure did not reproduce (wave 53/53).
- Approval list (may loosen, equal strictness claimed): DK1.B census exemption renamed to _click_and_stage (same exception, new name); dilim0-ui c14/c15 rewritten via *StartingLevelControl.
- Ruling: BLE001 in routes_ambient cleared by re-raise restructure, not noqa — reviewer approved, noted noqa might be more honest; behaviour same — if wrong, one-line revert.
- Ruling: skylos left out of DK1 verdict — tool times out (grep budget), already so on 2026-11-25 baseline — if wrong, skylos rerun at wave 5 end gate.
- K6: wave PR opened. oynayış bekliyor: no main merge before Kadir plays >=10 min.
- CI red on PR #179 (run 45879604330, shard 4, twice, so not a flake): test_roadmap_b01.test_baseline_pins_verified_sources_and_locks — lockfile digest pin stale after G1.5 (audit fix) and D-607 (package removal) changed the lock on purpose. Evidence: gate-20261126-dalga1/ci-red-45879604330 (logs + zip). Root commits 91935555, d5aa5402.
- DK1.C ac883bd9 (merge 2e3d250b): source-baseline.json lock digest 66c82a6b... -> 4ec37613... (= CRLF digest of the committed lock). Approval list (may loosen): pin refreshed, still exact.
- Ruling: no independent review for DK1.C — one-line data pin, no money/save/undo, CI is the red-green proof — if wrong, one-line revert.
- Ruling (finding): local slot runs pass with both old and new digest, so slots cannot check this test (slot copy of lock or baseline not synced); K5 missed it for that reason. Parked under D-612 (slot sync of web deps), not a new row — if wrong, add a row at wave 2.
- PR #179 CI green at 2e3d250b (run 45882945373). Wave 1 K6 done; K7 oynayış bekliyor.
- Ruling: Wave 2 not started — CLAUDE.md play gate (no play: next slice does not start) outranks the plan's 'continue under 90%'; wave 2 would stack on unplayed wave 1 and pile up play debt — if wrong, cost is idle hours, start wave 2 on Kadir's word. Weekly 69% at 2026-11-26 22:3x.

## Wave 2 — 2026-11-26
- Kadir 2026-11-26: "Dalga 2 te başla" (wave 1 not played yet). Wave 2 branch borc/dalga-2-20261126 stacked on wave 1 head 2e3d250b; its PR waits for wave 1 merge and play O1-O7.
- Ruling: wave 2 in rounds; round 1 = A: G2.1,G2.2,G2.4,G2.5,G2.6,G2.7 / B: G2.3,G2.10,G2.11,G2.24,G2.12,G2.17; check weekly usage before round 2 (stop new tasks at 88%) — wave 1 real cost ~7 points for 8 tasks + gate — if wrong, a round stops early at the cap.
- Ruling: implementers also check gate tools (ruff/radon/vulture) on touched files before DONE, to avoid a DK2 K4 red like DK1 — if wrong, cost is a few minutes per task.
Task G2.1: complete (branch task/borc-g21-20261126, head 5ddf104b, merge 88b3e471)
Task G2.3: complete (branch task/borc-g23-20261126, head a005f166, merge 1f4cff5f)
Task G2.2: complete (branch task/borc-g22-20261126, head 1b9612dd, merge 433545bf)
Task G2.4: complete (branch task/borc-g24-20261126, head 2a66f2ff, merge 011def9d)
Task G2.10: complete (branch task/borc-g210-20261126, head 26112b29, merge 1b74fcf1)
Task G2.11: complete (branch task/borc-g211-20261126, head 3cc5a67d, merge b75b564c)
Task G2.5: complete (branch task/borc-g25-20261126, head 7a444aff, merge ec0372ca)
Task G2.24: complete (branch task/borc-g224-20261126, head 3b49796c, merge 80dc34e0)
Task G2.6: complete (branch task/borc-g26-20261126, head dd573ab7, merge 0d9beb89)
Task G2.7: complete (branch task/borc-g27-20261126, head 92c48f38, merge 6c0f905c)
Task G2.12: complete (branch task/borc-g212-20261126, head d74d06b3, merge e00dc792)
- Task G2.17: complete (branch task/borc-g217-20261126, head 83e19d92, merge 0216cf8d)

## Wave 2 round 1 done (2026-11-27)
All 12 tasks merged (wave head 9bf079b2). Weekly 69% -> 77%.
- Ruling: D-410 and D-226 go back to "kısmen" (G2.1/G2.4 reports say partial; merge marked closed) — reports are the evidence — cost if wrong: a closed row shows partial until rechecked.
- Ruling: REDFIX task first in round 2 lane A: trace test_thread_errand ErrandTable (2) and test_narrative_rebalance fallback test reds to their commit and fix — CLAUDE.md "bilinen kırıklar" — cost if wrong: one Sonnet task.
- Ruling: implementers write reports by bash heredoc when Write refuses (5 round-1 reports missing) — reviewers need the file — cost: none.
- Ruling: G2.16 and DK2 wait for the 2026-11-29 reset; round 2 alone is expected to reach ~86% (stop line 88%) — cost if wrong: a day later.
- Agent rule slips to report: G2.2, G2.7 ran rm -f on their own scratch files; G2.10 left C:/Users/Kadir/Desktop/fix_main_new.py; G2.6 replaced slot 9 web copy (/root/aidnd-env-9/web, old at web.old-g26).
Task G2.18: complete (branch task/borc-g218-20261126, head 42ff0958, merge 38848704)
Task REDFIX: complete (branch task/borc-redfix-20261126, head f5afdd7e, merge 15d15998)
Task G2.19: complete (branch task/borc-g219-20261126, head cccf33e5, merge 1ff0f532)
Task G2.9: complete (branch task/borc-g29-20261126, head 66418001, merge d2b4bfcc)
- Ruling (2026-11-27, Kadir asked): every "kısmen" row is open by the plan's closure rule and gets a task. After each wave gate, a "kısmen sweep" task list is built from the register (one task per file area) and runs before the next wave; rows that cannot close without changing behaviour go to Kadir as one wontfix list — plan goal is all rows closed — cost: extra tasks, roughly 1 point per 3 rows.
Task G2.21: complete (branch task/borc-g221-20261126, head 834321a3, merge cacf1f6d)
Task G2.20: complete (branch task/borc-g220-20261126, head b5def1db, merge 566bdda7)
Task G2.22: complete (branch task/borc-g222-20261126, head b2a28c8b, merge 240263ef)
Task G2.23: complete (branch task/borc-g223-20261126, head 54c3d616, merge 0540908f)
Task G2.8: complete (branch task/borc-g28-20261126, head 5d32a6f5, merge ec994fbc)
Task G2.25: complete (branch task/borc-g225-20261126, head cca62a2d, merge 9d0390b7)
Task G2.14: complete (branch task/borc-g214-20261126, head 0725a217, merge df799b26)
Task G2.26: complete (branch task/borc-g226-20261126, head 3ddceedd, merge d9c34a9f)
Task G2.13: complete (branch task/borc-g213-20261126, head bdbb85fe, merge c5c456c1)
Task G2.15: complete (branch task/borc-g215-20261126, head 8849fedc, merge c2c55642)

## Wave 2 round 2 done (2026-11-27, head e3e59ab7)
All 14 tasks merged. Weekly 77% -> 82% (measured ~0.4 point per task).
- Ruling: round 3 = REDFIX2 (D-638 census lock, test_spoken_promises red, thread_errand recheck) then G2.16 alone on slot 9 — wave goes to gate only green; fits under 88% (~84% expected) — cost if wrong: DK2 moves past the reset.
- Ruling: DK2 starts only if weekly < 86% after round 3; else after 2026-11-29 reset.
- Open from round 2: D-386 needs a local-only gemma driver outside slot.sh (G2.20); G2.21 browser checks for Kod-1 (roadmap-c06-level4-browser, play-screen-ui-regression).
Task REDFIX2: complete (branch task/borc-redfix2-20261126, head 02ac7f00, merge 0d406e6d)
Task G2.16: complete (branch task/borc-g216-20261126, head 4254ebc6, merge d0268270)

## Wave 2 round 3 done (2026-11-27)
REDFIX2 (D-638, D-654, D-657 closed; origin of spoken_promises red = G2.4 2a66f2ff) and G2.16 (D-520, D-548; D-515 partial, D-658) merged. Open: D-656 (stock-swap path lost its end-to-end guard). Weekly 82%.
- Ruling: DK2 gate started (weekly 82% < 86%) — wf_429e4c03-993, outputs AI-DND-TOOLS/gate-20261127-dalga2.
- Ruling: wave 2 rebuilt as borc/dalga-2b-20261127 without gitleaks false-positive commit 8849fedc (golden case names renamed); borc/dalga-2-20261126 kept as record — CI full-history scan cannot pass otherwise and the baseline may only shrink — cost if wrong: a rebuilt local branch, old one intact.
Task DK2.B: complete (branch task/borc-dk2b-20261127, head 7edbf454e95f92b5dea30c0e94f8bd0b938d8a16, merge 536ea2f8adb4a7aa3eabd2a23e93540e0717adbb)
Task DK2.A: complete (branch task/borc-dk2a-20261127, head 638fde479100f93647c22e8bf109bc88e5d5fc74, merge d9886067814a7bd8c82f98f92ff0bd2af1bb392f)
Task DK2.C: complete (head ce135b07aab2492229c5d1953e35e451f06de6ee, merge f4e6793d07f3d0bf37855caea4293b552a04f724)

Task DK2.D: complete (head c7a50985, merge 9fc2887d)
- Task DK2.E: complete (patch census report regenerated after CI red run 46081023223; lock unchanged). Ruling: no separate review — generated file from the repo tool, one test checks it — cost if wrong: CI red again.
- CI green on PR #180 head df5ba21a (quality gate + bounded verification 46082629114). Earlier reds: 46079890615 (certifi constraint, DK2.D), 46081023223 (patch census report, DK2.E); evidence in AI-DND-TOOLS/gate-20261127-dalga2/ci-red-*. Main merge waits for Kadir's play (oynayış bekliyor: O1-O7).

## Kısmen sweep (Kadir 2026-11-29: "Kısmen kalan satırların temizlik turu bunu bitir")
Correction: 37 partial rows, not 46 (46 counted every "kısmen (" occurrence).
- Ruling: agents start after the weekly reset (2026-11-29 20:00 local): usage is 92%, over Kadir's 90% line, and the sweep (~15 points) would hit the hard limit half-way — cost if wrong: ~2.5 hours later.
- Branch: borc/kismen-20261129 from borc/dalga-2b-20261127 (df5ba21a). Follow-up rows that carry a partial row's remainder close with it.
- Lane A (slot 9): K1 D-177 D-226 D-243(D-651) D-403 D-297 D-299(D-610) D-333(D-611) speech/reading, Opus; K2 D-502 D-581(D-646) turn end, Opus; K3 D-024(D-603) D-057(D-630,D-631,D-632) D-221 combat/spells, Opus; K4 D-530 D-592 long turn functions, Opus; K5 D-165 D-245 D-508 logging, Sonnet.
- Lane B (slot 2): K6 D-292 D-380 D-391 D-393 D-410 D-428 D-463 D-477 D-091 test hygiene, Sonnet; K7 D-560 D-566 D-574 UI, Opus (shop/undo/save flows); K8 D-507 D-514 D-515(D-658) D-517 D-523 D-594(D-653) D-601 dead code, Sonnet; K9 D-467 CI log evidence, controller.
- K0 first: independent review of DK2.C, DK2.D and DK2.E (merged without one; DK2.D changed CI dependency files).
- Not closable without Kadir (owner list, never closed silently): candidates D-333, D-221, D-428, D-592, D-601 whitelist.
- Kadir 2026-11-29: "şimdi başla" — lifts the 90% stop line for THIS sweep only. The start-after-reset ruling above and its ~15 point estimate are withdrawn (measured 0.36-0.67 point per task; 3-6 for tasks, 7-11 with gate). If the quota runs out, resume the same workflow after 20:00.
Task K0: complete (branch task/borc-k0-20261129, head ef58f009, merge d7ae5c92)
Task K1: complete (branch task/borc-k1-20261129, head a3ad377a, merge 6d0e1624)
Task K2: complete (branch task/borc-k2-20261129, head 5a557c0c, merge f49079bf)
Task K6: complete (branch task/borc-k6-20261129, head a49b9a74, merge b905a840)
Task K3: complete (branch task/borc-k3-20261129, head 85bd22c9, merge 4e8e09d7)
Task K7: complete (branch task/borc-k7-20261129, head e30ed079, merge 08bd6553)
- Kadir 2026-11-29: D-333 "hatırlamıyorum, kapat" — close it (no wrong routing could be produced in do mode; mode of play unknown). Apply to the register after the sweep workflow ends (its merge agents are the register's writer now).
- Ruling (no-approval-questions rule; the reports' recommendations): D-226, D-403 flag-off, D-630, D-631, D-632 close as wontfix with the report-K1/K3 reasons, D-057 closes with its three follow-ups; on the approval list as controller rulings — cost if wrong: reopen the row.
- Ruling: to do after K5/K8: D-610+D-299 (ask "Hangisine gidiyorsun?", journey 35 rewritten equally strict), D-393+D-292(D-155) one seeded helper + tripwire, D-410 option b (Undo/save-failure tests first), D-297 independent second check, then re-check the D-428 closure.
- Kadir 2026-11-29 21:20: "hızlandır testleri 1 e indir ram açtım baya, 3. kulvarı da aç ne gerekiyorsa yap." Ruling: one green run per task (flag on), flag-off/long/engine-lock/money sets move to the sweep gate, not dropped; reviewer reruns only for money/save/Undo tasks; written in the plan as "Tek koşu kuralı" — cost if wrong: a flag-off break shows at the gate instead of in the task.
- Ruling: lane C = worktree AI-DND-borc-C, slot 1 (unused since 2026-11-17, Python tests only; its web copy is stale). Slots 3/4/5 stay banned (the order does not name them). K4 fix and K8 keep the old regime because stopping them loses work; K5 reads the new rule from the plan. Lane C workflow implements and reviews only; merges happen after wf_8333ef9d-952 ends — cost if wrong: later merge conflicts.
- Task K9: D-467 evidence: run 46082629114 job 140784871572 (bounded-gate) lists all 9 tests (PilotRollD20 both import orders, 4 test_character_identity_persistence, 4 test_f03_fault_chains), each ok; "Ran 9 tests in 13.438s", "OK", no skipped. Register closure with the pending closures.
Task K4: complete (branch task/borc-k4-20261129, head a302e1b4, merge 4fd8a97b)
Task K8: complete (branch task/borc-k8-20261129, head c53d8108, merge 6ab19ca5)
Task K5: complete (branch task/borc-k5-20261129, head 64ae3f16, merge 2c50d8bd)
- Ruling: after wf_8333ef9d-952, workflow borc-kismen-d runs lane A K12 (D-410 b) then K16 (D-530 a, follows S17 a) and lane B K14 (D-165 B, D-667, D-659, D-660, D-661, D-666) then K15 (D-662..D-665); follow-ups opened by the sweep close in the sweep (no new debt). Lane C branches merge after it ends — cost if wrong: one more merge round.
- Register closure 2026-11-29: closed D-333, D-467, D-057, D-601; wontfix (proofs checked in code and K1/K3/K5/K7/K8 reports): D-226, D-403, D-630, D-631, D-632, D-508, D-507, D-514, D-515, D-658, D-517, D-523, D-566; all on the approval list. Ruling: wontfix by controller under the no-approval rule, Kadir may reopen any row — cost if wrong: one reopened row.
Task K14: complete (branch task/borc-k14-20261129, head a2944d55, merge 694fd83b)
Task K15: complete (branch task/borc-k15-20261129, head 028e38c1, merge 804d92a9)
Tasks K10, K11, K13: complete (integration task/borc-lanec-20261130, head e2cc5e3c fast-forwarded; lanec-green-fon 372 OK); D-610, D-299, D-393, D-292, D-297 closed
Task K12: complete (branch task/borc-k12-20261129, head bc03f498, merge aad7bbb0)
Task K18: complete (branch task/borc-k18-20261130, head 873ea6af, merge d7ef128b). Ruling: K17 not approved after its rounds; K19 carries it (merge onto the tip, findings, R8/R9, D-670, D-671) so the sweep leaves no new debt - cost if wrong: one more task.
Task K16: complete (branch task/borc-k16-20261129, head dbc1d8c4, merge 164d83a1)
Ruling: D-530 closed with the K16 sizes as shrink-only ceilings - every remaining cut needs a behaviour choice on the money/Undo path - cost if wrong: one reopened row. K20 carries D-674, D-675 (slot 9).
Task K20: complete (branch task/borc-k20-20261130, head 26f32821).
Task K19: complete (branch task/borc-k19-20261130, head 6034fe53; carries K17).
Task K21: complete (branch task/borc-k21-20261130, head 6756aa4b, merge 46c5ebaf)
Task K22: complete (branch task/borc-k22-20261130, head bd786e2e, merge 30eb454e)
Task K23: complete (branch task/borc-k23-20261130, head ded39592, merge c7e76fce)
Task K24: complete (branch task/borc-k24-20261130, head 71fc34a8, merge 1d7b01f8)
Task K25: complete (branch task/borc-k25-20261130, head 2e69e333, merge 1df3b491)
Task K26: complete (branch task/borc-k26-20261130, head 8974cc13, merge 2a085ecc)
Task K27: complete (branch task/borc-k27-20261130, head 52deab5b; controller read the diff; D-665 closes when the CI fallow step prints no NEW line)
Sweep gate: green. CI 46395884771 and 46395884520 success at 7bad4aac; D-665 closed; D-098/D-099/D-170 cells no longer say waiting (owner played them 2026-11-15). Partial left: D-091, D-221. PR #181 waits for owner play (oynayış bekliyor).
2026-12-02: desktop tidied (idle worktrees moved to Calisma/AI-DND, map in AI-DND-TOOLS/MASAUSTU_TASIMA_20261202.tsv); HANDOFF is docs/agents/HANDOFF.md. Nothing running; next is wave 3, waits for the owner's start.
