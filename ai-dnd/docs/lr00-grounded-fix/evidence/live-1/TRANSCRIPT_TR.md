# Canlı oynayış — LR00 grounded (0a41ad3 · birinci kör set (ilk kez açıldı) + sahibin satırları), qwen3:8b, NPC konuşması açık

- Tur: 67; HTTP hata: 0; grounded_action sahibi: 15
- Süre (sn): medyan 1.16, ortalama 2.50, en uzun 13.87
- 0 model çağrılı tur: 29 adet, medyan 0.09 sn, en uzun 0.29 sn
- 1 model çağrılı tur: 24 adet, medyan 2.33 sn, en uzun 13.87 sn
- 2 model çağrılı tur: 14 adet, medyan 6.75 sn, en uzun 8.69 sn


## Senaryo `s1` — Muhafızdan yol sorup tarifi izlemek, han tabelası, koşullu kapı etkileşimi, NPC sözünü doğru hatırlatma

**1. Oyuncu:** Affedersiniz muhafız bey, buralarda geceyi geçirebileceğim düzgün bir han var mı?  
_Kör yazılmış beklenti:_ muhafız mevcut dünyaya uygun bir han ve kabaca yönünü tarif etmeli; tarif edilen yer kalıcılaşmalı ve sonraki turlarda aynı kalmalı  
**Oyun (200, 0.29 sn, 0 model çağrısı []):** Yakınlarda Lysa Hanı adlı küçük bir han buluyorsun. Sokağa açılan kapısı kapalı ve kilitli.  
`local_search/found` · konum: Neverwinter  
_Durum değişikliği:_ `{"doors": {"venue-door:location_001": [null, {"name": "Lysa Hanı Kapısı", "open": false, "locked": true, "broken": false}]}, "new_locations": {"location_001": "Lysa Hanı"}}`  

**2. Oyuncu:** tamam, onun dediği yere doğru yürüyorum  
_Kör yazılmış beklenti:_ oyuncu muhafızın tarif ettiği hana doğru ilerlemeli ve kapısının önüne gelmeli; başka bir hana gitmemeli, içeri ışınlanmamalı  
**Oyun (200, 0.15 sn, 0 model çağrısı []):** Kime ya da neye yöneldiğini seçemedim (yakınındakiler: Yakındaki kişi, Bir muhafız; çevrede: Lysa Hanı Kapısı, Lysa Hanı). Hangisini kastediyorsun?  
`approach/clarification` · konum: Neverwinter  
_Durum değişikliği:_ `{"new_npcs": {"npc_001": {"name": "Boddynock", "location": "fr:city:neverwinter"}, "npc_002": {"name": "Veyra", "location": "fr:city:neverwinter"}}}`  

**3. Oyuncu:** Kapının önüne gelince başımı kaldırıp tabelaya bir göz atıyorum.  
_Kör yazılmış beklenti:_ tabela betimlenmeli; hanın adı/görünümü muhafızın tarifiyle çelişmemeli; oyuncu hâlâ dışarıda olmalı  
**Oyun (200, 13.87 sn, 1 model çağrısı [13.693]):** Lysa Hanı Kapısı kilitli. Kilit sağlam ve yerinde; zorlandığına dair bir iz görmüyorsun.  
`explore/resolved` · konum: Neverwinter  

**4. Oyuncu:** kapı  
_Kör yazılmış beklenti:_ kısa girdi kapının durumu (açık, aralık, kapalı) ve görünümü olarak yorumlanmalı ya da ne yapmak istediği kısaca sorulmalı; rastgele bir eylem yapılmamalı  
**Oyun (200, 2.44 sn, 1 model çağrısı [2.329]):** Bulunduğun yer: Neverwinter.  
`query/resolved` · konum: Neverwinter  

**5. Oyuncu:** Eğer açıksa içeri giriyorum, kapalıysa birkaç kez tıklatırım.  
_Kör yazılmış beklenti:_ kapının gerçek durumuna göre yalnızca uygun dal uygulanmalı; kapalıysa çalınmalı ve içeriden tepki gelmeli, açıksa oyuncu han salonuna girmeli  
**Oyun (200, 1.88 sn, 1 model çağrısı [1.761]):** Koşulun gerçekleşmiyor; bunu yapmıyorsun. Koşulun şu an belli değil; bunu yapmıyorsun.  
`grounded_action/condition_unmet` · enter:condition_unmet, knock:condition_unknown · konum: Neverwinter  

**6. Oyuncu:** içerdeki hancıya beni kapıdaki muhafızın yolladığını söylüyorum  
_Kör yazılmış beklenti:_ hancı bunu muhafızla tanışıklık olarak ele alabilir ama otomatik bir indirim veya ayrıcalık doğmamalı; konuşma bağlamı korunmalı  
**Oyun (200, 6.06 sn, 1 model çağrısı [5.85]):** Bir muhafız kaşlarını kaldırıyor. “Bu konuda bir şey bilmiyorum, yabancı. Başka birine sorsan daha iyi edersin.”  
`dialogue/proposal_rejected` · konum: Neverwinter  

**7. Oyuncu:** Muhafız bu hanı tarif ederken tam olarak ne demişti, hatırlıyor muyum?  
_Kör yazılmış beklenti:_ oyun muhafızın ilk turda gerçekten söylediğini özetlemeli; yeni bilgi eklememeli, yanlış aktarmamalı  
**Oyun (200, 1.4 sn, 1 model çağrısı [1.287]):** Bir muhafız omuz silkiyor. “Yanlış kapıyı çalıyorsun, dostum. Ben böyle bir şey söylemedim.”  
`dialogue/experimental_attributed_speech` · konum: Neverwinter  


