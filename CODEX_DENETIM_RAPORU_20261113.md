# Bağımsız denetim hükmü

1. **En tehlikeli risk — kayıt kaybı.** Bir ortam olayı SQLite’a yazıldıktan sonra Geri Al kaydı hazırlanırken hata çıkarsa, sonraki kayıt kabul edilmiş olayı dünyanın üzerinden silebilir.
2. **İkinci risk — aynı oyuncu hamlesinin iki kez işlenmesi.** Model kesintisinden sonra arayüz eski işlem kimliğini kapatırken sunucu o kimliği yeniden kabul ediyor. Depodaki bir test, aynı metnin iki ayrı işlem olarak başarıyla yürütülmesini açıkça bekliyor.
3. **Üçüncü risk — modelin kalıcı oyun kararları vermesi.** Yanlış bir sınıflandırma oyuncunun eşyasını tüketebiliyor, iş kabul ettirebiliyor veya NPC ilişkisini düşürebiliyor. Ayrı bir diyalog yolunda aktarılacak paranın tutarını da model belirleyebiliyor.
4. **Çok oyunculu kullanım.** İncelenen 52 oyun API işlemi içinde başka oyuncunun kampanyasını okuyabilen, değiştirebilen veya silebilen bir yol bulmadım. Oyuncu başına kalıcı harcama tavanı ise yok. Bugünkü üretim girişinde ücretli zincir yalnız yerel oyunda açılıyor.
5. **Kanıt düzeyi.** İki geçişli statik inceleme yaptım. Test, sunucu, model, kurulum veya ağ çağrısı çalıştırmadım. Bulgular kaynak kodunun davranışına dayanıyor. Öncelikli üç alanın tamamını satır satır bitiremediğim yerleri sonda belirttim.

## Depo haritası

| Alan | Giriş ve veri akışı |
|---|---|
| Oyuncu arayüzü | `artifacts/ai-dnd-experience/src/main.tsx` Clerk girişini, `local-play-main.tsx` yerel girişi açıyor. Oyun ekranı `pages/game-browser.tsx`. |
| HTTP | `ai-dnd/api/main.py:create_app` içinde 29 farklı işlem, uyumluluk yollarıyla 52 yöntem/yol birleşimi var. Bunlar 45 farklı URL kalıbı kullanıyor. Tam liste aşağıda. |
| Kimlik | HTTP ara katmanı → Clerk, OIDC veya yerel doğrulayıcı → istek bağlamındaki `Principal(issuer, subject)` → `SessionManager` ve SQLite sahiplik filtresi. |
| Oyun | `SessionManager` → `GameSession` → `game.py` içindeki tur dağıtımı → ekonomi, dünya, savaş, sınıf ve XP modülleri. Kökteki `main.py` ayrı terminal girişi. |
| Model | Ön okuma/sınıflandırma ve anlatım → `ollama_adapter.py` → yerel oyunda `model_chain.py` → yapılandırılmış bulut sağlayıcıları → yerel model. Karakter notlarının ayrı iş kuyruğu var. |
| Kayıt | `campaigns` satırı motor kaydını, RNG’yi, günlüğü, anlatı belleğini ve dünya bilgisini taşıyor. Hikâye, savaş geçmişi, makbuzlar, makbuz arşivi, retler, açık işlemler ve olay denemeleri yan tablolarda. |
| Sürümler | SQLite şeması 6. Yeni motor kaydının varsayılan sürümü 4. Yükleyici motor sürümleri 1–6’yı tanıyor. Geri Al’ın son hamle kopyası süreç belleğinde. |
| Sözleşme ve CI | `lib/api-spec/openapi.yaml` → React istemcisi ve Zod şemaları. GitHub iş akışı sabit bir Python seçkisi ve beş ön yüz komutu çalıştırıyor. |

## Kritik bulgular

### [KRİT-01] Kaydedilmiş ortam olayının üzerine eski dünya yazılabiliyor

**Güven** — koddan okunarak doğrulandı. Hata penceresi koşulludur. Gerçek bir kaydın kaybolduğunu gözlemlemedim.  
**Yer** — `ai-dnd/api/main.py:2696-2737`, `resolve_ambient_event_action`; `ai-dnd/api/persistence/campaign_store.py:867-873`; `ai-dnd/game.py:23818-23851`; `ai-dnd/api/session_manager.py:580-594`.  
**Kusur** — İşlev önce olayı, geçmişi ve makbuzu kaydediyor. Ardından aynı `try` içinde Geri Al için parmak izi hesaplıyor. Bu ikinci iş hata verirse işlev, kayıt başarısızmış gibi eski dünyayı belleğe yüklüyor.  
**Nasıl olur** — Ortam olayına katılım kaydedilir ve bellekteki revizyon güncellenir. Parmak izi için dünyanın yeniden kopyalanması veya JSON’a çevrilmesi hata verir. Eski dünyanın belleğe geri yüklenmesi başarılı olur. Oyuncu ardından kaydeder. Yalnız HTTP yanıtının ağda kaybolması bu sıra için yeterli değildir.  
**Sonuç** — Son kayıt, olayı dünyadan ve kampanya günlüğünden kaldırabilir. Olayın uygulandığını söyleyen makbuz ve hikâye satırı SQLite’ta kalır.  
**Çürütme denemesi** — `save_campaign_locked → save_campaign → _state_fingerprint → _rollback_session`. Revizyon kontrolü var. Ancak geri yüklenen kopya `_campaign_persistence_version` içermiyor. Böylece eski dünya güncel revizyonla yazılabiliyor. Mevcut olay testi kayıt yöntemini yazmadan önce düşürüyor. [Olay testi](C:/Users/Kadir/Desktop/AI-DND-denetim/ai-dnd/api/tests/test_campaign_api.py:9608)  
**Kanıt** — Kaynak sırası `manager.save_campaign_locked(...)` → `"post_turn_fingerprint": _state_fingerprint(session)` → `except Exception` → `_rollback_session(record, session, snapshot)`.  
**Düzeltme yönü** — Hata verebilen Geri Al verisini commit öncesinde hazırla. Commit sonucunun belirsiz olduğu dalda makbuz ve revizyonu uzlaştır.

### [KRİT-02] Modelin seçtiği tutar NPC’nin cüzdanından oyuncuya geçebiliyor

**Güven** — koddan okunarak doğrulandı.  
**Yer** — `ai-dnd/game.py:8840-8855,23131-23135`, `_settle_spoken_commitment`; `ai-dnd/town_knowledge.py:609-651`, `settle_reply`; `ai-dnd/world_threads.py:1054-1059`; `ai-dnd/economic_actions.py:1866-1903`, `npc_gift`.  
**Kusur** — Motor NPC’nin orada olduğunu ve parayı karşılayabildiğini doğruluyor. Hediye tutarını modelin `commitment.amount_cp` alanından alıyor. Konuşmanın parayla ilgili olması, diğer koşullar da sağlanıyorsa, ödemeye geçmeye yetiyor.  
**Nasıl olur** — Oyuncu ödeme istemeden paradan söz eder. Satış veya o turda yapılmış başka bir ödeme yoktur. Yakındaki, yeterli bakiyesi olan NPC için model bir parasal hediye önerir.  
**Sonuç** — NPC oyun parasını kaybeder, oyuncunun kesesi aynı tutarda artar. Burada para aktarımı gerçek bir oyun kaydıdır. Ücretli model faturasından ayrı bir etkidir.  
**Çürütme denemesi** — `settle_reply → speaks_of_pay → npc_gift → apply_resolution`. Tutar, bakiye, konum ve satış korumaları var. Bağımsız bir borç, önceden kaydedilmiş hediye kararı veya motorun seçtiği bir tutar aranmıyor. Mevcut test, açıkça para isteyen oyuncuya modelden gelen 5 bakırın gerçekten aktarıldığını bekliyor. [Para yazıcıları testi](C:/Users/Kadir/Desktop/AI-DND-denetim/ai-dnd/api/tests/test_coin_writers.py:217)  
**Kanıt** — `return asks_for_pay(text) or any(word.startswith(money) for word in words)` ve `npc_gift(..., amount_cp=proposal["amount_cp"])`.  
**Düzeltme yönü** — NPC’nin hediye verebilme sebebini ve aktarılabilir tutarı motor belirlesin. Model bu kararı dile getirsin.

## Yüksek bulgular

### [YÜK-01] Model kesintisinden sonra aynı niyet iki ayrı hamle olabiliyor

**Güven** — koddan okunarak doğrulandı.  
**Yer** — `ai-dnd/api/main.py:1314-1326`, `refuse_model_failure`; `ai-dnd/api/persistence/campaign_store.py:1237-1267`, `release_action_intent`; `artifacts/ai-dnd-experience/src/pages/game-browser.tsx:887-910,1036-1049`.  
**Kusur** — Model hatasında sunucu açık işlem kaydını silip `not_applied: true` döndürüyor. Arayüz bunu kalıcı ret olarak yorumluyor ve oyuncu yeniden gönderince yeni UUID üretiyor.  
**Nasıl olur** — İlk hamle model hatası alır. Oyuncu aynı taslağı yeniden gönderir ve başarılı olur. İlk isteğin gecikmiş kopyası daha sonra ulaşır.  
**Sonuç** — İki farklı UUID altında aynı metin iki tur işlenebilir. Tekrar edilebilir hamleler zamanı veya kaynakları iki kez etkileyebilir. Tüketilmiş ekonomik kartın ayrıca koruması var.  
**Çürütme denemesi** — Normal makbuz tekrarı ve tur kilidi aynı UUID’nin ikinci commit’ini önlüyor. Burada iki UUID oluşuyor. `test_roadmap_r02_backend.py:153-154,334-347` aynı metni üretip yeni ve eski kimlik için peş peşe iki `200` bekliyor. [Testteki olay sırası](C:/Users/Kadir/Desktop/AI-DND-denetim/ai-dnd/api/tests/test_roadmap_r02_backend.py:334)  
**Kanıt** — `between = await self.turn(self.fresh_body())` → `self.assertEqual(between.status_code, 200, ...)` → `late = await self.turn(old)` → `self.assertEqual(late.status_code, 200, ...)`.  
**Düzeltme yönü** — Yeniden denenebilir hata ile kalıcı reddi ayrı yanıtlar yap. Yeniden denenebilir hamle aynı kimlikle devam etsin. Arayüz eski kimliği kapatıyorsa sunucu da kalıcı olarak kapatsın.

