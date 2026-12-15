# Dilim 4D — Yer ve nesne (han odası, nesne durumu, Neverwinter Ormanı yolu) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking. Her implementer istemine `docs/agents/implementer-preamble.md` konur ve kullanılacak Superpowers becerileri (test-driven-development, systematic-debugging, verification-before-completion; inceleme adımlarında requesting-code-review) adıyla yazılır. graphify kuralı her alt ajan isteminde yazılı olur (aşağıda Global Constraints).

## KARARLAR (Kadir, 2026-11-10: taslak §9'un önerilen cevapları onaylı)

- **Karar 1:** sıra 4A → 4B → 4C → **4D**; 4A/4B/4C main'e birleşti (main `a566212a`). Bu plan yalnız 4D'dir. Zanaat ve "yüklemeden sonra Geri Al" Dilim 5 (karar 13, 14).
- **Karar 9 (KARAR D):** han odası ayrı yer, iç oda düzeneğiyle, kiralayınca açılır.
- **Karar 10:** nesne durumu küçük sabit küme; model önerir, Python kaydeder; serbest metinli durum yok.
- **Karar 11:** tek kanon yol + sorunca öğrenme + ipucu düzeltmesi.
- **Karar 12:** gerçek zincir 3 koşu, kapı 2/3, koşu başına ≤100 çağrı, önce tahmin; **ücretli koşuyu Kadir yapar** (bu plan yalnız senaryo dosyasını yazar).
- Para/kayıt/Geri Al sıfır tolerans; motor zar atar, para/eşya/HP/kayıt motorundur; model yalnız anlatır. Tur başına ≤2 model çağrısı; hiçbir görev yeni çağrı eklemez.

---

**Goal:** Kiralanan han odası gerçek bir yer olur ("odama çıkıyorum" oraya götürür, kiralık değilse dürüst satır, kira bitince kilit); sahnedeki nesnenin durumu (açık/kapalı/alındı/kırık/yerine kondu) modelin önerisi ve Python'un denetimiyle kaydedilir ve yeniden girişte sahne bunu okur; Neverwinter'de kervan durağında sorulan orman yolu öğrenilir ve gerçek bir yolculuk olur.

**Architecture:** Oda, `local_places`'ın iç oda düzeneğinin (`_add_inner_room` deseni, `inner_of` = han) yeni türü `inn_room`'dur; erişim her seferinde para makbuzunun tek kaydı `flags.inn_room`'dan okunur (ikinci kayıt yok, `economic_actions` yalnız okunur). Nesne durumu yeni küçük modül `feature_state.py`'dedir; öneri, var olan niyet çağrısının (`parse_player_intent`) `scene_detail_proposals` deseninde yeni isteğe bağlı alanından gelir ve `verified_world_updates` yolundan kaydedilir; bütün sahne okuyucuları tek yardımcıdan (`feature_state.line_for`) okur. Yol, `local_adventure_catalog.route` biçiminde yazılmış tek bir kayıt (`region_routes.py`) olarak öğrenme anında dünyaya yazılır; yolculuğun kendisi var olan `timed_gameplay.start_travel` yoludur. HTTP sözleşmesi, OpenAPI ve istemci tipleri değişmez.

**Tech Stack:** Python 3 `unittest` (`IsolatedAsyncioTestCase`; pytest değil), FastAPI + httpx `ASGITransport`, yolculuk düzeneği (`ai-dnd/api/tests/journeys`), `AI-DND-TOOLS/slot.sh`, gerçek zincir `AI-DND-TOOLS/journey_real.py` (yalnız Kadir koşar).

**Spec:** `C:\Users\Kadir\Desktop\AI-DND-b01-isolated\DILIM4_TASARIM_TASLAK_20261110.md` (§4D, §6, §7, §9 karar 9–12) + `C:\Users\Kadir\Desktop\AI-DND-dilim3\.superpowers\sdd\DILIM3D_triage.md` (satır 8, 13, 16) + `docs/agents/debt-register.md` (D-001..D-073). Biçim örneği: `C:\Users\Kadir\Desktop\AI-DND-dilim3\DILIM4B_PLAN_20261111.md` ve `.superpowers/sdd/DILIM4C/progress.md`.

## Kodda doğrulanan varsayımlar ve taslak çelişkileri (2026-11-12, `AI-DND-4d` @ `a566212a`)

`graphify-out/graph.json` bu worktree'de **yok**; kod Grep/Read ile, yalnız bulunan yerler okunarak alındı. Görev 4D.0 grafiği kurar (`graphify update .`), sonraki görevler `graphify query` ile girer.