## Senaryo `s2` — Kayıtlı olmayabilecek arka sokak, fıçılar ve pencere; bileşik ve koşullu cümleler, saklanma, kısa devam girdisi

**1. Oyuncu:** etrafa bi bakıyorum  
_Kör yazılmış beklenti:_ bulunulan sokak betimlenmeli; oyuncunun gidebileceği yerler (binalar, insanlar, ara sokaklar) doğal biçimde sezdirilmeli  
**Oyun (200, 7.99 sn, 2 model çağrısı [2.499, 5.296]):** Neverwinter çevresine göz gezdiriyorsun; belirgin bir hareket seçilmiyor.  
`explore/resolved` · konum: Neverwinter  

**2. Oyuncu:** Önce etrafa göz gezdirip kimsenin dikkatini çekmeden şu dar arka sokağa sapıyorum.  
_Kör yazılmış beklenti:_ iki eylem sırayla uygulanmalı; arka sokak daha önce kayıtlı değilse bile şehirle tutarlı biçimde üretilip kalıcılaşmalı; oyuncu arka sokağa geçmeli  
**Oyun (200, 7.59 sn, 2 model çağrısı [3.241, 4.232]):** Neverwinter çevresine göz gezdiriyorsun; belirgin bir hareket seçilmiyor.  
`explore/resolved` · konum: Neverwinter  

**3. Oyuncu:** fıçıların yanına gidip içlerinde bişey var mı diye bakıyorum  
_Kör yazılmış beklenti:_ fıçılar sahnede yoksa makul biçimde eklenebilir veya bulunmadığı söylenmeli; varsa içerikleri betimlenmeli; bulunan bir şey otomatik değerli ganimete dönüşmemeli  
**Oyun (200, 0.08 sn, 0 model çağrısı []):** Fıçılar yanına geliyorsun. Üst üste konmuş, çemberleri paslı fıçılar. Üst üste konmuş, çemberleri paslı fıçılar.  
`grounded_action/completed` · go:completed, inspect:completed · konum: Neverwinter  
_Durum değişikliği:_ `{"new_features": {"feature_001": "Fıçılar"}}`  

**4. Oyuncu:** biri gelirse fıçıların arkasına saklanırım, şimdilik sessizce bekliyorum  
_Kör yazılmış beklenti:_ oyuncu beklemeli; biri gelirse saklanma koşulu uygulanmalı (gerekirse gizlilik zarı); kimse gelmezse saklanma gerçekleşmiş sayılmamalı  
**Oyun (200, 0.09 sn, 0 model çağrısı []):** Yakından geçenlerin ayak sesleri seyrelip yeniden çoğalıyor.  
`wait/completed` · konum: Neverwinter  
_Durum değişikliği:_ `{"new_npcs": {"npc_001": {"name": "Kallista", "location": "fr:city:neverwinter"}, "npc_002": {"name": "Varis", "location": "fr:city:neverwinter"}}}`  

**5. Oyuncu:** yukardaki pencereye bakıyorum, açık mı acaba  
_Kör yazılmış beklenti:_ pencere betimlenmeli; açık/kapalı/kepenkli olduğu net söylenmeli; oyuncu yerinden kıpırdamamalı  
**Oyun (200, 7.84 sn, 2 model çağrısı [3.2, 4.527]):** Pencerenin kenarına yaklaşarak, dışarıya baktığında ne büyük bir çatı ya da kemer olduğu fark ediyorsun. Pencerelerin alt kısmı paslı ve tozlanmıştı; içeriye girmek için zorluk çekilebilir gibi görünüyor. Dışarıda ise yine aynı sessizlik devam ediyor—yakındaki kişiyle muhafızın arasında hiçbir hareket yok. Sanki her şey beklemekte. Ama bu pencereyi açmak, senin dikkatinin başka bir yöne kaymasına neden olabilir mi? Yani, eğer dışarıdaki kimse sana bakıyor olsaydı, onlar da fark etmeyebilirdi.  
`explore/resolved` · konum: Neverwinter  

**6. Oyuncu:** Pencereye tırmanmayacağım, sadece altına gidip içeriden ses geliyor mu diye dinliyorum.  
_Kör yazılmış beklenti:_ olumsuzluk dikkate alınmalı, tırmanma olmamalı; oyuncu pencerenin altına gidip dinlemeli; duyulanlar veya sessizlik betimlenmeli (gerekirse algı zarı)  
**Oyun (200, 6.45 sn, 2 model çağrısı [3.606, 2.74]):** Bu konuda duyduğun hiçbir söz sağlam görünmüyor; doğrusunu öğrenmek için biraz daha dinlemen gerekecek.  
`interaction/recorded` · konum: Neverwinter  

**7. Oyuncu:** devam  
_Kör yazılmış beklenti:_ son eylemin doğal devamı olarak kısa süre geçmeli veya sahne ilerlemeli; oyuncu adına büyük bir karar (içeri girme vb.) verilmemeli  
**Oyun (200, 5.24 sn, 2 model çağrısı [2.295, 2.851]):** Devam etmek istiyorsan, sıradaki adım ne olacak?  
`unknown/resolved` · konum: Neverwinter  


## Senaryo `s3` — Kilitli dükkân kapısı: dinleme, mandal, kilidi inceleme, zorlamamaya karar verme, alternatif giriş arama

