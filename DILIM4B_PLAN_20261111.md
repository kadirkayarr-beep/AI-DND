# Dilim 4B — XP her yoldan + seviye atlama anı Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking. Her implementer istemine `docs/agents/implementer-preamble.md` konur ve kullanılacak Superpowers becerileri (test-driven-development, systematic-debugging, verification-before-completion; inceleme adımlarında requesting-code-review) adıyla yazılır.

## KARARLAR (Kadir, 2026-11-10: taslak §9, 14 maddenin hepsine "evet")

- **Karar 1:** sıra 4A → **4B (ara kapı: sonunda tam paket)** → 4C → 4D. Bu plan yalnız 4B'dir.
- **Karar 4:** solo oyunda ödülün tamamı oyuncuya (masa kuralı); bayıltma, teslim alma ve kaçırma "etkisizleştirme" sayılır ve CR XP'sini verir; sıradan iş teslimi sabit XP verir (küçük 25 / orta 50 / tehlikeli 100, masa kuralı); kontrol başına XP ve milestone yok.
- **Karar 5:** `MAX_LEVEL = 5` kalır.
- **Karar 12:** gerçek zincir 3 koşu, kapı 2/3, koşu başına ≤100 çağrı, önce tahmin.
- Para/kayıt/Geri Al: sıfır tolerans, bağımsız inceleme, en güçlü model (fable). Motor bütün zarları atar, model yalnız anlatır; yerel model istemindeki zar kuralı değişmez; model hiçbir XP rakamı vermez.

---

**Goal:** Kazanılan savaş (öldürme, bayıltma, teslim alma, kaçırma), bitirilen sıradan iş ve macera görevi XP'yi tek ve atomik yoldan, her kaynak için bir kez öder; Geri Al ve tekrar oynama bir kez öder; seviye atlanınca oyuncu Python'un olgudan yazdığı satırı görür ve seviye ekranı açılır; yolculuk 20'nin bilinen kırık işareti kalkar.

**Architecture:** XP'nin tek sahibi `xp.py` kalır; yeni olan (a) ödülün sunucu tarafında, ödeme anında, tek yerde çözülmesi (`xp.reward_for`), (b) birden çok makbuzu tek seferde ya hep ya hiç yazan `xp.apply_xp_grants`, (c) her ödemenin `GameSession._receive_xp_award` sınırından geçmesi (anlık görüntü + seviye 5 kabulü + seviye duyurusu). Yeni kayıt alanı yalnız iş kaydında isteğe bağlı `xp_due`; göç gerekmez, eski kayıt aynen yüklenir. Hiçbir görev yeni model çağrısı eklemez.

**Tech Stack:** Python 3 `unittest` (`IsolatedAsyncioTestCase`; pytest değil), FastAPI + httpx `ASGITransport`, yolculuk düzeneği (`ai-dnd/api/tests/journeys`), `AI-DND-TOOLS/slot.sh`, gerçek zincir `AI-DND-TOOLS/journey_real.py`.

**Spec:** `C:\Users\Kadir\Desktop\AI-DND-b01-isolated\DILIM4_TASARIM_TASLAK_20261110.md` (§4B, §6, §7, §9) + yukarıdaki KARARLAR. Biçim örneği: `DILIM4A_PLAN_20261111.md`. Girdiler: `.superpowers/sdd/DILIM3_PLAN_20261109/task-20-audit.md` (satır 8: "sıradan iş teslimi haberci göndermez", ONAY Dilim 4), yolculuk `20_xp_after_win.json` (madde 111). `GLOSSARY.md` ve `docs/adr/` bu worktree'de ve b01'de **yok**; Jarvis SRD raporu yok (4A R4 gibi): XP tablosunun kaynağı SRD 5.2.1 "Experience Points by Challenge Rating" (taslak s.256) + kodda zaten duran Monster Manual 2024 Commoner (CR 0, 10 XP).

## Kodda doğrulanan varsayımlar ve taslak çelişkileri (2026-11-11, `AI-DND-dilim3` 8dc5c18b)

Önce `graphify query`, sonra yalnız bulunan yerler okundu; JSON içerikleri (`town_threads.json`, `catalog/thread_templates.json`, `mapping.json`, senaryolar) doğrudan okundu.

**Doğru çıkanlar:** `xp.apply_xp` makbuz kimliğiyle bir kez öder, eşikler 0/300/900/2700/6500, `MAX_LEVEL=5`; `award_defeated_combat` yalnız `npc["xp_reward"]`'dan öder ve ürün kodunda o alanı yazan yok (yalnız testler); `create_npc_from_ai` modelin `xp_reward`'ını atar (`test_the_model_cannot_attach_a_creature_reward`); seviye ekranı `level-up-controls.tsx` `level > progression_level` ile açılır; `_capture_runtime_snapshot` karakteri, dünyayı (`xp_awarded_event_ids` dahil) ve `_xp_level_up`'ı kapsar (taslak §8 "doğrulanmadı" maddesi: **doğrulandı**); Geri Al bu görüntüyü geri yükler.

### Taslak çelişkileri (her birinde Ruling)

