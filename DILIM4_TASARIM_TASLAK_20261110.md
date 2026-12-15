# DİLİM 4 TASARIM TASLAĞI: savaşın kapısı, ölüm, XP/seviye, büyüler, yer ve nesne

Durum: TASLAK, Kadir'in kararlarını bekliyor (§9). Kod yok, test koşulmadı, model çağrılmadı, commit/push yok. Tarih 2026-11-10.
Kod gerçekleri `AI-DND-dilim3` (`task/dilim3-world-behaviours-20261109`, HEAD `9e8abfd5`, Dilim 3b/3c/3d dahil) üzerinden, önce `graphify query`, sonra yalnız gösterilen yerler okunarak alındı. Satır numarası verilmez; plan işlev adıyla arar.
Girdiler: `JARVIS_DILIM4_SRD_ARASTIRMA.md` (SRD 5.2.1), `task-20-audit.md` (park/Dilim 4 satırları), `DILIM3D_triage.md` (BY-DESIGN-OR-DILIM4 satırları 8, 13, 19, 20, 21), `UNWRITTEN_ERYNDOR_TUM_TURLAR_QA_AI_RAPORU_20261110.md` (öncelik bölümü), sahibin hafıza notları.
**Varsayım:** Dilim 4 dalı, Dilim 3b/3c/3d `task/c-series-merge`'e birleştikten sonra o uçtan açılır. Birleşmeden başlanmaz.

## 0. Tek sayfa özet (Kadir için)

**En önemli bulgu:** Bu konuların çoğunun motoru zaten var. Eksik olan, motorun parçalarını oyuncunun gerçek yoluna bağlayan kablolar.
- **Ölüm kipleri var:** `NORMAL` (savaş öncesine geri sar), `PERMADEATH` (varsayılan, ölünce bir kez "son çağrı", d20=20 ise 1 HP ile döner), `IRONMAN` (son çağrı yok). Ölüm kurtarışı, sabitleme (Medicine), bayıltma da var. Yeni kip gerekmiyor. Yapılacak iş, var olanı SRD'ye karşı denetlemek.
- **XP ve seviye motoru var** (`xp.py`, 1-5 eşikleri, HP artışı, seviye atlama ekranı). Ama **savaş hiç XP vermiyor**: XP yalnız düşmanın `xp_reward` alanından ödeniyor ve ürün kodunda o alanı yazan hiçbir yer yok. Yolculuk 20 bu yüzden bilinen kırık. Görev XP'si de yalnız `quest_catalog` görevlerinden geliyor, sıradan işler XP vermiyor.
- **Büyü sistemi gerçekten dar:** gerçek çözücüsü olan büyü yalnız 4 tane (Fire Bolt, Sacred Flame, Magic Missile, Cure Wounds). Wizard, Cleric ve Druid için hazırlanmış büyü listesi yaratımda **bilerek boş** bırakılıyor, "hazırlama" eylemi de yok. Seviye tablosu yalnız 6 sınıfta var (Barbarian, Fighter, Monk, Paladin, Rogue, Sorcerer). Wizard seçen oyuncu 1. seviye büyü yapamıyor ve seviye atlayamıyor.
- **Savaşın başlaması:** Türkçe yol Dilim 3'te düzeldi. İngilizce darbe sözleri (`_BLOW_WORDS`) hâlâ Türkçe.
- **Han odası:** "iç oda" düzeneği (`local_places.inner_room_of`) evler için var, hana bağlanmamış.

**Önerilen sıra:** 4A savaşın kapısı + ölüm denetimi + küçük savaş parkları → 4B XP her yoldan + seviye → 4C büyü çekirdeği (hazırlama, yuvalar, üç katman) → 4D yer ve nesne (han odası, nesne durumu, Neverwinter Wood). Zanaat ve "yeniden yüklemeden sonra Geri Al" Dilim 5'e (§5).
**Neden bu sıra:** XP'nin yolu savaştan geçer. Savaş başlamazsa ve düşman XP taşımazsa 4B'yi test etmenin yolu yok. Büyü en büyük iş ve kayıt göçü istiyor, bu yüzden XP/seviye oturduktan sonra gelir. Yer/nesne bağımsızdır, sona kalması hiçbir şeyi engellemez.

## 1. Amaç, başarı ölçüsü, kapsam

