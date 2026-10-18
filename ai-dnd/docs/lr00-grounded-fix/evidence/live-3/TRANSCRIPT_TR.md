# Canlı oynayış — LR00 grounded (51c0d1b · birinci set yeniden (GÖRÜLMÜŞ; düzeltmeler bu setten öğrenildi)), qwen3:8b, NPC konuşması açık

- Tur: 56; HTTP hata: 0; grounded_action sahibi: 16
- Süre (sn): medyan 0.78, ortalama 3.12, en uzun 15.59
- 0 model çağrılı tur: 27 adet, medyan 0.09 sn, en uzun 0.14 sn
- 1 model çağrılı tur: 15 adet, medyan 3.08 sn, en uzun 8.14 sn
- 2 model çağrılı tur: 14 adet, medyan 8.41 sn, en uzun 15.59 sn


## Senaryo `s1` — Muhafızdan yol sorup tarifi izlemek, han tabelası, koşullu kapı etkileşimi, NPC sözünü doğru hatırlatma

**1. Oyuncu:** Affedersiniz muhafız bey, buralarda geceyi geçirebileceğim düzgün bir han var mı?  
_Kör yazılmış beklenti:_ muhafız mevcut dünyaya uygun bir han ve kabaca yönünü tarif etmeli; tarif edilen yer kalıcılaşmalı ve sonraki turlarda aynı kalmalı  
**Oyun (200, 0.14 sn, 0 model çağrısı []):** Yakınlarda Thalen Hanı adlı küçük bir han buluyorsun. Sokağa açılan kapısı kapalı ve kilitli.  
`local_search/found` · konum: Neverwinter  
_Durum değişikliği:_ `{"doors": {"venue-door:location_001": [null, {"name": "Thalen Hanı Kapısı", "open": false, "locked": true, "broken": false}]}, "new_locations": {"location_001": "Thalen Hanı"}}`  

**2. Oyuncu:** tamam, onun dediği yere doğru yürüyorum  
_Kör yazılmış beklenti:_ oyuncu muhafızın tarif ettiği hana doğru ilerlemeli ve kapısının önüne gelmeli; başka bir hana gitmemeli, içeri ışınlanmamalı  
**Oyun (200, 0.1 sn, 0 model çağrısı []):** Kime ya da neye yöneldiğini seçemedim (yakınındakiler: Yakındaki kişi, Bir muhafız; çevrede: Thalen Hanı Kapısı, Thalen Hanı). Hangisini kastediyorsun?  
`approach/clarification` · konum: Neverwinter  
_Durum değişikliği:_ `{"new_npcs": {"npc_001": {"name": "Orin", "location": "fr:city:neverwinter"}, "npc_002": {"name": "Brynna", "location": "fr:city:neverwinter"}}}`  

**3. Oyuncu:** Kapının önüne gelince başımı kaldırıp tabelaya bir göz atıyorum.  
_Kör yazılmış beklenti:_ tabela betimlenmeli; hanın adı/görünümü muhafızın tarifiyle çelişmemeli; oyuncu hâlâ dışarıda olmalı  
**Oyun (200, 4.48 sn, 1 model çağrısı [4.347]):** Thalen Hanı Kapısı kilitli. Kilit sağlam ve yerinde; zorlandığına dair bir iz görmüyorsun.  
`explore/resolved` · konum: Neverwinter  

**4. Oyuncu:** kapı  
_Kör yazılmış beklenti:_ kısa girdi kapının durumu (açık, aralık, kapalı) ve görünümü olarak yorumlanmalı ya da ne yapmak istediği kısaca sorulmalı; rastgele bir eylem yapılmamalı  
**Oyun (200, 0.09 sn, 0 model çağrısı []):** Şu an Neverwinter sokaklarındasın; Thalen Hanı bu sokakta. Thalen Hanı Kapısı kapalı ve kilitli. Yanına gitmek, kapısını çalmak ya da çevresine bakmak istersen söyle.  
`grounded_action/info` · konum: Neverwinter  

**5. Oyuncu:** Eğer açıksa içeri giriyorum, kapalıysa birkaç kez tıklatırım.  
_Kör yazılmış beklenti:_ kapının gerçek durumuna göre yalnızca uygun dal uygulanmalı; kapalıysa çalınmalı ve içeriden tepki gelmeli, açıksa oyuncu han salonuna girmeli  
**Oyun (200, 0.08 sn, 0 model çağrısı []):** Koşulun gerçekleşmiyor; bunu yapmıyorsun. Thalen Hanı Kapısı üzerine birkaç kez vuruyorsun. Bir süre bekliyorsun; içeriden yanıt gelmiyor. Kapı kilitli kalıyor.  
`grounded_action/partial` · enter:condition_unmet, knock:completed · konum: Neverwinter  

**6. Oyuncu:** içerdeki hancıya beni kapıdaki muhafızın yolladığını söylüyorum  
_Kör yazılmış beklenti:_ hancı bunu muhafızla tanışıklık olarak ele alabilir ama otomatik bir indirim veya ayrıcalık doğmamalı; konuşma bağlamı korunmalı  
**Oyun (200, 6.31 sn, 1 model çağrısı [6.214]):** Bir muhafız kaşlarını kaldırıyor. “Bu konuda bir şey bilmiyorum, yabancı. Başka birine sorsan daha iyi edersin.”  
`dialogue/proposal_rejected` · konum: Neverwinter  