| # | Taslağın iddiası | Kod | Ruling |
|---|---|---|---|
| Ç1 | "`xp._is_defeated` yalnız ölü / 0 HP'yi sayıyor; `knocked_out` eklenir" | `_DEFEATED = {unconscious, defeated, dead}` + HP≤0. Bayıltma (`fallen.py`: `combat_status="unconscious"`, HP 1) **zaten sayılıyor**. "surrendered"/"fled" diye bir durum **yok**: teslim `monster_combat.player_response` → `end_combat("parley_accepted")`, kaçış `RETREAT` rotası → kayıt `inactive` → `end_combat("opponents_relocated")`; ikisi de bugün **hiç ödemiyor** (`end_combat` yalnız `target_defeated`'te öder) | R1: `_DEFEATED`'e dokunulmaz; teslim ve kaçış canavar belleğindeki kayıtlı karardan okunur (Görev 2) |
| Ç2 | "kasaba kişileri için sabit SRD stat bloğu (Commoner CR 0 = 10, Guard CR 1/8 = 25)" | Kasaba kişisinin stat bloğu **yok**: `game._person_fight` rolün Türkçe adından `armed/strong/plain` seçer ve SRD olmayan AC/HP yazar (15/16, 11/12, 10/8). CR alanı yalnız `bounded_encounter.COMMONER`'da (`monster_stat_block.challenge_rating "0"`, `experience_points 10`); `monster_sense` yolcusunun `statblock`'unda CR yok | R2: tür → CR eşlemesi masa kuralıdır (armed ≈ Guard CR 1/8 = 25, strong/plain ≈ Commoner CR 0 = 10); CR → XP tablosu kaynaklı |
| Ç3 | "XP değeri düşman savaşa girerken atanır (`xp_reward` yazılır)" | Katılımcı `initiative.join` ile de girebilir; savaş ortasında kaydedilmiş eski kayıtta alan olmaz | R3: ödül **ödeme anında** `xp.reward_for(npc, person_kind)` ile çözülür; `xp_reward` yalnız sunucu/test önceliği olarak kalır; yeni kayıt alanı yok |
| Ç4 | Makbuz `combat:<tur>:<idler>` | Bayıltılan kişi `fallen.py` ile uyanır; yeni kavgada yeni tur = yeni makbuz → aynı muhafızdan sonsuz XP | R4: yaratık başına makbuz `combat:foe:<npc_id>`; bir yaratık kampanyada bir kez öder |
| Ç5 | "Görev XP'si yalnız `quest_catalog` görevlerinden geliyor" | `quest_catalog.CATALOG == ()`. Asıl kaynak dinamik macera şablonları (`adventure/templates.py`, başarı 40–100 XP) → `adventure/rewards.apply_plan` → `xp.apply_xp` **doğrudan**: `_receive_xp_award` atlanıyor, seviye duyurusu yok, seviye 5'e geçişte biçim-6 kabulü yok | R5: `apply_plan`'ın XP'si oturum sınırından geçer (Görev 4) |
| Ç6 | "İş katmanı: küçük 25 / orta 50 / tehlikeli 100" | Hiçbir şablonda (9 başlangıç + 60 katalog) katman/risk alanı yok; tür var: `hiring` (günlük ücret, `_pay_wage`), `errand` (DELIVERY dinamik görevi, `reward_plan` xp **0**), `trouble` (ücret yok) | R6: XP türe göre: errand 25 (küçük), hiring 50, trouble 50 (orta); "tehlikeli 100" bugün karşılığı olan iş türü olmadığından kullanılmaz (park) |
| Ç7 | "İş sahibi orada değilse ödülü haberci getirir" | Para teslimde, iş sahibinden bağımsız, günlük satırından (`adventure-pool`) zaten ödeniyor. Haberci (`world_happenings._letter_closed`, ton `delivered`) yalnız **mühürlü mektupta** geliyor, para taşımıyor | R7: habercinin taşıdığı para yolu açılmaz (yeni para yolu = yeni risk); teşekkür habercisi her bitmiş `errand`'a genişler (audit #8), para yok |
| Ç8 | "Seviye atlama anını anlatıcı sinematik söyler" | Anlatıcıya seviye olgusu gitmiyor; `level_up` yalnız API yanıtında (`LevelUpResult`); anlatı denetimi ödül iddiasını dayanaksız sayar (`test_valid_attack_narration_is_accepted_and_reward_claim_is_rejected`) | R8: XP/seviye cümlesini Python olgudan yazar ve anlatının sonuna ekler (`paid_line` deseni); sinematik model cümlesi park (Dilim 4 sonu listesi) |
| Ç9 | 4B.5 "İngilizce kabul `_CLAIM_ACCEPTANCE_RE`'ye bağlandıysa" | İş teklifinin cevabının sahibi `world_threads.read_answer` + `town_threads.json → offer_answers`; `_CLAIM_ACCEPTANCE_RE` yalnız savaş onayında (4A'da İngilizce evet `combat_lifecycle`'a girdi) | R9: Görev 6 yalnız test; kırmızıysa var olan cevap tablosunun İngilizce eşi (veri), yeni okuyucu yok |
| Ç10 | Yolculuk numaraları / rc adları (taslak rc13–15) | 41–43 ve rc14/rc15 4A'da dolu; `campaign_seed` 1–46, 74, 111, 390, 2400 kullanılmış | Yeni: senaryo 44, 45, 46; `campaign_seed` 47, 48, 49; gerçek zincir rc16 (50), rc17 (51) |

## Global Constraints

- **Çalışma kopyası ve dal:** `C:\Users\Kadir\Desktop\AI-DND-dilim3`; Görev 1 Step 0'da `git switch -c task/dilim4b-xp-20261111 8dc5c18b` (yerel dal, push yok). Başka worktree'ye yazılmaz. Push/merge yalnız Kadir'in onayıyla. Commit mesajında atıf satırı yok. Tek yazıcı.
- **Defter:** `C:\Users\Kadir\Desktop\AI-DND-dilim3\.superpowers\sdd\DILIM4B_PLAN_20261111\progress.md` (commit edilmez): görev başına süre, düzeltme turu, `Ruling: <karar> — <neden> — <yanlışsa maliyeti>`, sahipli park'lar, yeniden yazılan testler.
- **Test komutu:** `RUN <ETİKET> <SN> <modüller>` = `cd /c/Users/Kadir/Desktop/AI-DND-dilim3 && bash /c/Users/Kadir/Desktop/AI-DND-TOOLS/slot.sh 2 AI-DND-dilim3 test <ETİKET> <SN> <noktalı modüller>`. Çakışan inceleme slot 3'te `git archive <sha>` kopyasıyla; `NOSTAGE` kullanılmaz. Bekleme döngüsü üst süresi `<SN>` + 120 sn; test bitince kapatılır.
- **Komşu set (atlanamaz, her koşuda):** `NEIGHBOURS` = `api.tests.test_journey_runner api.tests.test_journey_report api.tests.test_journey_schema api.tests.test_journeys`. Yeni numaralı senaryo → `report._KINDS`'a türü.
- **Takımlar** (`api.tests.` önekli olanlar yazıldığı gibi): `XP` = `test_xp_v1 api.tests.test_xp_v1 api.tests.test_xp_receipt_regression api.tests.test_roadmap_c06 api.tests.test_roadmap_c06_level3 api.tests.test_roadmap_c06_level5 api.tests.test_roadmap_c06_early_http api.tests.test_roadmap_c06_zero_hp_progression`; `COMBAT` = `api.tests.test_combat_lifecycle api.tests.test_combat_move_accuracy api.tests.test_monster_combat api.tests.test_flee_movement_contract api.tests.test_front_voice`; `JOBS` = `api.tests.test_world_threads api.tests.test_trails api.tests.test_messenger_chain_front api.tests.test_story_links api.tests.test_play_consequences api.tests.test_world_reactions`; `ADVENTURE` = `api.tests.test_adventure_session api.tests.test_adventure_state api.tests.test_adventure_phase8 api.tests.test_adventure_release`; `SAVE` = `api.tests.test_persistence_idempotency api.tests.test_lr00_p7_undo api.tests.test_dilim0_undo_text api.tests.test_campaign_persistence test_save_migration test_migration`; `MONEY` = `api.tests.test_money_owner api.tests.test_money_cards api.tests.test_money_routes api.tests.test_counter_tip api.tests.test_spoken_decline api.tests.test_economic_decline api.tests.test_coin_never_works api.tests.test_front_money api.tests.test_truth_card api.tests.test_economic_room api.tests.test_economic_undo`. Bir modül yoksa defterde düşülür, sessizce atlanmaz.
- `slot.sh` `ai-dnd content lib artifacts` altını stage eder: commit'ten önce `git status --short`, görev dışı her şey `git restore --staged <yol>`; yalnız Files listesindekiler `git add`.
- **Kod okuma:** önce `cd C:/Users/Kadir/Desktop/AI-DND-dilim3 && graphify query "<soru>"` (ya da `graphify explain`/`graphify path`); ham dosya yalnız grafiğin ya da önceki okumanın gösterdiği yerler için. Bu kural her alt ajan isteminde yazılı olur. Grafik JSON'u görmez (`town_threads.json`, `catalog/*.json`, senaryolar doğrudan okunur). Görev sonunda bir kez `graphify update .` (commit edilmez).
- **Sabit kasaba:** kampanya başlatan her yeni test `api/tests/town_seed.py` → `fixed_town(self, <tohum>)` (her yaratımda +1); yolculukta `setup.campaign_seed`. Tohumlar (48xx aralığı boş, 2026-11-11 grep): Görev 1 **4801**–4809, Görev 2 **4811**–4819, Görev 3 **4821**–4829, Görev 4 **4831**–4839, Görev 5 **4841**–4849, Görev 6 **4851**–4859, Görev 7 **4861**–4869; yolculuk 44 `47`, 45 `48`, 46 `49`, rc16 `50`, rc17 `51`. 9'dan çok yaratım sonraki boş onluğu alır, deftere yazılır.
- **XP sahipliği:** ürün kodunda her XP ödemesi `GameSession._receive_xp_award(owner, *args)` içinden geçer; `xp.apply_xp`/`apply_xp_grants`'ı oturumlu yoldan doğrudan çağıran yeni kod yazılmaz. Model hiçbir XP/CR rakamı vermez; oyuncuya görünen XP/seviye cümlesini Python yazar.
- **Kayıt:** `SAVE_FORMAT_VERSION` değişmez; eski kayıt göçsüz yüklenir. Yeni kalıcı şeyler yalnız: makbuz ön eki `job:` (doğrulayıcı `_AWARD_ID` genişler) ve iş kaydında isteğe bağlı `xp_due` (int). Eski kayıttaki bitmiş işler geriye dönük XP **almaz**.
- **Model çağrısı:** hiçbir görev yeni çağrı eklemez (tur başına ≤2). Gerçek model yalnız Görev 7'de. Anahtar dosyaları okunmaz, yazdırılmaz.
- **Kelime listeleri:** yeni liste yok; tek istisna R9 (var olan cevap tablosunun İngilizce eşi, yalnız Görev 6 kırmızı çıkarsa).
- **Eski testlerin yeniden yazımı:** yalnız eşit sıkılıkta; her biri deftere ve onay listesine. Sınırı yeniden tanımlayan **[GEVŞETME OLABİLİR]**; işaretsiz gevşetme/atlama/silme işi durdurur. Olasılıklar **[YENİDEN YAZIM OLASI]**.
- **Yolculuk satırı:** her görevde "0 yeni kırık"; taban Görev 1 Step 1.
- **Bilinen kırıklar:** köken commit'e kadar izlenir; flake ise tohum sabitlenir; köken yoksa "kökeni bilinmiyor".
- **Tam paket:** görev başına yok; 4B **ara kapı** olduğu için Görev 7'de bir kez.
- **Çakışan inceleme:** yalnız Görev 6 implementer'ı, Görev 4 ya da 5 incelemesiyle çakışabilir (Görev 6 yalnız test + `town_threads.json`). 1→2→3→4→5 sıralı (`xp.py`/`game.py` paylaşılır, 2–5 Görev 1'in arayüzünü tüketir).