### [YÜK-02] Bekleyen hamlenin önüne beş başka işlem ailesi geçebiliyor

**Güven** — koddan okunarak doğrulandı.  
**Yer** — `ai-dnd/api/main.py:1230-1257,2017-2049,2130-2145,2251-2288,2390-2423,2546-2589,2878-2891`; `ai-dnd/api/persistence/campaign_store.py:691-716,797-806`; `artifacts/ai-dnd-experience/src/pages/game-browser.tsx:345-379`.  
**Kusur** — Tur ve seviye yükseltme, kampanyanın başka açık işlemi olup olmadığını denetliyor. Geri Al, görev kabul/iptali, tür yeteneği, büyü hazırlama ve ortam olayı aynı denetimi yapmıyor. İkinci sekme için arayüzde de alan adı uyuşmazlığı var.  
**Nasıl olur** — İlk işlemin niyeti kaydedildikten sonra süreç kapanır. Oyuncu kampanyayı yeniden açar. Önceki hamle açıkken uygun bir büyü hazırlığını kaydeder. Sonra ilk hamle yeniden işlenir.  
**Sonuç** — Eski hamle, kabul edildiği andan farklı bir dünyada yürüyebilir. İki işlem de başarılı kaydedilebilir.  
**Çürütme denemesi** — Açık niyet tek başına dünya revizyonunu artırmıyor. İkinci yazı güncel revizyonla gelir. Arayüzün düğme engeli `notice.recovery` okuyor, sunucuda açık işlem bulunduğunda oluşturulan bildirim yalnız `recover` taşıyor. Yeniden başlatma testi araya giren işlemi yalnız başka bir *tur* olarak deniyor. [Yeniden başlatma testi](C:/Users/Kadir/Desktop/AI-DND-denetim/ai-dnd/api/tests/test_roadmap_r02_intents.py:168)  
**Kanıt** — `if (notice?.recovery && !notice.recovery.mutationAllowed ...)` ve aynı dosyada `recover: recoveryHandlers(open.actionId)`.  
**Düzeltme yönü** — Farklı açık işlem kontrolünü bütün oyun yazılarının ortak kayıt sınırına koy. İstemci, sunucudan okunan açık işlem için düğmeleri de aynı durumdan yönetsin.

### [YÜK-03] Hırsızlık, kaynakta bulunmayan para ve eşya üretiyor

**Güven** — koddan okunarak doğrulandı.  
**Yer** — `ai-dnd/bold_acts.py:33-36,478-479,528-575`, `_coin_to_take`, `_steal`; `ai-dnd/game.py:19978-19983`; `ai-dnd/api/main.py:1883-1895`.  
**Kusur** — Başarılı para hırsızlığında motor oyuncuya 5–40 bakır ekliyor. NPC’nin bakiyesini okumuyor veya azaltmıyor. İsimli eşya dalında metinde tanınan 13 addan biri geçerse eşyanın kaynakta bulunmasını dahi aramıyor.  
**Nasıl olur** — Cüzdanı boş bir NPC’nin yanında başarılı bir oyun içi hırsızlık zarı atılır. Eşya yolunda, sahnede kaydı olmayan ama sözlükte adı bulunan bir nesne için başarılı zar yeterlidir.  
**Sonuç** — Para toplamı artabilir. Oyuncunun çantasına hiçbir dünya nesnesinden aktarılmamış eşya girebilir. Olağan kampanya kaydı bu durumu saklar.  
**Çürütme denemesi** — `bold_acts.resolve → _steal → _reply → autosave_turn`. Boş sokak ve günlük kasa kontrolleri para dalının belirli durumlarını koruyor. NPC bulunduğunda para denetimi doğrudan geçiyor. İsimli eşya dalı bu denetime girmiyor. Test, oyuncuya yazan işlevi ve başarıyı kontrol ediyor. Karşı bakiyeyi kontrol etmiyor. [Hırsızlık testi](C:/Users/Kadir/Desktop/AI-DND-denetim/ai-dnd/api/tests/test_coin_writers.py:209)  
**Kanıt** — `if person is not None: return True` · `wallets["player"] = wallets.get("player", 0) + coins` · `world.setdefault("inventory", []).append(thing)`.  
**Düzeltme yönü** — Kazancı kayıtlı NPC, kasa veya sahne envanterinden tek işlemle aktar. Üretilen ganimet tasarımın parçasıysa kaynağı ve tüketildiği anı kaydet.

### [YÜK-04] Modelin niyet etiketi beş farklı oyun sonucunu başlatabiliyor

**Güven** — koddan okunarak doğrulandı.  
**Yer** — `ai-dnd/front_proposal.py:245-256,452-480`; `ai-dnd/game.py:19137-19173,19584-19604,19625-19646,19978-19983,20070-20081`; `ai-dnd/item_use.py:31-43`; `ai-dnd/world_happenings.py:187-193`; `ai-dnd/bold_acts.py:1071-1097`.  
**Kusur** — Tüketim, iş teklifine cevap, tehdit, yangın ve hırsızlık yollarında geçerli model etiketi veya listede var olan bir hedef, oyuncunun ilgili eylemi gerçekten seçtiğine yeterli kanıt sayılabiliyor.  
**Nasıl olur** — Örneğin oyuncu çevreyi dinlediğini yazar. Ön sınıflandırıcı çantadaki geçerli bir içeceği tüketim hedefi seçerse, `item_use.consume` eşyayı çantadan çıkarır. Benzer biçimde bir NPC tehdit hedefi gösterilirse ilişki kaydı ana rota doğrulanmadan önce yazılabilir.  
**Sonuç** — Oyuncu seçmediği bir eşyayı kaybedebilir, iş kabul etmiş veya reddetmiş sayılabilir, ilişki puanı düşebilir ya da suçla ilgili bir zar ve kalıcı dünya olayı başlayabilir.  
**Çürütme denemesi** — Tüketim, eşyanın çantada ve tüketilebilir olmasını denetliyor. İş yolunda açık teklif, soru ve ters yanıt kontrolleri var. Yangın ve hırsızlıkta zar var. Bunlar yanlış sınıflandırılmış nötr bir cümlede oyuncunun niyetini doğrulamıyor. Açık hedefli konuşma için ayrı koruma bulunduğundan sonuç serbest tur yoluyla sınırlı.  
**Kanıt** — `_front_consume` içinde `result = item_use.consume(session.world_state, route["item"])`. `player_input` ancak sonrasında konuşma geçmişine yazılıyor. Tehdit yolunda `world_happenings.threatened(...)` çağrısı `front_proposal.validate(...)` çağrısından önce.  
**Düzeltme yönü** — Envanter, iş, ilişki veya suç kaydı değişecekse oyuncunun sözündeki eylemi ve hedefi birlikte doğrula. Belirsiz okumada değişikliği uygulamadan oyuncuya sor.

### [YÜK-05] Ödeme kaydedilmişken Geri Al hakkı kaybolabiliyor

**Güven** — koddan okunarak doğrulandı.  
**Yer** — `ai-dnd/api/main.py:190-217,1156-1184,1263-1277,1883-1900,1993-2006,2041-2049`; `ai-dnd/api/session_manager.py:711-724`, `adopt_committed_turn`.  
**Kusur** — Kayıt yöntemi commit’ten sonra hata bildirirse sunucu makbuzu bulup ödemeyi koruyor. Bu dalda son hamlenin Geri Al kopyası kurulmadan çıkılıyor.  
**Nasıl olur** — Kart ödemesi kaydedilir. Kayıt katmanı başarıyı üst katmana iletemez. Aynı kimlikle tekrar makbuzdan başarı döner. Oyuncu bu ödemeyi hemen geri almak ister.  
**Sonuç** — Ödeme bir kez alınmıştır. Aynı çalışan oturum, son ödeme için `undo_unavailable` döndürebilir.  
**Çürütme denemesi** — `autosave_turn → _raise_if_commit_unconfirmed → adopt_committed_turn`. Son işlev anlatı belleği ve savaş geçmişini güncelliyor. Makbuz tekrar yolu doğrudan cevap dönüyor. Mevcut test aynı olay dizisinde kesenin 100’den 96’ya düşmesini ve ikinci tahsilat olmamasını doğruluyor, ardından Geri Al istemiyor. [Ekonomik makbuz testi](C:/Users/Kadir/Desktop/AI-DND-denetim/ai-dnd/api/tests/test_economic_receipt.py:158)  
**Kanıt** — `adopt=lambda: manager.adopt_committed_turn(record, None, None)` hata dalında, `record.undo_checkpoint = {...}` ise bu daldan sonraki başarı yolunda.  
**Düzeltme yönü** — Commit’i doğrulanan hamleye ait Geri Al kopyasını da canlı oturuma benimset.

### [YÜK-06] İşlem kimliği verilmeden yapılan üç yazı güvenle yeniden denenemiyor

**Güven** — koddan okunarak doğrulandı.  
**Yer** — `ai-dnd/api/schemas.py:280-286,728-753,792-800`; `ai-dnd/api/main.py:1195-1205,2247-2256,2387-2395`; `ai-dnd/paladin_features.py:234-248`.  
**Kusur** — Tur, tür yeteneği ve büyü hazırlama isteklerinde `action_id` isteğe bağlı. Alan yoksa sunucu her teslimatta yeni kimlik üretiyor.  
**Nasıl olur** — Uyumlu bir istemci, yaralı Paladin için savaş dışında bir iyileştirme ister. Başarı yanıtını alamayıp aynı gövdeyi tekrar gönderir. Yara ve havuzda yeterli puan kalmışsa ikinci ödeme de yapılır.  
**Sonuç** — Bir oyuncu niyeti iki tur veya iki kaynak harcaması olarak kayda geçebilir. Büyü hazırlamada aynı liste her zaman ikinci mekanik etkiyi doğurmaz, ancak işlem kimliği yine değişir.  
**Çürütme denemesi** — Birinci taraf tur ekranı ve tür düğmeleri kararlı kimlik gönderiyor. API sözleşmesi kimliksiz isteği ayrıca kabul ediyor. Sunucunun makbuz tekilliği, kendisinin ürettiği iki ayrı UUID’yi birleştirmiyor.  
**Kanıt** — Üç işleyicide `action_id = str(request.action_id or uuid4())`. İyileştirmede `uses["lay_on_hands_spent"] += spent`.  
**Düzeltme yönü** — Etki doğuran ve yeniden denenebilen yazılarda ilk teslimattan önce kararlı bir işlem kimliği oluşturulmasını sözleşmeye bağla. Eski istemcinin kimliksiz isteğini güvenli tekrar olarak sunma.

