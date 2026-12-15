# Dilim 3b — Varış anlatımı: model yazar, Python doğrular (TASARIM, 2026-11-10)

Durum: taslak, sahibin (Kadir) onayını bekliyor. Kod yok. Plan (writing-plans) bu belge onaylandıktan sonra yazılır.
Dayanak: `.superpowers/sdd/DILIM3_PLAN_20261109/arrival-narration-findings.md` (bugünkü durum, eb936c6d). Not: dilim3 worktree'nin HEAD'i bu taslak yazılırken `c65ddb37`'ydi; varış kodu (`local_places.arrival_text`, `game._local_place_turn`, `grounded_action._enter/_finish/_bookkeeping`) bulgulardaki gibi.

## 1. Amaç ve başarı ölçütleri

Sahibin isteği: oyuncu **herhangi bir yere** (akşam mezarlık, han, demirhane, liman, pazar...) vardığında ya da döndüğünde, "{ad} karşına çıkıyor." / "Yeniden buradasın: {ad}." gibi sabit motor cümlesi yerine **model sinematik bir varış anlatımı yazsın**. İlke: model önerir, Python doğrular ve kaydeder. Ayrıca açık hava yerlerine dönüşte çıkan "içeri süzülüyor / içerisi loş" hatası (yedek metinde de) düzeltilir.

Başarı ölçütleri (hepsi testle ya da ölçümle gösterilir):
1. Açık hava (liman, pazar, mezarlık) dönüş yedek metninde saatli dünyada "içeri/içerisi" geçmez (kırmızı test önce).
2. İlk varışta ve ≥30 dk sonra dönüşte, bütçe izin veriyorsa model 1 çağrıyla 2-4 cümlelik Türkçe varış anlatımı yazar; anlatım verilen saati, yeri ve oradakileri kullanır.
3. Model anlatımı yeni kişi, eşya, para, çıkış, görev, saat iddiası taşıyamaz; mevcut doğrulayıcılar cümleyi atar ya da Python yedeğine düşer. Dünya durumu model çağrısından **hiç** değişmez.
4. Model hatası, zaman aşımı ya da bütçe yokluğu turu bozmaz: oyuncu düzeltilmiş Python metnini görür, tur reddedilmez.
5. Tur başına model çağrısı ≤2 kalır; konuşma isteği olan satırda konuşma önceliklidir.
6. Aynı action id ile tekrar istekte model yeniden çağrılmaz; Geri Al ve yeniden yükleme sonrası aynı metin ve aynı durum.
7. Gerçek zincir ölçümünde (bölüm 9) örnek varışların ≥%90'ı yedeğe düşmeden kabul edilir ve sahibin okumasında "makine cümlesi" izlenimi vermez.

## 2. Oyuncu ne görür — önce / sonra

**UYARI: Aşağıdakiler yalnız örnektir (illüstrasyon). Oyun içeriği değildir; kopyalanmaz, istemde örnek olarak verilmez, testlerde beklenen metin olarak kullanılmaz.** Yer adları uydurmadır.

Örnek A — ilk ziyaret, akşam, mezarlık (bir NPC var):
- Bugün: "Söğütlü Mezarlık karşına çıkıyor. Eğri taşların ve yabani otların arasında sessiz bir mezarlık. Yazısı yarı silinmiş, bir yana yatmış eski bir mezar taşı. Mezarcı burada. ..."
- Sonra (model): "Söğütlü Mezarlık'a vardığında güneş damların ardına çoktan inmiş; son kızıllık eğri taşların üstünde sönüyor. Yabani otlar rüzgârda hışırdıyor. Yazısı yarı silinmiş eski bir mezar taşı bir yana yatmış, gölgesi çimenin üstünde uzuyor. Mezarcı, küreğine yaslanmış, toprağı düzlüyor."
  Ardından Python'un olgu satırları (iş haberi, yerel sorun, iç kapı, yanık izi vb.) olduğu gibi gelir.