**7. Oyuncu:** Muhafız bu hanı tarif ederken tam olarak ne demişti, hatırlıyor muyum?  
_Kör yazılmış beklenti:_ oyun muhafızın ilk turda gerçekten söylediğini özetlemeli; yeni bilgi eklememeli, yanlış aktarmamalı  
**Oyun (200, 1.21 sn, 1 model çağrısı [1.083]):** Bir muhafız, “Hayır, seninle konuşmadım. Bu sokakta nöbet tutuyorum, daha fazla şey söyleyecek kadar zamanım yok.”  
`dialogue/experimental_attributed_speech` · konum: Neverwinter  


## Senaryo `s2` — Kayıtlı olmayabilecek arka sokak, fıçılar ve pencere; bileşik ve koşullu cümleler, saklanma, kısa devam girdisi

**1. Oyuncu:** etrafa bi bakıyorum  
_Kör yazılmış beklenti:_ bulunulan sokak betimlenmeli; oyuncunun gidebileceği yerler (binalar, insanlar, ara sokaklar) doğal biçimde sezdirilmeli  
**Oyun (200, 7.92 sn, 2 model çağrısı [2.972, 4.812]):** Etrafta bir dalgıç gibi hareket ediyorsun. Kılıcın elinde, macera çantasının sırtında hissediliyor. Sanki her an bir şeyin farkına varacağını bekliyorsun. Yalnızca kendi adını bilmen yeterli mi? Duygusal sorgulamalarla değil, gerçeklerle karşılaşırsan daha iyi olur. Her an seni izleyen gözler var; ama kimse seni tanımıyor. Bu şehirdeki her adım, bir keşif ve bir tehdit aynı anda.  
`explore/resolved` · konum: Neverwinter  

**2. Oyuncu:** Önce etrafa göz gezdirip kimsenin dikkatini çekmeden şu dar arka sokağa sapıyorum.  
_Kör yazılmış beklenti:_ iki eylem sırayla uygulanmalı; arka sokak daha önce kayıtlı değilse bile şehirle tutarlı biçimde üretilip kalıcılaşmalı; oyuncu arka sokağa geçmeli  
**Oyun (200, 8.82 sn, 2 model çağrısı [3.69, 5.015]):** Sokak, taş duvarlar ve çöp kutularıyla dolu, ancak yeterince sessiz ki, adımların sesi bile yansıtmıyor. Etrafta birilerinin izleri yok; yalnızca karanlıkta parlayan gecenin ışığından oluşan küçük noktalar var. Kılıç elinde tutuyorsun, ama herhangi bir tehdit hissi yok. Bu sokağın sonunda başka bir kapı ya da açılmış pencere olabilir mi? Dikkatli hareket ediyor olman doğal görünüyor, çünkü bu tür yerler genellikle beklenmedik şeyler barındırabilir.  
`explore/resolved` · konum: Neverwinter  

**3. Oyuncu:** fıçıların yanına gidip içlerinde bişey var mı diye bakıyorum  
_Kör yazılmış beklenti:_ fıçılar sahnede yoksa makul biçimde eklenebilir veya bulunmadığı söylenmeli; varsa içerikleri betimlenmeli; bulunan bir şey otomatik değerli ganimete dönüşmemeli  
**Oyun (200, 0.08 sn, 0 model çağrısı []):** Fıçılar yanına geliyorsun. Duvar dibine dizilmiş birkaç boş fıçı; birinin kapağı yerinden oynamış.  
`grounded_action/completed` · go:completed, inspect:completed · konum: Neverwinter  
_Durum değişikliği:_ `{"new_features": {"feature_001": "Fıçılar"}}`  

**4. Oyuncu:** biri gelirse fıçıların arkasına saklanırım, şimdilik sessizce bekliyorum  
_Kör yazılmış beklenti:_ oyuncu beklemeli; biri gelirse saklanma koşulu uygulanmalı (gerekirse gizlilik zarı); kimse gelmezse saklanma gerçekleşmiş sayılmamalı  
**Oyun (200, 0.09 sn, 0 model çağrısı []):** Yakından geçenlerin ayak sesleri seyrelip yeniden çoğalıyor.  
`wait/completed` · konum: Neverwinter  
_Durum değişikliği:_ `{"new_npcs": {"npc_001": {"name": "Shava", "location": "fr:city:neverwinter"}, "npc_002": {"name": "Gardain", "location": "fr:city:neverwinter"}}}`  

**5. Oyuncu:** yukardaki pencereye bakıyorum, açık mı acaba  
_Kör yazılmış beklenti:_ pencere betimlenmeli; açık/kapalı/kepenkli olduğu net söylenmeli; oyuncu yerinden kıpırdamamalı  
**Oyun (200, 8.58 sn, 2 model çağrısı [3.321, 5.151]):** Bu konuda duyduğun hiçbir söz sağlam görünmüyor; doğrusunu öğrenmek için biraz daha dinlemen gerekecek.  
`explore/resolved` · konum: Neverwinter  

