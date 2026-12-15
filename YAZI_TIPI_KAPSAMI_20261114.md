# Yazı tipi kapsamı: oyun arayüzünün yazı tiplerini depoya almak

Tarih: 2026-11-14. Yazan: plan oturumu. Karar: Kadir ("evet, şimdi; kod oturumu yapacak").
Bu belge kapsamdır; kod içermez. Sayılar 2026-11-14'te ölçüldü; "doğrulamadım" denen yerler ölçülmedi.

## Neden

Borç defteri D-082'nin (1) parçası: oyun ekranının yazı tipleri ağdan geliyor ve geldiği an sayfayı yeniden diziyor. Bu, "expanding result details must not jump the story" testini CI'da rastgele düşürüyor (son düşüş: main koşusu 43514505390, 1440x900, 3241 piksel).

Sınırı: bu iş yalnız (1) parçasını küçültür. (2) parçası, yani `game-browser.tsx` içindeki kaydırma mantığı, açık kalır (D-082, D-086). Yazı tipleri depoya girince kırığın tamamen biteceği kanıtlı değil.

## Bugün ağdan gelenler

Tek kaynak: `artifacts/ai-dnd-experience/src/index.css` dosyasının 1. satırı (Google Fonts, `display=swap`). `index.html` içinde yazı tipi bağlantısı yok.

| Aile | İstenen kalınlık ve biçim | Nerede kullanılıyor |
|---|---|---|
| Cinzel | 500, 600, 700 | başlıklar, rozetler (`.dnd-display`, `.brand-name` ve benzerleri) |
| Cormorant Garamond | 400, 500, 600; italik 400, 500 | `--app-font-serif`, `--unw-font-display` |
| Spectral | 400, 600; italik 400 | okuma yazısı, `--unw-font-read` |
| Atkinson Hyperlegible | 400, 700; italik 400 | disleksi ayarı (`data-unw-font="dyslexia"`) |
| DM Sans | 400, 500, 600, 700 | `--app-font-sans`, `--app-font-mono` |

`--unw-font-read` içinde adı geçen Literata ağdan istenmiyor; yalnız yedek ad olarak duruyor.

## Kaç dosya, kaç bayt

Ölçüm yolu: aynı Google Fonts adresi Chrome kimliğiyle okundu (woff2 dosyaları), her dosyanın boyutu yalnız başlık isteğiyle alındı; dosya indirilmedi.

Türkçe için iki alt küme gerekir: `latin` (ö, ü, ç burada) ve `latin-ext` (ş, ğ, ı, İ burada).

| Aile | latin | latin-ext | İkisi birlikte |
|---|---|---|---|
| Atkinson Hyperlegible | 3 dosya, 53.024 bayt | 3 dosya, 28.552 bayt | 6 dosya, 81.576 bayt |
| Cinzel | 1 dosya, 25.904 bayt | 1 dosya, 14.540 bayt | 2 dosya, 40.444 bayt |
| Cormorant Garamond | 2 dosya, 76.900 bayt | 2 dosya, 68.128 bayt | 4 dosya, 145.028 bayt |
| DM Sans | 1 dosya, 36.932 bayt | 1 dosya, 18.228 bayt | 2 dosya, 55.160 bayt |
| Spectral | 3 dosya, 67.344 bayt | 3 dosya, 61.708 bayt | 6 dosya, 129.052 bayt |
| **Toplam** | 10 dosya, 260.104 bayt | 10 dosya, 191.156 bayt | **20 dosya, 451.260 bayt (yaklaşık 441 KB)** |

- Yalnız `latin` alınırsa (10 dosya) ş, ğ, ı, İ eksik kalır; yapılmamalı.
- Bütün alt kümelerle (Kiril, Vietnamca dahil): 35 dosya, 657.600 bayt. Oyun Türkçe; gerek görünmüyor.
- Google'ın stil dosyasında 60 `@font-face` kuralı var; 35 ayrı dosyaya bakıyor.
- Dosya sayısından çıkarım (doğrulamadım): Cinzel, Cormorant Garamond ve DM Sans değişken yazı tipi olarak geliyor (tek dosya bütün kalınlıkları taşıyor); Spectral ve Atkinson Hyperlegible her yüz için ayrı dosya.
- Google bu adreste tarayıcı kimliğine göre farklı dosya verir; sayılar Chrome kimliğiyle alındı.