Örnek B — ertesi sabah limana dönüş:
- Bugün (hatalı): "Yeniden buradasın: Tuzlu İskele. Şafağın soluk ışığı içeri süzülüyor."
- Yedek (düzeltilmiş): "Yeniden buradasın: Tuzlu İskele. Şafağın soluk ışığı çevreye yayılıyor."
- Model: "Tuzlu İskele'ye döndüğünde sabah sisi henüz sudan kalkmamış; martılar halatların üstünde bağrışıyor. Islak halat yığını yerli yerinde, şimdi çiyle parlıyor."

## 3. Modele verilen olgular (salt okunur, kısa JSON)

Yalnız Python'un zaten bildiği, oyuncunun görebileceği şeyler:
- **yer:** tür (Türkçe etiket), ad, kayıtlı tarif (`record["description"]`, model yeniden söyleyebilir), kalıcı özellik tarifi (`feature`), konum biçimi: `open_air` / `outdoors` / kapalı mekân; yanıyor/yanmış mı (bold_acts).
- **zaman:** gün sırası ve vakit (`campaign_time.public_time`: şafak/gündüz/akşam/gece). Saat yoksa alan hiç verilmez.
- **ziyaret:** `ilk` ya da `dönüş` + yokluk süresi kaba sözle ("birkaç saat", "ertesi gün"). Sayı verilmez.
- **oradakiler:** yerdeki canlı NPC'lerin herkese açık adı (`living_world.public_npc_name`, adı bilinmiyorsa rolü) ve Python'un seçtiği etkinlik satırı. Kimse yoksa "kimse yok" yazılmaz, alan boş kalır.
- **son anlatım:** önceki assistant satırı (tekrar etmesin diye, en çok ~400 karakter).
- **Verilmeyenler:** çıkışlar (model sıralamaya ve yeni yol uydurmaya meyleder; çıkışları arayüz gösteriyor), hava (sahne üst verisinde `weather` var ama simüle edilmiyor, varsayılan "clear"; verilirse yalan olur), kese/envanter, görevler, iş haberi, sırlar, truth_card'ın para satırları.

İstem: `NARRATOR_VOICE` + kısa varış kuralları (yalnız bu yer; 2-4 cümle; verilen vakit dışında vakit söyleme; yeni kişi/eşya/çıkış/ücret/görev yok; tırnaklı konuşma yok; oyuncu adına karar/duygu yok; soru ya da seçenek yok; model/veri/Python sözü yok). Şema: mevcut `narration_only` şeması (`world_updates`, `lore_claims` boş olmalı). Emsal: `ask_dungeon_master` içindeki `interaction` kısa istemi (aynı kalıp: kısa sistem + JSON olgular). Büyük `system_prompt` gönderilmez.

## 4. Doğrulama ve yedek

Yeni kelime listesi yok. Mevcut makine yeniden kullanılır:
1. Paket kontrolü (interaction emsali): `world_updates` ya da `lore_claims` doluysa ret → yedek (`MODEL_WORLD_PROPOSAL_REJECTED`).
2. `finalize_narration(..., action_result=<varış sonucu>, resolved_fallback_response=<Python yedeği>)`: `clean_dm_response`, `_repair_internal_marks` (meta/iç işaret), `town_knowledge.without_unbacked_money` (desteksiz para), `_drop_repeated_sentences`, `_unseen_speaker_repaired`, `_narration_safety_decision` (kayıtsız kişi adı `_has_unregistered_person_name`, desteksiz lore, kapı, NPC geçmiş iddiası, oyuncu adına söz). Güvensiz cümle önce **atılır** (onarım, sahibin "reddetme değil onar" çizgisi); onarılamazsa Python yedeği.
3. Yapısal sınırlar (kelime değil biçim): tırnak içindeki konuşma cümlesi atılır; 4 cümleyi aşan kısım kesilir; boş kalırsa yedek.
4. Varlık onarımı: oradaki NPC'nin herkese açık adı model metninde yoksa Python'un "X burada. {etkinlik}" satırı eklenir; varsa eklenmez (oyuncu kimin orada olduğunu her durumda öğrenir).
5. Python'un **olgu satırları model metnine dokunulmadan** arkasına eklenir: `_with_job_news` (iş haberi), `bold_acts.place_marks`, ilk ziyarette iç kapı satırı ve `local_issue`, `fallen.scene_line`. Bunlar mekanik/kayıtlı gerçek; model yeniden yazmaz.
6. Plan görevinde implementer, `_narration_safety_decision`'ın varış sahne türünde (`_narration_scene_type`) hangi kontrolleri koştuğunu doğrular; eksik kalan bir kontrol varsa yeni liste yazılmaz, ledger'a Ruling düşülür.

