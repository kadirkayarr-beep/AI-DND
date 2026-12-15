# Codex raporlarının doğrulaması (kaynak koda karşı)

Tarih: 17 Kasım 2026. Hedef sürüm: `9f3fe9fac532149683e4dd181f7ba5422f7a8523` (kısaca 9f3fe9fa).
Yöntem: yalnız `git show 9f3fe9fa:<yol>` ve `git grep ... 9f3fe9fa`. Çalışma ağacından okunmadı, hiçbir şey çalıştırılmadı, sunucu açılmadı, kod/dosya değiştirilmedi. Anahtar dosyaları okunmadı. Test koşmadım; "doğru" = kaynakta okudum, "çalıştırıp denedim" değil.
Satır numaraları aşağıda hep 9f3fe9fa'daki satırlardır. "Codex satırı" = Codex raporundaki dosya satırı (K1 = ilk rapor: OLU_KOD_VE_YOLLAR, K2 = ikinci rapor: DENETIM_VE_PLAN).

## 0. Güvenlik uyarısı (önemli)

Güvenlik taraması yapılmadı. Codex raporu da bunu söylüyor (K2 satır 8, "GÜVENLİK DENETİMİ TAMAMLANMADI"). Ben de yapmadım. Bu iki raporun "kritik bulgu yok" demesi güvenlik temizliği kanıtı DEĞİLDİR. Sır taraması, kimlik doğrulama, enjeksiyon, XSS hiç bakılmadı.

## 1. Özet