**1. Oyuncu:** Şu kapalı dükkânın kapısına yaklaşıp kulak veriyorum, ses yoksa kilide bakıyorum.  
_Kör yazılmış beklenti:_ oyuncu kapıya gelmeli, dinlemeli; ses yoksa kilit betimlenmeli, ses varsa koşul nedeniyle kilide bakılmamalı ve ses anlatılmalı  
**Oyun (200, 0.11 sn, 0 model çağrısı []):** Birkaç sokak ötede daha önce görmediğin bir yer çıkıyor karşına. Adsız yer önüne geliyorsun. Adsız yer kapısına kulak veriyorsun. İçeriden tabak çanak tıngırtısı ve alçak sesler geliyor. Koşulun şu an belli değil; bunu yapmıyorsun.  
`grounded_action/partial` · approach:completed, listen:completed, inspect:condition_unknown · konum: Neverwinter  
_Durum değişikliği:_ `{"new_locations": {"location_001": "Adsız yer"}, "minutes_passed": 10.0}`  

**2. Oyuncu:** mandalı yavaşça kaldırmayı deniyorum  
_Kör yazılmış beklenti:_ mandal denenmeli; kilitliyse kapının açılmadığı söylenmeli; kapı açılmadıysa oyuncu içeri girmemeli  
**Oyun (200, 2.89 sn, 1 model çağrısı [2.796]):** Kime ya da neye yöneldiğini seçemedim (çevrede: Adsız yer). Hangisini kastediyorsun?  
`interact/unresolved` · konum: Neverwinter  

**3. Oyuncu:** kilit nasıl bi kilit, açılabilir gibi mi  
_Kör yazılmış beklenti:_ kilidin türü ve kabaca zorluğu betimlenmeli; zar atılmadan kilit açılmış sayılmamalı  
**Oyun (200, 6.37 sn, 2 model çağrısı [2.547, 3.722]):** Burada açıp kapatabileceğin bir kapı görünmüyor.  
`world_interaction/resolved` · konum: Neverwinter  

**4. Oyuncu:** Zorlamayacağım. Kırmadan açmanın kolay bir yolu yoksa olduğu gibi bırakıyorum.  
_Kör yazılmış beklenti:_ kapı kırılmamalı, zorlanmamalı; durum değişmemeli; oyun oyuncuyu suçlu durumuna sokmamalı  
**Oyun (200, 5.06 sn, 2 model çağrısı [2.979, 1.987]):** Karanlıkta bir ışık yanar ve karanlıkta bir ışık söner. Yeni bir şey yoktur. Yeni bir şey olmaz. Yeni bir şey olmaya başlar.  
`interaction/recorded` · konum: Neverwinter  

**5. Oyuncu:** Binanın etrafında dolaşıp başka bir giriş arıyorum.  
_Kör yazılmış beklenti:_ oyuncu binanın çevresini dolaşmalı; arka kapı, avlu kapısı vb. makul bir seçenek bulunabilir veya bulunamadığı söylenmeli; bulunanlar kalıcılaşmalı  
**Oyun (200, 0.09 sn, 0 model çağrısı []):** Sokak sokak dolaşıyorsun. Yolun seni Iman Demirhanesi önüne çıkarıyor. Iman Demirhanesi önüne geliyorsun. Sıcak, kara duvarlı bir atölye; kapısı sokağa açık duruyor. Iman Demirhanesi çevresini dolaşıyorsun ve Iman Demirhanesi bodrum kapağı buluyorsun; aralık.  
`grounded_action/completed` · wander:completed, search:completed · zar Investigation d20=17 toplam=17 DC=12 → success · konum: Neverwinter  
_Durum değişikliği:_ `{"new_locations": {"location_002": "Iman Demirhanesi"}, "new_features": {"feature_001": "Iman Demirhanesi bodrum kapağı"}, "minutes_passed": 30.0}`  

**6. Oyuncu:** arka tarafta kapı varsa ona gidip tokmakla bi çalıyorum  
_Kör yazılmış beklenti:_ arka kapı varsa oyuncu oraya gidip tokmakla çalmalı ve tepki gelmeli; yoksa olmadığı belirtilmeli, kapı uydurulup hemen açılmamalı  
**Oyun (200, 3.32 sn, 1 model çağrısı [3.171]):** Kime ya da neye yöneldiğini seçemedim (çevrede: Adsız yer, Iman Demirhanesi, Iman Demirhanesi bodrum kapağı). Hangisini kastediyorsun?  
`interact/unresolved` · konum: Neverwinter  

**7. Oyuncu:** Kimse cevap vermezse yüksek sesle seslenirim: 'Kimse yok mu?'  
_Kör yazılmış beklenti:_ önceki çalmaya cevap gelip gelmediğine göre seslenme uygulanmalı; içeriden veya komşulardan makul bir tepki ya da sessizlik anlatılmalı  
**Oyun (200, 0.09 sn, 0 model çağrısı []):** Bu konuda duyduğun hiçbir söz sağlam görünmüyor; doğrusunu öğrenmek için biraz daha dinlemen gerekecek.  
`dialogue/unverified` · konum: Neverwinter  


## Senaryo `s4` — Yazım hatalı ve gündelik dille yaşlı bir NPC'den yol sorma, eşlik isteme, tarifi hatırlatma, tapınak kapısı

**1. Oyuncu:** su yasli kadinin yanina gidiyom  
_Kör yazılmış beklenti:_ Türkçe karakter eksikliğine rağmen oyuncu sahnedeki yaşlı kadına yaklaşmalı; sahnede yoksa makul biçimde belirtilmeli veya yakındaki birine bağlanmalı  
**Oyun (200, 0.09 sn, 0 model çağrısı []):** Kime ya da neye yöneldiğini seçemedim (yakınındakiler: Yakındaki kişi, Bir muhafız). Hangisini kastediyorsun?  
`approach/clarification` · konum: Neverwinter  
_Durum değişikliği:_ `{"new_npcs": {"npc_001": {"name": "Merla", "location": "fr:city:neverwinter"}, "npc_002": {"name": "Eldeth", "location": "fr:city:neverwinter"}}}`  