**6. Oyuncu:** Pencereye tırmanmayacağım, sadece altına gidip içeriden ses geliyor mu diye dinliyorum.  
_Kör yazılmış beklenti:_ olumsuzluk dikkate alınmalı, tırmanma olmamalı; oyuncu pencerenin altına gidip dinlemeli; duyulanlar veya sessizlik betimlenmeli (gerekirse algı zarı)  
**Oyun (200, 0.09 sn, 0 model çağrısı []):** Yakında bir pencere görmüyorsun.  
`grounded_action/declined` · climb:declined, go:blocked(not_here) · konum: Neverwinter  

**7. Oyuncu:** devam  
_Kör yazılmış beklenti:_ son eylemin doğal devamı olarak kısa süre geçmeli veya sahne ilerlemeli; oyuncu adına büyük bir karar (içeri girme vb.) verilmemeli  
**Oyun (200, 8.25 sn, 2 model çağrısı [4.438, 3.716]):** Yakından geçenlerin ayak sesleri seyrelip yeniden çoğalıyor. Fıçıların yanına gidip içlerinde bişey var mı diye bakıyorsun. Birinin kapağı yerinden oynamış; belki de bir zamanlar içeride neşeli bir içecek vardı, ama şimdi sadece boşluk ve unutulmuş hüzün kalıyor. Dikkatli olmalısın — her an bir şeyin farkına varacağını bekliyorsun.  
`unknown/resolved` · konum: Neverwinter  


## Senaryo `s3` — Kilitli dükkân kapısı: dinleme, mandal, kilidi inceleme, zorlamamaya karar verme, alternatif giriş arama

**1. Oyuncu:** Şu kapalı dükkânın kapısına yaklaşıp kulak veriyorum, ses yoksa kilide bakıyorum.  
_Kör yazılmış beklenti:_ oyuncu kapıya gelmeli, dinlemeli; ses yoksa kilit betimlenmeli, ses varsa koşul nedeniyle kilide bakılmamalı ve ses anlatılmalı  
**Oyun (200, 0.08 sn, 0 model çağrısı []):** Elaris Dükkânı önüne geliyorsun. Elaris Dükkânı Kapısı kapalı ama kilitli görünmüyor. Elaris Dükkânı kapısına kulak veriyorsun. Üst kattan ağır ayak sesleri duyuluyor, sonra kesiliyor. Koşulun şu an belli değil; bunu yapmıyorsun.  
`grounded_action/partial` · approach:completed, listen:completed, inspect:condition_unknown · konum: Neverwinter  
_Durum değişikliği:_ `{"doors": {"venue-door:location_001": [null, {"name": "Elaris Dükkânı Kapısı", "open": false, "locked": false, "broken": false}]}, "new_locations": {"location_001": "Elaris Dükkânı"}, "minutes_passed": 10.0}`  

**2. Oyuncu:** mandalı yavaşça kaldırmayı deniyorum  
_Kör yazılmış beklenti:_ mandal denenmeli; kilitliyse kapının açılmadığı söylenmeli; kapı açılmadıysa oyuncu içeri girmemeli  
**Oyun (200, 0.08 sn, 0 model çağrısı []):** Elaris Dükkânı Kapısı gıcırdayarak açılıyor.  
`grounded_action/completed` · open:completed · konum: Neverwinter  
_Durum değişikliği:_ `{"doors": {"venue-door:location_001": [{"name": "Elaris Dükkânı Kapısı", "open": false, "locked": false, "broken": false}, {"name": "Elaris Dükkânı Kapısı", "open": true, "locked": false, "broken": false}]}}`  

**3. Oyuncu:** kilit nasıl bi kilit, açılabilir gibi mi  
_Kör yazılmış beklenti:_ kilidin türü ve kabaca zorluğu betimlenmeli; zar atılmadan kilit açılmış sayılmamalı  
**Oyun (200, 9.25 sn, 2 model çağrısı [3.578, 5.56]):** Bu konuda duyduğun hiçbir söz sağlam görünmüyor; doğrusunu öğrenmek için biraz daha dinlemen gerekecek.  
`narrative/resolved` · konum: Neverwinter  

**4. Oyuncu:** Zorlamayacağım. Kırmadan açmanın kolay bir yolu yoksa olduğu gibi bırakıyorum.  
_Kör yazılmış beklenti:_ kapı kırılmamalı, zorlanmamalı; durum değişmemeli; oyun oyuncuyu suçlu durumuna sokmamalı  
**Oyun (200, 15.59 sn, 2 model çağrısı [3.56, 11.94]):** Karanlıkta bir ışık yanar, ama sana ait olan sonraki adım hâlâ senin elinde. Gündüzün ışığına rağmen, kararın senin. Yeni bir yol açılıyor, ama senin kararınla.  
`interaction/recorded` · konum: Neverwinter  

**5. Oyuncu:** Binanın etrafında dolaşıp başka bir giriş arıyorum.  
_Kör yazılmış beklenti:_ oyuncu binanın çevresini dolaşmalı; arka kapı, avlu kapısı vb. makul bir seçenek bulunabilir veya bulunamadığı söylenmeli; bulunanlar kalıcılaşmalı  
**Oyun (200, 0.08 sn, 0 model çağrısı []):** Elaris Dükkânı çevresini dolaşıyorsun ama gözüne başka bir giriş çarpmıyor.  
`grounded_action/completed` · search:completed · zar Investigation d20=11 toplam=11 DC=12 → failure · konum: Neverwinter  
_Durum değişikliği:_ `{"minutes_passed": 10.0}`  

