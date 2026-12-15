# Kitap yönü taslağı: kararlar ve notlar (13 Kasım 2026)

**Durum:** Kadir bu taslağı tema setinin (plan adımı A1) **hedef resmi** olarak onayladı (13 Kasım 2026, 18:55).
**Kadir'in sözü:** "Onaylıyorum ama notlara geliştirilecek diye yaz; bu yalnız taslak, son hâli değil."

Bu belge kararları kaydeder. Kod değildir, plan değildir. Bir oturum arayüz işine başlamadan önce bunu ve `hedef-resimler/` klasörünü okur.

## 1. Bu klasörde ne var

| Yol | İçerik |
|---|---|
| `hedef-resimler/` | 13 ekran görüntüsü: 1440×900 ve 390×844. Arayüz kuralındaki "hedef resim" budur. |
| `kaynak/` | Taslağın altı ekran dosyası (`.dc.html`), dizin dosyası ve iki kâğıt dokusu. Renk, ölçü ve çizimlerin kesin değerleri buradadır. |
| Canlı taslak | Claude'daki "Unwritten kitap yönü taslağı" sayfası. Düğmeleri çalışır. Yalnız Kadir açabilir. |

`kaynak/` dosyaları oyunun kodu değildir ve oyuna kopyalanmaz. Yalnız değer ve çizim kaynağıdır.

## 2. Kadir'in kararları

| No | Karar |
|---|---|
| T1 | **Yön kitaptır.** Açık kitap, iki sayfa, bez cilt, sayfa yığını, sırta doğru kavis, kurdele, sayfanın üstünden çıkan ayraçlar. |
| T2 | **Varsayılan düzen: hikâye iki sayfaya yayılır.** Karakter, Çanta, Dünya ve Günlük ayraçla açılır. |
| T3 | **Ayarlar'da "Arayüz" bölümü olur.** İçinde görünüm, sayfa düzeni, el yazısı ve yazı boyu bulunur. İleride başka düzenleme seçenekleri eklenebilir. |
| T4 | **Sayfa düzeni seçilebilir:** "İki sayfa hikâye" (varsayılan) ve "Karakter açık" (karakter sayfası sağda hep açık). |
| T5 | **Hiçbir hikâye satırı kaybolmaz.** Defter açıldığında hikâyenin son yazılan kısmı ve yazma alanı sol sayfada görünür kalır. Eski satırlara geri gidilebilir. |
| T6 | **Gece, siyah sayfa değildir.** Sayfa sararmış kâğıttır, oda karanlıktır, ışık yukarıdan düşer. |
| T7 | **Işık kaynağı:** kitabın üst kenarına kıskaçla tutturulmuş eski bir pirinç okuma lambası. Gündüz görünmez. |
| T8 | **Görünüm hikâyedeki saati izler** (varsayılan). Elle Gündüz, Gece ve Karanlık seçilebilir. |
| T9 | **"Karanlık" (koyu sayfa) seçeneği kalır.** |
| T10 | **El yazısı sırası: B (Kalam), A (Charm), C (Bad Script).** Varsayılan B. Üçü de Ayarlar'dan seçilir. |
| T11 | **Mekân atmosferi kitabın çevresinde gösterilir** (ışık, renk; ileride ses). Atmosfer hattının (Hat C) işidir. |
| T12 | **Açıklama yazısı yok.** "4'te 2 yanıyor" gibi satırlar kaldırıldı; mum grubunun altında yalnız seviye adı yazar. |
| T13 | **Süs için renk lekesi yok.** Yazma alanının yanındaki ışık lekesi kaldırıldı. |

## 3. Planın 17 tasarım sorusuna etkisi

- **6. soru değişti.** Eski cevap: "gece, gündüz ve cihaz ayarı". Yeni cevap: T8. "Cihaz ayarını izle" seçeneği taslakta yok. Ruling: çıkarıldı, çünkü varsayılan artık hikâyenin saati; yanlışsa bir seçenek eklemek kolaydır.
- **17. soru değişti.** Eski cevap: "iki sayfalı düzen şimdi, sayfa çevirme sonra". Yeni cevap: T2, T4 ve T5. Sayfa çevirme hareketi yine sonraya (Hat C) kalır.
- **Renk temaları** (cilt rengi olarak) sonraya kalır; değişmedi.
- **Diğer 15 cevap:** Kadir'in 13 Kasım kararıyla "hepsi öneri gibi".
- **11 Kasım tarihli `UI_TASARIM_PLANI`'ndaki gece sayfası rengi (#11161B)** artık varsayılan gece değildir. "Karanlık" seçeneğinin rengi olarak kalır.

## 4. Taslakta uygulanan tasarım ilkeleri