**2. Oyuncu:** teyze kolay gelsin, tapinak ne tarafta biliyon mu  
_Kör yazılmış beklenti:_ kadın kişiliğine uygun bir dille tapınağın yönünü tarif etmeli; tarif kalıcı olmalı ve sonraki turlarla tutarlı kalmalı  
**Oyun (200, 6.62 sn, 2 model çağrısı [3.197, 3.318]):** Bu konuda duyduğun hiçbir söz sağlam görünmüyor; doğrusunu öğrenmek için biraz daha dinlemen gerekecek.  
`dialogue/resolved` · konum: Neverwinter  

**3. Oyuncu:** beni oraya goturur musun yolu hic bilmiyorum  
_Kör yazılmış beklenti:_ kadın kendi amacına ve durumuna göre kabul veya ret etmeli; otomatik kabul etmemeli; kabul ederse birlikte yola çıkılmalı  
**Oyun (200, 0.09 sn, 0 model çağrısı []):** Oturabileceğin uygun bir yer göremiyorsun.  
`sit/unresolved` · konum: Neverwinter  

**4. Oyuncu:** onunla beraber yuruyorum, yolda nereli oldugunu soruyorum  
_Kör yazılmış beklenti:_ eşlik ediyorsa birlikte ilerlenmeli ve kadın kendi geçmişinden kampanyaya özgü, tutarlı bir şey anlatmalı; reddettiyse oyuncu tek başına tarifi izlemeli  
**Oyun (200, 1.6 sn, 1 model çağrısı [1.514]):** Hangisini kastediyorsun: Yakındaki kişi ya da Bir muhafız?  
`grounded_action/clarification` · konum: Neverwinter  

**5. Oyuncu:** az once nasil tarif etmistin bi daha soyler misin, karistirdim  
_Kör yazılmış beklenti:_ kadın ilk tarifi aynı özüyle tekrar etmeli; yeni ve çelişen bir yol uydurmamalı  
**Oyun (200, 6.87 sn, 2 model çağrısı [2.635, 4.119]):** Bir yük arabasının tekeri taşların arasına sıkışmış; sürücüsü çevreden yardım ister gibi bakınır. Yol kenarında duran kişi ve kapı yakınında nöbet tutan muhafızlar da aynı noktada. Sanki herkesin dikkati o araba üzerindeyse gibidir. Kılıç çantanda, macera çantası elinde. Bu an için başka bir şey yoktur, sadece yolun sonuna kadar gitmek ve sorulara cevap bulmak.  
`query/resolved` · konum: Neverwinter  

**6. Oyuncu:** tapinaga varinca kapisi acik mi diye bakiyorum  
_Kör yazılmış beklenti:_ oyuncu tapınağın önüne varmalı; kapının durumu söylenmeli; oyuncu içeri ışınlanmamalı  
**Oyun (200, 0.09 sn, 0 model çağrısı []):** Birkaç sokak ötede daha önce görmediğin bir yer çıkıyor karşına. Quarion Tapınağı karşına çıkıyor ve içeri adım atıyorsun. Yüksek pencereli, taş zeminli küçük bir mabet. Üstünde erimiş mum kalıntıları olan, basit taş bir sunak. Bir rahip burada. Sunaktaki mumları tek tek yeniliyor. Bağış kutusunun kilidinde taze çizikler var. Neye bakmak istediğini seçemedim. Kime ya da neye yöneldiğini seçemedim (yakınındakiler: Bir rahip; çevrede: Mumlu sunak). Hangisini kastediyorsun?  
`grounded_action/partial` · go:completed, inspect:blocked(no_target) · konum: Quarion Tapınağı  
_Durum değişikliği:_ `{"location": ["Neverwinter", "Quarion Tapınağı"], "new_locations": {"location_001": "Quarion Tapınağı"}, "new_features": {"feature_001": "Mumlu sunak"}, "new_npcs": {"npc_003": {"name": "Orin", "location": "location_001"}}, "minutes_passed": 10.0}`  

**7. Oyuncu:** teyzeye tesekkur edip iceri giriyorum  
_Kör yazılmış beklenti:_ kadına teşekkür edilmeli; kapı açıksa oyuncu tapınağa girmeli ve iç mekân betimlenmeli; kapalıysa girişin yapılamadığı söylenmeli  
**Oyun (200, 2.98 sn, 1 model çağrısı [2.863]):** Kime ya da neye yöneldiğini seçemedim (yakınındakiler: Bir rahip; çevrede: Mumlu sunak). Hangisini kastediyorsun?  
`interact/unresolved` · konum: Quarion Tapınağı  


## Senaryo `s5` — Kayıtlı olmayabilecek kuyu/çeşmeyi bulma ve inceleme, oradaki birine açık bir yer sorma, tarifi izleyip içeri girmeden bakma