Bilinen boşluk: modelin yanlış vakit söylemesini (gece varışta "öğle güneşi") yakalayan liste eklenmeyecek. Vakit istemde açıkça verilir; gerçek zincir ölçümünde sayılır (bölüm 9). Sık görülürse sahibe ayrı soru olarak gelir.

**Yedek (Python) metin — kesin kural:** bugünkü `arrival_text` çıktısı, tek düzeltmeyle: dönüşte saat satırı `open_air` türleri için ayrı bir 4 satırlık sözlükten gelir: şafak "Şafağın soluk ışığı çevreye yayılıyor.", gündüz "Gün ışığı her yeri aydınlatıyor.", akşam "Akşamın loşluğu çökmeye başlamış." (bugünkü), gece "Gece olmuş; çevre karanlık ve sessiz." (Sahip metni değiştirebilir; kural: "içeri/içerisi" ve türe özgü nesne yok, çünkü sözlük tür başına değil.) Kapalı mekân satırları aynı kalır. `outdoors` (waystation/grove) dönüşleri bugünkü gibi saat satırı almaz. İlk ziyarete saat satırı eklenip eklenmeyeceği Soru 2.

## 5. Ne zaman model çağrılır (ilk / dönüş / kısa yokluk)

| Durum | Model | Metin |
|---|---|---|
| İlk ziyaret | evet (bütçe varsa) | model + Python olgu satırları |
| Dönüş, yokluk ≥30 dk ya da iz (`marks`) var | evet (bütçe varsa) | model + olgu satırları |
| Dönüş, yokluk <30 dk, iz yok | **hayır** | Python kısa satırı ("Her şey bıraktığın gibi.") — Soru 1 |
| Yer yanıyor/yanmış | evet; "yanıyor" olgusu verilir | model + olgu satırları |
| Bütçe 0, model hatası, ret | — | Python yedeği (düzeltilmiş) |

Kapsam: `local_places.PLACE_KINDS` türleri (açık hava, kapalı, `outdoors`) ve `grounded_action._enter` içindeki yetkili mekânlar (han/taverna: "Kapıdan içeri giriyorsun. {ad} içindesin...") — genel kural, yalnız açık hava değil. Her iki yol (`game._local_place_turn` ve `grounded_action._enter`) **aynı tek işlevi** çağırır; ikinci yol unutulmaz (kontrol listesi a).

## 6. Model çağrı bütçesi, gecikme, Gemma

