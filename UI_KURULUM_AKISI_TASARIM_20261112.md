# Unwritten: giriş, kurulum ve eksik arayüz tasarım planı (taslak, Kadir onayı bekliyor)

Tarih: 2026-11-12. Durum: yalnız plan; kod yok. Faz 0 kuralı: bu iş Faz 2 girdisidir, Faz 0 bitmeden başlamaz.
Dayanaklar: `OYNAYIS_NOTLARI_20261112.md` bölüm 6 (G–O), `UI_TASARIM_BELGESI_20261111.md`, `UI_MOTOR_SOZLESMESI_20261111.md`, `PORTRE_TASARIM_TASLAK_20261112.md`.

## 0. KESME ÇİZGİSİ (Kadir kararı, 2026-11-12, 21:03) — önce bunu oku

Bu plan A'dan J'ye kesintisiz yürümez. İki bölüme ayrıldı:

**Şimdi yapılır (çizginin üstü):** A0, D0, A, B, C, D1, D ve L'nin yalnızca yeni motor verisi gerektirmeyen kısmı (L-küçük): Dinlen düğmesi, seviye atlama kartı ve XP çubuğu, ölüm kurtarma sayacı ve ölüm ekranı, Köken önerisi temizliği, karakter sayfası düzeltmeleri, Türkçe ad tablosu, Magic Missile hedef reddinin incelenmesi.

**DUR:** çizginin üstü bitince yeni iş başlamaz. Kadir 30 dakika oynar; bu kez arayüze değil oyuna bakar. Başarı ölçüsü (`YOL_HARITASI_20261112.md` §1) sınanır ve `OYNAYIS_NOTLARI` 1-5. bölümler doldurulur. Faz 0 kapısı ancak o zaman kapanır.

**Oynayıştan sonra Kadir karar verir (çizginin altı, şimdi BAŞLAMAZ):** E, F, G1, G2, H, I, J, M (dış kaynaklı varlıklar) ve L'nin beş paneli (Çanta, Büyü hazırlama, Defter, Harita, Kaydet/Yükle). Gerekçe: F, H, I, J kayıt şemasına ve paraya dokunur; hangisinin gerektiğini oynayış gösterir. Çanta paneli H'deki yapılandırılmış envantere bağlıdır, bu yüzden H'den önce yazılmaz.

**Çizginin üstü için ek şartlar (12 Kasım incelemesi):**
1. `fa522fbd` (büyüde hedef görünürlüğünü türetme) bir reddi gevşetir: ters yönde kırmızı test (görünmeyen ya da engel arkasındaki hedef hâlâ reddedilir) ve bağımsız inceleme olmadan birleşmez.
2. Türkçe büyü ve eşya adı tablosu tek kaynaktır: arayüz, anlatıcı istemi ve oyuncu girdisini çözen kod aynı tabloyu kullanır. Oyuncu Türkçe adı yazınca motor tanımalıdır; test edilir.
3. D1 önce basit yolla yapılır: her tema için zemini temanın düz rengine boyanmış opak döngü videosu (saydamlık, WebGL ve parçacık yok). WebGL yalnızca bu yol Kadir'e yetmezse ayrı kararla yapılır.
4. Depoya giren varlıklar önce sıkıştırılır (müzik, videolar); kaynak ve üretim aracı varlık klasöründeki not dosyasına yazılır.
5. A5 ve A8'de yeniden yazılan sınır testleri onay listesine girer.
6. Yerel dallar yedek için origin'e gönderilir (Kadir onayladı); main'e push, PR ve merge ayrıca Kadir'in taze onayını ister.

## 1. Amaç ve ilkeler

Oyuncunun ilk dakikalarda gördüğü her ekran sade, temaya (yazılmamış kitap sayfası) uygun ve okunur olsun. Önceki tasarımda motorda olmadığı için ertelenen işler de aynı planda, küçükten büyüğe, parça parça yapılır.

