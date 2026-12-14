# Defter görünümü ve zar (arayüz 1. tur, oyun ekranı) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** The play screen becomes the approved open-book page (story first, bookmarks, margin notes), and every roll the engine makes is shown to the player and follows the 2024 dice guide.

**Architecture:** The A1 book kit (`src/components/kitap/*`, today used only by the dev gallery) becomes the shell of the real play screen. A new `pages/game/kitap-oyun.tsx` composes `KitapKabugu` + `Ayraclar` and re-houses the existing game components; the old banner, header, rail and drawers go. Rolls reach the UI only through API fields; the serializer is widened where a roll is made but not projected.

**Tech Stack:** React 19 + Vite + Tailwind (`artifacts/ai-dnd-experience`), node `--test` static/DOM tests, Python engine (`ai-dnd/`, `ai-dnd/game_parts/`), FastAPI serializers (`ai-dnd/api/`), OpenAPI codegen (`lib/api-spec`).

**Spec:** `docs/design/YENIDEN_TASARIM_PLANI_20261113.md` §3 (A0 answers, A0b T1-T13/G1-G13, A1, A2.5/A2.6/A2.7/A2.8/A2.10); decision note and target images `C:/Users/Kadir/Desktop/AI-DND-b01-isolated/kitap-taslagi-20261113/` (`KITAP_YONU_TASLAK_KARARLARI_20261113.md`, `hedef-resimler/01..13`); dice guide `docs/design/ZAR_KURALLARI_DND2024_20261114.md`; `CLAUDE.md` "Arayüz işi" and "Zar kuralları".

## Kadir için özet (sade)

- Bu dilim **oyun ekranını** kitap sayfasına çevirir: iki sayfa hikâye; Hikâye, Karakter, Çanta, Dünya, Günlük ayraçları; kenarda yeşil zar notu; el yazısıyla hamle; mühür (can) ve mumlar (büyü yuvası); Ayarlar'da "Arayüz" bölümü; telefonda tek sayfa.
- Zar: motorun attığı ama ekranda görünmeyen zarlar görünür olur (kaçış, yatıştırma, yiyecek arama, macera testleri; saldırıda iki zar, hasar zarları, güreş kurtarması). Bitkinlik cezası ölüm kurtarmasına da uygulanır (rehber 6.2).
- Bu dilimde **yok** (hedef resmi olmayan ya da ayrı ekran olanlar; kural: önce taslak): savaş ekranının yeniden tasarımı (A2.1), karakter kurma adımları (A2.2-A2.4, A2.12-A2.17), ana menü (A2.9), ölüm ekranı (A2.18), dükkân kartları (A2.19), büyü paneli (A2.20), sayfalama (G1, Kapı 1 sonrası). Bunlar bugünkü içerikleriyle çalışmaya devam eder; savaş, dükkân, seviye atlama kitabın sağ sayfasında açılır.
- Tahmin [T]: 1 gün; Opus ~7M, Sonnet ~3M, Fable (yönetim) ~1,5M token; tam paket 1; oynayış 1 (10 dk).

## Global Constraints