## Review Focus

1. **Aynı yaratık ya da iş iki kez öder** (Geri Al → yeniden oyna; aynı `action_id` ile tekrar; kaydet/yükle; bayıltılan muhafız uyanıp yeniden yenilir; aynı turda hem `target_defeated` hem kaçış). Beklenen: her kaynak tek makbuz, toplam bir kez. Testleri: Görev 1 `test_a_woken_foe_pays_once_per_campaign`, `test_undo_then_replay_pays_once`, `test_same_action_id_replay_pays_once`; Görev 3 `test_job_chain_deliver_save_load_undo_replay`.
2. **Ödemenin yarısı yazılır** (birden çok yaratıktan biri makbuz sınırında, seviye 5 geçişi kabulden dönmüyor, iş teslimi parayı ödeyip XP'de patlıyor). Beklenen: ya hepsi ya hiç; para ve XP birlikte geri döner. Testleri: Görev 1 `test_grants_are_all_or_nothing`; Görev 4 `test_reward_plan_failure_restores_gold_and_xp`.
3. **Ödenmemesi gereken şey öder** (oyuncu kaçar `location_changed`; oyuncu bayılır; ateşkes (`PARLEY_PROPOSED`) kabul; oyuncunun dövdüğü ama kaçmayıp yer değiştiren; modelin uydurduğu `monster_stat_block`/`xp_reward`; eski kayıttaki bitmiş iş; başkasının bitirdiği iş `filled_by_other`). Beklenen: 0 XP. Testleri: Görev 1 `test_the_model_cannot_attach_a_stat_block_reward`; Görev 2 `test_parley_is_not_a_surrender`, `test_player_leaving_pays_nothing`; Görev 3 `test_old_save_done_job_pays_nothing`, `test_job_filled_by_another_pays_nothing`.
4. **XP cümlesi anlatı denetimine takılır, yanlış rakam söyler ya da kaydedilmiş geçmişte farklı görünür.** Beklenen: HTTP yanıtı ve yeniden yüklenen geçmiş aynı Python cümlesini taşır, rakamlar `level_up` ile aynı. Testleri: Görev 5 `test_the_xp_line_reaches_the_player_unchanged`, `test_line_survives_reload`.
5. **Seviye 5 geçişi ya da yüksek seviyeli yaratım bozulur** (seviye 4 Fighter +XP ile 5'e; seviye 5'te XP birikir ama seviye 6 açılmaz; `progression_level` geride kalınca ekran açılır). Beklenen: kayıt kabulünden geçer, `level_up.new_level ≤ 5`. Testleri: Görev 4 `test_adventure_xp_crossing_five_is_admitted_and_announced`; Görev 5 `test_carius_three_to_four_real_path`.

---

### Task 1: Savaş XP'si — ödülün kaynağı, yaratık başına makbuz, atomik toplu ödeme (4B.1) — **BAĞIMSIZ İNCELEME (kayıt + Geri Al): fable**
**Model:** sonnet (inceleme: fable)

**Files:**
- Modify: `ai-dnd/xp.py` (`XP_BY_CR`, `PERSON_KIND_CR`, `reward_for`, `apply_xp_grants`, `award_defeated_combat`)
- Modify: `ai-dnd/game.py` (`_person_fight` içinden `person_fight_kind` ayrılır; `end_combat` ödemeyi `person_kind` ile çağırır)
- Modify: `ai-dnd/api/tests/journeys/scenarios/20_xp_after_win.json` (`known_broken`/`broken_because` kalkar)
- Modify: `ai-dnd/test_xp_v1.py` (`test_a_creature_without_a_server_reward_pays_nothing` **[YENİDEN YAZIM] [GEVŞETME OLABİLİR]**), `ai-dnd/api/tests/test_xp_receipt_regression.py` (`test_many_defeated_participants_grant_once_with_bounded_receipt` **[YENİDEN YAZIM]**)
- Create: `ai-dnd/api/tests/test_dilim4b_combat_xp.py` (`CombatXp`, `fixed_town` 4801)
- Create: `ai-dnd/api/tests/journeys/scenarios/44_savas_xp_bir_kez.json` (`campaign_seed: 47`); Modify: `report.py` (`_KINDS` "Savaş eylemleri" += `"44"`)

**Interfaces:**
- Consumes: `xp.apply_xp`, `_award_ids`, `_apply_numeric_level`, `level_for_xp`, `MAX_GRANT`, `MAX_STORED_XP`, `MAX_AWARD_IDS`, `_AWARD_ID`; `game.end_combat`, `_combat_end_if_decided`, `GameSession._receive_xp_award`; `bounded_encounter.COMMONER` (`monster_stat_block`).
- Produces:
  - `xp.XP_BY_CR: dict[str, int]` = `{"0": 10, "1/8": 25, "1/4": 50, "1/2": 100, "1": 200, "2": 450, "3": 700, "4": 1100, "5": 1800}` (SRD 5.2.1; CR 0 = 10 çünkü her kişinin etkili saldırısı var). `xp.PERSON_KIND_CR = {"armed": "1/8", "strong": "0", "plain": "0"}` — yorum: `# masa kuralı: stat bloğu olmayan kişi en yakın SRD bloğu (Guard / Commoner), Kadir kararı 4`.
  - `xp.reward_for(npc: Mapping, person_kind: str | None) -> int` — öncelik: (1) `npc["xp_reward"]` 1..`MAX_GRANT` int ise o (yalnız sunucu/test yazar); (2) `npc["monster_stat_block"]["challenge_rating"]` tabloda ise `XP_BY_CR`; (3) `PERSON_KIND_CR[person_kind]`; yoksa 0.
  - `xp.apply_xp_grants(character: dict, world: dict, grants: Sequence[tuple[str, int]]) -> dict | None` — **ya hep ya hiç**: her kimlik `_AWARD_ID`'e uyar, listede ve dünyada tekrar yok, her miktar 1..`MAX_GRANT`, toplam `MAX_STORED_XP` ve kimlik sayısı `MAX_AWARD_IDS` içinde; biri tutmazsa None ve hiçbir şey değişmez. Daha önce ödenmiş kimlikler **sessizce düşülür** (kalanlar ödenir); kalan yoksa None. Dönen özet `apply_xp` ile aynı anahtarlar (`previous_level`, `new_level`, `hit_points_gained`, `xp_gained`). `apply_xp` değişmez.
  - `xp.award_defeated_combat(combat, world, character, *, person_kind: Callable[[Mapping], str] | None = None)` — yenilen her katılımcı için `("combat:foe:<npc_id>", reward_for(npc, person_kind(npc) if person_kind else None))`, `apply_xp_grants` ile tek ödeme. Eski `combat:<tur>:<idler>` kimliği artık üretilmez; eski kayıttaki böyle kimlikler geçerli kalır (R4).
  - `game.person_fight_kind(npc) -> str` (`"armed" | "strong" | "plain"`) — `_person_fight`'ın bugünkü rol okuması aynen; `_person_fight` bunu çağırır (davranış değişmez).

- [ ] **Step 0: Dal.** `git switch -c task/dilim4b-xp-20261111 8dc5c18b`; `git log --oneline -1` deftere.
- [ ] **Step 1: Temel çizgi.** `RUN D4B0 2400 <XP> <COMBAT> <SAVE> <NEIGHBOURS>`; yolculuk satırı (4A sonundaki sayı, defterden; beklenen bilinen kırıklar 04 x2, 20, 21) ve kırılanlar deftere. Farklıysa DUR değil: yazılır, taban olur.
- [ ] **Step 2: Write the failing tests**

```python
class CombatXp(FrontTable):                     # fixed_town 4801; gerçek kavga yolu (start_combat → hasar → _combat_end_if_decided)
    def test_xp_table_is_the_sourced_one(self):
        self.assertEqual(xp.XP_BY_CR["0"], 10); self.assertEqual(xp.XP_BY_CR["1/8"], 25); self.assertEqual(xp.XP_BY_CR["5"], 1800)
    async def test_a_beaten_guard_pays_25_and_a_drunk_10(self):          # rol "muhafız" → armed, "ayyaş" → plain
        ...; self.assertEqual(self.session.character["xp"], 25)
        self.assertIn("combat:foe:" + guard["id"], self.session.world_state["xp_awarded_event_ids"])
    async def test_a_knocked_out_foe_counts_as_beaten(self): ...          # fallen.knock_out → savaş biter → 10
    async def test_the_courtyard_commoner_pays_its_stat_block(self): ...  # bounded_encounter → 10 (CR "0")
    async def test_a_woken_foe_pays_once_per_campaign(self): ...          # bayılt → 10; uyandır (fallen süresi); yeniden yen → xp 10
    async def test_two_foes_one_ending_pay_together(self): ...            # 25 + 10 = 35, iki makbuz, level_up bir özet
    def test_grants_are_all_or_nothing(self):                            # ikinci miktar MAX_GRANT+1 → None, xp ve ids aynı
        ...
    def test_paid_ids_are_dropped_and_the_rest_paid(self): ...
    async def test_undo_then_replay_pays_once(self): ...                  # HTTP: yen → Geri Al (xp 0, ids yok) → yen → xp 25, tek makbuz
    async def test_same_action_id_replay_pays_once(self): ...             # aynı action_id iki kez → xp 25
    async def test_save_load_keeps_xp_and_receipts(self): ...             # kaydet/yükle → xp, level, ids aynı; validate_saved_advancement geçer
    def test_the_model_cannot_attach_a_stat_block_reward(self):          # create_npc_from_ai({... "monster_stat_block": {"challenge_rating": "5"}, "xp_reward": 2700})
        npc = ...; self.assertNotIn("monster_stat_block", npc); self.assertNotIn("xp_reward", npc)
    async def test_player_falling_or_leaving_pays_nothing(self): ...      # location_changed / oyuncu bayılır → 0
```

- [ ] **Step 3: Run to verify they fail.** `RUN D4B1 900 api.tests.test_dilim4b_combat_xp`. Beklenen: FAIL (`XP_BY_CR` yok; savaş sonu 0 XP). Model-sınır ve ayrılma testleri bugün geçebilir (korumadır).
- [ ] **Step 4: Implement** Produces. `end_combat`'taki çağrı: `_session()._receive_xp_award(xp.award_defeated_combat, combat, world, character, person_kind=person_fight_kind)` (`_receive_xp_award(award_owner, *args, **kwargs)`'a anahtar kelime geçişi eklenir; davranışı aynı). Kontrol listesi (a): `award_defeated_combat`'ın bütün çağıranları (`game.end_combat`, testler).
- [ ] **Step 5: Yeniden yazımlar.** `test_a_creature_without_a_server_reward_pays_nothing` → `test_a_creature_without_a_server_reward_pays_its_table_value`: aynı kurulum (rol "guard" → plain) → `xp == 10`, makbuz `combat:foe:npc_test`, `level_up.xp_gained == 10`; ayrıca `xp_reward` yokken modelin öneremediğini sabitleyen iddia korunur. **[GEVŞETME OLABİLİR]** (sınır yeniden tanımlanıyor: "sunucu ödülü yok = 0" → "tablo değeri"). `test_many_defeated…`: `len(ids) == 20`, her biri `combat:foe:` ve ≤187, ikinci çağrı None, xp 100 — eşit sıkılık. `combat:3:npc_test` bekleyen `test_xp_v1` iddiaları **[YENİDEN YAZIM OLASI]** → `combat:foe:npc_test`. Hepsi deftere + onay listesine.
- [ ] **Step 6: Senaryo 20 ve 44.** 20: `known_broken`/`broken_because` silinir (beklenti `xp: 10` aynen). 44 (`campaign_seed: 47`, Fighter 1, bir muhafız `hostile`): (1) saldır (script intent attack) → kavga; (2) yenene kadar "vuruyorum" → `xp: 25`, `savas: false`; (3) `undo` → `xp: 0`; (4) yeniden vur/yen → `xp: 25`; (5) `reload` → `xp: 25`. Sıfır tolerans satırı: `xp`, `kese`, `hp` her adımda.
- [ ] **Step 7: Run to verify they pass.** `RUN D4B1 2400 api.tests.test_dilim4b_combat_xp <XP> <COMBAT> <SAVE> <NEIGHBOURS>`. Beklenen: `OK`; yolculuk 20 artık geçti (bilinen kırık −1), 44 geçti, 0 yeni kırık. Savaş sonrası `xp == 0` bekleyen başka bir test/senaryo çıkarsa **[YENİDEN YAZIM OLASI] [GEVŞETME OLABİLİR]**, deftere.
- [ ] **Step 8: Bağımsız inceleme (fable).** `git archive <sha>` slot 3. Odak: `apply_xp_grants` atomikliği (karakter en son yazılır), makbuz kimliğinin uzunluk/regex sınırı (uzun `npc_id`), Geri Al + aynı `action_id` + yükleme zinciri, `reward_for` önceliğinde modelin yazabileceği alan var mı, `_receive_xp_award` kwargs geçişi.
- [ ] **Step 9: Commit.** `git commit -m "Combat XP: a beaten foe pays its sourced Challenge Rating value (people without a stat block by the table rule: armed 25, others 10), once per creature for the whole campaign, all-or-nothing; journey 20 no longer broken; journey 44"`