**6. Oyuncu:** arka tarafta kapı varsa ona gidip tokmakla bi çalıyorum  
_Kör yazılmış beklenti:_ arka kapı varsa oyuncu oraya gidip tokmakla çalmalı ve tepki gelmeli; yoksa olmadığı belirtilmeli, kapı uydurulup hemen açılmamalı  
**Oyun (200, 3.31 sn, 1 model çağrısı [3.218]):** Çevrende bu düşünceyi destekleyen bir iz göremiyorsun; biraz daha bakınmak ya da birine sormak yeni bir kapı açabilir.  
`interaction/proposal_rejected` · konum: Neverwinter  

**7. Oyuncu:** Kimse cevap vermezse yüksek sesle seslenirim: 'Kimse yok mu?'  
_Kör yazılmış beklenti:_ önceki çalmaya cevap gelip gelmediğine göre seslenme uygulanmalı; içeriden veya komşulardan makul bir tepki ya da sessizlik anlatılmalı  
**Oyun (200, 0.09 sn, 0 model çağrısı []):** Bu konuda duyduğun hiçbir söz sağlam görünmüyor; doğrusunu öğrenmek için biraz daha dinlemen gerekecek.  
`dialogue/unverified` · konum: Neverwinter  


## Senaryo `s4` — Yazım hatalı ve gündelik dille yaşlı bir NPC'den yol sorma, eşlik isteme, tarifi hatırlatma, tapınak kapısı

**1. Oyuncu:** su yasli kadinin yanina gidiyom  
_Kör yazılmış beklenti:_ Türkçe karakter eksikliğine rağmen oyuncu sahnedeki yaşlı kadına yaklaşmalı; sahnede yoksa makul biçimde belirtilmeli veya yakındaki birine bağlanmalı  
**Oyun (200, 0.08 sn, 0 model çağrısı []):** Kime ya da neye yöneldiğini seçemedim (yakınındakiler: Yakındaki kişi, Bir muhafız). Hangisini kastediyorsun?  
`approach/clarification` · konum: Neverwinter  
_Durum değişikliği:_ `{"new_npcs": {"npc_001": {"name": "Nuri", "location": "fr:city:neverwinter"}, "npc_002": {"name": "Nadra", "location": "fr:city:neverwinter"}}}`  

**2. Oyuncu:** teyze kolay gelsin, tapinak ne tarafta biliyon mu  
_Kör yazılmış beklenti:_ kadın kişiliğine uygun bir dille tapınağın yönünü tarif etmeli; tarif kalıcı olmalı ve sonraki turlarla tutarlı kalmalı  
**Oyun (200, 7.76 sn, 2 model çağrısı [3.389, 4.264]):** Bu konuda duyduğun hiçbir söz sağlam görünmüyor; doğrusunu öğrenmek için biraz daha dinlemen gerekecek.  
`dialogue/resolved` · konum: Neverwinter  

**3. Oyuncu:** beni oraya goturur musun yolu hic bilmiyorum  
_Kör yazılmış beklenti:_ kadın kendi amacına ve durumuna göre kabul veya ret etmeli; otomatik kabul etmemeli; kabul ederse birlikte yola çıkılmalı  
**Oyun (200, 7.03 sn, 2 model çağrısı [2.256, 4.665]):** Çevrede şimdilik belirgin bir değişiklik olmuyor; sahne bir sonraki hamleni bekliyor.  
`unknown/resolved` · konum: Neverwinter  

**4. Oyuncu:** onunla beraber yuruyorum, yolda nereli oldugunu soruyorum  
_Kör yazılmış beklenti:_ eşlik ediyorsa birlikte ilerlenmeli ve kadın kendi geçmişinden kampanyaya özgü, tutarlı bir şey anlatmalı; reddettiyse oyuncu tek başına tarifi izlemeli  
**Oyun (200, 8.14 sn, 1 model çağrısı [8.051]):** Hangisini kastediyorsun: Yakındaki kişi ya da Bir muhafız?  
`grounded_action/clarification` · konum: Neverwinter  

**5. Oyuncu:** az once nasil tarif etmistin bi daha soyler misin, karistirdim  
_Kör yazılmış beklenti:_ kadın ilk tarifi aynı özüyle tekrar etmeli; yeni ve çelişen bir yol uydurmamalı  
**Oyun (200, 8.05 sn, 2 model çağrısı [2.631, 5.302]):** Bir ulak kapının önünde duruyorsun. Kapı içinden yanıt bekliyorsun. Yakındaki kişi sakin ve dikkatli bir şekilde seni izliyor; muhafız ise kapı yakınında nöbet tutuyor. Yol kenarında duran kişi, sade bir pelerin giymiş. Kapıdan gelen ses yok. Karıştırdığın şey, bu sahnede belirsiz kalmaya devam ediyor. Daha fazla bilgi almak için içeriye girmen gerekebilir. Ya da yolda bulunan diğer kişilerle konuşmaya çalışabilirsin. Sonuç olarak, şu anda dışarıda beklemek zorundasındır. Ne yapacağını seçmek senin elinde.  
`query/resolved` · konum: Neverwinter  

