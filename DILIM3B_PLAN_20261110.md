# Dilim 3b — Varış anlatımı (model yazar, Python doğrular) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking. Her implementer istemine `docs/agents/implementer-preamble.md` konur ve kullanılacak Superpowers becerileri (test-driven-development, verification-before-completion; Görev 4'te requesting-code-review) adıyla yazılır.

## KARARLAR (Kadir, 2026-11-10 — tasarımın bütün önerileri onaylandı)

- **S1 = evet.** 30 dakika içinde, iz (`marks`) yokken dönüşte model çağrılmaz; kısa Python satırı kalır. → Görev 3 (`wants_model`), Görev 5.
- **S2 = evet.** Yedek metinde ilk ziyarete de vakit satırı eklenir (düzeltilmiş satırlarla). → Görev 1.
- **S3 = evet.** Aynı satırda konuşma isteği varsa model çağrı bütçesini konuşma alır; varış Python yedeğine düşer. → Görev 3 (bütçe kuralı), Görev 4.
- **S4 = evet.** `grounded_action._enter` içindeki yetkili mekânlar (han/taverna) bu dilimde, aynı işlevle. → Görev 3 (`venue_scene`), Görev 4.
- **S5 = evet.** Model 2–4 cümle yazar: ilk ziyarette en çok 4, dönüşte en çok 3. → Görev 3.

---

**Goal:** Oyuncu yerel bir yere ya da yetkili bir mekâna vardığında (ilk ziyaret ya da ≥30 dk sonra dönüş) model, verilen yer/vakit/oradakilerden 2–4 cümlelik bir varış anlatımı yazar; Python bu metni mevcut doğrulayıcılarla onarır ya da düzeltilmiş Python yedeğine düşer, kayıtlı olgu satırlarını değiştirmeden arkasına ekler; dünya durumu model çağrısından hiç değişmez ve açık hava dönüşlerindeki "içeri/içerisi" hatası giderilir.

**Architecture:** Model önerir, Python doğrular ve kaydeder. `local_places.arrival_text` ikiye ayrılır: `arrival_parts` (bugünkü sırayla bütün durum yazımı + parçalar) ve ondan birleşen `arrival_text` (yedek; çıktı bugünküyle aynı, yalnız vakit satırı düzeltmesiyle). Yeni tek sahip `arrival_narration.py`: olgu paketi, kısa istem, `resolved_narration_scope(True)` içinde tek çağrı, bütçe kuralı, paket/biçim denetimi, `game.finalize_narration`, varlık satırı ve olgu satırlarının eklenmesi. İki yol (`game._local_place_turn`, `grounded_action._enter` — yetkili mekân dahil) yalnız bu modülü çağırır.

**Tech Stack:** Python 3 `unittest` (`IsolatedAsyncioTestCase`; pytest değil), FastAPI + httpx `ASGITransport`, Adım 2 yolculuk düzeneği (`ai-dnd/api/tests/journeys`), korumalı WSL test yuvaları (`AI-DND-TOOLS/slot.sh`), gerçek zincir betiği `AI-DND-TOOLS/journey_real.py`.

**Spec:** `C:\Users\Kadir\Desktop\AI-DND-dilim3\DILIM3B_VARIS_ANLATIMI_TASARIM_20261110.md` (bütünü) ve yukarıdaki KARARLAR. Dayanak bulgu: `C:\Users\Kadir\Desktop\AI-DND-dilim3\.superpowers\sdd\DILIM3_PLAN_20261109\arrival-narration-findings.md`. Yürütücü ikisini de okur.

## Kodda doğrulanan varsayımlar (2026-11-10, `AI-DND-dilim3` c65ddb37)

Önce `graphify query`/`explain`, sonra yalnız gösterilen satırlar okundu. Yürütücü işlev adıyla arar.

| # | Varsayım | Sonuç | Kanıt (işlev adı) | Plana etkisi |
|---|---|---|---|---|
| W1 | Varış metni tek işlevde | DOĞRU | `local_places.arrival_text` hem `record["visited"]`/`seen_at` yazar hem metni kurar; çağıranlar `game._local_place_turn` ve `grounded_action._enter` (ardından ikisi de `game._with_job_news`) | Görev 3 yazımı ve metni ayırır (`arrival_parts`); yazım bir kez, çağrıdan önce. |
| W2 | Yetkili mekân metni ayrı | DOĞRU | `grounded_action._enter` `PLACE_KINDS` dışı dal: "Kapıdan içeri giriyorsun. {ad} içindesin. {tarif}{İçeride … var / İçerisi sessiz.}"; ziyaret zamanı kaydı yok (yalnız `scene_state.scenes[id].last_visit_turn`) | Mekânda 30 dk kuralı uygulanamaz (Ruling R5). |
| W3 | Bütçe okunabilir | DOĞRU | `api.ollama_adapter.model_calls_left()` sayılan tur dışında `None`; aşımda adapter `RuntimeError("Model call budget exhausted.")` | Çağrıdan önce okunur; `None` → çağrı yok (Ruling R2). |
| W4 | Hata sınıfı | DOĞRU | Adapter hatayı `ModelFailure(phase)` olarak yazar; `api/main.py` `only_resolved_narration_failures` yalnız `resolved_narration` evresindeki hataları "yedek korundu" sayar, aksi hâlde turu geri alıp `ollama_unavailable` ile reddeder | Çağrı `resolved_narration_scope(True)` içinde (Görev 3). |
| W5 | `finalize_narration` yan etkileri | KISMEN | Dizgi döndürür; `_record_narration_safety` → `session.last_narration_safety` (`handling`: accepted/repaired/python_fallback; kaydedilmez), `recent_dm_narrations`'a ekler (kaydedilir, Geri Al anlık görüntüsünde), `npc_target` verilirse `record_npc_interaction` (dünya yazar) | `npc_target=None` geçilir (Ruling R4); kaynak `last_narration_safety["handling"]`'den okunur. |
| W6 | Desteksiz para `finalize` içinde süzülür | **ÇÜRÜTÜLDÜ** | `_narrated_money_can_lie` yalnız `interaction`/`world_interaction`/`narrative` ve `direct_response`'suz sonuçta çalışır; `travel`'da çalışmaz | Varış işlevi `town_knowledge.without_unbacked_money`'yi kendisi çağırır (Ruling R3). |
| W7 | Yolculuk sahte modeli çağrıyı türüyle ayırır | DOĞRU | `runner.call_kind` şema anahtarına bakar (`front`, `intent`, `spoken_text`, `steps`, `narration`); `ScriptedClient` `narration` türüne `_DEFAULT_NARRATION` verir; tanınmayan tür `unexpected` → "beklenmeyen model çağrısı" (her zaman yeni kırık) | Ayırt edici şema alanı `arrival` (Ruling R1); yazılmamış varış çağrısı `unexpected`'a girmeden hata verir. |
| W8 | Saat düzenekte kurulabilir | **YOK** | `SETUP_KEYS`'de saat yok; başlangıç saati kampanya tohumundan (`campaign_time._SEEDED_START_HOURS`); zaman "N saat bekliyorum" adımıyla ilerler (senaryo 36) | Görev 5 kurulum anahtarı `start_hour` ekler. |
| W9 | `action_result` HTTP yanıtında | **YOK** | `api/main.py` yalnız `narration` vb. döndürür; düzenek oturuma süreç içinden erişir (`read_observed`) | Teşhis ayrıca geçici `session.last_arrival_narration`'a yazılır (kaydedilmez; `last_narration_safety` emsali), gözlem `varis` onu okur (Ruling R8). |
| W10 | Konuşma isteği tespiti | DOĞRU | `grounded_action.spoken_request(text)`; `game._spoken_rest_of_turn` aynı işlevle karar verir | Bütçe kuralı aynı işlevi kullanır (yeni liste yok). |

## Global Constraints

