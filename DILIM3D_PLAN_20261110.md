# Dilim 3d — 164 turluk QA raporunun hâlâ kırık maddeleri Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking. Her implementer istemine `docs/agents/implementer-preamble.md` konur ve kullanılacak Superpowers becerileri (test-driven-development, systematic-debugging, verification-before-completion; inceleme adımlarında requesting-code-review) adıyla yazılır.

## KARARLAR (Kadir, 2026-11-10)

- **D-1 = (b) yalnız kısmi eşlik.** İngilizce yalnız durumun sessizce yanlış gittiği yerde okunur: süreler ("eight hours", "one hour"; "16 saat" iki kez söylenince bir kez sayılır), İngilizce para sözcükleri, adı söylenen beceri (Athletics), İngilizce ad sorusu, İngilizce "yes". Başka hiçbir yere "Lütfen Türkçe yaz" uyarısı **eklenmez** (Kapsam dışı/park).
- **İnceleme:** para/kayıt/Geri Al görevleri (çift sayılan süre, İngilizce süre/dinlenme, yürü-sonra-satırın-geri-kalanı, eşlik/eve dönüş; ayrıca para sözcükleri) bağımsız inceleme + en güçlü model. Küçük metin/görüntü maddeleri **tek görev, tek diff**.
- **Büyü, savaş başlatma, XP, ölüm, Neverwinter Ormanı yolu, kitabın yeri (nesne durumu), görevlerin kabul gerektirmesi** Dilim 4/park: aşağıda "Kapsam dışı", görev yok.
- **Son görev** gerçek oyun kontrolüdür (önce tahmin, ≤100 çağrı, gün toplamı <3 USD) + devir.

---

**Goal:** QA raporunun (Eryndor, 164 tur) hâlâ kırık maddeleri giderilir: aynı süre iki kez sayılmaz; İngilizce süre, uyku/dinlenme, para, "yes", ad sorusu ve adı verilen beceri Türkçesiyle aynı durumu üretir; yürüyüşten sonra satırın geri kalanı varılan yerde yapılır; model satırda adı geçmeyen yere yürütemez; rahip istenmeden eşlik etmez ve eşlik eden eve döner; küçük metin/görüntü hataları (İngilizce özellik metni, bayat açılış sahnesi, "adım yok", eski dükkân satırı, günlükte dükkân yok) düzelir; kişi başka yerdeki birini "şurada oturuyor" diye gösteremez; Söyle kipinde adı verilen kişi duyar.

**Architecture:** Her düzeltme var olan tek sahibinde yapılır (yeni okuyucu modülü yok): `campaign_time.requested_duration` (süre), `timed_gameplay` (uyku/bekleme/dinlenme işaretleri), `front_proposal` (para), `content/world/town_threads.json` `offer_answers` (evet/hayır verisi), `game._the_rest_of_the_line` (satırın geri kalanı), `grounded_action._decide_listed_walk` / `_escort_with` (yürüyüş hedefi, eşlik), `npc_statements` (eşlik dönüşü; `campaign_time.advance` içinden). Model önerir, Python doğrular: hiçbir düzeltme model çağrısı eklemez.

**Tech Stack:** Python 3 `unittest` (`IsolatedAsyncioTestCase`; pytest değil), FastAPI + httpx `ASGITransport`, yolculuk düzeneği (`ai-dnd/api/tests/journeys`), `AI-DND-TOOLS/slot.sh`, gerçek zincir `AI-DND-TOOLS/journey_real.py`.

**Spec:** `C:\Users\Kadir\Desktop\AI-DND-dilim3\.superpowers\sdd\DILIM3D_triage.md` (tablo, düzeltme taslakları, önerilen sıra) + yukarıdaki KARARLAR. Kanıt: `C:\Users\Kadir\Desktop\UNWRITTEN_ERYNDOR_TUM_TURLAR_QA_AI_RAPORU_20261110.md` (`### Kayıt #NNN`). Testlerdeki oyuncu satırları bu kayıtlardan **birebir** alınmıştır (oyuncunun kendi satırı; oyun içeriği değil).

## Kodda doğrulanan varsayımlar (2026-11-10, `AI-DND-dilim3` 7c1de2b0)

Önce `graphify query`, sonra yalnız bulunan satırlar okundu. Yürütücü işlev adıyla arar (satır numarası yok).

