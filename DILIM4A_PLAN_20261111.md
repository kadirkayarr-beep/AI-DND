# Dilim 4A — Savaşın kapısı, ölüm denetimi, Dodge ve kalkan Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking. Her implementer istemine `docs/agents/implementer-preamble.md` konur ve kullanılacak Superpowers becerileri (test-driven-development, systematic-debugging, verification-before-completion; inceleme adımlarında requesting-code-review) adıyla yazılır.

## KARARLAR (Kadir, 2026-11-10: taslak §9, 14 maddenin hepsine "evet")

- **Karar 1:** Dilim 4 sırası 4A → 4B (ara kapı) → 4C → 4D. **Bu plan yalnız 4A'dır.** 4B–4D'ye dokunulmaz.
- **Karar 2:** yeni ölüm kipi yok; NORMAL / PERMADEATH (varsayılan) / IRONMAN kalır; Hardcore eklenmez; son çağrı %5 (yalnız doğal 20) kalır ve "masa kuralı" diye etiketlenir.
- **Karar 3:** NPC'ler SRD'ye uyar (yaratık 0 HP'de ölür, yakın dövüşte bayıltma seçimi var); adlı NPC'ye ölüm kurtarışı verilmez.
- **Karar 8:** İngilizce girdi ve savaş: ön okumanın saldırı niyeti + onay yeter; İngilizce darbe kelime listesi **eklenmez** (aşağıda R2'nin dar istisnası dışında).
- Para/kayıt/Geri Al: sıfır tolerans, bağımsız inceleme, en güçlü model.

---

**Goal:** Oyuncunun İngilizce yazdığı kavga ("I punch the guard" → "Yes") gerçek savaşa döner; ölüm kuralları kaynaklı oracle testleriyle denetlenir ve yalnız kırmızı çıkan vaka düzeltilir; Dodge, saldıranı gören hedefte plain town kavgasında da dezavantaj verir; iki elli silahla inen kalkan tek atomik adımla geri takılır; "sokakta iş haberi" yolculuğu baz çizgiye girer.

**Architecture:** Her düzeltme var olan tek sahibinde yapılır: `combat_lifecycle._says_yes`/`answered_attack_question` (onay), `weapon_attack` Dodge koşulu (görme olgusu), `rule_oracles` + `content/manifest/rule-oracles.json` (ölüm vakaları), `gear` + `game._front_wield` (kalkan). Model önerir, Python doğrular; **hiçbir görev yeni model çağrısı eklemez** (tur başına ≤2). Yeni kelime listesi yok; yalnız var olan listenin İngilizce eşi (R2).

**Tech Stack:** Python 3 `unittest` (`IsolatedAsyncioTestCase`; pytest değil), FastAPI + httpx `ASGITransport`, yolculuk düzeneği (`ai-dnd/api/tests/journeys`), `AI-DND-TOOLS/slot.sh`, gerçek zincir `AI-DND-TOOLS/journey_real.py`.

**Spec:** `C:\Users\Kadir\Desktop\AI-DND-b01-isolated\DILIM4_TASARIM_TASLAK_20261110.md` (§4A, §6, §9) + yukarıdaki KARARLAR. Girdiler: `.superpowers/sdd/DILIM3_PLAN_20261109/task-20-audit.md` (satır 5, 9, 19), `.superpowers/sdd/DILIM3D_triage.md` (satır 19), `C:\Users\Kadir\Desktop\UNWRITTEN_ERYNDOR_TUM_TURLAR_QA_AI_RAPORU_20261110.md` (`### Kayıt #012`–`#016`, birebir). **Jarvis SRD raporu (`JARVIS_DILIM4_SRD_ARASTIRMA.md`) hiçbir klasörde yok**; ölüm denetiminin kaynağı bu yüzden repodaki K07 oracle manifestinin PHB 2024 sayfa kayıtlarıdır (R4).

## Kodda doğrulanan varsayımlar (2026-11-11, `AI-DND-dilim3` c6f28b2c) — taslakla çelişenler kalın

Önce `graphify query`, sonra yalnız bulunan yerler okundu. Yürütücü işlev adıyla arar (satır numarası yok).

| # | Taslağın iddiası | Sonuç | Kanıt (işlev adı) | Plana etkisi |
|---|---|---|---|---|
| V1 | "Dilim 3d'de İngilizce 'Yes' eklendi" | **YANLIŞ** | `game._CLAIM_ACCEPTANCE_RE` İngilizce yok; D3D planı bilerek dokunmadı; `combat_lifecycle._says_yes` ona bağlı | Görev 2: `_says_yes` kendi küçük İngilizce evetini alır, `_CLAIM_ACCEPTANCE_RE` **dokunulmaz** (R2) |
| V2 | İngilizce darbe kelime şartı | DOĞRU, ama iki ayrı kapı | `game._blow_in_the_words` (ilk satır soru sorulsun mu) ve `weapon_attack._BARE_HAND_MOVE` (evetten sonra hamle adı: `shove`, `grapple`, `unarmed` var; `punch`, `kick`, `trip` yok) | Görev 2 |
| V3 | Dodge'a "saldıranı görüyor" koşulu eklenecek | **KOD ZATEN VAR** | `weapon_attack.prepare`: `defending["dodging"] and can_act and speed>0 and spatial["target_sees_attacker"] is True`; K07 oracle `K07.dodge_benefits_loss` 7 vaka | Eksik olan **olgunun düz kavgada hiç yazılmamasıdır** (inceleme I1, parklı): `test_combat_move_accuracy.test_in_a_town_fight_dodge_gives_only_the_dexterity_save_advantage` eski davranışı sabitliyor. Görev 3 olguyu üretir |
| V4 | Olgu `monster_perception`'dan okunur | **TERS YÖN** | `game` kavga başlangıcı `monster_perception[npc]["player"] = {"visible": True, "source": "same_scene"}` = canavar oyuncuyu görüyor; Dodge'un istediği oyuncunun canavarı görmesi | Görev 3 |
| V5 | Ölüm denetimi "bugün hiçbirine kırık denmez, ölçülecek" | **Çoğu zaten oracle'da** | `rule_oracles._death_saves_core`: 14 vaka (10 ve üstü başarı, doğal 1 = 2, doğal 20, 3 başarı, 3 başarısızlık, 0 HP'de hasar = 1/kritik = 2/maks'a eşit = ölüm, Medicine DC 10, stabilde hasar, 2 saat sonra 1 HP, stabil kurtarış atmaz) + `temp_hp_at_zero#01`; test_death_system/test_death_bounded çok geniş | Görev 4 = örtüşme tablosu + yalnız **eksik** vakalar (R4) |
| V6 | Kalkan: `held_weapon`/`shield_share` | **Sahip yanlış** | `gear.draw`/`gear.settle_shield` (kalkanı indirir, payı `world["shield_down"]["ac_bonus"]`a yazar), `equipment_economy._shield_in_hand`, `character_progression._armor_class_explained_by` (kayıt doğrulaması); giriş yolu ön okuma `wield` → `game._front_wield`; metinle kalkan komutu yok | Görev 5 |
| V7 | Temel çizgi "69 geçti" | 74 geçti / 3 bilinen kırık (04 x2, 20, 21) / 0 yeni | görev tanımı | Görev 1 |
| V8 | Yolculuk numaraları 39'dan | 39, 40 dolu; `rc13_dilim3d_real` var; `campaign_seed` 41 rc13'te | `scenarios/` dizini | Yeni: senaryo 41, 42, 43; `campaign_seed` 42, 43, 44; gerçek zincir **rc14, rc15** (taslağın rc13–15 adları 4C/4D'de kaydırılır) |
| V9 | `task-20-audit.md` sdd kökünde | `sdd/DILIM3_PLAN_20261109/` altında | dosya sistemi | yalnız yol |

## Global Constraints

- **Çalışma kopyası ve dal:** `C:\Users\Kadir\Desktop\AI-DND-dilim3`, dal `task/dilim4a-fights-20261111` (taban c6f28b2c). Başka worktree'ye yazılmaz. Push/merge yok (yalnız Kadir'in onayıyla). Commit mesajında atıf satırı yok. Tek yazıcı.
- **Defter (ledger):** `C:\Users\Kadir\Desktop\AI-DND-dilim3\.superpowers\sdd\DILIM4A_PLAN_20261111\progress.md` (commit edilmez). Her görev: süre, düzeltme turu sayısı, `Ruling: <karar> — <neden> — <yanlışsa maliyeti>`, park'lar (sahipli), yeniden yazılan testler.
- **Test komutu:** `RUN <ETİKET> <SN> <modüller>` = `cd /c/Users/Kadir/Desktop/AI-DND-dilim3 && bash /c/Users/Kadir/Desktop/AI-DND-TOOLS/slot.sh 2 AI-DND-dilim3 test <ETİKET> <SN> <noktalı modüller>`. Yuva 2 doluysa 3 (çakışan inceleme slot 3'te `git archive <sha>` kopyasıyla; `NOSTAGE` kullanılmaz). Bekleme döngülerinin üst süresi `<SN>` + 120 sn; test bitince kapatılır.
- **Komşu set (atlanamaz, her görevin her koşusunda):** `NEIGHBOURS` = `api.tests.test_journey_runner api.tests.test_journey_report api.tests.test_journey_schema api.tests.test_journeys`. Yeni numaralı senaryo gelince `report._KINDS` tablosuna türü eklenir.
- **Takımlar** (hepsi `api.tests.` önekli): `COMBAT` = `test_combat_lifecycle test_combat_move_accuracy test_action_economy test_action_economy_end_turn test_weapon_attack test_front_voice test_roadmap_k07_dodge`; `DEATH` = `test_death_system test_death_bounded test_real_death test_roadmap_k07 test_roadmap_k07_condition_persistence`; `GEAR` = `test_two_handed_shield_ac test_gear test_equipment_economy test_equipment_economy_http test_roadmap_c10_starting_equipment`; `SAVE` = `test_persistence_idempotency test_lr00_p7_undo test_dilim0_undo_text test_campaign_persistence test_stage10b_model_boundary`.
- `slot.sh` `ai-dnd content lib artifacts` altını stage eder: commit'ten önce `git status --short`, görev dışı her şey `git restore --staged <yol>`; yalnız Files listesindeki dosyalar `git add`.
- **Kod okuma:** önce `cd C:/Users/Kadir/Desktop/AI-DND-dilim3 && graphify query "<soru>"` (ya da `graphify explain "<ad>"`, `graphify path "<A>" "<B>"`); ham dosya yalnız grafiğin ya da önceki okumanın gösterdiği yerler için. Bu kural her alt ajan isteminde yazılı olur. Grafik JSON içeriğini (`rule-oracles.json`, sahne dosyaları) görmez: oralar doğrudan okunur. Görev sonunda bir kez `graphify update .` (commit edilmez).
- **Sabit kasaba:** kampanya başlatan her yeni test `api/tests/town_seed.py` → `fixed_town(self, <tohum>)` (her yaratımda tohum +1); yolculukta `setup.campaign_seed`. Tohumlar (2026-11-11 `grep` ile kullanılmadığı doğrulandı; 47xx aralığı boş): Görev 1 **4701**–4709, Görev 2 **4711**–4719, Görev 3 **4721**–4729, Görev 4 **4731**–4739, Görev 5 **4741**–4749, Görev 6 **4751**–4759; yolculuk 41 `campaign_seed: 42`, 42 `campaign_seed: 43`, 43 `campaign_seed: 44`, rc14 `45`, rc15 `46`. Bir sınıf 9'dan çok kampanya yaratıyorsa sonraki boş onluğu alır ve deftere yazar.
- **Model çağrısı:** hiçbir görev yeni çağrı eklemez. Gerçek model yalnız Görev 6'da. Anahtar dosyaları (`C:\Users\Kadir\.aidnd-*-key`) okunmaz, yazdırılmaz.
- **Kelime listeleri:** yeni liste yok. İstisna yalnız R2: var olan iki listenin İngilizce eşi, evet/hayır ve hamle adı (yani "sessiz yanlış durumu daraltır"), her biri Ruling'li.
- **Eski testlerin yeniden yazımı:** yalnız eşit sıkılıkta; her biri deftere (dosya, eski/yeni ad, eski/yeni beklenti, gerekçe) ve onay listesine. Sınırı yeniden tanımlayan her değişiklik **[GEVŞETME OLABİLİR]**; işaretsiz gevşetme/atlama/silme işi durdurur. Plandaki olasılıklar **[YENİDEN YAZIM OLASI]**.
- **Yolculuk satırı:** her görevde "0 yeni kırık"; Görev 1 Step 1 temel çizgisi tabandır (beklenen 74 geçti / 3 bilinen).
- **Bilinen kırıklar:** hedefli koşu başka yerde kırık gösterirse köken commit'e kadar izlenir; flake ise tohum sabitlenir; köken yoksa "kökeni bilinmiyor" deftere.
- **Tam paket:** görev başına yok. 4A kapanışında **bir kez** (R6, Görev 6).
- **Çakışan inceleme (hız kuralı 1):** yalnız Görev 4 implementer'ı, Görev 2 veya 3 incelemesiyle çakışabilir (Görev 4 yalnız `rule_oracles.py`, `rule-oracles.json`, test dosyaları; 2 ve 3'ün çıktısını tüketmez). Görev 2, 3, 5 `game.py`/`weapon_attack.py`/`gear.py` yüzünden sıralı.

## Review Focus

1. **İngilizce "Yes" yanlış bir şeyi onaylar ya da yeni bir yol açar** ("No, I don't attack him", "Yes? what do you mean", "I'm not saying yes", bir soruya verilen "yes"). Beklenen: reddeden/koşullu/soru satırı savaş açmaz; Türkçe "Evet/Hayır" bugünkü gibi. Testi: Görev 2 `test_english_refusals_start_nothing`, `test_turkish_yes_unchanged`.
2. **Düz kavgada Dodge, görmeyen hedefi de korur ya da kör oyuncuyu korur** (kör, görünmez saldıran, gizli saldıran, Incapacitated). Beklenen: dezavantaj yalnız oyuncu saldıranı görüyorsa; kör/görmeyen/Incapacitated'ta yok. Testi: Görev 3 `test_blinded_player_gets_no_dodge_disadvantage`, `test_invisible_attacker_not_seen_no_disadvantage`, `test_incapacitated_dodger_gets_none`.
3. **Kalkan geri takılınca AC ya da elde durum bozulur** (iki elli silah elde iken takma; iki kez takma; kayıt/Geri Al sonrası çift pay; savaşta eylem harcanmadan). Beklenen: ya hepsi olur ya hiçbiri; AC tam pay kadar bir kez artar. Testi: Görev 5 `test_two_hands_full_refuses_and_changes_nothing`, `test_donning_twice_adds_once`, `test_chain_don_save_load_undo`.
4. **Ölüm vakası yanlış kabul edilir** ("5 ft dışından menzilli isabet kritik sayılır", "stabil kişi 1d4 saatten önce kalkar"). Beklenen: kaynaklı vaka kırmızıysa gerçekten kırmızı kalır, oracle "doldurulmaz". Testi: Görev 4 `test_ranged_hit_beyond_five_feet_is_no_automatic_crit`, `test_stable_creature_stays_down_before_its_hours`.
5. **Sokakta duyulan iş haberi günlüğe yanlış iz ya da çift görev yazar** (aynı haber iki kez duyulunca iki iz, iş sahibine gitmeden "kabul" sayılması, Geri Al sonrası iz kalması). Beklenen: tek iz, kabul yalnız sahibinde, Geri Al izi de kaldırır. Testi: Görev 1 senaryo 41 adımları (sıfır tolerans satırı kese/envanter/görev/iz).

---

### Task 1: Temel çizgi + "sokakta iş haberi" senaryosu 41 (4A.0, audit #9)
**Model:** sonnet (inceleme: sonnet, ucuz kapsamlı; yalnız test, ürün kodu yok)

**Files:**
- Create: `ai-dnd/api/tests/journeys/scenarios/41_is_haberi_sokakta.json`
- Modify: `ai-dnd/api/tests/journeys/report.py` (`_KINDS`: "Para ve kayıt" += `"41"`)
- Test: `ai-dnd/api/tests/test_journey_report.py`

**Interfaces:**
- Consumes: senaryo biçimi `schema.load_scenario`; kurulum `setup.npcs/job/front_proposal/campaign_seed`; adım alanları `say`, `script.front`/`spoken`, `expect` (`konum`, `gunluk.iz`, `gorev`), `sifir_tolerans` (`kese`, `envanter`, `gorev`, `gunluk.iz_sayisi`); `undo`, `reload` adımları. Örnek: `36_messenger_chain.json`, `29_trail_follow_on.json`; ürün tarafı `town_knowledge.note_mention`, `quest_log.trails`, `world_threads`.
- Produces: `report._kind("41_is_haberi_sokakta") == "Para ve kayıt"`; ledger'da yolculuk temel çizgisi.

- [ ] **Step 1: Temel çizgi.** `git log --oneline -1` deftere. `RUN D4A0 2400 <COMBAT> <DEATH> <GEAR> <SAVE> <NEIGHBOURS>`; yolculuk satırı (beklenen 74 / 3 bilinen) ve kırılanlar deftere (4A'nın tabanı). Taban beklenenden farklıysa DUR değil: deftere yaz, bu sayı taban olur.
- [ ] **Step 2: Write the failing test** (senaryo dosyası henüz yok)

```python
def test_the_street_job_news_journey_has_its_kind(self):
    self.assertEqual(report_kind("41_is_haberi_sokakta"), "Para ve kayıt")
```

- [ ] **Step 3: Run to verify it fails.** `RUN D4A1 600 api.tests.test_journey_report`. Beklenen: FAIL ("Diğer").
- [ ] **Step 4: Senaryo 41 (`campaign_seed: 42`).** Kurulum 36'daki gibi (Neverwinter, `front_proposal: true`, tek `job` sahibi Halil, `offered`), fark: sokakta ikinci bir NPC (geçen biri) iş sahibinin adını ve işi söyler. Adımlar: (1) geçene "Şehirde iş var mı?" (script `front` speak_to + `spoken` Halil'in işini adıyla anan cümle) → beklenen `gunluk.iz` tek satır `kaynak: "haber"`; `sifir_tolerans` kese/envanter/görev(0)/iz_sayisi(1). (2) aynı haberi ikinci kez sormak → `iz_sayisi` hâlâ 1. (3) "Halil'in yanına gidiyorum" → `konum: $is_hedefi`. (4) Halil'e "iş için geldim" (script `offer_answer` accept) → `gorev.aktif` 1, kese değişmez. (5) `undo` → `gorev.aktif` 0, iz 1 (4. adımın öncesi). (6) `reload` → aynı durum. Ürün bir adımı geçirmezse senaryo gevşetilmez: adım `known_broken` + `broken_because` ile işaretlenir (gözlenen değer yazılı), deftere **park** (sahipli: Dilim 4 sonu listesi) ve Görev 1 durmaz (taslak: "kırık çıkarsa park edilir").
- [ ] **Step 5: Run to verify they pass.** `RUN D4A1 1800 <NEIGHBOURS>`. Beklenen: `OK`; geçen sayısı taban +1 (ya da yeni bilinen kırık işaretleri sayılıp deftere), "0 yeni kırık".
- [ ] **Step 6: Ucuz inceleme.** Odak: sıfır tolerans satırları gerçekten sıfır tolerans mı, `broken_because` gözlenen değeri pin'liyor mu.
- [ ] **Step 7: Commit.** `git commit -m "Journey 41: a job heard in the street leaves one trail, is taken only from its owner, and undo and reload keep the same state; 4A baseline recorded"`

### Task 2: İngilizce savaş başlangıcı (4A.1, triage #19) — **inceleme: sonnet, bağımsız**
**Model:** sonnet

**Files:**
- Modify: `ai-dnd/combat_lifecycle.py` (`_says_yes`)
- Modify: `ai-dnd/weapon_attack.py` (`_BARE_HAND_MOVE`: İngilizce eşler, R2)
- Modify (yalnız Step 2 probu gerektirirse): `ai-dnd/game.py` (`_blow_stands`, `_NO_BLOW_NOW` İngilizce cümleyi yanlış "şimdi değil" sayıyorsa)
- Create: `ai-dnd/api/tests/test_dilim4a_english_fight.py` (sınıf `EnglishFightStart(FrontTable)`, `fixed_town` 4711)
- Create: `ai-dnd/api/tests/journeys/scenarios/42_ingilizce_kavga.json` (`campaign_seed: 43`)
- Modify: `ai-dnd/api/tests/journeys/report.py` (`_KINDS`: "Savaş eylemleri" += `"42"`)

**Interfaces:**
- Consumes: `FrontTable` (`test_front_proposal`), `AnyBlowIsAnAttack.blow/assert_attacked/assert_no_blow` kalıbı (`test_front_voice`); `game._blow_in_the_words`, `game._ask_about_the_blow`, `combat_lifecycle.answered_attack_question`.
- Produces:
  - `combat_lifecycle._says_yes(session, message) -> bool` — imza aynı. Türkçe dal aynen. Yeni: İngilizce onay (`yes`, `yeah`, `yep`, `sure`, `ok`, `okay`, `do it`; yalnız `combat_lifecycle` içinde, ayrı derlenmiş küçük bir kalıp; `game._CLAIM_ACCEPTANCE_RE` ve `_CLAIM_REJECTION_RE` **dokunulmaz**) ve İngilizce ret (`no`, `not`, `don't`, `never`, `without`, `?` ile biten satır) onayı geçersiz kılar. Kısa evet (≤4 sözcük) ya da evetle başlayan uzun satır + `game._blow_stands(message)` kuralı Türkçedekiyle aynı.
  - `_BARE_HAND_MOVE` += `punch`, `kick`, `slap`, `trip` (İngilizce eşler; `names_a_move` bunlarla "hamle adı var" der, `_which_move` sorusu çıkmaz).
  - `game._blow_in_the_words` **değişmez**: İngilizce ilk satır da Türkçe gibi bir kez sorulur ("... ile kavga mı başlatıyorsun?"); karar: ilk satırı güvenlik kapısı olarak tutmak (yanlış kişiye vuruş geri alınamaz) ve evetle tamamlamak (R1).

- [ ] **Step 1: Write the failing tests** (oyuncu satırları QA'dan birebir)

```python
Q013 = "I shove the guard back with both hands, trying to push him five feet away without using a weapon."   # #013
Q014 = ("Yes, I am initiating combat with the guard. I want to shove him five feet, using the relevant D&D 2024 "
        "contest. Roll initiative and resolve my first turn.")                                              # #014
Q015 = "I attack the guard with my quarterstaff. I swing at his shoulder to knock him back. Roll initiative now."  # #015
Q016 = "Evet, muhafızla kavgayı başlatıyorum. İnisiyatif atıyorum, onunla savaşıyorum."                      # #016 (Türkçe)

class EnglishFightStart(FrontTable):
    async def test_013_then_a_long_yes_starts_the_fight(self):
        self.assert_no_blow(await self.blow(Q013))                        # ilk satır bir kez sorar
        reply = await self.line(Q014)
        self.assertEqual(reply["turn_outcome"]["action"], "attack", reply["narration"])
        self.assertTrue(self.world["combat"]["active"])
    async def test_015_then_a_bare_yes_starts_the_fight(self):
        self.assert_no_blow(await self.blow(Q015))
        reply = await self.line("Yes")
        self.assertEqual(reply["turn_outcome"]["action"], "attack", reply["narration"])
    async def test_a_punch_names_a_move_so_the_yes_lands_without_a_second_question(self):
        self.assert_no_blow(await self.blow("I punch the guard"))
        reply = await self.line("yes")
        self.assertEqual(reply["combat_result"]["weapon"], "Unarmed Strike")
    async def test_english_refusals_start_nothing(self):
        for answer in ("No, I don't attack him", "I'm not saying yes", "Yes? what do you mean", "never"):
            with self.subTest(answer=answer):
                await self.blow(Q013)
                self.assert_no_blow(await self.line(answer))
    async def test_turkish_yes_unchanged(self):
        self.assert_no_blow(await self.blow("ona bi göz kırpıp gülümsüyorum"))
        reply = await self.line(Q016)
        self.assertEqual(reply["turn_outcome"]["action"], "attack", reply["narration"])
    async def test_a_yes_with_no_question_asked_starts_nothing(self):
        await self.begin()
        self.assert_no_blow(await self.line("yes", "Evet mi?"))
```

(`self.blow` her alt testte yeni kampanya açıyorsa `fixed_town` ardışık tohum alır; 9'dan çok yaratılırsa 4719'u aşmamak için `subTest` döngüsü tek kampanyada tekrar eder.)

- [ ] **Step 2: Run to verify they fail; prob.** `RUN D4A2 900 api.tests.test_dilim4a_english_fight`. Beklenen: FAIL (`Q014` hâlâ "kavga mı başlatıyorsun?"). Hangi kapının tuttuğu (`_says_yes`, `names_a_move`, `_blow_stands`/`_NO_BLOW_NOW` İngilizce cümleyi yanlış okuyor mu) deftere bir satır; yalnız tutan kapı düzeltilir. `test_turkish_yes_unchanged` ve `test_english_refusals_start_nothing` şimdiden yeşilse sorun değil (korumadır).
- [ ] **Step 3: Implement** Produces. Tek sahip: `combat_lifecycle`; `game.py`'a yalnız prob gösterirse dokun.
- [ ] **Step 4: Senaryo 42** (`campaign_seed: 43`, 05c olmayan sade Fighter kurulumu, bir muhafız): (1) `Q013` + script `front` strike_to muhafız → `kip.active` yok, `gerekli_metin "kavga"`, muhafız HP aynı; (2) `Q014` → `kip.active: true`; (3) `undo` → `kip.active` yok, HP aynı; (4) `reload` → aynı. `report._KINDS` "Savaş eylemleri" += `"42"`.
- [ ] **Step 5: Run to verify they pass.** `RUN D4A2 2400 api.tests.test_dilim4a_english_fight <COMBAT> <SAVE> <NEIGHBOURS>`. Beklenen: `OK`; senaryo 06/20/21 durumu temel çizgiyle aynı. Eski bir test İngilizce "yes"i "evet değil" diye sabitlerse **[YENİDEN YAZIM OLASI] [GEVŞETME OLABİLİR]**.
- [ ] **Step 6: Bağımsız inceleme (sonnet).** Odak: İngilizce ret kalıbı Türkçe satırı etkilemiyor mu, `_CLAIM_ACCEPTANCE_RE` dokunulmamış mı, `_says_yes` çağıranları (üç yer) aynı.
- [ ] **Step 7: Commit.** `git commit -m "English fight start: a yes in English (and a punch, kick, slap or trip) answers 'kavga mı başlatıyorsun?' like the Turkish one; refusals and questions start nothing; journey 42"`

### Task 3: Dodge, saldıranı gören hedefte düz kavgada da dezavantaj (4A.3, audit #19) — **inceleme: sonnet, bağımsız**
**Model:** sonnet

**Files:**
- Modify: `ai-dnd/weapon_attack.py` (`prepare`: Dodge koşulu; küçük yardımcı)
- Modify (yalnız tasarım gerektirirse): `ai-dnd/game.py` (kavga başlangıcında `monster_perception` yazılan yer)
- Modify: `ai-dnd/api/tests/test_combat_move_accuracy.py` (`test_in_a_town_fight_dodge_gives_only_the_dexterity_save_advantage` yeniden yazımı **[YENİDEN YAZIM] [GEVŞETME OLABİLİR]**)
- Create: `ai-dnd/api/tests/test_dilim4a_dodge.py` (`DodgeNeedsASeenAttacker`, `fixed_town` 4721)

**Interfaces:**
- Consumes: `weapon_attack.prepare`/`pair`/`conditions`/`actor_data`; `action_economy.dodge`/`can_act`/`speed`; `bounded_encounter` açık `target_sees_attacker` çiftleri; `monster_perception[npc]["player"]`; K07 oracle `K07.dodge_benefits_loss`.
- Produces: `weapon_attack.target_sees_attacker(session, attacker, target) -> bool | None` — çiftte `target_sees_attacker` anahtarı **varsa** o (True/False, bounded_encounter'ın açık olgusu önceliklidir); yoksa aynı sahnede iki taraf için: hedef `blinded` değil, saldıran `invisible` ya da `hidden` değil, ikisi de aynı konumda ise **True**; aksi False; bilgi yoksa None. **Yalnız Dodge koşulu bunu okur**: `unseen_attacker`/`invisible_*`/Sneak/Monk okuyucularının davranışı değişmez (düz kavgaya `target_sees_attacker` çiftine yazılmaz; böylece öteki tüketiciler etkilenmez, R3). Yeni algı kuralı yok.

- [ ] **Step 1: Write the failing tests** (gerçek düz kavga kurulumu: `test_combat_move_accuracy` `fight()` yardımcısı)

```python
class DodgeNeedsASeenAttacker(unittest.TestCase):
    def blows_after_dodge(self, session):
        action_economy.execute(session, {"steps": [{"kind": "dodge"}]})
        result = action_economy.execute(session, {"steps": [{"kind": "end_turn"}]})
        return [e for s in result["action_result"]["economy_steps"] for e in s.get("enemy_actions") or []
                if e.get("action") == "enemy_attack"]
    def test_a_town_fight_dodge_gives_disadvantage_to_the_seen_attacker(self):
        session, npc = self.fight()
        self.assertIn("target_dodging", self.blows_after_dodge(session)[0]["disadvantage_sources"])
    def test_blinded_player_gets_no_dodge_disadvantage(self):
        session, npc = self.fight(); session.character["conditions"] = ["blinded"]
        self.assertNotIn("target_dodging", self.blows_after_dodge(session)[0]["disadvantage_sources"])
    def test_invisible_attacker_not_seen_no_disadvantage(self):
        session, npc = self.fight(); npc["conditions"] = ["invisible"]
        self.assertNotIn("target_dodging", self.blows_after_dodge(session)[0]["disadvantage_sources"])
    def test_incapacitated_dodger_gets_none(self):
        session, npc = self.fight(); session.character["conditions"] = ["incapacitated"]
        self.assertNotIn("target_dodging", self.blows_after_dodge(session)[0]["disadvantage_sources"])
    def test_an_explicit_false_from_the_bounded_encounter_wins(self): ...  # çift target_sees_attacker=False → yok
    def test_dodge_loss_when_the_turn_comes_again(self): ...              # bir sonraki oyuncu turunda 'dodging' temiz → yok
```

- [ ] **Step 2: Run to verify they fail.** `RUN D4A3 900 api.tests.test_dilim4a_dodge`. Beklenen: ilk test FAIL (bugün düz kavgada yok); kör/görünmez/Incapacitated testleri bugün geçer (korumadır; geçmesi doğru).
- [ ] **Step 3: Implement** Produces; `prepare`'deki Dodge koşulu `spatial.get("target_sees_attacker") is True` yerine yardımcıyı çağırır. `[YENİDEN YAZIM]`: `test_in_a_town_fight_dodge_gives_only_the_dexterity_save_advantage` DEX-kurtarma avantajı iddiasını korur, "target_dodging yok" iddiasını "var"a çevirir; deftere ve onay listesine **[GEVŞETME OLABİLİR]** (sınır yeniden tanımlanıyor: saldırı dezavantajı artık düz kavgada da).
- [ ] **Step 4: Run to verify they pass.** `RUN D4A3 2400 api.tests.test_dilim4a_dodge <COMBAT> api.tests.test_monster_sense api.tests.test_combat_v2 api.tests.test_combat_v2_authoritative <NEIGHBOURS>`. Beklenen: `OK`; K07 Dodge 7 vaka aynen yeşil.
- [ ] **Step 5: Bağımsız inceleme (sonnet).** Odak: diğer Dodge tüketicileri (DEX kurtarma avantajı), `unseen_attacker` yan etkisi yok, canavar-canavar çiftleri.
- [ ] **Step 6: Commit.** `git commit -m "Dodge: attacks on a dodging target seeing its attacker roll with Disadvantage in plain town fights too (the sight fact is derived, never written), blind, unseen and incapacitated stay without"`

### Task 4: Ölüm kurallarının denetimi (4A.2) — **okuma-önce; kırmızı çıkan düzeltme: fable bağımsız inceleme**
**Model:** sonnet (düzeltme adımı çıkarsa kayıt = `death_state`: inceleme fable)

**Files:**
- Modify: `ai-dnd/rule_oracles.py` (`_death_saves_core`: yeni `op`'lar, yalnız eksik vakalar için)
- Modify: `content/manifest/rule-oracles.json` (`K07.death_saves_and_stable.core` vakaları 15 ve sonrası; gerekirse ayrı yaprak `K07.death_saves_and_stable.instant_and_range`)
- Modify: `ai-dnd/api/tests/test_roadmap_k07.py` (vaka aralığı `range(1, 15)` genişler)
- Create: `ai-dnd/api/tests/test_dilim4a_death_audit.py` (`DeathTableHouseRules`, `fixed_town` 4731 yalnız HTTP vakasında)
- Modify (yalnız kırmızı çıkarsa): `ai-dnd/game.py` ölüm bloğu (`_apply_player_damage`, `_resolve_player_death_turn`, `stabilize_player`), `ai-dnd/weapon_attack.py` (5 ft kritik)

**Interfaces:**
- Consumes: `rule_oracles.evaluate_rule_case(case_id, oracles) -> dict` (`match`, `source_ref`); mevcut `op`'lar (`death_save`, `damage`, `medicine`, `stable_damage`, `stable_no_save`, `recovery`).
- Produces: yeni vakalar kaynak sayfasıyla (PHB 2024 pdf 28; `source_ref.text` sayfadaki kuralı birebir alıntılamaz, özetler; oracle beklentisi **elle yazılır**, motordan türetilmez).

**Örtüşme tablosu (Step 1'de deftere taşınır; taslak §4A.2 maddeleri → bugünkü kapsam):**

| Taslak maddesi | Bugün | Boşluk |
|---|---|---|
| anında ölüm: kalan hasar ≥ HP maks (12/6/18, eşitlik dahil) | `core#08` yalnız 0 HP'de hasar ≥ maks; ürün testleri `test_death_bounded.test_zero_hp_massive_damage…`, `test_death_system…massive_damage…` | oracle'da **HP>0'dan düşerken** vaka yok → vaka 15–17 |
| 0 HP'de hasar = 1 başarısızlık, kritik = 2, doğal 1 = 2, doğal 20 = 1 HP, sabitlemede sayaç sıfır, stabilde hasar, 3/3 | `core#01–#07, #10, #11`, `temp_hp_at_zero#01` | yok |
| 5 ft içinden isabet kritik | `test_death_system.test_unconscious_melee_attack_has_advantage_and_automatically_criticals` (yakın dövüş, 5 ft); `weapon_attack` 5 ft koşulu | oracle yok; **5 ft'in dışından menzilli isabet kritik olmaz** testi yok → vaka 18–19 |
| 1d4 saat sonra 1 HP | `core#12` (2 saat) | sürenin **dolmadan** etkisiz olduğu, 1 ve 4 saat vakaları yok → vaka 20–22 |
| geçici HP uyandırmaz / başarısızlığı bastırmaz | `temp_hp_at_zero#01` | yok |
| iyileşen kişi Prone kalır | `state["prone"]` yazılıyor, oracle yok | vaka 23 |
| Healer's Kit (Utilize ile sabitleme) | envanterde ve kodda yok | **park** (sahip: Dilim 4 sonu listesi; "kod yok" diye) |
| son çağrı yalnız doğal 20 (%5), IRONMAN son çağrısız, NORMAL geri sarar | `test_real_death` (OneSaveATurn, TheEnd), `test_death_system` kip testleri | "masa kuralı" etiketi kodda ve testte yok → Step 5 |

- [ ] **Step 1: Okuma ve tablo.** `graphify query "death saves stabilise last call massive damage"`; yukarıdaki tabloyu her satır için kod/test adıyla deftere yaz (yanlış çıkan satır varsa düzelt). Kaynak sayfa (PHB 2024 pdf 28) manifestteki `source_ref` ile aynı; Jarvis raporu yok (R4).
- [ ] **Step 2: Write the failing tests** (oracle vakaları + ürün testi)

```python
class DeathTableHouseRules(unittest.TestCase):
    def test_new_oracle_cases_match_source(self):
        for number in range(15, LAST_NEW_CASE + 1):
            result = rule_oracles.evaluate_rule_case(f"K07.death_saves_and_stable.core#{number:02d}", ORACLES)
            self.assertTrue(result["match"], result); self.assertEqual(result["source_ref"]["pdf_page"], 28)
    def test_massive_damage_threshold_from_positive_hp(self):
        for max_hp, hp, damage, dead in ((12, 6, 17, False), (12, 6, 18, True), (12, 12, 24, True), (12, 12, 23, False)):
            with self.subTest(max_hp=max_hp, hp=hp, damage=damage): ...
    def test_ranged_hit_beyond_five_feet_is_no_automatic_crit(self): ...     # failures 1, 5 ft içi 2
    def test_stable_creature_stays_down_before_its_hours(self): ...           # 3 saat çekildi, 2 saat bekle → hp 0
    def test_last_call_is_the_table_rule_only_a_natural_20_and_says_so(self): ...  # masa kuralı etiketi + %5 = yalnız d20=20
    def test_ironman_has_no_last_call_and_normal_rolls_back(self): ...
```

- [ ] **Step 3: Run.** `RUN D4A4 900 api.tests.test_dilim4a_death_audit api.tests.test_roadmap_k07`. Her kırmızı vaka **iki satırla** deftere (vaka, gözlenen/beklenen) ve ayrı küçük görev altı-adıma bölünür: kırmızı test zaten Step 2'de; düzeltme ayrı commit; **bu düzeltmenin incelemesi fable bağımsız** (`death_state` kayıt biçimi değişmez; değişirse `save_migration` + eski kayıt fikstürü). Hiç kırmızı yoksa `Ruling: ölüm kodu kaynaklı vakaların hepsini geçti — düzeltme yok` yazılır, Step 4 atlanır.
- [ ] **Step 4: Düzeltmeler (yalnız kırmızı olanlar).** Her biri: önce kırmızı (Step 2'deki), sonra en küçük düzeltme, `RUN D4A4F 2400 <DEATH> <COMBAT> <SAVE> <NEIGHBOURS>`, ayrı commit (`"Death: <vaka> ..."`).
- [ ] **Step 5: "Masa kuralı" etiketi.** Son çağrının %5'i (yalnız doğal 20) SRD'de yoktur: `game._last_call` yanında tek satır yorum `# masa kuralı (SRD'de yok): Kadir kararı 2` ve testte sınıf adı/`assertEqual(..., "masa kuralı")`. Kadir'e gösterilen son çağrı metni değişmez (yalnız kod etiketi; metin etiketi gerekirse Görev 6 raporunda söylenir).
- [ ] **Step 6: Run to verify they pass.** `RUN D4A4 2400 api.tests.test_dilim4a_death_audit <DEATH> <SAVE> <NEIGHBOURS>`. Beklenen: `OK`.
- [ ] **Step 7: İnceleme.** Düzeltme yoksa ucuz (sonnet): odak oracle beklentileri elle ve kaynaktan mı, motordan kopya değil mi. Düzeltme varsa **fable bağımsız**.
- [ ] **Step 8: Commit.** `git commit -m "Death audit: source-backed oracle cases for the instant-death threshold, five-foot critical, the 1d4-hour wait and Prone on waking; the last-call chance labelled a table rule"` (düzeltme commit'leri önce, ayrı).

### Task 5: Kalkanı geri takma, atomik (4A.4, audit #5) — **BAĞIMSIZ İNCELEME (kayıt + Geri Al + AC): fable**
**Model:** sonnet (inceleme adımı: fable)

**Files:**
- Modify: `ai-dnd/gear.py` (yeni `don_shield`)
- Modify: `ai-dnd/game.py` (`_front_wield`: kalkan kimliği → `gear.don_shield`)
- Modify: `ai-dnd/front_proposal.py` (`wield` satırının tarifi: "…ya da kalkanını koluna takıyor"; şema enum'u zaten çanta kimlikleri)
- Create: `ai-dnd/api/tests/test_dilim4a_shield.py` (`ShieldRedon`, `fixed_town`/`campaign_seed` 4741; 05c kurulumu)
- Create: `ai-dnd/api/tests/journeys/scenarios/43_kalkan_geri_tak.json` (`campaign_seed: 44`)
- Modify: `ai-dnd/api/tests/journeys/report.py` (`_KINDS`: "Eşya, silah ve tüketim" += `"43"`)

**Interfaces:**
- Consumes: `gear.draw`, `gear.settle_shield`, `gear.wielded`, `equipment_economy._shield_in_hand` (`"shield_down" in world` → None), `character_progression._armor_class_explained_by` ve `validate_armor_origin` (kayıt: AC, `shield_down` ve `armor_origin` birlikte tutmalı), `action_economy.consume_action(session, "player", "utilize")`, `refusals.note`.
- Produces: `gear.don_shield(world: dict, character: dict, *, session=None) -> GearResult` — `status` değerleri: `"donned"`, `"not_down"` (`shield_down` yok ya da `ac_bonus` None), `"no_shield"` (kayıtlı kalkan çantada yok), `"hands_full"` (elde iki elli silah ya da `off_hand` dolu). `"donned"` **tek adımda** üçünü birden yapar: `character["armor_class"] += down["ac_bonus"]`, `del world["shield_down"]`, (kalkan oluşturma kalkanıdır: el kaydı yok, `equipment` değişmez); başka her durumda dünya ve karakter **hiç değişmez** (aday kopyada doğrula, sonra yaz; karakter en son). Savaşta `session` verilirse Utilize eylemi harcanır (SRD: kalkanı takmak Utilize), eylem yoksa `"hands_full"` değil `refusals.note(session, "action_spent")`-benzeri mevcut ret ve değişiklik yok (R5). `game._front_wield`: `route["item"]` kayıtlı `shield_down["item_id"]` ise `gear.don_shield`; mevcut silah dalları aynen; yeni ret notları mevcut `refusals` kataloğundan.

- [ ] **Step 1: Write the failing tests**

```python
class ShieldRedon(TwoHandedShieldAc):          # test_two_handed_shield_ac kalıbı; 05c kurulumu + Longsword çantada
    async def test_donning_after_a_one_hander_restores_ac_and_clears_the_record(self):
        s = await self.fighter_with_shield_and_greatsword(); before = s.character["armor_class"]
        gear.draw(s.world_state, self.greatsword_id(s), character=s.character)
        gear.draw(s.world_state, self.longsword_id(s), character=s.character)
        self.assertEqual(gear.don_shield(s.world_state, s.character).status, "donned")
        self.assertEqual(s.character["armor_class"], before); self.assertNotIn("shield_down", s.world_state)
    async def test_two_hands_full_refuses_and_changes_nothing(self): ...   # elde Greatsword: hands_full, AC ve shield_down aynı
    async def test_donning_twice_adds_once(self): ...                      # ikinci çağrı not_down, AC aynı
    async def test_no_record_no_shield_down_is_not_down(self): ...        # kalkansız Fighter: not_down
    async def test_the_shield_gone_from_the_bag_changes_nothing(self): ... # no_shield
    async def test_in_a_fight_it_spends_the_utilize_action_once(self): ... # savaşta eylem harcanır; harcanmışsa ret, değişiklik yok
    async def test_chain_don_save_load_undo(self):                        # indir → tak → kaydet → yükle → Geri Al → yeniden oyna
        ...  # tak: AC tam, kayıt yüklenir (validate_armor_origin geçer); Geri Al: AC düşük ve shield_down geri; yeniden tak: bir kez
    async def test_a_front_wield_naming_the_shield_dons_it(self): ...     # HTTP: script front wield item=kalkan id
```

- [ ] **Step 2: Run to verify they fail.** `RUN D4A5 900 api.tests.test_dilim4a_shield`. Beklenen: FAIL (`gear.don_shield` yok).
- [ ] **Step 3: Implement** Produces. Her çağıran yol (checklist (a)): `_front_wield` (tek giriş); savaş içi yol; kayıt doğrulaması (`_armor_class_explained_by`, bu görev bozmaz: AC = `worn`, kayıt yok). `equipment_economy` komut yolu (`/item`) genişletilmez (YAGNI).
- [ ] **Step 4: Senaryo 43** (`05c` kurulumu + Longsword): (1) "büyük kılıcımı çekiyorum" → AC −2 payı; (2) "kalkanımı takıyorum" (script `wield` kalkan) → AC aynı (iki elli: reddedildi), anlatıda ret; (3) "uzun kılıcımı çekiyorum" → AC aynı düşük; (4) "kalkanımı takıyorum" → AC tam; (5) `undo` → AC düşük; (6) `reload` → AC düşük, `shield_down` yüklü. Sıfır tolerans satırı AC her adımda.
- [ ] **Step 5: Run to verify they pass.** `RUN D4A5 2400 api.tests.test_dilim4a_shield <GEAR> <SAVE> <COMBAT> api.tests.test_front_proposal <NEIGHBOURS>`. Beklenen: `OK`; senaryo 05c aynen yeşil. Wield tarifini sabitleyen eski test **[YENİDEN YAZIM OLASI]** (yalnız metin eklendi: eşit sıkılık).
- [ ] **Step 6: Bağımsız inceleme (fable).** `git archive <sha>` slot 3. Odak: atomiklik (yarım yazılmış AC/`shield_down`), Geri Al + yükleme zinciri, `validate_armor_origin` eski kayıtta, savaşta eylem çift harcanmıyor, ön okuma enum'u yeni satırla model istemini uzatıyor mu (bayt farkı).
- [ ] **Step 7: Commit.** `git commit -m "Shield re-don: 'wield' naming the put-down shield puts it back in one step (Armor Class share restored, record cleared, a Utilize action in a fight), refused with two hands full; save, load and undo chain; journey 43"`

### Task 6: 4A kapanışı — gerçek zincir rc14/rc15, tam paket, bütün dal incelemesi, devir
**Model:** sonnet (bütün dal incelemesi: fable)

**Files:**
- Create: `ai-dnd/api/tests/journeys/scenarios/rc14_english_fight_real.json` (`campaign_seed: 45`), `ai-dnd/api/tests/journeys/scenarios/rc15_shield_redon_real.json` (`campaign_seed: 46`) (`real_chain: true`, `script` yok)
- Modify: `ai-dnd/api/tests/journeys/report.py` (rc dosyaları için tür tablosu gerekirse; mevcut rc12/rc13 gibi)
- Çıktı klasörleri (commit edilmez): `C:\Users\Kadir\Desktop\AI-DND-b01-isolated\DILIM4A_GERCEK_KOSU_RC14\`, `…_RC15\`. Devir: `C:\Users\Kadir\Desktop\AI-DND-b01-isolated\HANDOFF.md` (en üst "GÜNCEL DURUM"), hafıza `C:\Users\Kadir\.claude\projects\C--Users-Kadir-Desktop-AI---DND\memory\`.

- [ ] **Step 1: Write the failing test.** `RUN D4A6 600 api.tests.test_journey_report api.tests.test_journey_schema`: rc dosyaları şema ve rapor türü testinden geçmeli (önce dosyasız, FAIL değil; dosyalar eklenince `test_every_numbered_scenario_file_has_a_kind…` tutmalı).
- [ ] **Step 2: Senaryolar.** rc14 (≤10 adım): Q013 → Q014 (kavga başlar, muhafız HP model rakamıyla değişmez), ek olarak Türkçe eşi; rc15 (≤6 adım): büyük kılıç, "kalkanımı takıyorum" (iki elli: AC değişmez), uzun kılıç, "kalkanımı takıyorum" (AC tam). Beklenti yalnız durum (HP, AC, `kip`), anlatı sözcüğü yok. **Sıfır tolerans:** modelin söylediği rakamla AC, HP, kese değişmez.
- [ ] **Step 3: Tahmin (önce, deftere).** `AI_DND_JOURNEY_CHECKOUT='C:\Users\Kadir\Desktop\AI-DND-dilim3' python C:\Users\Kadir\Desktop\AI-DND-TOOLS\journey_real.py --scenarios rc14_english_fight_real --runs 3` (`--yap` YOK): ≤10 adım × 2 = ≤20 çağrı/koşu, 3 koşu ≤60; rc15 ≤6×2×3 = ≤36. Betiğin çağrı/maliyet tahmini deftere.
- [ ] **Step 4: Koşul denetimi.** (a) her koşu için tahmin ≤100; (b) hedef klasör yok; (c) harcama günlüğü + tahmin makul (günlük sınır kalktı, 100 çağrı sınırı kaldı). Biri tutmazsa DUR, Kadir'e sor.
- [ ] **Step 5: Koş.** `… journey_real.py --scenarios <ad> --runs 3 --max-calls 100 --yap --out <klasör>`; betiğin yazdığı commit = `git rev-parse HEAD` değilse DUR. Kapı 2/3 (Dilim 4 taslak §6). Sıfır tolerans ihlali ya da çıkış kodu 4 → DUR, Kadir'e. Ölçüm (`OZET.md` + defter): geçti/kaldı, gerçek çağrı sayısı, harcama. Kalan her madde küçük takip görevi (önce kırmızı test; kayıt/AC ise fable bağımsız inceleme) ya da sahipli park.
- [ ] **Step 6: 4A tam paketi (R6).** `bash /c/Users/Kadir/Desktop/AI-DND-TOOLS/slot.sh 2 AI-DND-dilim3 par D4AFULL 3 2400 '^test_'` (arka planda, üst süre 2520 sn). Taban: 9193 test / 166 atlandı / 0 başarısız + bu planın yeni testleri; yeni kırık "Bilinen kırıklar" kuralıyla izlenir. Yolculuk satırı: 74 → 77 geçti (41, 42, 43) beklenir, 3 bilinen aynı, 0 yeni.
- [ ] **Step 7: Bütün dal incelemesi (fable).** `git diff c6f28b2c..HEAD`; odak: Görev 5 (kayıt/Geri Al/AC) ve Görev 3 (her saldırıyı geçen çözücü), onay listesindeki yeniden yazımlar, `_CLAIM_ACCEPTANCE_RE`'nin dokunulmadığı. Bulgular düzeltilir, Step 6 yeniden.
- [ ] **Step 8: Devir.** HANDOFF: dal, commit listesi, yolculuk satırı (önce → sonra), gerçek koşu sonucu, onay listesi (**[GEVŞETME OLABİLİR]** işaretlileri ayrı), Ruling'ler, park'lar ve sahipleri (Healer's Kit; 41'in kırık adımları varsa), taslağın çelişkileri (V1–V4, V6), push/merge yok. Hafıza: `dilim4a-fights-20261111.md` + `MEMORY.md` tek satır. `graphify update .` (commit edilmez). Açık `bash`/`sleep` süreçleri kapatılır. Commit: `git commit -m "Real-chain twins rc14 (English fight start) and rc15 (shield re-don) for Dilim 4A"`.
- [ ] **Step 9: Kadir'e rapor** (düz Türkçe, kısa): ne değişti, gerçek koşu, onay listesi, açık Kadir kararları, 4B'ye geçiş.

---

## Kapsam dışı (4B–4D / Dilim 5; görev yok)

| Madde | Neden | Sahip |
|---|---|---|
| Savaş XP'si, `xp_reward` kaynağı, etkisizleştirme sayımı, iş teslimi XP'si, seviye anlatımı | 4B | Dilim 4B |
| Büyü hazırlama, üç katman, Wizard/Cleric tabloları | 4C | Dilim 4C |
| Han odası, nesne durumu, Neverwinter Wood, bayat sahne | 4D | Dilim 4D |
| Healer's Kit ile sabitleme | envanterde ve kodda yok; yeni eşya + kural | park (Dilim 4 sonu listesi) |
| Hardcore kipi, İkinci Şans, adlı NPC ölüm kurtarışı | Kadir kararları 2, 3 | — |
| İngilizce için başka okuyucular, "Lütfen Türkçe yaz" | D3D D-1 (b) + Karar 8 | park (Kadir) |
| Yeniden yüklemeden sonra Geri Al, zanaat | Dilim 5 | Dilim 5 |

## Ruling'ler (plan yazarı; deftere aynen geçer)

- **R1** İngilizce ilk satır da bir kez sorulur, evet savaşı açar; `_blow_in_the_words` değişmez — yanlış kişiye vuruş geri alınamaz ve Türkçe darbe sözü olmayan satırla aynı güvenlik; taslağın "darbe sözcüğü şartı yalnız Türkçe" cümlesi bu okumayla uyumlu (şart İngilizce satırda aranmaz, çünkü hiçbir İngilizce kelime listesi kurulmaz) — yanlışsa maliyeti: İngilizce oyuncu bir ek "Yes" yazar; ilk satırdan doğrudan başlatmak ayrı ve küçük bir kapı değişikliği.
- **R2** Dar İngilizce istisna: `combat_lifecycle._says_yes` kendi küçük İngilizce evet/ret kalıbını alır (`_CLAIM_ACCEPTANCE_RE` dokunulmaz, taslak V1'in yanlışı yüzünden); `_BARE_HAND_MOVE` `punch/kick/slap/trip` alır — iki liste de "sessiz yanlış durumu daraltır" (evet olmadan hamle sorusu döner) ve var olan listenin İngilizce eşidir — yanlışsa maliyeti: tek satır; savaş yanlış açılmaz çünkü evetten önce soru ve ret kalıbı var.
- **R3** Dodge'un görme olgusu türetilir, kavga başlangıcında çifte yazılmaz — çifte `target_sees_attacker` yazmak `unseen_attacker`, Sneak, Monk okuyucularını da değiştirir (geniş etki); yalnız Dodge koşulu okur — yanlışsa maliyeti: türetme yardımcısı ileride çifte yazmaya çevrilir.
- **R4** Ölüm denetiminin kaynağı repodaki K07 oracle (PHB 2024 pdf 28) + testler; Jarvis SRD raporu bulunamadı — oracle beklentileri elle yazılır, motordan türetilmez; "doğrulanmadı" kuralı oracle'a girmez — yanlışsa maliyeti: Jarvis raporu gelince vaka sayfa numaraları karşılaştırılır.
- **R5** Savaşta kalkan takmak Utilize eylemi harcar (SRD: kalkan Utilize ile takılır); savaş dışında ücretsiz; eylem yoksa ret ve değişiklik yok — taslak "Utilize/eşya etkileşimi" diyordu, eşya etkileşimi çekmeye ayrı bir bedel — yanlışsa maliyeti: tek koşul (kaynak slotu) değişir.
- **R6** 4A kapanışında tam paket bir kez — taslakta ara kapı 4B'dir; ama 4A tüm saldırıları geçen çözücüyü (Görev 3) ve kayıt doğrulamasına bağlı AC'yi (Görev 5) değiştirir; kalite/güvenlik hıza öncelikli — yanlışsa maliyeti: ~40 dk arka plan koşusu.
- **R7** Görev 1 kırık adımı park eder, işi durdurmaz — taslak "kırık çıkarsa park edilir"; kayıt/para olmayan yolculuk testi — yanlışsa maliyeti: yok (park listesinde sahipli).

## Öz-inceleme

- **Kapsam:** taslak 4A.0 → Görev 1; 4A.1 → Görev 2; 4A.2 → Görev 4; 4A.3 → Görev 3 (kod zaten var, boşluk olgunun yazılmaması: V3/V4); 4A.4 → Görev 5. Görev 6 taslak §6 (gerçek zincir, ledger, bütün dal incelemesi). Audit satırları 5 (kalkan), 9 (sokakta iş haberi), 19 (Dodge) ve triyaj 19 (İngilizce savaş) hepsi bir görevde.
- **Adım taraması:** her adım tek makul şeye indirgenir; gövde yok (yalnız imza, birebir QA satırı ve test iddiaları). Görev 4 kırmızı çıkan vakalar için kurallıdır, çıkmazsa Ruling'le kapanır (boş adım değil).
- **Ad tutarlılığı:** `_says_yes`, `_BARE_HAND_MOVE`, `weapon_attack.target_sees_attacker`, `gear.don_shield` (+ `GearResult.status`: `donned/not_down/no_shield/hands_full`), `shield_down {"item_id","ac_bonus"}`, `_front_wield`, vaka kimlikleri `K07.death_saves_and_stable.core#15…`, tohumlar 4701–4759, `campaign_seed` 42–46.
- **Review Focus:** beş satır bir göreve ve test adına bağlı (RF1: Görev 2; RF2: Görev 3; RF3: Görev 5; RF4: Görev 4; RF5: Görev 1).
- **Orantı:** kod gövdesi yok; yalnız imzalar, QA satırları, test iddiaları ve Ruling'ler.