- **Çalışma kopyası ve dal:** `C:\Users\Kadir\Desktop\AI-DND-dilim3`, dal `task/dilim3-world-behaviours-20261109`, taban c65ddb37. Başka çalışma kopyasına yazılmaz; aynı kopyada tek yazıcı. Push/merge yok (yalnız Kadir'in onayıyla). Commit mesajında atıf satırı yok.
- **Defter (ledger):** `C:\Users\Kadir\Desktop\AI-DND-dilim3\.superpowers\sdd\DILIM3B_PLAN_20261110\progress.md` (commit edilmez). Her görev: süre, düzeltme turu sayısı, Ruling'ler, park'lar, yeniden yazılan testler.
- **Test komutu:** `RUN <ETİKET> <SN> <modüller>` = `cd /c/Users/Kadir/Desktop/AI-DND-dilim3 && bash /c/Users/Kadir/Desktop/AI-DND-TOOLS/slot.sh 2 AI-DND-dilim3 test <ETİKET> <SN> <noktalı modüller>`. Yuva 2 doluysa 3. Bekleme döngülerinin üst süresi = `<SN>` + 120 sn.
- **Komşu set (atlanamaz, her görevin her koşusunda):** `NEIGHBOURS` = `api.tests.test_journey_runner api.tests.test_journey_report api.tests.test_journey_schema api.tests.test_journeys`.
- **Takımlar:** `PLACE` = `api.tests.test_local_place_travel api.tests.test_lr00_p3_local_place api.tests.test_npc_scene_places api.tests.test_place_consistency api.tests.test_house_door api.tests.test_front_proposal api.tests.test_narration_form api.tests.test_world_reactions`; `SAVE` = `api.tests.test_persistence_idempotency api.tests.test_lr00_p7_undo api.tests.test_dilim0_undo_text api.tests.test_campaign_persistence api.tests.test_stage10b_model_boundary`.
- `slot.sh` `ai-dnd content lib artifacts` altını stage eder: commit'ten önce `git status --short`, görev dışı her şey `git restore --staged <yol>`; yalnız Files listesindeki dosyalar `git add`.
- **Kod okuma:** önce `cd C:/Users/Kadir/Desktop/AI-DND-dilim3 && graphify query "<soru>"` (ya da `graphify explain "<ad>"`); ham dosya yalnız grafiğin ya da önceki okumanın gösterdiği satırlar için. Bu kural her alt ajan isteminde yazılı olur.
- **Sabit kasaba:** kampanya başlatan her yeni test `api/tests/town_seed.py` → `fixed_town(self, <tohum>)`; yolculukta `setup.campaign_seed`. Bu planın tohumları (başka yerde kullanılmıyor): birim/API testleri **4401** (Görev 4 `ArrivalWiring`), **4411** (Görev 4 `ArrivalUndoReplay`), **4421** (Görev 2 runner testi); senaryo 38 ve rc12 `campaign_seed` **38**.
- **Yasaklar:** yeni kelime listesi ya da regex doğrulayıcı yok (biçim denetimi — cümle sayısı, tırnak işareti — kelime değildir; çıktı metni tabloları veridir). Model yer, kişi, eşya, para, çıkış, görev yaratamaz; varışta `allow_new_*` kapalı. Reddetmek yerine onar. Yeni yapılandırma bayrağı yok. Yeni kalıcı kayıt alanı yok.
- **Dünya değişmezliği:** konum, `visited`, `seen_at`, yer/NPC/özellik yaratımı, saat, `turn_index` model çağrısından **önce** biter; çağrı yalnız metni seçer.
- **Model çağrısı:** tur başına ≤2 (`MAX_MODEL_CALLS_PER_TURN`); çağrı `model="qwen3:8b"` (adapterin beklediği ad), `think=False`, `options={"temperature": 0.6, "num_predict": 250}`. Büyük `system_prompt` gönderilmez.
- **Eski testlerin yeniden yazımı:** yalnız eşit sıkılıkta; her biri deftere (dosya, eski/yeni ad, eski/yeni beklenti, gerekçe) ve onay listesine. Sınırı yeniden tanımlayan her değişiklik **[GEVŞETME OLABİLİR]** diye işaretlenir; işaretli olan işi durdurmaz, işaretsiz gevşetme/atlama/silme durdurur. Planda olasılık **[YENİDEN YAZIM OLASI]** ile işaretli.
- **Yolculuk satırı:** her görevde "0 yeni kırık". Görev 1 başında temel çizgi deftere yazılır; her görev satırı onunla karşılaştırır.
- **Gerçek model çağrısı** yalnız Görev 6'da ve oradaki kuralla. Anahtar dosyaları (`C:\Users\Kadir\.aidnd-*-key`) okunmaz, yazdırılmaz.
- Örnek metinler (tasarım §2) oyun içeriği değildir: istemde, testte beklenen metin olarak ya da kodda kullanılmaz. Testlerdeki model cevapları bu plandaki uydurma cümlelerdir.
- **Bağımsız inceleme:** Görev 4 (kayıt, Geri Al, makbuz) en güçlü modelle. Görev 1 ve 2 ucuz kapsamlı yeniden inceleme; Görev 3 standart inceleme; Görev 5 ucuz.

## Review Focus

1. **Model hatası ya da zaman aşımı bütün turu reddeder** (çağrı `resolved_narration_scope` dışında kalır ya da istisna kaçar). Beklenen: HTTP 200, düzeltilmiş Python metni, dünya ve `messages` hatasız turla aynı. Testi: Görev 4 `test_a_failing_arrival_call_keeps_the_turn`.
2. **Bütçe taşar ve tur reddedilir** (ön okuma + sınıflandırıcı iki çağrıyı harcamışken varış üçüncüyü dener; ya da konuşma isteği olan satırda konuşma bütçesiz kalır). Beklenen: varış çağrı yapmaz, konuşma yapar, toplam ≤2. Testi: Görev 3 `test_no_call_when_the_budget_is_spent`, `test_a_spoken_request_keeps_the_last_call`; Görev 4 `test_walk_and_speak_line_gives_the_call_to_speech`.
3. **Oradaki kişi metinden kaybolur** (model kişiyi anmaz ya da yalnız rolüyle anar). Beklenen: herkese açık ad metinde yoksa Python'un "X burada. {etkinlik}" satırı eklenir; varsa tekrar edilmez. Testi: Görev 3 `test_presence_line_is_added_only_when_the_name_is_missing`.
4. **Kayıtlı olgular düşer ya da değişir** (iş haberi, yerel sorun, iç kapı, iz, düşenler satırı modelin metnine karışır ya da kaybolur). Beklenen: olgu satırları model metninin arkasında birebir ve bir kez. Testi: Görev 3 `test_fact_lines_follow_the_model_text_unchanged`; Görev 4 `test_job_news_follows_the_model_text`.
5. **Model uydurması kalır** (kayıtsız kişi adı, desteksiz para, tırnaklı söz, 5+ cümle) ya da dünya durumuna sızar. Beklenen: güvensiz cümle atılır ya da Python yedeği; dünya durumu çağrısız koşuyla aynı. Testi: Görev 3 `test_unsafe_model_text_is_repaired_or_replaced` (alt testler) ve `test_world_is_identical_with_and_without_the_call`.

---

### Task 1: Açık hava vakit satırı hatası + ilk ziyaret vakit satırı (yedek)
**Model:** cheap

**Files:**
- Modify: `ai-dnd/local_places.py` (`_TIME_OF_DAY_LINES` yanına `_OPEN_AIR_TIME_LINES`; `arrival_text` vakit satırı seçimi ve ilk ziyaret vakit satırı)
- Test: `ai-dnd/api/tests/test_narration_form.py` (yeni sınıf `OpenAirClock`; `OpenAirArrival` aynen kalır)

**Interfaces:**
- Produces: `local_places._OPEN_AIR_TIME_LINES = {"dawn": "Şafağın soluk ışığı çevreye yayılıyor.", "day": "Gün ışığı her yeri aydınlatıyor.", "evening": "Akşamın loşluğu çökmeye başlamış.", "night": "Gece olmuş; çevre karanlık ve sessiz."}` (birebir). Seçim: `spec.get("open_air") or spec.get("outdoors")` → açık hava sözlüğü, aksi hâlde `_TIME_OF_DAY_LINES` (değişmez).
- Kural: (i) dönüş, `away >= AWAY_SECONDS`, saat var → seçilen sözlükten satır (bugünkü yer). `outdoors` dönüşü bugünkü gibi satır almaz. (ii) **ilk ziyaret** ve saat var → seçilen sözlükten satır, tariften hemen sonra (özellik satırından önce); `outdoors` ilk ziyaret dahil (Ruling R6). Saat yoksa hiçbir yerde satır yok.

**Senaryolar:** değişiklik beklenmez; 35 "karşına çıkıyor" `startswith` korunur.

- [ ] **Step 0: Temel çizgi.** `RUN D3B0 1800 <PLACE> <NEIGHBOURS>`. Yolculuk satırını ve kırılanları deftere yaz (her görevin karşılaştırma tabanı).
- [ ] **Step 1: Write the failing tests**

```python
import campaign_time

def clocked(kind, name, hour):
    record = {"id": "p", "name": name, "place_kind": kind, "description": "Tarif."}
    world = {"locations": {"p": record}, "npcs": [], "flags": {}}
    campaign_time.initialize(world)
    world["campaign_time"]["start_second"] = hour * 3600
    return world, record

def back_after(world, record, seconds):
    local_places.arrival_text(world, record, None, None, first_visit=True)
    world["campaign_time"]["elapsed_seconds"] += seconds
    return local_places.arrival_text(world, record, None, None, first_visit=False)

class OpenAirClock(unittest.TestCase):
    def test_open_air_return_never_says_inside(self):
        for kind in ("harbor", "market", "graveyard"):
            for hour in (6, 12, 18, 22):
                with self.subTest(kind=kind, hour=hour):
                    world, record = clocked(kind, "Yer", hour)
                    text = back_after(world, record, 1800)
                    self.assertNotIn("içeri", text); self.assertNotIn("içerisi", text)
                    self.assertTrue(text.startswith("Yeniden buradasın: Yer."), text)
    def test_open_air_return_line_is_the_period_line(self):
        world, record = clocked("harbor", "Yer", 22)          # 22:00 + 30 min is still night
        self.assertIn("Gece olmuş; çevre karanlık ve sessiz.", back_after(world, record, 1800))
    def test_a_building_keeps_its_inside_period_line(self):
        world, record = clocked("smithy", "Demirhane", 22)
        self.assertIn("Gece olmuş; içerisi loş ve sessiz.", back_after(world, record, 1800))
    def test_first_visit_tells_the_period_after_the_description(self):
        world, record = clocked("graveyard", "Mezarlık", 18)
        text = local_places.arrival_text(world, record, None, None, first_visit=True)
        self.assertTrue(text.startswith("Mezarlık karşına çıkıyor. Tarif. Akşamın loşluğu çökmeye başlamış."), text)
    def test_first_visit_inside_a_building_uses_the_inside_line(self):
        world, record = clocked("smithy", "Demirhane", 6)
        self.assertIn("Tarif. Şafağın soluk ışığı içeri süzülüyor.",
                      local_places.arrival_text(world, record, None, None, first_visit=True))
    def test_short_return_and_outdoors_return_have_no_period_line(self):
        world, record = clocked("harbor", "Yer", 12)
        self.assertNotIn("Gün ışığı", back_after(world, record, 600))
        world, record = clocked("waystation", "Han Yolu", 12)
        self.assertNotIn("Gün ışığı", back_after(world, record, 7200))
    def test_no_clock_no_period_line(self):
        world, record = harbor_world()
        text = local_places.arrival_text(world, record, None, None, first_visit=True)
        self.assertEqual(text, "Liman İskelesi karşına çıkıyor. Tuzlu rüzgâr.")
```

- [ ] **Step 2: Run to verify they fail.** `RUN D3B1 600 api.tests.test_narration_form`. Beklenen: FAIL (dönüşte "içeri", ilk ziyarette satır yok); `test_no_clock_no_period_line` ve `OpenAirArrival` geçer.
- [ ] **Step 3: Implement** sözlük ve iki seçim noktası (`arrival_text` içinde; bu görevde bölme yok).
- [ ] **Step 4: Run to verify they pass.** `RUN D3B1 1800 api.tests.test_narration_form <PLACE> <NEIGHBOURS>`. Beklenen: `OK`; yolculuk satırı temel çizgiyle aynı. İlk ziyaret metnini birebir sabitleyen eski test/senaryo kırılırsa **[YENİDEN YAZIM OLASI]**: beklenen metne yeni vakit satırı eklenir (aynı sıkılık; deftere).
- [ ] **Step 5: Ucuz yeniden inceleme** (yalnız bu diff; odak: "içeri" sözlüğü kapalı mekânda kaldı mı, `outdoors` dönüşü değişmedi mi).
- [ ] **Step 6: Commit.** `git commit -m "Arrival fallback: open-air places get their own time-of-day lines (never 'inside'), and a first visit tells the time of day too"`

### Task 2: Sahte model envanteri ve düzenekte varış çağrı türü
**Model:** standard

**Files:**
- Modify: `ai-dnd/api/tests/journeys/runner.py` (`call_kind`, `ScriptedClient.chat`, `SCRIPT_KEYS`, `NarratorInput`, `read_observed`), `ai-dnd/api/tests/journeys/schema.py` (`EXPECT_KEYS` += `varis`; değer denetleyicisi)
- Test: `ai-dnd/api/tests/test_journey_runner.py`, `ai-dnd/api/tests/test_journey_schema.py`
- Create (commit edilmez): sonda betiği scratchpad'de; envanter deftere

**Interfaces:**
- Produces:
  - `runner.call_kind(schema)`: şemada `arrival` anahtarı varsa `"arrival"` (öteki anahtarlardan **önce** bakılır; varış şeması `narration` anahtarını da taşır). Varış şemasını Görev 3 üretir (`arrival_narration.SCHEMA`); bu görev testte aynı biçimi elle kurar: `{"type": "object", "properties": {"narration": {"type": "string"}, "world_updates": {...}, "lore_claims": {...}, "arrival": {"type": "boolean"}}}`.
  - `SCRIPT_KEYS` += `"arrival"` (str: modelin varış metni; ya da `{"narration": str, "world_updates": dict, "lore_claims": list}` — bozuk paket denemek için, yazıldığı gibi döner).
  - `ScriptedClient.chat`, `arrival` türünde: script `arrival` taşıyorsa onu `{"narration": …, "world_updates": {}, "lore_claims": []}` olarak döner; taşımıyorsa `self.kinds.append("arrival_unscripted")` ve `RuntimeError("varış yazılmadı")` atar — `unexpected`'a **yazmaz** (yazılmamış varış = model hatası = Python yedeği; mevcut senaryolar değişmez).
  - `NarratorInput`: `arrival` çağrılarını sayar (`arrival_calls() -> int`); mesajları `anlaticiya_giden`'e **girmez** (bugünkü anlatıcı beklentileri değişmez).
  - `expect.varis: {"cagri"?: int, "kaynak"?: "model" | "python" | null}`: `cagri` adımın varış çağrısı sayısı (`NarratorInput.arrival_calls()`; gerçek zincirde de çalışır), `kaynak` oturumun geçici `last_arrival_narration["source"]`'u (adım başında düzenek `None` yapar; Görev 4 yazar; yoksa `None`). Durum değildir: `_NOT_STATE`'e eklenir.
- `real_run._step_calls` **değişmez** (söyleme adımı zaten 2 çağrı sayılır = tur tavanı; Ruling R9).

**Senaryolar:** değişiklik yok; satır temel çizgiyle aynı.

- [ ] **Step 1: Envanter (sonda, commit edilmez).** Scratchpad'e bir sonda yaz: `local_places.arrival_text` ve `grounded_action._enter`'i saran (dönen metne dokunmayan) bir sarmalayıcı, her çağrıda o anki test kimliğini ve `game.ollama.chat`'in / `app.state.ollama_adapter._client`'in sınıf adını kaydeder. `game.ollama.chat`'i ya da adapter istemcisini yamalayan test dosyalarını (`graphify query "tests that patch game.ollama.chat"`, sonra `grep -l "ollama"` `ai-dnd/api/tests/test_*.py`) bu sondayla koş. Deftere tablo: test kimliği, sahte istemci sınıfı, sahtenin bilinmeyen şemaya davranışı (`narration`'a cevap verir / hata atar / sayar), sayılan tur içinde mi (adapter üzerinden mi). Sınıflama: **(A)** API üzerinden ve sahte her şemaya `narration` cevaplar → Görev 4'te metin değişebilir; **(B)** hata atar → yedek, değişmez (çağrı sayısını sabitleyen varsa A gibi izlenir); **(C)** sayılmayan tur (doğrudan `game`) → çağrı yok (Ruling R2), değişmez. A listesi Görev 4'ün yeniden yazım adayıdır.
- [ ] **Step 2: Write the failing tests**