**1. Oyuncu:** Meydanda bir kuyu ya da çeşme var mı? Varsa yanına gidiyorum.  
_Kör yazılmış beklenti:_ kayıtlı değilse şehir meydanına uygun bir kuyu/çeşme üretilip kalıcılaşabilir ya da olmadığı söylenmeli; varsa oyuncu yanına gitmeli  
**Oyun (200, 0.09 sn, 0 model çağrısı []):** Kime ya da neye yöneldiğini seçemedim (yakınındakiler: Yakındaki kişi, Bir muhafız). Hangisini kastediyorsun?  
`approach/clarification` · konum: Neverwinter  
_Durum değişikliği:_ `{"new_npcs": {"npc_001": {"name": "Merla", "location": "fr:city:neverwinter"}, "npc_002": {"name": "Zelda", "location": "fr:city:neverwinter"}}}`  

**2. Oyuncu:** kuyunun içine eğilip aşağı bakıyorum  
_Kör yazılmış beklenti:_ kuyunun içi betimlenmeli (karanlık, su seviyesi, kova ipi vb.); oyuncu düşmemeli, kuyuya inmemeli  
**Oyun (200, 6.45 sn, 2 model çağrısı [3.001, 3.351]):** İncelemen sonuç vermedi; bu bakışla yeni bir ayrıntı seçilmiyor.  
`skill_check/resolved` · zar Perception d20=7 toplam=10 DC=15 → failure · konum: Neverwinter  

**3. Oyuncu:** Yerden ufak bir taş alıp kuyuya bırakıyorum, ne kadar derin diye dinliyorum.  
_Kör yazılmış beklenti:_ taşın suya ya da dibe çarpma sesi ve tahmini derinlik anlatılmalı; bu ayrıntı kalıcı olmalı  
**Oyun (200, 2.43 sn, 1 model çağrısı [2.335]):** İlk adımın: Yerden ufak bir taş alıp kuyuya bırakıyorum. Bunu denemek için hamleni söyle; diğer adımlar bekleyebilir.  
`interaction/recorded` · konum: Neverwinter  

**4. Oyuncu:** çeşmenin başında kimse var mı  
_Kör yazılmış beklenti:_ çevredeki kişiler (su dolduran biri, çocuklar vb.) betimlenmeli veya kimsenin olmadığı söylenmeli; her kampanyada aynı tip NPC tekrar edilmemeli  
**Oyun (200, 7.72 sn, 2 model çağrısı [2.791, 4.827]):** Bu konuda duyduğun hiçbir söz sağlam görünmüyor; doğrusunu öğrenmek için biraz daha dinlemen gerekecek.  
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
**Oyun (200, 1.88 sn, 1 model çağrısı [1.79]):** İlk adımın: oraya varınca dükkânın önünde durup camdan içeri bakıyorum. Bunu denemek için hamleni söyle; diğer adımlar bekleyebilir.  
`interaction/recorded` · konum: Neverwinter  


## Senaryo `s6` — Han kapısında oda sorma, başka han arayışı, tabelalarla yol bulma, görünmeden pencereden bakma

**1. Oyuncu:** en yakin hana dogru gidiyom  
_Kör yazılmış beklenti:_ oyuncu sahnedeki veya yakındaki bir hana yönelip önüne gelmeli; han yoksa makul bir şekilde bulunmalı veya sorulmalı  
**Oyun (200, 0.08 sn, 0 model çağrısı []):** Yakınlarda Berrin Hanı adlı küçük bir han buluyorsun. Sokağa açılan kapısı kapalı ve kilitli.  
`local_search/found` · konum: Neverwinter  
_Durum değişikliği:_ `{"doors": {"venue-door:location_001": [null, {"name": "Berrin Hanı Kapısı", "open": false, "locked": true, "broken": false}]}, "new_locations": {"location_001": "Berrin Hanı"}}`  

**2. Oyuncu:** kapiyi caliyorum, acan olursa bos oda var mi diye sorcam  
_Kör yazılmış beklenti:_ kapı çalınmalı; açan olursa oda sorusu sorulmalı ve cevap verilmeli; açan olmazsa soru sorulmuş sayılmamalı  
**Oyun (200, 3.36 sn, 1 model çağrısı [3.251]):** Kime ya da neye yöneldiğini seçemedim (çevrede: Berrin Hanı Kapısı, Berrin Hanı). Hangisini kastediyorsun?  
`interact/unresolved` · konum: Neverwinter  

**3. Oyuncu:** Peki buralarda başka bir han biliyor musun?  
_Kör yazılmış beklenti:_ konuşulan kişi (hancı, kapıyı açan) kendi bilgisine göre başka bir han ve yön söylemeli; kimse yoksa oyun bunu belirtmeli  
**Oyun (200, 0.08 sn, 0 model çağrısı []):** Yakınlarda Berrin Hanı adlı küçük bir han buluyorsun. Sokağa açılan kapısı kapalı ve kilitli.  
`local_search/found` · konum: Neverwinter  

**4. Oyuncu:** Az önce bahsettiği hana gitmek üzere yola koyuluyorum.  
_Kör yazılmış beklenti:_ oyuncu bir önceki turda bahsedilen ikinci hana doğru gitmeli; ilk hana geri dönmemeli  
**Oyun (200, 0.09 sn, 0 model çağrısı []):** Böyle bir konuşmayı kimin yaptığını kestiremiyorsun; yanındakilerden hiçbiri bunu üstlenmiyor.  
`dialogue/unverified` · konum: Neverwinter  

**5. Oyuncu:** ya galiba yanlış yere saptım, köşedeki tabelalara bakıp yolumu bulmaya çalışıyorum  
_Kör yazılmış beklenti:_ tabelalar betimlenmeli; oyuncu doğru yönü bulup ikinci hana yaklaşmalı ya da kısa bir sapma anlatılmalı; ilerleme kilitlenmemeli  
**Oyun (200, 8.45 sn, 2 model çağrısı [3.01, 5.31]):** Çevrede şimdilik belirgin bir değişiklik olmuyor; sahne bir sonraki hamleni bekliyor.  
`skill_check/resolved` · zar Survival d20=6 toplam=7 DC=15 → failure · konum: Neverwinter  