| # | Varsayım | Sonuç | Kanıt (işlev adı) | Plana etkisi |
|---|---|---|---|---|
| V1 | Süre okuyucu her eşleşmeyi toplar | DOĞRU | `campaign_time.requested_duration`: `re.findall` + `total +=`; hata `ValueError` | Görev 1: aynı (miktar, birim) çifti bir kez; farklı miktar → `DurationConflict(ValueError)`. |
| V2 | `requested_duration` çok yerden çağrılır | DOĞRU | `timed_gameplay.pass_time`/`names_a_stretch` `ValueError` yakalar; `resolve_input`, `game` (4 yer), `world_threads` yakalamaz | Görev 1 her çağıranı yeni istisnaya karşı denetler (Step 1). |
| V3 | Uyku/bekleme işaretleri yalnız Türkçe | DOĞRU | `timed_gameplay._SLEEPING`, `input_route_markers` (`wait`), `_rest_if_said` (`"dinlen"`), `_NO_REST_ONLY` | Görev 2. |
| V4 | Para okuyucu iki cümlecikteki aynı tutarı toplar | DOĞRU (kod okuması) | `front_proposal._coin_said` bütün para cümleciklerinin sözcüklerini toplar; #022'de "5 silver" + "five silver" = 100 bakır olurdu | Görev 3 aynı çifti bir kez sayar (Türkçe dahil). |
| V5 | İş teklifine cevap bir veri listesinden okunur | DOĞRU | `world_threads.read_answer` ← `answer_table()` ← `content/world/town_threads.json` `offer_answers` + `offer_answers.json` | Görev 3 İngilizce "yes/no" veriye eklenir; kod listesi yok. `game._CLAIM_ACCEPTANCE_RE` (NPC sözü + savaş evet'i) **dokunulmaz** (savaş Dilim 4). |
| V6 | Yürüyüş sonrası satırın geri kalanı düşer | DOĞRU | `game._the_rest_of_the_line`: `location != place_before` → `return result`; sabitleyen test `test_front_voice.ALineWithTwoPartsDoesBoth.test_a_walk_leaves_the_question_with_the_one_left_behind` (yalnız "anlatı boş değil" iddia eder) | Görev 4 yeniden yazar, onay listesine. |
| V7 | Listelenen yer satırla karşılaştırılmaz | DOĞRU | `grounded_action._decide_listed_walk`: `candidates` içinde id bulunca yürür | Görev 5. |
| V8 | Varışsız rota ipucu çıkmaz sokak | DOĞRU | `timed_gameplay` `start_travel` yolu: "Oraya giden yolu bilmiyorsun; kapıdaki kimseye de sormadan yola düşülmez." (hiçbir test sabitlemiyor) | Görev 5. |
| V9 | Hedefsiz `show` sözü her yürüyüşe katılır | DOĞRU | `grounded_action._escort_with`: `matches = commitment is not None or not destination`; dönüş kodu yok | Görev 6. |
| V10 | Açılış metni hep gösterilir | DOĞRU | `living_world.public_scene_projection` `"opening"`; açılış `turn 0`'da yazılır, kayıtta vakit yok | Görev 7b: saat yalnız `campaign_time` ile karşılaştırılır, yeni alan yok. |
| V11 | Adı verilen beceri okunmaz | DOĞRU | `game.deterministic_check_for_action` Türkçe kalıplar; `api.dnd_2024_rules.SKILL_DEFINITIONS` (`"Athletics": {"name_tr": "Atletizm"}`) | Görev 7c. |
| V12 | Ad sorusu Türkçe | DOĞRU | `local_dialogue.personal_question_kind` → `"npc_identity"` | Görev 7d. |
| V13 | Eski dükkân satırı sayaca bakmaz | DOĞRU | `game` dükkân sorusu dalı: "`{names}` burada, ama şu anda açık bir tezgâhı yok."; `shop_trade.counter(world)["status"]` | Görev 7e. |
| V14 | Günlük dükkânları yalnız `world["shops"]` | DOĞRU | `api/serializers.py` `"shops"` (`_SHOP_FIELDS` = id, name, description, location, tags, shopkeeper_id); UI `section-journal-shops` yalnız gösterir | Görev 7f: aynı alanlarla sayaç satırı; OpenAPI değişmez. |
| V15 | Yeni yolculuk numaraları | DOĞRU | 3B 38'i alıyor | Bu plan: 39, 40, `rc13_dilim3d_real`. |

## Global Constraints

- **Başlama koşulu:** DILIM3B ve DILIM3C aynı worktree'de önce biter (tek yazıcı). Görev 1 Step 0, iki ledger'ın son görevinin kapandığını ve `git status --short`'ta izlenen dosyalarda yarım iş olmadığını denetler; tutmazsa DURUR.
- **Çalışma kopyası ve dal:** `C:\Users\Kadir\Desktop\AI-DND-dilim3`, dal `task/dilim3-world-behaviours-20261109` (3C'nin bıraktığı uç). Başka worktree'ye yazılmaz. Push/merge yok (yalnız Kadir'in onayıyla). Commit mesajında atıf satırı yok.
- **Defter (ledger):** `C:\Users\Kadir\Desktop\AI-DND-dilim3\.superpowers\sdd\DILIM3D_PLAN_20261110\progress.md` (commit edilmez). Her görev: süre, düzeltme turu sayısı, `Ruling: <karar> — <neden> — <yanlışsa maliyeti>`, park'lar (sahipli), yeniden yazılan testler.
- **Test komutu:** `RUN <ETİKET> <SN> <modüller>` = `cd /c/Users/Kadir/Desktop/AI-DND-dilim3 && bash /c/Users/Kadir/Desktop/AI-DND-TOOLS/slot.sh 2 AI-DND-dilim3 test <ETİKET> <SN> <noktalı modüller>`. Yuva 2 doluysa 3 (çakışan inceleme slot 3'te `git archive <sha>` kopyasıyla). Bekleme döngülerinin üst süresi `<SN>` + 120 sn; test bitince kapatılır.
- **Komşu set (atlanamaz, her görevin her koşusunda):** `NEIGHBOURS` = `api.tests.test_journey_runner api.tests.test_journey_report api.tests.test_journey_schema api.tests.test_journeys`.
- **Takımlar:** `TIME` = `api.tests.test_campaign_time api.tests.test_campaign_time_edges api.tests.test_rest_failure_safety api.tests.test_roadmap_k07_rest_spacing api.tests.test_talk_mode`; `MONEY` = `api.tests.test_front_money api.tests.test_coin_writers api.tests.test_coin_never_works api.tests.test_money_routes api.tests.test_money_owner api.tests.test_economic_offer api.tests.test_front_tip_pipeline api.tests.test_world_threads api.tests.test_dialogue_quest_offer`; `TALK` = `api.tests.test_talk_mode api.tests.test_talk_mode_writers api.tests.test_dialogue_commitments api.tests.test_dialogue_place_commit api.tests.test_front_voice api.tests.test_compound_line`; `PLACE` ve `SAVE` 3B planındaki gibi (`PLACE` = `test_local_place_travel test_lr00_p3_local_place test_npc_scene_places test_place_consistency test_house_door test_front_proposal test_narration_form test_world_reactions`; `SAVE` = `test_persistence_idempotency test_lr00_p7_undo test_dilim0_undo_text test_campaign_persistence test_stage10b_model_boundary`, hepsi `api.tests.` önekli).
- `slot.sh` `ai-dnd content lib artifacts` altını stage eder: commit'ten önce `git status --short`, görev dışı her şey `git restore --staged <yol>`; yalnız Files listesindeki dosyalar `git add`.
- **Kod okuma:** önce `cd C:/Users/Kadir/Desktop/AI-DND-dilim3 && graphify query "<soru>"` (ya da `graphify explain "<ad>"`, `graphify path "<A>" "<B>"`); ham dosya yalnız grafiğin ya da önceki okumanın gösterdiği satırlar için. Bu kural her alt ajan isteminde yazılı olur. Grafik JSON içeriği (`town_threads.json`) görmez: oradaki iş için dosya doğrudan okunur.
- **Sabit kasaba:** kampanya başlatan her yeni test `api/tests/town_seed.py` → `fixed_town(self, <tohum>)` (her yaratımda tohum +1); yolculukta `setup.campaign_seed`. Bu planın tohumları (2026-11-10 `grep` ile kullanılmadığı doğrulandı; 45xx aralığı boş): Görev 1 **4501**–4509, Görev 2 **4511**–4519, Görev 3 **4521**–4529, Görev 4 **4531**–4539, Görev 5 **4541**–4549, Görev 6 **4551**–4559, Görev 7 **4561**–4569, Görev 8 **4571**–4579, Görev 9 **4581**–4589; yolculuk 39 `campaign_seed: 39`, 40 `campaign_seed: 40`, rc13 `campaign_seed: 41`. Bir sınıf 9'dan çok kampanya yaratıyorsa sonraki boş onluğu alır ve deftere yazar.
- **İngilizce kapsamı (D-1 b):** yalnız Görev 2 (süre, uyku/bekleme/dinlenme), Görev 3 (para, evet/hayır), Görev 7c (beceri adı), Görev 7d (ad sorusu). Başka okuyucuya İngilizce eklenmez; eklemek isteyen implementer durmaz, parka yazar.
- **Kelime listeleri:** eklenen her liste ya var olan bir listenin İngilizce eşidir ya da bir Ruling'le gerekçelidir; liste yalnız **sessiz yanlış durumu daraltır** (yeni bir şeyi yasaklamak için değil). Reddetmek yerine onarılır.
- **Model çağrısı:** hiçbir görev yeni çağrı eklemez; tur başına ≤2 (`MAX_MODEL_CALLS_PER_TURN`). Gerçek model yalnız Görev 11'de. Anahtar dosyaları (`C:\Users\Kadir\.aidnd-*-key`) okunmaz, yazdırılmaz.
- **Eski testlerin yeniden yazımı:** yalnız eşit sıkılıkta; her biri deftere (dosya, eski/yeni ad, eski/yeni beklenti, gerekçe) ve onay listesine. Sınırı yeniden tanımlayan her değişiklik **[GEVŞETME OLABİLİR]**; işaretsiz gevşetme/atlama/silme işi durdurur. Plandaki olasılıklar **[YENİDEN YAZIM OLASI]** ile işaretli.
- **Yolculuk satırı:** her görevde "0 yeni kırık"; Görev 1 Step 0 temel çizgisi tabandır.
- **Bilinen kırıklar:** hedefli koşu başka yerde kırık gösterirse köken commit'e kadar izlenir; flake ise tohum sabitlenir; köken yoksa "kökeni bilinmiyor" deftere.
- **Çakışan inceleme (hız kuralı 1):** yalnız dosya listeleri çakışmayan ve çıktı tüketmeyen çiftlerde: Görev 3 incelemesi ‖ Görev 4 implementer'ı; Görev 7 incelemesi ‖ Görev 8 implementer'ı; Görev 8 incelemesi ‖ Görev 9 implementer'ı (Görev 9 `game._front_step`, Görev 8 `quest_log`/`npc_speech_boundary` — çakışırsa sıralı). Diğer bütün görevler sıralı (Görev 1–2 aynı dosyalar; 5–6 `grounded_action.py`).

## Review Focus

1. **İngilizce eklemesi bugün çalışan Türkçe satırı bozar ya da İngilizce cümle içi sözcük süre sanılır** ("a second time" = 1 saniye bekleme; "on saat" Türkçe 10 iken İngilizce "on"). Beklenen: Türkçe sonuçlar aynen; `a/an` yalnız dakika/saat/gün/hafta önünde. Testi: Görev 2 `test_english_words_that_are_not_durations` ve `test_turkish_durations_unchanged`.
2. **Aynı tutar bir satırda iki kez geçince para iki kez çıkar** (#022 "accept the room for 5 silver… hand… five silver pieces"). Beklenen: kese tam 50 bakır azalır, bir kez. Testi: Görev 3 `test_the_same_sum_named_twice_is_paid_once` ve API `test_022_pays_the_room_once`; Görev 4 `test_walk_then_pay_moves_coin_once`.
3. **İngilizce olumsuz uyku/ödeme durumu değiştirir** ("I wait two hours without sleeping" uzun dinlenme yazar; "I will not hand over any silver" para çıkarır). Beklenen: dinlenme yok / 0 bakır. Testi: Görev 2 `test_english_rest_only_no`, Görev 3 `test_english_no_hands_nothing`.
4. **Yürüyüş koruması doğru yürüyüşü engeller** (kısa/genel adlı yer, tür adıyla ya da sakininin adıyla söylenen yer, İngilizce "walk to <ad>"). Beklenen: bu satırlar bugünkü gibi yürür. Testi: Görev 5 `test_named_walks_still_walk` (alt testler).
5. **Eşlik eden NPC dönüşü kayıt/Geri Al/savaşla bozulur** (yeniden yüklemeden sonra dönmez; Geri Al sonrası alan kalır; savaş sırasında ışınlanır). Beklenen: yüklemeden sonra da 30 dk'da döner; Geri Al ikisini birlikte siler; savaşta dönmez. Testi: Görev 6 `test_return_survives_reload`, `test_undo_takes_the_escort_back_whole`, `test_no_return_during_combat`.

---

### Task 1: Saat — aynı süre iki kez söylenince bir kez (#3, #167) + #166 dinlenme satırı — **BAĞIMSIZ İNCELEME**
**Model:** standard (inceleme adımı: most capable)

**Files:**
- Modify: `ai-dnd/campaign_time.py` (`requested_duration`; yeni `DurationConflict`, `DURATION_CONFLICT`)
- Modify: `ai-dnd/timed_gameplay.py` (`pass_time`, `resolve_input`: çatışmada açıklama sonucu)
- Modify (yalnız Step 1 gerektirirse): `requested_duration`'ı yakalamadan çağıran yerler (`game.py`, `world_threads.py`)
- Test: `ai-dnd/api/tests/test_campaign_time.py` (yeni sınıf `DurationSaidTwice`), `ai-dnd/api/tests/test_dilim3d_clock.py` (yeni; `DurationSaidTwiceTurn` 4501)

**Interfaces:**
- Produces:
  - `campaign_time.requested_duration(text) -> int | None` — imza aynı. Kural: eşleşen `(miktar, birim)` çiftleri **kümelenir**; aynı çift birden çok kez → bir kez; aynı birime iki farklı miktar → `raise DurationConflict(DURATION_CONFLICT)`; farklı birimler toplanır ("2 saat 30 dakika").
  - `class campaign_time.DurationConflict(ValueError)`; `campaign_time.DURATION_CONFLICT = "Aynı satırda iki farklı süre söyledin; tek bir süre yaz."` (birebir).
  - `timed_gameplay.pass_time` ve `resolve_input`: `DurationConflict` → `_result("wait", str(exc), status="clarification", success=False)`; saat, dinlenme, kayıt değişmez. `ValueError`'ın öteki yakalayıcıları aynen.
- Görev 2 bu kuralları aynen İngilizce sözcüklere uygular.

- [ ] **Step 0: Başlama koşulu + temel çizgi.** 3B/3C ledger'ları kapalı mı, `git status --short` temiz mi; `git log --oneline -1` deftere. `RUN D3D0 2400 <TIME> <PLACE> <SAVE> <NEIGHBOURS>`; yolculuk satırı ve kırılanlar deftere (bütün görevlerin tabanı).
- [ ] **Step 1: Çağıran envanteri.** `graphify query "callers of requested_duration"`; her çağıran için deftere: `ValueError` yakalıyor mu, yakalamıyorsa çatışma satırında ne olur (HTTP 4xx/500 mü). Yakalamayan ve oyuncu satırını okuyan yer çatışmayı açıklamaya çevirmeli ya da `None` gibi davranmalı; seçim `Ruling` olarak deftere.
- [ ] **Step 2: Write the failing tests**

```python
# test_campaign_time.py
Q167 = ("Hanın salonunda güvenli bir köşede 16 saat geçiriyorum; gecenin geri kalanında uyuyor, "
        "sabah kitaplarımla ilgileniyorum. 16 saat zaman ilerlesin.")          # QA #167, birebir

class DurationSaidTwice(unittest.TestCase):
    def test_167_counts_sixteen_hours_once(self):
        self.assertEqual(campaign_time.requested_duration(Q167), 16 * 3600)
    def test_different_units_still_add(self):
        self.assertEqual(campaign_time.requested_duration("2 saat 30 dakika bekliyorum"), 9000)
    def test_the_same_pair_in_words_and_digits_once(self):
        self.assertEqual(campaign_time.requested_duration("bir saat bekliyorum, evet 1 saat"), 3600)
    def test_two_amounts_of_one_unit_ask(self):
        with self.assertRaises(campaign_time.DurationConflict) as caught:
            campaign_time.requested_duration("2 saat bekliyorum, yok 3 saat")
        self.assertEqual(str(caught.exception), campaign_time.DURATION_CONFLICT)
        self.assertIsInstance(caught.exception, ValueError)

# test_dilim3d_clock.py — fixtures.CampaignApiTests kalıbı; fixed_town(self, 4501)
class DurationSaidTwiceTurn(unittest.IsolatedAsyncioTestCase):
    async def test_167_turn_moves_the_clock_sixteen_hours(self):
        before = self.elapsed()
        reply = await self.turn(Q167)
        self.assertEqual(reply.status_code, 200)
        self.assertEqual(self.elapsed() - before, 16 * 3600)
        self.assertNotIn("32 saat", reply.json()["narration"])
    async def test_undo_takes_the_sixteen_hours_back(self):
        before = self.snapshot()                         # world_state, messages
        await self.turn(Q167); await self.undo()
        self.assertEqual(self.snapshot(), before)
    async def test_a_conflict_moves_nothing_and_asks(self):
        before = self.snapshot()
        reply = await self.turn("2 saat bekliyorum, yok 3 saat")
        self.assertEqual(reply.status_code, 200)
        self.assertIn(campaign_time.DURATION_CONFLICT, reply.json()["narration"])
        self.assertEqual(self.elapsed(), before["world_state"]["campaign_time"]["elapsed_seconds"])
    async def test_166_a_second_long_rest_too_soon_says_so(self):
        await self.turn("8 saat uyuyorum. Uzun dinlenme yapıyorum.")          # QA #028, birebir
        reply = await self.turn("sekiz saat uyuyarak uzun dinlenme yapıyorum.")  # QA #166'nın uyku cümleciği
        self.assertIn("Daha yeni dinlenmiştin", reply.json()["narration"])
        self.assertNotEqual(reply.json()["narration"].strip(), "8 saat geçiyor.")
```

- [ ] **Step 3: Run to verify they fail.** `RUN D3D1 900 api.tests.test_campaign_time api.tests.test_dilim3d_clock`. Beklenen: FAIL (`32 saat`, `DurationConflict` yok). `test_166_…` geçerse: #166 bugün düzelmiş sayılır, deftere `Ruling: #166 kırmızı değil — gerçek zincirde (Görev 11) tam satırla yeniden bakılır`. Kırmızıysa `superpowers:systematic-debugging` ile hangi sahibin ("wait" mi, grounded oda yolu mu) "8 saat geçiyor"u yazdığı bulunur, düzeltme aynı görevde.
- [ ] **Step 4: Implement** Produces + Step 1 Ruling'leri.
- [ ] **Step 5: Run to verify they pass.** `RUN D3D1 2400 api.tests.test_campaign_time api.tests.test_dilim3d_clock <TIME> <SAVE> <NEIGHBOURS>`. Beklenen: `OK`; yolculuk satırı temel çizgiyle aynı. Toplamı sabitleyen eski test kırılırsa **[YENİDEN YAZIM OLASI]**.
- [ ] **Step 6: Bağımsız inceleme (most capable).** Görevin diff'i, `git archive <sha>` yuva 3. Odak: her çağıran (Step 1 tablosu), Geri Al, dinlenme 16 saat aralığı, tekrar (`action_id`) güvenliği.
- [ ] **Step 7: Commit.** `git commit -m "Clock: a length said twice in one line counts once ('16 saat ... 16 saat' is 16 hours, not 32); two different lengths of one unit ask instead of adding"`

### Task 2: İngilizce süre, uyku, bekleme, dinlenme (#4: #027, #084, #104) — **BAĞIMSIZ İNCELEME**
**Model:** standard (inceleme adımı: most capable)

**Files:**
- Modify: `ai-dnd/campaign_time.py` (`requested_duration` İngilizce sayı/birim)
- Modify: `ai-dnd/timed_gameplay.py` (`_SLEEPING`, `input_route_markers` bekleme işareti, `_rest_if_said` dinlenme işareti, `_NO_REST_ONLY`/`_SAID_NO` İngilizce "without" biçimleri)
- Test: `ai-dnd/api/tests/test_campaign_time.py` (sınıf `EnglishDurations`), `ai-dnd/api/tests/test_dilim3d_clock.py` (sınıf `EnglishClockParity` 4511)

**Interfaces:**
- Consumes: Görev 1 çift kuralı ve `DurationConflict`.
- Produces:
  - `requested_duration` İngilizce: sayılar `one…twelve`, `half` (=0.5), `a`/`an` (=1, **yalnız** `minute|hour|day|week` önünde); isteğe bağlı dolgu `full|whole` sayı ile birim arasında; birimler `second(s)`, `minute(s)`, `hour(s)`, `day(s)`, `week(s)`; "half an hour" = 1800. Türkçe ile aynı çift kuralı.
  - `_SLEEPING` += `\bsleep(?:s|ing)?\b`; bekleme işareti += `\bwait(?:s|ing)?\b`; dinlenme işareti (bugünkü `"dinlen" in normalized` ile eş) += `\brest(?:s|ing)?\b` (ör. "long rest"). Yalnız-dinlenmeye-hayır += `without (?:sleeping|resting)`.

- [ ] **Step 1: Write the failing tests**

```python
Q027 = "I sleep for eight hours and take a long rest here in the inn."                     # QA #027
Q028 = "8 saat uyuyorum. Uzun dinlenme yapıyorum."                                          # QA #028
Q084 = "I take one hour to rest, eat and carefully review my notes in a quiet corner of the workshop."  # QA #084
Q104 = "I wait one full hour here, from 04:00 to 05:00, calmly observing the street without doing anything else."  # QA #104
Q105 = "Tam bir saat bekliyorum, başka hiçbir şey yapmıyorum."                              # QA #105

class EnglishDurations(unittest.TestCase):
    def test_qa_lines(self):
        for line, seconds in ((Q027, 8 * 3600), (Q084, 3600), (Q104, 3600), ("I wait half an hour", 1800),
                              ("I wait an hour", 3600), ("I wait 2 hours", 7200)):
            with self.subTest(line=line):
                self.assertEqual(campaign_time.requested_duration(line), seconds)
    def test_english_words_that_are_not_durations(self):
        for line in ("I knock a second time", "I put the book on the shelf", "one of the guards"):
            with self.subTest(line=line):
                self.assertIsNone(campaign_time.requested_duration(line))
    def test_turkish_durations_unchanged(self):
        for line, seconds in (("on saat bekliyorum", 36000), ("yarım saat", 1800), (Q105, 3600), (Q028, 8 * 3600)):
            with self.subTest(line=line):
                self.assertEqual(campaign_time.requested_duration(line), seconds)
    def test_english_pair_said_twice_once(self):
        self.assertEqual(campaign_time.requested_duration("I wait one hour, yes 1 hour"), 3600)

class EnglishClockParity(unittest.IsolatedAsyncioTestCase):     # fixed_town(self, 4511), her çift için yeni kampanya
    PAIRS = ((Q027, Q028), (Q104, Q105), (Q084, "Bir saat dinleniyorum."),
             ("I wait two hours without sleeping", "uyumadan iki saat bekliyorum"))
    async def test_english_line_gives_the_turkish_lines_clock_and_rest(self):
        for english, turkish in self.PAIRS:
            with self.subTest(english=english):
                en = await self.outcome(english)        # (elapsed delta, turn_outcome["action"], long rest recorded?)
                tr = await self.outcome(turkish)
                self.assertEqual(en, tr)
                self.assertNotIn("Yarım saat geçiyor", en.narration)
    async def test_027_takes_the_long_rest(self):
        outcome = await self.outcome(Q027)
        self.assertEqual((outcome.delta, outcome.action), (8 * 3600, "rest"))
    async def test_english_rest_only_no(self):
        outcome = await self.outcome("I wait two hours without sleeping")
        self.assertEqual((outcome.delta, outcome.action), (7200, "wait"))
```
`outcome(line)` yeni bir sabit kampanyada (aynı tohum dizisi) tek tur oynatır ve `(delta, action, rested, narration)` döner; ayrıntı implementer'ın.

- [ ] **Step 2: Run to verify they fail.** `RUN D3D2 900 api.tests.test_campaign_time api.tests.test_dilim3d_clock`. Beklenen: FAIL (İngilizce `None`, "Yarım saat geçiyor"). `test_turkish_durations_unchanged` geçer.
- [ ] **Step 3: Implement** Produces. `#084` Türkçe eşi kısa dinlenme değilse (ör. "yemek" ayrı sahibe gidiyor) eşitlik iddiası yalnız `delta`'ya iner ve neden deftere `Ruling` olur.
- [ ] **Step 4: Run to verify they pass.** `RUN D3D2 2400 api.tests.test_campaign_time api.tests.test_dilim3d_clock <TIME> <SAVE> <NEIGHBOURS>`. Beklenen: `OK`; yolculuk satırı aynı.
- [ ] **Step 5: Bağımsız inceleme (most capable).** Odak: Review Focus 1 ve 3; `_SLEEPING` başka sahiplerde de okunur (`bold_acts`, `grounded_action`, `game` üç yer) — İngilizce "sleep"in oralarda yan etkisi deftere.
- [ ] **Step 6: Commit.** `git commit -m "English lengths, sleep, wait and rest read like their Turkish lines: 'I sleep for eight hours' is a Long Rest, 'one full hour' is an hour, never a silent half hour"`

### Task 3: İngilizce para sözcükleri, aynı tutar bir kez (#022) ve İngilizce evet/hayır (#032) — **BAĞIMSIZ İNCELEME**
**Model:** standard (inceleme adımı: most capable)

**Files:**
- Modify: `ai-dnd/front_proposal.py` (`_COIN_WORDS` yanına tam-sözcük İngilizce birimler, `_COIN_UNITS`, `_NUMBER_WORDS` İngilizce, `_coin_said` çift kuralı, `_coin_clauses` İngilizce olumsuzluk)
- Modify: `content/world/town_threads.json` (`offer_answers.accept`/`decline`/`fillers` İngilizce)
- Test: `ai-dnd/api/tests/test_front_money.py` (sınıf `EnglishCoin`), `ai-dnd/api/tests/test_world_threads.py` (sınıf `EnglishAnswers`), `ai-dnd/api/tests/test_dilim3d_money.py` (yeni; `EnglishCoinTurn` 4521)

**Interfaces:**
- Produces:
  - Para: `gold`=100, `silver`=10, `copper`=1 bakır; `coin`/`coins` birim almaz (tutar yoksa bugünkü `UNNAMED_COIN_CP` kuralı); İngilizce sözcükler **tam sözcük** eşleşir (`golden` para değildir). Sayılar `one…twenty`, `thirty…ninety`.
  - `_coin_said(words) -> int | None`: aynı `(sayı, birim)` çifti bir kez (Türkçe de); farklı çiftler toplanır ("bir altın beş gümüş" = 150).
  - Olumsuz cümlecik para çıkarmaz: İngilizce `not`, `never`, `n't` (bugünkü `_NO_BLOW_NOW` Türkçe denetiminin yanında).
  - `offer_answers.accept` += `"yes"`, `"of course"`, `"sure"`, `"i accept"`, `"i will do it"`, `"i'll do it"`, `"agreed"`; `decline` += `"no"`, `"no thanks"`, `"i decline"`; `fillers` += `"father"`, `"sir"`, `"madam"` (hitap; Ruling R3).
- `game._CLAIM_ACCEPTANCE_RE` ve `combat_lifecycle._says_yes` **değişmez** (savaş Dilim 4).

- [ ] **Step 1: Write the failing tests**

```python
Q022 = ("I accept the room for 5 silver. I hand the bartender exactly five silver pieces from my purse, "
        "ask for a key, and head upstairs.")                                                     # QA #022
Q032 = "Of course, Father. Who is Haskula, where can I find them, and what exactly are the two groups asking for?"  # QA #032
READ = lambda cp: {"front": {"coin_cp": cp}}

class EnglishCoin(unittest.TestCase):
    def test_022_names_coin(self):
        self.assertTrue(front_proposal.names_coin(Q022))
    def test_the_same_sum_named_twice_is_paid_once(self):
        self.assertEqual(front_proposal.coin_in(READ(50), Q022), 50)
        self.assertEqual(front_proposal.coin_in(READ(50), "5 gümüşe odayı alıyorum. Barmene beş gümüş veriyorum."), 50)
    def test_english_equals_turkish(self):
        self.assertEqual(front_proposal.coin_in(READ(50), "I hand the bartender five silver pieces"),
                         front_proposal.coin_in(READ(50), "Barmene beş gümüş veriyorum"))
        self.assertEqual(front_proposal.coin_in(READ(200), "I hand him two gold coins"), 200)
    def test_distinct_sums_still_add(self):
        self.assertEqual(front_proposal.coin_in(READ(150), "bir altın ve beş gümüş veriyorum"), 150)
    def test_english_no_hands_nothing(self):
        self.assertEqual(front_proposal.coin_in(READ(50), "I will not hand over any silver"), 0)
    def test_golden_is_no_coin(self):
        self.assertFalse(front_proposal.names_coin("I hand him the golden key"))

class EnglishAnswers(unittest.TestCase):
    def test_bare_english_answers(self):
        for line, meaning in (("Yes.", "accept"), ("Of course, Father.", "accept"), ("No.", "decline")):
            with self.subTest(line=line):
                self.assertEqual(world_threads.read_answer(line, self.priest())["meaning"], meaning)
    def test_032_reads_like_its_turkish_twin(self):
        twin = "Tabii peder. Haskula kim, onu nerede bulurum, iki grup tam olarak ne istiyor?"
        self.assertEqual(world_threads.read_answer(Q032, self.priest())["meaning"],
                         world_threads.read_answer(twin, self.priest())["meaning"])

class EnglishCoinTurn(unittest.IsolatedAsyncioTestCase):       # fixed_town(self, 4521)
    async def test_022_pays_the_room_once(self):
        await self.stand_at_the_inn_with_a_room_offer()           # 5 gümüşlük oda teklifi kartı açık
        before = self.purse_cp()
        await self.turn(Q022, front={"kind": "speak_to", "person_id": self.barmen, "economic_intent": "room", "coin_cp": 50})
        self.assertEqual(before - self.purse_cp(), 50)
        self.assertEqual(len(self.held_rooms()), 1)
    async def test_undo_gives_the_coin_back(self):
        before = self.snapshot()
        await self.stand_at_the_inn_with_a_room_offer()
        await self.turn(Q022, front={...same...}); await self.undo()
        self.assertEqual(self.purse_cp(), before["purse_cp"])
    async def test_of_course_accepts_the_shown_offer(self):
        await self.show_the_hall_offer()                          # world_threads'in kendi yazıcısıyla
        await self.turn("Of course, Father.")
        self.assertEqual(self.thread()["status"], self.status_after_turkish("Tabii peder."))
```
Yardımcılar `test_economic_offer`/`test_dialogue_quest_offer` kurulumlarını kullanır (`turn` ön okuma `front`'unu sahte istemciye koyar).

- [ ] **Step 2: Run to verify they fail.** `RUN D3D3 900 api.tests.test_front_money api.tests.test_world_threads api.tests.test_dilim3d_money`. Beklenen: FAIL (`names_coin` False; Türkçe ikili satır 100; "Yes." `None`).
- [ ] **Step 3: Implement** Produces. İki cümleciği toplamayı sabitleyen eski para testi kırılırsa **[YENİDEN YAZIM OLASI] [GEVŞETME OLABİLİR]** (para sınırı yeniden tanımlanıyor) — onay listesine.
- [ ] **Step 4: Run to verify they pass.** `RUN D3D3 2400 api.tests.test_dilim3d_money <MONEY> <SAVE> <NEIGHBOURS>`. Beklenen: `OK`; sıfır tolerans para yolculukları (01–29, 36) yeşil, yolculuk satırı aynı.
- [ ] **Step 5: Bağımsız inceleme (most capable).** Odak: Review Focus 2–3; aynı çift kuralının Türkçe satırlarda para eksiltmesi (`Ruling R2`); `fillers` eklemesinin `_bare_answer`'ı (`peki` gibi çıplak cevap) değiştirmemesi.
- [ ] **Step 6: Commit.** `git commit -m "Money words in English (gold, silver, copper) read like Turkish, a sum said twice in one line is paid once, a 'not' hands nothing; 'Yes' and 'Of course' answer a shown offer"`

### Task 4: Yürü, sonra satırın geri kalanı varılan yerde (#7a, #020) — **BAĞIMSIZ İNCELEME**
**Model:** most capable

**Files:**
- Modify: `ai-dnd/game.py` (`_the_rest_of_the_line`)
- Test: `ai-dnd/api/tests/test_front_voice.py` (`ALineWithTwoPartsDoesBoth.test_a_walk_leaves_the_question_with_the_one_left_behind` **[YENİDEN YAZIM — onay listesi]**), `ai-dnd/api/tests/test_compound_line.py` (yeni sınıf `AWalkThenTheRest` 4531)

**Interfaces:**
- Consumes: `front_proposal.rest_in`, `session._front_rest`, `_dispatch_player_turn`, Görev 3 para kuralları (testte Türkçe para satırı).
- Produces: `_the_rest_of_the_line` yeni dal — ilk kısım bir yürüyüştü (`session._front_read["kind"] == "go_to"` ya da grounded `go`/`enter` makbuzu), oyuncu **vardı** (`world["location"]` = hedef ya da hedefin önü; makbuz `completed`) ve geri kalan var → geri kalan **kendi satırı olarak** varılan yerde gönderilir (bugünkü `own_act` dalı: `_dispatch_player_turn(rest, messages, None, None, action_id, session_id, None, None)`), aynı `turn_index`, kanıtlar birleşir, tek Geri Al. Yürüyüş durdu/kilitli/yarıda kaldıysa geri kalan bugünkü gibi düşer. `lodging`/`dialogue`/`query` ilk kısım dışlaması aynen. Bütçe yoksa (`model_calls_left()` 0) yürüyüş kalır, geri kalan söylenmez.

- [ ] **Step 1: Write the failing tests**

```python
Q020 = "I leave the guard behind and walk to Yolcu Turna Hanı, then ask the innkeeper for a room for one night."  # QA #020

# test_front_voice.py — yeniden yazım (eşit ya da daha sıkı; eski iddia: anlatı boş değil, çağrı ≤2)
async def test_a_walk_takes_the_question_to_the_new_place(self):
    await self.begin()
    place = self.a_place()
    name = self.world["locations"][place]["name"]
    turn = self.world["flags"].get("turn_index", 0)
    self.client.front = {"kind": "go_to", "place_id": place, "also_says": "soylu arayan var mı"}
    reply = await self.line(f"{name} gidiyorum. soylu arayan var mı", "Burada öyle biri yok.")
    self.assertEqual(self.world["location"], place)
    self.assertIn("soylu arayan var mı", str(self.client.message_batches[-1]))
    self.assertLessEqual(self.client.chat_calls, 2)
    self.assertEqual(self.world["flags"]["turn_index"], turn + 1)

# test_compound_line.py — fixed_town(self, 4531)
class AWalkThenTheRest(unittest.IsolatedAsyncioTestCase):
    async def test_020_walk_then_room_ask_reaches_the_barmen(self):
        before = self.purse_cp()
        reply = await self.turn(Q020, fronts=[{"kind": "go_to", "place_id": self.inn, "inside": True,
                                               "also_says": "ask the innkeeper for a room for one night"},
                                              {"kind": "speak_to", "person_id": self.barmen, "economic_intent": "room_quote"}])
        self.assertEqual(self.location(), self.inn)
        self.assertEqual(self.client.front_calls, 2)                # ikinci kısım okundu
        self.assertEqual(self.purse_cp(), before)                   # fiyat sorusu para çıkarmaz
        self.assertIn(self.room_price_text(), reply.json()["narration"])
    async def test_a_locked_door_drops_the_rest(self):
        await self.lock(self.inn)
        await self.turn(Q020, fronts=[{"kind": "go_to", "place_id": self.inn, "inside": True, "also_says": "oda istiyorum"}])
        self.assertNotEqual(self.location(), self.inn)
        self.assertEqual(self.client.front_calls, 1)
    async def test_one_undo_takes_back_both_parts(self):
        before = self.snapshot()                                    # world_state, messages, purse
        await self.turn(Q020, fronts=[...as above...]); await self.undo()
        self.assertEqual(self.snapshot(), before)
    async def test_walk_then_pay_moves_coin_once(self):
        before = self.purse_cp()
        await self.turn("hana gidiyorum, barmene 5 gümüş veriyorum",
                        fronts=[{"kind": "go_to", "place_id": self.inn, "inside": True, "also_says": "barmene 5 gümüş veriyorum"},
                                {"kind": "speak_to", "person_id": self.barmen, "economic_intent": "tip", "coin_cp": 50}])
        self.assertEqual(before - self.purse_cp(), 50)
    async def test_replayed_action_id_does_not_say_the_rest_again(self):
        first = await self.turn(Q020, fronts=[...], action_id="w1")
        calls = self.client.chat_calls
        again = await self.turn(Q020, fronts=[...], action_id="w1")
        self.assertEqual(again.json()["narration"], first.json()["narration"])
        self.assertEqual(self.client.chat_calls, calls)
    async def test_no_call_left_keeps_the_walk(self):
        with patch("api.ollama_adapter.model_calls_left", return_value=0):   # yalnız geri kalan anında
            await self.turn(Q020, fronts=[...])
        self.assertEqual(self.location(), self.inn)
```

- [ ] **Step 2: Run to verify they fail.** `RUN D3D4 900 api.tests.test_front_voice api.tests.test_compound_line`. Beklenen: FAIL (geri kalan söylenmez, `front_calls == 1`).
- [ ] **Step 3: Implement** Produces. 3B'nin varış çağrısıyla bütçe paylaşımı: geri kalan konuşma isteğiyse 3B kuralı (`speech_first`) varış çağrısını zaten yapmaz; değilse ve bütçe yetmiyorsa geri kalan önceliklidir mi varış mı — deftere `Ruling` (öneri: geri kalan; varış Python yedeğine düşer).
- [ ] **Step 4: Run to verify they pass.** `RUN D3D4 2400 api.tests.test_compound_line <TALK> api.tests.test_arrival_wiring <SAVE> <NEIGHBOURS>`. Beklenen: `OK`; yolculuk satırı aynı.
- [ ] **Step 5: Bağımsız inceleme (most capable).** Odak: tek `turn_index`, tek Geri Al, makbuz tekrarı, kanıt birleşimi (`quest_outcomes`), para; yürüyüşün "vardı" tanımı (önüne gelmek vs içine girmek); yeniden yazılan test eşit sıkılıkta mı.
- [ ] **Step 6: Commit.** `git commit -m "A walk with more said after it: the rest of the line is done at the place walked to (one turn, one undo), so 'walk to the inn, then ask for a room' reaches the barmen"`

### Task 5: Yürüyüş hedefi satırda geçmeli (#5 #025, #6 #112) + dürüst yol ipucu (#8a)
**Model:** standard (inceleme: standard, bağımsız)

**Files:**
- Modify: `ai-dnd/grounded_action.py` (yeni `_line_names_place`; `_decide_listed_walk` koruması)
- Modify: `ai-dnd/timed_gameplay.py` (rota yokken satır; yeni sabit `NO_ROUTE_LINE`)
- Test: `ai-dnd/api/tests/test_local_place_travel.py` (yeni sınıf `WalkTargetMustBeNamed` 4541)

**Interfaces:**
- Produces:
  - `grounded_action._line_names_place(world, player_input: str, record: dict) -> bool` — `fold(player_input)` içinde şunlardan biri varsa True: yer adının ≥4 harfli sözcüğü (`_DOOR_NOUNS` ve `local_places.PLACE_KINDS` tür adları hariç; Türkçe ekli biçim önekle eşleşir: "hanına", "demirhaneye"), yerin tür adı (`local_places.PLACE_KINDS[kind]["noun"]` ya da `scene_kind` adı), oradaki bir NPC'nin herkese açık adı (`living_world.public_npc_name`).
  - `_decide_listed_walk`: `WAY_OUT` ve `_walk_to_offer` aynen; hedef bulunduktan sonra `not _line_names_place(...)` → `defer` (eski zincir). `whole_line=True` da korumaya girer.
  - `timed_gameplay.NO_ROUTE_LINE = "Oraya giden bir yol bilmiyorsun."` (birebir); eski "kapıdaki kimseye de sormadan" satırının yerine.

- [ ] **Step 1: Write the failing tests**

```python
Q025 = ("I go to the room I just paid for at Yolcu Turna Hanı. I lock the door, put my spellbook safely beside the bed, "
        "and take a full long rest: I sleep for eight hours.")                    # QA #025
Q112 = "Neverwinter Kuzey Kapısı'na gidiyorum."                                   # QA #112

class WalkTargetMustBeNamed(unittest.IsolatedAsyncioTestCase):     # fixed_town(self, 4541)
    async def test_025_does_not_walk_to_an_unnamed_workshop(self):
        await self.stand_in(self.inn)
        reply = await self.turn(Q025, front={"kind": "go_to", "place_id": self.workshop})
        self.assertEqual(self.location(), self.inn)
        self.assertNotIn(self.name(self.workshop), reply.json()["narration"])
    async def test_112_does_not_enter_the_inn_on_a_shared_word(self):
        await self.stand_in(self.street)
        reply = await self.turn(Q112, front={"kind": "go_to", "place_id": self.inn, "inside": True})
        self.assertEqual(self.location(), self.street)
        self.assertNotIn("Kapıdan içeri giriyorsun", reply.json()["narration"])
    async def test_named_walks_still_walk(self):
        cases = {
            "name_tr": (f"{self.name(self.inn)}'na gidiyorum", self.inn),
            "name_en": (f"I walk to {self.name(self.inn)}.", self.inn),
            "kind_noun": ("demirhaneye gidiyorum", self.smithy),
            "resident": (f"{self.resident_name(self.smithy)}'in yanına gidiyorum", self.smithy),
        }
        for case, (line, place) in cases.items():
            with self.subTest(case=case):
                await self.stand_in(self.street)
                await self.turn(line, front={"kind": "go_to", "place_id": place})
                self.assertIn(self.location(), {place, self.front_of(place)})
    def test_generic_words_do_not_name_a_place(self):
        record = {"name": "Eski Han", "place_kind": "tavern"}
        self.assertTrue(grounded_action._line_names_place(self.world(), "eski hana gidiyorum", record))
        self.assertFalse(grounded_action._line_names_place(self.world(), "kapıya gidiyorum", record))
    async def test_no_route_says_so_honestly(self):
        reply = await self.turn_travel_to_an_unrouted_region()      # start_travel, travel_routes yok
        self.assertEqual(reply.json()["narration"].strip(), timed_gameplay.NO_ROUTE_LINE)
        self.assertNotIn("kapıdaki", reply.json()["narration"])
```

- [ ] **Step 2: Run to verify they fail.** `RUN D3D5 900 api.tests.test_local_place_travel`. Beklenen: FAIL (#025 marangoza, #112 hana yürür); `test_named_walks_still_walk` geçer.
- [ ] **Step 3: Implement** Produces. `defer` sonrası eski zincir #112'yi yine hana sokuyorsa (ör. `timed_gameplay.resolve_input` aday eşleşmesi "kapısı" üzerinden) aynı korumayı o adaya da uygula; deftere yaz.
- [ ] **Step 4: Run to verify they pass.** `RUN D3D5 2400 api.tests.test_local_place_travel <PLACE> api.tests.test_named_person_way <NEIGHBOURS>`. Beklenen: `OK`; senaryo 37 (yol ve hedef) yeşil, yolculuk satırı aynı. Yürüyüşü adı geçmeyen satırla sabitleyen eski test **[YENİDEN YAZIM OLASI] [GEVŞETME OLABİLİR]**.
- [ ] **Step 5: Bağımsız inceleme (standard).** Odak: Review Focus 4; `defer`'in dünyayı geri yüklediği (`resolve_turn` anlık görüntüsü).
- [ ] **Step 6: Commit.** `git commit -m "A walk the reading picked goes ahead only when the line names the place, its kind or someone there; no road known says so plainly instead of sending the player to ask at a gate"`

### Task 6: Eşlik yalnız istenince, eşlik eden eve döner (#12: #155, #158, #161) — **BAĞIMSIZ İNCELEME**
**Model:** standard (inceleme adımı: most capable)

**Files:**
- Modify: `ai-dnd/grounded_action.py` (`_escort_with`; yeni `_asks_along`; eşlikçiyi taşıyan yerlerde `escort_return` yazımı: `_enter`, `_do_leave`, `_arrive_front`)
- Modify: `ai-dnd/npc_statements.py` (yeni `return_escorts`, `ESCORT_STAY_SECONDS`)
- Modify: `ai-dnd/campaign_time.py` (`advance`: `actual > 0` dalında `world_threads.tick` yanına `npc_statements.return_escorts`)
- Modify (gerekirse): NPC kayıt doğrulayıcısı (`living_world`'deki NPC doğrulaması) — isteğe bağlı alan
- Test: `ai-dnd/api/tests/test_dialogue_commitments.py` (yeni sınıf `EscortOnlyWhenAsked` 4551)

**Interfaces:**
- Produces:
  - `grounded_action._asks_along(world, player_input: str, npc: dict) -> bool` — satır NPC'yi adıyla ya da rolüyle anar **ve** bir birliktelik sözü taşır (`birlikte`, `beraber`, `benimle`, `eşlik`, `with me`, `come with`, `together`; Ruling R5).
  - `_escort_with`: `commitment` verilmemişse hedefsiz (`destination` boş) söz yalnız `_asks_along` True iken eşleşir; hedefli söz bugünkü gibi.
  - NPC alanı (isteğe bağlı, kayıtlı): `npc["escort_return"] = {"home": <eşlikten önceki location id>, "at": <elapsed_seconds + ESCORT_STAY_SECONDS>}`; ilk taşımada yazılır, sonraki taşımada `home` korunur.
  - `npc_statements.ESCORT_STAY_SECONDS = 1800`; `npc_statements.return_escorts(world, now: int) -> list[str]` — `at <= now`, savaş yok, NPC etkin ve `home` hâlâ var → `npc["location"] = home`, alan silinir; `home` yoksa alan silinir, NPC yerinde kalır. Dönen: dönen NPC id'leri.

- [ ] **Step 1: Write the failing tests**

```python
Q158 = "I thank the priest and leave for Yolcu Turna Hanı, where I paid for a room the previous night."  # QA #158
Q155_SPEECH = "ben gidip kimseyi zorla getiremem, ama parmağımla gösterebilirim"   # #155 rahip sözünden; açık `show` sözü kurar

class EscortOnlyWhenAsked(unittest.IsolatedAsyncioTestCase):      # fixed_town(self, 4551)
    async def asyncSetUp(self):                                    # oyuncu tapınakta; rahibin hedefsiz açık `show` sözü
        ...
    async def test_158_the_priest_stays(self):
        reply = await self.turn(Q158, front={"kind": "go_to", "place_id": self.inn, "inside": True})
        self.assertEqual(self.npc_location(self.priest), self.temple)
        self.assertNotIn("yanında yürüyor", reply.json()["narration"])
    async def test_asked_along_he_comes_and_remembers_home(self):
        await self.turn("Rahiple birlikte hana gidiyorum.", front={"kind": "go_to", "place_id": self.inn, "inside": True})
        self.assertEqual(self.npc_location(self.priest), self.inn)
        self.assertEqual(self.npc(self.priest)["escort_return"]["home"], self.temple)
    async def test_he_goes_home_after_half_an_hour(self):
        await self.escort_to_inn()
        await self.turn("yarım saat bekliyorum")
        self.assertEqual(self.npc_location(self.priest), self.temple)
        self.assertNotIn("escort_return", self.npc(self.priest))
    async def test_not_before(self):
        await self.escort_to_inn(); await self.turn("10 dakika bekliyorum")
        self.assertEqual(self.npc_location(self.priest), self.inn)
    async def test_return_survives_reload(self):
        await self.escort_to_inn(); await self.reload(); await self.turn("yarım saat bekliyorum")
        self.assertEqual(self.npc_location(self.priest), self.temple)
    async def test_undo_takes_the_escort_back_whole(self):
        before = self.snapshot()
        await self.escort_to_inn(); await self.undo()
        self.assertEqual(self.snapshot(), before)
    async def test_no_return_during_combat(self):
        await self.escort_to_inn(); self.start_combat_here()
        npc_statements.return_escorts(self.world(), self.elapsed() + 3600)
        self.assertEqual(self.npc_location(self.priest), self.inn)
    async def test_a_save_without_the_field_loads(self):
        await self.load_save_from_before_this_task()               # 7c1de2b0 biçimli kayıt
        self.assertEqual((await self.turn("etrafa bakıyorum")).status_code, 200)
```

- [ ] **Step 2: Run to verify they fail.** `RUN D3D6 900 api.tests.test_dialogue_commitments`. Beklenen: FAIL (rahip #158'de yürür; alan yok).
- [ ] **Step 3: Implement** Produces. Hedefli eşliği sabitleyen testler (`test_dialogue_place_commit`) değişmeden yeşil kalmalı.
- [ ] **Step 4: Run to verify they pass.** `RUN D3D6 2400 api.tests.test_dialogue_commitments <TALK> <SAVE> <TIME> <NEIGHBOURS>`. Beklenen: `OK`; yolculuk satırı aynı.
- [ ] **Step 5: Bağımsız inceleme (most capable).** Odak: Review Focus 5; `advance` içinde dönüşün `world_threads.tick`'e göre sırası; kayıt doğrulayıcısının yeni alanı kabul edip eski kaydı reddetmemesi; tekrar güvenliği.
- [ ] **Step 6: Commit.** `git commit -m "A person who offered to point the way walks along only when asked to, and goes back to where they were half an hour after; saved, undone and reloaded with the turn"`

### Task 7: Küçük metin ve görüntü paketi (tek görev, tek diff: #15, #16, #14, #11, #9, #2d)
**Model:** cheap (inceleme: ucuz kapsamlı, tek diff)

**Files:**
- Modify: `ai-dnd/game.py` (`create_local_feature`; `deterministic_check_for_action` + yeni `named_skill`; dükkân sorusu dalı "açık bir tezgâhı yok")
- Modify: `ai-dnd/living_world.py` (`public_scene_projection` `"opening"`)
- Modify: `ai-dnd/local_dialogue.py` (`personal_question_kind` İngilizce ad sorusu)
- Modify: `ai-dnd/npc_speech_boundary.py` (yeni `without_no_name_claim`) ve NPC sözünün son süzgecinin çağrıldığı yer (`graphify explain "npc speech post filter"`)
- Modify: NPC doğruluk kartı kurucusu (`quest_log.card_lines`'ın beslediği kurucu; adı bilinmeyen NPC satırı)
- Modify: `ai-dnd/api/serializers.py` (`"shops"` sayaç satırları)
- Test: `ai-dnd/api/tests/test_dilim3d_small.py` (yeni; birim sınıflar + `SmallBundleTurns` 4561)

**Interfaces:**
- Produces:
  - (a) `game._reads_english(text: str) -> bool`: Türkçe harf (`çğıöşüÇĞİÖŞÜ`) yok **ve** en az 2 İngilizce durak sözcüğü (`the a an and of on with is are`). `create_local_feature`: ad + tarif birleşimi İngilizce okunursa `None` (bugünkü geçersiz öneri gibi düşer).
  - (b) `public_scene_projection` `"opening"`: yalnız `public_time(world)["day_index"]` başlangıç günü **ve** `time_of_day` başlangıçtaki dönemle aynıyken (başlangıç dönemi `elapsed_seconds=0` için hesaplanır); aksi hâlde `None` (UI yedeği görünür). Yeni kayıt alanı yok.
  - (c) `game.named_skill(player_input: str) -> str | None`: `SKILL_DEFINITIONS` anahtarları ve `name_tr`'leri (katlanmış) içinde **tam bir** beceri geçiyorsa ve satırda `check|roll|zar|yoklama|kontrol` ya da "Yetenek (Beceri)" biçimi varsa o beceri; soru (`?`) satırında `None`. `deterministic_check_for_action` önce bunu sorar: `{"action_type": "check", "skill": <ad>, "difficulty": "medium"}`.
  - (d) `personal_question_kind`: `what is your name`, `what's your name`, `who are you` → `"npc_identity"`. Kart satırı (adı bilinmeyen NPC, `name_known_to_player` False): `"Adını sorarlarsa söyleyebilir ya da kibarca geçebilirsin; adının olmadığını söyleme."` (birebir). `npc_speech_boundary.without_no_name_claim(text: str) -> str`: `(benim )?(adım|ismim) yok` içeren cümleyi atar, gerisini korur; tırnak çiftini bozmaz.
  - (e) Dükkân sorusu dalı: yerel dükkâncı var ve `shop_trade.counter(world)["status"] == "ready"` → `f"{vendor_name} burada; tezgâhı açık."` (birebir); değilse bugünkü satır.
  - (f) `serialize_session_state(...)["shops"]` += ziyaret edilmiş (`scene_state.scenes[id].last_visit_turn` dolu) ve içinde `shop_trade.is_vendor` NPC'si bulunan her yer için `{"id": f"counter:{place_id}", "name": yer adı, "description": yer tarifi, "location": place_id, "tags": ["counter"], "shopkeeper_id": vendor_id}`; aynı yerde `world["shops"]` kaydı varsa sayaç satırı eklenmez. `_SHOP_FIELDS` ve OpenAPI değişmez.

- [ ] **Step 1: Write the failing tests** (`test_dilim3d_small.py`)

```python
Q137 = "I volunteer to lift a heavy crate from the floor onto the stall, carefully testing my Strength (Athletics) check."  # QA #137
Q046 = "I inspect the unfinished chest and the empty hook without touching them. I want to make an Investigation or Perception check."  # QA #046
Q004_SPEECH = ("“Benim adım yok, sadece bu kütüphanede çalışan biriyim. Kayıtları düzenleme işi mi? "
               "Evet, öyle bir ihtiyacım var.”")                                                     # QA #004 sözünden
Q134 = ("I ask Mazduşa why his stall is piled with apples while his shop menu sells only beer, wine and cooked meals. "
        "Does he have any apples available to sell?")                                              # QA #134

class EnglishFeatureText(unittest.TestCase):            # (a)
    def test_english_feature_is_dropped(self):
        for proposal in ({"name": "Chest", "description": "An unfinished chest and an empty hook are on the workbench."},
                         {"name": "Notice", "description": "A sealed road-closure notice on the board."}):
            with self.subTest(name=proposal["name"]):
                self.assertIsNone(self.create(proposal))
    def test_turkish_feature_is_kept(self):
        self.assertIsNotNone(self.create({"name": "Sandık", "description": "Tezgâhta yarım kalmış bir sandık."}))
class StaleOpening(unittest.IsolatedAsyncioTestCase):   # (b) fixed_town(self, 4561)
    async def test_opening_goes_when_the_period_changes(self):
        self.assertIsInstance(self.projection()["opening"], str)
        await self.turn("12 saat bekliyorum")
        self.assertIsNone(self.projection()["opening"])
class NamedSkill(unittest.TestCase):                    # (c)
    def test_137_is_athletics(self):
        self.assertEqual(game.deterministic_check_for_action(Q137)["skill"], "Athletics")
        self.assertEqual(game.named_skill("Atletizm zarı atıyorum, sandığı kaldırıyorum"), "Athletics")
    def test_two_skills_or_no_check_word_is_no_override(self):
        self.assertIsNone(game.named_skill(Q046))
        self.assertIsNone(game.named_skill("I ask about the history of the town"))
        self.assertIsNone(game.named_skill("Athletics check mi gerekir?"))
class NoNameClaim(unittest.TestCase):                   # (d)
    def test_english_name_question(self):
        for line in ("What is your name?", "What's your name?", "Who are you?"):
            with self.subTest(line=line):
                self.assertEqual(local_dialogue.personal_question_kind(line), "npc_identity")
    def test_no_name_sentence_is_cut(self):
        out = npc_speech_boundary.without_no_name_claim(Q004_SPEECH)
        self.assertNotIn("adım yok", out); self.assertIn("Kayıtları düzenleme işi mi?", out)
        self.assertEqual(npc_speech_boundary.without_no_name_claim("“Adım Ovrak.”"), "“Adım Ovrak.”")
    def test_unknown_name_card_line(self):
        self.assertIn("adının olmadığını söyleme", "\n".join(self.card_for(self.unnamed_npc())))
class SmallBundleTurns(unittest.IsolatedAsyncioTestCase):  # (c)(e)(f) fixed_town(self, 4561 dizisi)
    async def test_137_narration_says_athletics(self):
        narration = (await self.turn(Q137)).json()["narration"]
        self.assertNotIn("Akrobatik", narration); self.assertIn("Atletizm", narration)
    async def test_134_open_counter_is_not_closed(self):
        await self.stand_at_the_market_with_a_ready_counter()
        narration = (await self.turn(Q134)).json()["narration"]
        self.assertNotIn("açık bir tezgâhı yok", narration)
    async def test_journal_lists_the_inn_counter_after_a_visit(self):
        self.assertFalse([s for s in self.state()["shops"] if "counter" in s["tags"]])
        await self.enter_the_inn()
        rows = [s for s in self.state()["shops"] if "counter" in s["tags"]]
        self.assertEqual([r["location"] for r in rows], [self.inn])
```
`test_134_…`'de dükkân sorusu dalı İngilizce satırla tetiklenmiyorsa (V13 dalı Türkçe desen okur), aynı iddia Türkçe eşiyle ("Mazduşa, satacak elman var mı?") yazılır; İngilizce tetikleme D-1 b dışıdır (park).

- [ ] **Step 2: Run to verify they fail.** `RUN D3D7 900 api.tests.test_dilim3d_small`. Beklenen: FAIL (her alt madde).
- [ ] **Step 3: Implement** (a)–(f). Opening metnini, "açık bir tezgâhı yok" satırını ya da Akrobatik sonucunu sabitleyen eski test **[YENİDEN YAZIM OLASI]**.
- [ ] **Step 4: Run to verify they pass.** `RUN D3D7 2400 api.tests.test_dilim3d_small api.tests.test_shop_counter api.tests.test_shop_trade api.tests.test_skill_result_pipeline_regression api.tests.test_npc_name_answer api.tests.test_campaign_journal api.tests.test_scene_representation_contract <PLACE> <NEIGHBOURS>` ve `bash /c/Users/Kadir/Desktop/AI-DND-TOOLS/slot.sh 3 AI-DND-dilim3 node` (sözleşme testleri; `shops` biçimi). Beklenen: `OK`.
- [ ] **Step 5: Ucuz kapsamlı yeniden inceleme** (tek diff; odak: altı maddenin her biri kendi testine bağlı mı, `_reads_english` Türkçe özellik düşürüyor mu).
- [ ] **Step 6: Commit.** `git commit -m "Small fixes from the 164-turn play: English feature text is not stored, the opening scene leaves when its hour has passed, a named skill is the check rolled, no one says they have no name, an open counter is not called closed, the journal lists counters visited"`

### Task 8: Başka yerdeki kişi "şurada oturuyor" denemez (#10: #150, #155)
**Model:** standard (inceleme: standard, bağımsız)

**Files:**
- Modify: `ai-dnd/quest_log.py` (`card_lines`: açık iş ipliğinin kişisi buradaysa değil satırı)
- Modify: `ai-dnd/npc_speech_boundary.py` (yeni `without_false_presence`) ve NPC sözünün son süzgeci (Görev 7d'nin bağlandığı yer)
- Test: `ai-dnd/api/tests/test_quest_log.py` (sınıf `ContactWhereabouts`), `ai-dnd/api/tests/test_dilim3d_whereabouts.py` (yeni; `WhereaboutsTurn` 4571)

**Interfaces:**
- Consumes: Görev 7d süzgeç bağlantısı (aynı sıra: önce `without_no_name_claim`, sonra `without_false_presence`).
- Produces:
  - `card_lines(world, npc=speaker)`: konuşanın bildiği açık her ipliğin kişisi (`thread_catalog` alıcısı) konuşanın yerinde değilse: `f"{contact} şu an burada değil; yeri: {place_name}."` (birebir).
  - `npc_speech_boundary.without_false_presence(world, text: str, here_id: str) -> str`: kayıtlı bir NPC'nin herkese açık adını **ve** bir burada-olma sözünü (`burada`, `şurada`, `orada`, `oturuyor`, `duruyor`, `bekliyor`, `köşedeki`; Ruling R6) birlikte taşıyan cümle, o NPC'nin `location`'ı `here_id` değilse atılır; NPC buradaysa metin değişmez.

- [ ] **Step 1: Write the failing tests**

```python
Q155_SPEECH = ("“Organizatörlerden birini mi? Haskula masada oturuyor, onu bulamamak için bir sebep yok; "
               "ben gidip kimseyi zorla getiremem, ama parmağımla gösterebilirim.”")       # QA #155
Q150_SPEECH = "“Gidip parmağımla göstereyim o zaman, bak şuradaki masada oturuyor işte.”"   # QA #150 (ad yok)

class ContactWhereabouts(unittest.TestCase):
    def test_card_says_the_contact_is_elsewhere(self):
        self.assertIn(f"Haskula şu an burada değil; yeri: {self.hall_name}.", self.priest_card())
    def test_no_line_when_the_contact_is_here(self):
        self.move("Haskula", self.temple)
        self.assertFalse([l for l in self.priest_card() if "Haskula şu an burada değil" in l])

class FalsePresence(unittest.TestCase):
    def test_155_sentence_is_cut_when_haskula_is_elsewhere(self):
        out = npc_speech_boundary.without_false_presence(self.world, Q155_SPEECH, self.temple)
        self.assertNotIn("Haskula masada oturuyor", out); self.assertIn("parmağımla gösterebilirim", out)
    def test_unchanged_when_haskula_is_here(self):
        self.move("Haskula", self.temple)
        self.assertEqual(npc_speech_boundary.without_false_presence(self.world, Q155_SPEECH, self.temple), Q155_SPEECH)
    def test_a_line_with_no_name_is_left_alone(self):
        self.assertEqual(npc_speech_boundary.without_false_presence(self.world, Q150_SPEECH, self.temple), Q150_SPEECH)

class WhereaboutsTurn(unittest.IsolatedAsyncioTestCase):      # fixed_town(self, 4571)
    async def test_the_priest_does_not_seat_haskula_here(self):
        reply = await self.turn("Peder, Haskula burada mı?", spoken=Q155_SPEECH)
        self.assertNotIn("masada oturuyor", reply.json()["narration"])
```

- [ ] **Step 2: Run to verify they fail.** `RUN D3D8 900 api.tests.test_quest_log api.tests.test_dilim3d_whereabouts`. Beklenen: FAIL.
- [ ] **Step 3: Implement.** Cümle atıldıktan sonra söz boş kalırsa bugünkü kişi yedeği (`_person_fallback`) devreye girer; yeni yedek metni yazılmaz.
- [ ] **Step 4: Run to verify they pass.** `RUN D3D8 2400 api.tests.test_quest_log api.tests.test_dilim3d_whereabouts api.tests.test_dilim3d_small <TALK> api.tests.test_named_person_way <NEIGHBOURS>`. Beklenen: `OK`.
- [ ] **Step 5: Bağımsız inceleme (standard).** Odak: süzgecin anlatıcı metnine (NPC sözü olmayan) dokunmaması; ad eşlemenin Türkçe ekli adları ("Haskula'yı") yakalaması.
- [ ] **Step 6: Commit.** `git commit -m "A person cannot place someone who is elsewhere at a table here: the card says where the contact is, and a sentence that seats them here is cut"`

### Task 9: Söyle kipinde adı verilen başka kişi duyar (#17: #057, #179, #181)
**Model:** standard (inceleme: standard, bağımsız)

**Files:**
- Modify: `ai-dnd/game.py` (`_front_step`, say kipi dalı)
- Test: `ai-dnd/api/tests/test_talk_mode.py` (yeni sınıf `SayModeNamesAnother` 4581)

**Interfaces:**
- Consumes: `game._addressed_in(player_input, or_the_talk=False)`, `game._conversation_npcs()`, `talk_mode` hedef yazımı.
- Produces: `interaction_mode == "say"` ve satır `_addressed_in(..., or_the_talk=False)` ile `target_id`'den **farklı**, burada bulunan **tek** bir NPC'yi anıyorsa söz o NPC'ye gider ve konuşma hedefi ona geçer; ad yoksa, kişi burada değilse ya da hedefin kendisiyse bugünkü gibi. İngilizce rol sözcükleri ("the city guard") okunmaz (D-1 b dışı; park).

- [ ] **Step 1: Write the failing tests**

```python
class SayModeNamesAnother(unittest.IsolatedAsyncioTestCase):    # fixed_town(self, 4581); A ile açık konuşma, B (muhafız) burada
    async def test_naming_the_guard_speaks_to_the_guard(self):
        await self.say("Muhafız, kuzey kapısı ne tarafta?", target=self.a, spoken="Şu yoldan.")
        self.assertIn(self.public_name(self.b), str(self.client.message_batches[-1]))
        self.assertEqual(self.talk_target(), self.b)
    async def test_no_name_stays_with_the_open_talk(self):
        await self.say("Kuzey kapısı ne tarafta?", target=self.a, spoken="Bilmem.")
        self.assertEqual(self.talk_target(), self.a)
    async def test_naming_someone_absent_stays(self):
        await self.say(f"{self.absent_name()}, nerede?", target=self.a, spoken="Bilmem.")
        self.assertEqual(self.talk_target(), self.a)
    async def test_still_one_turn_and_two_calls_at_most(self):
        turn = self.turn_index()
        await self.say("Muhafız, kuzey kapısı ne tarafta?", target=self.a, spoken="Şu yoldan.")
        self.assertEqual(self.turn_index(), turn + 1); self.assertLessEqual(self.client.chat_calls, 2)
```

- [ ] **Step 2: Run to verify they fail.** `RUN D3D9 900 api.tests.test_talk_mode`. Beklenen: FAIL (söz A'ya gider).
- [ ] **Step 3: Implement.** Söyle kipini "hedef kilitli" diye sabitleyen eski test kırılırsa **[YENİDEN YAZIM OLASI] [GEVŞETME OLABİLİR]** (kilit sınırı yeniden tanımlanıyor).
- [ ] **Step 4: Run to verify they pass.** `RUN D3D9 2400 <TALK> api.tests.test_npc_compound_dialogue_regression <NEIGHBOURS>`. Beklenen: `OK`; senaryo 08/08b (konuşma kipi) yeşil.
- [ ] **Step 5: Bağımsız inceleme (standard).** Odak: Görev 4'ün `_the_rest_of_the_line` hearer seçimiyle çakışma; ödeme (`paid word`) yolunun hedefi değişmiyor mu.
- [ ] **Step 6: Commit.** `git commit -m "Say mode: a line that names another person standing here is said to them, and the talk turns to them"`

### Task 10: Yolculuk 39–40 (+ rapor türleri) ve gerçek zincir dosyası rc13
**Model:** cheap

**Files:**
- Create: `ai-dnd/api/tests/journeys/scenarios/39_ingilizce_saat_para.json`, `ai-dnd/api/tests/journeys/scenarios/40_yuru_sor_eslik.json`, `ai-dnd/api/tests/journeys/scenarios/rc13_dilim3d_real.json`
- Modify: `ai-dnd/api/tests/journeys/report.py` (`_KINDS`: "Oda, uyku ve çıkış" += `"39"`; "Yol ve hedef" += `"40"`)
- Test: `ai-dnd/api/tests/test_journey_report.py`

**Senaryo 39** (`campaign_seed: 39`; başlangıç hanın içi, Fighter kurulumu 35'teki gibi): 1. Q027 → `saat` +8 sa, `olay`/anlatı dinlenme. 2. Q104 → `saat` +1 sa, `yasak_metin ["Yarım saat geçiyor"]`. 3. Q167 → `saat` +16 sa, `yasak_metin ["32 saat"]`. 4. `undo` → 2. adım saati. 5. oda teklifi + Q022 (script `front` `coin_cp: 50`) → `kese` −50 bakır, `oda` dolu, **`sifir_tolerans`** (kese tam −50). 6. `undo` → `kese` eski. 7. `reload` → aynı.
**Senaryo 40** (`campaign_seed: 40`; başlangıç sokak): 1. Q112 (script `front` go_to han) → `konum` sokak, `yasak_metin ["Kapıdan içeri giriyorsun"]`. 2. Q020 (iki `front`) → `konum` han, `gerekli_metin` oda fiyat satırı, `kese` değişmez. 3. `undo` → `konum` sokak. 4. tapınağa gidiş + rahibin hedefsiz `show` sözü (script) + Q158 → `yasak_metin ["yanında yürüyor"]`. 5. "Rahiple birlikte hana gidiyorum." → `gerekli_metin ["yanında yürüyor"]`. 6. "yarım saat bekliyorum" → sonraki adımda `yasak_metin ["bir rahip var"]` (han içi varlık satırı). 7. `reload`.
**rc13_dilim3d_real** (`campaign_seed: 41`, hepsi `real_chain: true`, `script` yok; beklenti yalnız durum): Q027, Q104, Q167, Q020, Q112, Q158 akışı, Q137, "Barmene beş gümüş veriyorum" (`kese` −50), ayrıca çalışma zamanı denetimleri (kodsuz; kırmızıysa park): #089 Türkçe eşi "Masaya oturup aldığım yemeği yiyorum." (`envanter` yemek −1), bir iş duyduktan sonra `gunluk` iz satırı (#2b), pazarda Mazduşa'ya Türkçe elma fiyatı (`tezgah` hazır, #9), #166 tam satır (Görev 1 Ruling'ine göre). Adım sayısı ≤14 (Görev 11 bütçesi).

- [ ] **Step 1: Write the failing test**

```python
def test_the_new_journeys_have_their_kinds(self):
    self.assertEqual(report._kind("39_ingilizce_saat_para"), "Oda, uyku ve çıkış")
    self.assertEqual(report._kind("40_yuru_sor_eslik"), "Yol ve hedef")
```
- [ ] **Step 2: Run to verify it fails.** `RUN D3D10 600 api.tests.test_journey_report`. Beklenen: FAIL ("Diğer").
- [ ] **Step 3: Implement** `_KINDS` ve üç senaryo dosyası.
- [ ] **Step 4: Run to verify they pass.** `RUN D3D10 1800 <NEIGHBOURS>`. Beklenen: `OK`; geçen sayısı +2, "N adım yalnız gerçek zincirde koşar" rc13 adımları kadar artar, `0 yeni kırık`. Bir adım yol seçimi yüzünden tutmuyorsa senaryo gevşetilmez; script/kurulum düzeltilir, deftere.
- [ ] **Step 5: Commit.** `git commit -m "Journeys 39 and 40: English clock and coin with undo and reload, a walk the line never named, walk-then-ask, a priest who walks along only when asked and goes home; plus the real-chain twin rc13"`

### Task 11: Gerçek oyun kontrolü, dilim sonu tam paket, bütün dal incelemesi, devir
**Model:** standard (bütün dal incelemesi: most capable)

**Files:** yok (koşu klasörü commit edilmez). Çıktı: `C:\Users\Kadir\Desktop\AI-DND-b01-isolated\DILIM3D_GERCEK_KOSU\` (yeni klasör). Devir: `C:\Users\Kadir\Desktop\AI-DND-b01-isolated\HANDOFF.md` (en üst "GÜNCEL DURUM"), hafıza `C:\Users\Kadir\.claude\projects\C--Users-Kadir-Desktop-AI---DND\memory\`.

- [ ] **Step 1: Tahmin (önce, deftere).** `AI_DND_JOURNEY_CHECKOUT='C:\Users\Kadir\Desktop\AI-DND-dilim3' python C:\Users\Kadir\Desktop\AI-DND-TOOLS\journey_real.py --scenarios rc13_dilim3d_real --runs 3` (`--yap` YOK; 2 ile çıkar). Kaba hesap: ≤14 söyleme adımı × 2 = ≤28 çağrı/koşu, 3 koşu ≈ **≤84**. Betiğin çağrı ve maliyet tahmini deftere.
- [ ] **Step 2: Koşul denetimi.** (a) tahmin ≤ 100; (b) o günün harcama günlüğü (`%LOCALAPPDATA%\AI-DND` harcama dosyası) + tahmin < 3 USD. Biri tutmazsa DUR, Kadir'e sor (`--runs 2` önerisiyle). Hedef klasör varsa DUR.
- [ ] **Step 3: Koş.** `… journey_real.py --scenarios rc13_dilim3d_real --runs 3 --max-calls 100 --yap --out C:\Users\Kadir\Desktop\AI-DND-b01-isolated\DILIM3D_GERCEK_KOSU` (`AI_DND_ROUTE_LOG` aynı klasörde `route.jsonl`). Betiğin yazdığı commit = `git -C C:/Users/Kadir/Desktop/AI-DND-dilim3 rev-parse HEAD`, değilse DUR. Sıfır tolerans ihlali (para) ya da çıkış kodu 4 → DUR, Kadir'e.
- [ ] **Step 4: Ölçüm** (`DILIM3D_GERCEK_KOSU\OZET.md` + defter): her QA maddesi için geçti/kaldı (#3, #4, #022, #7a, #5/#6, #12, #14) ve çalışma zamanı denetimleri (#1 Türkçe, #2b, #9, #166) — kalan her madde ya küçük takip görevi (kırmızı test önce; para/kayıt ise bağımsız inceleme) ya da sahipli park. Gerçek çağrı sayısı ve harcama.
- [ ] **Step 5: Dilim sonu tam paket.** `bash /c/Users/Kadir/Desktop/AI-DND-TOOLS/slot.sh 2 AI-DND-dilim3 par D3DFULL 3 2400 '^test_'` (arka planda, üst süre 2520 sn). Temel çizgiyle karşılaştır; yeni kırık "Bilinen kırıklar" kuralıyla izlenir.
- [ ] **Step 6: Bütün dal incelemesi (most capable).** `git diff <Görev 1 başı>..HEAD`; odak: para/kayıt/Geri Al görevleri (1, 2, 3, 4, 6) birlikte; onay listesindeki yeniden yazımlar. Bulgular düzeltilir, Step 5 yeniden.
- [ ] **Step 7: Devir.** HANDOFF: dal, commit listesi, yolculuk satırı (önce → sonra), gerçek koşu sonucu, onay listesi (**[GEVŞETME OLABİLİR]** işaretlileri ayrı), Ruling'ler, park'lar ve sahipleri, push/merge yok. Hafıza: `dilim3d-qa-fixes-20261110.md` + `MEMORY.md` tek satır. `cd C:/Users/Kadir/Desktop/AI-DND-dilim3 && graphify update .` (commit edilmez). Açık `bash`/`sleep` süreçleri kapatılır.
- [ ] **Step 8: Kadir'e rapor** (düz Türkçe, kısa): ne değişti, gerçek koşu, onay listesi, açık Kadir kararları.

---

## Kapsam dışı (Dilim 4 / park; görev yok)

| Madde | Neden | Sahip |
|---|---|---|
| #20 Mage Hand / Minor Illusion, #21 büyü hazırlama | Büyü çözücü Dilim 4 | Dilim 4 |
| #19 İngilizce savaş başlatma ("Yes", İngilizce darbe sözcükleri), zar izleri | Savaş başlatma Dilim 4; `_CLAIM_ACCEPTANCE_RE` bu yüzden dokunulmaz | Dilim 4 |
| XP, ölüm, NPC iyileştirme, ayrı han odası | Rapor kendisi dışlıyor / Dilim 4 | Dilim 4 |
| #8 Neverwinter Ormanı yolu (bölge yolculuğu), #8b İngilizce "leave through the north gate" anlatısı | Bölge rotaları Dilim 4; yalnız ipucu metni Görev 5'te | Dilim 4 |
| #13 kitabın rafa konması (nesne durumu) | Nesne durumu yazımı Dilim 4 | Dilim 4 |
| #2a görevlerin kabul gerektirmesi | Tasarım gereği; yalnız İngilizce "yes" Görev 3'te | — |
| #2c öğrenilen olgular | Tasarım gereği | — |
| Oda için ertesi geceyi peşin ödeme (#163–#165) | Dilim 4 konaklama | Dilim 4 |
| "Lütfen Türkçe yaz" uyarısı (D-1 a) | Kadir: eklenmez | park (Kadir) |
| Tam İngilizce eşlik (D-1 c): #1 İngilizce yeme, #133 İngilizce elma fiyatı, #17 Yap kipinde İngilizce rol sözcükleri, #134 dükkân sorusunun İngilizce tetiklenmesi | D-1 b dışı | park (Kadir) |
| #18 Söyle kipinde yürüyüş ipucu | Tasarım gereği; isteğe bağlıydı | park |
| #1, #2b, #9 (pazar `place_kind`), #166 | Çalışma zamanı denetimi Görev 11'de; kırmızıysa takip görevi | Görev 11 |

## Ruling'ler (plan yazarı; deftere aynen geçer)

- **R1** Aynı süre çifti bir kez, farklı miktar → açıklama (sorulur, toplanmaz) — "16 saat … 16 saat zaman ilerlesin" tekrar, "2 saat … 3 saat" belirsizlik — yanlışsa maliyeti: "1 saat ve sonra 1 saat daha" bir saat sayılır (oyuncu yeniden bekler; saat fazla ilerlemez, güvenli yön).
- **R2** Para da aynı kuralla: aynı `(sayı, birim)` bir satırda iki kez → bir kez (Türkçe dahil) — #022 iki cümlecikte aynı tutarı adlandırıyor; fazla para almak eksik almaktan kötü — yanlışsa maliyeti: "2 gümüş, sonra 2 gümüş daha" 20 bakır öder; oyuncu tekrar verir. **Kadir'e soru 1.**
- **R3** `father/sir/madam` `fillers`'a (hitap) — "Of course, Father" çıplak kabul olarak okunsun — yanlışsa maliyeti: veri satırı.
- **R4** `a/an` yalnız dakika/saat/gün/hafta önünde sayı — "a second time" yanlış bekleme olmasın — yanlışsa maliyeti: "wait a second" süre okunmaz (zaten anlamsız).
- **R5** Hedefsiz eşlik yalnız "birlikte/benimle/with me…" sözüyle; dönüş 30 dk, yalnız zamanla (oyuncu ayrılınca anında değil), savaşta yok; yeni isteğe bağlı NPC alanı `escort_return` — #158'de teşekkür edip ayrılmak eşlik isteği değil; kayıtlı alan olmadan dönüş yapılamaz — yanlışsa maliyeti: süre sabiti / sözcük listesi tek satır; alan kaldırılırsa eski kayıt yine yüklenir. **Kadir'e soru 2.**
- **R6** Burada-olma süzgeci ad + yer sözü birlikteliğine bakar, yalnız NPC sözünde — anlatıcı metnine dokunmaz, adsız "şurada oturuyor" (#150) bırakılır (kimin olduğu belirsiz) — yanlışsa maliyeti: #150 türü cümle kalır; Görev 11'de sayılır.
- **R7** Günlükte sayaç satırları `shops` listesine aynı alanlarla eklenir (bölüm adı değişmez, OpenAPI değişmez) — kod üretimi gerektirmeyen en küçük yol — yanlışsa maliyeti: UI'da ayrı bölüm istenirse küçük frontend görevi.
- **R8** Görev 4'te bütçe yetmezse satırın geri kalanı varış anlatımından öncelikli (varış Python yedeğine düşer) — oyuncunun istediği iş anlatıdan önemli — yanlışsa maliyeti: tek koşul.
- **R9** #166 ayrı görev değil, Görev 1'in kırmızı testi — aynı saat/dinlenme sahibi, aynı bağımsız inceleme — yanlışsa maliyeti: yok.
- **R10** Görev 7 bir sahibe birden çok küçük madde koyar (paketleme kuralı 5) ama her madde ayrı test sınıfına bağlıdır — tek diff, ucuz inceleme — yanlışsa maliyeti: bulgu çıkan madde paketten ayrılır.

## Öz-inceleme

- **Kapsam:** triyajın STILL-BROKEN satırları → #3 Görev 1; #4 Görev 2; #022 Görev 3; #7a Görev 4; #5/#6/#8a Görev 5; #12 Görev 6; #15/#16/#14/#11/#9 eski satır/#2d Görev 7; #10 Görev 8; #17 Görev 9; triyajın T9 çalışma zamanı denetimi + son kontrol Görev 11; yolculuklar Görev 10. D-1 b listesi: süre (1, 2), para (3), Athletics (7c), ad sorusu (7d), yes (3). Triyaj sırası korundu (T6 paketi bu planda Görev 7; T7/T8 → 8/9). Dışarıda kalan her şey "Kapsam dışı" tablosunda sahipli.
- **Ad tutarlılığı:** `DurationConflict`, `DURATION_CONFLICT`, `NO_ROUTE_LINE`, `_line_names_place`, `_asks_along`, `escort_return {home, at}`, `ESCORT_STAY_SECONDS`, `return_escorts`, `named_skill`, `_reads_english`, `without_no_name_claim`, `without_false_presence`, sayaç satırı `counter:<place_id>` — görevler arasında aynı yazım.
- **Review Focus:** beş satırın her biri bir göreve ve test adına bağlı (RF1: Görev 2 `test_english_words_that_are_not_durations`, `test_turkish_durations_unchanged`; RF2: Görev 3 `test_the_same_sum_named_twice_is_paid_once`, `test_022_pays_the_room_once`, Görev 4 `test_walk_then_pay_moves_coin_once`; RF3: Görev 2 `test_english_rest_only_no`, Görev 3 `test_english_no_hands_nothing`; RF4: Görev 5 `test_named_walks_still_walk`; RF5: Görev 6 `test_return_survives_reload`, `test_undo_takes_the_escort_back_whole`, `test_no_return_during_combat`).
- **Orantı:** kod gövdesi yok; yalnız imzalar, birebir metinler ve test iddiaları. Test yardımcılarının (`turn`, `snapshot`, `stand_in` …) gövdesi implementer'ın; var olan `fixtures.CampaignApiTests` ve ilgili modüllerin kurulumları kullanılır.