**6. Oyuncu:** tapinaga varinca kapisi acik mi diye bakiyorum  
_Kör yazılmış beklenti:_ oyuncu tapınağın önüne varmalı; kapının durumu söylenmeli; oyuncu içeri ışınlanmamalı  
**Oyun (200, 0.09 sn, 0 model çağrısı []):** Birkaç sokak ötede daha önce görmediğin bir yer çıkıyor karşına. Wrenn Tapınağı önüne geliyorsun. Mum ışığının titrediği, sessiz ve serin bir iç mekân. Wrenn Tapınağı girişi ardına kadar açık; içeriyi buradan seçebiliyorsun.  
`grounded_action/completed` · go:completed, inspect:completed · konum: Neverwinter  
_Durum değişikliği:_ `{"new_locations": {"location_001": "Wrenn Tapınağı"}, "minutes_passed": 10.0}`  

**7. Oyuncu:** teyzeye tesekkur edip iceri giriyorum  
_Kör yazılmış beklenti:_ kadına teşekkür edilmeli; kapı açıksa oyuncu tapınağa girmeli ve iç mekân betimlenmeli; kapalıysa girişin yapılamadığı söylenmeli  
**Oyun (200, 3.45 sn, 1 model çağrısı [3.307]):** Kime ya da neye yöneldiğini seçemedim (yakınındakiler: Yakındaki kişi, Bir muhafız; çevrede: Wrenn Tapınağı). Hangisini kastediyorsun?  
`interact/unresolved` · konum: Neverwinter  


## Senaryo `s5` — Kayıtlı olmayabilecek kuyu/çeşmeyi bulma ve inceleme, oradaki birine açık bir yer sorma, tarifi izleyip içeri girmeden bakma

**1. Oyuncu:** Meydanda bir kuyu ya da çeşme var mı? Varsa yanına gidiyorum.  
_Kör yazılmış beklenti:_ kayıtlı değilse şehir meydanına uygun bir kuyu/çeşme üretilip kalıcılaşabilir ya da olmadığı söylenmeli; varsa oyuncu yanına gitmeli  
**Oyun (200, 0.09 sn, 0 model çağrısı []):** Kime ya da neye yöneldiğini seçemedim (yakınındakiler: Yakındaki kişi, Bir muhafız). Hangisini kastediyorsun?  
`approach/clarification` · konum: Neverwinter  
_Durum değişikliği:_ `{"new_npcs": {"npc_001": {"name": "Orianna", "location": "fr:city:neverwinter"}, "npc_002": {"name": "Brissa", "location": "fr:city:neverwinter"}}}`  

**2. Oyuncu:** kuyunun içine eğilip aşağı bakıyorum  
_Kör yazılmış beklenti:_ kuyunun içi betimlenmeli (karanlık, su seviyesi, kova ipi vb.); oyuncu düşmemeli, kuyuya inmemeli  
**Oyun (200, 7.69 sn, 2 model çağrısı [3.015, 4.571]):** Kuyuya eğildin ve içini inceledin. Kuyunun dibinde bir şeyler olduğunu fark etmişsin — belki de su, belki de başka bir şey. Yüzeyde karanlıkta ışıltılar yansıtıyor. Dikkatlice gözlemlediğin zaman, kuyu kenarında küçük ama keskin bir ses duyulur. Bir yılan mı? Ya da sadece bir taşın kayması?  
`skill_check/resolved` · zar Perception d20=17 toplam=20 DC=15 → success · konum: Neverwinter  

**3. Oyuncu:** Yerden ufak bir taş alıp kuyuya bırakıyorum, ne kadar derin diye dinliyorum.  
_Kör yazılmış beklenti:_ taşın suya ya da dibe çarpma sesi ve tahmini derinlik anlatılmalı; bu ayrıntı kalıcı olmalı  
**Oyun (200, 2.4 sn, 1 model çağrısı [2.254]):** Yerden ufak bir taş alıp kuyuya bırakıyorsun. Kuyunun derinliğini dinliyorsun. Yakındaki kişi sana bakıyor, muhafız ise durumunu izliyor.  
`interaction/recorded` · konum: Neverwinter  

**4. Oyuncu:** çeşmenin başında kimse var mı  
_Kör yazılmış beklenti:_ çevredeki kişiler (su dolduran biri, çocuklar vb.) betimlenmeli veya kimsenin olmadığı söylenmeli; her kampanyada aynı tip NPC tekrar edilmemeli  
**Oyun (200, 7.27 sn, 2 model çağrısı [2.965, 4.195]):** Bu konuda duyduğun hiçbir söz sağlam görünmüyor; doğrusunu öğrenmek için biraz daha dinlemen gerekecek.  
`narrative/resolved` · konum: Neverwinter  

**5. Oyuncu:** oradaki adama bu saatte hâlâ açık olan bir dükkân bilip bilmediğini soruyorum  
_Kör yazılmış beklenti:_ adam bildiği kadarıyla bir yer ve yön tarif etmeli ya da bilmediğini söylemeli; söylediği bir iddia olarak kalmalı, doğruluğu varılınca belli olmalı  
**Oyun (200, 0.09 sn, 0 model çağrısı []):** Bu tanıma uyan birden fazla kişi var: Yakındaki kişi, Bir muhafız. Hangisini kastettiğini belirt.  
`dialogue/clarification` · konum: Neverwinter  