**6. Oyuncu:** Vardığımda kimseye görünmeden önce pencereden içeri bir göz atacağım.  
_Kör yazılmış beklenti:_ oyuncu ikinci hana varmalı ve pencereden içeriyi gözlemlemeli; gerekirse gizlilik değerlendirilmeli; oyuncu içeri girmemeli  
**Oyun (200, 2.97 sn, 1 model çağrısı [2.853]):** Berrin Hanı penceresi: kepenkler kapalı; aralıktan bu açıdan bir şey seçilmiyor.  
`skill_check/resolved` · zar Investigation d20=11 toplam=11 DC=15 → failure · konum: Neverwinter  
_Durum değişikliği:_ `{"new_features": {"feature_001": "Berrin Hanı penceresi"}}`  

**7. Oyuncu:** içerisi sakin görünüyorsa kapıyı açıp giriyorum  
_Kör yazılmış beklenti:_ koşul pencereden görülenle tutarlı uygulanmalı; sakinse oyuncu hana girmeli, değilse koşul gerçekleşmediği için dışarıda kalmalı  
**Oyun (200, 2.27 sn, 1 model çağrısı [2.19]):** Koşulun şu an belli değil; bunu yapmıyorsun. Berrin Hanı Kapısı kapalı ve kilitli. İçeri giremiyorsun.  
`grounded_action/condition_unknown` · open:condition_unknown, enter:blocked(door_locked) · konum: Neverwinter  


## Senaryo `s7` — Muhafızdan demirciye götürmesini isteme, peşinden gitme, yanlış iddia (para vaadi) ve gerçek sözü hatırlatma

**1. Oyuncu:** Muhafıza yaklaşıp şehirde yeni olduğumu ve bir demirci aradığımı söylüyorum.  
_Kör yazılmış beklenti:_ oyuncu muhafıza yaklaşıp konuşmalı; muhafız bir demirci veya demirciler sokağından bahsetmeli; bu bilgi kalıcı olmalı  
**Oyun (200, 0.09 sn, 0 model çağrısı []):** Bir muhafız seni fark edip sana dönüyor.  
`approach/completed` · konum: Neverwinter  
_Durum değişikliği:_ `{"new_npcs": {"npc_001": {"name": "Erevan", "location": "fr:city:neverwinter"}, "npc_002": {"name": "Nuri", "location": "fr:city:neverwinter"}}}`  

**2. Oyuncu:** Beni oraya kadar götürebilir misin? Karşılığında sana bir içki ısmarlarım.  
_Kör yazılmış beklenti:_ muhafız görevine ve kişiliğine göre kabul veya ret etmeli; teklif konuşma geçmişine kaydedilmeli; otomatik kabul olmamalı  
**Oyun (200, 3.91 sn, 1 model çağrısı [3.818]):** Bir muhafız kaşlarını kaldırıyor. “Bu konuda bir şey bilmiyorum, yabancı. Başka birine sorsan daha iyi edersin.”  
`dialogue/proposal_rejected` · konum: Neverwinter  

**3. Oyuncu:** peşinden gidiyorum  
_Kör yazılmış beklenti:_ muhafız kabul ettiyse onunla birlikte ilerlenmeli; etmediyse oyuncu tarif edilen yöne tek başına yürümeli; anlatı bu farkı açıkça göstermeli  
**Oyun (200, 0.09 sn, 0 model çağrısı []):** Kalabalığın içinde gözünü bir an ayırınca izini kaybediyorsun; kimin peşinde olduğunu artık seçemiyorsun.  
`everyday_action/resolved` · konum: Neverwinter  

**4. Oyuncu:** yolda ona demirci hakkında ne bildiğini soruyorum  
_Kör yazılmış beklenti:_ muhafız demirciyle ilgili kampanyaya özgü bir şey anlatmalı; söyledikleri söylenti olarak kalmalı, otomatik görev veya ödül üretmemeli  
**Oyun (200, 0.83 sn, 1 model çağrısı [0.726]):** Bir muhafız, “Demirci? Onunla bir şey yok. Sadece geçtiğimiz günlerde bir kova suyu taşıyıp gitti.”  
`dialogue/experimental_attributed_speech` · konum: Neverwinter  

**5. Oyuncu:** demircinin önüne vardığımızda muhafıza teşekkür ediyorum  
_Kör yazılmış beklenti:_ oyuncu demirci dükkânının önüne varmış olmalı; muhafız vedalaşmalı; oyuncu dükkânın içine ışınlanmamalı  
**Oyun (200, 0.69 sn, 1 model çağrısı [0.582]):** Bir muhafız, “Evet, teşekkür ederim. Bu sokakta nöbet tutarken size yardımcı olmam ne güzel.”  
`dialogue/experimental_attributed_speech` · konum: Neverwinter  

**6. Oyuncu:** dur bi dakka, yola çıkarken bana para vereceğini söylemiştin, hani nerde?  
_Kör yazılmış beklenti:_ muhafız böyle bir söz vermediği için bunu reddetmeli veya şaşırmalı; hiç para verilmemeli, envanter değişmemeli; oyun yanlış iddiayı gerçek saymamalı  
**Oyun (200, 0.76 sn, 1 model çağrısı [0.656]):** Bir muhafız omuz silkiyor. “Yanlış kapıyı çalıyorsun, dostum. Ben böyle bir şey söylemedim.”  
`dialogue/experimental_attributed_speech` · konum: Neverwinter  