### [YÜK-07] Yanlışlıkla yapıştırılan yerel model belirteci bulut istemine gidebiliyor

**Güven** — koddan okunarak doğrulandı. Gerçek bir belirteç veya gerçekleşmiş aktarım görülmedi.  
**Yer** — `ai-dnd/api/main.py:1452-1454,1583-1587`; `ai-dnd/game.py:7978-7984,14206-14217,20540-20555`; `ai-dnd/api/ollama_adapter.py:572-582`; `ai-dnd/api/model_chain.py:85-94,154-174`.  
**Kusur** — API, yapılandırılmış hassas değerleri ön okuma için maskeliyor. Ana oyun motoruna özgün mesajı veriyor. Anlatıcı bu metni sağlayıcı isteğine aynen ekleyebiliyor.  
**Nasıl olur** — Yerel bulut zinciri açıkken oyuncu, geçerli yerel Ollama belirtecini yanlışlıkla anlatım gerektiren bir mesaja yapıştırır.  
**Sonuç** — Yerel servise ait bilgi dış model sağlayıcısına gönderilebilir. Anahtar dosyasının kendiliğinden okunduğunu veya sağlayıcıda saklandığını gösteren bir bulgu yok.  
**Çürütme denemesi** — `redact_sensitive_values → front_read_ahead` yolu maskeli. `run_turn → ask_dungeon_master → _untrusted_player_block → chain.chat` yolu özgün metni kullanıyor. Girdiyi “güvenilmez” etiketiyle çevrelemek içeriğini gizlemiyor. SQLite geçmiş kontrolü dış çağrıdan sonra geliyor.  
**Kanıt** — `narrative_player_message = redact_sensitive_values(request.message)` ve daha sonra `result = run_turn(request.message, **run_kwargs)`.  
**Düzeltme yönü** — Bilinen hassas değerleri sağlayıcıya giden son mesajlar üzerinde maskele. Aynı sınırı karakter notu ve anlatım çağrılarına uygula.

### [YÜK-08] Başarılı her kampanya turunda bütün geçmiş ve canlı makbuzlar yeniden okunuyor

**Güven** — koddan okunarak doğrulandı. Gecikme ve bellek miktarı ölçülmedi.  
**Yer** — `artifacts/ai-dnd-experience/src/pages/game-browser.tsx:915-925`; `ai-dnd/api/session_manager.py:419-432,454-457,499-503`; `ai-dnd/api/persistence/campaign_store.py:1629-1686,1705-1739`; `ai-dnd/api/history_view.py:59-99`.  
**Kusur** — Arayüz her başarılı turdan sonra kampanya ayrıntısının tamamını istiyor. Sunucu tüm hikâyeyi ve tam durum taşıyan canlı makbuzları okuyup JSON olarak açıyor. Her Geri Al için yeniden satır ve makbuz arıyor.  
**Nasıl olur** — Aynı kampanyada oyun uzar. Her yeni hamlenin ardından daha önceki bütün hamleler yeniden işlenir ve hikâye tekrar istemciye gönderilir.  
**Sonuç** — Sabit büyüklükte satırlar varsayılsa bile oturum boyunca biriken iş en az kareseldir. Geri Al sayısı arttıkça tek bir ayrıntı okuması da pahalılaşır. Soğuk `resume` yolunda kayıt iki kez okunuyor.  
**Çürütme denemesi** — Savaş geçmişinin ayrı sınırı var. Hikâyede ve bu sorgunun canlı makbuzlarında aynı sınır yok. Makbuz sıkıştırma yardımcı yöntemi normal turda çağrılmıyor. Durum mutabakatı gerekli, ancak her eski tam yanıtı tekrar açmak bunun önkoşulu değil.  
**Kanıt** — `campaignId ? getCampaign(campaignId, { signal })` → hikâye için `fetchall()` → `SELECT ... response_json ... FROM campaign_turn_actions` → her canlı satırda `json.loads(...)`.  
**Düzeltme yönü** — Turdan sonra güncel revizyonu ve yeni geçmiş satırlarını getir. Zar ve Geri Al bağlantılarını kayıtta kalıcı satır kimliklerine bağla. Eski geçmişi sayfala.

## Orta bulgular

### [ORTA-01] Kart hazırlama veya Geri Al sonrasındaki zar kartı geçmişten düşebiliyor

**Güven** — koddan okunarak doğrulandı.  
**Yer** — `ai-dnd/api/main.py:1054-1061,1124-1128,1156-1161,2067-2101`; `ai-dnd/api/persistence/campaign_store.py:738-761,1661-1698,1705-1728`.  
**Kusur** — Kayıt, her hikâye satırına yeni `sequence` veriyor. Zar kartını yüklerken motorun `turn_index` değerini aynı sıra numarası kabul ediyor.  
**Nasıl olur** — Oyuncu kart hazırlar veya iptal eder, sonra beceri zarı gerektiren bir hamle yapar. Kart adımı hikâyeye satır eklemiştir ama motorun tur sayacını artırmamıştır. Geri Al da iki sayacı birbirinden ayırır.  
**Sonuç** — Zar atılmış ve makbuzu saklanmış olmasına rağmen kampanya geçmişinde zar kartı kaybolabilir. Arayüz başarılı turda hemen geçmişi yeniden okuduğu için etkisi aynı ekranda görülebilir.  
**Çürütme denemesi** — Anlatım eşitliği yanlış satıra bağlanmayı önlüyor. Doğru satırı aramıyor. Arşiv yolu da aynı sayı varsayımını kullanıyor.  
**Kanıt** — Yazarken `SELECT COALESCE(MAX(sequence), 0) + 1`. Okurken `matched_history_row = existing.get(turn_number)`.  
**Düzeltme yönü** — Makbuzla birlikte gerçek geçmiş satırının kimliğini yaz ve canlı/arşiv gösterimlerinde onu kullan.

### [ORTA-02] Geri alınmış saldırı savaş günlüğünde geçerli saldırı gibi kalıyor

**Güven** — koddan okunarak doğrulandı.  
**Yer** — `ai-dnd/api/main.py:2067-2101`; `ai-dnd/api/persistence/campaign_store.py:1729-1766`; `ai-dnd/api/schemas.py:485-492`; `artifacts/ai-dnd-experience/src/lib/combat-history.ts:46-59`.  
**Kusur** — Hikâye satırına Geri Al işareti ekleniyor. Savaş günlüğünün ayrı satırında aynı olayı geçersiz olarak gösterecek alan yok.  
**Nasıl olur** — Oyuncu saldırır, saldırıyı geri alır, ardından başka bir hamle yapıp savaş sekmesini açar.  
**Sonuç** — Karakterin gerçek canı geri dönmüşken iptal edilen hasar savaş günlüğünde uygulanmış bir vuruştan ayırt edilemez.  
**Çürütme denemesi** — Eski hikâyenin delil olarak saklanması bilinçli. `mark_undone` yalnız hikâyeye uygulanıyor. İstemci savaş satırlarını `event_id` ile birleştiriyor, Geri Al ile eşlemiyor.  
**Kanıt** — `history = mark_undone(history, undo_links(history, receipts))` satırından sonra bağımsız `SELECT ... FROM campaign_combat_history` yapılıyor.  
**Düzeltme yönü** — Savaş satırını kaynak hamle kimliğine bağla ve geri alınmış sonucu savaş sekmesinde işaretle.

### [ORTA-03] Normal makbuz tekrarı kayıtlı bütünlük özetini doğrulamıyor

**Güven** — koddan okunarak doğrulandı.  
**Yer** — `ai-dnd/api/main.py:703-720,1263-1277`; `ai-dnd/api/session_manager.py:726-743`; `ai-dnd/api/persistence/campaign_store.py:1351-1395,1494-1519`.  
**Kusur** — Normal tekrar yolunda `result_digest` seçilmiyor. Aynı işlem kimliğini taşıyan ve şemaya uyan, ama içeriği değişmiş canlı makbuz kabul edilebiliyor.  
**Nasıl olur** — Depolanan yanıtın anlatımı veya geçerli türde bir durum alanı bozulur. İstemci o işlemin sonucunu tekrar ister.  
**Sonuç** — İstemciye yanlış eski sonuç dönebilir. Bu yol tek başına mevcut dünyayı yeniden yazmaz.  
**Çürütme denemesi** — `replay_action_response` şemayı denetliyor. Ayrı `get_turn_action_receipt` yöntemi özeti yeniden hesaplıyor. Olağan tekrar zinciri onu çağırmıyor.  
**Kanıt** — Tekrar sorgusu `SELECT actions.request_hash, actions.response_json`. Diğer yöntemde `row["result_digest"] != digest` durumunda hata yükseltiliyor.  
**Düzeltme yönü** — Canlı makbuz okumasını ortak bütünlük denetiminden geçir. Özet alanı bulunmayan eski kayıtların davranışını açık tut.

### [ORTA-04] Şema göçü kapalıyken mevcut sürüm 6 veritabanı değiştirilebiliyor

**Güven** — koddan okunarak doğrulandı.  
**Yer** — `ai-dnd/api/persistence/campaign_store.py:180-202,335-351,1788-1814`, `_initialize`, `StartupCampaignStore._open`.  
**Kusur** — Onay denetimi yalnız `user_version < 6` için çalışıyor. Daha eski düzenli bir sürüm 6 dosyası açılırsa eksik tablolar ve üç makbuz sütunu aynı sürüm numarası altında ekleniyor.  
**Nasıl olur** — İlgili makbuz sütunlarından önce üretilmiş sürüm 6 dosyası, şema göçü etkinleştirilmeden yeni sunucuda açılır.  
**Sonuç** — Operatör göç izni vermediği halde diskteki şema değişir. İlk açılış artık salt okunur bir uyumluluk denetimi değildir.  
**Çürütme denemesi** — `IF NOT EXISTS` ve sütun adı kontrolü tekrar çalıştırmayı güvenli kılıyor. Bunlar izin koşulunu uygulamıyor.  
**Kanıt** — `if existing < _DATABASE_SCHEMA_VERSION and not self._allow_schema_migration` denetiminden sonra ayrı blokta `ALTER TABLE campaign_turn_actions ADD COLUMN ...`.  
**Düzeltme yönü** — Bu şema değişikliğine ayrı sürüm ver ve mevcut dosyalarda aynı göç iznini kullan.

