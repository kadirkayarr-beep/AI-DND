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

---

# 3B turu (V3 sahibi geri bildirimi; geri kalan her şey aynen korundu)

## Değişenler
- **Soğuk:** pencere camında kırağı. Küçük bir tiling canvas'ta bir kez üretilen ince tane/iğne dokusu (gece/gündüz için birer, data URL önbellekte), yamalı yoğunluk; kenardan içe doğru üç katman halinde (farklı kayma/ölçek) uzar, kenar-maskesi `--w`. Dal, kar tanesi ikonu, bulut/mist dokusu yok. Harfler solar (renk + text-shadow, sayfa bulanmaz), kenara yakın harf önce. Çok hafif nefis sisi (tepe .12), en çok 4 kıl çatlak (1px, opaklık .3). Son 600 ms'de kırağı geri çekilir/erir (kırılgan yatışma), "tink" bu anda.
- **Yıldırım:** çizim bolt yok. 90 ms'lik sert mavi-beyaz pozlama (tam sayfa, opaklık yumuşak iner), tek karelik keskin metin gölgesi, tohumdan (`window.__boltSeed`) üretilen ince Lichtenberg yanığı (1-2px, kahve-siyah + soluk mavi parıltı, yalnız efekt süresince var olan canvas, ~400 ms'de büyür), harflerin tek titremesi, ozon sisi; toplam 1,2 sn'de sıfıra iner.
- **Notlar:** başlık + sayı + kapat/aç düğmesi (`aria-expanded`), grid-rows animasyonlu kapanma, durum `localStorage` (try/catch), varsayılan masaüstü açık / mobil kapalı. Kapalıyken küçük sekme (başlık + sayı). "Defterine ekle" çalışıyor.

## Kalıcı katman hatası: kök neden ve onarım
**Üretemedim.** Yerleşik tarayıcıda gerçek zamanlayıcılarla V3'ün yıldırımı 4 hasar değeri, hızlı ardışık tıklama ve üst üste efektte de temiz bitti; yani sahibin gördüğü durumu burada birebir tekrarlayamadım. Koddan çıkan gerçek zayıflıklar (hepsi kapatıldı), en olası sırayla:
1. Temizlik tek yola bağlıydı: kurtarma zamanlayıcısı yalnız efekt fonksiyonunun SONUNDA (`runClock`) kuruluyordu. Efekt fonksiyonu daha önce hata verirse (ya da `__fxManual` kalmışsa) zamanlayıcı hiç kurulmuyor, katman bir sonraki efekte kadar sayfada kalıyordu. Yıldırım en çok DOM ve geometri kuran efekt olduğu için en olası kurban. Önceki ajanın duraklatılmış-sarma testi `__fxManual` ile zaten zamanlayıcıyı kapatıyor ve hata yolunu hiç çalıştırmıyordu, bu yüzden bunu gizledi.
2. `freeze()` (hit-stop) çalışan TÜM animasyonları, efekt animasyonları dahil duraklatıp 60 ms sonra `play()` ediyordu; arada `fxClean` iptal ettiyse iptal edilmiş animasyon canlandırılabiliyordu.
3. Yalnız sürenin bitişine güvenilen tek zamanlayıcı; `animationend`/`onfinish` yolu yoktu; `visibilitychange` yalnız gizlenince temizliyordu.
Onarım: merkezi `activeEffects` kaydı (spell, şifa, vuruş lekesi `blot`); temizlik (a) tüm animasyonlar `onfinish`/`oncancel` ile bitince + `animationend`/`transitionend`, (b) `startFx` içinde kurulan sert zamanlayıcı (süre + 400 ms), (c) sekme gizlenince ve `pagehide`, (d) yeni efekt başlayınca (blot ayrı tür), (e) efekt içinde hata olursa try/catch ile. `freeze()` artık `fx` animasyonlarına dokunmaz. `window.__effectLeftovers()` DOM'daki efekt düğümü + `flash` sınıfı + `#log` filtresi + `fx` animasyonu + kayıt sayısını verir (temizse 0); `window.__flushEffects()` hepsini boşaltır. Atmosfer döngüleri (`#atmo`) tasarım gereği kalıcı sahne öğeleridir, efekt değil, sayılmaz; atmosfer kaynaklı geçici DOM düğümü yok.