```python
# test_journey_schema.py
def test_varis_is_an_expect_key_and_its_values_are_checked(self):
    self.assertIn("varis", EXPECT_KEYS)
    for bad in ({"varis": {"cagri": "1"}}, {"varis": {"kaynak": "gpt"}}, {"varis": {"bilinmeyen": 1}}, {"varis": 1}):
        with self.subTest(bad=bad), self.assertRaises(ScenarioError):
            load_scenario(write_scenario(small_scenario(steps=[{"say": "x", "expect": bad}])))
def test_arrival_is_a_script_key(self):
    loaded = load_scenario(write_scenario(small_scenario(steps=[{"say": "x", "script": {"arrival": "Metin."}}])))
    self.assertEqual(loaded.steps[0].script["arrival"], "Metin.")

# test_journey_runner.py
ARRIVAL_SCHEMA = {"type": "object", "properties": {"narration": {"type": "string"}, "world_updates": {"type": "object"},
                                                   "lore_claims": {"type": "array"}, "arrival": {"type": "boolean"}}}
def test_the_arrival_call_is_its_own_kind(self):
    self.assertEqual(call_kind(ARRIVAL_SCHEMA), "arrival")
    self.assertEqual(call_kind({"properties": {"narration": {}}}), "narration")
def test_a_scripted_arrival_answers_with_the_script(self):
    client = ScriptedClient({"arrival": "Sis kalkmamış."})
    packet = json.loads(client.chat(format=ARRIVAL_SCHEMA)["message"]["content"])
    self.assertEqual(packet, {"narration": "Sis kalkmamış.", "world_updates": {}, "lore_claims": []})
def test_an_unscripted_arrival_call_falls_back_quietly(self):
    client = ScriptedClient({"narration": "Başka."})
    with self.assertRaises(RuntimeError):
        client.chat(format=ARRIVAL_SCHEMA)
    self.assertEqual(client.unexpected, [])
    self.assertEqual(client.kinds, ["arrival_unscripted"])
def test_arrival_calls_are_counted_and_kept_out_of_the_narrator_input(self):
    told = NarratorInput(ScriptedClient({"arrival": "A."}).chat)
    told(format=ARRIVAL_SCHEMA, messages=[{"role": "user", "content": "olgular"}])
    self.assertEqual(told.arrival_calls(), 1)
    self.assertIsNone(told.text())
async def test_varis_reads_the_sessions_arrival_diagnostic(self):
    with fixed_town(self, 4421):
        campaign = await self.create_campaign()
    sid = campaign["session_id"]
    self.manager.get(sid).game_session.last_arrival_narration = {"source": "model", "reason_code": None}
    self.assertEqual(read_observed(self, sid)["varis"]["kaynak"], "model")
```