| Tablo | Satır | Doğru | Kısmen | Yanlış | Kontrol edilmedi |
|---|---|---|---|---|---|
| K1 Tablo 1: ölü kod (71 satır) | 71 | 57 | 0 | 0 | 14 (orta güvenli Python adayları; yalnız 8'i örneklendi, onlar da doğru çıktı ve sayıma dahil) |
| K1 Tablo 2: modelden önce/sonra cümle yakalayan yollar | 45 | 42 | 3 | 0 | 0 (4 satırın iç ayrıntıları örneklem: 124, 134, 136, 137) |
| K1 Tablo 3: oyuncuya görünen sabit cümleler | 134 | 133 | 1 | 0 | 0 |
| K1 Tablo 4: game.py işlev kümeleri | 9 | 8 | 1 | 0 | 0 |
| K1 Tablo 5: testler ve yavaş adaylar (örneklem) | 28 | 15 konum doğru | 0 | 0 | 13 + hepsinin "yavaşlık" iddiası (Codex de ölçmedi) |
| K2 "Orta" bulgular | 9 baktım | 7 | 1 | 0 | 2 (A04, A05 satır içeriği) |

Genel: Codex'in dosya:satır doğruluğu çok yüksek (game.py'deki 47 işlev numarasının 47'si birebir tuttu). Gerçek hatalar küçük ve az; ama Tablo 2'nin "model okumasına göre sıra" sütunu BM için tek başına yeterli ve güvenli bir yön değil (aşağıda 2.1).

En önemli üç bulgu:
1. Konuşma kipinde (say / ask_dm, ya da bir kişi seçilmişken) model hiç okumuyor. `_front_step` 19418-19422: `interaction_mode in {"say","ask_dm"}` ve para/satıcı yoksa `skipped:typed` döner. Yani Tablo 2'deki "Sonra" yazan konuşma kalıpları (satır 121-128, 123, 125) yazılı konuşmada modelden SONRA değil, modelsiz tek karar vericidir. Codex tabloda "Sonra" demiş; bu sadece serbest ("do") metin için doğru.
2. Tüm front okuması bir bayrağa bağlı: `front_proposal.enabled()` yalnız ortam değişkeni "1" ise açık (front_proposal.py:51-52). Yerel oyunda `default_on_for_local_play` ile açık oluyor (front_proposal.py:55-59). Kapalıyken Tablo 2'nin bütün yolları modelsiz çalışan tek yoldur.
3. Codex'in kaçırdığı ölü kod: `everyday_actions.py` içindeki `_PERFORM` (satır 30) ve `resolve` içindeki `kind == "perform"` dalı (145-150) ulaşılamaz. `classify` (55-66) yalnız bell/knock/read/follow döndürüyor. Testte de bunu doğrulayan satır var (`test_lr00_everyday_actions.py:86` ıslık+dans için classify None bekliyor). K1 Tablo 3 girişinde (satır 156) Codex bunu söylemiş ama Tablo 1'e koymamış.

## 2. Tablo 2 (BM listesi): satır satır

Sıra mantığı (doğruladım): `main.py:1576-1587` modeli (front_read_ahead) planlayıcıdan önce çağırıyor. `game.front_read_ahead` 19963-19980. Sonra `_dispatch_player_turn` 20300 başlıyor. `_front_step` zaten okunmuşsa tekrar çağrılmıyor (20380-20386). Aşağıda "sonra" = front okuması yapılmışsa onun ardından; "önce/modelsiz" = model okumasına hiç gerek duymadan.

Sütun: Codex satırı kısa | karar | kanıt (9f3fe9fa) | not.

| # (K1 satırı) | Codex satırı | Karar | Kanıt | Not |
|---|---|---|---|---|
| 101 | "Konuşmayı bitiriyorum" -> "Şu anda sürdürdüğün bir konuşma yok." / "{ad} ile konuşmayı bitiriyorsun." | doğru | game.py:6552-6557 (regex `konusmayi/sohbeti + bitir...`); dispatcher 20352-20379; front_read_ahead bunu dışlıyor 19974 | Tek gerçek "modelden önce" yol. Hazır cümle var, `model_calls: 0`. |
| 102 | `_front_step` erken çıkışlar (saldırı, slash, typed, hedef seçili, yolculuk) | doğru | game.py:19394-19432 | Eksik not: ayrıca hideout içinde (19430), boş girdi, FRONT kapalıyken de atlar. Hazır cümle yok; eski motor yoluna bırakıyor, doğru. |
| 103 | walk_to_talk / walks_out | doğru | game.py:19539-19546 | İşlev adları grounded_action.py:3154 ve 3127'de var. |
| 104 | strike -> kavga başlatamaz | doğru | game.py:19552-19583 | `_blow_stands`, `_blow_in_the_words` mevcut. |
| 105 | "{ad} ile kavga mı başlatıyorsun?" | kısmen | game.py:19874-19884, cümle 19881 | İşlev adı yanlış yazılmış: gerçek ad `_ask_about_the_blow`, `_ask_before_the_blow` yok. Satır ve cümle doğru. |
| 106 | tehdit/hırsızlık/yangın onay soruları | doğru | game.py:19894-19911, cümleler 19903, 19905, 19908 | Kelimesi kelimesine aynı. Dispatcher 20319-20320 ve 20387-20388 çağırıyor. |
| 107 | offered_walk / bag / WAY_OUT / wait | doğru | game.py:19584-19600 | Hazır cümle yok, doğru. |
| 108 | dükkân + herhangi bir "?" -> "Burada {adlar} adlı dükkânlar var." vb. | doğru | `_SHOP_ENTITY_QUERY_PATTERN` 4418-4423; `_shop_presence_question` 4508-4513; dal 22878-22934 | Mod kontrolü YOK: say kipinde de çalışır. "Bu tüccar neden üzgün?" gibi her soru bu listeyi döndürür. `finish_turn` bunu anlatıcıya vermez (21739-21745, action `shop_inquiry`). Yanlış-pozitif riski yüksek, BM adayı. |
| 109 | dükkân + "açma/kurma/oluşturma/ekleme" -> "Anlaşıldı; yeni bir dükkân..." | doğru | game.py:4491-4505; dal 22860-22876, cümle 22869 | |
| 110 | "Yeni dükkân aç" -> hazır tek yanıt yok | kısmen | game.py:4460-4482; dal 22810-22840 | "Hazır yanıt yok" yanlış: limit aşılınca 22830 "Yeni bir dükkânla karşılaşmıyorsun; çevrendeki mevcut dükkânlara bakabilirsin." sabit cümlesi var. Ayrıca 22851 "Dükkânda sana sunulmuş bir ürün ya da fiyat yok; bu yüzden alışveriş yapamıyorsun." Codex'te hiç yok (Tablo 3 eksiği). `"istiyorum"` da yaratma fiili sayılıyor (4476). |
| 111 | "Adamın peşinden gidiyorum" -> takip cümleleri | doğru | everyday_actions.py:31 `_FOLLOW`, 55-66, 134-144; game.py:18461-18520, çağrı 20673 | Soru, olumsuzluk, koşul ayıklanıyor (59-60). 3 cümle de birebir. |
| 112 | zil / kapıya vurma | doğru | everyday_actions.py:27-28, 104-123; `exploration._natural_venue_door_action` devri game.py:18473 | |
| 113 | "Eğer kapı açıksa içeri giriyorum" | doğru | everyday_actions.py:34-36, 92-98 | classify'dan önce kontrol ediliyor. |
| 114 | "Kitabı okuyorum" | doğru | everyday_actions.py:29, 124-133; game.py:18484-18486 | |
| 115 | birleşik plan | doğru | interaction_adventure.py:904-949; hint 952-976; game.py:20691 | |
| 116 | plan / devam / hedefim | doğru | interaction_adventure.py:958-960; cümleler 1358, 1365, 1369, 1372; game.py:22713-22808 | |
| 117 | pazarlık, söz, koşullu | doğru | interaction_adventure.py:961, 966-967; cümleler 1246, 1260, 1279, 1280 | Not: `kilicini` kelimesi tek başına "negotiate" tetikler (961). |
| 118 | taraf değiştir / vazgeç / reddet / sonra konuşalım | doğru | interaction_adventure.py:962-968; cümleler 1302, 1305, 1322, 1344 | |
| 119 | iş var mı / fısıldıyorum / sembol | doğru | interaction_adventure.py:969, 974; cümleler 1293-1295, 1383 | "bir iş" ifadesi çok geniş (`\bbir is\b`). |
| 120 | geçersiz öneri, bilinmeyen | doğru | interaction_adventure.py:1221, 1223, 1230; 1033-1035 | |
| 121 | "Zoltan, merhaba" -> "Burada {ad} adıyla tanıdığın biri görünmüyor." | doğru | local_dialogue.py:750-767; game.py:22565-22574 | Başta büyük harfli ilk sözcük + virgül yeterli; yalnız DISCOURSE_ADDRESSES ve bilinen adlar ayıklanıyor. Konuşma kipinde modelsiz. |
| 122 | "Peki oranın adı ne?" | doğru | local_dialogue.py:566-573 (fullmatch); game.py:22610-22632 | |
| 123 | "Adım Kadir" -> havuz | doğru | local_dialogue.py:412-453, 790-806; game.py:22987-23037 | |
| 124 | kişisel sorular | doğru (üst düzey) | local_dialogue.py:480-563, 603-636; game.py:23339-23385 | İç kalıp listesini tek tek denetlemedim. |
| 125 | günün nasıl / yollar / merhaba | doğru | game.py:17254-17370, cümleler 17351, 17361, 17369 | Aynı işlev başka cümleler de üretiyor, Codex'te yok: 17297, 17301, 17305 (han tavsiyesi), `_conversation_opening_line` 17310. |
| 126 | aktif görev var mı | doğru | local_dialogue.py:639 (`quest_availability_question`; Codex kısa adı `quest_availability` yazmış); game.py:23064-23088 | |
| 127 | hedefsiz iş arama | doğru | local_dialogue.py:654-667; game.py:23090-23110, 8994-9013 | |
| 128 | lore_gate (kral, şehir, mil...) | kısmen | game.py:23303-23337; `_ASKS_DISTANCE`; cümleler 12917-12927; `_unverified_lore_response` 12987-13011 | `WORLD_SUBJECT_TERMS` game.py'de değil: gerçeği local_dialogue.py:327-334 (`_WORLD_SUBJECT_TERMS`, `\w*` ekli). `mil\w*` yüzünden "mil" ile başlayan her sözcük (ör. "milis") soru işaretiyle tetikler. Codex'in "game.py:327-335" yazdığı yerde zar türü tablosu var. |
| 129 | `_thread_gate` | doğru | game.py:8905-8946; çağrı 20531-20572 | |
| 130 | kâğıt okuma | doğru | bound_text.py:26, 210-245; game.py:20492-20498 | |
| 131 | ilan tahtası | doğru | town_knowledge.py:177 (Codex 174); game.py:20489-20491 | 3 satırlık kayma. |
| 132 | cebe/çantaya koy | doğru | pocket.py:17-36, 553-562; EMPTY_HANDED 34 | |
| 133 | "Çantamda ne var?" | doğru | equipment_economy.py:987-1002, 1005-1036; game.py:20475-20481, 20503-20506 | `kese` + da/de ("kesede ne var") kişi belirtmeden de tetikliyor (993). |
| 134 | grounded_action fiilleri | doğru (üst düzey) | grounded_action.py:80, 2837, 2854, 3384; game.py:20664, 20754 | 20+ fiil listesini tek tek denetlemedim. |
| 135 | timed_gameplay | doğru | timed_gameplay.py:957-1000; game.py:20832, 21978 | |
| 136 | büyü komutu | doğru (üst düzey) | spell_scope.py:293, 331; game.py:20698 | |
| 137 | bold_acts (hırsızlık) | doğru (üst düzey) | bold_acts.py:1468, 1390; game.py:20431-20441 | |
| 138-140 | UNKNOWN / HEARD / INTRO havuzları | doğru | interaction_adventure.py:979-1005; local_dialogue.py:790-801 | 12 / 8 / 10 cümle, metinler birebir. |
| 141, 145 | bold_acts havuzları | doğru | bold_acts.py:91-132 | 8 / 6 / 6 / 6 / 6 birebir. |
| 142-144 | havuz tam metin satırları | doğru | aynı | |

### 2.1 BM için doğrulanmış yol listesi (modelden önce ya da modelsiz karar verenler)

A. Kesin modelden önce (front okuması bu isteği özellikle dışlıyor):
- "Konuşmayı/sohbeti bitir(iyorum)" (101).
- Slash komutlar: `_owner_module_reply` game.py:20327 ("say/ask_dm" hariç, `/` ile başlıyorsa).
- Saldırı/ağır eylem evet-hayır cevabı: `combat_lifecycle.answered_attack_question` 20316, `_answered_heavy_question` 20317 (cümle yok; önceki sorunun cevabını işler).

B. Konuşma kipinde (say/ask_dm, kişi seçili) model hiç okumaz; regex tek yetkili (19418-19422). `dialogue_runtime.resolve_turn` (20603) `_run_player_turn_internal`'dan önce çalışıyor ve Codex tablosunda YOK (kontrol edilmedi, aşağıda 4). Bu kipte regex ile kesin cevap veren yollar: 108 (dükkân + "?"), 109, 121, 122, 123, 124, 125, 126, 128 (lore_gate), 129 (thread_gate, ask_dm hariç), 133 (ask_dm'de envanter, 20609-20616).

