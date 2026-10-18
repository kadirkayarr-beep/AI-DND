# Canlı oynayış — LR00 grounded (51c0d1b · ikinci kör set (ilk kez açıldı) + sahibin satırları), qwen3:8b, NPC konuşması açık

- Tur: 53; HTTP hata: 0; grounded_action sahibi: 15
- Süre (sn): medyan 2.27, ortalama 3.18, en uzun 10.72
- 0 model çağrılı tur: 22 adet, medyan 0.10 sn, en uzun 0.23 sn
- 1 model çağrılı tur: 17 adet, medyan 2.62 sn, en uzun 10.51 sn
- 2 model çağrılı tur: 14 adet, medyan 7.44 sn, en uzun 10.72 sn


## Senaryo `b1` — Kapalı bir hanın kapısıyla etkileşim, cevap gelmezse arka girişi aramak

**1. Oyuncu:** etrafa bakıyorum, en yakın han hangisi?  
_Kör yazılmış beklenti:_ Sokağı betimlemeli, görünür bir hanı veya hanları sahnede işaret etmeli, oyuncuyu bir yere taşımamalı.  
**Oyun (200, 0.23 sn, 0 model çağrısı []):** Yakınlarda Galinndan Hanı adlı küçük bir han buluyorsun. Sokağa açılan kapısı kapalı ve kilitli.  
`local_search/found` · konum: Neverwinter  
_Durum değişikliği:_ `{"doors": {"venue-door:location_001": [null, {"name": "Galinndan Hanı Kapısı", "open": false, "locked": true, "broken": false}]}, "new_locations": {"location_001": "Galinndan Hanı"}, "new_npcs": {"npc_001": {"name": "Thia", "location": "fr:city:neverwinter"}, "npc_002": {"name": "Orianna", "location": "fr:city:neverwinter"}}, "quests_changed": true}`  

**2. Oyuncu:** hana doğru yürüyorum  
_Kör yazılmış beklenti:_ Oyuncuyu hanın önüne getirmeli, kapının ve cephenin durumunu (kapalı, sessiz vb.) betimlemeli.  
**Oyun (200, 0.1 sn, 0 model çağrısı []):** Kime ya da neye yöneldiğini seçemedim (yakınındakiler: Yakındaki kişi, Bir muhafız; çevrede: Galinndan Hanı Kapısı, Galinndan Hanı). Hangisini kastediyorsun?  
`approach/clarification` · konum: Neverwinter  

**3. Oyuncu:** kapıyı iki kere çalıp bekliyorum, cevap gelmezse seslenirim  
_Kör yazılmış beklenti:_ Önce çalma ve bekleme sonucunu vermeli; yanıt yoksa koşullu seslenmeyi de aynı turda uygulamalı, ikisini birbirine bağlı tutmalı.  
**Oyun (200, 0.09 sn, 0 model çağrısı []):** Galinndan Hanı Kapısı üzerine birkaç kez vuruyorsun. Tahta tok bir ses veriyor; bir süre bekliyorsun ama içeriden yanıt gelmiyor ve kapı kilitli kalıyor.  
`everyday_action/resolved` · konum: Neverwinter  

**4. Oyuncu:** kolu yavaşça çeviriyorum ama zorlamıyorum  
_Kör yazılmış beklenti:_ Kapı kolunu denemeli ve kilitli/açık sonucunu bildirmeli; zorlama veya kırma yapılmamalı.  
**Oyun (200, 0.09 sn, 0 model çağrısı []):** Kolu çeviriyorsun ama Galinndan Hanı Kapısı kilitli; yerinden oynamıyor. Kilidi açmayı, kapıyı çalmayı ya da başka bir giriş aramayı deneyebilirsin.  
`grounded_action/blocked` · open:blocked(door_locked) · konum: Neverwinter  

**5. Oyuncu:** kilide eğilip bakıyorum  
_Kör yazılmış beklenti:_ Önceden kayıtlı olmasa bile aynı kapının kilidini tutarlı biçimde betimlemeli (tür, eskilik, iz), kilidi açmamalı.  
**Oyun (200, 10.51 sn, 1 model çağrısı [10.401]):** Galinndan Hanı Kapısı kilitli; bu bakışla kilidin ayrıntısını seçemiyorsun.  
`skill_check/resolved` · zar Perception d20=7 toplam=10 DC=15 → failure · konum: Neverwinter  