- Colours, fonts, spacing only from `src/index.css` variables; no hand-written colour code outside `src/components/kitap/cizimler/`.
- No raw `<select>`, checkbox, radio, `alert/confirm/prompt` in files this plan touches; use the kit (`AcilirListe`, `OnayKutusu`, `Anahtar`, `SeciciGrup`, `KitapDugme`, `Pencere`) or `src/components/ui`.
- Buttons at least 44 px. Text at least 12 px. Small text contrast at least 4.5:1 on its real background.
- Three themes must work: `gunduz`, `gece`, `karanlik`. At 390 px no horizontal scroll, one page.
- Keyboard: every control reachable, focus visible; bookmarks are Radix tabs (arrow keys).
- The screen never invents data: a number, name or note appears only if the API gives it. No `Math.random` for anything shown as a game roll.
- No all-caps labels, no gold-framed boxes, no explanatory filler text (decision note §4.7, T12, T13). Player-visible text is Turkish.
- Book rules (decision note §4): narration = body text; rule voice (dice, undo) = green italic margin note with a small icon; player's words = handwriting; an undone move is struck through, never deleted; gold only on pen nib, writing line, "new" margin note; red only on seal and ribbon.
- `data-testid` values of re-housed components stay unchanged. Transcript test ids keep the global entry index.
- Tests: static/DOM tests under `artifacts/ai-dnd-experience/tests/*.test.mjs`, added to `test:standard` in `package.json` (`tests/standard-wiring.test.mjs` checks wiring). **No new test in the browser suite** (`play-screen-ui-regression`, `r03-browser`, `roadmap-r09`, `*-browser`); scroll-follow guards go in the browserless harness `tests/helpers/story-follow-harness.mjs`.
- A test that pins the old layout may be rewritten only equally strict; every rewrite is listed in the task report under "Onay listesi" with old assertion, new assertion, and "gevşetme olabilir" where the boundary moved. No skip, no delete without a listed replacement.
- A file or export orphaned by a task is removed in that task (CI knip baseline may only shrink). Removal is a git commit, never a shell delete of untracked work.
- Engine: no new function in `ai-dnd/game.py` (ADR 0001); new code goes to the owning `game_parts` module. Dice: decision tree of the guide §2; no state change (coin, item, HP, ownership) before the roll resolves.
- Every test that starts a campaign pins the town (`api/tests/town_seed.py` → `fixed_town`; journeys: `campaign_seed`).
- Test runner (only this; never slots 3, 4, 5): UI `bash /c/Users/Kadir/Desktop/AI-DND-TOOLS/slot.sh 1 AI-DND-arayuz node` (prints `tsc=`, `c06=`, `std=`; logs `/root/aidnd-env-1/{tsc,c06,std}.log` in WSL `Ubuntu-24.04`). Python `bash /c/Users/Kadir/Desktop/AI-DND-TOOLS/slot.sh 1 AI-DND-arayuz test <LABEL> <TIMEOUT_S> api.tests.<module> ...`. Codegen `... slot.sh 1 AI-DND-arayuz codegen`. One run at a time in the slot.
- Fixed neighbour set in every Python run: `api.tests.test_journey_runner api.tests.test_journey_report api.tests.test_journey_schema api.tests.test_journeys`.
- Never: read key files, touch `pnpm-lock.yaml`, `git stash`, `git reset --hard`, `git clean`, force push, branch delete, `rm -r`. Commit only files the task changed. No push (controller pushes).
- Models: no Fable for subagents.

## Review Focus

1. Long narration (2 000+ characters) in two-page layout: the right page scrolls inside the page; composer stays visible; nothing overflows the book. Test in Task 3 (`hikayeBol` + CSS contract).
2. A layout or bookmark change while a turn is in flight: no sent line is lost, the pending player line stays visible (T5). Test in Task 2 (harness) and Task 3.
3. Non-caster character: no candle row, no empty "Büyü yuvaları" heading; rest buttons still present. Test in Task 4.
4. `skill_check_result` with advantage where both dice are equal, or with `d20_rolls` absent: margin note and die still show the engine's `d20`, never `NaN`/blank. Test in Task 3.
5. Death save with exhaustion that turns a natural 20 total below 10: natural 20 still gives 1 HP; natural 1 still two failures. Test in Task 6.

---

### Task 1: Book settings and story-hour theme (lib)

**Files:**
- Create: `artifacts/ai-dnd-experience/src/lib/kitap-ayar.ts`
- Test: `artifacts/ai-dnd-experience/tests/kitap-ayar.test.mjs` (wire into `test:standard`)

**Interfaces:**
- Consumes: `ArayuzDegeri` from `@/components/kitap/arayuz-ayarlari`; `KitapTemasi`, `HikayeSaati`, `VARSAYILAN_GORUNUM`, `VARSAYILAN_EL`, `kitapTemasi` from `@/lib/kitap-tema`.
- Produces:
  - `KITAP_AYAR_ANAHTARI = 'unwritten-kitap-ayar-v1'`
  - `VARSAYILAN_KITAP_AYARI: ArayuzDegeri` = `{ gorunum: 'saat', duzen: 'iki-sayfa', el: 'b', boy: 'normal', lambaKaranlikta: false, efektKapali: false }`
  - `kitapAyariOku(depo?: Pick<Storage,'getItem'>): ArayuzDegeri` — invalid JSON, unknown enum value or missing field falls back per field to the default; never throws.
  - `kitapAyariYaz(deger: ArayuzDegeri, depo?: Pick<Storage,'setItem'>): void` — storage errors swallowed.
  - `hikayeSaati(vakit: string | null | undefined): HikayeSaati` — engine `world.time_of_day` values: `dawn` → `gunduz`, `day` → `gunduz`, `evening` → `gece`, `night` → `gece`; anything else → `gece`.
  - `unwTemasi(tema: KitapTemasi): 'day' | 'night'` — `gunduz` → `day`, `gece` → `day` (paper is light), `karanlik` → `night`.
  - `useKitapAyar(): [ArayuzDegeri, (d: ArayuzDegeri) => void]` — state initialised from storage, writes on change.
  - `useKitapKok(tema: KitapTemasi, ayar: ArayuzDegeri): void` — while mounted sets on `<html>`: `data-kitap-tema`, `data-kitap-el`, `data-kitap-boy`, `data-kitap-efekt` (`kapali|acik`), and `data-unw-theme = unwTemasi(tema)`; on unmount removes the `data-kitap-*` ones and restores the previous `data-unw-theme` value.