C. Model okuması varsa onun ardından, ama modelin kararını bastıran ya da doğrulayan sert kurallar (serbest "do" metin): 103, 104/105 (strike -> kavga sorusu), 106, 107, 110, 111-114 (everyday, front'tan bağımsız çağrılıyor 20673), 117-120 (interaction_adventure), 130-137 (kâğıt, tahta, cep, çanta, grounded_action, zaman, büyü, bold_acts).

D. Havuzlar (cümleyi Python yazıyor): 138-145.

Notlar: `finish_turn` `is_final=True` ya da `status in {invalid_target, limit_reached, unsupported, explicitly_declined, unverified, clarification, answered_from_*}` ya da `action in {shop_economy, shop_inquiry, character_query, death_save}` ise anlatıcı modeli HİÇ çağrılmaz (game.py:21708-21772). Codex bunu doğru anlatmış.

## 3. Tablo 3 (sabit cümleler): sonuç

134 satırın 133'ü doğru: cümle o satırda, koşul kaynakla uyumlu, "model yerine mi?" sütunu `finish_turn` kurallarıyla uyumlu. Gruplar (Codex'in K1 satır aralıkları):

| K1 satırları | İçerik | Karar | Kanıt |
|---|---|---|---|
| 160-179 | UNKNOWN (12) + HEARD (8) havuzu | doğru | interaction_adventure.py:979-1005, seçim 1016-1030; "bazen" doğru (game.py:22791-22807 kişisel konuşmayı öne alabilir) |
| 180-189 | INTRODUCTION (10) | doğru | local_dialogue.py:790-801; game.py:23009-23037 python_memory_response -> anlatıcı yok |
| 190-221 | bold_acts havuzları (8+6+6+6+6) | doğru | bold_acts.py:91-132; `_fresh` 581; `_nothing` 711, 714, 715; `_reply` 732-746 `model_calls: 0` |
| 222-223 | konuşmayı bitirme | doğru | game.py:20363, 20366 |
| 224 | "ile kavga mı başlatıyorsun?" | kısmen | game.py:19881; işlev adı `_ask_before_the_blow` yanlış (gerçek: `_ask_about_the_blow`) |
| 225-227 | ağır eylem soruları | doğru | game.py:19903, 19905, 19908 |
| 228-230 | bilinmeyen hitap, "kimse yok", "Kiminle?" | doğru | game.py:22572, 22589, 22590 (`is_final=True`) |
| 231-235 | konu adı, ad belleği | doğru | game.py:22617-22618, 22953, 22955, 22958, 22960 |
| 236-240 | dükkân cümleleri | doğru | game.py:22911, 22919, 22922, 22926, 22869 |
| 241-244 | doğrulanmamış lore | doğru | game.py:12918, 12921, 12925, 13003 |
| 245-249 | smalltalk | doğru | game.py:17316, 17324, 17351, 17361, 17369 |
| 250-254 | personal_answer, unaddressed_work | doğru | local_dialogue.py:622, 627, 632, 658, 664 |
| 255 | iş laf dönüyor | doğru | game.py:9013 |
| 256-258 | envanter, pocket | doğru | equipment_economy.py:1031, 1032, 1069; pocket.py:34 |
| 259-261 | hırsızlık/yangın başarı | doğru | bold_acts.py:823, 862, 886-888 |
| 262-264 | "Çevrede şimdilik belirgin bir değişiklik..." | doğru | game.py:10638-10648, seçim 10665-10671 |
| 265-276 | everyday cümleleri | doğru | everyday_actions.py:96, 109, 112, 113, 116, 120, 122, 128, 131, 139, 140, 143 |
| 277-293 | interaction_adventure.resolve cümleleri | doğru | interaction_adventure.py:1221, 1223, 1230, 1246, 1260, 1279, 1280, 1293, 1302, 1305, 1322, 1344, 1358, 1365, 1369, 1372, 1383 |