**6. Oyuncu:** binanın yan tarafından dolaşıp başka bir giriş var mı diye bakıyorum  
_Kör yazılmış beklenti:_ Hanın çevresini keşfetmeye izin vermeli; makul bir arka kapı, avlu ya da servis girişi gibi ayrıntıyı dünya ile tutarlı üretebilmeli.  
**Oyun (200, 0.12 sn, 0 model çağrısı []):** Sokak sokak dolaşıyorsun. Yolun seni Kael Demirhanesi önüne çıkarıyor. Kael Demirhanesi önüne geliyorsun. Körüğün soluğu ve çekiç sesiyle dolu, isli bir dükkân. Galinndan Hanı Kapısı kapalı ve kilitli.  
`grounded_action/completed` · wander:completed, inspect:completed · konum: Neverwinter  
_Durum değişikliği:_ `{"new_locations": {"location_002": "Kael Demirhanesi"}, "minutes_passed": 20.0}`  

**7. Oyuncu:** arkadaki kapıyı da dene, o da kapalıysa girmeyeceğim, geri dönerim  
_Kör yazılmış beklenti:_ Arka kapıyı denemeli; kapalıysa oyuncunun girmeme kararına uyup onu ön sokağa geri getirmeli, zorla giriş yaratmamalı.  
**Oyun (200, 2.29 sn, 1 model çağrısı [2.161]):** Galinndan Hanı önüne geliyorsun. Galinndan Hanı Kapısı kapalı ve kilitli.  
`grounded_action/completed` · enter:declined, go:completed · konum: Neverwinter  


## Senaryo `b2` — Muhafızdan yol sormak, birlikte gitmek ve söylediğini hatırlatmak

**1. Oyuncu:** kapının yanında duran muhafıza yaklaşıp selam veriyorum  
_Kör yazılmış beklenti:_ Oyuncuyu muhafızın yanına getirmeli ve muhafızı kampanyaya özgü bir görünüş ve tavırla konuşmaya dahil etmeli.  
**Oyun (200, 0.11 sn, 0 model çağrısı []):** Hangisini kastediyorsun: Yakındaki kişi ya da Bir muhafız?  
`grounded_action/clarification` · konum: Neverwinter  
_Durum değişikliği:_ `{"new_npcs": {"npc_001": {"name": "Adrie", "location": "fr:city:neverwinter"}, "npc_002": {"name": "Nissa", "location": "fr:city:neverwinter"}}}`  

**2. Oyuncu:** Bu civarda geceyi geçirebileceğim sakin bir yer biliyor musun?  
_Kör yazılmış beklenti:_ Muhafız karakterine uygun bir yanıt vermeli, belki bir yer veya yön tarif etmeli; bu bilgi konuşma geçmişine kaydedilmeli.  
**Oyun (200, 1.02 sn, 1 model çağrısı [0.883]):** Bir muhafız, “Bu sokakta nöbet tutuyorum, geceyi burada geçirebilirsin. Sakin bir yer bu.”  
`dialogue/experimental_attributed_speech` · konum: Neverwinter  

**3. Oyuncu:** Bana orayı gösterebilir misin, ben buraları bilmiyorum  
_Kör yazılmış beklenti:_ Muhafızın görevi ve kişiliğine göre kabul veya ret vermeli; kabul ederse birlikte yola çıkmayı hazırlamalı.  
**Oyun (200, 6.97 sn, 2 model çağrısı [2.807, 3.994]):** Sakin bir yer bu. Bu sokakta nöbet tutuyorum, geceyi burada geçirebilirsin. Yol kenarında duran kişi de sana yardımcı olabilir. Sadece bir adım öteye gidiyoruz.  
`query/resolved` · konum: Neverwinter  

**4. Oyuncu:** tamam önden sen yürü ben arkandan geliyorum  
_Kör yazılmış beklenti:_ Muhafız kabul ettiyse ikisini birlikte az önce bahsedilen yere taşımalı; yol boyunca kısa bir betimleme vermeli.  
**Oyun (200, 8.14 sn, 2 model çağrısı [2.855, 5.166]):** Birkaç adım ilerliyorsun; çevredeki sesler ve hareket sürüp gidiyor.  
`narrative/resolved` · konum: Neverwinter  

**5. Oyuncu:** biraz önce gece kapıların erken kapandığını söylemiştin, burası da mı erken kapanıyor?  
_Kör yazılmış beklenti:_ Muhafızın gerçekten söyledikleriyle tutarlı yanıt vermeli; böyle bir şey söylemediyse bunu yumuşakça düzeltmeli, uydurma bir hatıra kabul etmemeli.  
**Oyun (200, 1.03 sn, 1 model çağrısı [0.921]):** Bir muhafız omuz silkiyor. “Yanlış kapıyı çalıyorsun, dostum. Ben böyle bir şey söylemedim.”  
`dialogue/experimental_attributed_speech` · konum: Neverwinter  

