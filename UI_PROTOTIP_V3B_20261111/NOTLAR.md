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