- [ ] **Step 1:** Write failing tests (pattern: `tests/kitap-a1.test.mjs` / `tests/appearance-settings.test.mjs`): the four `hikayeSaati` mappings and the fallback; `unwTemasi` three values; `kitapAyariOku` with empty storage = default, with `{"gorunum":"mor","el":"c"}` = default except `el: 'c'`, with `not json` = default; write-then-read round trip.
- [ ] **Step 2:** Run `slot.sh 1 AI-DND-arayuz node`; expected `std` fails on the new file only.
- [ ] **Step 3:** Implement `kitap-ayar.ts` with the signatures above. Ruling in code comment: şafak = Gündüz (plan left it open; cost of being wrong: one line).
- [ ] **Step 4:** Run again; expected `tsc=0`, `std=0`.
- [ ] **Step 5:** Commit `Book settings store and story-hour theme mapping`.

### Task 2: Play screen in the book shell (A2.6, A2.8 "Arayüz")

**Files:**
- Create: `src/pages/game/kitap-oyun.tsx`, `src/pages/game/kitap-oyun.css`
- Modify: `src/pages/game-browser.tsx` (play phase renders `KitapOyun`), `src/pages/game/story-column.tsx`, `src/pages/game/session-chrome.tsx`, `src/pages/game/world-panels.tsx`, `src/pages/game/shell-parts.tsx`, `src/components/appearance-settings-panel.tsx` (replaced), `src/components/kitap/arayuz-ayarlari.tsx`
- Test: `tests/kitap-oyun-kabuk.test.mjs` (new, wired), rewrites of tests that pin the removed chrome (list them in the report)

**Interfaces:**
- Consumes: Task 1 (`useKitapAyar`, `useKitapKok`, `hikayeSaati`); kit: `KitapKabugu`, `Ayraclar`, `BolumBasligi`, `DurumSeridi`, `KayitBildirimi`, `KitapDugme`, `AyarCarki`, `ArayuzAyarlari`, `hikayeTekAkista`, `kitapTemasi`; `useIsMobile`.
- Produces: `export function KitapOyun(props)` in `kitap-oyun.tsx`; bookmark values `'hikaye' | 'karakter' | 'canta' | 'dunya' | 'gunluk'` (labels `Hikâye`, `Karakter`, `Çanta`, `Dünya`, `Günlük`); slot elements with test ids `kitap-sol-sayfa`, `kitap-sag-sayfa`, `kitap-islem-alani` (the area that holds level-up, offer, shop, combat, death, ambient and scene-idea panels), `kitap-ayrac-<deger>` panels. Task 3 and 4 fill these.