- Bugün varış: 0 çağrı (`_local_place_turn`), grounded yolda 0-1 (ön okuma ya da `model_ground`). Yeni: +1 varış anlatımı.
- Sınır `ollama_adapter.MAX_MODEL_CALLS_PER_TURN = 2`; aşım adapterda `RuntimeError`, API'de tur reddi. Bu yüzden çağrıdan **önce** `ollama_adapter.model_calls_left()` okunur; 0 ise çağrı yapılmaz, yedek kullanılır (hata kaydı oluşmaz).
- Konuşma isteği (`grounded_action.spoken_request`, `_spoken_rest_of_turn`): "limana gidip balıkçıya selam veriyorum" gibi satırda ön okuma 1 + konuşma 1 = 2. Kural: **konuşma önceliklidir**; satırda konuşma isteği varsa ve kalan çağrı ≤1 ise varış anlatımı model çağırmaz, Python yedeği kullanılır (Soru 3).
- Hata sınıfı: çağrı `api.model_phase.resolved_narration_scope(True)` içinde yapılır; böylece `only_resolved_narration_failures` hatayı "yedek korundu" sayar, turu geri almaz. (Kapsam dışında yapılırsa model hatası bütün turu `ollama_unavailable` ile reddeder — en kritik bağlantı noktası.)
- Token tahmini (Türkçe ~3 karakter/token, adapterdaki kaba ölçü): sistem (NARRATOR_VOICE + kurallar) ~450, olgular ~300-400, son anlatım ~130 → **istem ~900-1000 token**; yanıt `num_predict` ~250 tavan, tipik 80-150. 16K pencerenin %7'si; taşma riski yok.
- Yerel Gemma (`gemma4-fast`, README ölçümü: istem ~1200 tok/s, üretim ~56 tok/s): istem ~0,8 sn + yanıt ~1,5-2,7 sn ≈ **3-4 sn**, en kötü ~5,5 sn. `keep_alive=30m` adapter varsayılanı; oturum açıkken soğuk yükleme beklenmez. Tek istek kilidi (`_LOCAL_CALL_LOCK`) yüzünden ön okumadan sonra sıralı çalışır: grounded varış turu yerelde ~+3-5 sn uzar. Bulut zincirinde (Gemini → Haiku → Gemma) tipik +1-3 sn.
- Zaman aşımı: adapterin 90 sn sınırı; varış için ayrıca kısa sınır eklenmez (yeni yapılandırma yok). Ölçümde p95 > 10 sn çıkarsa sahibe soru.

## 7. Durum, kayıt, Geri Al, yeniden yükleme

- Model çağrısı yalnız metin üretir. Dünya değişiklikleri (konum, `visited`, `seen_at`, yer/NPC/özellik yaratımı, saat ilerlemesi, `turn_index`) bugünkü sırayla **çağrıdan önce** Python'da biter; Python yedeği de çağrıdan önce hazırlanır. Ret/hata sadece metni seçer, durumu değiştirmez.
- Kabul edilen metin bugünkü yerlere yazılır: `direct_response`, `session.messages` assistant satırı (`_local_place_turn` / `grounded_action._bookkeeping`), yanıt makbuzu. Yeni kalıcı alan yok. Teşhis için `action_result["arrival_narration"] = {"source": "model"|"python", "reason_code": ...}` (makbuzda kalır, kayıt şemasına girmez).
- Aynı action id ile tekrar: API makbuzu (`replay_action_response`) saklı yanıtı döndürür, motor koşmaz → model çağrılmaz. Test ile sabitlenir.
- Geri Al: tur anlık görüntüsüyle geri döner; anlatım `messages` içinden de gider. Geri Al sonrası aynı yere tekrar gitmek **yeni** bir turdur, yeni anlatım üretir (beklenen; aynı metin garanti edilmez).
- Yeniden yükleme: saklı `messages` okunur, anlatım yeniden üretilmez. Eski kayıtlar (alan yok) etkilenmez.

## 8. Yaklaşımlar

**A — Python vakit tablosu (bulgulardaki öneri):** `content/world/arrival_moods.json`, tür × vakit × 2-3 satır, tohumla seçim. 0 çağrı, belirlenimci, ucuz. Ama sahibin açıkça istemediği şeyin ta kendisi: daha çok sabit cümle; 13 tür × 4 vakit içerik yükü; tekrar kaçınılmaz.

**B — Model atmosferi yazar, Python olguları ekler (ÖNERİLEN):** model yalnız sahne/atmosfer + oradakileri yazar; iş haberi, iz, iç kapı, yerel sorun gibi kayıtlı olgular Python satırı olarak değişmeden eklenir. Doğrulama mevcut `finalize_narration` hattı; yedek = düzeltilmiş `arrival_text`. +1 çağrı, ~3-4 sn yerel. Olgular kaybolamaz, doğrulama yüzeyi küçük.