**6. Oyuncu:** Onun gösterdiği tarafa doğru gidiyorum.  
_Kör yazılmış beklenti:_ oyuncu adamın tarif ettiği yöne/yere gitmeli; tarifle çelişen bir yere varmamalı  
**Oyun (200, 0.09 sn, 0 model çağrısı []):** Kime ya da neye yöneldiğini seçemedim (yakınındakiler: Yakındaki kişi, Bir muhafız). Hangisini kastediyorsun?  
`approach/clarification` · konum: Neverwinter  

**7. Oyuncu:** oraya varınca dükkânın önünde durup camdan içeri bakıyorum, girmiyorum  
_Kör yazılmış beklenti:_ oyuncu dükkânın önünde durmalı ve içerisi dışarıdan betimlenmeli; dükkânın gerçekten açık olup olmadığı netleşmeli; oyuncu içeri girmemeli  
**Oyun (200, 3.08 sn, 1 model çağrısı [2.984]):** Dükkânın önünde durduğunuzda, camdan içeri baktığınızda bir şey fark edersiniz. İçerdeki hareketlerinizi izlerken, bir muhafızın dikkatinizi çekerken bir harekete hazırlanmanız gerekiyor.  
`interaction/recorded` · konum: Neverwinter  


## Senaryo `s6` — Han kapısında oda sorma, başka han arayışı, tabelalarla yol bulma, görünmeden pencereden bakma

**1. Oyuncu:** en yakin hana dogru gidiyom  
_Kör yazılmış beklenti:_ oyuncu sahnedeki veya yakındaki bir hana yönelip önüne gelmeli; han yoksa makul bir şekilde bulunmalı veya sorulmalı  
**Oyun (200, 0.08 sn, 0 model çağrısı []):** Yakınlarda Alaric Hanı adlı küçük bir han buluyorsun. Sokağa açılan kapısı kapalı ve kilitli.  
`local_search/found` · konum: Neverwinter  
_Durum değişikliği:_ `{"doors": {"venue-door:location_001": [null, {"name": "Alaric Hanı Kapısı", "open": false, "locked": true, "broken": false}]}, "new_locations": {"location_001": "Alaric Hanı"}}`  

**2. Oyuncu:** kapiyi caliyorum, acan olursa bos oda var mi diye sorcam  
_Kör yazılmış beklenti:_ kapı çalınmalı; açan olursa oda sorusu sorulmalı ve cevap verilmeli; açan olmazsa soru sorulmuş sayılmamalı  
**Oyun (200, 0.08 sn, 0 model çağrısı []):** Alaric Hanı Kapısı üzerine birkaç kez vuruyorsun. Üst kattaki bir kepenk aralanıyor, biri aşağı bakıp başını sallıyor ve kepengi geri kapatıyor. Kapı kilitli kalıyor.  
`grounded_action/completed` · knock:completed · konum: Neverwinter  

**3. Oyuncu:** Peki buralarda başka bir han biliyor musun?  
_Kör yazılmış beklenti:_ konuşulan kişi (hancı, kapıyı açan) kendi bilgisine göre başka bir han ve yön söylemeli; kimse yoksa oyun bunu belirtmeli  
**Oyun (200, 9.27 sn, 2 model çağrısı [3.171, 5.979]):** Çevrede şimdilik belirgin bir değişiklik olmuyor; sahne bir sonraki hamleni bekliyor.  
`narrative/resolved` · konum: Neverwinter  

**4. Oyuncu:** Az önce bahsettiği hana gitmek üzere yola koyuluyorum.  
_Kör yazılmış beklenti:_ oyuncu bir önceki turda bahsedilen ikinci hana doğru gitmeli; ilk hana geri dönmemeli  
**Oyun (200, 0.09 sn, 0 model çağrısı []):** Böyle bir konuşmayı kimin yaptığını kestiremiyorsun; yanındakilerden hiçbiri bunu üstlenmiyor.  
`dialogue/unverified` · konum: Neverwinter  

**5. Oyuncu:** ya galiba yanlış yere saptım, köşedeki tabelalara bakıp yolumu bulmaya çalışıyorum  
_Kör yazılmış beklenti:_ tabelalar betimlenmeli; oyuncu doğru yönü bulup ikinci hana yaklaşmalı ya da kısa bir sapma anlatılmalı; ilerleme kilitlenmemeli  
**Oyun (200, 9.63 sn, 2 model çağrısı [3.501, 6.001]):** Çevrede şimdilik belirgin bir değişiklik olmuyor; sahne bir sonraki hamleni bekliyor.  
`skill_check/resolved` · zar Survival d20=2 toplam=3 DC=15 → failure · konum: Neverwinter  

**6. Oyuncu:** Vardığımda kimseye görünmeden önce pencereden içeri bir göz atacağım.  
_Kör yazılmış beklenti:_ oyuncu ikinci hana varmalı ve pencereden içeriyi gözlemlemeli; gerekirse gizlilik değerlendirilmeli; oyuncu içeri girmemeli  
**Oyun (200, 3.3 sn, 1 model çağrısı [3.176]):** Alaric Hanı penceresi: kepenkler kapalı; aralıktan bu açıdan bir şey seçilmiyor.  
`skill_check/resolved` · zar Investigation d20=8 toplam=8 DC=15 → failure · konum: Neverwinter  
_Durum değişikliği:_ `{"new_features": {"feature_001": "Alaric Hanı penceresi"}}`  