Layout decisions (target images 01, 03, 08, 11):
- Desk row, in order: theme button (same behaviour and labels as the gallery: `Gündüze çevir` / `Geceye çevir` while `gorunum === 'saat'` is NOT a fake clock here — in the game it switches `gorunum` to the opposite fixed theme; when `gorunum !== 'saat'` the button is `Hikâyenin saatine dön`), `Ayarlar` (`AyarCarki`), `Kaydet`, `Ana ekrana dön`, then `KayitBildirimi` (save result; error stays with `tekrar`). `Kaydet` and `Ana ekrana dön` keep their existing handlers and test ids.
- Theme = `kitapTemasi(ayar.gorunum, hikayeSaati(state.world?.time_of_day))`; `useKitapKok` applies it.
- Left page head: place name (`state.locations[state.location].name`) with the date label (`campaignDateLabel`) at the side. Right page head on Hikâye: `<name>, <level>. seviye` with `DurumSeridi` (slots from `state.spellcasting.slots`, HP from `character.current_hp/max_hp`, initial = first letter of the name). In one flow (phone or another bookmark open) the status strip rides beside the date on the left page, as in the gallery.
- Page number: the turn count (`state.turn_index`) once, bottom outer corner of the right page; on the phone bottom right of the single page.
- `ayar.duzen === 'karakter-acik'`: the Karakter bookmark is the one open on load. Otherwise Hikâye.
- Bookmarks house the existing content unchanged for now: Karakter = `CharacterPanel` + `SpellcastingPanel`; Çanta = `InventoryPanel`; Dünya = the Dünya, Kişiler and Çatışma parts of `WorldTabs`; Günlük = `JournalPanel` (+ quest journal). `DrawerSheet` use for these and the `preview-rail`, `preview-banner` ("GERÇEK KAMPANYA · Defter numarası"), `SessionHeader` are removed; anything they showed that is not placed above is listed in the report.
- Story: in this task the existing `Transcript` and composer render inside the book unchanged in behaviour: two-page layout → left page shows the transcript, right page shows `kitap-islem-alani` + composer; one flow → all on the left page. (Task 3 restyles and splits.) `useStoryScroll` keeps one scroll container.
- Settings (`AyarCarki` popover): `ArayuzAyarlari` (Görünüm 4 options, Sayfa düzeni, El yazısı, Yazı boyu) and below it a section headed `Okuma` carrying every remaining setting of the old `AppearanceSettingsPanel` (effects level, ink speed, high contrast, dyslexia font) on kit controls, wired to the existing appearance store. `efektKapali` is derived (`effectsLevel === 'off'`), not stored twice. The old panel's Gece/Gündüz/Sistem radio and the in-story `ReadingSettings` font-size/line-height panel are replaced by Görünüm and Yazı boyu (19 px / 21 px via `data-kitap-boy`). On the phone the popover is a bottom sheet (`Pencere`/sheet), per A0-5.
- Old `--unw` components inside the book inherit `data-unw-theme` from `useKitapKok`; check each housed panel is readable in all three themes (fix with tokens only).

- [ ] **Step 1:** Write failing tests in `kitap-oyun-kabuk.test.mjs` (render with the play fixture state used by existing DOM tests): five bookmark triggers with the exact labels and `role="tab"`; left head shows the fixture place name and date; right head shows `<name>, <level>. seviye`; no text `Defter numarası`, `GERÇEK KAMPANYA`, `YANINDA` in the markup; desk has buttons named `Ayarlar`, `Kaydet`, `Ana ekrana dön`; `data-kitap-tema` = `gunduz` for `time_of_day: 'day'` and `gece` for `'night'` with default settings, and = `karanlik` when settings say so regardless of hour; source contract: `kitap-oyun.tsx` and `kitap-oyun.css` contain no `#rrggbb`/`rgb(`, no `<select`, no `type="checkbox"`. Add to the follow harness test: after a bookmark change and back, the scroll-follow callbacks still target the live transcript container (T5).
- [ ] **Step 2:** Run node slot; expected new tests fail.
- [ ] **Step 3:** Implement. Keep `GameBrowser`'s data flow (hooks, handlers) as is; only the play-phase JSX and the removed chrome change.
- [ ] **Step 4:** Rewrite pinned tests equally strict (same facts asserted at their new place); list each in the report.
- [ ] **Step 5:** Run node slot; expected `tsc=0 c06=0 std=0`. If a failing test is unrelated to this task, trace it to its commit (`git log -S`), do not call it pre-existing without evidence.
- [ ] **Step 6:** Commit `Play screen moves into the book shell: bookmarks, page heads, desk row, Arayüz settings`.

### Task 3: Story in the book's voice: hand, margin notes, visible dice, writing field, microphone (A2.7, A2.5)

**Files:**
- Create: `src/lib/kitap-hikaye.ts`, `src/lib/use-dikte.ts`, `src/components/kitap/zar-notu.tsx`
- Modify: `src/components/campaign-transcript.tsx`, `src/pages/game/kitap-oyun.tsx`, `src/pages/game/story-column.tsx`, `src/components/skill-check-result.tsx`, `src/components/last-turn-bar.tsx` (placement only), `src/components/kitap/kitap.css` or `kitap-oyun.css`
- Test: `tests/kitap-hikaye.test.mjs`, `tests/zar-notu.test.mjs`, `tests/use-dikte.test.mjs` (wired); rewrites listed

