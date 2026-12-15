# Unwritten his prototipi: notlar

Dosya: index.html (tek dosya, derleme yok, yalnız Google Fonts stil bağlantısı).

## Seçimler
- Yazı tipleri: başlık ve sayılar IM Fell English, okuma metni Spectral (400, 500, italik). Yedek: Cormorant Garamond, Georgia.
- Türkçe kapsam: IM Fell English TTF dosyasının cmap tablosu okundu; ğ Ğ ş Ş ı İ ö ü ç hepsi VAR. Cormorant yedeğine gerek kalmadı (CSS'te yine de yedek olarak durur). Spectral latin-ext alt kümesiyle gelir; ekranda ğ ş ı İ doğru görüldü.
- Jetonlar plana göre (gece #11161B / #1A2128 / #E6DFCE, gündüz #DCD8C8 / #EAE6D8 / #26211A). Metin olarak kullanılan patina ve kırmızı için gecede daha açık "mürekkep" tonları (#6FB3A5, #E07A73) ve gündüzde koyu tonlar eklendi (kontrast 4.5 üstü için); dolgular plandaki renk.
- Altın yalnız ışık: kalem ucu parıltısı ve taze mürekkep kelimelerinin başlangıç tonu. Kırmızı yalnız can çubuğu (<%30), kenar nabzı, vinyet, hasar notu.
- Zar: gerçek 20 yüzlü (CSS 3D, 20 üçgen yüz, matrix3d ile yerleştirilmiş, karşıt yüzler toplamı 21). Animasyon yalnız hedef yüzün yönelimine doğru döner; sayı girişten gelir, yüz hesabı sayıdan türer. Başlangıç yönelimi ile hedef arasındaki bağıl dönüş eksen-açı ile bulunup üstüne tam turlar eklenir, bu yüzden son kare tam hedefe oturur.
- Sarsıntı: .book üzerinde left/top animasyonu (transform değil), çünkü transform alt öğedeki fixed çekmeceyi bozar. En çok 3 px, 120 ms, 12 x hasar / maks can ile ölçekli; "az" yarım güç.
- Efekt seviyesi: kapalı (hareket yok, sayı ve can güncellenir; tarayıcı hareketi azalt diyorsa kısa kırmızı vinyet solması), az (sarsıntı yarım, efektler silik, dönüş kısa ve tek eksen), tam. Varsayılan hareket azalt ise kapalı; kullanıcı seçimi localStorage'da (try/catch).
- Nekrotik: tam ekran bindirme, mix-blend-mode saturation, sayfa filtresi yok.
- Mobil (<720px): tek sütun, alt çekmece (tutamaç 56 px, Escape kapatır).

## Doğrulandı (yerleşik tarayıcı, 800x600 masaüstü ve 375x812 mobil)
- Konsol hatası yok. Yatay taşma yok (375 genişlikte scrollWidth 375).
- Gece ve gündüz tema, tema hatırlama (yeniden açılışta gündüz kaldı).
- Zar 14 ve 7 değerlerine yüz ön dönük ve rakamı okunur olarak oturdu, metin eşleşti.
- Büyü vur (ateş) ve vuruş: can 38 -> 24 -> 6, çubuk ve kenar nabzı çalıştı; çekmece açılır.
- Mürekkep belirmesi ve kalem ucu parıltısı ve eylem satırı doğru sırada.

## Doğrulanmadı veya eksik
- Büyü efektleri hızlı geçtiği için görsel olarak yalnız ateş denendi ve DOM'a girdiği görüldü; ekran görüntüsünde yakalanmadı (soğuk, yıldırım, nekrotik, ışınsal gözle görülmedi). 700 ms altı süreler CSS'ten okundu, ölçülmedi.
- Panel arka planda iken zamanlayıcılar yavaşladı; gerçek hızda his (zar 1.5 s, sarsıntı 120 ms) elle bakılmalı.
- Gerçek 1280 genişlik denenmedi (panel 800 px); düzen 1240 üstünde kitap gölgesine geçer.
- Odak halkası ve kontrast hesapla tasarlandı, araçla ölçülmedi. "Hareketi azalt" OS ayarı simüle edilmedi.
- Yazı tipleri ağdan gelir; çevrimdışıysa Georgia yedeği ve IM Fell yerine serif görünür.
- Ses yalnız etiket. Zar yüzleri gölgeleme sayfa tema değişince yeni renk alır ama oturmuş zarda yeniden çizim bir sonraki atışta güncellenir.