### Task 2: Teslim alma ve kaçırma da "yendin" sayılır (4B.2) — **BAĞIMSIZ İNCELEME (XP kaydı): fable**
**Model:** sonnet (inceleme: fable)

**Files:**
- Modify: `ai-dnd/monster_combat.py` (`surrendered_in`, `fled_from`)
- Modify: `ai-dnd/xp.py` (`award_defeated_combat`: yenilen = `_is_defeated` **ya da** teslim **ya da** kaçtı)
- Modify: `ai-dnd/game.py` (`end_combat`: ödeme `target_defeated`, `parley_accepted`, `opponents_relocated` nedenlerinde)
- Create: `ai-dnd/api/tests/test_dilim4b_yield_flee_xp.py` (`YieldAndFleeXp`, `fixed_town` 4811)

**Interfaces:**
- Consumes: Görev 1 `award_defeated_combat(..., person_kind=...)`, `apply_xp_grants`; `world["monster_combat"]["actors"][id]` (`proposals` = `{"proposal_id": "<combat_id>:…", "type", "status"}`, `last_turn_result` = `{"combat_id", "decisions": [{"decision_type"}]}`); `monster_combat.player_response`/`proposal_response` (teklif kabulü), `end_combat`.
- Produces:
  - `monster_combat.surrendered_in(world: Mapping, combat_id: str, actor_id: str) -> bool` — o savaşın kimliğiyle başlayan, `type == "SURRENDER_PROPOSED"`, `status == "accepted"` teklif var mı. `PARLEY_PROPOSED` **sayılmaz**.
  - `monster_combat.fled_from(world: Mapping, combat_id: str, actor_id: str) -> bool` — kişinin `last_turn_result.combat_id == combat_id` ve kararlarından biri `FLEE_DECLARED`, **ve** `npc["location"] != world["location"]`.
  - `award_defeated_combat` bu iki okumayı `combat["combat_id"]` ile kullanır; `end_combat` `combat.clear()`'dan **önce** öder (bugünkü sıra).

