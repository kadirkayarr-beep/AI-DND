# Oynayış notları: Faz 0 (2026-11-12)

Oynayan: Kadir. Süre hedefi: 30 dakika. Sürüm: `main` (a3ff982 ya da sonrası). Model: bulut zinciri (Gemini, sonra Haiku).
Karakter: Carius, Human Fighter, seviye 3, Soldier geçmişi, Champion.

Nasıl not alınır: oynarken kısa yaz, cümleyi düzeltme. Rahatsız eden şeyde mümkünse yazdığın cümleyi ve oyunun cevabını aynen kopyala.

## 1. Başarı ölçüsü (oynayış bitince işaretle)

**Kadir beyanı (2026-11-12, 21:01):** yaklaşık 30 tur oynandı; dikkat yalnızca arayüzdeydi. İz, peşine düşme, seçim sonucu ve "şimdi ne olacak?" için cevap: "o kadar oynamadım". Hüküm verilmedi.
**Sonuç:** başarı ölçüsü bu oynayışta SINANMADI. Faz 0 kapısı açık kalır. Bu oynayışın çıktısı arayüz bulgularıdır (6-8. bölümler). Ölçü, arayüz temizliği bittikten sonra ayrı bir 30 dakikalık oynayışla sınanacak.

- [ ] En az 2 gerçek iz buldum. Hangileri:
- [ ] Birinin peşine düştüm. Hangisi:
- [ ] Bir seçimimin sonucunu gördüm. Ne oldu:
- [ ] "Şimdi ne olacak?" dedim. Ne zaman:

## 2. Denenecek üç şey (karar listesinden)

1. Bir muhafızla konuşurken şuna benzer bir cümle yaz: "Evet, bana muhafızdan bahset." Kavga başladı mı? (A3)
   Sonuç:
2. "Muhafızı itiyorum." yaz. Oyun kavga isteyip istemediğini sordu mu? (D-021)
   Sonuç:
3. Savaştan sonra iyileşmeyi dene (dinlenme, iksir, şifacı). Takıldığın yer oldu mu?
   Sonuç:

Not: C4 (büyüyle hırsızlık cümlesi) ve D-056 (savaş dışı iyileştirme büyüsü) büyücü karakter ister; Carius ile denenemez. Ayrı kısa bir oynayışa bırakıldı.

## 3. Rahatsız edenler (en çok 10, önem sırasıyla)

| # | Ne yazdım | Oyun ne dedi / ne yaptı | Neden rahatsız etti |
|---|---|---|---|
| 1 | | | |
| 2 | | | |
| 3 | | | |
| 4 | | | |
| 5 | | | |
| 6 | | | |
| 7 | | | |
| 8 | | | |
| 9 | | | |
| 10 | | | |

## 4. Hoşuma gidenler

-

## 5. Hüküm (tek cümle)

"Devam ederdim" mi, "etmezdim" mi? Neden:

## 6. Teknik (ajan doldurur)

