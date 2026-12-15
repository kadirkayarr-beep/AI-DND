# HANDOFF (KOD 2, 2026-11-26) — do not commit

**State:** main f33d4cb2, CI green (quality gate + bounded verification). Wave 3 done (T6: desloppify 64.6). Quality gate done: PR #175 + #176 merged. Worktree AI-DND-k2-kapi on branch task/kalite-kapisi-skylos-20261126 (merged; start new branch from origin/main).

**Done:** report docs/agents/kalite-taramasi-20261125.md; baseline docs/agents/kalite-taramasi-20261125/baseline.json (+ make_baseline.py, pyrightconfig.json, importlinter.ini, engine_api_edges.py). Register 589 rows: 24 closed by verified sha, D-585..D-601 new. Tools: AI-DND-TOOLS/gate-venv-20261125 (Python 3.14), ripgrep in WinGet/Links (add to PATH for skylos), raw outputs AI-DND-TOOLS/gate-20261125/raw, refresh results AI-DND-TOOLS/gate-20261125/refresh.json.

**UPDATE 2026-11-26 later:** plan merged (PR #177, fd6be5bb; 285 rows, 55 tasks, 5 waves, 39 owner questions; Opus-reviewed twice). Flake D-602 fixed, PR #178 merged (main 5545f2bc, CI green). Wave 0 branch task/borc-dalga0-20261126 in this worktree; docs/agents/borc-sorulari-20261126.md (uncommitted) sent to Kadir; waiting for his answers. Next: execute plan via subagent-driven-development, Wave 0 (G0.2-G0.5) + Wave 1, lanes A slot 9 / B slot 2. Weekly 62%.

**Wave run:** workflow wf_f38155f0-c07 (lane A G0.5,G0.4,G1.1; lane B G0.2,G1.4) in worktrees AI-DND-borc-kontrol/-A/-B. G0.1 9931b407, G0.3 done (slot scripts). D-024: Jarvis verified (AI-DND-TOOLS/gate-20261125/jarvis-d024-unconscious-20261126.md, page 377); code compare d024-compare-20261126.md matches; before closing check 3 unchecked items (drop held items, concentration break, stable/temp HP no wake) and fix page 376→377; put in next round prelude.

**Round 1 done (wave branch b986ac2a):** closed D-078,079,304,306,344,086,478,302,094,173,531,532; D-517 partial. FINDING: slot launcher env is from scratch, so flag-on needs label token "-fon" + api.tests.gate_boot first; exporting AI_DND_FRONT_PROPOSAL does nothing. Round 1 flag-on runs for G0.2/G1.1/G1.4 were really flag-off. Round 2 workflow wf_77ff4a6c-3d7: prelude (D-024 close, G0.4 parks P1-P3 as new rows, G1.4 approval list, rulings), flag-on recheck G1.1/G1.4, lanes A G1.2,G1.3,G1.8 / B G1.5,G1.6,G1.7. Then DK1 gate + wave PR (no main merge before play). Weekly 63%.

**Round 2 done (wave head 3f93c7e3):** all 11 wave-1 tasks merged; partials D-024, D-177, D-245, D-299/297/333, D-530, D-560, D-574, D-592; new rows D-603..D-621. Rule slips by agents (report to Kadir): G1.3 used rm -f on an uncommitted temp file + left stash@{0} in borc-A; G1.5 ran read-only git commands naming the pnpm lock. D-612 (slots 3/4/5 stale web deps) cannot be fixed by me (slots 3-5 forbidden) — Kod-1/Kadir. DK1 workflow wf_56649b17-a42: DK1.1 (D-619,613,608), DK1.2 (D-607), then K2-K5 gate. After: K6 PR, CI, no main merge before play. Weekly 66%.

**DK1 first run:** DK1.1/DK1.2 merged (D-619,613,608,607 closed). K5 green both flags (both slots). K2 red only on knip shrink (3 G1.6 exports); K4 red: radon/vulture/ruff_extra/bandit/deptry/pyright growth (list AI-DND-TOOLS/gate-20261126-dalga1/k4-compare.txt; pyright +57 missing-imports = env artifact). Fix workflow wf_14daa5f5-5e2: measure pyright main vs wave same env, DK1.A (lane A) + DK1.B (lane B) fixes, regate K2-K5. Then PR.

**Old next (Kadir said "Evet, başla" 2026-11-26):** write the debt-zero plan (docs/superpowers/plans/2026-11-26-borc-sifirlama-plani.md): every open/partial row ends closed (fixed with red test first, Kadir wontfix, or false alarm with reason). Hard rule: fixes open no new debt; at end rerun every command in baseline.json COMMANDS and diff vs baseline.json. Steps: extract open rows (regcount.py in AI-DND-TOOLS/gate-20261125), classify with Sonnet agents (kind/files/size/test/deps), group into waves by priority (YÜKSEK D-227? D-560, D-574, D-585 first) and by file area (one writer per file set), budget estimate, Opus review, then execute. Money/save/undo rows: Opus independent review.

**Budget:** weekly all-models 61% at 2026-11-26 (resets 2026-11-29 17:00); stop new stages at 90%. Plan execution will not fit this week: plan + YÜKSEK/ORTA waves only.

**Open owner items:** play gate (no play since waves 1-3); D-595 (old evidence scripts: keep or exclude); required status checks on GitHub; D-236 needs a screenshot (browser tests are Kod-1 only).

**DK1 done, PR #179 open (wave head 2e3d250b), CI green (quality gate + bounded verification, run 45882945373).** First CI red: test_roadmap_b01 lock digest pin stale (G1.5/D-607 changed lock on purpose); fixed DK1.C ac883bd9 (source-baseline.json digest), on approval list. Slots cannot check that test (parked under D-612). Main merge waits for Kadir's play (ledger: oynayış bekliyor). Next: Wave 2 if weekly < 90%.

**Wave 2 started (Kadir: "Dalga 2 te başla", 2026-11-26, before playing wave 1).** Branch borc/dalga-2-20261126 stacked on wave 1 head 2e3d250b (controller worktree). Round 1 workflow wf_36306b73-d53 (task w3zx08u6t): A G2.1,G2.2,G2.4,G2.5,G2.6,G2.7 / B G2.3,G2.10,G2.11,G2.24,G2.12,G2.17. Then check weekly usage (stop new tasks at 88%), round 2 (A G2.9,G2.21,G2.8,G2.14,G2.13,G2.15 / B G2.18,G2.19,G2.20,G2.22,G2.23,G2.25,G2.26), G2.16 alone, DK2. Weekly 69% at start.

**Wave 2 (2026-11-27):** rounds 1-3 merged on borc/dalga-2-20261126 (head 65e303ee). DK2 red: gitleaks false positive in G2.15 golden (commit 8849fedc, history-wide), K4 growth (pyright like-for-like +103, vulture60 +32, radon +8, bandit +1, ruff_extra +1), K5 reds (g220_journey_towns, test_unseeded_sessions, test_no_real_ollama order, roadmap_b04 slot-env?). Fix workflow wf_57a803c1-177 (task wdefpa6xx): rebuild wave as borc/dalga-2b-20261127 without 8849fedc (old branch kept), DK2.A/DK2.B fixes, regate. Then push dalga-2b, PR stacked on #179. Weekly 84%; stop new tasks at 88%. Partial rows: sweep task list after each gate (ledger ruling).

**Wave 2 done (2026-11-28):** PR #180 (borc/dalga-2b-20261127, head df5ba21a) stacked on #179, CI green. Old local branch borc/dalga-2-20261126 kept (contains gitleaks false-positive 8849fedc; never push it). Weekly ~87%: no new stages until reset 2026-11-29 17:00. Next after reset: kısmen sweep (ledger ruling), D-386 local-gemma driver, D-656, then wave 3. Main merge of #179/#180 waits for Kadir's play.

**Kısmen sweep running (2026-11-29, Kadir: "şimdi başla", lifts 90% line for this sweep only).** Branch borc/kismen-20261129 (from dalga-2b, controller worktree), workflow wf_8333ef9d-952 (script borc-kismen.js). K0 = late review of DK2.C/D/E, lane A K1-K5, lane B K6-K8; K9 = D-467 CI log evidence (controller). 37 partial rows. After: wave gate (K2-K5 full, with fresh K4), push, PR stacked on #180, CI, owner list (SAHIP KARARI). If quota ends: resume with resumeFromRunId.
**Sweep 20:21:** K0, K1, K2, K6 merged (head 1ffe752e); partial 37 -> 29. Running: K3 (A), K7 (B); left K4, K5, K8. Check D-428 closure against report-K6 (impl said partly). Weekly reset: 0%. K0 finding: slot root pyproject/uv.lock are STALE (Oct 30), not absent, so slot results of roadmap_b04 prove nothing. Wave gate must run long/money set and test_contract_parity flag-on (K2 ran them off only).
**Sweep 21:20+:** K0-K3, K6, K7 merged or merging; K4 in review; K5, K8 left. Kadir closed D-333. Register closures for D-333 and the wontfix rulings wait for the workflow end (see ledger tail: rulings and extra task list D-610/D-299, D-393/D-292, D-410 b, D-297, D-428 recheck). Never ask Kadir to decide these again.

## 2026-11-29 21:30 hız emri
- Kadir: "testleri 1'e indir, 3. kulvarı aç". Planda "Tek koşu kuralı" (fb7cd4cd). Kulvar C = AI-DND-borc-C, yuva 1.
- Koşan: wf_8333ef9d-952 (K4 düzeltme, K8, sonra K5; birleştirir), wf_faf6a386-d8f (K10, K13, K11; birleştirmez, onaylanan dallar sonra elle birleşir). K12 ilk boşalan kulvara.
- D-467 kanıtı bulundu (defterde K9 satırı); bekleyen kapanışlarla birlikte deftere işlenecek. test_roadmap_b04 CI'da koştu mu: doğrulanmadı.

## 2026-11-30 kısmen turu bitti
- K0-K27 birleşti, borc/kismen-20261129 -> PR #181 (tabanı borc/dalga-2b-20261127, PR #180). CI 7bad4aac'de yeşil; üstüne yalnız defter commit'i.
- Kısmen kalan: D-091 (Kod-1 tarayıcı), D-221 (D-279, dalga 3). Defterde 104 açık satır: dalga 3 ve 4.
- Kapının bulduğu gerçek kırık: K21 (6756aa4b) yolculuk kararı; K25 (2e69e333) düzeltti.
- PR #179, #180, #181 Kadir'in oynayışını bekliyor; main'e birleştirme yok. Sıradaki: dalga 3 (oynayış kuralına bak), D-386, D-656.