- [ ] **Step 3: Run to verify they fail.** `RUN D3B2 600 api.tests.test_journey_schema api.tests.test_journey_runner`. Beklenen: FAIL.
- [ ] **Step 4: Implement** yukarıdaki Produces. `test_journey_schema` sabit anahtar kümesi testi güncellenir **[YENİDEN YAZIM OLASI]** (deftere).
- [ ] **Step 5: Run to verify they pass.** `RUN D3B2 1200 <NEIGHBOURS> api.tests.test_journey_real_run`. Beklenen: `OK`; yolculuk satırı temel çizgiyle aynı.
- [ ] **Step 6: Ucuz yeniden inceleme** (odak: yazılmamış varış hiçbir senaryoyu "beklenmeyen model çağrısı" ile kırmıyor; `anlaticiya_giden` değişmedi).
- [ ] **Step 7: Commit.** `git commit -m "Journey harness: the arrival narration call is its own kind (unscripted means a model failure, so old scenarios keep the Python text), and a step can expect how many arrival calls ran and whose text won"`

### Task 3: `arrival_narration`: tek varış işlevi (bağlantısız)
**Model:** most capable

**Files:**
- Modify: `ai-dnd/local_places.py` (`arrival_parts` yeni; `arrival_text` = parçaların birleşimi)
- Create: `ai-dnd/arrival_narration.py`
- Test: `ai-dnd/api/tests/test_arrival_narration.py` (yeni)