## Doğrulananlar (gerçek zamanlı, yerleşik tarayıcı, gerçek setTimeout'lar, 100 ms yoklama)
- Beş büyü (ateş, soğuk, yıldırım, nekrotik, ışınsal), dört şifa kaynağı (iksir, şifa büyüsü, dinlenme, sınıf yeteneği), düz vuruş ve bir kesme zinciri (yıldırım+soğuk+şifa 250 ms arayla): her birinde `__effectLeftovers()` 0'a indi (yıldırım ~1,35 sn, soğuk ~2,4, dinlenme ~3,8; hepsi 6 sn içinde) ve 400 ms sonra hâlâ 0. Konsolda hata yok.
- Hata yolu simülasyonu: rAF kapatılınca (sürüş döngüsü yok) sert zamanlayıcı yıldırımı 1,8 sn'de temizledi; `visibilitychange` (hidden) soğuk efektini ortasında 72 → 0 yaptı.
- Gerçek zamanda ~560/1600 ms soğuk, ~376/741 ms yıldırım ve efekt sonu temiz sayfa ekran görüntüleri; sarma ile 30/160/400/800/1000/1750 ms kareleri. Bir iterasyon: ilk soğuk TV karıncası gibiydi (düz ve yoğun) -> yamalı yoğunluk, daha kısa iğneler, daha dar cephe, daha az opaklık. Yıldırım gece temasında çekirdek çok koyu görünmüyordu -> çekirdek siyahı ve mavi parıltı biraz artırıldı.
- Notlar: mobil genişlikte (460) varsayılan kapalı, aç/kapa, sayı, ekleme ve sekme doğrulandı.

## DOĞRULANAMAYANLAR
- Sahibin gerçek tarayıcısındaki kalıcı yıldırım hatası tekrarlanamadı; kök neden yukarıdaki kod zayıflıklarından çıkarım. Sahibin tarayıcısında bir kez tekrar denenmeli.
- `localStorage`: yerleşik pane `data:` olarak açıyor ve depolama kapalı; try/catch yoluna girildi, kalıcılık (yeniden yüklemede hatırlama) denenemedi. Masaüstü genişliğinde (>=720) varsayılan "açık" yalnız koddan.
- Soğuk/yıldırım 150/400/800 ms kareleri tam bu anlarda gerçek zamanlı alınamadı (araç gecikmesi ~300-400 ms); tam anlar sarma ile, gerçek zamanlı kareler yakın anlarda.
- Yıldırım pozlamasının 2 kare / 90 ms'lik ince zamanlaması ve tek karelik metin gölgesi gözle görülmedi; yalnız sarma ve hesaplanmış anahtar kareler.
- Gündüz temasında yıldırım Lichtenberg figürüne bakılmadı; soğuk gündüzde bir kez görüldü (harf rengi biraz koyulaştırıldı, yeniden görülmedi). "tink" sesi dinlenmedi.

---

# V4 turu: sahne atmosferi (okuma temasından bağımsız katman)

V3b'deki her şey (efekt kaydı, `__effectLeftovers()`, şifa/büyü efektleri, notlar) aynen duruyor. Eski V3b mekân katmanı "Eski mekân katmanı (V3b)" seçicisinde duruyor, varsayılan "Yok" (karşılaştırma içindir).