Tabloda olmayan ama oyuncuya görünen sabit cümleler (Codex "tam envanter değil" diyor; benim bulduklarım):
- game.py:22830 "Yeni bir dükkânla karşılaşmıyorsun; çevrendeki mevcut dükkânlara bakabilirsin."
- game.py:22851 "Dükkânda sana sunulmuş bir ürün ya da fiyat yok; bu yüzden alışveriş yapamıyorsun."
- game.py:19937-19938 "Bu hamlenin oyunda bir karşılığı yok. ... ne yapıyorsun: itip yere mi düşürüyorsun ..."
- game.py:17297, 17301, 17305 (han tavsiyesi), `_conversation_opening_line` (17310, içeriğine bakmadım).
- fallen.py:82-86 `silence`: "{kişi} baygın; sesini duyacak durumda değil." / "{kişi} yerde kıpırtısız yatıyor; sana cevap verecek biri değil artık." (game.py:20408-20415 ile döner, model yok).
- interaction_adventure.py:1023 "{kişi} sabırsızca yineliyor. “{mesaj}”".
- combat_lifecycle `unbound_attack_reply`, `strike_the_fallen` (game.py:20453-20474) çıktıları: metinlerine bakmadım, kontrol edilmedi.

## 4. Neyi KONTROL ETMEDİM (Tablo 2/3 için)