1. **İki el.** Hikâyeyi anlatan düz yazıyla sayfanın gövdesinde yazar. Kuralın söylediği her şey (para, zar, iş, geri alma) kenarda, yeşil ve eğik yazıyla, küçük bir simgeyle durur. Oyuncunun sözü el yazısıdır.
2. **Yazılmamış olan boş satırdır.** Notlar, köken, henüz bilinmeyen yerler çizgili boş satır olarak görünür.
3. **Her biçim bir veri taşır.** Mühür candır (çatlak hasarı gösterir, ortasında karakterin baş harfi vardır). Mum büyü yuvasıdır (yanan dolu, sönük harcanmış). Kurdele kayıttır. Sayfa numarası tur sayısıdır.
4. **Altın azdır.** Yalnız kalem ucunda, yazma çizgisinde ve "yeni" olan kenar notunda kullanılır.
5. **Kırmızı yalnız mühür ve kurdelededir.**
6. **Geri alınan hamle silinmez,** üstü çizilir.
7. **Kaçınılanlar:** tümü büyük harf etiketler, orta nokta ile birleştirilmiş satırlar, altın çerçeveli kutular, yanık parşömen, gotik yazı, sol kenarı renkli kutular.
8. **Düğmeler en az 44 piksel.** Metin, arkasındaki gerçek zemine karşı okunurluk eşiğini geçer (küçük metinde 4,5'e 1).

## 5. Renk ve yazı değerleri

Kesin değerler `kaynak/Main.dc.html` içindeki stil bölümündedir. Özet:

| Ad | Gündüz | Gece (okuma ışığı) | Karanlık |
|---|---|---|---|
| Sayfa | `#DCD8C8` | `#D4C394` | `#11161B` |
| Mürekkep (ana metin) | `#26211A` | `#1F1810` | `#E6DFCE` |
| Soluk (etiket, ikincil) | `#4A4439` | `#30281B` | `#A9A595` |
| Hakem (kenar notu) | `#1D5145` | `#0F362E` | `#7DB5A8` |
| Altın (yeni, kalem) | `#603F08` | `#4D3003` | `#D9A441` |
| Çizgi | `#B4AE9B` | `#8E7F56` | `#2E3840` |
| Cilt bezi | `#2D4A44` | `#1F2C29` | `#1B2C2A` |
| Mühür ve kurdele | `#A8332E` (üç temada aynı) | | |

| Yazı | Değer |
|---|---|
| Gövde | Literata, 19 piksel, satır aralığı 1,55. "Büyük" seçeneğinde 21 piksel. |
| Oyuncunun eli | Kalam, 20 piksel (B). Charm 23 piksel (A). Bad Script 21 piksel (C). |
| Kenar notu | Literata eğik, 15 piksel. |
| Etiket | Literata, 14 piksel. |
| Sayfa başlığı | Literata eğik, 27 piksel. |
| Hikâye sütunu | 1440 piksel ekranda 418 piksel metin ve 150 piksel kenar notu (satır başına yaklaşık 45 harf). |

**Kural:** yazı tipleri oyunun içinde gelmelidir, ağdan değil. Geç gelen ağ yazı tipi sayfayı yeniden dizer; bu, borç defterindeki D-082 kırığının nedenidir.

## 6. Doğrulananlar

Taslak, tasarım sayfasının kendi çalışma motoruyla başsız tarayıcıda çizdirildi; her ekran görüntüsüne bakıldı.

- Altı ekran, üç tema, iki sayfa düzeni, beş ayraç, üç el yazısı, iki yazı boyu: toplam 20'den fazla durum.
- Her düğme tıklandı; yazılıp gönderildi (Enter ve düğme); düzenler ve ayraçlar arasında geçişte gönderilen satırın kaybolmadığı ölçüldü.
- Ölçümler: sayfa dışına taşma yok, 44 pikselden küçük düğme yok, konsol hatası yok. Kontrast, metnin arkasındaki gerçek piksellerden ölçüldü; sorun yok.

**Doğrulanmayanlar**

- Kadir'in tarayıcısındaki görünüm (yazı tiplerinin ağdan yüklenişi dahil).
- Klavye ile gezinme ve ekran okuyucu.
- Motorun arayüze "hikâyedeki saat" bilgisini bugün verip vermediği (T8 buna bağlı).
- Türlerin özellik listeleri ve bütün örnek metinler. Bunlar oyunun gerçek metni değildir.

## 7. Geliştirilecekler (taslak son hâl değildir)

| No | Konu | Not |
|---|---|---|
| G1 | **Sayfalama** | Metin sayfa dolunca karşı sayfaya geçmeli, iki sayfa dolunca sayfa çevrilmeli. Taslakta yok; uzun metin sayfanın içinde kayıyor. En riskli iş budur. |
| G2 | Sayfa çevirme hareketi | Hat C. |
| G3 | Elle çizilmiş görseller | Mühür, mum, kalem, lamba kodla çizildi. Gerçek oyunda çizim daha iyi durur. Hat C. |
| G4 | Tasarlanmamış ekranlar | Kurulumun diğer yedi adımı, savaş sayfası, dükkân, seviye atlama, giriş ve kayıt ekranları. |
| G5 | Savaşta sağ sayfa | Öneri: savaş başlayınca sağ sayfa kendiliğinden savaş sayfasına döner. Karar verilmedi. |
| G6 | Telefon | Tek sayfa çalışıyor. Ayarlar bölümü ve okuma lambası telefonda yok. |
| G7 | Kitabın ekranla büyümesi | Taslak sabit 1440×900. Geniş ekranda kitap büyümeli. |
| G8 | Tür sayfasının sol altı | Boş kalıyor. Aday: seçilen türün çizimi ya da portre. |
| G9 | Gündüz çevresi | Gece için ocak kızıllığı örneği var; gündüz için mekân atmosferi tasarlanmadı. |
| G10 | Karanlık temada ışık | Okuma lambası yalnız gece temasında görünüyor. |
| G11 | "Arayüz" bölümünün kapsamı | Kadir: düzenleme, yazı biçimleri "ve benzeri". Başka hangi seçeneklerin gireceği belirlenmedi. |
| G12 | Gerçek metin | Çanta, günlük, dünya ve tür metinleri motorun verisinden gelmeli. |
| G13 | Gönder ve mikrofon | Taslakta gönderilen satır eklenir, cevap gelmez. Mikrofon yalnız düğmedir. |

## 8. Hedef resimler

| Dosya | Ne gösterir |
|---|---|
| `01-oyun-gece-iki-sayfa-1440.png` | Varsayılan ekran: gece, hikâye iki sayfada, lamba yanıyor. |
| `02-oyun-gunduz-iki-sayfa-1440.png` | Aynı ekran, gündüz. |
| `03-oyun-gece-karakter-acik-1440.png` | Karakter ayracı açık; hikâyenin son kısmı solda. |
| `04-oyun-gunduz-canta-1440.png` | Çanta. |
| `05-oyun-gece-dunya-1440.png` | Dünya. |
| `06-oyun-gece-gunluk-1440.png` | Günlük. |
| `07-oyun-gece-ayarlar-1440.png` | Ayarlar, "Arayüz" bölümü açık. |
| `08-oyun-karanlik-1440.png` | Karanlık tema. |
| `09-kurulum-gece-1440.png` | Karakter kurma, tür adımı, gece. |
| `10-kurulum-gunduz-1440.png` | Karakter kurma, tür adımı, gündüz. |
| `11-telefon-gece-hikaye-390.png` | Telefon, hikâye. |
| `12-telefon-gunduz-karakter-390.png` | Telefon, karakter, gündüz. |
| `13-el-yazisi-secenekleri.png` | Üç el yazısı yan yana. |

## 9. Çizimlerin yeri (`kaynak/` içinde)

Bu çizimler A1'de **aynen alınabilir** (Kadir, 13 Kasım 2026). Düzen işaretlemesi ve stil kodu alınmaz.

| Çizim | Dosya | Nasıl bulunur |
|---|---|---|
| Ortak tanımlar (renk geçişleri, süzgeçler, mum simgeleri) | `Main.dc.html` | Kökün hemen altındaki gizli `<svg>` içindeki `<defs>`; kimlikleri `uw-` ile başlar. |
| Mum, yanan | `Main.dc.html` | `<symbol id="uw-mum">` |
| Mum, sönük | `Main.dc.html` | `<symbol id="uw-mum-sonuk">` |
| Can mührü, büyük | `Main.dc.html` | `class="muhur-buyuk"` taşıyan `<svg>` (Karakter sayfası). Kenar yolu, `uw-balmumu` süzgeci, `uw-mum-kirmizi` ve `uw-cukur` geçişleri, üç katmanlı baş harf, çatlak. |
| Can mührü, küçük | `Main.dc.html` | Sağ üst durum şeridindeki 38 piksellik aynı çizim. |
| Mühür, basılmamış | `KurulumGece.dc.html` | `aria-label="Can mührü, henüz basılmadı"` |
| Seçim damgası | `KurulumGece.dc.html` | `aria-label="Seçildi"` |
| Okuma lambası | `Main.dc.html` | `class="fener"` taşıyan `<svg>`; `uw-pirinc` ve `uw-oz` geçişleri. Işık halesi ayrı öğedir: `class="isik-topu"`. |
| Kalem ucu | `Main.dc.html` | Yazma satırının ilk öğesi, 38 piksellik `<svg>`. |
| Kenar simgeleri | `Main.dc.html` | `class="kenar"` içindeki 16 piksellik `<svg>`'ler: para, zar, iş, geri al, kural. |
| Kurdele | `Main.dc.html` | `aria-label`'ı "Kurdele ayraç" ile başlayan `<svg>`; `uw-kurdele` geçişi. |
| Kâğıt dokusu | `kagit-tanesi-acik.png`, `kagit-tanesi-koyu.png` | 256 piksellik, yinelenen iki resim. Gündüz ve gece koyu olanı, karanlık tema açık olanı kullanır. |

**Renk kuralı:** çizimlerin içindeki gölge ve ışık renkleri çizimin parçasıdır (resimdeki pikseller gibi) ve olduğu gibi kalır. Yalnız temaya göre değişen üç renk değişkenden gelir: mumun kenar çizgisi (`--mum-cizgi`), sönük mumun dumanı (`--soluk`) ve kalem ucu (`--mum`). Çizim renklerini tek tek değişkene bağlamak görüntüyü bozar.

**Kullanılmayan tanımlar:** `uw-demir` ve `uw-fener-cam` eski asılı fenerden kaldı; alınmaz.