**C — Model bütün Python metnini yeniden yazar:** en akıcı sonuç, ama iş haberi/yerel sorun/iz gibi olguların düşmediğini ya da değişmediğini doğrulamak için olgu-başına karşılaştırma gerekir (yeni, kırılgan bir doğrulayıcı; pratikte kelime eşleme). Kalite/güvenlik riski en yüksek.

Öneri: **B**. Sahibin "model yazsın" isteğini karşılar, "model önerir Python doğrular" ilkesine birebir uyar, yeni kelime listesi gerektirmez. A'nın tek faydalı parçası (açık hava saat satırları) yedek düzeltmesi olarak B'ye girer.

## 9. Testler

Sabit kasaba: kampanya başlatan her yeni test `api/tests/town_seed.py` → `fixed_town` (yolculukta `campaign_seed`) kullanır. Hızlı sette her görevde komşu set: `api.tests.test_journey_runner`, `test_journey_report`, `test_journey_schema`, `test_journeys`.

Kırmızı (önce):
- `test_narration_form`: saatli dünyada liman/pazar/mezarlık, 06:00 / 12:00 / 22:00, 30 dk yokluk → dönüş metninde "içeri" geçmez (bugün kırmızı). Mevcut `OpenAirArrival` saatsiz testi aynen kalır.

Sahte model (birim/API):
- Kabul: model metni gelir, olgu satırları arkada, `source=model`, `model_calls` +1.
- Ret yolları: `world_updates` dolu; kayıtlı olmayan kişi adı; desteksiz para; tırnaklı konuşma; boş metin; 4+ cümle (kesilir) → beklenen onarım ya da yedek; her durumda dünya durumu çağrısız koşuyla bayt-bayt aynı (derin kopya karşılaştırması).
- Model istisnası → tur reddedilmez, yedek, `only_resolved_narration_failures` yolu.
- Bütçe: ön okuma + konuşma isteği olan satırda varış çağrısı yapılmaz; toplam ≤2. `model_calls_left()==0` iken çağrı yok.
- Yokluk <30 dk → çağrı yok.
- NPC adı metinde yok → "X burada." satırı eklenir; var → eklenmez.
- Aynı action id tekrar → çağrı sayısı değişmez, yanıt aynı. Geri Al → durum ve `messages` öncesiyle aynı. Kaydet/yükle → aynı metin.
- İkinci yol: aynı davranış hem `_local_place_turn` hem `grounded_action._enter` (yetkili han dahil) üzerinden.

Yolculuklar:
- `runner.py`: varış çağrısı ayrı bir çağrı türü olarak tanınır (`call_kind`; şemada ayırt edici alan). Senaryo yazmadıysa sahte model bu türde **başarısız** döner → Python yedeği; böylece mevcut senaryolar ("karşına çıkıyor" bekleyen `35_narration_form` dahil) değişmez. Aksi hâlde `_DEFAULT_NARRATION` her varışı ezer ve onlarca senaryo kırılır — bu planın ilk doğrulanacak riskidir.
- Yeni `38_varis_anlatimi.json`: akşam mezarlık ilk ziyaret (yazılı varış metni kabul), liman 30 dk içi dönüş (çağrı yok), ertesi sabah dönüş (yedek yolunda "içeri" yok), konuşma istekli varış (≤2 çağrı), Geri Al. Rapor tablosuna türü eklenir.
- Gerçek zincir adımı (`REAL_CHAIN_ONLY`) olarak aynı senaryonun gerçek sürümü.