İlkeler (Kadir'in ana fikri, her ekrana uygulanır):
1. Ekran ne yapılacağını kendisi söyler; açıklama metni, ikincil kutu, süs yok.
2. Her bileşen temaya uyar (kaydırıcı, düğme, kutu); tarayıcı varsayılanı kalmaz.
3. Hiçbir şey ekrana yapışmaz ya da içeriğin üstüne binmez.
4. Okunurluk: yazı kontrastı en az 4,5:1, en küçük yazı 12 px, İngilizce sözcükte noktalı İ yok.
5. Arayüz yalnızca motor verisini okur; motorda olmayan şey önce motor işi olarak yazılır.
6. Portreler tek stilde ve tutarlı.
7. Erişilebilirlik: metinsiz her kontrol (zar, ses düğmesi) erişilebilir ada (`aria-label`) ve temaya uygun klavye odak halkasına sahip, klavyeyle kullanılır; animasyonlar "hareketi azalt" ayarına uyar.
8. Eski kayıtlarla uyum: yeni alan (cinsiyet, görünüm kaydı) olmayan eski karakterler hatasız açılır.
9. Kapsam kuralı: değişiklik dosyada gereken yeri değiştirir; ilgisiz yeniden düzenleme yok. `character-creation-screen.tsx` (2300+ satır) A, B, C ve G'de aynı dosyadır, bu yüzden bu parçalar paralel değil sırayla yapılır.

## 2. Bağımlılık haritası

- A0 (eksik ekranların denetimi) A'dan önce gelir; çıktısı A'nın listesini tamamlar.
- D0 (logo tasarımı) kod gerektirmez, şimdi yapılır; D ve A'daki ana ekran ona bağlı.
- G, portre taslağındaki (`PORTRE_TASARIM_TASLAK_20261112.md`) bölüm 12 kararlarına bağlı.
- A (görsel) hiçbir şeye bağlı değil, ama A0'dan sonra.
- B (sıra), C (zar), D (animasyon) yalnız istemci; A'dan sonra gelirler ama birbirinden bağımsızdır.
- F (cinsiyet) motor alanı; G (portre seti) F'ye ve P1 dalına bağlı.
- I (görünüm kaydı) F'yi ve G'yi içine alır; en büyük kayıt işi.
- E, H, J oyun içi ekranların eksik motor verileri; kurulum akışından bağımsız, aynı sırada tutulur.

## 3. Parçalar (küçükten büyüğe)

Her parça: ne, ne yapılmaz, motor etkisi, inceleme seviyesi, doğrulama.

### A0. Eksik ekranların denetimi (salt okunur, motorsuz) — küçük
Amaç: A'ya girmeden, bu oturumda açılıp incelenmemiş her ekranı aynı gözle gözden geçirmek, böylece A'nın listesi tam olur.
- İncelenecekler: Puan satın alma (Yetenekler), "Köken için öneri al", seviye atlama, ölüm ekranı, "Macerayı sil", Görünüm ayarlarında yüksek kontrast ve disleksi yazı tipi, savaş ekranı (gerçek hedefle), Çanta, Büyü hazırlama, Dinlenme, Defter, Harita, Kaydet/Yükle/Geri Al, her ekranın telefon (375 px) hâli.
- Ölçüt: Bölüm 1'deki 9 ilke. Her bulgu "yeniden üretildi" işaretiyle yazılır (geçiş, devre dışı düğme ve 1024 px hataları ayıklanır).
- Çıktı: bulgu listesi A'ya eklenir. Kod yok, yazıcı yok.
- Durum (2026-11-12): ajan incelemesi yapıldı, bulgular `OYNAYIS_NOTLARI_20261112.md` bölüm 7'de (P-Z). A'ya eklenenler: adım 7 sekme stilleri, büyü adı yerelleştirme ve İ hatası (R), boş alan metni tek tip (S), özet envanteri tam (T), açılış kartı sütun genişliği (U), Görünüm paneli stili (V), mobil üst şerit ve 44 px hedefler (Y), beyaz kaydırma çubuğu her temada (Z). Motor/Faz 2'ye giden: Çanta, Büyü hazırlama, Dinlenme, Defter, Harita panelleri yok (W), Yükle yok (X). İkinci tur (aynı gün): savaş, ölüm, dinlenme, Geri Al, Gündüz/yüksek kontrast/disleksi, puan satın alma, Köken önerisi ve mobil yaratma görüldü; bulgular `OYNAYIS_NOTLARI_20261112.md` bölüm 8'de (AA-AM). A'ya eklenenler: Köken önerisi paneli stili ve modelin giriş cümlesi/yıldızlarının temizlenmesi (AK), +/- düğmeleri 44 px (AJ), sabit barın kartı kapatması (AJ), ölüm ekranı ve ölüm kurtarma sayacı (AD, AE), İngilizce eşya adları (AC), Geri Al onay çubuğu deseninin "Macerayı sil"e de uygulanması (AH). Motor/Faz 2'ye: seviye atlama arayüzü (motor `level_up` döndürüyor, arayüz kullanmıyor), dinlenme düğmesi, XP eşiği göstergesi, Magic Missile hedef reddi. Kesinleşen (Kadir, ekran görüntüsüyle): "Macerayı sil" tarayıcının yerel confirm() penceresini açıyor; A'da temaya uygun kendi onay penceresiyle değişir: maceranın adı ve "geri alınamaz" metni, düğmeler "Vazgeç" ve "Sil", odak varsayılan olarak Vazgeç'te, Esc vazgeçer, yıkıcı düğme paslı renkte; ekran okuyucu için alertdialog rolü. Uygulamada başka yerel pencere yok (tek `window.confirm`, `campaign-library.tsx`). Ulaşılamayanlar: savaş, ölüm, seviye atlama, Gündüz oyun içi, yüksek kontrast, disleksi yazı tipi, "Köken için öneri al", Macerayı sil onayı (doğrulanamadı); bunlar A0'da Kadir'in ekran görüntüleriyle ya da uzun oyunla kapanır.

### D0. Logo tasarımı (şimdi, kodsuz)
- Durum (2026-11-12): kodla çizilen üç taslak reddedildi (biri yanlış okunuyordu, kömür hissi vermedi). Kadir görseli kendisi üretiyor (Flow / görsel model); referans: kömür çizim, yılan başı kuyruğunu ısırıyor, kâğıt zemin, tek paslı göz. Atılabilir prototipler `UI_LOGO_TASLAK_20261112/` klasöründe.
- Kaynak görsel şartları: en az 2048×2048, kâğıt zemin düz (ya da şeffaf), duman izleri halkadan ayrı; metin yok (yazıyı biz ekleriz); küçük boyda baş ayırt edilir.
- Çıktılar: ana görsel (açık ve koyu tema), favicon (halkanın sade kırpması, baş okunur), "UNWRITTEN" yazısı aynı kömür dokusuyla (ayrı varlık, modelin harf çizmesine güvenilmez), animasyon katmanları (halka gövdesi, baş, toz).
- Seçilen döngü (2026-11-12): `UI_LOGO_TASLAK_20261112/ouroboros_loop.mp4` (1.4 MB, 1024 px, 8 sn, 30 fps; kaynak 11 MB `looplogo/3_efektli_loop.mp4`), favicon için `ouroboros_ilk_kare.png`. Açık iş: döngü dikişi (son karede sıçramalar bulanık, ilk karede keskin) D1de düzeltilir; 2048 px kaynak yalnız büyük kullanım için gerekir.
- Koyu tema (karar 12, ikinci güncelleme): kâğıt kartı yok, negatif yok. Gerçek saydamlık: videodan açıklık→alfa çıkarılır, iki varyant üretilir (açık temada koyu kömür, koyu temada sıcak kâğıt rengi çizgi); `ouroboros_acik.webm`, `ouroboros_koyu.webm` (VP9 alfa, her biri ~8 MB, sıkıştırılacak). Safari VP9 alfayı oynatmaz: D1de WebGL (tek MP4 + shader) asıl yol olur, WebM önizlemedir. Önizleme: `UI_LOGO_TASLAK_20261112/dongu_onizleme.html`.
- Yılan gövdesi (karar 13, 2026-11-12 değişti): Kadir run harflerini kabul etti; `3_efektli_loop.mp4` seçildi. Harfsiz sürüm gerekmez.

### D1. Logo animasyonu ve yükleme (D0 görseli onaylanınca)
- Yöntem (denendi, `animasyon.html`): halka kutupsal koordinatta okunup desen baş yönünde akıtılır (düz döndürme değil), gövdede ilerleyen kalınlık dalgası, başta soluma, baş sabit; mürekkep sıçramaları ayrılıp kum tanesi gibi sürüklenen parçacıklara dönüşür. Prototipte görülen kusurlar: duman izi parçaları akışta kopyalanıp leke yapıyor, halka daire olmadığı için kenar dalgalanıyor, baş-gövde geçişi süreksiz. D1'in işi: halka kenarını ölçüp akışı ona göre düzeltmek, duman izlerini akıştan çıkarmak, geçişi yumuşatmak.
- Kurallar: yükleme animasyonu gerçek beklemeye bağlıdır (sahte bekleme yok); yalnız titremeyi önlemek için gösterildiğinde en az ~600 ms kalır. "Hareketi azalt"ta animasyon durur ve sabit resim görünür. WebGL yoksa ya da kapalıysa sabit resim. Sekme gizliyken durur, ana ekran terk edilince tamamen kapanır, kare hızı en çok 30 fps (tasarım belgesindeki "GPU Gemma ile paylaşılıyor, ağır iş yok" kuralı). Telefonda parçacık sayısı azalır.
- Hareketli öğe sınırı (karar 11): tasarım belgesindeki "en çok 14 hareketli öğe" kuralında ~120 parçacık tek tuval, tek öğe sayılır; ana ekranda başka animasyon yok.
- Müzikle birlikte çalışır: müzik ana menüde, animasyon oyuna girerken; ikisi de ses/animasyon ayarına bağlı.

### A. Görsel temizlik (yalnız arayüz, motorsuz) — küçük
- Jetonlar: renk, yazı boyutu, boşluk tek yerde.
- Temaya uygun ince kaydırıcı; beyaz varsayılan kalkar (kurulum, karakter sayfası, tüm diyaloglar).
- Yapışkan alt çubuk ve `reveal-actions` kalkar; ileri/geri düğmeleri içeriğin sonunda durur (telefonda da).
- Diyalog üst bandı: boş şerit gider, × okunur boyda.
- Yazı boyutu en az 12 px, kontrast betiğiyle (`__audit2`) doğrulanır; 8–10 px etiketler büyür ya da kalkar.
- Türkçe büyük harf dönüşümü düzelir (İngilizce sözcükte noktalı İ).
- Ana ekran: yalnız logo, "Maceraya devam et", "Yeni macera". Slogan, bilgi kutusu ("i" harfi), hesap kutusu kalkar.
- Ana ekran durumları: hiç kampanya yoksa "Maceraya devam et" görünmez, yalnız "Yeni macera"; tek kampanya varsa "Maceraya devam et" doğrudan açar; birden çoksa kitap rafı gibi küçük bir liste açılır, kampanya geçişi ve "Macerayı sil" bu listedendir (karar 9).
- Kurulum sadeleştirme: üst başlık bandı, "Seviye 1" etiketi, seviye kutusu açıklamaları, küçük metinler kalkar. Bilgi gerekiyorsa tıklayınca açılan ayrıntı olur, varsayılan görünmez.
- Başlangıç seviyesi 1–5 seçicisi kalır; sade bir seçime iner, sınıf seçilince çıkar.
- Karakter sayfası ve kurulum bitiş ekranı: yapışkan kutu yok, rakamlar örtülmüyor.
- Oyun içi ekranlara aynı ilke: durum şeridi, Ses/Düzey kontrolleri ve benzer ikincil kutular taranır, aynı kurallarla düzeltilir.
- Motor etkisi: yok. İnceleme: hafif. Doğrulama: 1280 ve 375 px ekran görüntüsü, kontrast betiği, mevcut arayüz testleri.

### L. Oyun içi eksikler (motor + arayüz; A'dan hemen sonra) — orta/büyük
Kadir (2026-11-12): ayrı inceleme bulguları (`OYNAYIS_NOTLARI_20261112.md` bölüm 7-8) bu planda kapanır; belirsizlik olursa sorulur, kendi başıma karar verilmez. Kararlar:
- **Adlar (karar 15):** İngilizce büyü ve eşya adları arayüzde Türkçe karşılıkla gösterilir; kayıttaki ve motordaki kimlikler İngilizce kalır, eski kayıtlar bozulmaz. Anlatıcı modeline de Türkçe adı kullanma talimatı verilir. Çeviri tablosu tek yerde; tablo yoksa özgün ad gösterilir (`lang="en"`).
- **Dinlenme (karar 16):** oyun ekranında "Dinlen" düğmesi (kısa/uzun), motorun mevcut dinlenme komutunu çağırır; metinle yazmak da çalışır. Savaşta kapalı; bilinç kaybında sunucunun kuralı geçerli.
- **Seviye atlama (karar 17):** motorun döndürdüğü `level_up` bilgisi sahnede kart olarak gösterilir (eski/yeni seviye, kazanılan can); karakter sayfasında XP çubuğu ve sonraki eşik. Seçim gerektiren seviyelerde mevcut seçim ekranına bağlanır.
- **Ölüm kurtarma:** ekranda 3+3 işaretli sayaç (başarı/başarısızlık), durum (bilinçsiz/dengeli/öldü); ölüm anında sahne ağırlığı: yazma kutusu kapanır, tek net iletişim ("Yeni karakterle başla / Karanlığa son bir kez seslen").
- **Magic Missile hedef reddi:** önce hata mı kural mı olduğu incelenir (hedef yanımda ve seçili iken "açıkça görmen gerekiyor"); hataysa motorda düzeltilir, testle.
- **Köken önerisi:** modelin giriş cümlesi ve markdown yıldızları sunucuda temizlenir (Gemma'da görüldü; Gemini'de doğrulanacak); panel stillenir.
- **Karakter sayfası:** boş alan metni tek tip, envanter özeti tam (6 kalem), eşya adları Türkçe.
- **Çanta, Büyü hazırlama, Defter, Harita, Yükle (karar 18, Kadir: "Evet, L'ye al"):** hepsi L'ye alındı. Çanta ve Büyü hazırlama paneli, Defter (günlük/görevler/kişiler), Harita (bilinen yerler) ve Kaydet/Yükle (kayıt listesi, yükleme) ayrı alt işler olarak yazılır; her birinin motor tarafı (hangi veri hazır, hangisi eksik) başlamadan önce doğrulanır, eksik veri varsa Kadir'e sorulur.
- Motor etkisi: var (dinlenme komutu çağrısı arayüzden, ölüm kurtarma verisi, Köken önerisi temizliği, olası Magic Missile düzeltmesi). İnceleme: para/kayıt/Geri Al'a dokunanlar bağımsız inceleme; arayüz kısmı hafif.

### B. Adım sırası Tür → Sınıf → Geçmiş (istemci mantığı) — küçük/orta
- `STEPS` sırası değişir (`character-creation-screen.tsx`).
- Bağımlılık 1: İnsanın ek Başlangıç Hüneri geçmişin hüneriyle aynı olamaz; bugün seçim Tür adımında. Seçici Geçmiş adımına taşınır, doğrulama kuralı korunur.
- Bağımlılık 2: sınıf değişince beceri, büyü, dövüş stili, ekipman sıfırlanır; geçmiş/tür değişince tür becerileri ve ek hüner sıfırlanır. İki sıfırlama yeni sırada birbirini silmemeli; testle kanıtlanır.
- Doğrulanacak (ilk görev): motorun oluşturma isteğini adım sırasından bağımsız kabul ettiği. İstek istemcide toplanıyor, büyük ihtimalle evet; kanıtlanmadı.
- Motor etkisi: beklenmiyor. İnceleme: orta. Doğrulama: Önce kırmızı test (İnsan + aynı hüner reddi), sabit komşu test seti.

### C. Adım zarları (istemci) — küçük
- Tür, Sınıf, Geçmiş adımlarının her birinde küçük zar simgesi. Tıklayınca kısa zar animasyonu döner, yalnız o adım rastgele dolar. Metin yok.
- Eski "Rastgele" düğmesi ve çevresindeki tutarsız kutu kalkar.
- Rastgelelik tarayıcı düzeyinde, motora dokunmaz. Sınıf zarı atılınca sınıf sıfırlaması B'deki kurala uyar.
- Karar (Kadir): zaten seçili adımda zar yeniden atar; önceki seçim geri alınabilir.
- Zarın erişilebilir adı var, klavyeyle çalışır; animasyon "hareketi azalt"ta kısa bir renk geçişine iner.
- İnceleme: hafif.

### D. Logo ve Ouroboros animasyonu — küçük/orta, logo önce
- Girdi: D0'da onaylanan logo. Halka ayrı katman olduğu için döner, yazı sabit kalır.
- Animasyon: Ouroboros kendi çevresinde döner; "Maceraya devam et", "Yeni macera" ve "Macerayı aç" basınca yükleme gibi çalışır, ekran hazır olunca açılır.
- Gerçek bekleme süresine bağlı: ekran hazır olunca biter, sahte süre eklenmez.
- Hareket azaltma ayarına uyar (kapalıyken yalnız renk/opaklık).
- Ana menü müziği: Kadir'in dosyası `Nordisk Ritual.mp3` (5,4 MB, `C:\Users\Kadir\Downloads`). Ana ekranda döngüyle çalar, oyuna girerken kısık biter (yumuşak azalma), ekranda tek küçük ses düğmesi olur (metin yok).
- Ses ayarı görünüm ayarlarına girer, tarayıcıda saklanır; oyun kaydına girmez. Ana menü müziği varsayılan açık (Kadir kararı); önceki tasarımdaki "ses varsayılan kapalı" kuralı yalnız oyun içi sesler için sürer.
- Kadir kararı (2026-11-12): müzik oyun açıldığı gibi başlasın. Uygulama: sayfa açılınca çalmayı dener; tarayıcı engellerse ilk tıklama, dokunma ya da tuş basışında başlar (engelin tarayıcı kuralı olduğu doğrulanacak, Chrome ve Edge'de denenir). Ses düğmesi ile kapatılabilir; seçim tarayıcıda hatırlanır.
- Kaynak: Kadir kendi üretti; lisans sorunu yok. Dosya repoya alınırken kaynak notu (kendi üretim) varlık klasöründeki not dosyasına yazılır.
- Motor etkisi: yok. İnceleme: hafif.

### E. Mekân ve sahne verileri (motor, küçük/orta)
- `scene.kind` zenginleşir: `indoor` bayrağı, zindan, liman, yol (çoğu türetme; `living_world.py`).
- Atmosfer tablosu yeni yerleri kod yazmadan alır (mekân türü × vakit → ön ayar).
- Büyü yanıtında `damage_type` doğrulanır/doldurulur (büyü yanıtında doluluğu henüz denenmedi).
- İyileşme kaynağı: main'de (a3ff9828) tur yanıtında `heal_source` zaten var (`rest`, `class_feature`, `species`...); bu parçadan çıktı. Kalan fark `last_healing` kalıcı alanı, H'de.
- İnceleme: orta (yanıt şeması değişiyor).

### F. Cinsiyet (motor alanı) — orta
- Seçenekler Erkek, Kadın (Kadir kararı, 2026-11-12). Seçim Tür adımında yapılır (portre önizlemesi için); Kimlik adımında tekrar sorulmaz.
- Motorda opsiyonel `gender` alanı: oluşturma isteği, karakter kaydı, portre istemi ve anlatıcı istemi. Not: Türkçede "o" zamiri cinsiyetsiz; asıl etkisi portre, unvan ("bey/hanım", "lord/leydi") ve modele giden İngilizce istemlerdedir. Hangi istemlere gireceği F'in ilk görevinde saptanır.
- Eski kayıtlarda alan yok; varsayılan "belirtilmemiş", oyun bozulmaz.
- API şeması yeniden üretilir.
- İnceleme: güçlü, bağımsız (kayıt ve şema). Önce kırmızı test, kayıt yükleme ve Geri Al testi.
- Not: I'da yapılandırılmış görünüm kaydına taşınır; F'in alanı I'ya geçiş için uyumlu tutulur.

### G. Portre seti ve P1 birleşimi — orta
İki ayrı iş, maliyet türü farklı:
- **G1, kart seti (tek seferlik):** 12 tür × 2 cinsiyet = 24 ve 12 sınıf = 12, toplam 36 görsel. Hepsi tek stil istemiyle (parşömen, elle mürekkep, baş-omuz, yazı yok, imza yok, kenarlık yok). Önceden bir kez üretilir ve repoya statik dosya olarak girer; oyuncu metni hiç kullanılmaz. Maliyet: 36 × ~0,009 = ~0,32 dolar; stil tutarlılığı için yeniden denemeler dahil gerçekçi bütçe 1 dolar civarı (sağlayıcının bildirdiği rakama göre, doğrulanmadı). Üretimi, anahtarı Kadir'in kendi ortam değişkeninde olan bir betik yapar; anahtar dosyası okunmaz. Her çalıştırmada çağrı sayısı sınırlı (en çok 100) ve sonuçlar Kadir'in onayıyla alınır.
- **G2, karakter sayfasındaki kişiye özel portre (karakter başına tekrarlayan maliyet):** P1 dalındaki üretimle gelir (`task/portre-p1-20261112`, 5 yayınlanmamış commit; P1 main'e girmeden başlamaz). Her üretim ~0,009 dolar; portre taslağındaki kurallar geçerli: varsayılan kapalı, düğmeyle istenir, kampanya başına en çok 3 üretim (öneri), harcama defterine yazılır, tavan aşılınca üretim durur ve oyun durmaz. Bu nedenle G2'nin harcaması "tek seferlik" değil, kullanıma bağlıdır.
- Mevcut sprite sayfası ve hücre tabloları (`CLASS_PORTRAIT_CELLS`, `SPECIES_PORTRAIT_CELLS`) yeni set tamamen hazır olana kadar silinmez; geçiş tek adımda yapılır, arada görsel boşluk olmaz.
- Dışarı giden veri yalnızca bizim kurduğumuz istem; G2'de oyuncuya düğme yanında bildirilir (portre taslağı bölüm 8).
- Kararlar (bölüm 7, madde 5 ve 10): G1 önce 4 görsellik deneme, sonra tamamı; G2 için varsayılan kapalı, 3 hak, günde 1 dolar uyarı ve 5 dolar durdur, Türkçe istem önce Flux'a doğrudan. Açık kalan tek madde: yasak liste ve uyarı metni (G2'den önce ayrıca onaylanır).

### H. Durum ve ayrıntı verileri (motor, orta)
- Durum yanıtına `last_damage_taken` ve `last_healing` (kalıcı alan; kayıt ve Geri Al etkisi).
- `scene.ambience` {kalabalık, ateş, ışık} (tohumlu üretim).
- Yapılandırılmış envanter (id, ad, adet, kuşanılmış, fiyat); mevcut metin listesi bozulmaz, ek alan.
- Oyuncu notu (serbest metin) defterde.
- İnceleme: güçlü, bağımsız (kayıt ve Geri Al).

### I. Yapılandırılmış görünüm ve portre kimliği (`appearance_record`) — büyük
- Saç, boy, renk, yaş aralığı; F'in cinsiyet alanını içine alır. Portre taslağı gereği resim dosyası ve portre kimliği oyun kaydına GİRMEZ (ayrı küçük kayıt, Geri Al ve makbuzdan bağımsız); bu yüzden `appearance_record` portre kimliği taşımaz.
- Karakter yaratma, kayıt şeması ve göç etkilenir; eski kayıtlar sessizce bozulmaz.
- İnceleme: en güçlü, bağımsız, dilim sonu bütün dal incelemesi.

### J. Pazar ekranı (para yüzeyi, büyük)
- Dükkân stok/fiyat projeksiyonu (`shops[].stock[]`), oyuncuya açık makbuz ve işlem geçmişi.
- Para yüzeyi: bağımsız inceleme şart, sıfır tolerans yolculukları.

### M. Dış kaynaklı varlıklar (Kadir onayladı, 2026-11-12; kesme çizgisinin ALTINDA, oynayıştan sonra)
Kaynak: public-apis listesinin incelemesi; ayrıntı proje belgesi `claude/SRD52_FARK_VE_API_ADAYLARI_2026-11-12.md`.
- **Kural:** motorun tur yolundan dış API çağrısı yapılmaz. Varlıklar derleme zamanında bir kez alınır, depoya sıkıştırılmış dosya olarak girer; her biri için kaynak URL, lisans, atıf metni, çekim tarihi ve sha256 kaydı tutulur (`content/manifest/` deseni).
- **M1, simgeler (küçük):** game-icons seti (Iconify üzerinden paket olarak, genel API'ye bağlanmadan) eşya, büyü ve durum simgeleri için. İlk görev: setin lisansını ve atıf şartını doğrulamak (doğrulanmadı).
- **M2, mekân görselleri (orta):** Met Museum Open Access (CC0, anahtarsız, `/v1.1`) içinden elle seçilmiş 30-50 görsel; atmosfer tablosundaki 11 mekân ailesi × 5 vakte eşlenir. Risk: G1 portrelerinin üslubuyla çakışma; önce 4 görsellik deneme, Kadir bakar.
- **M3, ortam sesi (küçük, en son):** yalnız CC0 lisanslı sesler, elle seçim, aynı mekân tablosuna eşlenir; oyun içi ses varsayılan kapalı kuralı sürer. İlk görev: kaynak servisin şartlarını doğrulamak (doğrulanmadı).
- **Yapılmayacaklar (ret):** içerik denetimi için Perspective API (31 Aralık 2026'da kapanıyor), dış TTS servisleri, ay evresi, hava, rastgele ad, kehanet ve kart destesi servisleri (Python tohumla kendisi üretir), dördüncü model sağlayıcısı (zincir zaten üç halka).
- **Kural verisi:** SRD 5.2 farkı kayıtlıdır ama Kadir kararıyla (lisans başvurusu ve açık ret olmadan) oyun içeriği değişmez; bu parçanın işi değildir.
- Motor etkisi: yok. İnceleme: hafif; lisans kaydı her varlık için zorunlu.

### K. Hep sonraya (bu plan başlatmaz)
- Ses (isteğe bağlı), hesaba bağlı ayarlar (şimdilik tarayıcıda).
- Telefon uyumu: yalnız kurulum akışı bu planın kapsamında (tek sütun, kart dikey akış, dokunma hedefi en az 44 px). Oyun ekranının telefon uyumu ayrı iş.
- Oyun içi sorunlar (Söyle modu, hayalet NPC, ödül çelişkisi, D-021): Faz 2'nin kendi listesi.

## 4. Önerilen sıra

**Güncel sıra (§0 kesme çizgisi geçerlidir):** D0 ve A0 → A → L-küçük → B → C → D1 (basit yol) → D → **DUR, Kadir oynar** → sonrası Kadir'in kararıyla. Aşağıdaki eski sıra yalnız başvuru içindir.

D0 (logo, Kadir üretiyor) ve A0 (denetim) → A → L (oyun içi eksikler) → B → C → D1 (animasyon, logo onaylanınca) → D (müzik) → E → F → G1 → G2 (P1 birleşince) → H → I → J.
A, B, C aynı dosyada çalıştığı için sırayla yapılır; D0 kodsuz olduğu için A0 ile birlikte yürüyebilir.
Gerekçe: ilk dört parça motora dokunmaz ve her biri tek başına oynanır hâlde bırakılabilir; F'den sonra kayıt şeması değişir, bu yüzden önce küçük motor işleri (E) ile süreç oturtulur.

## 5. Süreç kuralları

- Her parça kendi worktree'sinde, tek yazıcı. Main/dev'e push veya merge yalnız Kadir'in onayıyla.
- Her parçada: önce kırmızı test, sabit komşu test seti (`test_journey_*` dörtlüsü) dahil, 1280 ve 375 px ekran görüntüsü, kontrast betiği.
- Tam paket yalnız dilim sonunda. Para, kayıt ve Geri Al'a dokunan parçalarda (F, H, I, J) bağımsız inceleme ve en güçlü model.
- Test yeniden yazımı eşit sıkılıkta yapılır ve onay listesine girer.

## 6. Doğrulanmamış / bakılmamış yerler

- Motor eksik listesi 2026-11-12'de main a3ff9828'e göre koddan yeniden kontrol edildi: tek değişiklik `heal_source` var olması. Oyuncu notunun arayüze açılıp açılmadığı (`memory_archive.py` `player_note` etiketi) ve büyüde `damage_type` doluluğu bakılmadı; makbuz geçmişi `_SHOP_FIELDS`'te hâlâ açık değil.
- Motorun oluşturma isteğini adım sırasından bağımsız kabul ettiği (B'nin ilk görevi).
- Puan satın alma, "Köken için öneri al", seviye atlama ekranı, ölüm ekranı, "Macerayı sil", yüksek kontrast ve disleksi yazı tipi ayarları: açılıp incelenmedi.
- Savaş ekranı: gerçek hedef çıkmadığı için görülmedi.
- Flux'un Türkçe istemi ne kadar anladığı denenmedi (portre taslağı).
- Portre maliyet rakamı sağlayıcının bildirdiği değer, fatura kontrol edilmedi.

## 7. Kadir'in vereceği kararlar

1. (Karar verildi) Cinsiyet: Erkek ve Kadın.
2. (Karar verildi) Kart portreleri sabit set, karakter sayfasındaki portre kişiye özel.
3. (Karar verildi) Zar kilitli adımda yeniden atar, geri alınabilir.
4. (Karar verildi) Logo şimdi tasarlanır (D0).
5. (Karar verildi) G1: önce 4 görsellik deneme (~0,04 dolar); stil tutarlıysa tamamı (36 görsel, ~0,32 dolar, bütçe 1 dolar). Betik Kadir'in anahtarıyla, çağrı sınırı 100, sonuçlar onayla alınır.
6. (Karar verildi) Sıra A'dan, planın sırasıyla; A0 ve D0 öne eklendi.
7. (Karar verildi) Ana menü müziği oyun açılır açılmaz başlar; tarayıcı engellerse ilk etkileşimde. Oyun içi ses ayrıca kapalı kalır.
8. (Karar verildi) `Nordisk Ritual.mp3` Kadir'in kendi üretimi.
9. (Karar verildi) "Maceraya devam et": tek kampanya varsa doğrudan girer; birden çoksa kitap rafı gibi küçük bir liste açılır (geçiş ve "Macerayı sil" buradan). Ana ekran iki düğmeli kalır.
11. (Karar verildi) Logo parçacıkları (~120 küçük tane) tek tuval, tek hareketli öğe sayılır; 30 fps sınırı, ana ekranda başka animasyon yok.
12. (Karar verildi) Koyu temada logo kendi açık kâğıt kartı üstünde gösterilir; ters çevirme yok.
13. (Karar verildi, güncellendi) Yılandaki run harfleri kabul edildi (Kadir, 2026-11-12); "UNWRITTEN" yazısı ayrı varlık olarak kalır.
14. (Karar verildi) Ana ekranda tek küçük ses düğmesi; ayrıntı Görünüm ayarında. Oyun içindeki mevcut Ses/Düzey kontrolleri aynı ilkeyle (gereksiz ikincil kontrol) A'da gözden geçirilir.
10. (Karar verildi, 4. madde hariç) G2 portre kararları: varsayılan kapalı; kampanya başına 3 üretim; harcama tavanı günde 1 dolar uyarı ve 5 dolar durdur; Türkçe istem önce Flux'a doğrudan küçük denemeyle, kötüyse yerel `gemma4-12b-dm` ile kısa İngilizce özet. Açık kalan: yasak liste ve uyarı metni; G2'den önce Kadir'in önüne konup ayrıca onaylanır.