- Açılan sürümün commit'i: a3ff9828 (origin/main, PR #33), klasör `C:\Users\Kadir\Desktop\AI - DND` (dal dev/ai-dnd, main'e hızlı ileri alındı).
- Başlatma: `start_local.ps1 -LocalPlay`, adres http://127.0.0.1:22785/ai-dnd-experience/ (API :8008). Kayıt veritabanı yeni: `%LOCALAPPDATA%\AI-DND\faz0-20261112\faz0.sqlite3` (eski local-play.sqlite3'e dokunulmadı).
- Model zinciri: gemini-3.5-flash-lite, claude-haiku-5-5, gemma4-12b-dm (yerel, son yedek).
- Duman testi (ayrı geçici sunucu, :8009, ayrı veritabanı, kapatıldı): kampanya açıldı, 1 tur 10 sn'de cevap aldı; 3 model çağrısı (gemini cevapladı, bir gemini atlandı, haiku cevapladı).
- Yeniden başlatma (13:50): ilk sunucular (13:22) main çekilmeden açılmıştı; süreç ağaçları kapatıldı, `start_local.ps1 -LocalPlay` ile (aynı `faz0.sqlite3`) yeniden açıldı. Doğrulama: klasör `AI - DND` HEAD a3ff9828 = origin/main, izlenen dosyada değişiklik yok, API (pid 5904) ve arayüz (pid 25844) 13:50'de HEAD'den sonra başladı, sağlık yanıtı zinciri gemini-3.5-flash-lite, claude-haiku-5-5, gemma4-12b-dm.
- Çağrı sayacı başlangıcı: `%LOCALAPPDATA%\AI-DND\model-usage.jsonl` 1194 satır (ilk not); yeniden başlatmada 1201 (+7, oynayıştan önce). Oynayış farkı 1201'den sayılacak. Bitince yazılacak.
- Tahmini harcama (30 dk): yaklaşık 40 tur x 2-3 çağrı = 80-120 çağrı, yaklaşık 0,4 milyon girdi token; çoğu Gemini; en kötü hâlde hepsi Haiku olsa 1 USD altında. Günlük 3 USD sınırı aşılmaz.
- Ajan test oynayışı (Kadir'in isteğiyle, ayrı kopya :8009/:22786, ayrı veritabanı `%LOCALAPPDATA%\AI-DND\ajan-test-20261112\ajan.sqlite3`, sonra kapatıldı; Kadir'in oyununa dokunulmadı): Carius (Human Fighter, Soldier) UI'dan kuruldu, ~30 tur oynandı. Çağrı: 46 satır (gemini 38 [32 cevap, 6 atlandı], haiku 6 [4 cevap], gemma 2 cevap); ~172 bin girdi, ~10,6 bin çıktı token. Yeniden başlatma sayacı 1201 → test öncesi 1209 → test sonrası 1255. **Kadir'in oynayışı için sayaç başlangıcı: 1255.**
- Ajan test bulguları (park, düzeltilmedi):
  1. [YANLIŞ BULGU, düzeltildi] Ajan "kurulumda seviye 3 seçilemiyor" demişti. Kadir'in ekran görüntüleri sınıf seçildikten sonra çıkan "Başlangıç seviyesi" açılır listesini (1-5) gösteriyor; ajan sınıf listesini kaydırılmış hâlde gördüğü için kutuyu kaçırdı. Seviye 3 kurulumda seçilebilir.
  2. "Söyle" modu konuşma açılmadan çalışmıyor: "Burada konuşabileceğin kimse yok." (muhafız yanında), "görünür bir dükkân ya da dükkâncı yok" (demirci sahnede). "Yap" ile konuşma açılınca çalışıyor.
  3. A3 sonucu: muhafızla "Evet, bana muhafızdan bahset." kavga başlatmadı. D-021: "Muhafızı itiyorum." onay sormadan saldırıya döndü (muhafız kılıca el attı); özür dileme yatıştırdı.
  4. İş zinciri çalıştı: demirci → Vimeron'a teslim, +25 XP, 13 bakır kesede. Ama metin Vimeron'a "Ortada sana verilecek bir ödül yok" dedirtiyor (kesedeki 13 bakırla çelişki).
  5. Silinmiş isim izi: Vimeron reddediyor; "Etrafıma/ipucu" sorusu ("Anlatıcıya Sor") hep "söylentiler belirsiz"; Algı denemesi zar/sonuç göstermeden "Öyle olsun bakalım."
  6. Han/meyhane yok: "içeri girip içecek" -> "Kime vermek istediğini anlayamadım" (4D han odası planlı).
  7. Metinle satın alma döngüde (satıcı "30 bakır öde" der, ödemez); sağ panelden Onayla çalışır, 30 bakır düşer.
  8. Kısa dinlenme: "en az bir saat" kuralı; sonra "bu türün kısa dinlenmeyle yenilenen yeteneği yok" (oyuncuya "tür" dili).
  9. Okunabilirlik (hesapla ölçüldü): ana "Gönder" düğmesi 3,38:1, "Kartı hazırla" 2,83:1 (eşik 4,5); birçok etiket 8-10 px; sağ panel dar, fiyat satırları sütunda bölünüyor; hikâye penceresi küçük, yazı çok büyük; bazı onay kutuları ve düğmeler erişilebilir ad taşımıyor; seçilebilir beceri kutuları devre dışı gibi soluk görünüyor.
  10. Girişte Carius portresi var (P1 dalı main'de değil; bu sınıf/tür portresi main'de). Yeni macera ekranında panel taşıyor (isim "CA/RIU/S" bölünüyor, iç kaydırma çubuğu beyaz) — 1024x768 panede görüldü.
  11. Anlatım: "Sen: “…”" oyuncu cümlesi yankılanıyor; "Kollarına sarak" yazım hatası; kapı/karakolda "haberci kalabalığın arasından geçer" (yer dışı ambiyans).
