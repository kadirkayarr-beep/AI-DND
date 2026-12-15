# A2.2 taslak A (Opus) brifi — 16 Kasım 2026

Dayanak: K28 (Kadir D-249'u 10 dakika oynamadan başlamaz), K31 (A Opus, B v0; kör değil), K33 (koddan önce Kadir'in onayladığı taslak), K34 (Tur 1'in ilk ekranı A2.2), `ARAYUZ_KALITE_KURALLARI_20261113.md` §3 ve §5 (§5'teki "fable" yerine Opus; fable kullanılmaz).

## Ne zaman, kim

- D-249 oynayışından sonra, yeni bir oturumda, Opus ile.
- v0 turuyla aynı anda koşabilir; ikisi birbirini beklemez.

## Oturuma verilecek istem

```text
Ekran: Karakter kurma, 5. adım "Beceriler & Büyü" (A2.2). Bu bir TASLAK işidir: amaç Kadir'in iki tasarım arasında seçmesi. Gerçek ekrana, motora ve testlere dokunma.

Önce oku (yalnız bunlar):
1. C:\Users\Kadir\Desktop\AI-DND-b01-isolated\a2-hazirlik-20261116\V0_ISTEMI.md — "İSTEM" bloğu senin de şartnamendir: aynı hedef, aynı dil kuralları, aynı bloklar, aynı durumlar, aynı beş senaryo, aynı örnek veri. Taslak B (v0) bu metinle yapılıyor; adil karşılaştırma için sen de bunu uygula.
2. Aynı klasördeki A2_2_EKRAN_VERISI.md bölüm 0-6 (ekranın bugün ne gösterdiği, hangi mesajlar, hangi sayılar).
3. Hedef resimler: C:\Users\Kadir\Desktop\AI-DND-b01-isolated\a2-hazirlik-20261116\v0-paket\09-kurulum-gece-1440.png ve 10-kurulum-gunduz-1440.png. Bugünkü hâl: aynı klasörde bugun-SS4/5/6.png.

Worktree: git fetch origin; origin/main'den ..\AI-DND-k2-a22-taslak-a worktree'si, dal task/a22-taslak-a-<tarih>. Ana klasöre (Desktop\AI - DND) dokunma. Tek yazıcı sensin.

Sıra:
1. frontend-design skill'ini yükle.
2. Taslağı artifacts/ai-dnd-experience içinde yalnız taslak dosyalarında kur: src/taslak/a22/ altında ekran bileşeni + örnek veri + küçük "Taslak denetimi" sarmalayıcısı (senaryo, tema, el yazısı, durum). Yalnız ?taslak=a22 adresiyle açılsın; normal akış ve gerçek kurulum ekranı değişmez.
3. A1'in kitap parçalarını kullan: src/components/kitap/ (kitap-kabugu, kontroller, gostergeler, cizimler/secim-damgasi) ve src/components/ui içindeki hazır bileşenler. Renk, yazı ve boşluk yalnız src/index.css değişkenlerinden. Ham select, checkbox, alert yok. Yeni npm paketi yok.
4. Görüntüler (yerleşik tarayıcı panesi; tarayıcı test paketi KOŞMA): beş senaryo 1440 gündüz; Şövalye 5. seviye 1440 gece ve karanlık; beş senaryo 390 gündüz; yükleniyor ve liste yüklenemedi durumları 1440. Dosyalar: C:\Users\Kadir\Desktop\AI-DND-b01-isolated\a2-hazirlik-20261116\taslak-a\ altına, adları senaryo-genislik-tema.png.
5. Bitti tanımının sekiz maddesini taslak için tek tek cevapla (8. madde: taslak testsiz; yalnız tsc temiz, `slot.sh <N> AI-DND-k2-a22-taslak-a node` çıktısının tsc kısmını göster).
6. Raporun ilk satırı: "Kısayol: yok" ya da "Kısayol: <ne, neden>". Rapor: taslak-a\RAPOR.md.

Commit yalnız kendi dalına. Push, PR, merge yok. Main'e hiçbir şey gitmez; Kadir seçer.
Bu oturumda yalnız bu taslak.
```

## Sonrası

- v0 çıktısı (taslak B) aynı worktree düzenine `src/taslak/a22b/` olarak taşınır, aynı görüntü seti alınır.
- Ayrı göz: yeni oturum, `ARAYUZ_KALITE_KURALLARI` §4 istemi, iki görüntü setine `ui-design-review:review`.
- Kadir'e iki set yan yana gider; hangisinin hangi model olduğu yazılı (kör değil, K31). Kadir seçer.
- Kazanan, ayrı bir worktree'de gerçek veriye bağlanır, önce kırmızı test, sonra kod. Taslak dalları silinmez, birleştirilmez (arşiv).