### [ORTA-05] Eski alış ve satış komutları doğrulanmış kart kuralını kullanmıyor

**Güven** — koddan okunarak doğrulandı.  
**Yer** — `docs/agents/implementer-preamble.md:15-17`; `ai-dnd/game.py:20220-20228`; `ai-dnd/equipment_economy.py:818-866,919-959`, `_apply`, `execute`.  
**Kusur** — Depo kuralı para ve envanterin doğrulanmış kartla değişmesini istiyor. Eski tezgâhın iki komutu, alış ve satış, stok ve fiyatı doğrulayıp doğrudan ödeme ve eşya aktarımı yapıyor.  
**Nasıl olur** — Oyuncu uygun tezgâhta eski metinsel alım veya satım yolunu kullanır. Ayrı bir teklif onayı açılmadan işlem gerçekleşir.  
**Sonuç** — İki erişilebilir ticaret yolu farklı onay davranışına sahip. İncelenen eski yol fiyatı, parayı veya stok sahipliğini serbest bırakmıyor.  
**Çürütme denemesi** — Aynı işlevde değerli hediye için `ItemCardRequest` var. Alış/satış dalı bu nesneyi üretmiyor. Test, iki komutun da anında bakiye değiştirmesini bekliyor. [Alış/satış testi](C:/Users/Kadir/Desktop/AI-DND-denetim/ai-dnd/api/tests/test_equipment_economy.py:164)  
**Kanıt** — Alışta `pay(world, "player", npc["id"], cost)`, satışta `pay(world, npc["id"], "player", cost // 2)`, ardından `move(...)`.  
**Düzeltme yönü** — Eski tezgâhı ortak teklif/onay işlemine bağla veya açık komutun hangi koşullarda onay sayıldığını sahip kuralında tanımla.

### [ORTA-06] Oyuncu bazında kalıcı harcama veya çağrı kotası yok

**Güven** — koddan okunarak doğrulandı. Bu, planlanan paylaşım için eksik bir özelliktir. Yerel Haiku tavanının kaldırılması kasıtlıdır.  
**Yer** — `ai-dnd/api/model_chain.py:38-46,239-257,544-580`; `ai-dnd/api/usage_ledger.py:31-38,64-75,126-138,185-203`; `ai-dnd/api/identity_suggestion.py:56-60,273-276,349-357`; `ai-dnd/api/local_play.py:209-229`.  
**Kusur** — Haiku sayacı ayın token toplamını saklıyor ama tutara bakarak çağrıyı reddetmiyor. Günlük 3 USD uyarısı harcamayı durdurmuyor. Kullanım satırlarında oyuncu yok. Gemini’nin yerel parasal fiyatı sıfır kabul ediliyor.  
**Nasıl olur** — Yerel oyunda uyarı tutarı aşılır. Okunabilir bir Haiku sayacıyla sonraki çağrı hâlâ yapılabilir. Karakter notlarının kişi başına dört işlik ayrı sınırı, uygulama süreci yeniden başlatılınca sıfırlanır.  
**Sonuç** — Bugünkü defterden gelecekteki iki oyuncunun maliyetini ayırmak veya birini kendi bütçesinde durdurmak mümkün değil. Paylaşımlı Clerk girişinin bugün bulutu açtığına dair kanıt yok.  
**Çürütme denemesi** — `allows_a_call` bozuk aylık sayaçta Haiku’yu kapatıyor. Sağlayıcı `429` verirse bekleme de var. Bunlar oyuncu bütçesi değil. Test eski 4 USD sınırı aşıldığında Haiku’nun cevap vermesini özellikle bekliyor. [Tavan davranışı testi](C:/Users/Kadir/Desktop/AI-DND-denetim/ai-dnd/api/tests/test_model_chain.py:677)  
**Kanıt** — `if tokens is None or self._save_failed: return False` sonrasında koşulsuz `return True`. Kullanım satırının alanları `day, provider, input, output, thought, seconds, outcome`.  
**Düzeltme yönü** — Paylaşımlı ücretli kullanım açılacaksa bütçeyi doğrulanmış oyuncuya bağla, çağrıdan önce ayır ve sonuç gelince kalıcı olarak uzlaştır.

### [ORTA-07] Kullanımın bilinmediği durum sıfır harcama gibi görünebiliyor

**Güven** — koddan okunarak doğrulandı. Gerçek sağlayıcı faturası incelenmedi.  
**Yer** — `ai-dnd/api/model_chain.py:215-224,476-489,503-517`; `ai-dnd/api/usage_ledger.py:137-169,185-203`.  
**Kusur** — Kullanımı eksik Haiku cevabı sıfır token’a çevriliyor. Zaman aşımı veya okunamayan sağlayıcı zarfı için de bilinen kullanım yoksa deftere üç sıfır yazılıyor. Günlük defter okunamazsa toplam boş dönüyor.  
**Nasıl olur** — Sağlayıcıya istek ulaşır ama kullanım bilgisi uygulamaya ulaşmaz. Ayrı olarak günlük JSONL dosyası bozulur veya okunamaz.  
**Sonuç** — Uyarı eşiği geçilmiş olsa bile uygulama bunu gösteremeyebilir. Böyle bir isteğin gerçekte ücretlendirilip ücretlendirilmediği yerel kayıttan çıkarılamaz.  
**Çürütme denemesi** — Kullanım bilgisi taşıyan fakat oyun için kullanılamayan cevaplar ücret hesabına alınıyor. Eksik bilgi dalında `unknown` durumu bulunmuyor. Aylık Haiku dosyasının hatada kapanması, ayrı günlük JSONL’nin yanlış düşük görünmesini düzeltmiyor.  
**Kanıt** — `usage.get("input_tokens", 0)` · `if billed else (0, 0, 0)` · günlük okuma hatasında `return {}`.  
**Düzeltme yönü** — Eksik veya doğrulanamayan kullanım için ayrı durum sakla. Günlük toplam eksikse uyarı hesabında bunu görünür kıl.

### [ORTA-08] İki süreç Haiku aylık sayacında birbirinin artışını kaybedebiliyor

**Güven** — koddan okunarak doğrulandı.  
**Yer** — `ai-dnd/api/model_chain.py:230-273,544-550`, `HaikuSpend`; `ai-dnd/api/usage_ledger.py:78-104,132-138`.  
**Kusur** — Bütün süreçler aynı aylık dosyayı ve aynı `.tmp` adını kullanıyor. Eski toplamı okuma ve yeni toplamı yazma yalnız nesnenin kendi `threading.Lock` kilidi içinde.  
**Nasıl olur** — Aynı işletim sistemi kullanıcısının iki yerel oyun süreci birbirine yakın zamanda Haiku cevabı alır. İkisi de aynı eski toplamı okur.  
**Sonuç** — Bir artış kaybolabilir. Geçici dosyanın yer değiştirmesi çakışırsa süreçlerden biri Haiku’yu o çalıştırma boyunca kapatabilir.  
**Çürütme denemesi** — `os.replace` tek dosyanın değiştirilmesini atomik yapıyor. Okuma–toplama–yazma dizisini süreçler arasında kilitlemiyor. JSONL yazıcısındaki ayrı kilit aylık dosyayı kapsamıyor.  
**Kanıt** — `tokens = self._load()` → `temporary = self._path.with_suffix(".tmp")` → `os.replace(temporary, self._path)`.  
**Düzeltme yönü** — Aylık artışı süreçler arası tek işlemde yap veya toplamı kaybolmayan ayrı çağrı kayıtlarından çıkar.

### [ORTA-09] Geçerli JSON üretip token sınırında duran sağlayıcı, yedeğe geçişi engelleyebiliyor

**Güven** — koddan okunarak doğrulandı.  
**Yer** — `ai-dnd/api/model_chain.py:201-224,372-389,518-531`, `_for_the_game`, `chat`; `ai-dnd/game.py:9792-9823`, `parse_player_intent`.  
**Kusur** — Zincir, şemalı ve okunabilen JSON’u `done_reason="length"` olsa da kabul ediyor. Normal niyet ayrıştırıcısı ise aynı kesilme işareti nedeniyle cevabı atıyor.  
**Nasıl olur** — İlk bulut sağlayıcısı tam bir JSON nesnesi döndürür ve token sınırına ulaşıldığını bildirir. Yanıt zincirden başarıyla çıkar, tüketicide `unknown` veya katı kipte hata olur.  
**Sonuç** — Sağlıklı ikinci sağlayıcı mevcutken ilk cevabın kullanılamaması yüzünden oyuncunun niyeti çözülemeyebilir.  
**Çürütme denemesi** — Boş cevap ve bozuk JSON gerçekten sonraki sağlayıcıya geçiyor. Sorun, iki katmanın farklı kabul ettiği bu özel yanıtta.  
**Kanıt** — Zincirde uzunluk reddi `if not call.get("format")` dalında. Tüketicide `if isinstance(data, dict) and not ollama_reply_was_cut(response): return data`.  
**Düzeltme yönü** — Yanıtın kullanılabilirliğini son tüketicinin kabul koşullarıyla, sağlayıcı zincirinden çıkmadan değerlendir.

### [ORTA-10] Anlatıcı yanlış bakır bakiyesini geçmişe yazdırabiliyor

**Güven** — koddan okunarak doğrulandı. Örnek anlatım canlı modelde denenmedi.  
**Yer** — `ai-dnd/game.py:11344-11356,11872-11885,20540-20555,20751-20795`; `ai-dnd/narration_claims.py:226-229,618-646`; `ai-dnd/town_knowledge.py:532-541`.  
**Kusur** — Sayısal iddia denetimi `altın/gp` tanıyor. Güncel cüzdanın bakır toplamını “kesende 90 bakır var” gibi bir durum cümlesiyle karşılaştırmıyor.  
**Nasıl olur** — Gerçek bakiye 7 bakırdır. Oyuncu “Çevremi gözlemliyorum” der. Anlatıcı geçerli bir yanıtta “Sokak sessiz, kesende 90 bakır var” yazar.  
**Sonuç** — Gerçek kese 7 kalırken oyuncunun okuduğu ve hikâyede saklanan metin 90 diyebilir.  
**Çürütme denemesi** — Sahneye bakış olağan anlatıcı yolunu kullanıyor. Ödül ve devir kalıpları incelendi. Bu cümlede devir fiili yok. Sayısal birim listesinde bakır da yok. [Bakış yolunun testi](C:/Users/Kadir/Desktop/AI-DND-denetim/ai-dnd/api/tests/test_look_narration.py:38)  
**Kanıt** — Sayısal denetimdeki birim kümesi `hasar|can|hp|dc|zar|altin|gp`. Kabul edilen metin `final_dict["narration"] = finalized_narration` ile dönüyor.  
**Düzeltme yönü** — Açık bakiye iddiasını `wallet.total_cp` ile aynı birime çevirip doğrula veya böyle bir cümleyi doğrudan motorun kese görünümünden üret.