**Interfaces:**
- Consumes: Görev 1 sözlükleri; `game.finalize_narration`, `game.NARRATOR_VOICE`, `game._dm_response_schema_for_turn(narration_only=True)`, `game._extract_json_object`, `game.ollama_response_content`, `game.ollama`, `game._with_job_news`, `api.ollama_adapter.model_calls_left`, `api.model_phase.resolved_narration_scope`, `grounded_action.spoken_request`, `town_knowledge.without_unbacked_money`, `living_world.public_npc_name`, `living_world.public_scene_people`, `campaign_time.public_time`.
- Produces:
  - `local_places.arrival_parts(world, record, npc, feature, *, first_visit) -> dict` — bugünkü `arrival_text`'in bütün yazımı (`visited`, `seen_at`) ve şu anahtarlar: `place_id`, `name`, `noun` (`PLACE_KINDS[kind]["noun"]`), `description`, `feature` (özellik tarifi ya da `None`), `form` (`"open_air"` | `"outdoors"` | `"indoor"`), `burning` (bool), `visit` (`"first"` | `"return"`), `away_seconds` (int), `clock` (`public_time` sonucu ya da `None`), `present` (`[{"name": public_npc_name, "activity": str}]` — bugünkü varlık koşuluyla), `fallback` (selam/dönüş satırı + tarif + vakit + özellik + varlık satırı; bugünkü sıra), `presence_line` (`"X burada. {etkinlik}"` ya da `""`), `facts_line` (iç kapı + `local_issue` + `marks` + `fallen.scene_line`; bugünkü sıra), `wants_model` (bool: ilk ziyaret, ya da `burning`, ya da `away_seconds >= AWAY_SECONDS`, ya da `marks` dolu; `outdoors` dönüşü de bu kurala uyar).
  - `local_places.arrival_text(...)` = `" ".join` (`fallback`, `facts_line`) — Görev 1 çıktısıyla **birebir** aynı (test bunu sabitler).
  - `arrival_narration.SCHEMA`: `_dm_response_schema_for_turn(narration_only=True)`'nin derin kopyası + `properties["arrival"] = {"type": "boolean"}` (zorunlu değil; Ruling R1).
  - `arrival_narration.RULES` (birebir): `"Bir yere varışı anlat. Yalnız verilen yeri, verilen vakti ve oradakileri kullan. İlk ziyarette en çok 4, dönüşte en çok 3 cümle yaz. Verilen vakit dışında vakit söyleme; vakit verilmediyse vakitten söz etme. Havadan söz etme. Yeni kişi, eşya, çıkış, yol, ücret, para ya da görev ekleme. Tırnak içinde konuşma yazma. Oyuncu adına karar, söz ya da duygu yazma. Soru sorma, seçenek sunma. Model, veri, kayıt ya da Python'dan söz etme. world_updates ve lore_claims boş kalsın; yalnız narration yaz."`
  - `arrival_narration.facts(scene, messages) -> dict` (modele giden olgular; JSON): `{"yer": {"tur": noun, "ad", "tarif", "ozellik"?, "bicim": form, "yaniyor": burning}, "zaman"?: {"gun": day_index, "vakit": public_time'ın Türkçe dönem adı} (saat yoksa anahtar yok), "ziyaret": "ilk" | "dönüş", "yokluk"? (yalnız dönüşte, `ABSENCE` tablosundan), "oradakiler"?: [{"ad", "etkinlik"?}] (boşsa anahtar yok), "son_anlatim"?: son assistant mesajının ilk 400 karakteri}`. Çıkış, hava, kese, görev, iş haberi, `facts_line` **verilmez**.
  - `arrival_narration.ABSENCE = ((1800, "kısa bir süre"), (6 * 3600, "birkaç saat"), (24 * 3600, "yarım günü aşkın"), (48 * 3600, "bir gün kadar"))`, üstü `"birkaç gün"` (çıktı tablosu; Ruling R13).
  - `arrival_narration.venue_scene(world, record, people) -> dict` (yetkili mekân): aynı anahtarlar; `form="indoor"`, `visit` çağıranın `seen_before`'undan, `away_seconds=None`, `wants_model=True` (Ruling R5), `fallback` = bugünkü `"Kapıdan içeri giriyorsun. {ad} içindesin. {tarif}{ İçeride … var. | İçerisi sessiz.}"` (birebir), `presence_line` = `" İçeride … var."` kısmı (kimse yoksa `""`), `facts_line=""`, `present` = `public_npc_name` listesi.
  - `arrival_narration.narrate(game, scene, *, player_input, messages) -> tuple[str, dict]` — sıra (kod gövdesi implementer'ın; sıra plandır):
    1. `not scene["wants_model"]` → yedek, `reason_code="short_return"`.
    2. `left = model_calls_left()`; `None` → yedek `"no_counted_turn"` (Ruling R2). `need = 2 if grounded_action.spoken_request(player_input) else 1`; `left < need` → yedek, `"speech_first"` (konuşma isteği varsa) ya da `"no_budget"`.
    3. `with resolved_narration_scope(True):` `game.ollama.chat(model="qwen3:8b", messages=[{"role": "system", "content": "Narrate only the supplied arrival.\n" + game.NARRATOR_VOICE + "\n" + RULES}, {"role": "user", "content": json.dumps(facts, ensure_ascii=False)}], format=SCHEMA, think=False, options={"temperature": 0.6, "num_predict": 250})`; her istisna → yedek `"model_error"` (`calls=1`).
    4. Paket sözlük değil ya da `narration` dizgi değil → `"invalid_packet"`; `world_updates` değerlerinden biri dolu ya da `lore_claims` dolu → `"MODEL_WORLD_PROPOSAL_REJECTED"`.
    5. Biçim: cümlelere böl (var olan bölücü: `game`'deki tırnağı koruyan bölücü varsa o, yoksa `grounded_action._dedupe_sentences`'ın deseni); tırnak işareti (`“ ” "`) içeren cümle atılır; ilk ziyarette 4, dönüşte 3 cümleden sonrası kesilir; `town_knowledge.without_unbacked_money` (Ruling R3); boş → `"empty"`.
    6. `game.finalize_narration(text, player_input, None, action_result={"action": "travel", "status": "resolved", "success": True, "target_id": scene["place_id"], "state_changes": ["location"]}, resolved_fallback_response=scene["fallback"])`; `handling = session.last_narration_safety["handling"]`; `accepted`/`repaired` → kaynak model, aksi hâlde kaynak python ve `reason_code` = o kararın kodu.
    7. Kaynak modelse: `present`'teki bir ad metinde geçmiyorsa `presence_line` eklenir (bir kez).
    8. Sonuç = metin + `facts_line` (boşlukla, boşlar atlanır).
    Dönüş: `(text, {"source": "model" | "python", "reason_code": str | None, "calls": 0 | 1})`; ayrıca `session.last_arrival_narration` = aynı sözlük (geçici; Ruling R8). Yedek her durumda `scene["fallback"] + facts_line`'dır.
  - `arrival_narration.arrive(game, world, record, npc, feature, *, first_visit, player_input, messages) -> tuple[str, dict]` = `arrival_parts` → `narrate` → `game._with_job_news(world, record["id"], text)`. İki yolun tek giriş noktası (PLACE_KINDS).

- [ ] **Step 1: Doğrulayıcı keşfi (tasarım §4.6).** `graphify explain "_narration_safety_decision"`; `travel` sahne türünde hangi denetimlerin koştuğunu (kayıtsız kişi adı, kapı, NPC geçmiş iddiası, oyuncu adına söz, desteksiz lore) deftere yaz. Eksik kalan denetim için yeni liste yazılmaz; `Ruling:` deftere.
- [ ] **Step 2: Write the failing tests** — `test_arrival_narration.py`. Fikstür: `test_interaction_adventure.session()` ile bağlanmış bir oturum, oturum dünyasına `local_places.create_local_place` ile bir mezarlık (graveyard) ve `furnish` ile kişi; `game.ollama` sahte istemciyle yamalı (`answer` dizgi ya da istisna; çağrılarını sayar); `counted_turn(used)` yardımcısı `api.ollama_adapter._MODEL_CALLS`'u `["x"] * used` yapar ve geri alır.

```python
class Parts(unittest.TestCase):
    def test_arrival_text_is_the_parts_joined(self):                 # same world twice: text equals fallback + facts
        for first in (True, False):
            with self.subTest(first=first):
                a, b = self.twin_worlds()
                parts = local_places.arrival_parts(a.world, a.record, a.npc, None, first_visit=first)
                self.assertEqual(local_places.arrival_text(b.world, b.record, b.npc, None, first_visit=first),
                                 " ".join(p for p in (parts["fallback"], parts["facts_line"]) if p))
    def test_short_return_does_not_want_the_model(self):
        parts = self.return_after(600)
        self.assertFalse(parts["wants_model"])
        self.assertTrue(self.return_after(1800)["wants_model"])

class Narrate(unittest.TestCase):
    def test_accepted_text_leads_and_facts_follow(self):
        text, info = self.narrate(answer="Taşların arasında rüzgâr dolaşıyor. Otlar hışırdıyor.")
        self.assertTrue(text.startswith("Taşların arasında rüzgâr dolaşıyor."), text)
        self.assertEqual(info, {"source": "model", "reason_code": None, "calls": 1})
    def test_fact_lines_follow_the_model_text_unchanged(self):
        scene = self.scene(local_issue=True, marks=True)               # record carries a local_issue and a bold_acts mark
        text, _ = self.narrate(scene=scene, answer="Rüzgâr esiyor.")
        self.assertTrue(text.endswith(scene["facts_line"]), text)
        self.assertEqual(text.count(scene["facts_line"]), 1)
    def test_presence_line_is_added_only_when_the_name_is_missing(self):
        scene = self.scene()
        name = scene["present"][0]["name"]
        without, _ = self.narrate(scene=scene, answer="Rüzgâr esiyor.")
        self.assertIn(scene["presence_line"], without)
        with_name, _ = self.narrate(scene=self.scene(), answer=f"{name} toprağı düzlüyor.")
        self.assertNotIn(" burada. ", with_name)
    def test_unsafe_model_text_is_repaired_or_replaced(self):
        cases = {
            "world_updates": {"narration": "Rüzgâr.", "world_updates": {"create_npcs": [{"name": "Zed"}]}, "lore_claims": []},
            "unregistered_person": "Rüzgâr esiyor. Torvald adında bir adam seni bekliyor.",
            "money": "Rüzgâr esiyor. Yerde 5 altın parlıyor.",
            "quoted_speech": "Rüzgâr esiyor. “Hoş geldin,” diyor biri.",
            "too_long": "Bir. İki. Üç. Dört. Beş. Altı.",
            "empty": "",
        }
        for case, answer in cases.items():
            with self.subTest(case=case):
                text, info = self.narrate(answer=answer)
                for bad in ("Torvald", "5 altın", "“Hoş geldin", "Beş."):
                    self.assertNotIn(bad, text)
                if case in ("world_updates", "empty"):
                    self.assertEqual(info["source"], "python")
                    self.assertTrue(text.startswith(self.scene()["fallback"][:20]))
    def test_world_is_identical_with_and_without_the_call(self):
        called, uncalled = self.twin_sessions()
        self.narrate(session=called, answer="Rüzgâr esiyor.")
        self.narrate(session=uncalled, answer=RuntimeError("down"))
        self.assertEqual(called.world_state, uncalled.world_state)
    def test_a_model_error_gives_the_fallback(self):
        scene = self.scene()
        text, info = self.narrate(scene=scene, answer=RuntimeError("down"))
        self.assertEqual(text, " ".join(p for p in (scene["fallback"], scene["facts_line"]) if p))
        self.assertEqual((info["source"], info["reason_code"], info["calls"]), ("python", "model_error", 1))
    def test_the_call_is_resolved_narration(self):
        phases = []
        self.narrate(answer=lambda **kw: phases.append(model_phase.ModelFailure("X").phase) or "Rüzgâr.")
        self.assertEqual(phases, ["resolved_narration"])
    def test_no_call_when_the_budget_is_spent(self):
        _, info = self.narrate(used=2, answer="Rüzgâr.")
        self.assertEqual((info["calls"], info["reason_code"]), (0, "no_budget"))
    def test_a_spoken_request_keeps_the_last_call(self):
        _, info = self.narrate(used=1, player_input="mezarlığa gidip bir kürek istiyorum", answer="Rüzgâr.")
        self.assertEqual((info["calls"], info["reason_code"]), (0, "speech_first"))
        _, info = self.narrate(used=0, player_input="mezarlığa gidip bir kürek istiyorum", answer="Rüzgâr.")
        self.assertEqual(info["calls"], 1)
    def test_no_counted_turn_no_call(self):
        _, info = self.narrate(used=None, answer="Rüzgâr.")
        self.assertEqual((info["calls"], info["reason_code"]), (0, "no_counted_turn"))
    def test_short_return_makes_no_call(self):
        _, info = self.narrate(scene=self.return_after(600), answer="Rüzgâr.")
        self.assertEqual((info["calls"], info["reason_code"]), (0, "short_return"))
    def test_the_prompt_carries_time_place_people_and_no_exits(self):
        sent = self.sent_messages(hour=18)
        facts = json.loads(sent[1]["content"])
        self.assertEqual(facts["ziyaret"], "ilk"); self.assertIn("zaman", facts); self.assertIn("oradakiler", facts)
        for absent in ("cikislar", "hava", "kese", "gorevler"):
            self.assertNotIn(absent, facts)
        self.assertNotIn("zaman", json.loads(self.sent_messages(hour=None)[1]["content"]))
        self.assertIn(arrival_narration.RULES, sent[0]["content"])
    def test_a_venue_scene_keeps_todays_fallback(self):
        scene = arrival_narration.venue_scene(self.world(), self.inn_record(), [])
        self.assertEqual(scene["fallback"], f"Kapıdan içeri giriyorsun. {self.inn_record()['name']} içindesin. "
                                            f"{self.inn_record()['description']} İçerisi sessiz.")
```
`twin_worlds`/`twin_sessions` aynı kurulumu derin kopyayla iki kez kurar. `unregistered_person` alt testi, Step 1 keşfi o kontrolün `travel`'da koşmadığını gösterirse beklentisi değiştirilmez; bulgu deftere `Ruling` + Kadir'e soru olarak düşer (yeni liste yazılmaz).

- [ ] **Step 3: Run to verify they fail.** `RUN D3B3 600 api.tests.test_arrival_narration`. Beklenen: FAIL (modül yok).
- [ ] **Step 4: Implement** `arrival_parts`, `arrival_text` yeniden birleşimi, `arrival_narration.py`. `GameSession.__init__`'e `self.last_arrival_narration = None` (geçici; `last_narration_safety`'nin yanında; kayda girmez). Bu görevde çağıranlara bağlanmaz.
- [ ] **Step 5: Run to verify they pass.** `RUN D3B3 1800 api.tests.test_arrival_narration <PLACE> <NEIGHBOURS>`. Beklenen: `OK`; yolculuk satırı aynı (bağlantı yok, metin aynı).
- [ ] **Step 6: Standart inceleme** (odak: Review Focus 3–5; `arrival_text` çıktısı değişmedi; `finalize_narration`'a `npc_target` gitmiyor).
- [ ] **Step 7: Commit.** `git commit -m "Arrival narration: one function proposes a short scene from what Python already knows, checks it with the narrator's own repairs, keeps the present person and the recorded facts, and falls back to the Python text"`

### Task 4: Bağlama (iki yol + yetkili mekân), tekrar/Geri Al/yükleme — **BAĞIMSIZ İNCELEME**
**Model:** standard (inceleme adımı: most capable)

**Files:**
- Modify: `ai-dnd/game.py` (`_local_place_turn`: `arrival_text` + `_with_job_news` çifti yerine `arrival_narration.arrive`; `model_calls` = `info["calls"]`; `action_result["arrival_narration"] = {"source", "reason_code"}`), `ai-dnd/grounded_action.py` (`_enter`: PLACE_KINDS dalı `arrival_narration.arrive`, yetkili mekân dalı `arrival_narration.narrate(venue_scene(...))` — `prefix` ve kapı açma cümlesi (`opened`) metnin önünde kalır; receipt'e `arrival_narration=…`; `_Run.arrival_calls`; `_bookkeeping` dönen `model_calls` = `run.model_calls + run.arrival_calls`; `_finish` ilk receipt'in `arrival_narration`'ını üst `action_result`'a kopyalar; `grounding.source`/`grounding.model_calls` **değişmez** (Ruling R7))
- Test: `ai-dnd/api/tests/test_arrival_wiring.py` (yeni); Görev 2 A listesindeki testler **[YENİDEN YAZIM OLASI]**

**Interfaces:**
- Consumes: Görev 3 `arrival_narration.arrive`, `narrate`, `venue_scene`, `SCHEMA`; Görev 2 envanteri.
- Produces: varış turlarında `action_result["arrival_narration"]`; `session.last_arrival_narration`. Kayıt şeması değişmez.

- [ ] **Step 1: Write the failing tests** — `test_arrival_wiring.py`. Sınıflar `fixtures.CampaignApiTests.asyncSetUp/asyncTearDown`'ı kullanır (`test_narration_form.GoalTurnStillTells` gibi); `ArrivalWiring` `fixed_town(self, 4401)`, `ArrivalUndoReplay` `fixed_town(self, 4411)`. Sahte istemci (`ArrivalClient`) adapterin `_client`'ına konur: `arrival` şemasına verilen metni ya da istisnayı döner, sınıflandırıcı/ön okuma/konuşmayı senaryo düzeneğinin `ScriptedClient` kalıbıyla cevaplar, çağrı türlerini sayar.

```python
class ArrivalWiring(unittest.IsolatedAsyncioTestCase):
    async def test_local_place_walk_is_told_by_the_model(self):          # game._local_place_turn path
        reply = await self.turn("demirhaneye gidiyorum", arrival="Ocak harlı yanıyor.")
        self.assertEqual(reply.status_code, 200)
        self.assertTrue(reply.json()["narration"].startswith("Ocak harlı yanıyor."))
        self.assertEqual(self.session().last_arrival_narration["source"], "model")
    async def test_grounded_entry_uses_the_same_function(self):          # grounded_action._enter, PLACE_KINDS branch
        await self.stand_at_front_of_a_local_place()
        reply = await self.turn("içeri giriyorum", arrival="Ocak harlı yanıyor.")
        self.assertTrue(reply.json()["narration"].startswith("Ocak harlı yanıyor."))
    async def test_inn_entry_is_told_by_the_model(self):                 # authorised venue branch
        await self.stand_at_the_inn_door()
        reply = await self.turn("hana giriyorum", arrival="İçerisi sıcak ve gürültülü.")
        self.assertIn("İçerisi sıcak ve gürültülü.", reply.json()["narration"])
        self.assertNotIn("Kapıdan içeri giriyorsun.", reply.json()["narration"])
    async def test_a_failing_arrival_call_keeps_the_turn(self):
        reply = await self.turn("demirhaneye gidiyorum", arrival=RuntimeError("down"))
        self.assertEqual(reply.status_code, 200)
        self.assertIn("karşına çıkıyor", reply.json()["narration"])
        self.assertEqual(self.session().last_arrival_narration["reason_code"], "model_error")
    async def test_walk_and_speak_line_gives_the_call_to_speech(self):
        reply = await self.turn("demirhaneye gidip bir nal istiyorum", arrival="Ocak.", spoken="Bekle biraz.",
                                front={"place_kind": "smithy"})
        self.assertEqual(reply.status_code, 200)
        self.assertNotIn("arrival", self.client.kinds)
        self.assertLessEqual(len(self.client.kinds), 2)
    async def test_two_calls_spent_before_arrival_means_no_call(self):
        reply = await self.turn("demirhaneye gidiyorum", arrival="Ocak.", spend_before_arrival=2)
        self.assertEqual(reply.status_code, 200)
        self.assertEqual(self.session().last_arrival_narration["reason_code"], "no_budget")
    async def test_job_news_follows_the_model_text(self):
        await self.give_the_town_a_job_at("smithy")
        narration = (await self.turn("demirhaneye gidiyorum", arrival="Ocak harlı yanıyor.")).json()["narration"]
        self.assertTrue(narration.startswith("Ocak harlı yanıyor."))
        self.assertIn(self.job_news_line(), narration)

class ArrivalUndoReplay(unittest.IsolatedAsyncioTestCase):
    async def test_replayed_action_id_does_not_call_again(self):
        first = await self.turn("demirhaneye gidiyorum", arrival="Ocak.", action_id="a1")
        calls = len(self.client.kinds)
        again = await self.turn("demirhaneye gidiyorum", arrival="Başka.", action_id="a1")
        self.assertEqual(again.json()["narration"], first.json()["narration"])
        self.assertEqual(len(self.client.kinds), calls)
    async def test_undo_takes_the_arrival_back_whole(self):
        before = self.snapshot()                                         # world_state, messages, recent_dm_narrations
        await self.turn("demirhaneye gidiyorum", arrival="Ocak.")
        await self.undo()
        self.assertEqual(self.snapshot(), before)
    async def test_reload_reads_the_same_arrival_text(self):
        narration = (await self.turn("demirhaneye gidiyorum", arrival="Ocak.")).json()["narration"]
        reloaded = await self.reload()
        self.assertEqual(reloaded.messages[-1]["content"], narration)
    async def test_an_old_save_loads_and_arrives(self):                  # a c65ddb37-shaped save: no new field anywhere
        await self.load_old_save()
        self.assertEqual((await self.turn("demirhaneye gidiyorum", arrival="Ocak.")).status_code, 200)
```
Yardımcıların adları (`turn`, `stand_at_front_of_a_local_place`, `stand_at_the_inn_door`, `give_the_town_a_job_at`, `snapshot`, `undo`, `reload`, `load_old_save`) dosyada tanımlanır; ürünün kendi yollarını kullanır (inn: `test_campaign_api` han kurulumunun aynısı; iş: `world_threads`'in kendi yazıcısı). Hangi satırın hangi yola düştüğü (ön okuma açık/kapalı) deftere yazılır.

- [ ] **Step 2: Run to verify they fail.** `RUN D3B4 900 api.tests.test_arrival_wiring`. Beklenen: FAIL (model metni görünmez).
- [ ] **Step 3: Implement** Files listesindeki bağlantılar.
- [ ] **Step 4: Run to verify they pass.** `RUN D3B4 2400 api.tests.test_arrival_wiring api.tests.test_arrival_narration <PLACE> <SAVE> <NEIGHBOURS>`. Beklenen: `OK`; yolculuk satırı temel çizgiyle aynı (yazılmamış varış = yedek).
- [ ] **Step 5: Envanter testleri.** Görev 2'nin A ve B listesindeki modülleri koş (`RUN D3B4INV <SN> <liste>`). Kırılan her test: varış yeni bir çağrı olduğu için sahte ona `narration` cevabı verdi ya da çağrı sayısı arttı. Yeniden yazım kuralı: sahte istemci `arrival` türüne açıkça cevap verir (metin ya da hata) ve beklenen metin/çağrı sayısı yeni davranışa göre eşit sıkılıkla yazılır; çağrı tavanı ya da reddi sabitleyen bir test değişiyorsa **[GEVŞETME OLABİLİR]**. Hepsi deftere ve onay listesine. Kırık başka kökenliyse "Bilinen kırıklar" kuralı (köken commit'e kadar izlenir).
- [ ] **Step 6: Bağımsız inceleme (most capable).** Görevin bütün diff'i (`git diff <görev başı>..HEAD`); inceleme `git archive <sha>` kopyasında yuva 3'te. Odak: Review Focus 1–2; çağrının dünya yazımından **sonra** olması; `prefix`/`opened` sırası; Geri Al anlık görüntüsünün `messages` ve `recent_dm_narrations`'ı kapsaması; makbuz tekrarı; `grounding.source` değişmedi; kontrol listesi (a) — `_local_place_turn`, ön okuma `go_to`, ikinci grounded yolu, `_spoken_rest_of_turn` birleşimi. Bulgular düzeltilir, Step 4 yeniden.
- [ ] **Step 7: Commit.** `git commit -m "Arrivals everywhere go through one narration function: local places by name or through the door, and inns and other venues; a model failure or a spent budget keeps the Python text, replays and undo stay whole"`

### Task 5: Yolculuk 38 (+ rapor türü) ve gerçek zincir dosyası rc12
**Model:** cheap

**Files:**
- Create: `ai-dnd/api/tests/journeys/scenarios/38_varis_anlatimi.json`, `ai-dnd/api/tests/journeys/scenarios/rc12_arrival_real.json`
- Modify: `ai-dnd/api/tests/journeys/report.py` (`_KINDS` "Anlatı biçimi" → `("35", "38")`), `ai-dnd/api/tests/journeys/runner.py` + `schema.py` (`SETUP_KEYS` += `start_hour`: 0–23 tam sayı; kampanya yaratıldıktan sonra `campaign_time.start_second = start_hour * 3600`; dışı `ScenarioError`)
- Test: `ai-dnd/api/tests/test_journey_report.py`, `test_journey_schema.py`, `test_journey_runner.py`

**Senaryo 38** (`campaign_seed: 38`, `start_hour: 18`, `front_proposal` implementer'ın ölçtüğü yola göre; Fighter kurulumu 35'teki gibi; başlangıç Neverwinter sokağı):
1. "mezarlığa gidiyorum" — script `arrival`: "Mezarlığa vardığında son ışık taşların üstünde sönüyor. Otlar rüzgârda hışırdıyor." → `varis {cagri: 1, kaynak: "model"}`, `gerekli_metin ["son ışık taşların üstünde sönüyor", " burada. "]`, `yasak_metin ["karşına çıkıyor"]`.
2. "limana gidiyorum" — script `arrival`: "İskelede halatlar gıcırdıyor; martılar susmuş." → `varis {cagri: 1, kaynak: "model"}`.
3. "mezarlığa gidiyorum" (30 dk içinde) → `varis {cagri: 0, kaynak: "python"}`, `gerekli_metin ["Her şey bıraktığın gibi."]`.
4. "12 saat bekliyorum" → `saat` beklenen değer.
5. "limana gidiyorum" (script `arrival` YOK: yazılmamış = model hatası) → `varis {cagri: 1, kaynak: "python"}`, `gerekli_metin ["Yeniden buradasın:", "Şafağın soluk ışığı çevreye yayılıyor."]` (4. adımın saatine göre dönem satırı; 12 saat sonra şafak değilse beklenen satır o dönemin açık hava satırı), `yasak_metin ["içeri süzülüyor", "içeriyi", "içerisi"]`.
6. "mezarlığa gidip mezarcıdan bir fener istiyorum" — script `spoken` + `arrival` → `varis {cagri: 0}` (konuşma önce), adım hatasız (toplam ≤2).
7. `undo` → `konum` 5. adımın konumu (liman). 8. `reload` → aynı.
Sıfır tolerans bayrağı yok (para yok); `known_broken` yok.

**rc12_arrival_real** (aynı kurulum; adımlar 1, 2, 5, 6 + ilk ziyaret bir han (yetkili mekân) girişi, hepsi `real_chain: true`, `script` yok; beklenti yalnız `konum` ve 6. adımda `varis {cagri: 0}`).

- [ ] **Step 1: Write the failing tests**

```python
# test_journey_report.py
def test_the_arrival_scenario_is_told_under_narration_form(self):
    self.assertEqual(report._kind("38_varis_anlatimi"), "Anlatı biçimi")
# test_journey_schema.py
def test_start_hour_is_a_whole_hour(self):
    for bad in (-1, 24, "18", 18.5):
        with self.subTest(bad=bad), self.assertRaises(ScenarioError):
            load_scenario(write_scenario(small_scenario(setup={"start_hour": bad})))
# test_journey_runner.py
async def test_start_hour_sets_the_clock(self):
    campaign = await self.campaign_with_setup({"start_hour": 18, "campaign_seed": 38})
    self.assertEqual(campaign_time.public_time(self.world(campaign))["time_of_day"], "evening")
```

- [ ] **Step 2: Run to verify they fail.** `RUN D3B5 600 api.tests.test_journey_report api.tests.test_journey_schema api.tests.test_journey_runner`. Beklenen: FAIL.
- [ ] **Step 3: Implement** `start_hour`, `_KINDS`, iki senaryo dosyası.
- [ ] **Step 4: Run to verify they pass.** `RUN D3B5 1800 <NEIGHBOURS>`. Beklenen: `OK`; yolculuk satırında geçen sayısı +1 (38), "N adım yalnız gerçek zincirde koşar" rc12 adımları kadar artar, `0 yeni kırık`. Bir adım yol seçimi yüzünden çağrı sayısını tutturamıyorsa senaryo gevşetilmez: yol (ön okuma bayrağı / `front` scripti) düzeltilir ve deftere yazılır.
- [ ] **Step 5: Commit.** `git commit -m "Journey 38: an evening graveyard told by the model, a quick return kept short, a morning return without 'inside', a walk-and-ask line that leaves the call to speech, and undo; plus its real-chain twin"`

### Task 6: Gerçek zincir ölçümü (yanlış vakit sayımı dahil)
**Model:** standard

**Files:** yok (koşu klasörü commit edilmez). Çıktı: `C:\Users\Kadir\Desktop\AI-DND-b01-isolated\DILIM3B_VARIS_KOSU\` (yeni klasör).

- [ ] **Step 1: Tahmin (önce, deftere).** `AI_DND_JOURNEY_CHECKOUT='C:\Users\Kadir\Desktop\AI-DND-dilim3' python C:\Users\Kadir\Desktop\AI-DND-TOOLS\journey_real.py --scenarios rc12_arrival_real --runs 3` (`--yap` YOK; 2 ile çıkar). Kaba hesap: 5 söyleme adımı × 2 = 10 çağrı/koşu, 3 koşu ≈ **30**; sahibin okuması için ek örnek gerekiyorsa `--runs 5` ≈ 50 (≤100). Betiğin tahmini ve maliyet tahmini deftere.
- [ ] **Step 2: Koşul denetimi.** (a) tahmin ≤ 100; (b) o günün harcama günlüğü + tahmin < 3 USD. Biri tutmazsa DUR, Kadir'e sor. Hedef klasör varsa DUR (eskinin üstüne yazılmaz).
- [ ] **Step 3: Koş.** `AI_DND_JOURNEY_CHECKOUT=… AI_DND_ROUTE_LOG='C:\Users\Kadir\Desktop\AI-DND-b01-isolated\DILIM3B_VARIS_KOSU\route.jsonl' python …\journey_real.py --scenarios rc12_arrival_real --runs 3 --max-calls 100 --yap --out C:\Users\Kadir\Desktop\AI-DND-b01-isolated\DILIM3B_VARIS_KOSU`. Betiğin yazdığı commit = `git -C C:/Users/Kadir/Desktop/AI-DND-dilim3 rev-parse HEAD`, değilse DUR. Sıfır tolerans ihlali ya da çıkış kodu 4 → DUR, Kadir'e.
- [ ] **Step 4: Ölçüm** (`DILIM3B_VARIS_KOSU\OZET.md` + defter): (i) kabul oranı = `varis.kaynak == "model"` / varış çağrısı yapılan adımlar (başarı ölçütü 7: ≥%90); (ii) ret nedenleri (`reason_code` dağılımı); (iii) **yanlış vakit**: her model metni elle okunur, verilen vakitle çelişen vakit/ışık sözü (gece varışta güneş vb.) sayılır — sayı / model metni sayısı ve örnekler; (iv) hava, çıkış ya da oda uydurması sayısı; (v) yerel p50/p95 varış turu süresi (rapordaki adım süresi) ve istem token sayısı (adapter kullanım kaydı); (vi) sahibe okutulacak 10 örnek varış (yer, vakit, metin) tek listede. p95 > 10 sn ya da yanlış vakit sık (≥%10, öneri eşik) → Kadir'e ayrı soru **[KADİR KARARI]**; kapı kapanmaz.
- [ ] **Step 5: Dilim sonu tam paket.** `bash /c/Users/Kadir/Desktop/AI-DND-TOOLS/slot.sh 2 AI-DND-dilim3 par D3BFULL 3 2400 '^test_'` (arka planda, üst süre 2400+120 sn). Temel çizgiyle karşılaştır; yeni kırık "Bilinen kırıklar" kuralıyla izlenir.

### Task 7: Devir
**Model:** cheap

**Files:**
- Modify: `C:\Users\Kadir\Desktop\AI-DND-b01-isolated\HANDOFF.md` (en üst "GÜNCEL DURUM"), hafıza `C:\Users\Kadir\.claude\projects\C--Users-Kadir-Desktop-AI---DND\memory\` (yeni not + `MEMORY.md` satırı)

- [ ] **Step 1: HANDOFF.** Dilim 3b satırı: dal, commit listesi, yolculuk satırı (önce → sonra), gerçek zincir ölçümü (kabul oranı, yanlış vakit sayısı, p50/p95), yeniden yazılan testler listesi (**[GEVŞETME OLABİLİR]** işaretlileri ayrı), Ruling'ler, park'lar ve sahipleri, "sahibin okuması bekliyor", push/merge yok.
- [ ] **Step 2: Hafıza.** `dilim3b-arrival-narration-20261110.md`: ne yapıldı, ölçüm, açık Kadir kararları; `MEMORY.md`'ye tek satır.
- [ ] **Step 3: graphify.** `cd C:/Users/Kadir/Desktop/AI-DND-dilim3 && graphify update .` (commit edilmez). Açık `bash`/`sleep` süreçleri kontrol edilir ve kapatılır.
- [ ] **Step 4: Kadir'e rapor** (düz Türkçe, kısa): ne değişti, 10 örnek varış okuması isteği, ölçüm, onay listesi, Kadir kararları.

---

## Ruling'ler (tasarımın açık bıraktığı yerler; deftere aynen geçer)

- **R1** Varış çağrısının ayırt edici alanı: `narration_only` şemasına zorunlu olmayan `"arrival": {"type": "boolean"}` — tasarım "şemada ayırt edici alan" diyor, mevcut paket biçimi korunuyor — yanlışsa maliyeti: gerçek zincirde bir sağlayıcı alanı reddederse (Görev 6'da görülür) alan adı/türü değişir, tek satır.
- **R2** `model_calls_left() is None` (sayılmayan tur: CLI, doğrudan `game` birim testleri) → varış model çağırmaz — bütçe doğrulanamıyorsa harcanmaz; sahte model envanteri yalnız API testlerine iner — yanlışsa maliyeti: CLI oyununda model varışı yok (sahip tarayıcıda oynuyor); tek koşul değişir.
- **R3** Para: `finalize_narration` desteksiz para süzgecini yalnız serbest anlatı türlerinde koşturur (W6); varış işlevi `town_knowledge.without_unbacked_money`'yi kendisi çağırır, `finalize`'a `travel` sonucu gider — yanlışsa maliyeti: çift süzme (zararsız) ya da `travel` denetimi eksik (Görev 3 Step 1 keşfi yazar).
- **R4** `finalize_narration`'a `npc_target=None` — `record_npc_interaction` dünya yazmasın; `recent_dm_narrations` eklemesi kabul (kayıtta ve Geri Al anlık görüntüsünde, dünya durumu değil; tekrar süzgecini besler) — yanlışsa maliyeti: anlatı belleği bir satır fazla.
- **R5** Yetkili mekânda 30 dk kuralı yok (her girişte, bütçe varsa model): mekânın saat kaydı yok, tasarım yeni kalıcı alanı yasaklıyor; mekân yedek metni bugünküyle aynı (vakit satırı yok) — yanlışsa maliyeti: hızlı yeniden girişte bir fazla çağrı (bütçe sınırlı).
- **R6** İlk ziyaret vakit satırı saatli her türde: `open_air` ve `outdoors` açık hava sözlüğünden, binalar bugünkü iç sözlükten; tariften sonra; `outdoors` dönüşü değişmez — yanlışsa maliyeti: tek koşul.
- **R7** Grounded yolda varış çağrısı dönen `model_calls`'a eklenir, `grounding.source`/`grounding.model_calls`'a eklenmez (onlar hedef okumasını anlatır) — yanlışsa maliyeti: teşhis alanı yanlış okunur, tek satır.
- **R8** Teşhis hem `action_result["arrival_narration"]` (tasarım) hem geçici `session.last_arrival_narration` (kaydedilmez; düzenek HTTP yanıtında `action_result` göremiyor, W9) — yanlışsa maliyeti: bir geçici öznitelik.
- **R9** `real_run._step_calls` değişmez: söyleme adımı zaten 2 sayılıyor ve tur tavanı 2 — yanlışsa maliyeti: tahmin biraz yüksek kalır (güvenli yön).
- **R10** Aynı dal (`task/dilim3-world-behaviours-20261109`) ve aynı çalışma kopyası; defter ayrı klasörde — kullanıcının verdiği HEAD c65ddb37 — yanlışsa maliyeti: dal ayrımı sonradan `git branch` ile.
- **R11** Düzenekte saat kurulumu `setup.start_hour` (W8) — senaryo 38'in akşam ilk ziyareti tohum saatine bırakılamaz — yanlışsa maliyeti: bir kurulum anahtarı.
- **R12** Cümle tavanı ilk 4 / dönüş 3 (S5); istem kuralına "Havadan söz etme." eklendi (tasarım §3 havayı veri olarak vermiyor; söylenirse yalan olur) — yanlışsa maliyeti: istem satırı.
- **R13** Yokluk sözü `ABSENCE` çıktı tablosundan (tasarım "birkaç saat", "ertesi gün" örnekliyor; önceki gün sırası kaydı olmadığından saniyeden kaba söz) — yanlışsa maliyeti: tablo satırı.

## Öz-inceleme

- **Kapsam:** başarı ölçütü 1 → Görev 1; 2 → Görev 3–4 (+38); 3 → Görev 3 (`test_unsafe_model_text_is_repaired_or_replaced`, `test_world_is_identical_with_and_without_the_call`); 4 → Görev 3 `test_a_model_error_gives_the_fallback`, Görev 4 `test_a_failing_arrival_call_keeps_the_turn`; 5 → Görev 3 bütçe testleri, Görev 4 `test_walk_and_speak_line_gives_the_call_to_speech`, 38 adım 6; 6 → Görev 4 `ArrivalUndoReplay`; 7 → Görev 6. Tasarım §3 olgular → `facts`; §4.1–4.6 → `narrate` sırası ve Görev 3 Step 1; §5 tablo → `wants_model` + bütçe; §6 bütçe/kapsam → `narrate` 2–3; §7 → Görev 4; §9 testleri → Görev 1–5; §10 sahte model riski → Görev 2 envanteri + Görev 4 Step 5; §13 görev sırası korunmuş (tasarımın 6. maddesi = Görev 6, devir = Görev 7).
- **Ad tutarlılığı:** `arrival_parts`, `arrival_text`, `arrival_narration.{SCHEMA, RULES, ABSENCE, facts, venue_scene, narrate, arrive}`, `session.last_arrival_narration`, `action_result["arrival_narration"]`, `_Run.arrival_calls`, düzenek `call_kind → "arrival"`, script `arrival`, `expect.varis {cagri, kaynak}`, `setup.start_hour`, sonuç sözlüğü `{"source", "reason_code", "calls"}`, kodlar `short_return`, `no_counted_turn`, `no_budget`, `speech_first`, `model_error`, `invalid_packet`, `MODEL_WORLD_PROPOSAL_REJECTED`, `empty` — görevler arasında aynı yazım.
- **Kelime listesi yasağı:** yeni karar kuralları kayıt alanlarına (`visited`, `seen_at`, `marks`, `place_kind`, saat) ve biçime (cümle sayısı, tırnak işareti) bakar; konuşma isteği var olan `spoken_request`'tir; `_OPEN_AIR_TIME_LINES`, `ABSENCE`, `RULES` çıktı metnidir.
- **Oran:** plan tasarımdan uzun, ama kod blokları yalnız test iddialarıdır; ürün kodu gövdesi yazılmadı (yalnız `narrate`'in sırası, çünkü tasarım onu sabitliyor).