**Interfaces:**
- Consumes: Task 2 slots; `TranscriptEntry`; `SkillCheckResult` (`d20`, `d20_rolls?`, `advantage`, `disadvantage`, `total`, `dc`, `outcome`, skill/ability label helper already used by `SkillCheckResultCard`); kit `KenarNotu`, `Zar`, `YazmaAlani` (`kip: 'yap'|'soyle'|'sor'`), `Mikrofon`.
- Produces:
  - `hikayeBol(entries: TranscriptEntry[]): { sagIlk: number }` — index where the right page starts in two-page layout: the second-to-last `kind === 'player'` entry if there are two or more player entries; the only player entry if there is one; `entries.length` if none. Left page = `[0, sagIlk)`, right = `[sagIlk, end)`.
  - `zarNotuMetni(r: SkillCheckResult): string` — `"<Beceri> zarı <total>, zorluk <dc>. Başardın."` / `"… Başaramadın."`; when there is no DC: `"<Beceri> zarı <total>."`.
  - `<ZarNotu result={SkillCheckResult} />` — `KenarNotu simge="zar"` with the sentence, a `Zar yuz={20} deger={r.d20}` (the natural d20 the engine kept), and a disclosure (`<details>`-free: kit `Ipucu` or a button with `aria-expanded`) that shows what `SkillCheckResultCard` shows today (both dice with the kept one marked when `d20_rolls` has two values, `Avantaj`/`Dezavantaj`, modifiers, total, DC, outcome). Existing `SkillCheckResultCard` test ids stay reachable inside it.
  - `KIP_ESLEME`: `do ↔ yap`, `say ↔ soyle`, `ask_dm ↔ sor`.
  - `useDikte(ekle: (metin: string) => void): { destek: boolean; dinliyor: boolean; degistir: (acik: boolean) => void; hata: string | null }` — Web Speech API (`SpeechRecognition || webkitSpeechRecognition`), `lang = 'tr-TR'`, final results only; `destek` false when the API is missing (button not rendered); `hata` = `'Mikrofon izni verilmedi.'` on `not-allowed`/`service-not-allowed`, `'Ses alınamadı.'` on other errors; stops on unmount.

Decisions:
- Player entry = `kitap-soz` handwriting line, no "Hamlen/Söyledin" label row; `say` mode shows the text in typographic quotes (as target 01); `ask_dm` keeps a small margin icon `kural` with note `Anlatıcıya sordun.`; display text still goes through `playerDisplayText`.
- Narration = `kitap-p`; the first narration entry of the transcript gets the drop cap class `kitap-ilk`; `InkText` reveal stays.
- Undone entry: struck through (`kitap-soz-silik`) with `KenarNotu simge="geri" silik` `Geri alındı.`; `undoNote` rows read `Son turu geri aldın.` as a margin note; `undoTargetUnknown` text stays.
- A narration entry with `skillCheckResult` gets `ZarNotu` in its margin (`kitap-satir` row). At 390 px the note goes under the paragraph (target 11).
- Money, job and journal margin notes appear only where the entry carries that data; today it does not, so none are rendered (debt row in Task 6).
- Two-page layout: left page renders entries before `sagIlk`, scrolled to its end whenever `sagIlk`, layout, font or size changes; right page renders the rest and is the `useStoryScroll` container; `kitap-islem-alani` sits after the last entry inside the right page flow; the writing field is pinned at the page foot. One flow: everything on the left page, same order. Long text scrolls inside the page (G1 pagination is out of scope).
- Composer = `YazmaAlani` (placeholder `Ne yapıyorsun?`, `Gönder`, modes `yap`, `söyle`, `anlatıcıya sor`). The `Kapat` composer button and the mode arrows go; `composerOpen` state goes if nothing else needs it (death still closes writing through the existing `writingClosed`). Conversation-target and combat-target pickers become `AcilirListe` above the field, shown only when the existing code shows them; `PrimalKnowledgeControl` and `TacticalMindControl` stay next to them. Sending, keyboard submit, disabled-while-sending, the "model did not answer / retry" notice keep their handlers and test ids (`input-player-message`, `button-send-turn`).
- `LastTurnBar` (Geri Al) sits under the writing field as a quiet row.