**Amaç:** Oyuncunun girdiği kavga gerçek bir savaşa dönsün. Kazanınca XP alsın, seviye atlasın. Düşerse ölüm kuralları SRD'ye uysun ve sahne anlatılsın. Seçtiği büyüleri hazırlayıp kullanabilsin. Yaptığı fiziksel değişiklikler (odası, yerine koyduğu kitap) dünyada kalsın.
**Başarı ölçüsü (Kadir'in oynayışı):** Carius (Fighter 3) ve bir Wizard ile 30 dakika: bir kavga başlar ve biter, XP görünür, seviye atlama ekranı açılır, Wizard sabah büyü hazırlar ve Mage Hand ile Magic Missile'ı kullanır, "odama çıkıyorum" odaya götürür. Kapı oynayışı beklemez, dilim "oynayış bekliyor" diye işaretlenir.
**Kurallar:** model önerir, Python doğrular ve kaydeder. Yeni kelime listesi ya da regex doğrulayıcı yok (K2: dayanaksız para/eşya sonucu durdurulabilir). Reddetmek yerine onar. Para/kayıt/Geri Al sıfır tolerans. Anlatım sinematik: Python olguyu tutar, model yazar, Python satırı yalnız yedek. Tur başına en çok 2 model çağrısı kuralı korunur.
**SRD disiplini:** Jarvis raporundaki "doğrulandı" kurallar oracle testine girer. "Homebrew/doğrulanmadı" olanlar (solo XP dağıtımı, savaş dışı XP miktarları, Hardcore) kodda ve Kadir'e gösterilen metinde "masa kuralı" diye etiketlenir.

## 2. Bugün kodda ne var (doğrulanmış)

| Konu | Bugün | Kaynak |
|---|---|---|
| Ölüm kipleri | `DEATH_MODES = NORMAL, PERMADEATH, IRONMAN`. Varsayılan PERMADEATH, yaratım ekranında seçiliyor. NORMAL `combat_checkpoint`'e geri sarar. | `game.py` `ensure_death_state`, `api/schemas.py`, `character-creation-screen.tsx`, `test_real_death.py` |
| Ölüm kurtarışı | Her satır bir kurtarış, 3 başarısızlık ölüm, doğal 20 ayağa kaldırır, savaş dışında 6 saniye = 1 kurtarış, son çağrı bir kez | `test_real_death.py` (OneSaveATurn, TheEnd) |
| Sabitleme / bayıltma | Müttefik NPC'nin Help + Medicine sabitlemesi; yakın dövüşte `knock_out` seçimi | `game.attempt_player_stabilization`, `combat_lifecycle`, `bold_acts` |
| Dodge | `weapon_attack` hedef `dodging` ise ve `can_act` geçerse dezavantaj veriyor. Audit #19: "hedef saldıranı görüyor" koşulu yok. | `action_economy.dodge`, `weapon_attack` |
| XP | `xp.apply_xp`, eşikler 1-5, `MAX_LEVEL=5`, makbuz kimliği ile tek ödeme. Savaş: `award_defeated_combat` yalnız `npc["xp_reward"]`'dan öder, **ürün kodunda yazan yok**. Görev: `award_completed_quest` yalnız katalogdaki `xp`. | `xp.py`, `game.py`, yolculuk `20_xp_after_win` (bilinen kırık) |
| Seviye atlama | `character_progression.preview_level_up/apply_level_choices`, API uçları, web `level-up-controls.tsx`. Tablolar yalnız 6 sınıfta. | `class_progression/` |
| Büyü | `spell_scope.CATALOG` 4 büyü; `spell_registry.spell_state` = resolver / catalog_only / unknown. Yuvalar `spellcasting_v1.slots`. Wizard/Cleric/Druid `prepared: []` ("uydurma liste yapma" yorumu). Mage Hand ve Minor Illusion → `refusals.unsupported_spell`; "prepare X" → `unsupported_spell_mode`. | `spell_scope.initialize/validate`, `spells.py`, `refusals.py` |
| Savaşın başlaması | Türkçe "Evet, … kavgayı başlatıyorum" ve "çelme" düzeldi (Dilim 3). İngilizce darbe sözleri Türkçe kalıpta. | `game._BLOW_WORDS`, `_blow_in_the_words`, `combat_lifecycle._says_yes` |
| Kalkan | `shield_down` kaydı payı saklıyor. Geri takma yolu yok. | audit #5 |
| Geri Al | `record.undo_checkpoint` bellekte, yeniden başlatınca yok (metin söylüyor) | `api/main.py undo_last_turn` |
| Oda | `inner_room_of`/`_add_inner_room` büyük evler için. Han odası yer değil, "Zaten içeridesin" kalıyor (KARAR D). | `local_places.py` |
| Nesne | `create_local_feature` model önerisini saklıyor. Durum alanı yok. Kitabı yerine koymak yalnız anlatıda kalıyor. | triage #13 |
| Bölge yolculuğu | Kanon bölgede `travel_routes` yok. `start_travel` "kapıda sor" diyor ama soran yolu öğreten kod yok. | triage #8 |
| Varış anlatımı | Dilim 3b'de model yazıyor, Python yedek (`arrival_narration.py`) | commit 87299026 |

## 3. Yaklaşımlar

**A (önerim): "Kabloları bağla, sonra genişlet".** Her dilim önce var olan motoru oyuncunun gerçek yoluna bağlar (XP kaynağı, hazırlama, iç oda), sonra en az yeni kural ekler. Büyülerde üç katman var: (1) gerçek çözücü, (2) Python sınırlarını denetler ve model anlatır, (3) dürüst "henüz yok". Artısı: en çok oynanabilirlik en az yeni kuralla gelir, kayıt şeması az değişir. Eksisi: büyülerin bir kısmı "anlatı büyüsü" kalır ve sayısal etkisi olmaz.
**B: "SRD'yi tam kur".** 0-3. seviye 183 büyü, 12 sınıfın 1-5 tablosu, bütün ölüm ayrıntıları. Eksisi: birkaç dilim sürer, para/kayıt yüzeyi çok büyür, oynayış gecikir.
**C: "Yaratımı daralt".** Desteklenmeyen sınıf ve büyüleri yaratımdan kaldır, başka bir şey yapma. Ucuz (S) ama Kadir'in "seçtiğim büyü çalışsın" beklentisini karşılamaz.
A'yı öneriyorum. C'nin bir parçasını da alıyorum: seviye tablosu olmayan sınıflar yaratımda açık bir etiket taşır (karar 5).

## 4. Dilimler

Her madde: **Bugün** · **Öneri** · **Modüller** · **Test** · **Risk (para/kayıt/Geri Al)**.

### 4A. Savaşın kapısı + ölüm denetimi + savaş parkları (ilk iş)

**4A.0 Temel çizgi + "sokakta iş haberi" senaryosu (audit #9, "Dilim 4 başında" onaylı).** Yolculuk temel çizgisi ölçülür ve deftere yazılır (bugün 69 geçti / 3 bilinen kırık: 04 x2, 20, 21). Yeni numaralı senaryo: sokakta duyulan iş haberi → günlükte iz → işi alma. Yalnız test, ürün kodu yok. Kırık çıkarsa park edilir. **S.**

**4A.1 İngilizce savaş başlangıcı (triage #19).** Bugün "I punch the guard" yeniden "kavga mı başlatıyorsun?" sorusuna dönüyor. Öneri (karar 8): yeni kelime listesi yazılmaz. Ön okuma modeli zaten `attack`/`strike` niyeti ve hedef veriyor. Satırda saldırı niyeti varsa ve oyuncu "Yes" ile onayladıysa (Dilim 3d'de eklendi) savaş açılır. Darbe sözcüğü şartı yalnız Türkçe satıra uygulanır. Modüller: `game._blow_in_the_words`, `combat_lifecycle`. Test: kırmızı önce, #012-#016'nın İngilizce satırları verbatim; yeni yolculuk "İngilizce kavga". Risk: yok. **S.**

**4A.2 Ölüm kurallarının SRD denetimi.** Var olan koda Jarvis §1.1'den oracle vakaları yazılır (`rule_oracles` deseni, K07 gibi kaynaklı yaprak): anında ölüm eşiği (kalan hasar ≥ HP maks, eşitlik dahil, örnek 12/6/18), 0 HP'de hasar = 1 başarısızlık, kritik vuruş = 2, 5 ft içinden isabet kritik olur, doğal 1 = 2 başarısızlık, doğal 20 = 1 HP, sabitlemede sayaçlar sıfırlanır, stabil kişi hasar alınca yeniden kurtarış atar, 1d4 saat sonra 1 HP, geçici HP uyandırmaz ve başarısızlığı bastırmaz, iyileşen kişi Prone kalır. Bu denetimde kod değiştirilmez. Kırmızı çıkan her vaka ayrı küçük görev olur (önce kırmızı, sonra düzeltme). Healer's Kit (Utilize ile sabitleme) envanterde yoksa park edilir. Modüller: `game.py` ölüm bloğu, `api/core_resolution.py`. Risk: kayıt (`death_state` biçimi değişmez; değişirse göç ve bağımsız inceleme). **S denetim, M düzeltmeler (sayıya bağlı).**

**4A.3 Dodge saldırı dezavantajı (audit #19).** SRD 2024: Dodge yapan saldıranı görüyorsa ve Incapacitated değilse saldırılar dezavantajlı. Öneri: `weapon_attack`'taki `can_act` koşuluna "saldıranı görüyor" olgusu eklenir. Olgu `monster_perception`/`monster_sense`'ten okunur, yeni algı kuralı yazılmaz. Test: canavar saldırısında dezavantaj, görünmez saldırganda yok. Risk: yok. **S.**

**4A.4 Kalkanı geri takma, atomik (audit #5).** Bugün iki elli silah kalkanı indiriyor (`shield_down` payı saklıyor) ama geri takma yolu yok. Öneri: "kalkanımı takıyorum" tek turda üç işi birlikte yapar: elin boş olduğunu doğrular, AC'yi saklanan paydan geri yükler, `shield_down`'ı siler. Bunlar ya hepsi olur ya hiçbiri (kayıt doğrulaması `shield_down`'a bağlı). Savaşta bir Utilize/eşya etkileşimi harcar. Modüller: `held_weapon`, `character_progression.shield_share`/`validate_armor_origin`. Test: indir-tak-kaydet-yükle-Geri Al zinciri. Risk: **kayıt + Geri Al → bağımsız inceleme, en güçlü model.** **S-M.**

### 4B. XP her yoldan + seviye

**4B.1 Savaş XP'si: kaynağı bağla.** Bugün `xp_reward` hiç yazılmıyor. Öneri: düşman savaşa girerken XP değeri **sunucu** tarafından stat bloğunun CR'sinden SRD s.256 tablosuyla atanır (`bounded_encounter` zaten `experience_points` taşıyor; kasaba kişileri için sabit SRD stat bloğu, ör. Commoner CR 0 = 10, Guard CR 1/8 = 25). Model hiçbir zaman rakam vermez. Atama, `award_defeated_combat`'ın okuduğu tek yerde yapılır. Test: yolculuk 20'nin işareti kalkar. Yeni birim: CR tablosu, CR 0'ın 0 ya da 10 olması stat bloğuna göre. Risk: **kayıt** (XP makbuzu, seviye). Geri Al: XP veren tur geri alınınca XP ve seviye eski hâline döner, tekrar oynayınca bir kez ödenir. Bunun testi zorunlu. **M.**

**4B.2 "Başka biçimde etkisizleştirme" (SRD s.256, doğrulandı).** Bayıltılan, teslim olan ya da kaçan düşman da "yenildi" sayılır. `xp._is_defeated` bugün yalnız ölü / 0 HP'yi sayıyor. Öneri: `knocked_out`, `surrendered`, `fled` sonuçları `_DEFEATED`'e eklenir. Bunlar savaşın kendi kayıtlı sonuçlarıdır, metin okunmaz. Karar 4: kaçan düşman sayılsın mı? **S.**

**4B.3 Sıradan iş teslimi: XP + haberci (audit #8, "Dilim 4" onaylı).** Bugün `thread_catalog` işleri teslim edilince XP vermiyor ve haberci gelmiyor (Dilim 3 tasarım §2.8'in teslim yarısı). Öneri: iş tesliminin motor makbuzu (bugünkü ödeme makbuzu) XP'yi de tetikler. Miktar iş katmanına göre sabittir ve "masa kuralı" diye etiketlenir (karar 4). İş sahibi orada değilse ödülü haberci getirir; zamanı `scheduled_events` belirler, yeni zamanlayıcı yazılmaz. Modüller: `thread_catalog`/`world_threads`, `xp`, `scheduled_events`. Test: yeni yolculuk "iş teslimi → haberci → para + XP → kaydet/yükle → Geri Al". Risk: **para (ödül) + kayıt + Geri Al → MONEY grubu ve bağımsız inceleme.** **M.**

**4B.4 Seviye atlama anı.** Motor ve ekran var. Öneri: eşik geçince anlatıcı bunu sinematik söyler (olgu: yeni seviye, kazanılan HP, açılan özellik). Ekranda "seviye atlama hazır" görünür. Seçim (ASI, alt sınıf) yalnız ekrandan yapılır, model seçemez. `MAX_LEVEL=5` kalır (karar 5). Test: Carius'un 3'ten 4'e geçişi gerçek yolla (savaş XP'si → önizleme → uygulama → kayıt). **S-M.**

**4B.5 Görev kabulü (triage #2a, BY-DESIGN).** Görev yalnız kabulle günlüğe girer, bu tasarım gereği böyle. İngilizce kabul ("Of course") Dilim 3d'de `_CLAIM_ACCEPTANCE_RE`'ye bağlandıysa yeniden test edilir, bağlanmadıysa 4A.1 ile aynı yolla ele alınır. Kural değişmez. **S (yalnız test).**

### 4C. Büyü çekirdeği

**4C.1 Hazırlama.** Bugün Wizard/Cleric/Druid `prepared: []`. Öneri (karar 7): (a) Yaratımda hazırlanmış liste **oyuncuya seçtirilir**. Wizard 4 büyüyü kitabındaki 6 büyüden, Cleric 4 büyüyü listeden seçer (SRD s.77, s.36). Motor uydurmaz. (b) Long Rest bitince "hazırlık" penceresi açılır: Wizard kitabından istediği kadarını, Cleric listesinden istediği kadarını, Paladin bir tanesini değiştirir. Pencere hem panelden hem düz yazıdan ("Magic Missile ve Shield'ı hazırlıyorum") açılır. Düz yazı yeni kelime listesiyle değil, ön okumanın `prepare` niyetiyle okunur. Savaşta pencere açılmaz. (c) Wizard'ın kitabı ayrı alan olur (`spellbook`). Modüller: `spell_scope.initialize/validate`, `hit_dice` dinlenme penceresi deseni, `character_progression.rest_recovery`, web. Risk: **kayıt göçü.** `spellcasting_v1` anahtar kümesi sabit doğrulanıyor. Eski Wizard kayıtları `prepared: []` ile yüklenir ve ilk açılışta hazırlık penceresine düşer. Göç hiçbir zaman büyü seçmez. `save_migration` + bağımsız inceleme. **M.**

**4C.2 Üç katmanlı büyü.**
1. **Gerçek çözücü** (zar, yuva, hasar, iyileşme, durum): bugünkü 4 büyüye, yaratımda sunulan ve savaşta sayı değiştiren SRD büyüleri eklenir. Önerilen ilk set (karar 6): Ray of Frost, Guiding Bolt, Healing Word, Shield, Sleep, Bless, Burning Hands, Thunderwave. Her biri SRD satırıyla oracle testi alır. "Turda tek yuva" ve konsantrasyon (DC = max(10, hasarın yarısı), en çok 30) motorda yoksa ilk görevde eklenir.
2. **Anlatı büyüsü** (Mage Hand, Minor Illusion, Light, Prestidigitation, Guidance, Message, Thaumaturgy, Druidcraft): Python yalnız sınırı denetler: büyü biliniyor mu, bileşen ve el durumu, menzil, yuva harcamaz. Sonuç olarak bir "büyü olgusu" yazar (ne, nereye, ne kadar sürer). Model bu olgunun üstüne anlatır. Para ya da eşya hareket ettiremez, hasar veremez, zar istemez. Nesneye etki 4D.2'deki nesne durumu üstünden kaydedilir. Mage Hand 10 lb sınırını taşıma kuralından okur. Ek model çağrısı yoktur, tur anlatıcısı yazar.
3. **Henüz yok**: listede olup iki katmana da girmeyen büyü. Oyuncu Türkçe ve nedeniyle "bu büyü henüz motorda yok" görür. Sistem hatası gibi değil.
Modüller: `spell_registry` (katman bilgisi `spell_state`'e eklenir), `spell_scope`, `spells.classify_cast_phrase`, `refusals`. Risk: kayıt (yuvalar zaten kayıtlı), Geri Al (yuva harcayan tur geri alınınca yuva geri gelir; bugünkü test deseni). **L.**

**4C.3 Wizard ve Cleric seviye tabloları (1-5).** Yuva tablosu Jarvis §3.4'ten. Wizard: Arcane Recovery, seviye başına kitaba 2 büyü. Cleric: Divine Order seçimi, Channel Divinity. Alt sınıf seçimi seviye 3'te yalnız SRD'deki alt sınıftır (Evoker / Life Domain). Diğer 4 büyücü sınıf (Bard, Druid, Ranger, Warlock) yaratımda "seviye atlamaz (deneysel)" etiketi taşır (karar 5). Modüller: `class_progression/` (sorcerer/paladin deseni). Risk: kayıt (seviye ve yuva önbellekleri `validate_saved`'de). **L.**

### 4D. Yer ve nesne

**4D.1 Han odası ayrı yer (KARAR D).** Öneri: oda kiralanınca (bugünkü ödeme makbuzu) hanın iç odası `local_places._add_inner_room` deseniyle bir kez açılır (`inner_of` = han). "Odama çıkıyorum" oraya gider, kiralık değilse "önce barmenle konuşman lazım" der. Odada uyumak Long Rest yolunu kullanır. Kira süresi bitince oda kilitlenir, kayıt silinmez. Model odayı ilk girişte sinematik anlatır. Para okunur, para hareket etmez. Modüller: `local_places`, `grounded_action` (iç oda yürüyüşü), `economic_actions` (yalnız okuma). Test: yeni yolculuk "oda kirala → çık → uyu → in → kaydet/yükle → Geri Al". Risk: kayıt (yeni yer kaydı), Geri Al (kira turu geri alınınca oda da kalkar). **M.**

**4D.2 Nesne durumu (triage #13).** Öneri: `features` kaydına kısa bir `state` alanı eklenir. Değerler sabit küçük bir küme: yerinde / alındı / açık / kapalı / kırık / yerine kondu. Model anlatı önerisinde `feature_state` değişikliği önerir. Python, nesne o yerde mi, oyuncu orada mı ve geçiş mantıklı mı diye bakar, uygunsa kaydeder. Yeniden girişte sahne metni sabit eşya yazısını değil durumu okur. Kelime listesi yoktur. Modüller: `game.create_local_feature`, sahne/varış olguları (`arrival_narration.facts`). Test: Ovrak kitabı vakası verbatim, yeniden giriş tutarlı. Risk: kayıt (yeni alan, eski kayıtta yok = "yerinde"). **M-L.**

**4D.3 Neverwinter Wood yolu (triage #8).** (a) Kapıda sorulan yol bugün çıkmaza giden bir ipucu (STILL-BROKEN, S). Öneri: kanon bölgeye tek bir `travel_routes` kaydı eklenir (Neverwinter → Neverwinter Wood, `local_adventure_catalog` deseni). Kapıdaki muhafıza sormak bu yolu "bilinen" yapar. (b) İngilizce "leave through the north gate" çıkış sayılmayınca anlatıcı olmayan bir yürüyüşü anlatıyor. Bu, anlatı doğruluğu sorunu. 4A.1'deki niyet yolu kullanılır. Risk: kayıt (yolculuk durumu). **S-M.**

**4D.4 (isteğe bağlı) Bayat sahne (triage #16).** `public_scene_projection` açılış metnini sonsuza dek döndürüyor. Öneri: sahne satırı saat değişince modelden yeniden yazılır, yedek olarak zaman satırı kalır. Dilim 3d'de çözüldüyse düşer. **S.**

## 5. Kapsam dışı (önerim: Dilim 5)

- **Zanaat (gerçek sipariş):** para + zaman + envanter + teslim bir arada. Kendi para tasarımı ve bağımsız incelemesi gerekir. Doğruluk kartındaki "sipariş yok" olgusu yeterli. **L.**
- **Yeniden yüklemeden sonra Geri Al:** tur öncesi anlık görüntünün kayda yazılması gerekir. Bu kayıt biçimi değişikliği, kayıt boyutunu da iki katına çıkarır. Bugünkü metin dürüst, para güvende. **L, en riskli kalem.**
- **Tanıma kalıntıları (audit #22), N1/I1 (#23), "Yolcu" adı, 19 silahın Türkçe kökü, "hana gitmiyorum" (#27):** tek paket "bellek ve dil cilası" görevi olur (Hız kuralı 5). Dilim 4 sonuna ya da 5'e konur, sahipsiz kalmaz.
- **Kalan 6 sınıfın seviye tabloları, 2-3. seviye büyülerin çoğu, Fighter dışı alt sınıflar.**

## 6. Doğrulama (CLAUDE.md ile uyumlu)

- **Her görev:** önce kırmızı test, sonra düzeltme. Yeni kampanya kuran testler `fixed_town`/`campaign_seed` ile sabitlenir. Hedefli testlere sabit komşu seti girer: `test_journey_runner`, `test_journey_report`, `test_journey_schema`, `test_journeys`. Her yeni numaralı senaryonun türü rapor tablosuna eklenir (sıradaki boş numaralar 39'dan başlar).
- **Kaynaklı kurallar:** ölüm, XP tablosu, yuva tabloları ve her yeni çözücü, Jarvis raporundaki sayfa numarasıyla oracle testine girer (`rule_oracles` deseni). Homebrew sayılar ayrı testte "masa kuralı" adıyla sabitlenir.
- **Para/kayıt/Geri Al'a dokunan görevler** (4A.4, 4B.1, 4B.3, 4C.1, 4C.3, 4D.1, 4D.2): bağımsız inceleme yapılır, en güçlü model kullanılır. Her birinde zincir testi var: işlem → kaydet → yükle → Geri Al → yeniden oyna, bir kez uygulanır. 4B.3'te MONEY grubu koşar.
- **Hızlı katman:** görev içinde yeni testler ve komşu seti koşar. Uzun set görev sonunda bir kez koşar. **Ara kapı:** 4B sonunda tam paket. **Dilim sonu:** tam paket + bütün dal incelemesi (en güçlü model) + yolculuklar (0 yeni kırık; 20'nin işareti kalkar).
- **Gerçek zincir** (`journey_real.py`): önce maliyet tahmini, koşu başına en çok 100 çağrı, her senaryo 3 kez, kapı 2/3 (Dilim 3'ün önerdiği eşik, karar 12). Önerilen yeni ikizler: rc13 İngilizce kavga + XP, rc14 anlatı büyüsü (Mage Hand: model hasar, para ya da eşya uydurmamalı, sıfır tolerans), rc15 han odası. Sıfır tolerans: modelin söylediği rakamla para, HP ya da XP değişmez.
- **Ledger:** `.superpowers/sdd/DILIM4_PLAN_<tarih>/progress.md`. Görev başına süre, düzeltme turu, Ruling'ler ve parklar buraya yazılır.

## 7. Risk özeti

| Risk | Nerede | Önlem |
|---|---|---|
| XP iki kez ödenir / Geri Al'da kalır | 4B.1, 4B.3 | makbuz kimliği (`combat:<tur>:<idler>`, `quest:`), Geri Al zincir testi |
| İş ödülü yanlış ya da çift | 4B.3 | bugünkü teslim makbuzu tek kaynak, MONEY grubu |
| Eski kayıt yüklenmez | 4C.1, 4C.3, 4D.2 | `save_migration` + eski kayıt fikstürleri, göç hiçbir zaman seçim uydurmaz |
| AC/kalkan tutarsızlığı | 4A.4 | tek atomik yol, `shield_down` doğrulaması |
| Anlatı büyüsü hileye döner ("Mage Hand ile keseyi alıyorum") | 4C.2 | büyü olgusu para/eşya taşıyamaz. Hırsızlık niyeti bugünkü çalma yoluna (zar) gider |
| Model çağrısı bütçesi | 4B.4, 4C.2, 4D.1 | yeni çağrı yok, tur anlatıcısına olgu eklenir. Gemma istem boyu ölçülür |
| Seçilip kullanılamayan sınıf | 4C.3 | yaratımda açık etiket |

## 8. Doğrulanmayanlar

- Kasaba kişilerinin (muhafız, ayyaş) hangi SRD stat bloğunu kullandığı. `bounded_encounter` dışında CR alanı görülmedi. 4B.1'in ilk adımı bunu sayar.
- `_capture_session`'ın XP makbuz listesini ve `spellcasting_v1`'i kapsadığı. Büyük olasılıkla kapsıyor (karakter + dünya), test edilecek.
- Ölüm kodunun SRD vakalarından hangilerini zaten geçtiği (4A.2 bunu ölçer). Bugün hiçbirine "kırık" denmez.
- Dilim 3d'nin İngilizce kabul ve bayat sahne durumu (3d dalı birleşince yeniden okunur).
- Yaratımın her büyücü sınıfa hangi büyüleri sunduğu (SRD dışı büyü sunuyorsa 4C'de daraltılır).

## 9. Kadir'in kararları

1. **Dilim 4 kapsamı ve sıra.** Önerim: 4A → 4B (ara kapı) → 4C → 4D; zanaat ve "yüklemeden sonra Geri Al" Dilim 5'e. Alternatifin maliyeti: zanaatı eklemek dilime bir para alt dilimi ekler (L), büyüyü öne almak XP'yi test edilemez bırakır. Boyut: dilim toplamı **L**.
2. **Ölüm kipleri.** Önerim: yeni kip yok. NORMAL / PERMADEATH (varsayılan) / IRONMAN kalır, ekranda Türkçe açıklama netleşir. Jarvis'in "Hardcore (2 başarısızlık)" seçeneği eklenmez. Alternatif: 4. kip olarak Hardcore (S, ama kayıt doğrulaması, yaratım ekranı ve test yüzeyi büyür). Ayrıca son çağrı bugün %5 (yalnız doğal 20). Jarvis'in "İkinci Şans"ı ise kampanyada bir kez kesin kurtarma. Önerim: %5 kalsın. Alternatif S. Boyut: **S**.
3. **NPC'ler 0 HP'de.** Önerim: SRD'ye uyulur. Yaratıklar 0 HP'de ölür, yakın dövüşte oyuncu bayıltmayı seçebilir (var). Önemli NPC'lere ölüm kurtarışı verilmez. Alternatif: adlı NPC'lere ölüm kurtarışı (M, dünya tepkileri ve cesetle ilgili testler değişir). Boyut: **S**.
4. **XP dağıtımı ve savaş dışı XP (homebrew, SRD'de doğrulanmadı).** Önerim: solo oyunda ödülün tamamı oyuncuya gider (etiketli masa kuralı). Bayıltma, teslim alma ve kaçırma "etkisizleştirme" sayılır ve CR XP'sini verir. Sıradan iş teslimi sabit XP verir (öneri: küçük iş 25, orta 50, tehlikeli 100). Kontrol başına XP yok, milestone yok. Alternatif: kaçırmayı saymamak (S, daha sıkı) ya da milestone (M, SRD dayanağı yok). Boyut: **M**.
5. **Seviye üst sınırı ve sınıflar.** Önerim: `MAX_LEVEL=5` kalır. Dilim 4'te Wizard ve Cleric tablosu eklenir. Bard, Druid, Ranger ve Warlock yaratımda "seviye atlamaz (deneysel)" etiketi taşır. Alternatif: dördünü de eklemek (her biri M-L, dilim ikiye katlanır) ya da bu dört sınıfı yaratımdan kaldırmak (S, seçenek kaybolur). Boyut: **L**.
6. **Büyü kapsamı.** Önerim: üç katman (çözücü / anlatı büyüsü / henüz yok). İlk çözücü seti: Ray of Frost, Guiding Bolt, Healing Word, Shield, Sleep, Bless, Burning Hands, Thunderwave, mevcut 4'e ek. Mage Hand ve Minor Illusion anlatı katmanına girer. Alternatif: yalnız çözücü, anlatı katmanı yok (Mage Hand "henüz yok" kalır) ya da 27 cantrip'in hepsine çözücü (L+). Boyut: **L**.
7. **Hazırlama.** Önerim: yaratımda oyuncu seçer, motor uydurmaz. Long Rest sonunda hazırlık penceresi panelden ve düz yazıdan açılır. Wizard kitabı ayrı alan olur. Eski kayıtlar ilk açılışta pencereye düşer. Alternatif: yalnız panel (S-M, ama "hazırlıyorum" yazmak yine reddedilir) ya da hazırlamasız "bütün bildiğin büyüler hazır" (S, SRD dışı, homebrew etiketi gerekir). Boyut: **M**.
8. **İngilizce girdi ve savaş.** Önerim: Dilim 3d'nin (b) kararı savaş başlangıcına genişler. Ön okumanın saldırı niyeti ve onay yeterli, İngilizce kelime listesi eklenmez. Alternatif: İngilizce için tek satırlık uyarı (S) ya da tam eşitlik (L). Boyut: **S**.
9. **Han odası ayrı yer (KARAR D).** Önerim: evet. İç oda düzeneğiyle, kiralayınca açılır. Alternatif: "Zaten içeridesin" kalır (0 maliyet, QA şikâyeti sürer). Boyut: **M**.
10. **Nesne durumu.** Önerim: küçük sabit durum kümesi, model önerir, Python kaydeder. Alternatif: anlatıda kalsın (çelişki sürer) ya da serbest metinli durum (doğrulanamaz, önermiyorum). Boyut: **M-L**.
11. **Neverwinter Wood.** Önerim: tek kanon yol + kapıda sorunca öğrenme + ipucu düzeltmesi. Alternatif: yalnız ipucu metnini düzeltmek (S, yolculuk yine olmaz). Boyut: **S-M**.
12. **Gerçek zincir kapısı ve bütçe.** Önerim: üç yeni ikiz (rc13-15), her biri 3 koşu, kapı 2/3, koşu başına ≤100 çağrı, önce tahmin. Toplamın birkaç USD'yi aşması beklenmiyor. Alternatif: 3/3 kapı (daha sıkı, Haiku dalgalanmasıyla tekrar koşu ihtiyacı doğar). Boyut: **S**.
13. **Yeniden yüklemeden sonra Geri Al.** Önerim: böyle kalır (metin dürüst), Dilim 5'te ayrı tasarım yapılır. Alternatif: Dilim 4'te kayda tur öncesi görüntü yazmak (L, kayıt biçimi ve boyutu değişir, en riskli yüzey). Boyut: **L** (yapılırsa).
14. **Zanaat.** Önerim: Dilim 5. Alternatif: Dilim 4D'ye "demirciye sipariş: öde, bekle, al" (L, para + zaman + envanter, ayrı bağımsız inceleme). Boyut: **L**.