## Ne var
- **Demo paneli** (defterde, `<details>`, açılır/kapanır): zaman dilimi kaydırıcısı (şafak, sabah, öğleden sonra/altın saat, akşam, gece), mekân (orman, yol, han, zindan, liman), kalabalık 0-3 (boş, sakin, dolu, kalabalık), ateş (yanıyor/sönüyor). Dış mekânda kalabalık ve ateş denetimleri tablodan gelen veriyle devre dışı kalır.
- **Tek JSON tablosu** (`#atmoTable`): `kinds` (outdoor, indoor) x `periods` -> ön ayar (tint, bloom {renk, x, y, r}, win, vig, fog, mote {renk, n, glow}); indoor için ayrıca `crowd[0..3]` ve `fire.on/off`; `places` mekân başına yalnız sayı/metin (tür, pencere çarpanı, parçacık sürüklenmesi, ateş konumu, Türkçe örnek satırlar); `themes` yalnız katman çarpanları ve kontrast hesabının sayfa/metin renkleri. Kodda mekâna özel dal yok: `resolve(state, tema)` jenerik.
- **Girdi yalnız `state`** = `{time_of_day, place, place_kind, crowd, fire}` (motor olgularının taklidi). `window.__scene.set({...})` ile sürülür. Modelden gelen hiçbir değer atmosferi sürmez.
- **Sayfa-yerli katmanlar** (`#scene`, kağıdın içinde, metnin ALTINDA, z0): kağıt tonu, sıcak/soğuk yıkama (kalabalık ve ateşten), ışık parıltısı (yön = bloom konumu), pencere ışığı (iki dar huzme, yalnız han), ateş ışıması (titrer), iki sis bandı, vinyet, sürüklenen zerrecikler (polen/toz/ateşböceği/tuz; mekâna göre yön ve hız). Klip-art, ikon, şekil yok.
- **Dış mekân** döneme göre güçlü değişir; **iç mekân** sabit taban (aynı tint/vinyet/sis) korur, yalnız han pencere ışığı döneme göre değişir; kalabalık ve ateş sıcaklık, duman/toz sayısı ve sis yoğunluğunu değiştirir.
- **Efekt seviyesi:** kapalı = yalnız sabit ton (hareket, sis, zerrecik, geçiş yok), az = yarım zerrecik ve tek sis, tam = hepsi. `prefers-reduced-motion` CSS ile aynı şekilde sabit tona düşer.
- **Geçiş:** dönem/kalabalık/ateş değişince 1,5 sn'lik yavaş çapraz geçiş (kayıtlı `@property` renk/yüzde değerleri üzerinde CSS transition; zerrecikler `--on` ile 1,5 sn'de görünür/kaybolur). Örnek satır 0,7 sn söner, yenisi 0,7 sn belirir.
- **Hareketli öge bütçesi (en çok 14):** en çok 10 zerrecik + 2 sis + 1 ateş titremesi = 13; eski V3b katmanı açılırsa onun öğeleri bütçeden düşülür (alev, sis, zerrecik sırasıyla kısılır).
- **Örnek satırlar:** her mekân x dönem için bir cümle (25); han ve zindanda kalabalık (4) ve ateş (2) cümlesi eklenir. Örn. han, akşam, dolu, ateş yanıyor: "Pencerelerden eğik, kızıl bir ışık giriyor ve tavan kirişlerine çıkıyor. Salon dolu; sesler birbirine karışıp tek bir uğultu olmuş. Ocak yanıyor, odanın bir yanı sıcak."
- **Gece teması farkı:** gece temasında (parlak metin) katmanlar koyu tonlu "sayfa rengi" gibi çalışır (renk x0,3, alfa çarpanı yüksek), ışık katmanları çok kısık. Gündüz temasında koyulaşma sınırlı. Kontrast bütçesi bunu zorlar; yan etki: gece temasında atmosfer ince.

## Kontrast (sayısal)
Yöntem: her mekân x dönem x (kalabalık 0-3 x ateş) x tema için 10 katman (tint, wash, bloom, win, fire, fog x2, vig, mote, ışık havuzu) tepe değerlerinde alfa-bileşim; katmanların her alt kümesi (hepsi aynı pikselde dahil) denenir, en kötü oran alınır. Metin: `--text`, soluk metin: `--muted` (sahne satırı, bölüm başlığı, "Sen:" satırları). Tablo "zerreciksiz" (zerrecik 2-3 px nokta). Hücre = o grup içindeki tüm mekân/kalabalık/ateş durumlarının en küçüğü; metin / soluk.

| Dönem | gece-tema dış | gece-tema iç | gündüz-tema dış | gündüz-tema iç |
|---|---|---|---|---|
| Şafak | 8,93 / 4,65 | 9,60 / 4,99 | 9,66 / 5,59 | 8,31 / 4,81 |
| Sabah | 8,71 / 4,53 | 9,58 / 4,98 | 10,93 / 6,33 | 8,31 / 4,81 |
| Öğleden sonra | 9,00 / 4,68 | 9,60 / 4,99 | 10,03 / 5,80 | 8,31 / 4,81 |
| Akşam | 10,65 / 5,54 | 9,60 / 4,99 | 8,21 / 4,75 | 8,21 / 4,75 |
| Gece | 10,65 / 5,54 | 9,60 / 4,99 | 8,51 / 4,92 | 8,31 / 4,81 |