- [ ] **Step 1:** Failing tests. `kitap-hikaye`: 0, 1, 2, 5 player entries (expected `sagIlk`), entries ending in a pending player line. `zar-notu`: success/failure sentences with exact Turkish text; `d20_rolls: [14, 7]` with advantage shows both and marks 14; `d20_rolls` absent shows `d20`; equal dice `[9, 9]`; no DC; the die never shows a value different from `r.d20`. `use-dikte`: no API → `destek === false`; fake recognition emitting a final result calls `ekle('…')`; `not-allowed` → exact message. Transcript DOM test: undone entry has the strike class and `Geri alındı.`; `say` entry is quoted; test ids `transcript-player-<i>` / `transcript-narration-<i>` use global indexes on both pages; a 2 500-character narration renders inside the right page container (CSS contract: page flow `overflow-y: auto`, book root `overflow: hidden`). Harness: a new response arriving while Karakter bookmark is open still marks "new response" and jumping focuses the entry.
- [ ] **Step 2:** Run node slot; expected new tests fail.
- [ ] **Step 3:** Implement.
- [ ] **Step 4:** Rewrite pinned tests equally strict; list.
- [ ] **Step 5:** Run node slot; expected all green.
- [ ] **Step 6:** Commit `Story page: handwriting, margin dice notes with the engine's die, writing field and microphone`.

### Task 4: Karakter and Çanta pages (A2.10, target images 03, 04, 12)

**Files:**
- Create: `src/pages/game/kitap-karakter.tsx`, `src/pages/game/kitap-canta.tsx`
- Modify: `src/pages/game/kitap-oyun.tsx`, `src/components/character-panel.tsx`, `src/components/rest-controls.tsx` (placement), `src/pages/game/story-column.tsx` (rest controls leave), inventory panel file
- Test: `tests/kitap-karakter.test.mjs`, `tests/kitap-canta.test.mjs` (wired); rewrites listed

**Interfaces:**
- Consumes: Task 2 bookmark panels `kitap-ayrac-karakter`, `kitap-ayrac-canta`; kit `CanMuhru`, `BuyuYuvalari`, `BolumBasligi`, `KenarNotu`, `BosSatirlar`, `KitapDugme`.
- Produces: `KitapKarakter({ state, ...handlers })`, `KitapCanta({ state })`.

Decisions (Karakter, top to bottom):
- Name (large), under it `<race> <class>, <level>. seviye` (Turkish names from the existing name helpers); at the right `CanMuhru boy="buyuk"` with `<current> / <max>` in handwriting and the label `can`.
- `Büyü yuvaları`: `BuyuYuvalari` per slot level with only the level name under each group (T12). Non-caster: this block is not rendered at all.
- Rest buttons (`Kısa dinlenme`, `Uzun dinlenme`, existing `RestControls` logic and test ids) directly under the candles; for a non-caster directly under the head. They exist nowhere else on screen (K26). Disabled states and reasons stay.
- Six abilities in handwriting with an underline and the Turkish label under each (`Kuvvet`, `Çeviklik`, `Dayanıklılık`, `Zekâ`, `Bilgelik`, `Karizma`).
- `Yanında`: people in the scene (same source the old rail used). Empty → `BosSatirlar` with `Yanında kimse yok`.
- `Açık işler`: accepted quests, then offers not yet accepted with `KenarNotu simge="is"` `Henüz kabul etmedin.` If the UI already has an accept action for an offer, its button moves to this row; if not, no button (report it; debt row in Task 6).
- No "Notların" block (no engine data).
- Then, under `BolumBasligi duzey={3}` `Ayrıntılar`: everything else `CharacterPanel` and `SpellcastingPanel` show today (AC, proficiency, skills, XP bar, spells, class controls), unchanged in content, one text colour for body text (row 6-I).
- Old "YOLCU" / "Yolcu kaydı" titles go.

Decisions (Çanta): head `Çanta` with side text `Taşıdığın her şey`; rows as dotted-leader lines (name … quantity/state). Groups `Üstünde` and `Çantada` only if the data distinguishes equipped items; otherwise one list. `Kese`: wallet from `state.wallet.total_cp` in handwriting, formatted with the existing coin formatter. Empty inventory → `BosSatirlar` `Çanta boş`. No "Son değişiklik" note (no data).