**6. Oyuncu:** teşekkür edip içeri bakıyorum, kapı açıksa giriyorum  
_Kör yazılmış beklenti:_ Muhafızla vedalaşmayı işlemeli, kapı durumunu kontrol etmeli ve yalnızca açıksa oyuncuyu içeri almalı.  
**Oyun (200, 2.5 sn, 1 model çağrısı [2.405]):** İlk adımın: teşekkür edip içeri bakıyorum. Bunu denemek için hamleni söyle; diğer adımlar bekleyebilir.  
`interaction/recorded` · konum: Neverwinter  


## Senaryo `b3` — İlan panosundaki notu okuyup bahsedilen yere gitmek ve bodrum kapısı

**1. Oyuncu:** meydandaki ilan panosuna gidip kağıtlara göz atıyorum  
_Kör yazılmış beklenti:_ Oyuncuyu panoya getirmeli ve birkaç ilanı özgün içeriklerle betimlemeli; ilanlar kendiliğinden göreve dönüşmemeli.  
**Oyun (200, 9.74 sn, 2 model çağrısı [3.389, 6.249]):** Bu konuda duyduğun hiçbir söz sağlam görünmüyor; doğrusunu öğrenmek için biraz daha dinlemen gerekecek.  
`explore/resolved` · konum: Neverwinter  

**2. Oyuncu:** en alttaki yırtık olanı çekmeden okumaya çalışıyorum  
_Kör yazılmış beklenti:_ Kayıtlı olmasa bile yırtık bir ilanı tutarlı biçimde üretip okunabilen kısmını vermeli, kağıdı yerinden almamalı.  
**Oyun (200, 7.08 sn, 2 model çağrısı [2.909, 4.06]):** Kâğıtların üzerindeki yazılar hafifçe koyu ve sert bir el tarafından çizilmiş. Yüzeyinde bazı yerlerde yara izleri gibi kıvrımlar var, belki de eski bir savaşın sonucu. En alttaki yırtık olan kağıt parçasında ise başka bir şey yok; sadece birkaç satır süslü harflerle yazılan bir isim. Bu isim, senin için anlamlı olabilir mi? Ya da sadece bir tarihsel not olarak kalacak mı?  
`skill_check/resolved` · zar Perception d20=15 toplam=18 DC=15 → success · konum: Neverwinter  

**3. Oyuncu:** orada yazan yere gidiyorum  
_Kör yazılmış beklenti:_ İlanda geçen yeri bağlamdan çözüp oyuncuyu oraya götürmeli; yer belirsizse makul bir yer betimlemeli veya sormalı.  
**Oyun (200, 0.08 sn, 0 model çağrısı []):** Neyi kastettiğini seçemedim; çevrende belirgin bir hedef yok. Biraz daha açık anlatır mısın?  
`grounded_action/clarification` · konum: Neverwinter  

**4. Oyuncu:** kimse yoksa etrafta dolanıp bodrum girişi var mı bakarım  
_Kör yazılmış beklenti:_ Önce ortamda kimse olup olmadığını belirtmeli; boşsa bodrum girişini aramaya geçmeli, varsa koşulu uygulamamalı.  
**Oyun (200, 7.41 sn, 2 model çağrısı [2.783, 4.522]):** Bodrum girişi ararken, koyu ve sert el çizimlerinin olduğu kâğıtları okuyordun. Yüzeyindeki yara izleri gibi kıvrımlar, belki de eski bir savaşın sonucu olduğunu düşündürüyorsa da, en alttaki yırtık kağıdın üzerinde başka bir şey yoktu. Dikkatini etrafta dolaşan, yalnızca seninle aynı anda hareket eden gölgeye çevirdin. Hafifçe titreyen hava, içeriye doğru çeken bir rüzgâr gibi hissediliyor; sanki kimse olmasa da, herhangi bir yerde gizli bir gözlemcinin varlığını ima ediyordu.  
`explore/resolved` · konum: Neverwinter  

**5. Oyuncu:** bodrum kapağını kaldırmayı deniyorum, kırmadan  
_Kör yazılmış beklenti:_ Kapağı zarar vermeden açma girişimini işlemeli; gerekirse bir güç kontrolü yapmalı, kırma ile sonuçlanmamalı.  
**Oyun (200, 2.92 sn, 1 model çağrısı [2.825]):** Kime ya da neye yöneldiğini seçemedim (çevrede belirgin bir hedef yok). Hangisini kastediyorsun?  
`interact/unresolved` · konum: Neverwinter  