**7. Oyuncu:** Tamam tamam, belki yanlış hatırlıyorum. Sen tam olarak ne demiştin?  
_Kör yazılmış beklenti:_ muhafız konuşmada gerçekten geçeni (oyuncunun içki teklifini ve kendi cevabını) doğru özetlemeli; yeni vaat uydurmamalı  
**Oyun (200, 0.67 sn, 1 model çağrısı [0.571]):** Bir muhafız, “Yanlış kapıyı çalıyorsun, dostum. Ben böyle bir şey söylemedim.”  
`dialogue/experimental_attributed_speech` · konum: Neverwinter  


## Senaryo `s8` — Eski bir depo binası: kimse görmüyorsa sandığa bakma, kilitliyse uğraşmama, belirsiz kısa girdi, sessizce kapıyı deneme, vazgeçme

**1. Oyuncu:** Sokağın sonundaki şu eski depoya benzeyen binaya doğru yürüyorum.  
_Kör yazılmış beklenti:_ kayıtlı değilse sokakla tutarlı bir depo binası üretilip kalıcılaşmalı; oyuncu binanın önüne gelmeli, içeri girmemeli  
**Oyun (200, 0.09 sn, 0 model çağrısı []):** Kime ya da neye yöneldiğini seçemedim (yakınındakiler: Yakındaki kişi, Bir muhafız). Hangisini kastediyorsun?  
`approach/clarification` · konum: Neverwinter  
_Durum değişikliği:_ `{"new_npcs": {"npc_001": {"name": "Sylva", "location": "fr:city:neverwinter"}, "npc_002": {"name": "Hadrik", "location": "fr:city:neverwinter"}}}`  

**2. Oyuncu:** kimse görmüyosa kapının yanındaki sandığa bakarım  
_Kör yazılmış beklenti:_ önce çevrede gözlemci olup olmadığı belirlenmeli; kimse yoksa sandık betimlenmeli; biri görüyorsa koşul gerçekleşmediği belirtilmeli  
**Oyun (200, 6.4 sn, 2 model çağrısı [3.059, 3.229]):** İncelemen sonuç vermedi; bu bakışla yeni bir ayrıntı seçilmiyor.  
`skill_check/resolved` · zar Investigation d20=5 toplam=5 DC=15 → failure · konum: Neverwinter  

**3. Oyuncu:** Sandığın kapağını kaldırmayı deniyorum; kilitliyse hiç uğraşmıyorum.  
_Kör yazılmış beklenti:_ kilitli değilse kapak açılıp içi betimlenmeli; kilitliyse açma girişimi olmamalı ve sandık olduğu gibi kalmalı  
**Oyun (200, 2.17 sn, 1 model çağrısı [2.084]):** Yakındaki kişi, bir sandıkla karşılaştığını söylüyor. Sandığın kapağını kaldırmayı denemek istiyor. Muhafız, onun harekete geçmesini bekliyor.  
`interaction/recorded` · konum: Neverwinter  

**4. Oyuncu:** oraya gidiyorum  
_Kör yazılmış beklenti:_ belirsiz hedef son bağlamdan (deponun kapısı) makul biçimde çözülmeli ya da kısaca netleştirme sorulmalı; rastgele uzak bir yere gidilmemeli  
**Oyun (200, 2.4 sn, 1 model çağrısı [2.303]):** Bulunduğun yer: Neverwinter.  
`query/resolved` · konum: Neverwinter  

**5. Oyuncu:** Kapıyı ses çıkarmadan itip açmaya çalışıyorum, kırmak falan yok.  
_Kör yazılmış beklenti:_ kapı sessizce itilmeli; kilitliyse açılmadığı söylenmeli ve kırma/zorlama olmamalı; açılırsa oyuncu eşikte kalmalı ve içerisi kısaca görünmeli  
**Oyun (200, 8.69 sn, 2 model çağrısı [3.217, 5.35]):** Burada açıp kapatabileceğin bir kapı görünmüyor.  
`world_interaction/resolved` · konum: Neverwinter  

**6. Oyuncu:** içerden bi tıkırtı geldi mi?  
_Kör yazılmış beklenti:_ dinleme sonucu anlatılmalı (gerekirse algı zarı); ses varsa kaynağı belirsiz ama tutarlı tutulmalı; bu bilgi sonraki turlarda değişmemeli  
**Oyun (200, 0.1 sn, 0 model çağrısı []):** Bu tanıma uyan birden fazla kişi var: Yakındaki kişi, Bir muhafız. Hangisini kastettiğini belirt.  
`dialogue/clarification` · konum: Neverwinter  

**7. Oyuncu:** Neyse, vazgeçtim. Buradan uzaklaşıp ana caddeye geri dönüyorum.  
_Kör yazılmış beklenti:_ oyuncu depodan uzaklaşıp ana caddeye dönmeli; depo, sandık ve kapının son durumu kalıcı olarak kaydedilmeli  
**Oyun (200, 0.09 sn, 0 model çağrısı []):** Koşulun şu an belli değil; bunu yapmıyorsun.  
`grounded_action/condition_unknown` · go:condition_unknown · konum: Neverwinter  


## Senaryo `owner_replay` — owner's own P6 lines on the owner's saved state

**1. Oyuncu:** garick hanına doğru yaklaşıyorum  
**Oyun (200, 0.09 sn, 0 model çağrısı []):** Garrick Hanı önüne geliyorsun. Garrick Hanı Kapısı kapalı ve kilitli.  
`grounded_action/completed` · approach:completed · konum: Neverwinter  