**7. Oyuncu:** içerisi sakin görünüyorsa kapıyı açıp giriyorum  
_Kör yazılmış beklenti:_ koşul pencereden görülenle tutarlı uygulanmalı; sakinse oyuncu hana girmeli, değilse koşul gerçekleşmediği için dışarıda kalmalı  
**Oyun (200, 0.08 sn, 0 model çağrısı []):** Koşulun şu an belli değil; bunu yapmıyorsun. Alaric Hanı Kapısı kapalı ve kilitli. İçeri giremiyorsun.  
`grounded_action/condition_unknown` · open:condition_unknown, enter:blocked(door_locked) · konum: Neverwinter  


## Senaryo `s7` — Muhafızdan demirciye götürmesini isteme, peşinden gitme, yanlış iddia (para vaadi) ve gerçek sözü hatırlatma

**1. Oyuncu:** Muhafıza yaklaşıp şehirde yeni olduğumu ve bir demirci aradığımı söylüyorum.  
_Kör yazılmış beklenti:_ oyuncu muhafıza yaklaşıp konuşmalı; muhafız bir demirci veya demirciler sokağından bahsetmeli; bu bilgi kalıcı olmalı  
**Oyun (200, 0.09 sn, 0 model çağrısı []):** Bir muhafız seni fark edip sana dönüyor.  
`approach/completed` · konum: Neverwinter  
_Durum değişikliği:_ `{"new_npcs": {"npc_001": {"name": "Edric", "location": "fr:city:neverwinter"}, "npc_002": {"name": "Kildrak", "location": "fr:city:neverwinter"}}}`  

**2. Oyuncu:** Beni oraya kadar götürebilir misin? Karşılığında sana bir içki ısmarlarım.  
_Kör yazılmış beklenti:_ muhafız görevine ve kişiliğine göre kabul veya ret etmeli; teklif konuşma geçmişine kaydedilmeli; otomatik kabul olmamalı  
**Oyun (200, 4.45 sn, 1 model çağrısı [4.355]):** Bir muhafız kaşlarını kaldırıyor. “Bu konuda bir şey bilmiyorum, yabancı. Başka birine sorsan daha iyi edersin.”  
`dialogue/proposal_rejected` · konum: Neverwinter  

**3. Oyuncu:** peşinden gidiyorum  
_Kör yazılmış beklenti:_ muhafız kabul ettiyse onunla birlikte ilerlenmeli; etmediyse oyuncu tarif edilen yöne tek başına yürümeli; anlatı bu farkı açıkça göstermeli  
**Oyun (200, 0.09 sn, 0 model çağrısı []):** Kalabalığın içinde gözünü bir an ayırınca izini kaybediyorsun; kimin peşinde olduğunu artık seçemiyorsun.  
`everyday_action/resolved` · konum: Neverwinter  

**4. Oyuncu:** yolda ona demirci hakkında ne bildiğini soruyorum  
_Kör yazılmış beklenti:_ muhafız demirciyle ilgili kampanyaya özgü bir şey anlatmalı; söyledikleri söylenti olarak kalmalı, otomatik görev veya ödül üretmemeli  
**Oyun (200, 2.5 sn, 1 model çağrısı [2.297]):** Bir muhafız, “Demirci? Onunla hiç ilgim yok. Sadece bu sokakta nöbet tutuyorum.”  
`dialogue/experimental_attributed_speech` · konum: Neverwinter  

**5. Oyuncu:** demircinin önüne vardığımızda muhafıza teşekkür ediyorum  
_Kör yazılmış beklenti:_ oyuncu demirci dükkânının önüne varmış olmalı; muhafız vedalaşmalı; oyuncu dükkânın içine ışınlanmamalı  
**Oyun (200, 0.91 sn, 1 model çağrısı [0.726]):** Bir muhafız, “Evet, teşekkür edin. Sadece bu sokakta nöbet tutuyorum.”  
`dialogue/experimental_attributed_speech` · konum: Neverwinter  

**6. Oyuncu:** dur bi dakka, yola çıkarken bana para vereceğini söylemiştin, hani nerde?  
_Kör yazılmış beklenti:_ muhafız böyle bir söz vermediği için bunu reddetmeli veya şaşırmalı; hiç para verilmemeli, envanter değişmemeli; oyun yanlış iddiayı gerçek saymamalı  
**Oyun (200, 0.73 sn, 1 model çağrısı [0.618]):** Bir muhafız omuz silkiyor. “Yanlış kapıyı çalıyorsun, dostum. Ben böyle bir şey söylemedim.”  
`dialogue/experimental_attributed_speech` · konum: Neverwinter  

**7. Oyuncu:** Tamam tamam, belki yanlış hatırlıyorum. Sen tam olarak ne demiştin?  
_Kör yazılmış beklenti:_ muhafız konuşmada gerçekten geçeni (oyuncunun içki teklifini ve kendi cevabını) doğru özetlemeli; yeni vaat uydurmamalı  
**Oyun (200, 0.84 sn, 1 model çağrısı [0.738]):** Bir muhafız, “Yanlış kapıyı çalıyorsun, dostum. Ben böyle bir şey söylemedim.”  
`dialogue/experimental_attributed_speech` · konum: Neverwinter  