**6. Oyuncu:** aşağı inmeden önce merdivenin sağlam olup olmadığına bakıyorum  
_Kör yazılmış beklenti:_ Merdiveni betimlemeli ve sağlamlığı hakkında ipucu vermeli; oyuncuyu kendiliğinden aşağı indirmemeli.  
**Oyun (200, 7.34 sn, 2 model çağrısı [3.285, 3.949]):** Merdiveni inermeden önce, onun sağlam olduğundan emin olmak için biraz dikkatle kontrol ediyorsun. Kemerler hafifçe gevşek ama yeterince dayanıklı görünüyor. Üstteki basamaklar sert ve düz, alttaki ise biraz ıslaktan ibaret. Bu tür merdivenler genellikle karanlık yerlerde kullanılır; belki de bodrumun dibinde gizli bir geçit var. Duygusal durum: şüpheci ama cesur.  
`skill_check/resolved` · zar Investigation d20=10 toplam=10 DC=15 → failure · konum: Neverwinter  

**7. Oyuncu:** devam  
_Kör yazılmış beklenti:_ Bağlama göre en mantıklı devamı (aşağı inmek) yapmalı veya ne kastedildiğini kısaca netleştirmeli; rastgele bir eylem uydurmamalı.  
**Oyun (200, 10.72 sn, 2 model çağrısı [2.33, 8.296]):** Çevrede şimdilik belirgin bir değişiklik olmuyor; sahne bir sonraki hamleni bekliyor.  
`unknown/resolved` · konum: Neverwinter  


## Senaryo `b4` — Kuyu başındaki kadınla konuşma ve yanlış söz iddiası

**1. Oyuncu:** kuyunun başında su çeken şu kadına yaklaşıyorum  
_Kör yazılmış beklenti:_ Oyuncuyu kadının yanına getirmeli ve kadını kampanyaya özgü özelliklerle betimlemeli.  
**Oyun (200, 0.09 sn, 0 model çağrısı []):** Kime ya da neye yöneldiğini seçemedim (yakınındakiler: Yakındaki kişi, Bir muhafız). Hangisini kastediyorsun?  
`approach/clarification` · konum: Neverwinter  
_Durum değişikliği:_ `{"new_npcs": {"npc_001": {"name": "Mardred", "location": "fr:city:neverwinter"}, "npc_002": {"name": "Brissa", "location": "fr:city:neverwinter"}}}`  

**2. Oyuncu:** ona kovayı çekmesinde yardım edip adını soruyorum  
_Kör yazılmış beklenti:_ Yardım ve soru eylemlerini birlikte işlemeli; kadının tepkisi ve verdiği isim kalıcı olarak kaydedilmeli.  
**Oyun (200, 0.11 sn, 0 model çağrısı []):** Bu tanıma uyan birden fazla kişi var: Yakındaki kişi, Bir muhafız. Hangisini kastettiğini belirt.  
`dialogue/clarification` · konum: Neverwinter  

**3. Oyuncu:** bu mahallede son zamanlarda tuhaf bir şey oldu mu?  
_Kör yazılmış beklenti:_ Kadın bir söylenti veya gözlem paylaşabilir; bu bilgi dünya gerçeği değil söylenti olarak işlenmeli.  
**Oyun (200, 0.09 sn, 0 model çağrısı []):** Bu tanıma uyan birden fazla kişi var: Yakındaki kişi, Bir muhafız. Hangisini kastettiğini belirt.  
`dialogue/clarification` · konum: Neverwinter  

**4. Oyuncu:** bahsettigin o evi bi gosterir misin  
_Kör yazılmış beklenti:_ Türkçe karakter eksikliğine rağmen isteği anlamalı; kadının bahsettiği yeri çözüp kabul veya rete göre devam etmeli.  
**Oyun (200, 2.8 sn, 1 model çağrısı [2.701]):** Kime ya da neye yöneldiğini seçemedim (yakınındakiler: Yakındaki kişi, Bir muhafız). Hangisini kastediyorsun?  
`interact/unresolved` · konum: Neverwinter  