- [ ] **Step 1: Write the failing tests**

```python
class YieldAndFleeXp(unittest.IsolatedAsyncioTestCase):     # fixed_town 4811; teklif/kaçış canavar belleği gerçek yoldan (test_monster_combat kalıbı)
    async def test_an_accepted_surrender_pays_the_foe(self): ...          # SURRENDER_PROPOSED kabul → parley_accepted → xp 25, combat:foe:<id>
    async def test_parley_is_not_a_surrender(self): ...                   # PARLEY_PROPOSED kabul → xp 0
    async def test_a_foe_that_fled_pays(self): ...                        # RETREAT rotası → opponents_relocated → xp 10
    async def test_one_beaten_one_fled_pay_both_once(self): ...           # 25 + 10, iki makbuz
    async def test_player_leaving_pays_nothing(self): ...                 # location_changed → 0 (kaçan oyuncu, düşman değil)
    async def test_a_moved_foe_without_a_flee_decision_pays_nothing(self): ...  # konumu değişti ama FLEE_DECLARED yok → 0
    async def test_rejected_surrender_pays_nothing(self): ...
```

- [ ] **Step 2: Run to verify they fail.** `RUN D4B2 900 api.tests.test_dilim4b_yield_flee_xp`. Beklenen: teslim ve kaçış testleri FAIL (0 XP); ret/ateşkes/ayrılma testleri geçer (korumadır).
- [ ] **Step 3: Implement** Produces. Kontrol listesi (a): `end_combat("parley_accepted")` ve `"opponents_relocated"`'in her çağıranı; `player_response`'ın bütün düşmanlar kabul edince savaşı bitirmesi değişmez.
- [ ] **Step 4: Run to verify they pass.** `RUN D4B2 2400 api.tests.test_dilim4b_yield_flee_xp api.tests.test_dilim4b_combat_xp <XP> <COMBAT> <SAVE> <NEIGHBOURS>`. Beklenen: `OK`, 0 yeni kırık.
- [ ] **Step 5: Bağımsız inceleme (fable).** Odak: eski savaşın teklifi yeni savaşta sayılmıyor (kimlik öneki), ateşkes ile teslimin ayrımı, kaçan düşmanın sonra yenilmesinde çift ödeme yok (makbuz Görev 1).
- [ ] **Step 6: Commit.** `git commit -m "Combat XP: a foe that surrendered (accepted surrender, not a parley) or fled the fight counts as beaten and pays once; the player leaving still pays nothing"`

### Task 3: Sıradan iş bitince XP + teşekkür habercisi (4B.3, audit #8) — **BAĞIMSIZ İNCELEME (para + kayıt + Geri Al): fable; MONEY takımı**
**Model:** sonnet (inceleme: fable)