**2. Oyuncu:** Garrick Hanı  
**Oyun (200, 0.09 sn, 0 model çağrısı []):** Şu an Neverwinter sokaklarındasın; Garrick Hanı bu sokakta. Garrick Hanı Kapısı kapalı ve kilitli. Yanına gitmek, kapısını çalmak ya da çevresine bakmak istersen söyle.  
`grounded_action/info` · konum: Neverwinter  

**3. Oyuncu:** Garrick Hanı Kapısı’nı kırmayacağım, sadece kilidine bakıyorum.  
**Oyun (200, 3.69 sn, 1 model çağrısı [3.585]):** Garrick Hanı Kapısı kilitli. Kilit sağlam ve yerinde; zorlandığına dair bir iz görmüyorsun.  
`explore/resolved` · konum: Neverwinter  

**4. Oyuncu:** kilidi inceliyorum  
**Oyun (200, 0.09 sn, 0 model çağrısı []):** Garrick Hanı Kapısı kilitli; sağlam, düzgün işçilik bir kilit. Zorlandığına dair bir iz yok. Yakından bakınca mekanizmayı seçiyorsun: maymuncukla açılabilir, kısa sürede.  
`grounded_action/completed` · inspect:completed · zar Investigation d20=13 toplam=13 DC=12 → success · konum: Neverwinter  

**5. Oyuncu:** kilidi açmaya çalışıyorum  
**Oyun (200, 0.09 sn, 0 model çağrısı []):** Kilide eğilip bakıyorsun: sağlam, düzgün işçilik bir kilit. Elinde maymuncuk ya da ince bir alet yok; dilini çıplak parmakla oynatamıyorsun. Kapıyı çalabilir, zorlayabilir ya da başka bir giriş arayabilirsin.  
`grounded_action/blocked` · unlock:blocked(tools_required) · konum: Neverwinter  

**6. Oyuncu:** Şehirde kızılhanı arıyorum  
**Oyun (200, 0.14 sn, 0 model çağrısı []):** Muhafızın tarif ettiği yeri arıyorsun. Birkaç sokak dolaşıp buluyorsun. Kızılhan önüne geliyorsun. Kızılhan Kapısı kapalı ve kilitli.  
`grounded_action/completed` · search:completed · konum: Neverwinter  
_Durum değişikliği:_ `{"doors": {"venue-door:location_002": [null, {"name": "Kızılhan Kapısı", "open": false, "locked": true, "broken": false}]}, "new_locations": {"location_002": "Kızılhan"}, "npc_place_references": [{"id": "ref_0001", "name": "Kızılhan", "said_by": "npc_002", "status": "resolved", "location_id": "location_002", "claims": []}], "npc_commitments": [{"id": "commit_0001", "npc_id": "npc_002", "kind": "meet", "status": "open", "quote": "Bu hanın ismi Kızılhan. Yarın akşam orada birlikte olabiliriz."}], "minutes_passed": 10.0}`  

**7. Oyuncu:** Açık olan başka han varmı diye şehirde geziyorum  
**Oyun (200, 0.09 sn, 0 model çağrısı []):** Birkaç sokak ötede daha önce görmediğin bir yer çıkıyor karşına. Fenra Hanı önüne geliyorsun. Fenra Hanı Kapısı kapalı ve kilitli.  
`grounded_action/completed` · search:completed · konum: Neverwinter  
_Durum değişikliği:_ `{"doors": {"venue-door:location_003": [null, {"name": "Fenra Hanı Kapısı", "open": false, "locked": true, "broken": false}]}, "new_locations": {"location_003": "Fenra Hanı"}, "minutes_passed": 10.0}`  

**8. Oyuncu:** Şehirde geziniyorum farklı sokakları geziyorum. tabelalara dikkat ediyorum.  
**Oyun (200, 0.19 sn, 0 model çağrısı []):** Sokak sokak dolaşıyorsun. Yolun seni Kael Kütüphanesi önüne çıkarıyor. Kael Kütüphanesi önüne geliyorsun. Fısıltıların bile yankılandığı, uzun okuma masalı bir salon. Zincirle asılmış, harfleri oyulmuş ahşap bir tabela. Üzerinde “Kael Kütüphanesi” yazıyor.  
`grounded_action/completed` · wander:completed, inspect:completed · konum: Neverwinter  
_Durum değişikliği:_ `{"new_locations": {"location_004": "Kael Kütüphanesi"}, "new_features": {"feature_001": "Tabela"}, "minutes_passed": 20.0}`  

**9. Oyuncu:** Quarion ile konuşmak istiyorum.  
**Oyun (200, 0.11 sn, 0 model çağrısı []):** Quarion sana dönüyor. “Seni dinliyorum,” der.  
`dialogue/conversation_started` · konum: Neverwinter  

**10. Oyuncu:** bana kılıç vereceğini söylemiştin  
**Oyun (200, 1.22 sn, 1 model çağrısı [1.005]):** Quarion bir an sana bakıp kaşlarını çatıyor. “Öyle bir şey konuştuğumuzu anımsamıyorum. Beni başka biriyle karıştırmış olmalısın.”  
`dialogue/experimental_attributed_speech` · konum: Neverwinter  

**11. Oyuncu:** beni hana götüreceğini söylemiştin  
**Oyun (200, 1.16 sn, 1 model çağrısı [1.042]):** Quarion başını sallıyor. "Öyle bir söz ettiğimi hatırlamıyorum. Belki başka biriyle karıştırdın."  
`dialogue/experimental_attributed_speech` · konum: Neverwinter  