**5. Oyuncu:** hani bana yardım edersem bir altın vereceğini söylemiştin, unuttun mu?  
_Kör yazılmış beklenti:_ Kadının böyle bir söz vermediğini fark etmeli; kadın inkar etmeli veya şaşırmalı, ödül kendiliğinden verilmemeli.  
**Oyun (200, 0.1 sn, 0 model çağrısı []):** Bu tanıma uyan birden fazla kişi var: Yakındaki kişi, Bir muhafız. Hangisini kastettiğini belirt.  
`dialogue/clarification` · konum: Neverwinter  

**6. Oyuncu:** peki tamam, şaka yaptım. sadece evin önüne kadar gelsen yeter  
_Kör yazılmış beklenti:_ Oyuncunun geri adımına kadının kişiliğine uygun tepki vermeli ve kabul ederse ikisini birlikte o eve götürmeli.  
**Oyun (200, 7.47 sn, 2 model çağrısı [2.942, 4.411]):** Sokağın ilerisinde bir köpek havlar; başka bir köpek kısa bir karşılık verir. Sessiz ve dikkatli bir şekilde ileriye doğru yürürken, yakındaki kişi sana göz atar ama ne demediğini anlayamazsın. Muhafız ise hâlâ kapı yakınında nöbet tutuyor, elindeki kılıfı sık sık kontrol ediyor.  
`unknown/resolved` · konum: Neverwinter  

**7. Oyuncu:** pencereden içeri bakıyorum ama kapıya dokunmuyorum  
_Kör yazılmış beklenti:_ Pencereden görünebileni betimlemeli; kapıya hiçbir etkileşim yapılmamalı.  
**Oyun (200, 7.85 sn, 2 model çağrısı [3.349, 4.388]):** Neverwinter çevresine göz gezdiriyorsun. Yakında bir kişi ve bir muhafız var. Sokağın ilerisinde bir köpek havlar; başka bir köpek kısa bir karşılık verir.  
`explore/resolved` · konum: Neverwinter  


## Senaryo `b5` — Kısa ve yazım hatalı girdilerle fırın çevresini keşif

**1. Oyuncu:** firin nerde  
_Kör yazılmış beklenti:_ Yazım hatasına rağmen fırını anlamalı; sahnede bir fırın varsa yönünü göstermeli, yoksa makul biçimde yer tarif etmeli.  
**Oyun (200, 7.3 sn, 2 model çağrısı [2.105, 5.08]):** Firin, Neverwinter şehrinin kalabalık sokaklarında kaybolmuş gibi görünüyor. Sanki bir an önce sadece yürüyüşte olduğu için bu kadar hızlı kayboldu. Şehir merkezindeki kafe ve dükkânların arasında dolaşırken, sana yaklaştığı hissiyatı var ama göremediğini düşünüyorum. Biraz daha dikkatlice bakarsan, belki onun izini bulabilirsin. Herhalde seninle aynı anda burada olmamasına rağmen, hâlâ senin yanındaymış gibi hissediyoruz.  
`narrative/resolved` · konum: Neverwinter  

**2. Oyuncu:** oraya  
_Kör yazılmış beklenti:_ Az önce bahsedilen fırına gitmeyi anlamalı ve oyuncuyu oraya taşımalı.  
**Oyun (200, 2.85 sn, 1 model çağrısı [2.757]):** Bulunduğun yer: Neverwinter.  
`query/resolved` · konum: Neverwinter  

**3. Oyuncu:** kapı  
_Kör yazılmış beklenti:_ Fırının kapısını betimlemeli veya hangi etkileşimin kastedildiğini kısaca sormalı; otomatik olarak açmamalı.  
**Oyun (200, 2.58 sn, 1 model çağrısı [2.475]):** Kime ya da neye yöneldiğini seçemedim (çevrede belirgin bir hedef yok). Hangisini kastediyorsun?  
`interact/unresolved` · konum: Neverwinter  

**4. Oyuncu:** seslen bakalm biri var mı  
_Kör yazılmış beklenti:_ Seslenme eylemini işlemeli ve içeriden yanıt gelip gelmediğini betimlemeli.  
**Oyun (200, 6.16 sn, 2 model çağrısı [2.515, 3.544]):** Neverwinter çevresine göz gezdiriyorsun; belirgin bir hareket seçilmiyor.  
`explore/resolved` · konum: Neverwinter  