- `dialogue_runtime.resolve_turn` (game.py:20601-20608, say kipinde önce çalışıyor): Codex tablosunda yok; içeriğini okumadım. Konuşma kipindeki satırların (121-128) gerçekte buraya mı düştüğü belli değil.
- `exploration.resolve_command`, `authored_dungeon.resolve_command`, `bounded_encounter.resolve_command`, `monster_combat`, `action_economy.natural_command` (20676-20735): Codex "incelenmedi" diyor; ben de bakmadım.
- 124, 134, 136, 137 satırlarındaki iç kalıp/filtre ayrıntıları.
- Hiçbir yolun canlı davranışı. Statik okuma.

## 5. Tablo 1 (ölü kod)

- "Yüksek güven" işaretli 15 aday: STYLE_SIGNALS, ABILITY_NAMES, EXTRACTION_FILE, `_is_broad_lore_query`, COIN_VALUES, `_looks_like_speech`, URBAN_THEFT, LOST_PROPERTY, DISTURBANCE, ENTITY_PROVENANCE, LEVER, QUEST_STATUSES, PACE_FEET_PER_MINUTE, casterLevelUpSupported, CROSSFADE_MS. `git grep -w` (md ve ai-dnd/docs hariç, py/ts/json/test/betik dahil) hepsi tam 1 eşleşme: yalnız tanımın kendisi. `import *` ile bu modüllere erişim yok (`incidents/categories.py` için `vars/dir/getattr` araması da boş). Hepsi doğru. Not: URBAN_THEFT/LOST_PROPERTY/DISTURBANCE bir sözcük dağarcığının parçası; silinmesi yerine bırakılması tercih edilebilir (karar sizde, bu doğrulama silme önerisi değil).
- Orta/düşük örnekler (8): session_world_metadata, has_sword, roll_dice, spend_slot, is_dialogue_or_emotion, analyze_player_action, `_existing_local_tavern`, public_objectives: hepsi 1 eşleşme. game.py adaylarında `_ENGINE_FUNCTIONS` (game.py:24215) ve `globals()` binding (24231, 24814) dolaylı erişime izin veriyor; Codex bunu zaten "düşük/orta" diye işaretlemiş, doğru temkin.
- UI kümesi (satır 56-89, 34 dosya): ui klasöründe 55 dosya var; src dışındaki ui dosyalarından başlayıp göreli import kapanımını ben hesapladım: ulaşılan 21, ulaşılmayan 34. Liste Codex'inkiyle birebir aynı. Sınır: yalnız `artifacts/ai-dnd-experience/src` içi import grafiği; test ve .mjs betiklerini ayrı taramadım.
- Kontrol edilmedi: öbür orta güvenli ~14 Python adayı (ör. trusted_batch, related_edges, bind_deadline, casting_profile, targets_self, place_kind_in...).
- Eksik: `everyday_actions._PERFORM` ve `perform` dalı (bkz. 1, madde 3).