- [ ] **Step 1:** Failing tests: caster fixture → seal with `43 / 49`-style text from the fixture numbers, candle groups equal to slot levels, rest buttons after the candles in DOM order and absent from the story page; non-caster fixture → no `Büyü yuvaları` text, rest buttons present; abilities six labels and the fixture numbers; empty scene/quests → the two empty texts; no `YOLCU`, no `Yolcu kaydı`; Çanta rows equal fixture inventory, wallet text equals the formatter output, empty text; source contract (no colours, no raw controls).
- [ ] **Step 2:** Run node slot; expected new tests fail.
- [ ] **Step 3:** Implement.
- [ ] **Step 4:** Rewrite pinned tests equally strict (`rest-controls`, `drawer-heading-band`, character panel tests …); list.
- [ ] **Step 5:** Run node slot; all green.
- [ ] **Step 6:** Commit `Karakter and Çanta pages on the book: seal, candles, rest under the candles, handwritten abilities, purse`.

### Task 5: Every roll reaches the screen (API projection + combat readout)

**Files:**
- Modify: `ai-dnd/api/serializers.py` (and the action-result builders it reads from, in their owning modules), `lib/api-spec/openapi.yaml`, generated clients via codegen, `artifacts/ai-dnd-experience/src/components/combat-panel.tsx`, `src/components/death-recovery-controls.tsx`
- Test: `ai-dnd/api/tests/test_roll_visibility.py` (new), `artifacts/ai-dnd-experience/tests/combat-panel.test.mjs` (extend), `tests/api-contract-freshness.test.mjs` must stay green

**Interfaces:**
- Produces (API, additive only):
  - `skill_check_result` is filled for every turn where the engine made a d20 ability check: besides today's kinds, the flee check (Acrobatics DC 12), stand-down (Persuasion DC 12), forage (Survival DC 15) and adventure/dungeon checks. Same `SkillCheckResult` shape, values copied from the roll the engine already made (no second roll).
  - `CombatAttackResult` gains `attack_roll_mode: 'normal' | 'advantage' | 'disadvantage'`, `damage_rolls: number[]`, `damage_modifier: number`, and for save-based unarmed actions `save_roll`, `save_total`, `save_dc` filled from `resolution`. `attack_rolls` (already projected) carries both d20s when two were rolled.
  - `combat.initiative_order` entries: add `initiative_total` only if the engine already stores the rolled total; otherwise leave and report (debt row in Task 6).
- UI: `AttackReadout` shows, when present: both d20s with the kept one marked and `Avantaj` / `Dezavantaj`; damage as dice and modifier (`4 + 5, +3 = 12`); critical marks that dice were doubled; grapple/shove and spell saves as `Kurtarma: d20 <roll>, toplam <total>, zorluk <dc>`. Death save readout shows `d20 <roll>` and, when a modifier applied, `<roll> − <n> (bitkinlik) = <total>`. Initiative values next to names in the strip if projected.