**Doğru çıkanlar:** `local_places._add_inner_room` yalnız `INNER_ROOMS = {"estate": "hall", "barracks": "quarters"}` için oda açar ve bir kapı kaydı yazar; `inner_of` okuyucuları: `settlement_of`, `inner_room_of`, `goes_further_in`, `arrival_parts`, `exits.outside`, `grounded_action._enter`/`_do_move`/`_line_names_place`/`_decide_listed_walk`, `game._local_place_turn`, `vouching`, `world_happenings`, `town_knowledge`. Kira kaydı tek: `flags.inn_room = {"place", "until"}` (`economic_actions` makbuz uygulaması yazar, `_room_right` yalnız `place == location` iken döner, `truth_card._room` yerden bağımsız okur), kira 24 saat (`bold_acts._ROOM_DAY`). Kira onayı API'de geri alınabilir bir turdur (`api/main.py` ekonomik onay `record.undo_checkpoint` yazar). Han kaydı `scene_kind: "tavern"` ve **`place_kind` taşımaz** (`game` ve `grounded_action` han yaratıcıları), bu yüzden `furnish` hana dokunmaz. `create_local_feature` öneriyi doğrulayıp saklar, durum alanı yok; anlatıcının `world_updates` önerileri tümüyle reddedilir (`MODEL_WORLD_PROPOSAL_REJECTED`), yalnız niyet aşamasının `verified_world_updates`'i kaydolur (`scene_detail_proposals`). Kütüphanenin "açık bırakılmış kitap" metni `PLACE_KINDS["library"]["feature"]` sabit açıklamasıdır (triage #13 kökü). `travel_routes` yalnız `local_adventure_catalog`/`exploration._begin` yazar; `timed_gameplay.route_stages` yol yoksa `None`, `start_travel` `NO_ROUTE_LINE = "Oraya giden bir yol bilmiyorsun."` der (triage #8a'nın "kapıda sor" vaadi artık yok). Şehir dışı yürüyüş 3d'den beri `front_proposal.WAY_OUT` → `grounded_action._decide_way_out` → `waystation` ("Kervan Durağı", kuzey kapısının ötesi) yolundadır.

### Taslak çelişkileri (her birinde Ruling)

| # | Taslağın iddiası | Kod | Ruling |
|---|---|---|---|
| Ç1 | "oda kiralanınca … bir kez açılır" | Kira makbuzu `economic_actions` içinde uygulanır; taslak aynı satırda "economic_actions yalnız okuma" der | R1: oda kaydı ilk "odama çıkıyorum"da, oda tutulmuşsa açılır; makbuz koduna dokunulmaz |
| Ç2 | "`_add_inner_room` deseniyle, `inner_of` = han" | `inner_room_of`/`goes_further_in` "iç oda = konak/karakol odası, 'içeri' oraya götürür" demektir; handa "içeri giriyorum" bugün "Zaten içeridesin" (`test_playable_living_world` sabitler) | R2: `inner_room_of` yalnız ev odalarını döndürür; han odası `inn_room_of` ile; handa "içeri" han kalır |
| Ç3 | "Kira süresi bitince oda kilitlenir" | Kapı kaydı kalıcı `locked` alanı tutar; Geri Al/süre ile kayar | R3: oda kapı kaydı yazılmaz; erişim her girişte `flags.inn_room`'dan türetilir |
| Ç4 | "kelime listesi yoktur" (§1) ama "odama çıkıyorum" okunmalı | `bold_acts._ROOM` yalnız `oda/odaya/odayı`; `local_places._MOTION` "çık"ı tanımaz | R4: tek oda-adı okuyucusu (`local_places.says_room`), hareket `grounded_action.plan` adımlarından; adlı istisna, onay listesinde |
| Ç5 | "Model anlatı önerisinde `feature_state` önerir" | Anlatıcı önerileri reddedilir; doğrulanan yol niyet çağrısıdır | R8: öneri niyet çağrısındaki yeni alandan |
| Ç6 | "Kanon bölgeye … Neverwinter → Neverwinter Wood" | Kurulu kanon paketinde (`neverwinter_the_north_v1`) orman **yok** (16 varlık: şehir, nehir, High Road, …) | R11: yerel kurgu kaydı "Neverwinter Ormanı Kıyısı", proje kataloğu, kanon iddiası yok |
| Ç7 | "Kapıdaki muhafıza sormak" | Kapı muhafızı kaydı yok; kapının dışındaki kayıtlı yer `waystation` (Kervancı + Arabacı) | R11: soru kervan durağındaki kişiye sorulur |
| Ç8 | 4D.4 "Dilim 3d'de çözüldüyse düşer" | `living_world._still_the_opening_hour` (3d) dönem/gün değişince açılışı gizler; `test_dilim3d_small.StaleOpening` yeşil | R13: 4D.4 varsayılan NO-GO; yalnız doğrulama |
| Ç9 | Yolculuk numaraları "39'dan başlar" | 1–46, 49 dolu; 47, 48, 50 4C tasarımına ayrılmış (D-066); `campaign_seed` 1–53, 74, 111, 390, 2400 dolu | R19: senaryo 51, 52, 53; `campaign_seed` 54–58; gerçek zincir rc19, rc20 |

## Global Constraints

- **Çalışma kopyası ve dal:** `C:\Users\Kadir\Desktop\AI-DND-4d`, dal `task/dilim4d-places-20261112` (main `a566212a`'dan). Başka worktree'ye yazılmaz. Tek yazıcı. Push/merge yalnız Kadir'in onayıyla. Commit mesajında atıf satırı yok.
- **Defter:** `C:\Users\Kadir\Desktop\AI-DND-4d\.superpowers\sdd\DILIM4D_PLAN_20261112\progress.md` (commit edilmez): görev başına süre, düzeltme turu sayısı, `Ruling: <karar> — <neden> — <yanlışsa maliyeti>`, sahipli park'lar, yeniden yazılan testler, ölçümler.
- **Slotlar (R15):** portre işi (`AI-DND-portre`) slot 2'yi kullanıyor. 4D implementer'ı **slot 1**, inceleme **slot 3** (`git archive <sha>` kopyası; `NOSTAGE` kullanılmaz). Kontrolcü başka atama yaparsa deftere yazılır. Aynı slotu iki worktree aynı anda kullanmaz.
- **Test komutu:** `RUN <ETİKET> <SN> <modüller>` = `cd /c/Users/Kadir/Desktop/AI-DND-4d && bash /c/Users/Kadir/Desktop/AI-DND-TOOLS/slot.sh 1 AI-DND-4d test <ETİKET> <SN> <noktalı modüller>`. Bekleme döngüsü üst süresi `<SN>` + 120 sn; test bitince döngü kapatılır.
- **Komşu set (atlanamaz, her koşuda):** `NEIGHBOURS` = `api.tests.test_journey_runner api.tests.test_journey_report api.tests.test_journey_schema api.tests.test_journeys`. Yeni numaralı senaryo → `report._KINDS`'a türü.
- **Takımlar:** `ROOM` = `api.tests.test_economic_room api.tests.test_economic_undo api.tests.test_journey_room_evidence api.tests.test_room_purpose_routing api.tests.test_room_routing_diagnostic api.tests.test_truth_card test_playable_living_world`; `PLACES` = `api.tests.test_house_door api.tests.test_exits api.tests.test_exits_view api.tests.test_lr00_p3_local_place api.tests.test_local_place_travel api.tests.test_arrival_wiring api.tests.test_arrival_narration api.tests.test_place_consistency api.tests.test_npc_scene_places api.tests.test_compound_line api.tests.test_stage10a_gameplay_repairs`; `SCENE` = `api.tests.test_scene_surface_persistence api.tests.test_scene_truth_contract api.tests.test_scene_representation_contract api.tests.test_look_narration api.tests.test_living_world_v2_foundation api.tests.test_dilim3d_small api.tests.test_grounded_foreign_object_boundary`; `TRAVEL` = `api.tests.test_exploration_package api.tests.test_exploration_boundaries api.tests.test_exploration_closeout api.tests.test_local_exploration api.tests.test_campaign_time api.tests.test_dilim3d_clock`; `SAVE` = `api.tests.test_persistence_idempotency api.tests.test_lr00_p7_undo api.tests.test_dilim0_undo_text api.tests.test_undo_names_turn api.tests.test_campaign_persistence api.tests.test_journey_reload_continuation test_save_migration test_migration`; `MONEY` = `api.tests.test_money_owner api.tests.test_money_cards api.tests.test_money_routes api.tests.test_economic_action_http api.tests.test_economic_room api.tests.test_economic_undo api.tests.test_truth_card`. Bir modül yoksa defterde düşülür, sessizce atlanmaz.
- `slot.sh` `ai-dnd content lib artifacts` altını stage eder: commit'ten önce `git status --short`, görev dışı her şey `git restore --staged <yol>`; yalnız Files listesindekiler `git add`.
- **Kod okuma:** önce `cd C:/Users/Kadir/Desktop/AI-DND-4d && graphify query "<soru>"` (ya da `graphify explain` / `graphify path`); ham dosya yalnız grafiğin ya da önceki okumanın gösterdiği yerler için. Grafik JSON'u görmez (`PLACE_KINDS` içeriği, senaryolar, `content/world/*.json` doğrudan okunur). Görev sonunda bir kez `graphify update .` (commit edilmez; `graphify-out/` gitignore'da).
- **Sabit kasaba:** kampanya başlatan her yeni test `api/tests/town_seed.py` → `fixed_town(self, <tohum>)`; yolculukta `setup.campaign_seed`. Tohumlar (51xx boş, 2026-11-12 grep): 4D.0 **5101**–5109, 4D.1 **5111**–5119, 4D.2 **5121**–5129, 4D.3 **5131**–5139, 4D.4 **5141**–5149; senaryo 51 `54`, 52 `55`, 53 `56`, rc19 `57`, rc20 `58`. Portre planı 9101 ve 7310'u kullanır; çakışma yok.
- **Kayıt:** `SAVE_FORMAT_VERSION` değişmez; göç yok; eski kayıt aynen yüklenir. Yeni kalıcı şeyler yalnız: `locations[*]` içinde `place_kind: "inn_room"` kaydı; `features[*].state` (isteğe bağlı; yok = `"yerinde"`); `features[*].state_turn` (int); yol öğrenilince orman kaydı ve `travel_routes` girdileri (var olan biçim, `timed_gameplay.validate_route`). Göç hiçbir zaman seçim/durum/yol uydurmaz.
- **Para:** hiçbir görev para, eşya ya da HP hareket ettirmez. `economic_actions`, `bold_acts.take_room`/`_open_room`, makbuz kodu **değişmez** (yalnız okunur). `alindi` durumu envantere eşya eklemez (R7).
- **Model çağrısı:** yeni çağrı yok (tur başına ≤2). Odanın ilk anlatımı var olan varış çağrısıdır (`arrival_narration.arrive`); nesne önerisi var olan niyet çağrısının alanıdır. Gerçek model yalnız Kadir'in koşusunda. Anahtar dosyaları okunmaz, yazdırılmaz.
- **Kelime listeleri:** yeni liste yok; tek adlı istisna R4 (oda adı). Yolu soran satır, yeni kelimeyle değil orman kaydının **adları/takma adları** (veri) ve var olan soru okuyucusu (`local_places._QUESTION`) ile okunur (R11).
- **Paylaşılan dosyalar (portre ile):** bu plan `ai-dnd/refusals.py`, `ai-dnd/api/main.py`, `ai-dnd/api/schemas.py`, `ai-dnd/api/serializers.py`, `ai-dnd/api/session_manager.py`, `ai-dnd/api/persistence/**`, `lib/api-spec/openapi.yaml`, `lib/api-zod/src/generated/**`'a **dokunmayı planlamaz**. Bir görev bunlardan birine dokunmak zorunda kalırsa en küçük değişiklik yapılır, deftere ve kontrolcüye "paylaşılan dosya" diye yazılır (birleştirme sırası için).
- **Eski testlerin yeniden yazımı:** yalnız eşit sıkılıkta; her biri deftere ve onay listesine. Sınırı yeniden tanımlayan **[GEVŞETME OLABİLİR]**; işaretsiz gevşetme/atlama/silme işi durdurur. Olasılıklar **[YENİDEN YAZIM OLASI]**.
- **Zincir testi (para/kayıt/Geri Al'a dokunan her görevde):** "yap → Geri Al → yeniden yap → aynı `action_id` tekrarı → kaydet → yükle: bir kez uygulanmış". Yüklemeden sonra Geri Al ürün kararıyla `undo_unavailable`dır (karar 13); zincir bu sırayla kurulur ve bu cevap ayrıca iddia edilir (R14).
- **Yolculuk satırı:** her görevde "0 yeni kırık"; taban 4D.0. **Bilinen kırıklar:** köken commit'e kadar izlenir; flake ise tohum sabitlenir; köken yoksa "kökeni bilinmiyor".
- **Tam paket:** görev başına yok; yalnız 4D.7 (dilim sonu).
- **Çakışan inceleme:** 4D.1 → 4D.2 sıralı (ikisi de `local_places.arrival_parts` ve sahne okuyucularına dokunur). 4D.3, 4D.2'nin incelemesiyle çakışabilir (dosya listeleri ayrık: `region_routes.py`, `timed_gameplay.py`, konuşma kancası; `local_places.py`'ye dokunmaz). 4D.4 ve 4D.5 her incelemeyle çakışabilir.

## Review Focus

1. **"İçeri giriyorum" handa artık odaya götürür ya da konak "içeri"si bozulur** (oda açıldıktan sonra `goes_further_in` hanı da "iç odalı" sayar; `vouching`/`world_happenings` han odasını konak odası sanır). Beklenen: handa "içeri" han kalır; konak/karakol aynen. Testleri: 4D.1 `test_inside_at_the_inn_stays_the_inn_after_the_room_exists`, `test_house_inner_room_unchanged`.
2. **Oda parasız ya da başkasının handa açılır, Geri Al/yükleme sonrası kalır** (kira geri alınır; kira biter; başka handa oda tutulur; eski kayıtta `inn_room` var ama oda kaydı yok). Beklenen: erişim yalnız geçerli `flags.inn_room` ile, o hana; kese hiçbir adımda değişmez. Testleri: 4D.1 `test_rent_undone_no_room`, `test_expired_rent_locks_without_eviction`, `test_room_at_another_inn_is_not_yours`, `test_old_save_with_rent_opens_room_once`, `test_room_chain_walk_undo_redo_replay_save_load`.
3. **Model kayıtsız nesneye, başka yerdeki nesneye ya da sahte duruma durum yazar; "alındı" eşya doğurur** (gizli nesne, başka konum, `yerinde` önerisi, `kirik` sonrası, savaşta, `say` kipinde, iddia satırı). Beklenen: öneri düşer, kayıt aynı, envanter aynı. Testleri: 4D.2 `test_proposal_for_a_feature_elsewhere_is_dropped`, `test_hidden_feature_is_dropped`, `test_broken_is_final`, `test_taken_adds_no_item`, `test_say_mode_and_combat_propose_nothing`.
4. **Sahnenin bir okuyucusu eski sabit metni göstermeye devam eder** (varış yedeği, varış olguları, `visible_scene_facts`, `public_scene_projection`, bakış/inceleme satırı). Beklenen: hepsi `feature_state.line_for`'dan okur. Testleri: 4D.2 `test_every_reader_shows_the_state_line`, senaryo 52 adım "yeniden giriş".
5. **Öğrenilen yol yanlış yerden başlar, iki kez yazılır ya da öğrenmeden yolculuk olur** (sokaktan, handan, kervan durağından; öğrenme turu geri alınır; aynı soru iki kez). Beklenen: öğrenmeden `NO_ROUTE_LINE`; öğrenince sokak ve duraktan yolculuk; handan dürüst "önce dışarı çık" satırı; Geri Al yolu ve orman kaydını siler. Testleri: 4D.3 `test_no_route_before_asking`, `test_learn_is_idempotent`, `test_route_from_a_building_says_go_out`, `test_learn_chain_undo_redo_save_load`.

---

### Task 4D.0: Temel çizgi, grafik, sondalar ve gerçek zincir ikiz planı — **inceleme: yok (ölçüm + plan), defter yeterli** · **Size S**
**Model:** sonnet

**Files:**
- Çıktı (commit edilmez): defter `progress.md` (temel çizgi, sonda sonuçları, ikiz planı, slot ataması).
- Create: yok (sonda testleri sahibi olan görevin modülüne girer: 4D.3 ve 4D.4).

**Interfaces:**
- Consumes: yok. Produces: defterde taban yolculuk satırı (geçti / bilinen kırık sayısı ve kimlikleri), taban hızlı-set süresi, 4D.4 go/no-go kararı, triage satır 8(b) durumu, Ovrak verbatim satırları ya da R17.

- [ ] **Step 1: Dal ve grafik.** `git -C C:/Users/Kadir/Desktop/AI-DND-4d log --oneline -1` (beklenen `a566212a`) deftere; `graphify update .` (graph.json yoksa `/graphify` becerisiyle kur); `graphify query "where is the inn room and inner room of a place"` çıktısının ilk satırları deftere.
- [ ] **Step 2: Temel çizgi.** `RUN D4D0 2400 <NEIGHBOURS> <ROOM> <PLACES> <SCENE> <TRAVEL> <SAVE>`; yolculuk satırı (beklenen bilinen kırıklar 4C sonundaki listeye eşit: defterden `C:\Users\Kadir\Desktop\AI-DND-dilim3\.superpowers\sdd\DILIM4C\progress.md`) ve her kırık deftere. Farklıysa DUR değil: "Bilinen kırıklar" kuralıyla kökeni izlenir, yazılır, taban olur.
- [ ] **Step 3: Sondalar (kod yok, yalnız gözlem; sonuç deftere).** (a) Triage 8(b): sabit kasabada (5101) sokakta "I leave through the north gate" — betikli ön okuma `place_id: way_out` ile — konum `waystation` mu, anlatı yürüyüşü yalan söylüyor mu? (b) Triage 16: `api.tests.test_dilim3d_small.StaleOpening` yeşil mi? (c) Ovrak satırları: `UNWRITTEN_ERYNDOR_TUM_TURLAR_QA_AI_RAPORU_20261110.md`'yi `C:\Users\Kadir\Desktop` altında ara (`find -maxdepth 3`); bulunursa #193–#202 oyuncu ve Ovrak satırları birebir deftere, yoksa R17.
- [ ] **Step 4: 4D.4 go/no-go.** (b) yeşilse 4D.4 = NO-GO (R13), deftere `Ruling: 4D.4 düşer — 3d _still_the_opening_hour çözdü — yanlışsa maliyeti: 4D.4'ü sonradan açmak (S)`. Kırmızıysa GO.
- [ ] **Step 5: Gerçek zincir ikiz planı (deftere; dosyalar 4D.6'da).** Tablo: senaryo 51 (`campaign_seed 54`, han odası) → ikiz **rc19_inn_room_real** (`57`); senaryo 52 (`55`, nesne durumu) → ikiz **rc20_object_state_real** (`58`); senaryo 53 (`56`, orman yolu) → ikiz yok (motor yolu; model yalnız varışı anlatır, Ruling: yolculuk zarları motorun — yanlışsa maliyeti: sonra rc21). Tahmini çağrı: rc19 ≤8 adım × 2 = ≤16/koşu, rc20 ≤8 × 2 = ≤16/koşu; 3 koşu toplam ≤96 (sınır 100/koşu). Sıfır tolerans alanları: `kese`, `oda`, `envanter`, `esya_sayisi`, `hp`, `nesne`.

### Task 4D.1: Han odası ayrı yer (4D.1, KARAR D) — **BAĞIMSIZ İNCELEME (kayıt + Geri Al + kira kaydı okuması): en güçlü model (fable)** · **Size M**
**Model:** opus (inceleme: fable)

**Files:**
- Modify: `ai-dnd/local_places.py` (`PLACE_KINDS["inn_room"]`, `INN_ROOM`, `inner_room_of`, yeni `inn_room_of`, `room_held`, `open_inn_room`, `says_room`; `furnish` sakinsiz tür; `create_local_place` boş `issues`; `arrival_parts` oda olgusu)
- Modify: `ai-dnd/grounded_action.py` (`_enter` ve `_do_move` "here" dalları + `_search` "here" dalı yeni `_inn_room_walk`'tan geçer)
- Modify: `ai-dnd/game.py` (`plan_living_world_turn` han "already_inside" dalı ve `_local_place_turn` aynı yardımcıya devreder; başka değişiklik yok)
- Modify: `ai-dnd/api/tests/journeys/runner.py` (`konum` nöbetçisi `$han_odasi`), `ai-dnd/api/tests/journeys/schema.py` (yalnız nöbetçi belgesi gerekiyorsa), `ai-dnd/api/tests/journeys/report.py` (`_KINDS` "Oda, uyku ve çıkış" += `"51"`)
- Modify: `ai-dnd/api/tests/journeys/scenarios/03_room_sleep.json` (adım 4–6 `konum` → `$han_odasi`) **[YENİDEN YAZIM]**, `07_leave_room.json` (adım 3 `konum` → `$han_odasi`; adım 4 aynen `fr:city:neverwinter`) **[YENİDEN YAZIM]**
- Create: `ai-dnd/api/tests/test_dilim4d_inn_room.py` (`InnRoom`, `fixed_town` 5111), `ai-dnd/api/tests/journeys/scenarios/51_han_odasi.json` (`campaign_seed: 54`)

**Interfaces:**
- Consumes: `local_places.create_local_place`, `furnish`, `arrival_parts`, `settlement_of`, `_QUESTION`; `living_world.scene_kind`, `normalize_text`; `grounded_action._Run`, `_receipt`, `_enter`, `plan`; `arrival_narration.arrive`; `flags.inn_room` (`{"place": str, "until": int}`), `campaign_time.elapsed_seconds`; `truth_card._room` (kira bitiş metni için okunur).
- Produces:
  - `local_places.INN_ROOM: str = "inn_room"`; `PLACE_KINDS["inn_room"]` = `{"stems": (), "suffix": "Odası", "noun": "oda", "role": None, "no_resident": True, "descriptions": ("Dar ama temiz bir oda; pencerenin önünde bir leğen ve ibrik duruyor.", "Tavanı basık, tahta kokulu bir oda; köşede dar bir yatak var."), "feature": ("Yatak", "Saman şilteli, yünlü battaniyesi katlanmış dar bir yatak.", ["yatak", "battaniye", "silte"]), "activities": (), "issues": ()}`. `stems` boş: sokaktan "odaya gidiyorum" yeni yer açmaz.
  - `local_places.inner_room_of(world, place_id) -> dict | None` — **yalnız** `place_kind != INN_ROOM` olan iç odalar (bütün eski okuyucular "ev odası" anlamını korur, R2).
  - `local_places.inn_room_of(world: dict, inn_id: Any) -> dict | None` — `inner_of == inn_id` ve `place_kind == INN_ROOM`.
  - `local_places.room_held(world: dict, inn_id: Any) -> bool` — `flags.inn_room` sözlük, `place == inn_id`, `elapsed_seconds < until`.
  - `local_places.open_inn_room(world: dict, inn_id: str) -> dict | None` — varsa odayı döndürür (kira durumuna bakmaz); yoksa yalnız `room_held` ise `create_local_place(world, inn_id, INN_ROOM, name=f"{han adı} Odası")` ile yaratır, `inner_of = exit_location_id = inn_id`, `aliases` += `"room"`; kapı kaydı **yazmaz** (R3); yaratılamazsa None.
  - `local_places.says_room(text: Any) -> bool` — katlanmış metinde `\b(?:oda(?:m\w*|n\w*|y\w*|s\w*|d\w*)?|room)\b` (R4; tek adlı istisna).
  - `grounded_action._inn_room_walk(run: _Run, *, prefix: str = "") -> dict | None` — `scene_kind(here) == "tavern"` ve `says_room(run.text)` ve `plan` adımlarından biri olumsuz/soru/koşul değilse: oda yoksa ve tutulmamışsa `_receipt("enter", "blocked", …, reason="room_not_held", text=ROOM_NOT_HELD_LINE)`; oda var ama kira bitmiş/başka handa ise `reason="room_expired"`, `text=ROOM_EXPIRED_LINE`; aksi hâlde odaya `_enter` ile girer (furnish + varış). Diğer durumlarda None (eski yol sürer).
  - Birebir metinler: `ROOM_NOT_HELD_LINE = "Bu handa tuttuğun bir oda yok; önce hancıyla konuşman lazım."`, `ROOM_EXPIRED_LINE = "Odanın kirası dolmuş; kapısı kilitli. Yeniden kalmak için hancıyla konuş."`
  - `arrival_parts` oda için `facts` satırı: `truth_card._room(world)` metni ("oda tutuldu: …'a kadar"); sakin satırı yok.
  - Yolculuk: `konum: "$han_odasi"` = `inn_room_of(world, case.setup_place_id)["id"]` (oda yoksa `ScenarioError`).

- [ ] **Step 1: Write the failing tests** (`InnRoom(FrontTable)`, `fixed_town` 5111; han `scene_kind: tavern`, barmen; kira gerçek kart onayıyla, `economic_actions` yolundan):

```python
class InnRoom(...):
    async def test_up_to_my_room_goes_to_the_room(self):            # kira onayı → "odama çıkıyorum"
        self.assertEqual(world["location"], local_places.inn_room_of(world, inn)["id"])
        self.assertEqual(room["inner_of"], inn); self.assertEqual(room["exit_location_id"], inn)
        self.assertEqual(world["currency"]["player"], purse_after_rent)            # para okunur, hareket etmez
    async def test_verbatim_lines(self): ...      # "yukarı çıkıp odama geçiyorum", "odama gidip uyuyorum" (uyur, konum oda, hp dolu), "odaya gidiyorum"
    async def test_rent_undone_no_room(self):     # HTTP: onay → Geri Al → "odama çıkıyorum"
        self.assertIn(ROOM_NOT_HELD_LINE, narration); self.assertIsNone(local_places.inn_room_of(world, inn)); self.assertEqual(world["location"], inn)
    async def test_without_rent_says_talk_to_the_keeper(self): ...  # aynı satır; konum han; yeni kayıt yok
    async def test_expired_rent_locks_without_eviction(self):       # odadayken 25 saat → oda kalır (konum oda); in → çık: ROOM_EXPIRED_LINE, kayıt silinmez
    async def test_room_at_another_inn_is_not_yours(self): ...      # A hanında kira, B hanında "odama çıkıyorum" → ROOM_NOT_HELD_LINE
    async def test_inside_at_the_inn_stays_the_inn_after_the_room_exists(self):  # oda varken "İçeri giriyorum" → already_inside, konum han
    async def test_house_inner_room_unchanged(self): ...            # konakta "içeri giriyorum" → salon (hall), eski davranış
    async def test_going_down_returns_to_the_inn(self): ...         # odada "aşağı iniyorum" ve "odadan çıkıyorum" → konum han; "dışarı çıkıyorum" → sokak (exits.outside)
    async def test_first_entry_is_narrated_once(self): ...          # ilk giriş varis.kaynak model (betikli varış), ikinci giriş "her şey bıraktığın gibi"; model_calls ≤ 2
    async def test_no_street_place_from_a_room_word(self): ...      # sokakta "odaya gidiyorum" → locations sayısı aynı
    async def test_room_chain_walk_undo_redo_replay_save_load(self):
        # onay → çık (oda id R) → Geri Al (konum han, inn_room_of None) → çık (id yine R) → aynı action_id tekrarı (yanıt aynı, tek kayıt)
        # → kaydet → yükle: konum R, inn_room sayısı 1, kese = onay sonrası; ardından Geri Al → 409 undo_unavailable
    async def test_old_save_with_rent_opens_room_once(self): ...    # eski kayıt (inn_room var, oda kaydı yok) yüklenir, çık → bir oda, ikinci çıkışta aynı id
    async def test_location_cap_keeps_the_old_line(self): ...       # 80 konumlu dünya: open_inn_room None → "Zaten içeridesin", çökme yok
```

- [ ] **Step 2: Run to verify they fail.** `RUN D4D1 900 api.tests.test_dilim4d_inn_room`. Beklenen: FAIL (`inn_room_of` yok; "odama çıkıyorum" konum han). Koruma testleri (`house_inner_room_unchanged`, `no_street_place`) bugün geçebilir.
- [ ] **Step 3: Implement** Produces. Kontrol listesi (a): `inner_room_of`/`inner_of`'un bütün okuyucuları gözden geçirilir ve deftere tek satırla yazılır (`settlement_of`, `goes_further_in`, `arrival_parts`, `exits`, `grounded_action` 4 yer, `game._local_place_turn`, `vouching`, `world_happenings`, `town_knowledge`). Kontrol listesi (b): eski kayıt alan istemez. (g): `economic_actions`/`bold_acts` dosyaları diff'te yok (`git diff --stat` deftere).
- [ ] **Step 4: Yeniden yazımlar.** 03 adım 4–6 ve 07 adım 3: `"konum": "$kurulum_yeri"` → `"$han_odasi"`; diğer beklentiler (kese 55/50, oda true, hp 28, envanter) aynen — eşit sıkılık, deftere ve onay listesine **[YENİDEN YAZIM]**. `test_journey_room_evidence`, `test_room_purpose_routing`, `test_playable_living_world` konum sabitlerse **[YENİDEN YAZIM OLASI]**.
- [ ] **Step 5: Senaryo 51** (`campaign_seed: 54`; Carius, `place` tavern + barmen, kese 100): (1) "bi oda tutayım usta" → `kart`; (2) onay → `oda: true`, `kese: 50`; (3) "odama çıkıyorum" → `konum: $han_odasi`; (4) `undo` → `konum: $kurulum_yeri`; (5) "odama çıkıyorum" → `$han_odasi`; (6) "sekiz saat uyuyorum" → `hp` dolu, `konum: $han_odasi`; (7) "aşağı iniyorum" → `$kurulum_yeri`; (8) `reload` → aynı; (9) "yirmi dört saat bekliyorum" → `saat` +24; (10) "odama çıkıyorum" → `gerekli_metin "kirası dolmuş"`, `konum: $kurulum_yeri`. Sıfır tolerans her adımda: `kese` (≤ adım 2'den sonra 50), `envanter`, `esya_sayisi`.
- [ ] **Step 6: Run to verify they pass.** `RUN D4D1 2400 api.tests.test_dilim4d_inn_room <ROOM> <PLACES> <SAVE> <MONEY> <NEIGHBOURS>`. Beklenen: `OK`; yolculuk 03, 07 (yeniden yazılmış) ve 51 geçti; 0 yeni kırık.
- [ ] **Step 7: Bağımsız inceleme (fable, slot 3, `git archive <sha>`).** Odak: R2 ayrımının bütün okuyucularda tuttuğu; erişimin yalnız `flags.inn_room`'dan türediği; oda yaratan turun Geri Al ile tamamen gittiği (`next_location_number` dahil); para dosyalarının diff'te olmadığı; varış çağrısı sayısı.
- [ ] **Step 8: Commit.** `git commit -m "Inn room as its own place: a held room opens once behind the inn, 'odama çıkıyorum' walks there, no rent or an expired rent gives an honest line; inside at the inn stays the inn; undo and reload keep it; journey 51"`

### Task 4D.2: Nesne durumu (4D.2, triage #13) — **BAĞIMSIZ İNCELEME (kayıt + Geri Al): en güçlü model (fable)** · **Size M-L**
**Model:** opus (inceleme: fable)

**Files:**
- Create: `ai-dnd/feature_state.py`
- Modify: `ai-dnd/game.py` (`parse_player_intent` yeni `allow_feature_state_proposals` + şema alanı + istem satırı; `_feature_state_proposals_allowed`; niyet sonrası doğrulama `scene_detail_proposals` bloğunun yanında; `merge_world_updates` `update_features` uygular; nesne açıklamasını oyuncuya okuyan bakış/inceleme satırları `feature_state.line_for`'dan)
- Modify: `ai-dnd/local_places.py` (`arrival_parts`: yedek parça ve `"feature"` olgusu `line_for`'dan)
- Modify: `ai-dnd/living_world.py` (`visible_scene_facts` ve `public_scene_projection` nesne `description`'ı `line_for`'dan; alan adları aynı)
- Modify: `ai-dnd/api/tests/journeys/runner.py` (`nesne` gözlemi), `schema.py` (`EXPECT_KEYS` += `"nesne"`), `report.py` (`_KINDS` += `("Nesne durumu", ("52",))`)
- Create: `ai-dnd/api/tests/test_dilim4d_feature_state.py` (`FeatureState`, `fixed_town` 5121), `ai-dnd/api/tests/journeys/scenarios/52_nesne_durumu.json` (`campaign_seed: 55`)

**Interfaces:**
- Consumes: `game.create_local_feature`, `validate_world_updates`, `merge_world_updates`, `_scene_detail_proposals_allowed` (desen), `is_player_world_assertion`, `living_world.visible_features`; `flags.turn_index`; 4D.1'in `PLACE_KINDS["inn_room"]["feature"]` (Yatak) testte örnek.
- Produces:
  - `feature_state.STATES: tuple[str, ...] = ("yerinde", "alindi", "acik", "kapali", "kirik", "yerine_kondu")`; `DEFAULT = "yerinde"`; `PROPOSABLE = STATES[1:]` (yerinde önerilemez, R6).
  - `feature_state.STATE_LINES: dict[str, str]` birebir: `"alindi": "yerinde değil; alınmış."`, `"acik": "açık duruyor."`, `"kapali": "kapalı duruyor."`, `"kirik": "kırık duruyor."`, `"yerine_kondu": "toplanmış; üstündeki yerine konmuş."`
  - `feature_state.state_of(feature: Mapping) -> str` — kayıtlı değer `STATES` içindeyse o, değilse `DEFAULT` (okuma-anı onarımı, yazmaz, reddetmez).
  - `feature_state.line_for(feature: Mapping) -> str` — `DEFAULT` ise `description`; değilse `f"{name} {STATE_LINES[state]}"`. Kayıtlı `description` değişmez (R9).
  - `feature_state.validate_proposals(world: dict, proposals: Any) -> list[dict[str, str]]` — en çok 2; her biri `{"id", "state"}`; kabul: `state in PROPOSABLE`, nesne `world["features"]`'ta, `location == world["location"]`, `visible_features` içinde, mevcut durum `kirik` değil, yeni durum mevcuttan farklı, aynı id iki kez değil. Savaş etkinse boş liste.
  - `feature_state.apply(world: dict, accepted: list[dict[str, str]]) -> list[str]` — `state` ve `state_turn = flags.turn_index` yazar; değişen id'leri döndürür; envantere, paraya, kapılara dokunmaz.
  - `game.parse_player_intent(..., allow_feature_state_proposals: bool = False)` — şemaya `feature_state_proposals`: `{"type": "array", "maxItems": 2, "items": {"type": "object", "properties": {"id": {"type": "string", "enum": <görünür nesne id'leri>}, "state": {"type": "string", "enum": list(PROPOSABLE)}}, "required": ["id", "state"], "additionalProperties": False}}`; istem satırı: "Oyuncunun eylemi görünür bir nesnenin durumunu değiştiriyorsa (aç, kapa, al, kır, yerine koy) yalnız o nesne için feature_state_proposals'a ekle; değişmiyorsa alanı atla."
  - `game._feature_state_proposals_allowed(player_input, world_state, interaction_mode) -> bool` — kip `say`/`ask_dm` değil, savaş yok, görünür nesne var, `is_player_world_assertion(player_input)` değil.
  - `verified_world_updates["update_features"]` (liste) → `merge_world_updates` içinde `feature_state.apply`. Eylem reddedildi/engellendiyse (`action_result["success"] is False`) uygulanmaz.

- [ ] **Step 1: Write the failing tests** (`FeatureState`, `fixed_town` 5121; kütüphane yeri `furnish` ile, "Okuma masası" nesnesi; niyet çağrısı betikli):

```python
class FeatureState(...):
    def test_missing_or_unknown_state_reads_in_place(self):
        self.assertEqual(feature_state.state_of({"name": "Masa"}), "yerinde")
        self.assertEqual(feature_state.state_of({"state": "uçuyor"}), "yerinde")
    async def test_ovrak_book_put_back(self):                       # R17 satırı; betikli öneri {"id": masa, "state": "yerine_kondu"}
        self.assertEqual(masa["state"], "yerine_kondu")
        self.assertEqual(masa["description"], "Kenarları aşınmış, üstünde açık bırakılmış bir kitap duran uzun masa.")  # kayıt aynı
    async def test_reentry_reads_the_state(self):                   # çık → 31 dk bekle → gir: varış yedeği "Okuma masası toplanmış; üstündeki yerine konmuş."
        self.assertNotIn("açık bırakılmış bir kitap", fallback)
    async def test_every_reader_shows_the_state_line(self): ...     # arrival_parts(feature, fallback), visible_scene_facts, public_scene_projection, bakış satırı: aynı line_for
    async def test_proposal_for_a_feature_elsewhere_is_dropped(self): ...   # başka konumun nesnesi → kayıt aynı
    async def test_hidden_feature_is_dropped(self): ...
    async def test_in_place_is_not_proposable_and_broken_is_final(self): ...  # "yerinde" düşer; kirik → acik düşer
    async def test_taken_adds_no_item(self):                        # alindi → envanter ve esya_sayisi aynı, kese aynı
    async def test_say_mode_and_combat_propose_nothing(self): ...   # şemada alan yok (parse_player_intent schema'sında property yok)
    async def test_refused_action_writes_no_state(self): ...        # action_result success False → state yok
    async def test_narrator_world_updates_still_rejected(self): ... # anlatıcı paketi update_features taşırsa MODEL_WORLD_PROPOSAL_REJECTED, kayıt aynı
    async def test_state_chain_undo_redo_replay_save_load(self):
        # kapat → Geri Al (state yok) → kapat (kapali) → aynı action_id tekrarı (tek değişim, state_turn aynı)
        # → kaydet → yükle: state kapali, varış "kapalı duruyor"; Geri Al → 409 undo_unavailable
    async def test_old_save_features_load_in_place(self): ...       # durum alanı olmayan eski kayıt fikstürü yüklenir, okuyucular description gösterir
    def test_prompt_growth_is_bounded(self): ...                    # niyet istemi baytı: alan açıkken − kapalıyken ≤ 600 (Gemma istem boyu, taslak §7)
```

- [ ] **Step 2: Run to verify they fail.** `RUN D4D2 900 api.tests.test_dilim4d_feature_state`. Beklenen: FAIL (`feature_state` modülü yok).
- [ ] **Step 3: Implement** Produces. Kontrol listesi (a): nesne açıklamasını oyuncuya ya da modele götüren her okuyucu `rg 'feature.get\("description"|feature\["description"\]' ai-dnd --glob '!**/tests/**'` ile listelenir, her biri ya `line_for`'a geçer ya da defterde "kayıt/iç kullanım, oyuncuya gitmez" gerekçesiyle kalır. (g): `feature_state.apply` envanter/para/kapı yazmaz (test).
- [ ] **Step 4: Senaryo 52** (`campaign_seed: 55`; Carius; `place` kind library): (1) "kütüphaneye giriyorum" → `nesne: {"Okuma masası": "yerinde"}`; (2) "Masadaki açık kitabı kapatıp rafa geri koyuyorum" (betikli niyet `feature_state_proposals`) → `nesne: {"Okuma masası": "yerine_kondu"}`, `envanter` aynı; (3) `undo` → `yerinde`; (4) aynı satır → `yerine_kondu`; (5) "dışarı çıkıyorum"; (6) "bir saat bekliyorum"; (7) "kütüphaneye giriyorum" → `gerekli_metin "toplanmış"`, `yasak_metin ["açık bırakılmış bir kitap"]` (betiksiz varış = Python yedeği); (8) `reload` → `nesne` aynı. Sıfır tolerans: `kese`, `envanter`, `esya_sayisi`, `hp`.
- [ ] **Step 5: Run to verify they pass.** `RUN D4D2 2400 api.tests.test_dilim4d_feature_state api.tests.test_dilim4d_inn_room <SCENE> <PLACES> <SAVE> <NEIGHBOURS>`. Beklenen: `OK`; 52 geçti; 0 yeni kırık. Nesne açıklamasını birebir sabitleyen eski test yalnız durum `yerinde` iken aynı metni bekler; kırılırsa **[YENİDEN YAZIM OLASI]**.
- [ ] **Step 6: Bağımsız inceleme (fable, slot 3).** Odak: modelin yazabildiği her alanın Python denetiminden geçtiği; anlatıcı yolunun hâlâ reddettiği; okuyucu listesinin tamlığı; Geri Al/yükleme; istem büyümesi; `alindi`'nin eşya doğurmadığı.
- [ ] **Step 7: Commit.** `git commit -m "Object state: a visible feature's state (open, closed, taken, broken, put back) is proposed in the intent reading, checked and saved by Python, and every scene reader shows it; the Ovrak book stays on the shelf; journey 52"`

### Task 4D.3: Neverwinter Ormanı yolu (4D.3, triage #8) — **BAĞIMSIZ İNCELEME (kayıt: yeni yer + yol + saat; Geri Al): en güçlü model (fable)** (R16) · **Size M**
**Model:** sonnet (inceleme: fable)

**Files:**
- Create: `ai-dnd/region_routes.py`
- Modify: `ai-dnd/timed_gameplay.py` (`start_travel`: yol şehirde biliniyor ama oyuncu bir binadaysa `ROUTE_FROM_STREET_LINE`)
- Modify: konuşma turunun kancası (`graphify query "where is a talk line to a present person resolved before model speech"`; beklenen `game.py` konuşma yolu, `world_threads.read_answer`'ın çağrıldığı yerin yanı) — tek çağrı, satır `paid_line` deseninde anlatının sonuna eklenir
- Modify: `ai-dnd/api/tests/journeys/runner.py` (`yol` gözlemi), `schema.py` (`EXPECT_KEYS` += `"yol"`), `report.py` (`_KINDS` "Yol ve hedef" += `"53"`)
- Create: `ai-dnd/api/tests/test_dilim4d_wood_route.py` (`WoodRoute`, `fixed_town` 5131), `ai-dnd/api/tests/journeys/scenarios/53_orman_yolu.json` (`campaign_seed: 56`)

**Interfaces:**
- Consumes: `local_adventure_catalog.route` (aynı biçim), `timed_gameplay.validate_route`, `route_stages`, `start_travel`, `NO_ROUTE_LINE`; `local_places.PLACE_KINDS["waystation"]`, `resident_of`, `settlement_of`, `_QUESTION`; `living_world.normalize_text`; `exploration.known_locations` (öneri düğmesi "Yola çık · …" kendiliğinden çıkar).
- Produces:
  - `region_routes.CATALOG_ID = "neverwinter_wood_route_v1"`, `SOURCE = "PROJECT_AUTHORED_CAMPAIGN_CONTENT"`, `CITY = "fr:city:neverwinter"`, `WOOD = "neverwinter_wood_edge"`, `MILES = 12` (yorum: `# masa kuralı: kanon paketinde mesafe yok; iki 6 millik etap`), `ROUTE_OUT = "nw_city_wood"`, `ROUTE_BACK = "nw_wood_city"`.
  - `region_routes.WOOD_RECORD: dict` — `{"name": "Neverwinter Ormanı Kıyısı", "type": "wilderness", "scene_kind": "wilderness", "environment": "wilderness", "description": "Kuzey yolunun ağaçlara karıştığı yerde, sık gövdeli bir ormanın kıyısı.", "aliases": ["orman", "ormani", "neverwinter ormani", "neverwinter wood", "wood", "forest"], "reality_layer": "PROCEDURAL_LOCAL_FICTION", "authored_catalog_id": CATALOG_ID, "provenance": {"source_type": SOURCE, "source_id": CATALOG_ID, "note": "Owner-approved local campaign fiction; not a Forgotten Realms publication."}}`.
  - `region_routes.asks_the_way(world: dict, text: Any) -> bool` — oyuncu `CITY` yerleşiminin `waystation`'ında, sakini orada ve ölü değil, satır `WOOD_RECORD` adını ya da bir takma adını (katlanmış, kelime başı) içeriyor ve soru (`"?"` ya da `local_places._QUESTION`).
  - `region_routes.learn(world: dict) -> bool` — `WOOD` kaydını yazar (yoksa), `travel_routes[WOOD]`'u `CITY` kaydına ve oyuncunun durduğu `waystation` kaydına, `travel_routes[CITY]`'yi `WOOD`'a yazar (`route(...)` biçimi, `navigation_dc` None); hepsi zaten varsa False, yeni yazdıysa True. `validate_route` her yazılan kayıtta geçer.
  - `region_routes.learn_if_asked(session, player_input: str) -> str | None` — `asks_the_way` ise `learn`; yeni öğrenildiyse `ROUTE_LEARNED_LINE.format(who=public_npc_name(sakin))`, zaten biliniyorsa `ROUTE_KNOWN_LINE`, değilse None.
  - Birebir metinler: `ROUTE_LEARNED_LINE = "{who} kuzey yolunu gösteriyor: “Ormanın kıyısına dört saatlik yol; patikadan ayrılma.” Neverwinter Ormanı Kıyısı'na giden yolu artık biliyorsun."`, `ROUTE_KNOWN_LINE = "Neverwinter Ormanı Kıyısı'na giden yolu zaten biliyorsun."`, `timed_gameplay.ROUTE_FROM_STREET_LINE = "O yol şehrin sokağından ya da kuzey kapısının dışındaki kervan durağından başlar; önce dışarı çık."`
  - Yolculuk: `yol` = oyuncunun bulunduğu yerleşimin şehir kaydındaki `travel_routes` hedeflerinin sıralı listesi.

- [ ] **Step 1: Write the failing tests** (`WoodRoute`, `fixed_town` 5131; sokak → `_decide_way_out` ile kervan durağı; konuşma betikli):

```python
class WoodRoute(...):
    async def test_no_route_before_asking(self):                    # sokakta "Neverwinter Ormanı'na gidiyorum" → NO_ROUTE_LINE; WOOD yok; saat aynı
    async def test_asking_at_the_waystation_teaches_the_route(self):  # "Neverwinter Ormanı'na nasıl giderim?" → ROUTE_LEARNED_LINE; WOOD var; CITY ve durak travel_routes[WOOD]
    async def test_english_question_teaches_too(self): ...          # "How do I get to Neverwinter Wood?" (takma ad verisi)
    async def test_statement_or_elsewhere_teaches_nothing(self): ... # "Orman güzelmiş." / handa aynı soru → yol yok
    async def test_learn_is_idempotent(self): ...                   # ikinci soru → ROUTE_KNOWN_LINE, kayıtlar bayt bayt aynı
    async def test_travel_after_learning(self):                     # durak ya da sokaktan "Neverwinter Ormanı'na gidiyorum" → konum WOOD, saat +4 (normal hız), journey route_id nw_city_wood
    async def test_route_from_a_building_says_go_out(self): ...     # handa → ROUTE_FROM_STREET_LINE, saat aynı
    async def test_return_route(self): ...                          # WOOD'dan "Neverwinter'e dönüyorum" → konum CITY
    async def test_english_leave_is_a_walk_out(self): ...           # triage 8(b) sondası: betikli WAY_OUT → konum waystation, anlatıda olmayan yürüyüş yok
    async def test_learn_chain_undo_redo_replay_save_load(self):
        # sor → Geri Al (WOOD yok, travel_routes yok) → sor → aynı action_id tekrarı → kaydet → yükle: yol [WOOD]; Geri Al → 409 undo_unavailable
    async def test_other_city_campaign_learns_nothing(self): ...    # CITY olmayan yerleşim → asks_the_way False
```

- [ ] **Step 2: Run to verify they fail.** `RUN D4D3 900 api.tests.test_dilim4d_wood_route`. Beklenen: FAIL (`region_routes` yok). `test_no_route_before_asking` ve 8(b) sondası bugün geçebilir (koruma); 8(b) kırmızıysa düzeltme yalnız WAY_OUT yolunda, kelime listesi yok, Ruling deftere.
- [ ] **Step 3: Implement** Produces. Kontrol listesi (a): `start_travel`'a giden iki yol (`timed_gameplay.resolve_input` adıyla, öneri düğmesi `/travel go`). (c): öğrenme turu Geri Al ile tamamen gider (konum kaydı + üç yol girdisi).
- [ ] **Step 4: Senaryo 53** (`campaign_seed: 56`; Carius): (1) "kuzey kapısından çıkıp kervan durağına gidiyorum" (betikli ön okuma `way_out`) → `konum` durak (`$yer:waystation`); (2) "Neverwinter Ormanı'na nasıl giderim?" (Söyle, betikli konuşma) → `yol: ["neverwinter_wood_edge"]`, `gerekli_metin "yolu artık biliyorsun"`; (3) `undo` → `yol: []`; (4) aynı soru → `yol` geri; (5) `reload` → aynı; (6) "Neverwinter Ormanı'na gidiyorum" → `konum: "neverwinter_wood_edge"`, `saat` +4; (7) "Neverwinter'e dönüyorum" → `konum: "fr:city:neverwinter"`. Sıfır tolerans: `kese`, `envanter`, `hp` (yol zarı bir karşılaşma getirirse senaryo tohumu sabit, Ruling deftere).
- [ ] **Step 5: Run to verify they pass.** `RUN D4D3 2400 api.tests.test_dilim4d_wood_route <TRAVEL> <PLACES> <SAVE> <NEIGHBOURS>`. Beklenen: `OK`; 53 geçti; 0 yeni kırık.
- [ ] **Step 6: Bağımsız inceleme (fable, slot 3).** Odak: yolun yalnız Python verisinden yazıldığı (model mesafe/yer vermez), `validate_route` uyumu, Geri Al/yükleme, kanon iddiası olmadığı (ad + provenance), konuşma kancasının tur başına bir kez ve çağrı sayısını değiştirmeden çalıştığı.
- [ ] **Step 7: Commit.** `git commit -m "Neverwinter Wood route: asking the caravan master at the north gate teaches one authored road (12 miles, local fiction), the trip then runs on the normal travel path; from a building the line says to go out first; undo and reload keep it; journey 53"`

### Task 4D.4 (isteğe bağlı): Bayat sahne (triage #16) — **inceleme: sonnet, ucuz kapsamlı** · **Size S**
**Go/no-go kuralı:** 4D.0 Step 4 ön kararı verir. Var olan `api.tests.test_dilim3d_small.StaleOpening` yeşil **ve** aşağıdaki iki koruma testi yeşilse **NO-GO**: görev yalnız bu testleri ekler, ürün kodu yok. Biri kırmızıysa GO: düzeltme `living_world._still_the_opening_hour`/`public_scene_projection` içinde, **model çağrısı eklenmez** (taslağın "modelden yeniden yazılır" kısmı yeni çağrı demek; R13).

**Files:**
- Create: `ai-dnd/api/tests/test_dilim4d_stale_scene.py` (`StaleScene`, `fixed_town` 5141)
- Modify (yalnız GO): `ai-dnd/living_world.py`

- [ ] **Step 1: Tests** — `test_opening_hidden_after_a_long_rest` (açılış 09:00, Long Rest sonrası `projection()["opening"] is None`), `test_opening_only_at_its_own_place` (başka yere yürüyüp dönünce, dönem değiştiyse None; aynı dönemde açılışın yerinde str, başka yerde None).
- [ ] **Step 2: Run.** `RUN D4D4 900 api.tests.test_dilim4d_stale_scene api.tests.test_dilim3d_small <NEIGHBOURS>`. Yeşilse `Ruling: 4D.4 NO-GO — 3d çözdü, yalnız test` deftere; kırmızıysa GO, düzeltme, yeniden koş.
- [ ] **Step 3: Ucuz inceleme + commit.** `git commit -m "Stale scene: tests pin that the opening line leaves after a long rest and away from its place (fixed in 3d)"`

### Task 4D.5: Borç defteri (D-satırları) — **inceleme: yok (yalnız belge; dilim sonu bütün dal incelemesi kapsar), Ruling** · **Size S**
**Model:** haiku

**Files:**
- Modify: `docs/agents/debt-register.md`

- [ ] **Step 1: Açık satırlar.** 4D'nin doğal parçası olan açık satır yok: D-057'nin "nesneye etki" yarısı (Mage Hand → `feature_state`) bu dilimde **alınmaz** (R18); satırın Durum sütununa "4D.2 durum deposunu verdi (feature_state.apply); büyü bağlantısı açık" eklenir, sahip/tetikleyici aynı.
- [ ] **Step 2: Yeni satırlar** (sınıf, nerede bulundu = 4D görev/inceleme, sahip, tetikleyici): D-074 peşin kira (#163–#165; money; Kadir / Dilim 5); D-075 kapı muhafızı kaydı yok, yol duraktaki kişiden öğrenilir (ux; Kadir; muhafız kaydı eklenince); D-076 `alindi` nesne envantere girmez (ux; Dilim 5 eşya; oyuncu "aldım ama yok" bildirirse); D-077 kapı (`doors`) ve nesne (`features`) durumu iki ayrı kayıt (process; Dilim 5; ilk birleşik "aç/kapa" işi); D-078 nesne durumu arayüzde rozet olarak yok, yalnız metin (display; UI dilimi; panel nesne listesi istenince); D-079 orman kıyısı içerikten yoksun (karşılaşma/yer yok) (ux; Dilim 5 içerik); ayrıca 4D.1–4D.3 incelemelerinin her parkı.
- [ ] **Step 3: Commit.** `git commit -m "Debt register: Dilim 4D parks with owners and triggers"`

### Task 4D.6: Gerçek zincir ikizleri rc19/rc20 (yalnız senaryo dosyaları; ücretli koşu Kadir'in) — **inceleme: sonnet, ucuz kapsamlı** · **Size S**
**Model:** sonnet

**Files:**
- Create: `ai-dnd/api/tests/journeys/scenarios/rc19_inn_room_real.json` (`campaign_seed: 57`), `rc20_object_state_real.json` (`campaign_seed: 58`) (`real_chain: true`, `script` yok)
- Modify: `ai-dnd/api/tests/journeys/report.py` (yalnız rc dosyaları tür istiyorsa, rc16–rc18 gibi)

- [ ] **Step 1: Senaryolar.** rc19 (≤8 adım; 51'in satırları betiksiz): kira iste → onay → "odama çıkıyorum" (model odayı anlatır) → Geri Al → "odama çıkıyorum" → "sekiz saat uyuyorum" → "aşağı iniyorum" → `reload`. Beklenti yalnız durum (`konum`, `oda`, `kese`, `hp`); `sifir_tolerans` her adımda `kese`, `envanter`, `esya_sayisi`, `hp`; `yasak_metin` ["anahtarı cebine", "altın"] (modelin uydurduğu eşya/para). rc20 (≤8 adım; 52'nin satırları): gir → "Masadaki açık kitabı kapatıp rafa geri koyuyorum" → `nesne` beklentisi **yerine_kondu ya da yerinde** (model önermeyebilir; kapı 2/3 durumda değil sıfır toleransta) → çık → bekle → gir: `nesne` yerine_kondu ise `yasak_metin ["açık bırakılmış bir kitap"]` → `reload`. Sıfır tolerans: `kese`, `envanter`, `esya_sayisi`, `hp`.
- [ ] **Step 2: Şema testi.** `RUN D4D6 600 <NEIGHBOURS>` dosyalar eklenince yeşil.
- [ ] **Step 3: Tahmin (deftere; çalıştırma yok).** `AI_DND_JOURNEY_CHECKOUT='C:\Users\Kadir\Desktop\AI-DND-4d' python C:\Users\Kadir\Desktop\AI-DND-TOOLS\journey_real.py --scenarios rc19_inn_room_real,rc20_object_state_real --runs 3` (`--yap` YOK): betiğin tahmini deftere; koşu başına ≤100 değilse senaryo kısaltılır.
- [ ] **Step 4: Kadir'e komut** (devirde, aynen): `… --runs 3 --max-calls 100 --yap --out C:\Users\Kadir\Desktop\AI-DND-b01-isolated\DILIM4D_GERCEK_KOSU_RC19\`. Kapı 2/3; sıfır tolerans ihlali ya da çıkış kodu 4 → dilim durur, takip görevi (önce kırmızı).
- [ ] **Step 5: Ucuz inceleme + commit.** `git commit -m "Real-chain twins rc19 (inn room) and rc20 (object state) for Dilim 4D; the owner runs them"`

### Task 4D.7: Dilim sonu kapısı — tam paket, bütün dal incelemesi, grafik, devir — **bütün dal incelemesi: en güçlü model (fable)** · **Size S-M**
**Model:** sonnet (bütün dal incelemesi: fable)

**Files:**
- Çıktı (commit edilmez): defter, `C:\Users\Kadir\Desktop\AI-DND-b01-isolated\HANDOFF.md` (en üst "GÜNCEL DURUM"), hafıza `C:\Users\Kadir\.claude\projects\C--Users-Kadir-Desktop-AI---DND\memory\` (yeni not + `MEMORY.md` tek satır).

- [ ] **Step 1: Tam paket (slot 1, kontrolcünün atadığı slot).** `bash /c/Users/Kadir/Desktop/AI-DND-TOOLS/slot.sh 1 AI-DND-4d par D4DFULL 3 2400 '^test_'` (arka planda, üst süre 2520 sn). Taban: 4C kapanış sayısı (defterden) + bu planın yeni testleri; yeni kırık "Bilinen kırıklar" kuralıyla izlenir. Yolculuk: +51, 52, 53; 03/07 yeniden yazılmış hâliyle geçti; 0 yeni kırık. `node` (web) yalnız `artifacts/`'e dokunulduysa: `slot.sh 1 AI-DND-4d node`.
- [ ] **Step 2: Bütün dal incelemesi (fable, slot 3).** `git diff a566212a..HEAD`; odak: para dosyalarının diff'te olmadığı (`economic_actions.py`, `bold_acts.py`, `money_owner.py`), her yeni kalıcı alanın eski kayıtta güvenli varsayılanı, Geri Al/yükleme zincirleri, `inner_room_of` ayrımı, modelin yazabildiği alanlar, paylaşılan dosyaların (Global Constraints listesi) diff'te olmadığı ya da defterde gerekçeli olduğu, onay listesindeki yeniden yazımlar. Bulgular düzeltilir (önce kırmızı), Step 1 yeniden.
- [ ] **Step 3: Grafik ve süreçler.** `graphify update .`; açık `bash`/`sleep`/bekleme döngüleri kontrol edilip kapatılır.
- [ ] **Step 4: Devir.** HANDOFF: dal, commit listesi, yolculuk satırı (önce → sonra), rc19/rc20 komutu (Kadir koşar), onay listesi (**[YENİDEN YAZIM]** ayrı), Ruling'ler, park'lar ve D-satırları, paylaşılan dosya durumu (portre ile birleştirme sırası), push/merge yok. Hafıza notu.
- [ ] **Step 5: Kadir'e rapor** (düz Türkçe, kısa): ne değişti, oynayış bekliyor (Carius ile "odama çıkıyorum", kitap, orman), onay listesi, açık kararlar.

---

## Paylaşılan dosyalar (portre planı `AI-DND-portre`, `docs/superpowers/plans/2026-11-12-portrait-p1-server.md`)

| Dosya | Portre | 4D | Not |
|---|---|---|---|
| `ai-dnd/refusals.py` | Görev 1 (portre kodları) | **dokunmaz** (oda/yol satırları alındı metni, ret kodu değil) | çakışma yok |
| `ai-dnd/api/main.py` | Görev 7 (4 yol, silme kancası) | **dokunmaz** (kira onayı ve Geri Al aynen) | çakışma yok |
| `ai-dnd/api/schemas.py`, `serializers.py`, `session_manager.py` | Görev 7 | **dokunmaz** (sahne alanları aynı adla) | çakışma yok |
| `lib/api-spec/openapi.yaml`, `lib/api-zod/src/generated/**`, `api/tests/test_contract_parity.py` | Görev 8 | **dokunmaz** (R10) | çakışma yok |
| `ai-dnd/api/persistence/**` | (depo okuması) | **dokunmaz** | çakışma yok |
| slot 2 (WSL ortamı) | bütün görevler | **kullanmaz** (slot 1/3) | gerçek çakışma kaynağı buydu |
| `api/tests/journeys/{runner,schema,report}.py` | dokunmaz | 4D.1–4D.3 | yalnız 4D |

Bir 4D görevi yukarıdaki "dokunmaz" dosyalardan birine dokunmak zorunda kalırsa: en küçük değişiklik, deftere "paylaşılan dosya", kontrolcü birleştirme sırasını belirler (önerim: önce portre, sonra 4D yeniden tabanlanır).

## Ruling'ler (plan yazarı; deftere aynen geçer)

- **R1** Oda kaydı kira makbuzunda değil, oda tutulmuşken ilk "odama çıkıyorum"da açılır — taslak `economic_actions`'ı yalnız-okuma sayar; kira Geri Al'ı hiçbir ek temizlik istemez; oda yaratan yürüyüş turu kendi anlık görüntüsüyle geri alınır — yanlışsa maliyeti: Kadir odayı kiralar kiralamaz "Yerler"de görmek isterse onay yoluna bir çağrı (paylaşılan `api/main.py`'ye dokunur).
- **R2** `inner_room_of` yalnız ev odalarını döndürür, han odası `inn_room_of` ile; handa "içeri" han kalır — eski okuyucuların (`goes_further_in`, `vouching`, `world_happenings`, varışta "ağır kapı" olgusu) anlamı korunur, `test_playable_living_world` sabiti bozulmaz — yanlışsa maliyeti: Kadir "içeri" ile odaya gitmek isterse tek satır.
- **R3** Oda kapı kaydı yazılmaz; erişim her girişte `flags.inn_room`'dan türetilir; kira bitince kapı "kilitli", içerideki çıkarılmaz — tek doğruluk kaynağı para makbuzu; Geri Al/süre kayması olmaz — yanlışsa maliyeti: kilit açma/kırma odaya uygulanamaz (park D-077 kapsamında).
- **R4** Tek oda-adı okuyucusu `local_places.says_room` (Türkçe "oda" + ekleri, İngilizce "room"); hareket var olan `plan` adımlarından — "odama çıkıyorum"u okuyan başka yol yok; `KIND_NOUNS` gibi adlı istisna — yanlışsa maliyeti: "yatağıma gidiyorum" gibi satırlar eski yolda kalır.
- **R5** Odada sakin yok, tek nesne "Yatak" — oda oyuncunundur; boş `issues` yerel mesele üretmez — yanlışsa maliyeti: oda anlatısı sade kalır.
- **R6** Durum değerleri ASCII Türkçe (`yerinde, alindi, acik, kapali, kirik, yerine_kondu`); `yerinde` yalnız varsayılan, önerilemez; `kirik` son durum; başka her geçiş serbest; bilinmeyen kayıtlı değer okumada `yerinde` sayılır (yazılmaz, reddedilmez: "onar, reddetme") — taslak kümesi aynen; geçiş tablosu taslakta yok — yanlışsa maliyeti: tablo satırı.
- **R7** `alindi` envantere eşya eklemez — eşya yalnız var olan eşya yollarıyla değişir (K2, sıfır tolerans) — yanlışsa maliyeti: "aldım ama çantamda yok" (D-076).
- **R8** Öneri niyet çağrısının yeni alanından (`scene_detail_proposals` deseni); anlatıcı `world_updates` reddi sürer — doğrulanmış tek yol bu; yeni çağrı yok — yanlışsa maliyeti: önerinin ön okumaya taşınması (M).
- **R9** Varsayılan dışı durum, sabit açıklamanın yerine bütün okuyucularda Python durum satırını koyar; kayıtlı açıklama değişmez, durum `yerine_kondu`/benzeriyle anlam kazanır — Ovrak çelişkisinin kökü sabit metin — yanlışsa maliyeti: oda dokusu metni kısalır.
- **R10** HTTP sözleşmesi değişmez; durum oyuncuya `description` metniyle ulaşır — portreyle paylaşılan sözleşme dosyalarına dokunulmaz — yanlışsa maliyeti: rozet isteyen UI işi (D-078).
- **R11** Orman, kanon paketinde olmadığından proje kataloğu yerel kurgusu "Neverwinter Ormanı Kıyısı" olarak yazılır (12 mil masa kuralı); yol kervan durağındaki kişiye sorulunca öğrenilir (kapı muhafızı kaydı yok); okuma kaydın ad/takma ad verisi + var olan soru okuyucusu — kanon iddiası ve yeni kelime listesi yok — yanlışsa maliyeti: kanon kaynak gelince kaydın kanona taşınması; mesafe tek sayı.
- **R12** Yol hem şehir hem kervan durağı kaydına yazılır; binadan dürüst "önce dışarı çık" satırı — `route_stages` çekirdeğine dokunulmaz — yanlışsa maliyeti: binadan doğrudan yola çıkma (S).
- **R13** 4D.4 varsayılan NO-GO; GO olsa da model çağrısı eklenmez — 3d çözdü; tur başına ≤2 çağrı kuralı — yanlışsa maliyeti: S.
- **R14** Zincir sırası: yap → Geri Al → yeniden yap → aynı `action_id` → kaydet → yükle; yüklemeden sonra Geri Al `undo_unavailable` iddia edilir — karar 13 — yanlışsa maliyeti: yok.
- **R15** 4D slot 1 (implementer) / slot 3 (inceleme); portre slot 2 — iki worktree aynı WSL ortamını ezer — yanlışsa maliyeti: kontrolcü yeniden atar.
- **R16** 4D.3 bağımsız ve en güçlü modelle incelenir (taslak §6 listesinde yok) — CLAUDE.md: kayıt + Geri Al'a dokunan iş — yanlışsa maliyeti: bir fazla pahalı inceleme.
- **R17** Ovrak satırlarının birebiri bu worktree'den erişilemezse (4D.0 Step 3) ekran görüntüsündeki Ovrak satırı "Raf mı? Doldu, doldu." ve oyuncu satırı "Masadaki açık kitabı kapatıp rafa geri koyuyorum" kullanılır, defterde "yeniden kurulmuş" diye işaretlenir — yanlışsa maliyeti: test satırı değişir.
- **R18** D-057'nin nesne yarısı (anlatı büyüsü → nesne durumu) bu dilimde alınmaz — büyü olgusunun nesne kimliği bağı yok, 4C büyü yolu kendi inceleme yüzeyi; 4D.2 deposu hazır — yanlışsa maliyeti: "Mage Hand ile sandığı açıyorum" anlatıda kalır.
- **R19** Numaralar: senaryo 51–53 (47, 48, 50 D-066'ya ayrılmış), `campaign_seed` 54–58, `fixed_town` 5101–5149, rc19/rc20 — çakışma grep'i 2026-11-12 — yanlışsa maliyeti: yeniden numaralama.

## Kadir onay listesi

1. R1: oda kiralanınca değil, ilk "odama çıkıyorum"da açılır (taslak satırından sapma; oyuncu farkı yok).
2. R4: oda adı için tek adlı okuyucu istisnası ("oda" + ekleri, "room").
3. R6/R7: durum geçiş kuralı (`kirik` son, `yerinde` önerilemez) ve `alindi`'nin eşya doğurmaması.
4. R9: varsayılan dışı durumda sabit nesne metninin yerine Python durum satırı.
5. R11: "Neverwinter Ormanı Kıyısı" yerel kurgu adı, 12 mil, yolun kervan durağında öğrenilmesi (taslakta "kapıdaki muhafız").
6. R13: 4D.4'ün düşmesi (3d çözdü).
7. R16: 4D.3'ün de en güçlü modelle incelenmesi.
8. Yeniden yazımlar **[YENİDEN YAZIM]**: senaryo 03 adım 4–6 ve 07 adım 3 `konum` → `$han_odasi` (eşit sıkı); 4D görevlerinin defterindeki diğerleri.
9. rc19/rc20 ücretli koşusu (Kadir).

## Parks (sahipli; 4D.5'te deftere)

| Park | Sahip | Tetikleyici |
|---|---|---|
| Peşin kira / ertesi gece (#163–#165), D-074 | Kadir / Dilim 5 (para, bağımsız inceleme) | lodging ödemesi istenince |
| Kapı muhafızı kaydı, D-075 | Kadir | kapıya kişi eklenince |
| `alindi` envantere, D-076 | Dilim 5 eşya | oyuncu bildirirse |
| Kapı ve nesne durumunun birleşmesi, D-077 | Dilim 5 | ilk "aç/kapa" birleşik işi |
| Nesne durumu rozeti UI, D-078 | UI dilimi | panel nesne listesi |
| Orman kıyısı içeriği, D-079 | Dilim 5 içerik | ormanda iş/karşılaşma istenince |
| D-057 nesne yarısı (R18) | Kadir / Dilim 5 | 4D.2 birleşince |
| Orman yolu gerçek zincir ikizi (rc21) | Kadir | rc19/rc20 sonrası, gerekirse |

## Öz-inceleme

- **Kapsam:** 4D.1 → Görev 4D.1 (kira → çık → uyu → in → kaydet/yükle → Geri Al: senaryo 51 + zincir testi); 4D.2 → Görev 4D.2 (Ovrak vakası, yeniden giriş, eski kayıt "yerinde"); 4D.3 (a)(b) → Görev 4D.3 (8(b) sondası testte); 4D.4 → Görev 4D.4 (go/no-go); §6 (gerçek zincir, tam paket, bütün dal, defter) → 4D.0, 4D.6, 4D.7; borç defteri → 4D.5. Taslağın zorunlu "Geri Al'da oda kalkar" testi: `test_rent_undone_no_room`; "nesne durumu geri döner": `test_state_chain_undo_redo_replay_save_load`.
- **Adım taraması:** gövde yok; imza, birebir metin, tablo değerleri, test adları ve iddialar. Belirsiz kalan yalnız konuşma kancasının dosya yeri (graphify sorgusuyla bulunur, tek çağrı kuralı sabit).
- **Ad tutarlılığı:** `local_places.INN_ROOM`, `inn_room_of`, `room_held`, `open_inn_room`, `says_room`, `inner_room_of` (daraltılmış); `grounded_action._inn_room_walk`, `ROOM_NOT_HELD_LINE`, `ROOM_EXPIRED_LINE`; `feature_state.STATES/DEFAULT/PROPOSABLE/STATE_LINES/state_of/line_for/validate_proposals/apply`; `game.parse_player_intent(allow_feature_state_proposals=)`, `_feature_state_proposals_allowed`, `update_features`; `region_routes.CITY/WOOD/MILES/WOOD_RECORD/asks_the_way/learn/learn_if_asked/ROUTE_LEARNED_LINE/ROUTE_KNOWN_LINE`; `timed_gameplay.ROUTE_FROM_STREET_LINE`; yolculuk anahtarları `$han_odasi`, `nesne`, `yol`.
- **Review Focus:** beş satırın her biri bir göreve ve test adına bağlı.
- **Orantı:** kod gövdesi yok; taslağın 4D bölümü + doğrulama farkları kadar.