## 6. Tablo 4 ve Tablo 5 örneklemi

Tablo 4 (9 satır): 47 işlev/sınıf satır numarasının 47'si `git show` ile birebir tuttu. Dış çağıranlar: main.py:1642/1676, 2444, 2466, 2843, 161/290/1907/2878; dialogue_jobs.py:273, 566; play.py:189; grounded_action.py:3711; session_manager.py:115 doğru. Hatalı satır: Savaş (K1 satır 309): "exact dış çağıran saptanmadı" yanlış sonuç verir. `session.resolve_attack` action_economy.py:684, 797; `advance_combat_turn` action_economy.py:981, 990, 1068; `start_combat` bold_acts.py:529, 575 çağırıyor. Codex aramayı dar tuttuğunu yazmış, ama "dış çağıran yok" izlenimi yanlış. Kısmen.

Tablo 5 (örneklem 15 satır, hepsi konum doğru): D1 test_narrative_rebalance.py:267-272 = 455-460 gövdeler birebir aynı (doğru); D2, D3, D5 test adları ve satırları; D8 test_combat_v2_fixed.py içeriği (yalnız uyumluluk sarmalayıcısı, 410 `run_all_tests`); test_runner_inventory.py:495, 608; test_model_chain.py:789; live_npc_p2_sample.py:93-115; live_phase8_missing_person_smoke.py:106; test_persistence_idempotency.py:2610, 2752, 2763; play-screen-ui-regression.test.mjs:178, 770. "Yavaş aday" sırası ve süreleri hiç ölçülmedi (Codex de belirtmiş); ben de doğrulamadım.

## 7. K2 (DENETIM_VE_PLAN): öncelikli bulgular

K2'de P0/P1 etiketi yok; en yüksek sınıf "Orta". Baktığım Orta bulgular:

| ID | Karar | Kanıt (9f3fe9fa) | Not |
|---|---|---|---|
| P01 yerel model kilidi | doğru | api/ollama_adapter.py:88 `_LOCAL_CALL_LOCK`; 591 `with _LOCAL_CALL_LOCK` (timeout'suz acquire); `PROVIDER_TIMEOUT_SECONDS = 90` satır 95, kullanım 395; api/main.py:1322 `with record.turn_lock` | Kilit beklemesi zaman aşımına dahil değil: doğru. Ayrıca 546'da ısınma çağrısı da aynı kilidi alıyor (Codex'te yok). Benchmark yok. |
| P02 kampanya RAM cache | doğru | api/session_manager.py:174-188 yalnız `campaign_id is None` seanslar; `MAX_TRANSIENT_SESSIONS_PER_OWNER = 16` (74); kalıcı kampanyalar için TTL/limit yok | "Hiç temizlenmez" denmemiş; Codex temkinli. |
| P03 cold resume iki okuma | kısmen | session_manager.py:485 ve 532 `store.get_campaign` | İkincisi `turn_lock` içinde ve hemen ardından revision karşılaştırması (534): yarış koruması olabilir. Kaldırmak kayıt riski; Codex "test et" demiş, doğru. |
| P04 tüm geçmiş okuma | doğru | campaign_store.py:1732, 1754, 1807 `fetchall` | Ölçüm yok. |
| P05 kullanım defteri | doğru | usage_ledger.py:163-185 `_read_day` tüm dosyayı satır satır okuyor; 232-236; main.py:771-778 `/api/health` `spend_warning()` çağırıyor | |
| E01 classifier geniş catch | doğru | game.py:10106-10111 | Yalnız IntentInfrastructureError tekrar atılıyor, diğerleri `{"intent":"unknown"}`, log yok. |
| A01 `_run_player_turn_internal` | doğru | game.py:21441 başlangıç, sonraki `def` 24186 (= 2745 satır); dosya 25003 satır | |
| A02 create_app/play_turn | doğru | api/main.py:554 `create_app`, 1260 `play_turn`; dosya 3219 satır | |
| D01 adventure_director importu | doğru | game.py:24 `import adventure.director as adventure_director`; takma ad başka yerde yok; `adventure.director` modülü başka yerlerde canlı (play.py:11, followup.py:5) | Yalnız takma ad ölü, modül ölü değil. |
| A04, A05 | kontrol edilmedi | | satır içeriğine bakmadım |

K2 satır 23: "doğrulanmış kritik bulgu yok" cümlesi sadece güvenlik hariç statik inceleme için geçerli. Güvenlik yapılmadığı için hiçbir şey kanıtlamıyor.

## 8. Önerilen sıra (BM için)

1. Önce konuşma kipi (say/ask_dm) regex yolları: 108 (dükkân + "?" her soruyu yakalar), 128 (lore_gate, `mil\w*` vb.), 121 (büyük harfli sözcük + virgül), 123, 125. Model burada hiç okumuyor, yanlış-pozitif riski en yüksek, hazır cümle ya da anlatıcıyı atlayan sonuç veriyor. Başlamadan `dialogue_runtime.resolve_turn` (20603) okunmalı: bu satırlara gerçekten ulaşıp ulaşmadığını belirler.
2. Sonra "do" kipinde model okumasının ardından bastıran sert yollar: bold_acts (137), pocket (132), grounded_action (134), everyday (111-114; classify model okumasından bağımsız çağrılıyor, 20673).
3. interaction_adventure.hint kalıpları (115-120): `kilicini`, `bir is`, `onlara katil` gibi tek kelime tetikleyiciler.
4. Havuz cümleleri (138-145, Tablo 3): son iş; hepsi aynı kalıpta, risksiz taşınır.
5. Para/kayıt/Geri Al'a dokunanlar (satır 106 ağır eylem onayı, 129 `_thread_gate`, 110 shop_creation) için bağımsız inceleme gerekir (CLAUDE.md "dokunulmaz").
6. `front_proposal.enabled()` kapalıyken yolların tamamı modelsiz; BM testlerinde hem açık hem kapalı denenmeli.

## 9. Kısa sınırlar

- Hiçbir test, sunucu, model çalıştırılmadı.
- Raporu yazdığım sırada çalışma klasörü başka sürümdeydi; yalnız 9f3fe9fa nesneleri okundu. İşlem sırasında kaynağın kopyalarını oturum geçici klasöründe tuttum (repoda değil).
- Güvenlik taraması yapılmadı (bkz. 0).