## Lisans

Beş aile de Google Fonts deposunda `ofl/` klasöründe; her birinin `OFL.txt` dosyası var (SIL Open Font License 1.1). Dosyaların varlığını doğruladım; lisans metinlerini tek tek okumadım, "ayrılmış ad" (Reserved Font Name) şartı var mı bakmadım.

OFL'nin bu iş için anlamı: yazı tipi yazılımla birlikte dağıtılabilir; telif ve lisans metni yanında durmalı; tek başına satılamaz. Bu yüzden beş lisans metni de depoya girer (boyutlarını ölçmedim). Dosyalar Google'ın verdiği hâliyle alınırsa değiştirme sorusu doğmaz; kendimiz kırpmayalım.

## Değişecek dosyalar

- `artifacts/ai-dnd-experience/src/index.css`: 1. satırdaki ağ satırı çıkar; yerel `@font-face` tanımları girer (aynı dosyada ya da ondan çağrılan ayrı bir stil dosyasında).
- Yeni: 20 `.woff2` dosyası ve 5 lisans metni (`artifacts/ai-dnd-experience` altında; yer seçimi kod oturumunun).
- `artifacts/ai-dnd-experience/tests/unw-theme.test.mjs`: "reading faces: Spectral for the story, Atkinson Hyperlegible for the dyslexia setting, both from the existing Google Fonts stylesheet" testi bugün Google satırını arıyor. Eşit sıkılıkla yeniden yazılır (yerel tanım, iki aile, Türkçe alt küme, dışarıya giden yazı tipi adresi yok) ve Kadir'in onay listesine girer.
- `artifacts/ai-dnd-experience/tests/play-screen-ui-regression.test.mjs`: "reading faces: Atkinson Hyperlegible (dyslexia setting) and Spectral load with Turkish glyphs and apply to the story text" testi önce ağı yokluyor, ulaşamazsa atlanıyor. Yazı tipleri yerelden gelince ağ yoklaması ve atlama kalkar (sıkılaşma).
- `docs/agents/debt-register.md`: D-082'nin (1) parçasına not.

## Kapsam dışı

- `artifacts/ai-dnd-web` (Inter, DM Sans, Fraunces, IBM Plex Mono) ve `artifacts/mockup-sandbox` da Google'dan yazı tipi çekiyor; oyun ekranı değiller. Ayrı karar.
- `game-browser.tsx` içindeki kaydırma mantığı (D-082 (2) parçası, D-086). Bu işte dokunulmaz.
- 2 piksel sınırı gevşetilmez, test atlanmaz, silinmez.

## Doğrulamadıklarım

- Bütünleştirme dalı (`task/ui-butunlestirme-20261113`) ve `task/ui-a-gorsel-20261112`, `index.css`'in 1. satırına dokunuyor mu (dokunuyorsa çakışır).
- Canlı sunucu `.woff2` dosyalarını doğru türle sunuyor mu. (Python test düzeneklerindeki üç sahte sunucu `.woff2` türünü tanıyor; gerçek sunum yoluna bakmadım.)
- Derleme çıktısında boyut sınırı denetleyen bir test var mı.
- Yazı tipleri yerelden gelince yeniden dizilmenin tamamen bitip bitmediği. `display=swap` yerelde de bir değişim anı bırakır; yalnız çok daha erken olur.

## Kod oturumu için hatırlatmalar (Kadir'in kuralları)

- Yazı tipi dosyalarını indirmek Kadir'in onayını ister (dosya adı, kaynak, boyut söylenerek).
- Önce kırmızı test, sonra değişiklik. Yeni koruma tarayıcı gerektirmeyen bir testte durmalı; kararsız tarayıcı paketine yeni test eklenmez (Kadir, 2026-11-14).
- Tarayıcı testini aynı anda tek oturum koşar.
- Bu bir arayüz dosyası değişikliği ama görsel hedef aynı kalır: yazı tipleri, kalınlıklar ve yedek sırası değişmemeli. 1440 ve 390 pikselde önce ve sonra ekran görüntüsü karşılaştırması bunu gösterir.
- CI izleme: PR #39 geri alındıktan sonraki 10 koşu izleniyor (D-086). Bu işin koşuları da sayılır; `play-screen-ui-regression.test.mjs` satır 298 ("latest narration is outside the transcript viewport") düşerse hemen Kadir'e yazılır.