- **En küçük, zerreciksiz:** metin **7,83**, soluk metin **4,53** (hepsi >= 4,5). Hesap tarayıcıda `__scene.contrast('all', false)`.
- **Zerrecik tepe değerinde tam glif altındaysa:** metin 5,54 (geçer), soluk metin **2,88** (geçmez; yerel, ~3 px nokta, bir zerrecik bir harfin altından geçtiği an). Gece temasında soluk metinin payı çok dar olduğu için zerrecik alfası daha fazla artırılamadı. `__scene.contrast('all', true)`.
- Işık havuzu (V3b, kalem ucunu izleyen) hesaba dahil. Tablo kodla aynı sabitleri kullanır; tablodaki sayfa/metin renkleri `:root` değerlerinin elle kopyasıdır.

## Doğrulananlar (yerleşik tarayıcı, gerçek zamanlayıcılar)
- Konsolda hata yok. 11 farklı atmosfer + efekt koşusu sonunda `__effectLeftovers()` her seferinde 0: 5 büyü (ateş, soğuk, yıldırım, nekrotik, ışınsal), 4 şifa kaynağı, düz vuruş ve gündüz temasında yıldırım; sahne animasyonu hep 11-12 öğe kalıp çalışmaya devam etti, efektle çakışmadı.
- Hareketli öğe sayısı: 25 kombinasyon x kalabalık 0/3 (tam) en çok 12; eski V3b katmanı da açıkken 14; kapalı: 0.
- Çapraz geçiş: akşam -> gece geçişinde ~850 ms'de ara değer (pencere rengi (204,147,157) -> hedef (150,180,255)), 1,7 sn'de hedefte.
- Ekran görüntüleri: orman x 5 dönem (gece teması), han x sabah/akşam x boş/kalabalık (ateş yanıyor), gündüz temasında orman sabah ve han öğleden sonra kalabalık ateş sönük; ayrıca ikindi/gece orman büyük. Okunabilirlik gözle sağlam.
- Örnek satırlar kalabalık/ateş/dönemle doğru birleşti.

## DOĞRULANAMAYANLAR
- 800x414'lük pane yüzünden ekran görüntüleri küçük ve ayrı ayrı alındı; tek birleşik 8'li ızgara görseli üretilmedi. Atmosfer farkı gece temasında ince, ince ayar sahibin gözüyle yapılmalı.
- `prefers-reduced-motion` (işletim sistemi) gerçekten denenmedi; yalnız CSS kuralı ve `kapalı` düğmesi (aynı kurallar) sınandı.
- Mobil genişlik (375) bu turda bakılmadı.
- Zerrecik sürüklenmesi mekân değişince bir anlığına atlayabilir (animasyon değişkenleri anında değişir; yalnız soluk 2-3 px noktalar).
- Gerçek akıcılık/kare hızı ölçülmedi.
- Kontrast hesabı modeldir (alfa bileşimi); gerçek renderlanmış piksellerden okunmadı. Sis gradyanı iki bantın çakışması hesapta iki katman olarak var.
- Sahne satırları Türkçe örnektir, dilbilgisi sahibin gözünden geçmedi.

## Bu atmosferin motordan isteyeceği olgular
- `time_of_day`: 5 değerli sıralı küme `safak | sabah | ikindi | aksam | gece` (ikindi = öğleden sonra/altın saat). Dönem sınırlarını ve gün ilerleyişini motor belirler.
- `place_kind`: `outdoor | indoor` (+ mekân kimliği: orman, yol, liman, han, zindan; bu tabloda mekân kimliği örnek metin ve parçacık sürüklenmesi için kullanılıyor).
- `crowd`: tamsayı 0-3 (boş, sakin, dolu, kalabalık), yalnız iç mekânda anlamlı; motor sahnedeki NPC sayısından türetir.
- `fire`: ikili (yanıyor/sönüyor), iç mekân ısı kaynağı için; ileride `light_source` (meşale, mum, ocak) ve ışık seviyesi gibi bir alana genişleyebilir.
- Pencere ışığı hanın "pencere var mı" olgusu: tabloda `windowK` (han 1, zindan 0); motor mekâna `has_window` yazabilir.
- Hava (yağmur, kar, sis) bu turda yok; eklenirse ayrı bir olgu (`weather`) ve tabloda ek katman gerekir.
- Hiçbir değer model çıktısından gelmemeli; model yalnız anlatı metnini yazar, atmosfer motor olgusundan sürülür.