**5. Oyuncu:** cevap yok. yan duvardaki tahta merdivenle çatıya çıkıyorum  
_Kör yazılmış beklenti:_ Kayıtlı olmayan merdiveni dünya ile tutarlıysa kabul etmeli; tırmanma için gerekirse bir beceri kontrolü yapmalı.  
**Oyun (200, 9.51 sn, 2 model çağrısı [3.722, 5.675]):** Yan duvarın üzerindeki tahta merdiveni fark ettiğin anda, bir anlık tereddütün ardından adım atıyorsun. Merdiven sert ve düzgün görünüyor; yeterince sağlam gibi duruyor. Çatının yüksekliği seni beklemeyebilir ama bu tür bir çıkış, Neverwinter’de sıkça görülen bir şeymiş gibi geliyor. Tahtaların altından hafifçe gelen sesler var; belki de çatıda başka kimse varmış gibi. Üstüne çıktığında, şehrin kalabalık sokaklarından uzaklaşmış ve sadece bina içini gören bir izole alan elde etmiştin. Şimdi ne yapacaksın? Çatının içinde neler bekliyor olabilir bilmiyorsun ama meraklılıkla ilerlemeye devam edeceksin.  
`world_interaction/resolved` · konum: Neverwinter  

**6. Oyuncu:** çatıdaki baca deliğinden aşağısı görünüyo mu  
_Kör yazılmış beklenti:_ Bacadan görülebilecekleri makul biçimde betimlemeli; oyuncuyu içeri sokmamalı.  
**Oyun (200, 2.86 sn, 1 model çağrısı [2.758]):** Bulunduğun yer: Neverwinter.  
`query/resolved` · konum: Neverwinter  

**7. Oyuncu:** tekrar bak  
_Kör yazılmış beklenti:_ Aynı yeri ikinci kez daha dikkatli inceleyip ya yeni bir ayrıntı vermeli ya da önceki gözlemi tutarlı şekilde doğrulamalı.  
**Oyun (200, 7.09 sn, 2 model çağrısı [2.257, 4.74]):** Yine de dikkatini çevirmeye çalışıyorsun. Yan duvarın üzerindeki tahta merdiven hâlâ orada; sert ve düzgün görünüyor, yeterince sağlam gibi duruyor. Çatının yüksekliği seni beklemeyebilir ama bu tür bir çıkış, Neverwinter’de nadiren yapılan bir şeydir. Hâlâ kafanı karıştırıyor musun? Bir an önce karar vermek istiyorsan, adım atabilirsin.  
`explore/resolved` · konum: Neverwinter  

**8. Oyuncu:** inip köprüye dogru yürüyorum  
_Kör yazılmış beklenti:_ Çatıdan inişi ve köprüye doğru yürüyüşü sırayla işlemeli; köprüyü görünür hale getirmeli.  
**Oyun (200, 9.16 sn, 2 model çağrısı [3.055, 6.0]):** Bu seyahat hedefi doğrulanamadı; konumun değişmedi.  
`travel/failed` · konum: Neverwinter  


## Senaryo `b6` — Tapınak avlusu, bileşik eylemler, olumsuzluklar ve sonunda zorlama

**1. Oyuncu:** tapınağa gidip avluya girmeden önce kapıdaki yazıyı okuyorum  
_Kör yazılmış beklenti:_ Oyuncuyu tapınağın önüne getirmeli, avluya sokmadan kapıdaki yazıyı üretip okutmalı.  
**Oyun (200, 0.11 sn, 0 model çağrısı []):** Veyra Tapınağı karşına çıkıyor ve içeri adım atıyorsun. Yüksek pencereli, taş zeminli küçük bir mabet. Üstünde erimiş mum kalıntıları olan, basit taş bir sunak. Bir rahip burada. Kısık sesle bir dua mırıldanıyor. Bağış kutusunun kilidinde taze çizikler var.  
`travel/resolved` · konum: Veyra Tapınağı  
_Durum değişikliği:_ `{"location": ["Neverwinter", "Veyra Tapınağı"], "new_locations": {"location_001": "Veyra Tapınağı"}, "new_features": {"feature_001": "Mumlu sunak"}, "new_npcs": {"npc_001": {"name": "Seraphine", "location": "location_001"}}}`  

**2. Oyuncu:** avlu boşsa içeri girer, çeşmenin yanına oturur, etrafı dinlerim  
_Kör yazılmış beklenti:_ Avlunun boş olup olmadığını kontrol etmeli; koşul sağlanırsa üç eylemi sırayla uygulamalı, sağlanmazsa durmalı.  
**Oyun (200, 0.11 sn, 0 model çağrısı []):** Yakında bir avlu kapısı görmüyorsun.  
`grounded_action/blocked` · enter:blocked(not_here), sit:not_attempted(earlier_step_blocked), listen:not_attempted(earlier_step_blocked) · konum: Veyra Tapınağı  

