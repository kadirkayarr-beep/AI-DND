# Unwritten arayüz tasarım planı (taslak, Kadir onayı bekliyor)

Kapsam: başlangıçtan sona tüm oyun arayüzü. Hedef: önce Kadir ve yakınları için atmosferik masaüstü, aynı sistemle telefonda da rahat (A ve B birlikte). Karışım yön: "gece okuma" koyu, "gündüz okuma" açık defter.

## Fikir (tek cümle)
Oyun adı Unwritten: **yazılmamış sayfa**. Ekran, sen oynadıkça yazılan bir kitap sayfasıdır. Bellekte kalan imza şey: hikâye metni taze mürekkep gibi belirir ve satırın sonunda seni bekleyen, hafifçe parlayan bir kalem ucu durur. Gerisi sessiz kalır (cesareti tek yere harcıyoruz).

## Renkler (jetonlar; tema başına)
Gece (varsayılan): sayfa #11161B (kurşuni mürekkep mavisi), yüzey #1A2128, metin #E6DFCE (mum ışığında kâğıt), vurgu mum ışığı #D9A441 (düz renk değil, metnin çevresindeki ışık olarak), ikincil bakır yeşili (patina) #4F8F83, tehlike mühür kırmızısı #A8332E.
Gündüz: sayfa #DCD8C8 (soğuk, gri-yeşil parşömen; krem değil), yüzey #EAE6D8, metin #26211A (demir-mazı mürekkebi), aynı üç vurgu daha koyu tonlarla.
Kural: kırmızı yalnız can/tehlike/ölümde. Altın yalnız "şu an senin sıran / yeni olan" için.

## Yazı tipleri (rol)
- Okuma metni: ekranda uzun okumaya uygun, Türkçe tam kapsamlı bir serif (aday: Spectral veya Literata). Satır uzunluğu en çok 68 karakter, satır aralığı 1.6.
- Başlıklar ve sayılar: eski basım karakterli bir serif (aday: IM Fell English ailesi). **Türkçe karakter kapsamı (ğ ş ı İ) prototipte doğrulanacak; yetmezse Cormorant Garamond.**
- Arayüz etiketleri: aynı okuma ailesi, küçük boyut (monospace ve büyük harf etiket yok).

## Yerleşim kavramı
Masaüstü: açık bir kitabın iki sayfası. Sol sayfa hikâye (geniş okuma sütunu), sağ sayfa "defter" (karakter, can, yuvalar, hızlı eylemler) kenar notu gibi. Mobil: tek sayfa, altta çekmece (defter, çanta, büyüler). Eylem satırı sayfanın altında, kalem ucunun hemen altında.
```
[ hikâye sayfası            ][ defter ]
  metin ... (mürekkep)         can ▓▓▓▒
  ...                          yuvalar ○○●
  ✎ (bekliyor)                 durumlar
  [ ne yapıyorsun?       ]     notlar
```

## His kuralları (motorla bağ)
- Zar: motor sayıyı atar, zar o sayıya düşecek şekilde oynar. Zar asla karar vermez (araştırma: dice-box kullanılmaz; önce CSS 3D, sonra gerekirse three.js ile önceden hesaplanmış oynatma).
- Vuruş: motorun hasar/maksimum can oranına göre en çok 3 px, ~120 ms sarsıntı. Hareket azalt açıkken sarsıntı yerine kısa kırmızı vinyet.
- Büyü efekti: motorun hasar türü alanından (ateş, soğuk, yıldırım, nekrotik, ışınsal...). Model efekt seçmez.
- Tek kapı: `efekt seviyesi` (kapalı, az, tam). İşletim sistemi "hareketi azalt" derse varsayılan kapalı/az. Ağır GPU işi yok (Gemma aynı makinede).
- Ses: varsayılan kapalı.

## Gözden geçirme (varsayılan kalıplara karşı)
- Krem arka plan + terracotta: gündüz sayfası soğuk gri-yeşil parşömen, vurgu bakır yeşili ve mühür kırmızısı; terracotta yok.
- Koyu zemin + tek parlak vurgu: zemin kurşuni mavi, altın düz vurgu değil, ışık olarak kullanılıyor.
- Büyük harf etiket, orta nokta ayracı, "→", monospace etiket, tekrar eden kartlar: kullanılmayacak. Karta bölme yok; defter kenarında notlar, sayfada boşluk.
- Hareket: sayfa açılışında tek bir an (mürekkep belirmesi). Her bölüme kayarak giriş yok.

## Ekran kapsamı (envanterden)
Açılış, giriş (Clerk), ana ekran, kampanya listesi/oluşturma, karakter yaratımı, oynama, savaş, çanta/teçhizat, seviye atlama, büyü hazırlama (4C), dinlenme ve Hit Dice, ayarlar, kaydet/yükle/geri al, ölüm, bitiş. Envanter: `.superpowers/ui-envanter-20261111.md`.

## Süreç
1. Bu planı Kadir onaylar.
2. His prototipi (tek sayfa, ürün kodundan bağımsız): tema, mürekkep belirmesi, 3D zar, sarsıntı, büyü efektleri, efekt seviyesi. Kadir bakar.
3. Onaylanan yön tasarım sistemine (jeton, bileşen) dönüşür; `game-browser.tsx` bölünerek ekranlar sırayla taşınır. Her ekranda erişilebilirlik ve performans denetimi.