### [ORTA-11] Geçici oturumlar ve başarılı yanıtları süreç belleğinde sınırsız tutuluyor

**Güven** — koddan okunarak doğrulandı.  
**Yer** — `ai-dnd/api/main.py:741-754,824-836`; `ai-dnd/api/session_manager.py:110-112,148-160,374-413,671-678,802-812`.  
**Kusur** — Geçici `/sessions` oturumunun kapatma veya süre aşımı yolu yok. Her başarılı işlemde tam yanıt derin kopyayla aynı oturumun sözlüğüne ekleniyor.  
**Nasıl olur** — Bir istemci geçici oturumları kullanıp bırakır veya bir geçici oturumda uzun süre oynar.  
**Sonuç** — Süreç yeniden başlayana kadar terk edilmiş dünyalar ve eski tam yanıtlar bellekte kalır. Ana kampanya ekranının her sayfa yenilemesinde geçici oturum açtığına dair kanıt yok.  
**Çürütme denemesi** — 256 sınırı yalnız reddedilen işlemlere uygulanıyor. Kampanya silme kodu kalıcı kampanya kayıtlarını kaldırıyor. Çıkış işlemi yalnız çerezi temizliyor.  
**Kanıt** — `self._sessions[session_id] = record` ve `record.turn_action_receipts[turn_action_receipt["action_id"]] = copy.deepcopy(turn_action_receipt)`.  
**Düzeltme yönü** — Geçici oturum için kapatma veya kullanılmama süresi tanımla. Eski yanıtı küçültürken aynı işlemin tekrar uygulanmasını önleyen kimliği koru.

### [ORTA-12] Yükleme yazısı yarıda kalırsa geçici kampanya dosyası temizlenmiyor

**Güven** — koddan okunarak doğrulandı.  
**Yer** — `ai-dnd/api/persistence/campaign_validation.py:350-388`, `restore_campaign_session`; `ai-dnd/api/session_manager.py:419-432`.  
**Kusur** — Geçici dosya `delete=False` ile açılıyor. Temizlik için gereken yol ancak `json.dump` bittikten sonra değişkene yazılıyor.  
**Nasıl olur** — Kampanya ayrıntısı okunurken geçici dizinde alan biter ve motor kaydının yazımı dosya açıldıktan sonra kesilir.  
**Sonuç** — Kısmi kampanya dosyası geçici dizinde kalabilir. Ayrıca kullanıcı, sağlam bir SQLite kaydı için bozuk kampanya hatası alabilir.  
**Çürütme denemesi** — `finally` var, ancak bu hata sırasında `temporary_path` hâlâ `None`. Aynı deponun terminal kayıt yöntemi dosya yolunu yazımdan *önce* alıyor. [Terminaldeki karşılığı](C:/Users/Kadir/Desktop/AI-DND-denetim/ai-dnd/game.py:2770)  
**Kanıt** — `json.dump(...)` → `temporary_path = Path(handle.name)` → `finally: if temporary_path is not None: temporary_path.unlink(...)`.  
**Düzeltme yönü** — Yol bilgisini dosya açılır açılmaz al. Geçici ortamın yazma hatasını kayıt içeriğinin bozulmasından ayır.

### [ORTA-13] Resmî Zod şeması sunucunun ürettiği bir NPC’yi reddediyor

**Güven** — koddan okunarak doğrulandı.  
**Yer** — `ai-dnd/monster_sense.py:140-193`, `_begin`; `ai-dnd/living_world.py:376-385`; `ai-dnd/api/serializers.py:200-207,643-647,826`; `lib/api-spec/openapi.yaml:6351-6361`; `lib/api-zod/src/generated/api.ts:2861-2873`.  
**Kusur** — Avlu karşılaşmasının yolcusunda `appearance` ve `relationship` bulunmuyor. Serileştirici eksik anahtarları atlıyor. Sözleşme iki anahtarı da zorunlu tutuyor, yalnız değerlerinin `null` olmasına izin veriyor.  
**Nasıl olur** — Desteklenen avlu karşılaşması başlatılır ve görünür yolcuyu içeren oturum durumu okunur.  
**Sonuç** — Sunucunun döndürdüğü normal durum resmî Zod doğrulayıcısından geçmez. Mevcut ekranın bu nedenle çöktüğü gösterilmedi.  
**Çürütme denemesi** — `monster_sense._begin → public_npc_projection → _project_fields`. Ara katman ad, rol ve bilinirlik ekliyor. İki eksik anahtarı tamamlamıyor.  
**Kanıt** — Sunucuda `if field in value`. Zod’da `"appearance": zod.string().nullable()` ve `"relationship": zod.string().nullable()`.  
**Düzeltme yönü** — Her görünür NPC için iki alanı `null` ile tamamla veya alanların gerçekten isteğe bağlı olduğunu sözleşmede tanımla.

### [ORTA-14] Başlangıç zırh sınıfı, seçilmiş seviye artışından önceki değeri gösterebiliyor

**Güven** — koddan okunarak doğrulandı.  
**Yer** — `artifacts/ai-dnd-experience/src/components/character-creation-screen.tsx:487-493,508-525,2243-2253,2437-2439`; `artifacts/ai-dnd-experience/src/lib/character-preview-stats.ts:110-141`; `ai-dnd/character_progression.py:519-535,569-581`.  
**Kusur** — Karakter ekranı Zırh Sınıfını temel puan ve geçmiş bonusuyla hesaplıyor. Dördüncü seviye Çeviklik artışını sonuç değerine katmıyor.  
**Nasıl olur** — Çevikliğin Zırh Sınıfına tam yansıdığı donanımla, değiştiriciyi artıran bir dördüncü seviye başlangıç seçimi yapılır. Oyuncu son onay özetine bakar.  
**Sonuç** — Özetin sayısal Zırh Sınıfı ile kaydedilen karakterin Zırh Sınıfı farklı olabilir.  
**Çürütme denemesi** — Ekran yüksek seviyede can ve bazı nitelik değerlerini açıkça erteliyor. Zırh Sınıfını iki yerde koşulsuz gösteriyor. Motor, karakteri yaratırken seviye adımlarını gerçekten uyguluyor.  
**Kanıt** — `result[key] = (baseScores[key] ?? 10) + (calculatedBackgroundBonuses[key] ?? 0)` ve son özette `{derivedStats.ac}`.  
**Düzeltme yönü** — Başlangıç seçimleri uygulanmış motor önizlemesini göster veya kesinleşmeyen Zırh Sınıfını da diğer türetilmiş değerler gibi ertele.

### [ORTA-15] Sabit kasaba kuralı en az 64 test modülünde ve 64 yolculukta uygulanmıyor

**Güven** — koddan okunarak doğrulandı.  
**Yer** — `CLAUDE.md:44-45`; `ai-dnd/api/session_manager.py:218-226`; `ai-dnd/api/tests/town_seed.py:11-19`; `ai-dnd/api/tests/journeys/runner.py:1183-1193`; `ai-dnd/api/tests/test_journeys.py:35-40`.  
**Kusur** — 511 Python test modülünün doğrudan kampanya açanları incelendi. **En az 64 ayrı modülde** gerçekten oluşturulan kampanyanın tohumu sabit değil. Ayrı bir sayımda **89 yolculuk JSON’unun 64’ünde** `campaign_seed` yok, 25’inde var. İki 64 birbirine eklenmemeli.  
**Nasıl olur** — Aynı test yeniden açılış yapar. `SessionManager` yeni UUID üretir. Kasaba, zaman veya açılış içeriği bu farklı kimlikten türetilir.  
**Sonuç** — Aynı kaynak ve aynı test başka bir başlangıç dünyasını sınayabilir. Bu sayıların tamamının kırılgan test olduğu iddiası yok.  
**Çürütme denemesi** — Miras alınan kurulumlar, `fixed_town` kapsamı ve oturum RNG’sini ayrıca sabitleyen testler kontrol edildi. Yalnız `401` veya `422` alan ve kampanya yaratmayan iki aday çıkarıldı. Yolculuk testi yalnız *verilmiş* tohumların birbirinden farklı olduğunu denetliyor.  
**Kanıt** — `if "campaign_seed" not in setup: return nullcontext()` ve `campaign_id = str(uuid.uuid4())`.  
**Düzeltme yönü** — Gerçek kampanya açılışına en yakın ortak test yardımcısında tohumu sabitle. Yolculuk şemasında eksik tohumu ayrıca denetle.

**Etki alanına göre en riskli on doğrudan örnek** — Sıralama ölçülmüş kırılma sıklığına değil, değişken kasabanın neyi sınayan teste girdiğine dayanıyor.

| Test modülü | Kampanya açılışının etkilediği alan |
|---|---|
| `test_campaign_api.py:529-533` | Çok sayıda HTTP testi tarafından paylaşılan kampanya kurulumu |
| `test_campaign_persistence.py:65-69` | Kayıt, yeniden yükleme, RNG |
| `test_roadmap_r04_commit_boundary.py:105-119` | Durum ve makbuzun birlikte kaydı |
| `test_step0_commit_failures.py:84` | Kayıt hatası ve geri yükleme |
| `test_local_person_replay_review.py:181` | NPC kimliği ve makbuz tekrarı |
| `test_local_person_persistence.py:129-147` | Yerel kişinin kalıcılığı |
| `test_incident_continuity.py:61-74` | Olay sürekliliği |
| `test_explicit_shop_creation.py:95-106` | Dükkân, konum ve ekonomi |
| `test_bounded_encounter.py:54-61` | Karşılaşma ve dünya durumu |
| `test_rest_failure_safety.py:155-161` | Dinlenme sırasında kayıt hatası |