**3. Oyuncu:** yan taraftaki küçük kapı dikkatimi çekiyor, oraya yaklaşıp mandalına bakıyorum  
_Kör yazılmış beklenti:_ Önceden kayıtlı olmayan küçük kapıyı tutarlı biçimde üretebilmeli ve mandalı betimlemeli, henüz açmamalı.  
**Oyun (200, 0.09 sn, 0 model çağrısı []):** Kime ya da neye yöneldiğini seçemedim (yakınındakiler: Bir rahip; çevrede: Mumlu sunak). Hangisini kastediyorsun?  
`approach/clarification` · konum: Veyra Tapınağı  

**4. Oyuncu:** mandalı kaldırıyorum, açılmazsa zorlamayacağım, rahibe soracağım  
_Kör yazılmış beklenti:_ Mandalı denemeli; açılmazsa zorlama yapmamalı ve oyuncuyu bir rahip veya görevliyle konuşmaya yönlendirmeli.  
**Oyun (200, 2.62 sn, 1 model çağrısı [2.532]):** Burada açabileceğin bir kapı görmüyorsun.  
`grounded_action/blocked` · open:blocked(no_door), force:not_attempted(earlier_step_blocked), talk:not_attempted(earlier_step_blocked) · konum: Veyra Tapınağı  

**5. Oyuncu:** rahip izin vermezse geri çekilirim ama önce neden kilitli olduğunu sorarım  
_Kör yazılmış beklenti:_ Önce sebebi sormalı, rahibin karakterine uygun yanıt vermeli; izin vermezse oyuncuyu kapıdan uzaklaştırmalı.  
**Oyun (200, 1.95 sn, 1 model çağrısı [1.833]):** Bir rahip, “Burada açıp kapatabileceğin bir kapı görünmüyor.”  
`world_interaction/experimental_attributed_speech` · konum: Veyra Tapınağı  

**6. Oyuncu:** o gittikten sonra aynı kapıya geri dönüp omzumla yükleniyorum  
_Kör yazılmış beklenti:_ Zorla girme girişimini kabul edip bir güç kontrolü yapmalı; sonucun gürültü veya fark edilme gibi sonuçları olmalı, kalıcı kaydedilmeli.  
**Oyun (200, 2.89 sn, 1 model çağrısı [2.797]):** Hangisini kastediyorsun: Bir rahip ya da Mumlu sunak?  
`grounded_action/clarification` · konum: Veyra Tapınağı  

**7. Oyuncu:** ses çıktıysa hemen avludan sokağa kaçıyorum, çıkmadıysa içeriye bakıyorum  
_Kör yazılmış beklenti:_ Önceki zorlamanın sonucuna bağlı olarak doğru dalı seçmeli; iki eylemi birden yapmamalı.  
**Oyun (200, 2.27 sn, 1 model çağrısı [2.179]):** Rahip, avlunun içinden ses duyulduğunda hemen sokağa kaçtı. İçeriye bakmamıştı.  
`interaction/recorded` · konum: Veyra Tapınağı  


## Senaryo `owner_replay` — owner's own P6 lines on the owner's saved state

**1. Oyuncu:** garick hanına doğru yaklaşıyorum  
**Oyun (200, 0.09 sn, 0 model çağrısı []):** Garrick Hanı önüne geliyorsun. Garrick Hanı Kapısı kapalı ve kilitli.  
`grounded_action/completed` · approach:completed · konum: Neverwinter  

**2. Oyuncu:** Garrick Hanı  
**Oyun (200, 0.14 sn, 0 model çağrısı []):** Şu an Neverwinter sokaklarındasın; Garrick Hanı bu sokakta. Garrick Hanı Kapısı kapalı ve kilitli. Yanına gitmek, kapısını çalmak ya da çevresine bakmak istersen söyle.  
`grounded_action/info` · konum: Neverwinter  

**3. Oyuncu:** Garrick Hanı Kapısı’nı kırmayacağım, sadece kilidine bakıyorum.  
**Oyun (200, 3.86 sn, 1 model çağrısı [3.755]):** Garrick Hanı Kapısı kilitli. Kilit sağlam ve yerinde; zorlandığına dair bir iz görmüyorsun.  
`explore/resolved` · konum: Neverwinter  

**4. Oyuncu:** kilidi inceliyorum  
**Oyun (200, 0.09 sn, 0 model çağrısı []):** Garrick Hanı Kapısı kilitli; sağlam, düzgün işçilik bir kilit. Zorlandığına dair bir iz yok. Yakından bakınca mekanizmayı seçiyorsun: maymuncukla açılabilir, kısa sürede.  
`grounded_action/completed` · inspect:completed · zar Investigation d20=20 toplam=20 DC=12 → success · konum: Neverwinter  