- Ajan arayüz turu (2. kopya, :8009/:22786, `ajan-test2-20261112`, kapatıldı; 1 model çağrısı; **Kadir'in oynayışı için sayaç başlangıcı: 1256**). Düzeltmeler: yukarıdaki madde 9'daki "Gönder 3,38:1" boş kutuda devre dışı düğme ölçümüydü, bulgu değil; madde 10'daki "taşan panel" 1024x768 pane ve yakalama geçişlerinden etkilendi, yalnız aşağıdaki 1280'de yeniden üretilen hatalar geçerli. Ekran görüntüsü geçişler sırasında yanıltabilir (tema geçişi vb.); bunlar bulgu sayılmadı.
  Yeni, 1280 genişlikte doğrulanan bulgular:
  A. "Yeni macera" onay ekranında `.reveal-actions` (yapışkan, altın zemin) istatistik kutularının üstüne biniyor; içindeki "Bu yolculukta sana adın…" cümlesi 1,09:1 kontrastla okunmuyor; Macerayı aç düğmesi yetenek değerlerinin üstünde duruyor. Kart sabit yükseklikte iç kaydırmalı; kaydırma çubuğu beyaz (tema dışı).
  B. Karakter sayfasında İngilizce büyü adları Türkçe büyük harfle yanlış yazılıyor: "VİCİOUS MOCKERY", "MİNOR ILLUSİON", "DİSSONANT WHİSPERS", "HEALİNG WORD"; günlükte "NEVERWİNTER". Eşya listesinde aynı eşya iki dilde çift: "Lavta (Lute)" ve "Lavta (Müzik Aleti)"; "Meç (Rapier)" yarı çeviri.
  C. Yazı boyutu: kurulum adım etiketleri ve oyun etiketleri 8-10 px (kontrast iyi, boyut küçük). Kurulumda adım butonlarında devre dışı olanlar 2,6:1.
  D. Hikâyede geçen kişi (at arabası sürücüsü) oyunda gerçek kişi değil: "Şu an yakınında kimse görünmüyor", savaşa girilemedi. Sağ panel "Dikkatini çeken" hikâye cümlesini tekrar ediyor.
  E. Telefon (375x812): düzen düzgün (alt gezinme, tek sütun, yatay taşma yok); okuma ayarı paneli kapalıyken ekran dışında duruyor (sorun değil).
  F. Çalışanlar: Karakter sayfası, Dünya (Dünya/Kişiler/Günlük/Çatışma), Görünüm (Gece/Gündüz/Sistem, efekt, mürekkep hızı, Yüksek kontrast, Disleksi yazı tipi), Gündüz teması (oturunca düzgün), Kaydet ("Macera kaydedildi"), Geri Al (onay soruyor, "Son tur geri alındı"), kayıt ekranı ve Maceraya devam et.
  Denenmedi: savaş ekranı (hedef yok), Yüksek kontrast ve Disleksi anahtarlarının etkisi, Puan satın alma, "Köken için öneri al", seviye atlama, ölüm ekranı, Macerayı sil.
- Kadir'in ekran görüntüsünden (Karakter sayfası penceresi), ajanın kaçırdığı bulgular:
  G. Pencere üst bandı: geniş, boş bir "YOLCU" bandı içinde yalnız küçük bir × kutusu; gerçek başlık ("Yolcu kaydı") bandın altında. Bant içeriğin üstüne yapışık; kaydırırken arkasından geçen içerik kesiliyor, bandın kenarında yarım kutu çizgileri görünüyor. Dikey yer boşa gidiyor.
  H. Kaydırma çubuğu: koyu temada parlak beyaz tarayıcı varsayılanı; tema dışı, metinden dikkat çekiyor. Karakter sayfası, Dünya, Görünüm ve yeni macera onay penceresinde aynı.
  I. Aynı pencerede iki metin rengi: oyuncunun yazdığı Görünüş ve Kişilik metni neredeyse beyaz, "Kayıtta yok" ve diğer metinler gri. Ölçülmedi.
  Not: Kadir "daha kaçırdığın çok şey var" dedi; ajanın tur taraması eksik. Kadir gösterdikçe buraya eklenecek.
- Kadir'in açılış ekranı kararı (ekran görüntüsü ile, 12 Kasım; uygulanmadı, Faz 2 tasarım girdisi):
  1. "Bir hikâyeye sessizce adım at." metni gereksiz ve hikâyeyle alakasız: kaldırılacak.
  2. Düğmelerin altındaki bilgi kutusu: başında "i" harfi görünüyor (bilgi simgesi bozuk, harf olarak çiziliyor) ve altındaki "Bu giriş ekranında kayıtlı kampanyanı sürdürebilir…" metni gereksiz: kaldırılacak.
  3. "HESABIN VE KAMPANYALARIN Gerçek oyun, güvenli oturumunla açılır. / Yol açık." kutusu komple gereksiz: kaldırılacak.  Hedef: ekran olabildiğince sade. Yalnız "Unwritten" (oyunun logosu), "Maceraya devam et" ve "Yeni macera". Logo ileride yeniden tasarlanacak (animasyonlu).
  Yeni özellik isteği (Kadir): "Maceraya devam et" ya da "Yeni macera" tıklanınca animasyon çalışır: Ouroboros logonun etrafında döner, yükleme ekranı gibi; bittiğinde oyun açılır. Zamanlaması: şimdi değil, logo tasarımı ile birlikte.
  Genel ilke (Kadir): gereksiz açıklama metni, ikincil kutu ve süs eklenmez; ekran ne yapacağını kendisi söyler.
  Çalışma kuralı (Kadir, 12 Kasım): Kadir yalnız ana fikri söyler, her öğeyi tek tek işaretlemez. Söylemediği benzer yerler için "ayrıca karar gerekli" yazılmaz; ana fikir bütün arayüze uygulanır (aynı türden gereksiz metin, kutu, tema dışı bileşen her ekranda aranır ve kaldırılır/uyarlanır). Gerçekten belirsiz ya da geri dönüşü zor bir şeyse tek satırla sorulur.
- Kadir'in karakter kurulumu kararları (ekran görüntüleri, 12 Kasım; uygulanmadı, Faz 2 tasarım girdisi):
  J. Gereksiz bilgi kalabalığı kaldırılacak: üst orta "D&D 2024 KURALLARI İLE KARAKTER YARATIMI" şeridi, "Karakter defteri · Seviye 1" etiketi, rastgele düğmenin yanındaki "Rastgele bir karakter seçilir… Başlangıç seviyesi: 1." metni (ayrıca temadaki yazı tipinden farklı ve büyük; seviye 5 seçiliyken hâlâ "1" yazıyor, tutarsız), seviye kutusundaki uzun açıklamalar ("Barbar başlangıç seviyesi 5 — alt sınıf, İlkel Bilgi…", "9 özellik / 10 özellik henüz oyunda tam işlemiyor", "Normal başlangıç ekipmanı korunur… Can ve XP sunucu tarafından oluşturulur"), küçük etiket yazıları. İlke: gereksiz bilgi istemiyorum.
  K. Tema dışı beyaz kaydırma çubuğu ve altta yapışık "İlerlemek için bir sınıf seçin. / Sonraki adım" çubuğu kaldırılacak/yeniden tasarlanacak.
  L. Karakter portreleri temaya uygun, tek tutarlı stilde olacak ("Flux'un yaptığı gibi"; mevcut görseller örnek). Portre P1 dalı ile birleştirilecek.
  M. Cinsiyet seçimi yok (ajan 8 adımda doğruladı: Kimlik adımında yalnız ad, yönelim, diller, köken/görünüş/kişilik/geçmiş metni). Eklenecek.
  N. Adım sırası: Tür → Sınıf → Geçmiş olacak (şu an Sınıf → Geçmiş → Tür). Risk: İnsan "ek başlangıç hüneri" geçmiş hüneriyle aynı olamaz ve geçmişin +2/+1 nitelik artışı tür ile birleşir; tür önce seçilirse bu bağımlılıklar geçmiş adımında doğrulanmalı. Motor tarafı (starting_level, doğrulayıcılar) sıraya bağlı olmamalı; yazılmadan önce doğrulanacak.
  O. Rastgele düğmesi (Kadir, 12 Kasım; uygulanmadı): "Rastgele karakterle macera oluştur" düğmesi ve yanındaki metin kalkar. Yerine yalnız bir zar simgesi gelir; tıklanınca küçük bir zar animasyonu döner. Zar yalnız bulunduğu adımı rastgele doldurur (tür için ayrı, sınıf için ayrı, geçmiş için ayrı zar); bütün karakteri değil. Açıklama yazısı yok, zar zaten rastgele olduğunu söyler. Not: tek tıkla tam karakter yolu kalkar; adım içi rastgele seçim o adımın bağımlılıklarına uymalı (ör. İnsan'ın ek hüneri geçmiş hüneriyle aynı olmamalı).
- Oynayış sırasında hata ya da çökme: (Kadir oynayınca)
- Seviye 3: motor Fighter için başlangıç seviyesi 3'ü destekliyor (starting_level 1-5, FighterLevelChoices); karakteri Kadir arayüzde kendisi kurar, ekipmanı da orada seçer.

### 6b. Faz 0 çağrı sayısı ve harcama (Kadir "Bitti" dedi, 2026-11-12)
`model-usage.jsonl`: başlangıç 1256 satır, şimdi 1268; fark 12 çağrı, hepsi yerel Gemma (`answered`), 43.806 giriş ve 3.026 çıkış token'ı. Ücretli sağlayıcı (Gemini, Haiku) çağrısı yok, yani Faz 0'da gerçek harcama 0 USD. Not: bu 12 çağrı benim ayrı kopyamdaki denemelerin; Kadir'in kendi oyunundan kayıt görünmüyor (başka dosya/yol olabilir, doğrulanmadı).

## 7. Ajan incelemesi (12 Kas 2026, ayrı kopya 8009/22786, yalnız Gemma; hepsi "yeniden üretildi")

Kontrol edilenler: ana ekran, yaratma adım 1-8, açılış (reveal) ekranı, oyun ekranı, Karakter/Dünya/Görünüm/Kaydet, Gece teması, mobil 375, Maceraya devam et listesi.

- P. Küçük yazı: yaratma adım 7'de 38 metin 12 px altında (8-11 px). Kontrast hatası yok (etkin kontroller).
- Q. Adım 7: Köken/Görünüş/Kişilik/Geçmiş sekmeleri stilsiz (şeffaf düğme, sistem yazı tipi); "Köken için öneri al/kilitle" aynı. Cinsiyet alanı yok.
- R. Adım 8 ve açılış ekranı: büyü adları İngilizce (Fire Bolt, Ray of Frost, Shield...) ve açılışta büyük harfte "SHOCKİNG GRASP", "MAGİC MİSSİLE", "SHİELD" (Türkçe İ hatası İngilizce adlara da uygulanıyor).
- S. Boş alanlar tutarsız: adım 8'de "Belirtilmedi", Karakter sayfasında "Kayıtta yok".
- T. Karakter sayfasında envanter 6 kalem (Hattat Takımı, Parşömen ve Mürekkep, Kadim Bir Teori Kitabı dahil), adım 8 özetinde 3 kalem: özet eksik gösteriyor.
- U. Açılış ekranında kart dar sütunda; "Test Kahraman" adı 3 satıra bölünüyor, sağ sütun kaydırma çubuğu beyaz.
- V. Görünüm paneli: tarayıcı varsayılanı radyo düğmeleri, 720 px'lik uzun liste; üst şeridi gövdeden farklı bir ton. Gece teması çalışıyor.
- W. Oyun ekranı: Çanta, Büyü hazırlama, Dinlenme, Defter, Harita paneli YOK. Karakter kaydında envanter düz liste, ağırlık/fiyat yok. Serbest yazıyla "dinleniyorum" dendi: saat 18:00'da kaldı, dinlenme mekaniği tetiklenmedi (Gemma ile; Gemini zincirinde farklı olabilir, doğrulanmadı).
- X. Kaydet: tek tık, "Macera kaydedildi" bildirimi; yükleme/yuva yok.
- Y. Mobil 375: yatay kaydırma yok; üst şerit ve yazma alanı ekranın yarısından fazlasını kaplıyor, anlatı alanı dar. Sekme düğmeleri 38 px yüksek (44 altında).
- Z. "Macerayı sil": tıklanınca sayfada onay penceresi görünmedi (yerel tarayıcı onayı olabilir; bu panelde doğrulanamadı). Beyaz kaydırma çubuğu karanlık temada da var.

Ulaşılamayanlar: savaş, ölüm, seviye atlama (uzun oyun gerekir), Gündüz teması oyun içi, yüksek kontrast, disleksi yazı tipi, "Köken için öneri al" (yerel modeli çağırır; denenmedi), tam Geri Al akışı.

### 7b. Kadir'in doğrulaması: "Macerayı sil" (Z maddesi kesinleşti)
"Macerayı sil" tarayıcının yerel `confirm()` penceresini açıyor ("127.0.0.1:22785 web sitesinin mesajı", Tamam/İptal, tarayıcı renkleri). Tema dışı ve adres çubuğu metniyle çirkin. Kaynak: `campaign-library.tsx` içindeki tek `window.confirm` (uygulamada başka `confirm/alert/prompt` yok). Karar: temaya uygun kendi onay penceresi (A parçası).

## 8. Ajan incelemesi, ikinci tur (12 Kas 2026; aynı ayrı kopya, yalnız Gemma; hepsi "yeniden üretildi" ya da "kodla doğrulandı")

Ulaşılanlar: savaş, bilinç kaybı, ölüm kurtarma zarları, ölüm, stabilize, uzun dinlenme (metinle), Geri Al, Gündüz teması, yüksek kontrast, disleksi yazı tipi, Köken önerisi, puan satın alma, standart dizi, adım 4-7 ve mobil yaratma.

- AA. Savaş paneli: sağ sütunda 8-11 px yazılar; savaşta Saldır/Koş/Büyü düğmeleri bilinç kaybında doğru şekilde devre dışı, hedef seçilince açılıyor. Hedefsiz "saldırıyorum" doğru reddediliyor ("Kime saldırıyorsun?").
- AB. Magic Missile paneldeki düğmeyle ve hedef seçili iken "Büyünün hedefini açıkça görmen gerekiyor" ile reddedildi (hedef yanıbaşımdaydı). Hedef seçimi büyüde işe yaramıyor gibi; nedeni doğrulanmadı.
- AC. Savaş anlatımında İngilizce eşya adı: "Çantandan çektiğin Dagger ile vuruyorsun". Adım 6'da da "Büyük Kılıç (Greatsword)", "Ağır Tatar Yayı".
- AD. Ölüm kurtarma: düğme ("Ölüm kurtarma zarını at", 235×44) çalışıyor; sonuç yalnız anlatıda ("1 başarı, 2 başarısızlık"), ekranda sayaç (üç başarı, üç başarısızlık göstergesi) yok. Stabilize olunca "Bir saat geçmesini bekle" çıkıyor; ayıkana kadar saat saat tıklamak gerekiyor.
- AE. Ölüm ekranı: sağ sütunda küçük kutu ("Test Kahraman öldü. / Yeni karakterle başla / Karanlığa son bir kez seslen"). Sahne alanında hiçbir değişiklik yok; yazma kutusu ve GÖNDER ölümden sonra da açık; Geri Al düğmesi de duruyor. Ölüm anı için görsel ağırlık yok.
- AF. Seviye atlama: motor `level_up` bilgisini yanıtla veriyor (önceki/yeni seviye, kazanılan can), ama arayüz kodunda `level_up` hiçbir yerde kullanılmıyor (kodla doğrulandı). Oyunda göremedim; düşman ölmediği için XP kazanılamadı. Karakter sayfasında yalnız "Deneyim: 290", sonraki seviye eşiği ve ilerleme çubuğu yok.
- AG. Dinlenme: düğme/panel yok. Serbest yazıyla "dinleniyorum" saati ilerletmiyor; "Uzun dinlenme yapıyorum: sekiz saat uyuyacağım" çalışıyor (08 saat, can 1 → 8/8). Oyuncu bu sözcüğü bilmek zorunda; yol gösteren bir şey yok.
- AH. Geri Al: temaya uygun, alt şeritte ("... ve sonuçları geri alınacak; kesen değişmez" + Geri Al / Vazgeç) onay çubuğu çıkıyor, onaylayınca saat ve can geri geliyor. "Macerayı sil" için örnek bu.
- AI. Gündüz teması: kontrast hatası yok, yalnız 25 metin 8-11 px. Yüksek kontrast + disleksi yazı tipi: anlatı yazı tipi değişiyor, kontrast hatası yok; yüksek kontrastın görsel farkı çok az (arka plan gradyanı ve kenarlıklar aynı).
- AJ. Adım 4: Puan satın alma +/- düğmeleri 28×28 px (44 altında); alttaki sabit bar yetenek kartı KAR'ın "Toplam" satırını kapatıyor. Standart dizi seçilince değerler otomatik doluyor, açıklama yok.
- AK. Köken önerisi (yerel Gemma): taslak "İşte istediğin kriterlere uygun, sadece "Köken" alanına odaklanan kısa bir taslak: **Alan: Köken.**" diye modelin giriş cümlesini ve markdown yıldızlarını da içeriyor. Panel stilsiz: tarayıcı varsayılan onay kutusu, kahverengi varsayılan yazı, dar iki sütun ("Şimdiki metin | Öneri"), uzun metin sabit barın altında kesiliyor. Bu giriş cümlesi Gemini zincirinde de çıkıyor mu, doğrulanmadı.
- AL. Mobil 375 yaratma: yatay kaydırma yok; ama adım şeridi iki satır, "5. Beceriler & Büy…" kesik, form kartı yaklaşık yarım ekran, altında ~70 px boş bantta ve sabit bar formun üstüne biniyor.
- AM. Macerayı sil: Kadir'in ekran görüntüsüyle kesinleşti: yerel confirm() (bkz. 7b).

Hâlâ ulaşılamayanlar: düşman öldürüp XP kazanmak (seviye atlama ekranı oyunda), Çanta/Büyü hazırlama/Defter/Harita/Yükle panelleri (oyunda yok; kodda da arayüz bileşeni bulunmadı: yalnız Karakter, Dünya, Kişiler, Günlük, Çatışma), Gemini zinciriyle davranış farkları.
