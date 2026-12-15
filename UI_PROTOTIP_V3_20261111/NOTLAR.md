# Unwritten, his prototipi, 3. tur (ATILABILIR PROTOTIP)

Tek dosya: `index.html`. Repo/ürün koduna ve git'e dokunulmadı. Zar (three.js) V2'deki gibi, değiştirilmedi.

## 1. Statlar
- El yazısı yetenek sayıları + ince mürekkep altçizgisi ve mühür-HP (çatlayan balmumu) korundu.
- Kaldırıldı: set geçişi, kalem ölçer çubukları, mürekkep şişesi.
- Büyü yuvaları: **mum** seçildi (mürekkep kuyusu değil). Neden: yanık/sönük ikilisi tek bakışta okunur, "harcandı" durumu alev sönüşüyle anlatılır, dinlenme efektinde mumların tek tek yeniden yanması hazır bir anlatı verir. Kuyular dolu/boş farkını seviye çizgisiyle zor verirdi.

## 2. Beş sayfa-yerli büyü efekti (hasarla ölçeklenir)
Ortak: ana faz 600-1100 ms, 1,5 sn yatışma; efekt seviyesi kapalı/az/tam ve reduced-motion uygulanır; geçici katmanlar efekt sonunda DOM'dan kalkar; en çok tek küçük canvas; tüm sayfaya CSS filtresi yok; eylem girdisi hiç örtülmez.
- **Ateş:** kenardan yanık izleri (SVG feTurbulence/feDisplacementMap + alfa eşiği, yalnız geçici katmanda), kor kenarlığı, hikâye metnine ısı titremesi (`#heat`, yalnız `#log`), harflerde kömürleşme, canvas'ta ~40 kıvılcım.
- **Soğuk:** kenardan kırağı kristalleri (ince dendrit çizgiler + ince tane), harfler soluk maviye döner, "tink" (WebAudio, isteğe bağlı).
- **Yıldırım:** mürekkep-siyah çatlak, beyaz-mavi çekirdek, 2 karelik parlama (tema değişkeni takası, katman değil), art-görüntü, yanık izi, harf titremesi.
- **Nekrotik:** mürekkep kanaması, harfler çürüyüp solar ve geri döner, küf kenarları, hafif renk solması.
- **Işınsal:** yukarıdan ışık, altın yaldız parıltısı (background-clip:text), ışık hüzmeleri, çiçeklenme, parlak metin.

## 3. Şifa efektleri (kaynağa göre, motor sağlar)
- Kaynak seçimi + miktar + "Şifa al" ve "Canı doldur" düğmeleri büyü denetimlerinin yanında.
- **iksir:** mühür/HP bölgesinde yükselen sıcak sıvı ışıma, kırmızı-altın dalga, metinde kısa sıcaklık.
- **şifa büyüsü:** yumuşak kutsal ışık, yukarı süzülen yeşil-altın zerrecikler (canvas), harfler parlar.
- **dinlenme:** mumlar tek tek yeniden yanar, yavaş mürekkep dolumu, şafak/ay tonu; en uzun ve en sessiz.
- **sınıf yeteneği:** kısa, net altın el parıltısı.
- Mühür "onarılır": çatlaklar altın kintsugi çizgisiyle (stroke-dash) kapanır, kırık mühürde ek dikiş izi kalır.
- **AÇIK MADDE:** gerçek arayüz için motorun bir **şifa kaynağı alanı** sunması gerekir (iksir / büyü / dinlenme / sınıf yeteneği). Burada select ile taklit edildi; hiçbir API uydurulmadı. Kaynağı model seçmemeli.

## 4. Mekân atmosferleri (en çok 14 animasyonlu öğe, gizli sekmede durur, kapalı = yalnız sabit ton)
Han (ateş ışığı metin titremesi, duman, kor): 12 öğe. Orman (3 sis katmanı, yapraklar, ışık hüzmeleri), Zindan (damlalar + halkalar, meşale titremesi, soğuk nefes), Liman (martı gölgesi, dalga ışıltısı, halat gıcırtısı satırı), Yol (toz, rüzgârla eğilen otlar), Mağara (ateşböcekleri, yankılı damla). Hepsi 14 sınırı altında (JS ile sayıldı). "az" seviyesi yarısını kurar.

## 5. Bilgi kutuları
Eşya (dalgalı), kişi (noktalı), yer (kesikli) için ayrı küçük mürekkep altçizgisi. Hover/odak ile kutu açılır, "defterine ekle" kenardaki "Notlar" listesine ekler (yalnız bellekte), eklenince düğme "defterde" olur. Odak + Escape ile kapanır.

## 6. Slop öz denetimi
Kurallar: çok renkli neon yok, cam/blur kart yok, düz yarı saydam renkli şekil içerik üstüne yapıştırılmaz (yeni kural), her efekt sayfa malzemesinden (mürekkep, yanık, kırağı, yaldız) türer.
- Düz opak/yarı saydam katı şekil içerik üstünde: **yok**. Katmanlar metnin ALTINDA (z0) ya da harflerin kendisini boyar.
- Dürüst kalanlar: yumuşak ışık degradeleri (ışınsal/şifa/iksir, metnin altında), bloom ve nekrotik renk solması (`mix-blend-mode: saturation` üst katman, düşük opaklık) ile yanık/kor katmanları. Bunlar şekil değil gürültü maskeli ve kenar bozuk; yine de nekrotik solma ile ışınsal çiçeklenme en "katman" hissi veren yerler, sahibin gözüyle bakılmalı.
- Kenar kristalleri/çatlaklar vektör çizgi; opak dolgu değil.

## Doğrulananlar
Yerleşik tarayıcıda duraklatılmış/sarılmış kare (`__fxSeek`) ile beş efekt ve dört şifa kaynağı kareleri (150/400/800 ms) görüldü ve bir tur iterasyon yapıldı (ateş delik gibiydi, kırağı çok kalındı, nekrotik düz gri perdeydi, ışınsal soluktu: hepsi düzeltildi); gündüz teması dört efektte bakıldı; efekt sonrası DOM artığı 0; `kapalı` = 0 animasyon, `az` = yalnız ton; atmosfer ≤14; konsolda hata yok; bilgi kutusu hover/ekle/Escape çalıştı.

## DOĞRULANAMAYANLAR
- Gerçek zamanlı his: pane arka planda ve data: olarak sarılı, zamanlama, akıcılık, rAF hızı ölçülmedi; kareler duraklatılmış çalıştırıcıdan.
- "tink" sesi dinlenmedi; gerçek klavye Tab odağı ve OS reduced-motion denenmedi.
- Efekt sırasında animasyonlu öğe sayısı geçici olarak 14'ü aşar (kelime/yol WAAPI'leri); yalnız sonrası sayıldı.
- Mobil 375 genişliği V3'te yeniden bakılmadı.
- Son artırılan atmosfer yoğunlukları yeniden ekran görüntülenmedi; gündüz teması atmosferlerde bakılmadı.