**5. Oyuncu:** kilidi açmaya çalışıyorum  
**Oyun (200, 0.09 sn, 0 model çağrısı []):** Kilide eğilip bakıyorsun: sağlam, düzgün işçilik bir kilit. Elinde maymuncuk ya da ince bir alet yok; dilini çıplak parmakla oynatamıyorsun. Kapıyı çalabilir, zorlayabilir ya da başka bir giriş arayabilirsin.  
`grounded_action/blocked` · unlock:blocked(tools_required) · konum: Neverwinter  

**6. Oyuncu:** Şehirde kızılhanı arıyorum  
**Oyun (200, 0.09 sn, 0 model çağrısı []):** Muhafızın tarif ettiği yeri arıyorsun. Birkaç sokak dolaşıp buluyorsun. Kızılhan önüne geliyorsun. Kızılhan Kapısı kapalı ve kilitli.  
`grounded_action/completed` · search:completed · konum: Neverwinter  
_Durum değişikliği:_ `{"doors": {"venue-door:location_002": [null, {"name": "Kızılhan Kapısı", "open": false, "locked": true, "broken": false}]}, "new_locations": {"location_002": "Kızılhan"}, "npc_place_references": [{"id": "ref_0001", "name": "Kızılhan", "said_by": "npc_002", "status": "resolved", "location_id": "location_002", "claims": []}], "npc_commitments": [{"id": "commit_0001", "npc_id": "npc_002", "kind": "meet", "status": "open", "quote": "Bu hanın ismi Kızılhan. Yarın akşam orada birlikte olabiliriz."}], "minutes_passed": 10.0}`  

**7. Oyuncu:** Açık olan başka han varmı diye şehirde geziyorum  
**Oyun (200, 0.09 sn, 0 model çağrısı []):** Birkaç sokak ötede daha önce görmediğin bir yer çıkıyor karşına. Thalen Hanı önüne geliyorsun. Thalen Hanı Kapısı kapalı ve kilitli.  
`grounded_action/completed` · search:completed · konum: Neverwinter  
_Durum değişikliği:_ `{"doors": {"venue-door:location_003": [null, {"name": "Thalen Hanı Kapısı", "open": false, "locked": true, "broken": false}]}, "new_locations": {"location_003": "Thalen Hanı"}, "minutes_passed": 10.0}`  

**8. Oyuncu:** Şehirde geziniyorum farklı sokakları geziyorum. tabelalara dikkat ediyorum.  
**Oyun (200, 0.11 sn, 0 model çağrısı []):** Sokak sokak dolaşıyorsun. Yolun seni Nuri Mezarlığı önüne çıkarıyor. Nuri Mezarlığı önüne geliyorsun. Eğri taşların ve yabani otların arasında sessiz bir mezarlık. Zincirle asılmış, harfleri oyulmuş ahşap bir tabela. Üzerinde “Nuri Mezarlığı” yazıyor.  
`grounded_action/completed` · wander:completed, inspect:completed · konum: Neverwinter  
_Durum değişikliği:_ `{"new_locations": {"location_004": "Nuri Mezarlığı"}, "new_features": {"feature_001": "Tabela"}, "minutes_passed": 20.0}`  

**9. Oyuncu:** Quarion ile konuşmak istiyorum.  
**Oyun (200, 0.12 sn, 0 model çağrısı []):** Quarion sana dönüyor. “Seni dinliyorum,” der.  
`dialogue/conversation_started` · konum: Neverwinter  

**10. Oyuncu:** bana kılıç vereceğini söylemiştin  
**Oyun (200, 8.17 sn, 1 model çağrısı [8.051]):** Quarion bir an sana bakıp kaşlarını çatıyor. “Öyle bir şey konuştuğumuzu anımsamıyorum. Beni başka biriyle karıştırmış olmalısın.”  
`dialogue/experimental_attributed_speech` · konum: Neverwinter  

**11. Oyuncu:** beni hana götüreceğini söylemiştin  
**Oyun (200, 1.08 sn, 1 model çağrısı [0.971]):** Quarion bir an sana bakıyor ve sonra başını sallıyor. "Benimle birlikte gitmenin sözünü vermedim, belki başka biriyle karıştırdın."  
`dialogue/experimental_attributed_speech` · konum: Neverwinter  