Gerçek zincir ölçümü (önce tahmin, sonra koşu): senaryo başına ~5 varış + ~5 ön okuma ≈ 10 çağrı; 3 koşu + sahibin okuması için 20 örnek varış ≈ **50-60 çağrı**, maliyet tahmini < 0,5 USD. Gün sınırı ≤100 çağrı / <3 USD; tahmin ledger'a koşudan önce yazılır, sınıra yaklaşılırsa durulur. Ölçülenler: kabul oranı, ret nedenleri, yanlış vakit sayısı (elle okuma), yerel p50/p95 süre, istem token sayısı (adapter kullanım kaydı).

## 10. Riskler

- **Mevcut testlerin sahte modeli**: varış çağrısı yeni bir çağrı; `game.ollama.chat`'i yamalayan birim testleri farklı yanıt verebilir ya da "beklenmeyen çağrı" diyebilir. İlk görevde envanter çıkarılır; eski davranışı sabitleyen testler eşit sıkılıkla yeniden yazılır ve onay listesine girer.
- Yanlış vakit/hava iddiası (listesiz yakalanamaz) — ölçülür.
- Tekrar: aynı yere sık dönüşte benzer açılışlar; `_drop_repeated_sentences` + son anlatım girdisi. Kalırsa sonraki dilim.
- Gecikme: yerel varış turu +3-5 sn.
- Model çıkış/oda uydurması: istem + `_narration_safety_decision` kapı kontrolü; ölçümde izlenir.
- Pazar tarifi gece "kalabalık" çelişkisi yedekte sürer (tarif tablosu bu işin dışında; park).

## 11. Kapsam dışı

Yer tarif tablolarını (`PLACE_KINDS` descriptions) değiştirmek; hava simülasyonu; şehirler arası yolculuk/açılış anlatısı; savaş içi hareket; çıkış listesinin anlatıya girmesi; modelin kalıcı özellik/NPC önermesi (varışta `allow_new_*` kapalı); varış metnini önbelleğe alıp yeniden kullanmak; yeni yapılandırma bayrağı.

## 12. Sahibe sorular (öneriyle)

1. **30 dk içinde dönüşte model çağrılmasın, kısa Python satırı kalsın mı?** Öneri: evet — hiçbir şey değişmedi, çağrı ve bekleme boşa gider.
2. **Yedek metne ilk ziyarette de vakit satırı eklensin mi?** (Bugün ilk ziyaret saati hiç söylemiyor.) Öneri: evet, aynı düzeltilmiş satırlarla; model yolu çalışmadığında da akşam akşam olur.
3. **Aynı satırda konuşma isteği varsa konuşma öncelikli, varış Python yedeği mi?** Öneri: evet — konuşmanın yedeği yok, varışınki var.
4. **Han/taverna gibi yetkili mekânlar da bu dilimde mi?** Öneri: evet, aynı işlevle; ayrı bırakmak ikinci yol hatası doğurur.
5. **Uzunluk 2-4 cümle uygun mu?** Öneri: evet; ilk ziyarette 4'e kadar, dönüşte 2-3.

## 13. Görev sırası (kodsuz)

1. Açık hava saat satırı hatası: kırmızı test → ayrı açık hava sözlüğü → yeşil (+ Soru 2 kararıyla ilk ziyaret satırı). Küçük; ucuz yeniden inceleme.
2. Sahte model test envanteri ve yolculuk koşucusunda varış çağrı türü (yazılmamışsa başarısız → yedek); mevcut senaryolar değişmeden yeşil.
3. Varış anlatım işlevi: olgu paketi + kısa istem + doğrulama/onarım + olgu satırlarının eklenmesi; saf birim testleri (bağlantısız).
4. Bağlama: `_local_place_turn` ve `grounded_action._enter` (yetkili mekân dahil), bütçe kuralı, `resolved_narration_scope`, teşhis alanı; tekrar/Geri Al/yükleme testleri. Kayıt ve Geri Al'a dokunduğu için bağımsız inceleme, en güçlü model.
5. Yolculuk 38 + rapor tablosu; komşu set.
6. Gerçek zincir ölçümü (önce tahmin ledger'a), sahibe 10 örnek varış okutma; dilim sonu tam paket.