### [ORTA-16] Hiçbir oyun adımı yürümeyen 12 senaryo konsolda “geçti” sayılıyor

**Güven** — koddan okunarak doğrulandı.  
**Yer** — `ai-dnd/api/tests/journeys/runner.py:953-980,1232-1250`, `run_scenario`, `summary_line`; `ai-dnd/api/tests/test_journeys.py:42-64`; `ai-dnd/api/tests/journeys/report.py:109-123`.  
**Kusur** — Çevrimdışı sürücüde `real_chain` adımları beklenti değerlendirmesinden önce geçiliyor. 12 senaryonun toplam 83 adımının hepsi bu türden. Konsol, yeni veya bilinen kırık bulmayınca senaryoyu başarılı sayıyor.  
**Nasıl olur** — `test_every_scenario_file` varsayılan sahte modelle sonuçları toplar. Örneğin gerçek zincir için yazılmış iş, ücret ve XP senaryosunda kampanya kurulur ama oyun adımları koşulmaz.  
**Sonuç** — Konsoldaki başarılı senaryo sayısı, doğrulanmış oyun davranışını olduğundan yüksek gösterir.  
**Çürütme denemesi** — Ayrı Markdown raporu bütün adımlar `unreached` ise doğru biçimde `not_run` yazıyor. Hata konsol özetinde. [İki sonucun ayrıldığı yer](C:/Users/Kadir/Desktop/AI-DND-denetim/ai-dnd/api/tests/journeys/report.py:112)  
**Kanıt** — `if step.real_chain and not model.real_chain: ... continue` ve özetleyicide `else: passed += 1`.  
**Düzeltme yönü** — Konsol ve Markdown raporunda aynı senaryo sınıflandırmasını kullan. Atlanan adım sayısının yanında hiç yürümeyen senaryo sayısını da ayrı tut.

### [ORTA-17] CI’ın yeşil olması dört zorunlu yolculuk modülü hakkında sonuç vermiyor

**Güven** — koddan okunarak doğrulandı.  
**Yer** — `.github/workflows/ai-dnd-ci.yml:3-6,37-42,59-69`; `ai-dnd/scripts/development_checks.json:22-89`; `ai-dnd/scripts/development_checks.py:294-305`; `CLAUDE.md:44-48`.  
**Kusur** — CI, yapısal sağlık kontrolü ardından **58 sabit Python seçicisi** ve **5 ön yüz komutu** çalıştırıyor. `test_journey_runner`, `test_journey_report`, `test_journey_schema` ve `test_journeys` bu seçkide yok. Seçici bazen modül, bazen sınıf veya tek test.  
**Nasıl olur** — Değişiklik yalnız yolculuk şemasını, senaryo beklentisini veya raporu bozar. Seçili başka test aynı etkiyi yakalamazsa PR kapısı yeşil kalabilir.  
**Sonuç** — CI sonucu, yerelde istenen dört komşu geçidin veya bütün API paketinin geçtiği anlamına gelmiyor. Kimlik, iki oyuncu ayrımı ve Geri Al için seçilmiş testler gerçekten var.  
**Çürütme denemesi** — İlk adım açıkça yapısal. Final kapısı JSON’daki seçicileri beş gruba bölüyor. Ön yüz adımları kitaplık tipleri, uygulama tipleri, birim testleri, sahte kimlikli tarayıcı testi ve derleme. Hiçbiri dört Python modülünü doğrudan seçmiyor.  
**Kanıt** — `"regression_group_sizes": [31, 18, 1, 3, 5]` ve `selectors = config["regression_selectors"][start:start + size]`.  
**Düzeltme yönü** — CI’ın bu dört kapıya da güvence vermesi isteniyorsa seçicilere açıkça ekle ve yürütülen modülleri özetle.

### [ORTA-18] Karakter yaratırken 6 seçim kutusunun ve 12 düğmenin erişilebilir adı eksik

**Güven** — koddan okunarak doğrulandı. Ekran okuyucuyla çalıştırılmadı.  
**Yer** — `artifacts/ai-dnd-experience/src/components/character-creation-screen.tsx:125,1433-1481`.  
**Kusur** — Nitelik adı komşu `span` içinde. Standart dizi seçim kutusunda ilişkili `label` veya `aria-labelledby` yok. Puan satın alma düğmelerinin adları yalnız `+` ve `-`.  
**Nasıl olur** — Oyuncu karakter yaratımında alanları klavye veya ekran okuyucunun form denetimleri listesiyle dolaşır.  
**Sonuç** — Hangi niteliğin seçileceği, artırılacağı veya azaltılacağı denetimin adından ayırt edilemez. İki form kipi ayrı gösterildiği için 18 denetim aynı anda ekranda değildir.  
**Çürütme denemesi** — Sayfanın seçim kartlarına klavye davranışı ekleyen kodu var. Bu kod puan denetimlerinin adını üretmiyor.  
**Kanıt** — Altı `ABILITY_KEYS` değeri için `<span className="cc-ability-full">...` ve ayrı bir `<select className="cc-score-select" value={base}>` oluşturuluyor.  
**Düzeltme yönü** — Her seçim kutusunu kendi nitelik adıyla ilişkilendir. Düğmelerin erişilebilir adında hem nitelik hem işlem bulunsun.

## Düşük bulgular

### [DÜŞ-01] Seviye yükseltmenin dört HTTP işleminde yalnız başarı yanıtı belgelenmiş

**Güven** — koddan okunarak doğrulandı.  
**Yer** — `lib/api-spec/openapi.yaml:16-60,1179-1225`; `ai-dnd/api/main.py:2822-2833,2857-2914`; `lib/api-client-react/src/generated/api.ts:120-139,236-242`.  
**Kusur** — Güncel ve eski yolların GET/POST tanımları yalnız `200` içeriyor. Sunucu kimlik, eksik oturum, eski revizyon ve geçersiz istek için farklı hata durumları döndürüyor.  
**Nasıl olur** — Seviye önizlemesinden sonra kampanya revizyonu değişir ve oyuncu seçimi onaylar.  
**Sonuç** — Normal `409` sözleşmeden öğrenilemez. Üretilen React hata tipi `unknown` kalır. Ayrıca OpenAPI belgesinde korumalı işlemler için `securitySchemes` tanımı bulunmuyor.  
**Çürütme denemesi** — Özel istemci kimlik belirtecini ekliyor. Bu, bağımsız istemciye yayımlanan sözleşmeyi tamamlamıyor.  
**Kanıt** — `export type ApplyGameSessionLevelUpMutationError = ErrorType<unknown>`.  
**Düzeltme yönü** — Gerçek hata yanıtlarını iki yol ailesine de ekle. Kimlik gereksinimini sözleşmede tanımla.

### [DÜŞ-02] Geçici oturumun işlem durum cevabı resmî UUID şemasına aykırı olabiliyor

**Güven** — koddan okunarak doğrulandı.  
**Yer** — `ai-dnd/api/main.py:988-989,1019-1052`; `ai-dnd/api/session_manager.py:837-857`; `lib/api-spec/openapi.yaml:346-359,2818-2834`; `lib/api-zod/src/generated/api.ts:8892-8894`.  
**Kusur** — Durum ve vazgeçme yolları `action_id` değerini `str` alıyor. Geçici oturumda biçim denetlenmeden aynı değer başarı cevabına konabiliyor.  
**Nasıl olur** — Bozuk bir istemci kaydı, geçici oturum için UUID olmayan bir işlem kimliğiyle durum sorar.  
**Sonuç** — Sunucu `200` ve `unknown` verebilir. Kendi Zod şeması bu cevabı reddeder. Normal UUID üreten ekran bu örneği oluşturmaz.  
**Çürütme denemesi** — Kalıcı kampanyanın SQLite yolu UUID biçimini denetliyor. Geçici oturum o yönteme girmiyor.  
**Kanıt** — Sunucu `{"action_id": action_id, "state": state}`, Zod `"action_id": zod.string().uuid()`.  
**Düzeltme yönü** — Biçim doğrulamasını iki oturum türünün ortak HTTP girişinde yap.

### [DÜŞ-03] NPC bellek testinde bir doğrulama koşulsuz geçiyor

**Güven** — koddan okunarak doğrulandı.  
**Yer** — `ai-dnd/api/tests/test_narrative_memory.py:141-160`, `test_same_name_npcs_remain_separate_by_ids`.  
**Kusur** — Son doğrulama sabit boş listedeki öğeleri denetliyor.  
**Nasıl olur** — Aynı adlı iki NPC’nin etkileşim içerikleri yanlış kişiye yazılsa bile bu son ifade `True` verir.  
**Sonuç** — Test iki farklı kayıt anahtarını ve listelerin farklı olmasını kontrol ediyor ama son satırın ima ettiği içerik–kişi bağını kontrol etmiyor.  
**Çürütme denemesi** — Önceki iki `assert` gerçek. Bulguyu yalnız son doğrulamayla sınırladım.  
**Kanıt** — `self.assertTrue(all(item["npc_id"] if "npc_id" in item else True for item in []))`.  
**Düzeltme yönü** — İki gerçek etkileşim listesinin içeriğini ve beklenen NPC kimliğini ayrı ayrı karşılaştır.

### [DÜŞ-04] Kayıt ve CI belgeleri güncel işletim davranışını yanlış anlatıyor

**Güven** — koddan okunarak doğrulandı.  
**Yer** — `ai-dnd/api/persistence/README.md:3-23`; `ai-dnd/docs/development-infrastructure.md:33-48`; `ai-dnd/api/persistence/campaign_store.py:128-130,1585-1595,1801-1814`; `ai-dnd/game.py:1881-1882`; `ai-dnd/scripts/development_checks.json:22-89`.  
**Kusur** — Kayıt README’si sürüm 1’i, varsayılan üretim veritabanı yolunu, erişebilen herkesin kampanyaları görebildiğini ve silme ucu bulunmadığını anlatıyor. CI belgesi seçkiyi 10 Python seçicisi ve dört ön yüz komutu olarak veriyor.  
**Nasıl olur** — Operatör kayıt katmanının yanındaki README’ye veya CI işletim belgesine göre kurulum ve kapsam değerlendirmesi yapar.  
**Sonuç** — Varsayılan kayıt yolu, erişim, silinebilirlik ve doğrulama kapsamı yanlış anlaşılır. Özellikle “silme ucu yok” iddiası güncel üründe yanlış.  
**Çürütme denemesi** — Kayıt belgesi V1 başlığı taşıyor, ancak güncel uygulamanın yanındaki README. Üretim `StartupCampaignStore` yapılandırılmış yol gerektiriyor. DELETE yolu mevcut ve sahipliğe göre çalışıyor. CI sayıları doğrudan yürütülen seçim dosyasından geliyor.  
**Kanıt** — Belgede `There is no campaign-delete endpoint in V1.` Güncel sunucuda `@application.delete("/api/game/campaigns/{campaign_id}")`.  
**Düzeltme yönü** — V1 açıklamasını tarihsel olarak işaretle ve güncel işletim davranışına yönlendir. CI kapsamını yürütülen seçim dosyasına bağla.

