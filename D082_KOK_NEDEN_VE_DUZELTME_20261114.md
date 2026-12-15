# D-082: "must not jump the story" kırığının kök nedeni ve düzeltmesi

Tarih: 2026-11-14. Yazan: inceleme oturumu (Kadir'in isteğiyle). Taban: main `f645a66b`.
Yama dosyası: `D082_DUZELTME_20261114.patch` (aynı klasör). Yama bir öneridir; uygulayan oturum önce kırmızı testi görür, sonra uygular.

## 1. Kök neden (deneyle gösterildi)

**Oyundaki kusur.** `game-browser.tsx` içindeki `handleStoryScroll`, bir kaydırma olayı geldiğinde hikâye kutusunun ölçüsü son kayda göre değişmişse (genişlik, yükseklik ya da içerik yüksekliği, 1 piksel bile) o kaydırmayı "yerleşim kaydırması" sayıyor ve alta takip açıksa hikâyeyi en alta geri atıyor. Okurun kendi kaydırması ile aynı kareye denk gelen her yerleşim değişikliği okuru alta geri atar.

**Tetikleyen şey yazı tipi olmak zorunda değil.** Ölçüm ortamında Google Fonts'a erişim yok, yazı tipi hiç yüklenmiyor; kırık yine çıktı. Kayıtta görülen tetikleyici: üst şerit (`preview-header`) 136 pikselden 137 piksele çıkıyor, hikâye kutusu 316'dan 315'e iniyor.

**Testteki iki hata.**
1. `createPage` sekmeyi önce adrese açıyor, ekran boyutunu sonra veriyor. Sayfa tarayıcının varsayılan boyutunda (780x437) yüklenmeye başlıyor, sonra yeniden boyutlanıyor. D-086'daki "764x485'ten 390x844'e" durumu buradan geliyor.
2. Sayfanın yüklenmesi beklenmiyor: `document.readyState === 'complete'` yalnız okunuyor, sonucu kullanılmıyor.

## 2. Kanıt

Ölçüm: testin kopyası, Linux, başsız Chromium, 2 çekirdek. Depo dosyası değişmedi.

| Deney | Sonuç |
|---|---|
| Değiştirilmemiş test, olağan koşul | 7/7 genişlik geçti |
| Ekran boyutu komutu 350 ms geciktirildi (yavaş makine taklidi), 360x800 | 44 koşunun 6'sı düştü: 3600, -165 ve 5 piksel |
| Bugünkü kod, betikle kaydırma, aynı anda üst şerit 1 piksel büyütüldü | 7 genişliğin 6'sı düştü |
| Bugünkü kod, gerçek tekerlek kaydırması, aynı anda 1 piksel | 7 genişliğin 5'i düştü |
| Düzeltme + gerçek tekerlek, aynı anda 1 piksel | 7 genişliğin 7'si geçti, 0 piksel |

**CI ile birebir aynı sayılar** (üçüncü deneyden):
- 1440x900: kart üstü -2850.0625, sonra 391.9375 (CI: -2850.0625 -> 390.9375, 3241 piksel). 390.9375 kartın olağan yeri.
- 768x1024: -7363.78125 -> -7679.78125, -316 piksel (CI: PR #43 ikinci deneme, birebir).

**Satır 291 (360x800, alta 4 piksel) için CI verisi:** sabitlenme anında kutu 319 pikseldi (scrollTop 3756 = 4075 - 319), ölçüm anında 315. Yani CI'da da kutu yüklemeden sonra 4 piksel küçülmüş. Neyin küçülttüğü bilinmiyor.

## 3. Düzeltme (yamadaki üç parça)

1. **Oyun, `game-browser.tsx` (+15 -3):** hikâye kutusunda okurun kendi girdisi (tekerlek, dokunma, tuş, işaretçi, odak) not edilir. Bu girdiden sonraki 500 ms içinde gelen kaydırma, yerleşim aynı anda değişse de okurun sayılır; kaydırma olayları süreyi uzatır (dokunmatik süzülme). Okur girdisi yoksa davranış bugünküyle aynıdır; D-086 koşulu ("okur dokunmadan yerleşim değişirse takip sürer") bozulmaz.
2. **Tarayıcı testi, `createPage`:** sekme `about:blank` açılır, ekran boyutu verilir, sonra adrese gidilir; sayfanın ve yazı tiplerinin yüklenmesi beklenir (`readyState`, `document.fonts.ready`, iki kare).
3. **Tarayıcı testi, kaydırma adımı:** okur önce gerçek tekerlekle 300 piksel yukarı çıkar, sonra kart kutunun ortasına getirilir. 2 piksel sınırı ve doğrulama aynı.
4. **Tarayıcısız test, `play-viewport.test.mjs`:** düzenek okur girdisini ve saati tanır; üç yeni test: okurun 1 piksellik değişikliğe denk gelen kaydırması geri alınmaz; aynı hareket okur girdisi olmadan takibi sürdürür; eski okur girdisi sonraki yerleşim kaydırmasını sahiplenmez.

2. ve 3. maddeler testin ne yaptığını değiştirir: "gevşetme olabilir" diye işaretlenip Kadir'in onay listesine girmeli.

## 4. Doğrulanan

- Yeni tarayıcısız test düzeltme olmadan kırmızı, düzeltmeyle yeşil; `play-viewport.test.mjs` 25/25 (D-086 koruma testi dahil).
- Tarayıcı testi dosyasının 7 testi geçti; ilk test ağır işlemci yükü altında 6 koşunun 6'sında geçti.
- Yama PR #43'ün ucuna (`6465e4fa`) temiz uygulanıyor; PR #44 ile çakışma yok. Üçü birlikte: 43 test, 0 başarısız, 0 atlanan.
- Tip denetimi: bu ortamda çalışma alanı kitaplıkları derli olmadığı için düzeltmeli ve düzeltmesiz aynı 316 hata çıktı; düzeltme yeni hata eklemedi. Gerçek tip denetimi uygulayan oturumda koşulmalı.
- PR #44'teki yazı tipleri: 20 dosya, 451.260 bayt, hepsi `wOF2` imzalı, 5 lisans metni, stil dosyalarında Google adresi yok.

## 5. Doğrulanmayan

- CI'da yerleşimi kaydırmayla aynı anda neyin değiştirdiği (yazı tipi, geç boyutlanma ya da başka şey). Düzeltme tetikleyiciye bağlı değil; yine de kanıt CI koşularıdır.
- Gerçek telefonda dokunmayla kaydırma. Yalnız başsız masaüstü Chromium'da denendi; Kadir'in oynayışında bakılmalı: cevap gelirken yukarı kaydırınca alta atıyor mu.
- Satır 291'in bu düzeltmeyle bittiği. Yüklenmeyi bekleme adımı hedefliyor; burada üretemedim.
- 500 ms süresi ölçüme değil yargıya dayanıyor.

## 6. Açık kalan (deftere)

- Okur girdisi olmayan kaydırma (tarayıcının sayfada bul özelliği, bazı ekran okuyucular) yerleşim değişikliğine denk gelirse yine alta atılır. Seyrek; D-082'nin altına park.
- `storyScrollRef` düğümü `entries.length` değişmeden yeniden kurulursa gözlemci ve girdi dinleyicileri eski düğümde kalır. Bugün de böyle; görülmedi, bakılmadı.
