# KARAR LİSTESİ (2026-11-12): Kadir'i bekleyen onaylar

Bu liste ledger ve borç defterindeki metinlerden çıkarıldı. İlgili kod ve testler bu oturumda okunmadı ve koşulmadı; her tavsiye yalnızca yazılı kayda dayanır. Cevap biçimi: madde numarası ve "onay" ya da "ret".

"Gevşetme olabilir" şu demek: eski bir test bir davranışı sabitliyordu, davranış bilerek değişti ve test yeni davranışa göre yeniden yazıldı. Onaylarsan yeni davranışı kabul etmiş olursun.

## A. Test değişiklikleri (gevşetme olabilir)

### Dilim 4A
| # | Ne değişti | Tavsiye |
|---|---|---|
| A1 | Dodge (savunma) artık düz kavgada da geçerli; test buna göre yazıldı | onay |
| A2 | CI düzeltmesi sırasında telefon ve ekran testleri yeniden yazıldı | onay, ama ajan hangi kontrollerin değiştiğini tek satırla yazsın |
| A3 | "Evet, tell me about the guard" cümlesi artık savaşı başlatıyor (eski taban davranışı) | ret adayı: bu cümle bilgi istiyor, kavga değil. Oynayışta dene, sonra karar ver |

### Dilim 4B
| # | Ne değişti | Tavsiye |
|---|---|---|
| B1 | Sunucu ödül yazmasa da savaş tablo değeri kadar XP verir (eskiden hiç vermezdi) | onay |
| B2 | Aynı düşman için çifte XP ödemesi kaldırıldı (600 yerine 300, ikinci yaratık 600) | onay |
| B3 | 5. seviyeye geçiş artık kabul edilir, sürüm başına geri alınabilir | onay |
| B4 | Ayak işi artık tabloya göre bir kez XP verir (eskiden vermezdi) | onay |
| B5 | Tutulan söz için haberci teşekkür getirir, kimse gönderilmez | onay |
| B6 | Yolculuk 36: haberci zamanlaması ve metni farklı tohumla; kontroller aynı | onay |

### Dilim 4C
| # | Ne değişti | Tavsiye |
|---|---|---|
| C1 | Wizard ve Cleric artık gerçekten seviye atlıyor; "ilerlemez" kontrolleri onları kapsamıyor | onay |
| C2 | Ek etki taşıyan büyüler artık saldırı büyüsünü reddettirmiyor | onay |
| C3 | Gerçek çözücüsü olan büyü sayısı testte 4'ten 9'a çıktı | onay |
| C4 | İçinde para, hırsızlık, getir ya da ver geçen büyü cümlesi büyü sayılmaz, normal eylem yoluna gider | oynayışta dene: "büyüyle kesesini alıyorum" gibi bir cümle ne yapıyor? |
| C5 | Macera altını ve itibarı, XP yazılamasa bile ödenir (eskiden birlikte geri alınırdı) | onay; yalnız elle bozulmuş kayıtta fark eder |
| C6 | 4B'deki iş reddi (2 test) ve macera (3 test) kontrolleri yeni XP kuralına göre yazıldı | onay |
| C7 | Dokunma menzili testte 0 ya da 5 ft kabul edilir | onay |

## B. Borç defterinde Kadir'i bekleyenler

| # | Sorun (sade) | Tavsiye |
|---|---|---|
| D-014 | İngilizce iş teklifi "?" ile bitince teklif sayılmıyor | bekle: İngilizce dil desteğiyle birlikte (Faz 6). Kararın zaten bu |
| D-020 | "Sokakta duyulan iş iz bırakır" testi kurulamıyor; yolculuk 41'in 5 adımı bilinen kırık | Faz 2'de düzelt: izler başarı ölçüsünün parçası |
| D-021 | "Muhafızı itiyorum" cümlesi gerçek modelde her zaman kavga sorusu açmıyor (3 denemede 1) | Faz 0'da kendin dene; rahatsız ederse Faz 2'ye al |
| D-023 | Healer's Kit yok | bekle: NPC müttefik işiyle birlikte. Kararın zaten bu |
| D-034 | "Katip" adının değiştirilmesi | yalnız sen: yeni adı söylersen yapılır, yoksa kalsın |
| D-039 | Eski kayıtlardaki 1-3. seviye Wizard'ın büyü kitabı yok; seviye atlayamıyor | bekle: kitap seçim ekranı gelene kadar. Eski kaydın yoksa seni etkilemez |
| D-056 | İyileştirme büyüleri savaş dışında çalışmıyor | Faz 2'ye al: savaştan sonra iyileşememek oynayışta hemen fark edilir |
| D-061 | Yazılamayan XP sessizce ve kalıcı olarak düşüyor, oyuncuya haber yok | oyuncuya tek satır göster ("XP kaydedilemedi"); kalıcı kalsın. Yalnız bozuk ya da çok eski kayıtta olur |
| D-062 | XP dışı bir ödül reddedilince görev her tur yeniden deneniyor ve tur reddediliyor | Faz 2'de düzelt: oyunu kilitleyebilir. Para ve kayıt işi olduğu için bağımsız inceleme ister |

## C. Bugün verilen kararlar (kayıt)

Yol haritası sırası, bulut zinciriyle oynayış, deponun özele çevrilmesi, "kendi anahtarını getir yok", SRD ve kendi dünya, oynayış kapısı, sabah özeti: `YOL_HARITASI_20261112.md` §5.

## D. Kadir'in cevabı (2026-11-12, 13:13)

"Hepsi tavsiye gibi." Buna göre:

- **Onaylandı:** A1, A2, B1-B6, C1, C2, C3, C5, C6, C7.
- **Onaylanmadı, oynayışta denenecek:** A3 ("Evet, tell me about the guard" kavgayı başlatıyor), C4 (para/hırsızlık/getir/ver geçen büyü cümlesi büyü sayılmıyor).
- **Faz 2'ye alındı:** D-020, D-056, D-062 (D-062 para ve kayıt işi: bağımsız inceleme).
- **Karar verildi:** D-061: oyuncuya tek satır gösterilir, düşürme kalıcı kalır.
- **Oynayışta denenecek:** D-021.
- **Bekliyor (karar değişmedi):** D-014, D-023, D-039.
- **D-034 (Katip adı):** yeni ad verilmedi, olduğu gibi kalır.

Borç defteri (`docs/agents/debt-register.md`) bu cevaba göre henüz güncellenmedi; depoda bir sonraki belge PR'ında güncellenecek.