- [ ] **Step 1:** Failing Python tests (pin the town with `fixed_town`; force rolls by patching the engine's d20 source the way `test_weapon_attack.py` does): a flee turn, a stand-down turn and a forage turn each return `skill_check_result` with the patched `d20`, the right `dc` and `outcome`, and the state change happens only on success; an attack with advantage returns `attack_roll_mode == 'advantage'` and two `attack_rolls`; a critical hit returns doubled `damage_rolls` length and the unchanged `damage_modifier`; a grapple returns `save_roll`, `save_total`, `save_dc == 8 + mod + PB`.
- [ ] **Step 2:** Run `slot.sh 1 AI-DND-arayuz test rollvis 900 api.tests.test_roll_visibility` + neighbour set; expected new tests fail.
- [ ] **Step 3:** Implement the projection; update `openapi.yaml`; run codegen; commit generated files.
- [ ] **Step 4:** Failing UI tests in `combat-panel.test.mjs` for the readout texts above (fixtures with and without the new fields: absent fields render nothing extra, never `undefined`/`NaN`).
- [ ] **Step 5:** Implement the readout.
- [ ] **Step 6:** Run Python (new module, `api.tests.test_weapon_attack`, `api.tests.test_core_resolution`, serializer/contract tests that grep finds for the touched fields, neighbour set) and node slot; all green.
- [ ] **Step 7:** Commit `Rolls the engine makes are projected and shown: flee, stand-down, forage, adventure checks, attack dice, damage dice, saves`.

### Task 6: Dice guide conformance: death-save exhaustion, passive perception, catalogue tests, debt rows

**Files:**
- Modify: `ai-dnd/game_parts/combat_flow.py` (`resolve_death_save` / `_resolve_player_death_turn`), `ai-dnd/dnd_2024_rules.py` (`calculate_derived_stats`) if the red test confirms the gap, `docs/agents/debt-register.md`
- Test: `ai-dnd/api/tests/test_dice_guide_catalogue.py` (new)

**Interfaces:**
- Produces: death save result carries `modifier` (negative exhaustion penalty) and `total` so Task 5's readout can show them (if Task 5 already landed, wire the two fields through the serializer here).

Decisions:
- Guide §6.0 and §6.2: a death save is a D20 Test; exhaustion lowers it by 2 per level. Success when `d20 − 2 × exhaustion ≥ 10`. Natural 20 → 1 HP and natural 1 → two failures regardless of the penalty. No ability modifier.
- Passive Perception shown or used from derived stats = `10 + WIS mod + proficiency (if proficient; doubled with expertise)`, minus `2 × exhaustion` is NOT applied to the stored value (`notice_passively` already applies situational terms). Fix only if a red test shows the derived value lacks proficiency and something reads it.
- Catalogue tests (ids in the test names, e.g. `test_D06_many_advantages_one_disadvantage_roll_one_die`) only for rows the engine implements and no test covers: D06, C13 (ability check with exhaustion), X00 (with exhaustion), X05 (damage at 0 HP: one failure, two on a critical), plus any of A01, A06, P02, C05, C08, C10, C11, S03 that the engine implements (read the guide row, find the code, write the test; if the engine deviates and the fix is over ~10 lines, do not fix: debt row).
- Debt rows (next free ids after D-683; priority per CLAUDE.md "Hata önceliği"; one row each, with guide id): Heroic Inspiration missing (D10); grapple escape action missing, `grapple_escape_dc` unread (G02); Hide has no hidden state, stored DC or ender (H02-H04); `stone_wire`/`stone_rubble` deal fixed damage with no save or attack roll; Counterspell/Dispel Magic (S06-S08), wands (R01), Blink (R05), V01/V02 not in the engine; transcript entries carry no money/job/journal data for margin notes; initiative totals not projected (if Task 5 reported so); offer accept button absent (if Task 4 reported so).

- [ ] **Step 1:** Failing tests: X00 variants (exhaustion 1, d20 11 → failure; d20 12 → success; d20 20 → 1 HP; d20 1 → two failures), passive perception with proficiency, the catalogue tests listed.
- [ ] **Step 2:** Run `slot.sh 1 AI-DND-arayuz test zarkat 900 api.tests.test_dice_guide_catalogue` + neighbour set; record which fail.
- [ ] **Step 3:** Fix death save (and passive perception if red). Catalogue tests that fail for a deviation over the size limit become `expectedFailure`-free debt rows: remove the test, write the row (never leave a skipped test).
- [ ] **Step 4:** Run the new module, `api.tests.test_death_system`, `api.tests.test_death_bounded`, `api.tests.test_exploration_closeout`, neighbour set; all green.
- [ ] **Step 5:** Write the debt rows.
- [ ] **Step 6:** Commit `Dice guide: exhaustion applies to death saves, catalogue tests, debt rows for unimplemented rules`.

### Task 7 (controller): See it, compare with the target, document

- [ ] Run the game from this worktree on its own ports and database (API 8009, UI 22786; never Kadir's 8008/22785), or the play fixture, and capture 1440 and 390 px in Gündüz, Gece, Karanlık: Hikâye, Karakter, Çanta, Ayarlar open, a turn with a dice note, combat on the right page. Save under `docs/design/ekran-goruntuleri/defter-20261206/`.
- [ ] Compare with target images 01, 02, 03, 04, 07, 08, 11, 12; write the remaining differences list; dispatch fixes for anything that breaks a Global Constraint.
- [ ] Full Python suite once and node slot once (slice end).
- [ ] Update `docs/design/YOL_HARITASI.md` row 5 (status, real days/tokens), `docs/design/INDEX.md` (this plan), approval list of test rewrites, the play checklist for Kadir.
- [ ] Whole-branch review on Opus; one fix wave; push; PR; CI green.