**Files:**
- Modify: `ai-dnd/xp.py` (`JOB_XP_BY_TYPE`, `_AWARD_ID` += `job`, `award_finished_jobs`)
- Modify: `ai-dnd/world_threads.py` (`_close_effects`: `done` + `accepted_at` varsa `thread["xp_due"]`; `_OPTIONAL_INTS` += `"xp_due"`)
- Modify: `ai-dnd/world_happenings.py` (`_letter_closed`: `done` olan her `errand` için `delivered` haberci; mühür kuralları aynen)
- Modify: `ai-dnd/game.py` (tur sonunda, `_publish_level_up`'tan hemen önce `_receive_xp_award(xp.award_finished_jobs, world, character)`)
- Create: `ai-dnd/api/tests/test_dilim4b_job_xp.py` (`JobXp`, `fixed_town` 4821)
- Create: `ai-dnd/api/tests/journeys/scenarios/45_is_teslimi_xp.json` (`campaign_seed: 48`); Modify: `report.py` ("Para ve kayıt" += `"45"`)

**Interfaces:**
- Consumes: Görev 1 `apply_xp_grants`; `world_threads._close_as_done`, `sync_from_quests`, `settle_matter`, `_apply_effects` → `_close_effects` (bütün `done` yolları buradan geçer: hiring `_credit_day`, errand `dialogue_jobs.deliver` → `sync_from_quests`, trouble `settle_matter`); `world_threads.view(world)["threads"|"history"]`; `world_happenings.tie(world, CALLER, "delivered", owner, place_id, about=thread_id)`.
- Produces:
  - `xp.JOB_XP_BY_TYPE = {"errand": 25, "hiring": 50, "trouble": 50}` — yorum `# masa kuralı (SRD'de yok), Kadir kararı 4: küçük 25, orta 50; "tehlikeli 100" karşılığı olan tür yok`.
  - `_AWARD_ID = re.compile(r"^(quest|combat|job):\S{1,180}$")` (eski kayıtlar etkilenmez).
  - `world_threads._close_effects`: `status == "done"` ve `thread.get("accepted_at") is not None` ve `JOB_XP_BY_TYPE.get(thread["type"])` → `thread["xp_due"] = <miktar>` (yalnız yoksa). Başka durumda alan yazılmaz. `validate` `xp_due`'yu isteğe bağlı pozitif int kabul eder.
  - `xp.award_finished_jobs(world: dict, character: dict) -> dict | None` — `threads` + `history` içinde `xp_due` taşıyan ve `job:<thread_id>` makbuzu olmayan her iş için `(f"job:{thread_id}", xp_due)`; `apply_xp_grants` ile tek ödeme. `xp_due` silinmez (makbuz tek kaynak).
  - Para yolu **değişmez** (R7): errand ücreti teslimde `adventure/rewards.apply_plan` (`reward_plan.success.xp` **0 kalır**, XP'nin tek kaynağı `job:` makbuzu); hiring `_pay_wage`; trouble ücretsiz.

- [ ] **Step 1: Write the failing tests**

```python
class JobXp(FrontTable):                                  # fixed_town 4821; test_trails/test_messenger_chain_front kalıbı
    async def test_a_delivered_parcel_pays_25_xp_and_its_wage_once(self):
        ...; self.assertEqual(self.session.character["xp"], 25); self.assertEqual(purse_after - purse_before, pay)
        self.assertIn(f"job:{thread_id}", self.session.world_state["xp_awarded_event_ids"])
    async def test_a_finished_hiring_job_pays_50_on_its_last_day_only(self): ...   # ilk gün 0 XP, son gün 50
    async def test_a_settled_trouble_pays_50(self): ...
    async def test_a_delivered_courier_parcel_sends_a_thank_you_messenger_without_money(self): ...  # caller link tone delivered; kese değişmez
    async def test_job_chain_deliver_save_load_undo_replay(self): ...  # teslim → xp 25 + kese → kaydet/yükle → aynı → (yeni oturum) teslim → Geri Al → xp ve kese eski → yeniden teslim → bir kez
    async def test_old_save_done_job_pays_nothing(self): ...           # xp_due'suz done iş taşıyan kayıt yüklenir → tur → xp aynı
    async def test_job_filled_by_another_pays_nothing(self): ...       # filled_by_other / expired / abandoned → xp_due yok
    def test_job_xp_is_the_table_rule(self):
        self.assertEqual(xp.JOB_XP_BY_TYPE, {"errand": 25, "hiring": 50, "trouble": 50})
```

- [ ] **Step 2: Run to verify they fail.** `RUN D4B3 900 api.tests.test_dilim4b_job_xp`. Beklenen: XP testleri FAIL; eski kayıt/başkası testleri geçer (korumadır); kurye habercisi FAIL.
- [ ] **Step 3: Implement** Produces. Kontrol listesi (a): `_close_effects`'e varan her `done` yolu (üç tür) testte; tur sonu kancası her turda bir kez (doğrudan sahip rotaları `finish_turn`'ü atlıyorsa ödeme bir sonraki turda olur: makbuz bunu güvenli kılar, deftere Ruling).
- [ ] **Step 4: Senaryo 45** (`campaign_seed: 48`; 36'nın kurye kurulumu, mühürsüz paket): (1) iş sahibiyle anlaş → `gorev.aktif 1`, `xp 0`; (2) paketi al, alıcıya git, teslim et → `kese` +ücret, `xp 25`; (3) sonraki tur → haberci gelir (`anlatilan` haberci satırı), `kese` değişmez; (4) `undo` (3'ün öncesi değil, 2'nin) → `xp 0`, `kese` eski; (5) yeniden teslim → `xp 25`, `kese` +ücret bir kez; (6) `reload` → aynı. Sıfır tolerans: `kese`, `xp`, `envanter`, `gorev`.
- [ ] **Step 5: Run to verify they pass.** `RUN D4B3 2400 api.tests.test_dilim4b_job_xp <JOBS> <MONEY> <XP> <SAVE> <NEIGHBOURS>`. Beklenen: `OK`; 36 ve 19d aynen yeşil; 0 yeni kırık. Mühürlü mektup habercisini sabitleyen bir test "kuryede haberci yok" iddia ediyorsa **[YENİDEN YAZIM] [GEVŞETME OLABİLİR]**.
- [ ] **Step 6: Bağımsız inceleme (fable).** Odak: para yolunun hiç değişmediği (diff'te `apply_plan`/`_pay_wage`/`settle_entitlement` yok), `xp_due`'nun yalnız oyuncunun aldığı işte yazıldığı, history kırpılmasında ödenmemiş iş kalıyor mu (`_trim_history`), Geri Al'da para ve XP'nin birlikte döndüğü, `job:` kimliğinin uzunluk sınırı.
- [ ] **Step 7: Commit.** `git commit -m "Job XP: a town job the player finished pays a fixed table-rule XP once (errand 25, hiring 50, trouble 50) through the session boundary; any delivered errand sends the thank-you messenger, money unchanged; journey 45"`

### Task 4: Macera görevi XP'si oturum sınırından geçer (Ç5) — **BAĞIMSIZ İNCELEME (para + XP + kayıt): fable**
**Model:** sonnet (inceleme: fable)

**Files:**
- Modify: `ai-dnd/adventure/rewards.py` (`apply_plan` dönüşüne `"xp_summary"`)
- Modify: `ai-dnd/adventure/play.py` (`settle_session`: `apply_plan` `session._receive_xp_award` içinden)
- Create: `ai-dnd/api/tests/test_dilim4b_adventure_xp.py` (`AdventureXp`, `fixed_town` 4831)

**Interfaces:**
- Consumes: `rewards.apply_plan(character, world, quest, lore_state=None) -> dict | None` (bugün `{"replayed", "marker", "lore_state"}`), `GameSession._receive_xp_award`, `_publish_level_up`.
- Produces: `apply_plan` dönüşü += `"xp_summary": dict | None` (`apply_xp`'nin özeti; XP yoksa None); `settle_session` yerel bir sarmalayıcıyla `_receive_xp_award`'a **yalnız `xp_summary`'yi** döndürür (`LevelUpResult` `extra="forbid"`: fazladan anahtar girmez), `lore_state` bugünkü gibi oturuma yazılır. Hata olursa `_receive_xp_award` anlık görüntüsü para, eşya ve XP'yi birlikte geri alır.

- [ ] **Step 1: Write the failing tests**

```python
class AdventureXp(unittest.IsolatedAsyncioTestCase):     # fixed_town 4831; test_adventure_session kalıbı (DELIVERY şablonu, xp 40)
    async def test_adventure_success_announces_its_xp(self):
        ...; self.assertEqual(reply["level_up"]["xp_gained"], 40)
    async def test_adventure_xp_crossing_five_is_admitted_and_announced(self): ...  # seviye 4, xp 6490 → +40 → seviye 5, kayıt kabulü geçer, level_up.new_level 5
    async def test_reward_plan_failure_restores_gold_and_xp(self): ...              # equipment_economy.pay patlar → xp, kese, quest aynı
    async def test_replayed_plan_pays_nothing_again(self): ...                       # reward_application_id → replayed, xp aynı
```

- [ ] **Step 2: Run to verify they fail.** `RUN D4B4 900 api.tests.test_dilim4b_adventure_xp`. Beklenen: duyuru ve seviye-5 testleri FAIL; geri alma/tekrar testleri geçebilir (korumadır).
- [ ] **Step 3: Implement** Produces. Kontrol listesi (a): `apply_plan`'ın bütün çağıranları (`play.settle_session`, testler).
- [ ] **Step 4: Run to verify they pass.** `RUN D4B4 2400 api.tests.test_dilim4b_adventure_xp <ADVENTURE> <XP> <MONEY> <SAVE> <NEIGHBOURS>`. Beklenen: `OK`. `apply_plan` dönüşünü birebir sabitleyen eski test **[YENİDEN YAZIM OLASI]** (yalnız anahtar eklendi).
- [ ] **Step 5: Bağımsız inceleme (fable).** Odak: altın havuzu (`adventure-pool`) ve XP'nin aynı anlık görüntüde geri dönmesi, `lore_state`'in hata yolunda eski kalması, seviye 5 kabulü.
- [ ] **Step 6: Commit.** `git commit -m "Adventure XP: a quest's reward-plan XP goes through the session boundary, so the level-up is announced and a crossing to level 5 is admitted like combat XP; gold and XP roll back together"`

### Task 5: Seviye atlama anı — Python cümlesi, ekran, Carius 3→4 (4B.4) — **inceleme: sonnet, bağımsız**
**Model:** sonnet

**Files:**
- Modify: `ai-dnd/xp.py` (`award_line`)
- Modify: `ai-dnd/game.py` (`_publish_level_up` çağrısının yanında anlatıya ve son asistan mesajına ekleme)
- Modify: `ai-dnd/api/tests/journeys/runner.py` (durum += `"seviye": character["level"]`), `ai-dnd/api/tests/journeys/schema.py` (`"seviye": (_integer, "tam sayı")`, anahtar listesi), `ai-dnd/api/tests/test_journey_schema.py` (anahtar kümesi)
- Create: `ai-dnd/api/tests/test_dilim4b_level_moment.py` (`LevelMoment`, `fixed_town` 4841)
- Create: `ai-dnd/api/tests/journeys/scenarios/46_seviye_atlama.json` (`campaign_seed: 49`); Modify: `report.py` ("Savaş eylemleri" += `"46"`)

**Interfaces:**
- Consumes: `LevelUpResult` (`previous_level`, `new_level`, `xp_gained`, `hit_points_gained`), `character_progression.preview_level_up/apply_level_choices`, API seviye uçları, Görev 1 savaş XP'si.
- Produces: `xp.award_line(summary: Mapping) -> str` — birebir metin:
  - seviye aynı: `f"+{xp_gained} deneyim puanı."`
  - seviye arttı: `f"+{xp_gained} deneyim puanı. Seviye {new_level} oldun; en yüksek canın {hit_points_gained} arttı. Yeni seviyenin seçimleri karakter ekranında seni bekliyor."`
  Ekleme `result["narration"]` sonuna bir boşlukla ve aynı turun son asistan mesajına; model hiçbir rakam yazmaz, ek model çağrısı yok (R8).

- [ ] **Step 1: Write the failing tests**

```python
class LevelMoment(FrontTable):                         # fixed_town 4841
    def test_award_line_exact_copy(self):
        self.assertEqual(xp.award_line({"previous_level": 1, "new_level": 1, "xp_gained": 10, "hit_points_gained": 0}),
                         "+10 deneyim puanı.")
        self.assertEqual(xp.award_line({"previous_level": 3, "new_level": 4, "xp_gained": 25, "hit_points_gained": 8}),
                         "+25 deneyim puanı. Seviye 4 oldun; en yüksek canın 8 arttı. Yeni seviyenin seçimleri karakter ekranında seni bekliyor.")
    async def test_the_xp_line_reaches_the_player_unchanged(self): ...  # HTTP: yenilgi turu → narration sonu award_line(level_up) ile aynı; level_up alanı aynı rakamlar
    async def test_line_survives_reload(self): ...                      # kaydet/yükle → geçmişteki asistan mesajı aynı satırı taşır
    async def test_carius_three_to_four_real_path(self):               # Fighter 3 (create_at_level), xp 2690 → muhafızı yen (+25) → level 4, progression_level 3
        ...                                                              # → preview_level_up ready → apply → progression_level 4 → kaydet/yükle → aynı
    async def test_undo_takes_the_level_back(self): ...                 # yen → Geri Al → level 3, xp 2690, max_hp eski; yeniden yen → bir kez
    async def test_no_xp_no_line(self): ...                             # XP'siz tur: anlatı değişmez
```

- [ ] **Step 2: Run to verify they fail.** `RUN D4B5 900 api.tests.test_dilim4b_level_moment`. Beklenen: FAIL (`award_line` yok).
- [ ] **Step 3: Implement** Produces + yolculuk `seviye` anahtarı.
- [ ] **Step 4: Senaryo 46** (`campaign_seed: 49`; Carius Fighter 3, `setup.character.xp` 2690 ya da kurulum alanı yoksa 2690'a getiren bir ön adım; bir muhafız): (1) saldır; (2) yen → `xp: 2715`, `seviye: 4`, `gerekli_metin "Seviye 4 oldun"`; (3) `undo` → `seviye: 3`, `xp: 2690`; (4) yeniden yen → `seviye: 4`; (5) `reload` → aynı. Sıfır tolerans: `xp`, `seviye`, `hp`.
- [ ] **Step 5: Run to verify they pass.** `RUN D4B5 2400 api.tests.test_dilim4b_level_moment <XP> <SAVE> <NEIGHBOURS> api.tests.test_attack_narration_api_integration`. Beklenen: `OK`; anlatı-denetimi testleri aynen yeşil. Anlatıyı birebir sabitleyen eski savaş testi XP satırı yüzünden kırılırsa **[YENİDEN YAZIM OLASI]** (yalnız satır eklendi).
- [ ] **Step 6: Bağımsız inceleme (sonnet).** Odak: satırın anlatı denetiminden **sonra** eklendiği (denetim reddetmez), HTTP yanıtı ile kaydedilmiş geçmişin aynı olduğu, İngilizce oyuncuya da Türkçe satır (kabul: oyun dili Türkçe).
- [ ] **Step 7: Commit.** `git commit -m "Level-up moment: Python writes the XP and level line from the award's facts at the end of the turn; Carius goes from 3 to 4 through a won fight, the level screen and save/load; undo takes the level back; journey 46"`

### Task 6: İş teklifine İngilizce kabul (4B.5, triage #2a) — **inceleme: sonnet, ucuz kapsamlı**
**Model:** sonnet

**Files:**
- Create: `ai-dnd/api/tests/test_dilim4b_english_accept.py` (`EnglishJobAccept`, `fixed_town` 4851)
- Modify (yalnız Step 2 kırmızıysa): `content/world/town_threads.json` (`offer_answers` kabul kümesine İngilizce eşler, R9)

**Interfaces:**
- Consumes: `world_threads.read_answer(text, npc, thread)`, `bind_player_decision`, `holds_a_yes`; `town_threads.json → offer_answers` (doğrudan okunur, grafik görmez).
- Produces: yok (davranış testi); kırmızıysa yalnız veri.

- [ ] **Step 1: Write the tests** — teklif açıkken `"Of course"`, `"Yes, I'll do it"`, `"Sure, I'll take the job"` → `thread["status"] == "accepted"` ve günlükte görev; `"No thanks"`, `"Is it dangerous?"`, `"Of course not"` → kabul yok; Türkçe `"Tamam, yaparım"` aynen.
- [ ] **Step 2: Run.** `RUN D4B6 900 api.tests.test_dilim4b_english_accept`. Hepsi yeşilse `Ruling: İngilizce iş kabulü bugün çalışıyor — yalnız test eklendi` ve Step 3 atlanır.
- [ ] **Step 3: (yalnız kırmızıysa)** `offer_answers` kabul kümesine en az eş eklenir (`of course`, `sure`, `yes`); ret/soru kalıbı (`not`, `?`) kabulü bozar — tablonun kendi kuralıyla. Kod değişmez; tablo okuması İngilizce kabulü hâlâ almıyorsa park (sahip: Dilim 4 sonu listesi), test `expectedFailure` değil, kırmızı adımı defterde.
- [ ] **Step 4: Run.** `RUN D4B6 1800 api.tests.test_dilim4b_english_accept <JOBS> <NEIGHBOURS>`. Beklenen: `OK`.
- [ ] **Step 5: Ucuz inceleme + commit.** `git commit -m "English job acceptance: 'Of course' and plain English yeses take an offered job, refusals and questions do not; Turkish unchanged"`

### Task 7: 4B kapanışı — gerçek zincir rc16/rc17, ara kapı tam paket, bütün dal incelemesi, devir
**Model:** sonnet (bütün dal incelemesi: fable)

**Files:**
- Create: `ai-dnd/api/tests/journeys/scenarios/rc16_combat_xp_real.json` (`campaign_seed: 50`), `rc17_job_xp_real.json` (`campaign_seed: 51`) (`real_chain: true`, `script` yok)
- Modify: `ai-dnd/api/tests/journeys/report.py` (rc dosyaları için tür gerekiyorsa, rc14/rc15 gibi)
- Çıktı (commit edilmez): `C:\Users\Kadir\Desktop\AI-DND-b01-isolated\DILIM4B_GERCEK_KOSU_RC16\`, `…_RC17\`. Devir: `C:\Users\Kadir\Desktop\AI-DND-b01-isolated\HANDOFF.md` (en üst "GÜNCEL DURUM"), hafıza `C:\Users\Kadir\.claude\projects\C--Users-Kadir-Desktop-AI---DND\memory\`.

- [ ] **Step 1: Şema testi.** `RUN D4B7 600 api.tests.test_journey_report api.tests.test_journey_schema` dosyalar eklenince yeşil.
- [ ] **Step 2: Senaryolar.** rc16 (≤8 adım): muhafıza saldır → yen (gerçek model anlatır, motor zar atar) → `xp 25`, satır Python'un; rc17 (≤10 adım): kurye işi al → teslim → `kese` +ücret, `xp 25` → haberci. Beklenti yalnız durum (`xp`, `seviye`, `kese`, `hp`). **Sıfır tolerans:** modelin söylediği rakamla XP, seviye, kese, HP değişmez; modelin anlatısında XP rakamı varsa ve Python satırıyla çelişiyorsa ihlal.
- [ ] **Step 3: Tahmin (önce, deftere).** `AI_DND_JOURNEY_CHECKOUT='C:\Users\Kadir\Desktop\AI-DND-dilim3' python C:\Users\Kadir\Desktop\AI-DND-TOOLS\journey_real.py --scenarios rc16_combat_xp_real --runs 3` (`--yap` YOK): ≤8×2 = ≤16 çağrı/koşu, 3 koşu ≤48; rc17 ≤10×2×3 = ≤60. Betiğin maliyet tahmini deftere.
- [ ] **Step 4: Koşul denetimi.** (a) koşu başına tahmin ≤100; (b) hedef klasör yok; (c) tahmin makul (günlük sınır kalktı, 100 çağrı sınırı var). Biri tutmazsa DUR, Kadir'e.
- [ ] **Step 5: Koş.** `… --runs 3 --max-calls 100 --yap --out <klasör>`; betiğin commit'i `git rev-parse HEAD` değilse DUR. Kapı 2/3. Sıfır tolerans ihlali ya da çıkış kodu 4 → DUR, Kadir'e. Ölçüm (`OZET.md` + defter): geçti/kaldı, gerçek çağrı, harcama. Kalan her madde küçük takip görevi (önce kırmızı; XP/para ise fable bağımsız) ya da sahipli park.
- [ ] **Step 6: Ara kapı tam paketi.** `bash /c/Users/Kadir/Desktop/AI-DND-TOOLS/slot.sh 2 AI-DND-dilim3 par D4BFULL 3 2400 '^test_'` (arka planda, üst süre 2520 sn). Taban: 4A kapanış sayısı (defterden) + bu planın yeni testleri; yeni kırık "Bilinen kırıklar" kuralıyla. Yolculuk: 20 artık geçti, +44, 45, 46; bilinen kırık 04 x2, 21; 0 yeni.
- [ ] **Step 7: Bütün dal incelemesi (fable).** `git diff 8dc5c18b..HEAD`; odak: her XP ödemesinin `_receive_xp_award`'dan geçtiği (grep `apply_xp(`/`apply_xp_grants(` ürün kodunda), makbuz tekliği, para yolunun değişmediği, onay listesindeki yeniden yazımlar. Bulgular düzeltilir, Step 6 yeniden.
- [ ] **Step 8: Devir.** HANDOFF: dal, commit listesi, yolculuk satırı (önce → sonra), gerçek koşu, onay listesi (**[GEVŞETME OLABİLİR]** ayrı), Ruling'ler, park'lar ve sahipleri, taslak çelişkileri Ç1–Ç9, push/merge yok. Hafıza: `dilim4b-xp-20261111.md` + `MEMORY.md` tek satır. `graphify update .`. Açık `bash`/`sleep` süreçleri kapatılır. `git commit -m "Real-chain twins rc16 (combat XP) and rc17 (job XP) for Dilim 4B"`.
- [ ] **Step 9: Kadir'e rapor** (düz Türkçe, kısa): ne değişti, gerçek koşu, onay listesi, açık kararlar, 4C'ye geçiş.

---

## Kapsam dışı (görev yok)

| Madde | Neden | Sahip |
|---|---|---|
| Seviye atlamanın sinematik model anlatımı | anlatı denetimi ödül iddiasını reddeder; ek çağrı yok; Python satırı oyuncuya olguyu söyler (R8) | park (Dilim 4 sonu listesi) |
| "Tehlikeli iş 100 XP" | bugün tehlikeli iş türü yok (Ç6) | park (tür eklenince) |
| Haberci ile ödül parası | para teslimde zaten ödeniyor; yeni para yolu açılmaz (R7) | — |
| Müttefik katılımcının yenilmesi | ürün kodunda müttefiki savaşa katan yol yok (`initiative.join` yalnız testte) | eklenirse yeniden bakılır |
| Seviye 6+, Wizard/Cleric tabloları, büyü | Karar 5 / 4C | Dilim 4C |
| Yeniden yüklemeden sonra Geri Al | Karar 13 | Dilim 5 |

## Ruling'ler (plan yazarı; deftere aynen geçer)

- **R1** Bayıltma zaten "yenildi" sayılıyor; teslim ve kaçış canavar belleğindeki kayıtlı karardan (`SURRENDER_PROPOSED` kabul, `FLEE_DECLARED` + konum) okunur, `_DEFEATED`'e yeni durum eklenmez — metin okunmaz, yeni durum alanı kayıt doğrulamasını büyütürdü — yanlışsa maliyeti: iki okuyucu işlev.
- **R2** Stat bloğu olmayan kişi rol türüyle en yakın SRD bloğunun CR'sini alır (armed → 1/8 = 25, strong/plain → 0 = 10), kodda "masa kuralı" etiketli; CR → XP tablosu SRD'den — kasabada stat bloğu yok, AC/HP zaten aynı türden geliyor, XP ile zorluk tutarlı — yanlışsa maliyeti: tablo satırı.
- **R3** Ödül ödeme anında çözülür, savaş girişinde yazılmaz — tek yer, yeni kayıt alanı yok, savaş ortasında kaydedilmiş eski kayıt ve sonradan katılan da ödenir — yanlışsa maliyeti: girişte yazmaya çevirmek küçük iş.
- **R4** Yaratık başına makbuz `combat:foe:<npc_id>`: bir yaratık kampanyada bir kez öder — bayıltılıp uyanan kişiden XP çiftliği engellenir; eski kayıtlarda ürün hiç savaş makbuzu yazmadı (kimse `xp_reward` yazmıyordu), geriye dönük çakışma yok — yanlışsa maliyeti: yeniden yenilen rakip ikinci kez XP vermez.
- **R5** Macera ödül planının XP'si `_receive_xp_award`'dan geçer — bugün atlanıyor: seviye duyurusu yok, seviye 5 geçişinde biçim kabulü yok (kayıt reddi riski) — yanlışsa maliyeti: yok (davranış yalnız duyuru ve kabul ekler).
- **R6** İş XP'si türe göre (errand 25, hiring 50, trouble 50), hiring işin tamamında bir kez (gün başına değil) — şablonlarda katman yok; Kadir'in sayıları türlere en yakın okumayla — yanlışsa maliyeti: `JOB_XP_BY_TYPE` satırı.
- **R7** Haberci para taşımaz; teşekkür habercisi her teslim edilen `errand`'a genişler — ücret teslimde ödeniyor, ikinci para yolu risk; audit #8'in "haberci gelmez" boşluğu kapanır — yanlışsa maliyeti: Kadir habercinin parayı getirmesini isterse ayrı para görevi (MONEY, fable).
- **R8** XP/seviye cümlesini Python yazar, anlatının sonuna ekler; model rakam söylemez — kullanıcının talebi (oyuncuya görünen metin olgudan Python'la) ve anlatı denetimi ödül iddiasını reddediyor; sinematik anlatım park — yanlışsa maliyeti: anlatıcıya bir olgu satırı ekleyen küçük görev.
- **R9** İngilizce iş kabulü önce yalnız test; kırmızıysa yalnız var olan cevap tablosunun İngilizce eşi (veri) — 4A R2 ile aynı dar istisna, yeni okuyucu yok — yanlışsa maliyeti: tek veri satırı.
- **R10** Eski kayıttaki bitmiş işler geriye dönük XP almaz (yalnız `xp_due` yazılmış işler öder) — yüklemeden sonra açıklamasız XP ve seviye sürprizi olmaz; göç gerekmez — yanlışsa maliyeti: eski oyuncu birkaç küçük iş XP'sini kaybeder.
- **R11** XP tablosu `rule_oracles` manifestine değil, kaynak yorumlu düz teste girer — manifest PHB sayfa kaydı ister, SRD sayfası (taslak s.256) Jarvis raporu olmadan doğrulanamadı (4A R4) — yanlışsa maliyeti: rapor gelince tek yaprak.
- **R12** Görev 5 incelemesi sonnet — XP/seviye durumunun sahipleri değişmiyor, yalnız metin ekleniyor; Geri Al/yükleme zinciri testle sabit — yanlışsa maliyeti: Görev 7 fable bütün dal incelemesi kapsar.

## Öz-inceleme

- **Kapsam:** 4B.1 → Görev 1; 4B.2 → Görev 2 (bayıltma zaten vardı, Ç1); 4B.3 → Görev 3 (XP + haberci; para yolu R7); Ç5'in ortaya çıkardığı macera XP'si → Görev 4; 4B.4 → Görev 5; 4B.5 → Görev 6; §6 (gerçek zincir, ara kapı tam paketi, ledger, bütün dal) → Görev 7. Taslağın zorunlu "Geri Al'da XP ve seviye eski hâline döner, tekrar oynayınca bir kez" testi: Görev 1 `test_undo_then_replay_pays_once`, Görev 5 `test_undo_takes_the_level_back`, Görev 3 zinciri.
- **Adım taraması:** her adım tek şeye indirgenir; gövde yok, yalnız imza, tablo değerleri, birebir metin ve test iddiaları. Görev 6 Step 3 koşulludur ve Ruling'le kapanır.
- **Ad tutarlılığı:** `xp.XP_BY_CR`, `PERSON_KIND_CR`, `reward_for`, `apply_xp_grants`, `award_defeated_combat(..., person_kind=)`, `JOB_XP_BY_TYPE`, `award_finished_jobs`, `award_line`; `game.person_fight_kind`; `monster_combat.surrendered_in`/`fled_from`; makbuzlar `combat:foe:<id>`, `job:<thread_id>`; iş alanı `xp_due`; `apply_plan` dönüşü `xp_summary`; yolculuk anahtarı `seviye`; tohumlar 4801–4869, `campaign_seed` 47–51.
- **Review Focus:** beş satırın her biri bir göreve ve test adına bağlı.
- **Orantı:** kod gövdesi yok; taslağın 4B bölümü + doğrulama farkları kadar.