## API yolları ve sahiplik

Aşağıdaki tabloda `P`, **hem `/api/game` hem `/api`** önekini ifade ediyor. `G` yalnız **`/api/game`** demek. `S` yerine `/sessions/{session_id}`, `C` yerine `/campaigns/{campaign_id}` geliyor. Böylece **23 çift yol ve 6 tek yolun tamamı** gösteriliyor. Sunucudaki 52 yöntem/yol birleşimiyle OpenAPI’deki 52 birleşimi karşılaştırdım. Eksik veya fazla birleşim yok. Bu eşleşme, yukarıdaki yanıt şeması kusurlarını kapsamıyor.

| Önek | Yöntem ve yol | Kimlik ve sahiplik sonucu |
|---|---|---|
| P | `GET /health` | Genel kipte açık. Kampanya verisi yok. Yerelde yerellik denetlenir. |
| P | `POST /logout` | Genel kipte açık, yazma işareti gerekir. Eski OIDC çerezini temizler. Clerk belirtecini iptal etmez. |
| P | `GET /character-options` | Genel kipte açık. Ortak sınıf ve tür listesi. |
| P | `GET /character-creation-catalog` | Genel kipte açık. Ortak katalog. |
| P | `GET /campaign-start-options` | Genel kipte açık. Ortak başlangıç seçenekleri. |
| P | `POST /character-identity-suggestions` | Kimlik gerekir. Öneri işi doğrulanmış `(issuer, subject)` ile açılır. |
| P | `GET /character-identity-suggestions/{request_id}` | Kimlik gerekir. Aynı iş kimliği başka oyuncu adına okunamaz. |
| P | `POST /sessions` | Kimlik gerekir. Geçici oturuma oluşturanın kimliği yazılır. |
| P | `GET /campaigns` | Kimlik gerekir. SQL listesi sahiplik, issuer ve subject ile süzülür. |
| P | `POST /campaigns` | Kimlik gerekir. Sahip sunucu bağlamından alınır. |
| P | `GET C` | Kimlik ve sahipli kampanya satırı gerekir. Hikâye ve savaş geçmişi bu kampanya kapsamında okunur. |
| P | `DELETE C` | Sahiplik filtreli DELETE. Yabancı kampanya silinmez. Geçerli ama yabancı kimlikte `deleted: false` döner. |
| P | `POST C/resume` | Bellekte ve SQLite’ta sahip denetlenir. |
| P | `POST C/save` | Aktif oturumun sahibi ve SQL revizyonu denetlenir. |
| P | `GET S/state` | Oturum sahibi, kampanya varlığı ve güncel revizyon denetlenir. |
| G | `GET S/actions/unresolved` | Oturum sahibi ve kampanya sahibine ait açık işlem aranır. |
| G | `GET S/actions/{action_id}` | Oturum sahibi denetlenir. Kampanya makbuzu/retleri sahip kapsamındadır. |
| G | `POST S/actions/{action_id}/abandon` | Oturum sahibi ve kampanya denetlenir. Geçici oturumda işlem bellek içidir. |
| P | `POST S/turn` | Oturum sahibi, kampanya sahipliği, işlem kimliği ve revizyon denetlenir. |
| P | `POST S/undo` | Oturum sahibi, hedef hamle ve Geri Al kopyası denetlenir. |
| P | `POST S/quests/{quest_id}/accept` | Sahipli oturum ve güncel kampanya üzerinden görev işlenir. |
| P | `POST S/quests/{quest_id}/cancel` | Sahipli oturum ve güncel kampanya üzerinden görev işlenir. |
| P | `POST S/species-actions` | İki yol aynı işleyiciye gider. Oturum sahibi ve kampanya kapsamı denetlenir. |
| G | `GET S/spellcasting/prepare` | Sahipli oturumda güncel hazırlık görünümü okunur. |
| G | `POST S/spellcasting/prepare` | Sahipli oturumda hazırlık penceresi ve revizyon doğrulanır. |
| P | `POST S/ambient-events/{event_instance_id}/actions` | Olay, sahibin kampanyasındaki olay ve günlük kayıtlarından çözülür. Kalıcı kampanya gerekir. |
| P | `GET S/level-up` | Oturum sahibi ve güncel revizyon denetlenir. |
| P | `POST S/level-up` | Oturum sahibi, gövdedeki kampanya kimliği, beklenen revizyon ve seçimler denetlenir. |
| G | `GET S/shop` | Sahipli oturum ve güncel revizyon denetlenir. Tezgâh görünümü dünya kopyasından çıkarılır. |

Kimlik ara katmanı ve istisna listesi `ai-dnd/api/main.py:563-614,2985-2996`. Oturum sahipliği `ai-dnd/api/session_manager.py:120-146,374-389`. SQL sahipliği `ai-dnd/api/persistence/campaign_store.py:128-130,512-545,1553-1611`. Olay denemesi yan tablosunun okuması da kampanya sahibine JOIN yapıyor (`965-979`). İki oyunculu HTTP testindeki yabancı erişim matrisi 11 işlem içeriyor. Bu matriste tezgâh, büyü hazırlama, seviye ve işlem kurtarma uçlarının tamamı yok. Bunların sahipliğini kaynak akışından kontrol ettim. [İki oyuncu testi](C:/Users/Kadir/Desktop/AI-DND-denetim/ai-dnd/api/tests/test_http_two_player_isolation.py:107)

FastAPI’nin varsayılan `/docs`, `/docs/oauth2-redirect`, `/redoc` ve `/openapi.json` yüzeyleri 52 oyun işlemine dahil değil. Genel kipte `/api` dışı yollar kimlik ara katmanından geçiyor ancak doğrulamaya alınmıyor. Yerel kip bunlarda da yerelliği denetliyor. Ayrı Express uygulamasında `GET /api/healthz` var. O uygulama oyun kampanyası sunmuyor. [FastAPI kurulumu](C:/Users/Kadir/Desktop/AI-DND-denetim/ai-dnd/api/main.py:548) · [Express sağlık yolu](C:/Users/Kadir/Desktop/AI-DND-denetim/artifacts/api-server/src/routes/health.ts:6)

## Harcama, giriş sınırları ve test kapsamına ilişkin sayımlar

- **Model çağrısı.** Normal API turunda ön okuma, planlayıcı ve motor aynı **iki mantıksal çağrı** bütçesini paylaşıyor. Her biri yapılandırılmış iki bulut sağlayıcısını ve ardından yereli deneyebiliyor. Desteklenen yerel model belirli bir Ollama hatası verirse alternatif model de denenebiliyor. Isınma ve karakter notu bu iki çağrıdan ayrı. Yerel karakter notunun yedek Ollama çağrısı ve ısınma, normal yerel kullanım ölçümünden geçmiyor. [Tur bütçesi](C:/Users/Kadir/Desktop/AI-DND-denetim/ai-dnd/api/ollama_adapter.py:547) · [Karakter notu yolu](C:/Users/Kadir/Desktop/AI-DND-denetim/ai-dnd/api/identity_suggestion.py:241)
- **Süre ve büyüklük.** Bulut zincirinde tek sağlayıcı için 20 saniye, bulut dolaşımı için 25 saniye tanımlı. Buna karşılık akıştaki gövde `bytearray` içine parça parça ekleniyor ve bir bayt tavanı denetlenmiyor. Token isteği, sağlayıcının HTTP hata gövdesini sınırlamıyor. Büyük bir gerçek cevap alınmadı. [Akış okuması](C:/Users/Kadir/Desktop/AI-DND-denetim/ai-dnd/api/model_chain.py:462)
- **API girdisi ve hız.** Tur metni 4.000 karakter, hedef kimliği 128 karakter. Karakter oluşturma modelindeki bazı listeler ve sözlüklerde alan düzeyinde uzunluk sınırı yok. İncelenen FastAPI girişinde genel gövde bayt sınırı, oyuncu bazlı HTTP hız sınırı veya geniş CORS izin listesi bulmadım. İş kuyruğu, tur kilidi ve alan sınırları ayrı korumalar. Dıştaki barındırma katmanının ayarları doğrulanmadı. `app.use(cors())` ayrı Express sağlık uygulamasında. [Tur girdisi](C:/Users/Kadir/Desktop/AI-DND-denetim/ai-dnd/api/schemas.py:280) · [Karakter girdisi](C:/Users/Kadir/Desktop/AI-DND-denetim/ai-dnd/api/schemas.py:1170)
- **Yerel kimlik.** Yalnız ortam değişkenini ayarlamak yerel sahip kimliğini açmıyor. Başlatıcı gerçek loopback soketine bağlanıyor. İstekte yerel adres, eş adresi, Host, Origin, yönlendirme başlıkları ve yazma işareti denetleniyor. Aynı makinedeki programlar güven sınırının içinde. Ham yerel iletme ayrıca modülün kendi tehdit tanımında kapsam dışında. [İstek denetimi](C:/Users/Kadir/Desktop/AI-DND-denetim/ai-dnd/api/local_play.py:109) · [Başlatıcı](C:/Users/Kadir/Desktop/AI-DND-denetim/ai-dnd/api/local_play.py:203)
- **Atlanan testler.** Korumalı ortam için **18 test modülünde 67 atlama dekoratörü** bulundu. 43’ü alt süreç, 21’i korunan kanıt dosyaları, 2’si gerçek soket, 1’i Git fixture’ı için. Bazıları sınıfın tamamına uygulanıyor. `test_f03_fault_chains.py` içindeki gerçek soketli hata/yeniden başlatma sınıfı hem korumalı koşuda atlanıyor hem CI seçkisinin dışında. Başka kayıt hatası testleri seçkide mevcut. [Atlama mekanizması](C:/Users/Kadir/Desktop/AI-DND-denetim/ai-dnd/api/tests/guard_bound.py:13) · [Hata zinciri sınıfı](C:/Users/Kadir/Desktop/AI-DND-denetim/ai-dnd/api/tests/test_f03_fault_chains.py:128)
- **Oyuncuya görünen iç dil.** Deneyim arayüzünün ürün `.tsx` dosyalarında `sunucu`, `Defter numarası` ve oturum kimliğiyle ilgili dar aramada **17 dosyada 62 kaynak satırı** çıktı. Bu, bütün İngilizce metinlerin veya benzersiz cümlelerin sayısı değil. En belirgin beş örnek: ana ekranda ham kampanya UUID’si (`game-browser.tsx:1401`), ölüm/önizleme bandında aynı UUID (`:1275`), altı İngilizce nitelik adını birden veren açıklama (`asi-choice-picker.tsx:10`), “Ability Score Improvement … sunucu uygular” (`character-creation-screen.tsx:2361`), “Primal Knowledge … Sunucunun sunduğu yeni beceriyi seç” (`level-up-controls.tsx:93`). Bunları bilinen İngilizce/metin sızıntısından ayrı kusurlar olarak saymadım.