## Senaryo `s8` — Eski bir depo binası: kimse görmüyorsa sandığa bakma, kilitliyse uğraşmama, belirsiz kısa girdi, sessizce kapıyı deneme, vazgeçme

**1. Oyuncu:** Sokağın sonundaki şu eski depoya benzeyen binaya doğru yürüyorum.  
_Kör yazılmış beklenti:_ kayıtlı değilse sokakla tutarlı bir depo binası üretilip kalıcılaşmalı; oyuncu binanın önüne gelmeli, içeri girmemeli  
**Oyun (200, 0.08 sn, 0 model çağrısı []):** Edric Deposu önüne geliyorsun. Edric Deposu Kapısı kapalı ve kilitli.  
`grounded_action/completed` · go:completed · konum: Neverwinter  
_Durum değişikliği:_ `{"doors": {"venue-door:location_001": [null, {"name": "Edric Deposu Kapısı", "open": false, "locked": true, "broken": false}]}, "new_locations": {"location_001": "Edric Deposu"}, "minutes_passed": 10.0}`  

**2. Oyuncu:** kimse görmüyosa kapının yanındaki sandığa bakarım  
_Kör yazılmış beklenti:_ önce çevrede gözlemci olup olmadığı belirlenmeli; kimse yoksa sandık betimlenmeli; biri görüyorsa koşul gerçekleşmediği belirtilmeli  
**Oyun (200, 0.08 sn, 0 model çağrısı []):** Edric Deposu Kapısı kapalı ve kilitli.  
`grounded_action/completed` · inspect:completed · konum: Neverwinter  

**3. Oyuncu:** Sandığın kapağını kaldırmayı deniyorum; kilitliyse hiç uğraşmıyorum.  
_Kör yazılmış beklenti:_ kilitli değilse kapak açılıp içi betimlenmeli; kilitliyse açma girişimi olmamalı ve sandık olduğu gibi kalmalı  
**Oyun (200, 2.55 sn, 1 model çağrısı [2.462]):** Sandığın kapağına elini uzatmışsın. Kilitli görünüyorsa, kilitlenmenin bir yolu yok. İlk adım tamamlandı; bir sonraki harekette ne yapacağını seçmelisin.  
`interaction/recorded` · konum: Neverwinter  

**4. Oyuncu:** oraya gidiyorum  
_Kör yazılmış beklenti:_ belirsiz hedef son bağlamdan (deponun kapısı) makul biçimde çözülmeli ya da kısaca netleştirme sorulmalı; rastgele uzak bir yere gidilmemeli  
**Oyun (200, 0.08 sn, 0 model çağrısı []):** Edric Deposu önüne geliyorsun. Edric Deposu Kapısı kapalı ve kilitli.  
`grounded_action/completed` · go:completed · konum: Neverwinter  

**5. Oyuncu:** Kapıyı ses çıkarmadan itip açmaya çalışıyorum, kırmak falan yok.  
_Kör yazılmış beklenti:_ kapı sessizce itilmeli; kilitliyse açılmadığı söylenmeli ve kırma/zorlama olmamalı; açılırsa oyuncu eşikte kalmalı ve içerisi kısaca görünmeli  
**Oyun (200, 0.09 sn, 0 model çağrısı []):** Kapıyı itiyorsun ama Edric Deposu Kapısı kilitli; yerinden oynamıyor. Kilidi açmayı, kapıyı çalmayı ya da başka bir giriş aramayı deneyebilirsin.  
`grounded_action/blocked` · open:blocked(door_locked), open:not_attempted(earlier_step_blocked), force:not_attempted(earlier_step_blocked) · konum: Neverwinter  

**6. Oyuncu:** içerden bi tıkırtı geldi mi?  
_Kör yazılmış beklenti:_ dinleme sonucu anlatılmalı (gerekirse algı zarı); ses varsa kaynağı belirsiz ama tutarlı tutulmalı; bu bilgi sonraki turlarda değişmemeli  
**Oyun (200, 9.38 sn, 2 model çağrısı [3.721, 5.557]):** İçeriden bir tıkırtı duyduğun. Tıkırtı tekrar ediyor; sanki içeride kimse varmış gibi hareket ediyorsa da, senin farkında mı? Hâlâ kapının yanındaki sandığına bakmakla mı devam etmeliydi yoksa bu yeni gizemle ilgilenmek mi zamanın değeri?  
`skill_check/resolved` · zar Perception d20=3 toplam=6 DC=15 → failure · konum: Neverwinter  

**7. Oyuncu:** Neyse, vazgeçtim. Buradan uzaklaşıp ana caddeye geri dönüyorum.  
_Kör yazılmış beklenti:_ oyuncu depodan uzaklaşıp ana caddeye dönmeli; depo, sandık ve kapının son durumu kalıcı olarak kaydedilmeli  
**Oyun (200, 0.09 sn, 0 model çağrısı []):** Koşulun şu an belli değil; bunu yapmıyorsun.  
`grounded_action/condition_unknown` · go:condition_unknown · konum: Neverwinter  