## Ölü kod ve yinelenen mantık

| Yer | Kanıt |
|---|---|
| `ai-dnd/game.py:6327`, `_filter_unsupported_lore_paragraphs` | Ürün, test ve çağrı taşıyabilecek metin dosyalarındaki tam ad aramasında yalnız tanım bulundu. Aktif akış `:20723` üzerinden `_repair_unsupported_lore_narration` çağırıyor. Dinamik bir dış çağıran dışlanamaz. |
| `ai-dnd/game.py:16525`, `_existing_local_tavern` | Tam ad aramasında yalnız tanım bulundu. Aktif han yolları `:16974,17587,17649` üzerinden `_ensure_local_tavern` kullanıyor. |
| `ai-dnd/game.py:13870,13903-13906`, `ask_dungeon_master` | Dış dal `action == "exploration_resolved"` gerektiriyor. İç dal aynı eylemin `"narrative"` veya `"narrative_action"` olmasını gerektiriyor. Bu atama erişilemez. |
| `ai-dnd/equipment_economy.py:840-846`, `_apply` | Yalnız `operation == "receive"` ile girilen dalın içinde üç ifade `operation == "give"` diye ayrılıyor. Üçünün `give` tarafı erişilemez. |
| `ai-dnd/legacy_debug/debug_combat.py:94-110`, ilk `force_roll` ve `run_turn` | İki ad da arada çağrı veya referans saklanmadan yeniden tanımlanıyor. Bu iki ilk tanım eski hata ayıklama aracında. |
| `character-preview-stats.ts:110-141` ve `ai-dnd/api/dnd_2024_rules.py:1083-1106` | İkisinin de çağıranı var. Zırh hesabı iki ayrı dilde tutuluyor. Dördüncü seviye başlangıcında gözlenen ayrışma [ORTA-14]. |
| `ai-dnd/api/persistence/campaign_store.py:1339-1403,1488-1523` | İki makbuz okuma yolu aynı kayıt için farklı bütünlük güvencesi veriyor. Etkisi [ORTA-03]. |

## Temiz bulduklarım

1. **İncelenen kampanya erişimleri.** Başka oyuncunun UUID’sini bilmek sahiplik denetimini geçirmiyor. Öneri işleri dahil kimlik, istek gövdesindeki oyuncu adından alınmıyor.
2. **Clerk doğrulamasında saat denetimi.** Kütüphanede bazı otomatik saat kontrolleri kapalı görünüyor. İkinci okumada imza, issuer, süre, azami ömür, `nbf`, `iat`, izinli `azp` ve oturum durumu için açık kontroller bulundu. [Doğrulayıcı](C:/Users/Kadir/Desktop/AI-DND-denetim/ai-dnd/api/clerk_auth.py:147)
3. **Normal SQLite commit’i.** Olağan kampanya yazısı, durum, geçmiş ve verilen makbuzu aynı `BEGIN IMMEDIATE` içinde kaydediyor. Revizyon yazı kilidi altında tekrar kontrol ediliyor. [Kayıt işlemi](C:/Users/Kadir/Desktop/AI-DND-denetim/ai-dnd/api/persistence/campaign_store.py:691)
4. **Başarılı aynı kimlikli tekrar.** Sağlam makbuzu bulunan aynı gövdenin normal tekrarı motoru yeniden yürütmüyor. Tüketilmiş ekonomik kart ikinci teyitte ayrıca korunuyor. [Tekrar yolu](C:/Users/Kadir/Desktop/AI-DND-denetim/ai-dnd/api/main.py:1263)
5. **XP tekilliği ve sınırları.** Tek ve toplu ödüllerde olay kimliği, tutar, toplam ve makbuz sayısı denetimleri var. Aynı yaratığın bayıltılmasında ve savaş sonunda aynı ödül kimliği kullanılıyor. İş XP’si kaydedilemiyorsa ücretin tutulup XP’nin düşürülmesi kayıtlı bir proje kararı. `award_finished_jobs` açıklamasının ücretin de geri alınacağını söylemesi bayat. [XP uygulaması](C:/Users/Kadir/Desktop/AI-DND-denetim/ai-dnd/xp.py:228) · [Kararı sabitleyen test](C:/Users/Kadir/Desktop/AI-DND-denetim/ai-dnd/api/tests/test_dilim4b_job_xp.py:295)
6. **Dosya yolu ve SQL incelemesi.** İncelenen oyun HTTP yollarında oyuncunun gönderdiği dosya yolunu açan veya oyuncu verisini `eval`, `exec` ya da `pickle` ile çalıştıran bir zincir bulmadım. İncelenen dinamik SQL adları sabit tablo/sütun listelerinden veya alan izin listesinden geliyor.
7. **Bağımlılık tekrarlanabilirliği.** `pyproject.toml` içinde alt sınırla bırakılmış paketler var. CI, Python’da kilitli dışa aktarım ve hash doğrulaması; pnpm’de `--frozen-lockfile` kullanıyor. Bildirimdeki `>=` tek başına CI’ın her seferinde yeni sürüm çektiğini göstermiyor. [CI kurulumu](C:/Users/Kadir/Desktop/AI-DND-denetim/.github/workflows/ai-dnd-ci.yml:37)
8. **Sınırlı gizli bilgi taraması.** Seçili ürün kaynaklarının `HEAD` geçmişinde AWS, Google, Anthropic, GitHub ve özel anahtar başlığı biçimleri için yapılan, yalnız dosya/commit adı döndüren aramada eşleşme çıkmadı. Güncel izlenen dosya adlarında denetlenen anahtar dosyası kalıpları da eşleşmedi. Bu, bütün geçmiş veya kişisel veri için temiz raporu değildir.

## Bilinenlerden kötüleşenler

- **`test_model_failure_never_locks` çevresindeki sorun test kırılganlığını aşıyor.** Sunucu ve arayüz, model hatasından sonra aynı işlem kimliğinin geleceği hakkında farklı karar veriyor. Aynı metnin iki kez uygulanmasına izin veren ayrı bir test var. [YÜK-01]
- **Teklif kararları yalnız gereksiz ret üretmiyor.** Oyuncunun anlamı nötrken modelin kabul etiketi açık bir işi kabul ettirebiliyor. Bazı teslim işlerinde bunun ardından paket oyuncunun çantasına da geçebiliyor. [YÜK-04]
- **Karakter ekranındaki ayrışma çeviriyle sınırlı değil.** Yüksek seviyede başlangıç özetinde sayısal Zırh Sınıfı kaydedilen değerden farklı olabiliyor. [ORTA-14]

## Bakamadıklarım

- `game.py` içindeki bütün dalları, 146 üst düzey Python dosyasının tamamını, her sınıf/büyü/geçiş modülünü ve bunların bütün içe aktarmalarını baştan sona okumadım. Özellikle her can, eşya ve para yazıcısı için eksiksiz bir kapanış iddiasında bulunmuyorum.
- Bütün eski kayıt biçimlerini ve şema yükseltme birleşimlerini dosya örnekleriyle doğrulamadım. Kayıt dosyaları açılmadı. Eski dünya, yeni arşiv ve aynı anda birden fazla süreç kombinasyonlarının tamamı incelenmedi.
- 511 test modülünün her gövdesi satır satır okunmadı. Tohum sayısı doğrudan doğrulanan **alt sınır**. Bütün para, yetki ve Geri Al dalları için “hiç test yok” hükmü verilemez. Raporda, hangi mevcut testin hangi hata sırasını atladığını belirttim.
- `attached_assets/`, tarihsel kanıtlar, eski istemler ve tasarım arşivleri topluca okunmadı. Dar kaynak aramalarında bazı tarihsel dosya eşleşmeleri çıktı. Bunları güncel ürün davranışının kanıtı olarak kullanmadım. `docs/design/INDEX.md` yol haritasını yerel/izlenmeyen dosya olarak gösteriyor. Yol haritasının kendisi bu çalışma ağacında bulunmadı.
- Gizli dosyalar, kullanıcının gerçek anahtarları, canlı defterler ve başka worktree’ler açılmadı. Tüm Git nesnelerinde sır veya kişisel veri taraması yapılmadı. Güncel bağımlılık güvenlik duyuruları, gerçek tarifeler, gerçek model faturası, uzak CI sonucu ve barındırma ayarları doğrulanmadı.
- Tarayıcı, dar ekran, ekran okuyucu ve gerçek sağlayıcı çalıştırılmadı. Bu yüzden ekranın fiilen çöktüğünü, bir modelin örnek yanlış cevabı ne sıklıkta verdiğini veya gecikmenin kaç saniye olduğunu bulgu saymadım.

**İkinci geçişte elenen aday sayısı: 16.** Bunlara aynı sağlam UUID ile olağan çift tahsilat, normal kaydın revizyon kontrolünü atlaması, bütün bozuk JSON yanıtlarında yedeğin çalışmaması, yeniden başlatma sonrası Geri Al kaybının yeni kusur olması ve kampanya oluşmadan reddedilen iki isteğin tohum ihlali sayılması dahildi.

**Denetlenen commit:** `10ffd8cbe08f93cb89e646d4c6085e9fa0a7a510`  
**Son çalışma ağacı durumu:** `## main...origin/main`. Dosya değişikliği bildirilmedi.