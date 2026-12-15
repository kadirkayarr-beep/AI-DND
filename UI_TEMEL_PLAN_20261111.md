# UI temeli planı (taslak, Kadir onayı bekliyor)

Belge: `UI_TASARIM_BELGESI_20261111.md`. Motor durumu: `UI_MOTOR_SOZLESMESI_20261111.md`. Çalışma klasörü: `C:\Users\Kadir\Desktop\AI-DND-ui`, dal `task/ui-foundation-20261111` (origin/main 72983bd0 üstünde). Hedef: görünür oyun davranışı değişmeden, yeni arayüzün oturacağı temel. Yeni ekranlar bu planın dışı.

## Motorun durumu (rapor özeti)
Var: ölüm kurtarmaları ve bayılma, oyun içi saat (saat, dakika, dört vakit), defter malzemesi (`journal.notable_events`, `quest_log`). Kısmen: `scene.kind` (tavern, city, wilderness, building, quiet; liman, zindan, yol ve dış/iç bayrağı yok), hasar türü (silahta var, büyüde doğrulanmadı), iyileşme (yalnız miktar), görünüş (düz metin), pazar (`economic_offer`, `wallet`; dükkân stok/makbuz geçmişi yok). Yok: kalabalık ve ateş/ışık durumu.
Sonuç: atmosferin ilk sürümü yalnız saat × `scene.kind`'dan çalışır; kalabalık/ateş, iyileşme kaynağı, büyü hasar türü motor işidir ve ayrı bir dilim olur (UI bunlar için hazır soket bırakır, bulunmayan alanda sade varsayılana düşer).

## Görevler (her biri bağımsız doğrulanır)
1. **Jeton sistemi.** `src/index.css`'e gece/gündüz okuma jetonları (renk, yazı, boşluk, gölge), tema anahtarı (gece, gündüz, sistem), yazı tipi dosyaları (Türkçe karakter doğrulaması). Mevcut görünüm bozulmaz: yeni jetonlar eskilerin yanında eklenir, bileşenler görev 3'ten sonra taşınır. Doğrulama: mevcut `test:standard`, tip denetimi, kontrast hesabı.
2. **Ayarlar deposu.** `src/lib/appearance-settings.ts`: zar seti, can göstergesi, büyü yuvası, tema, efekt seviyesi, yazı boyutu, disleksi yazı tipi, yüksek kontrast; tarayıcıda saklanır (try/catch), oyun kaydına girmez. Birim testleri. Mevcut `reading-preferences` ile birleştirilecek mi, ayrı mı: mevcut dosya okunup karar verilir (`Ruling` olarak yazılır).
3. **`game-browser.tsx` bölünmesi.** 2442 satır; 32 test dosyası bu dosyaya bakıyor (kaynak metni okuyan testler). Bölme davranışı değiştirmeden, bir ekran bir commit; her bölmeden sonra o testler çalışır, kaynak metne bağlı olanlar eşit sıkılıkla yeni yere taşınır ve "gevşetme olabilir" listesine girer. Sıra: ayar/ses → hikâye kolonu → eylem satırı → yan defter → savaş kapısı.
4. **Atmosfer katmanı.** `src/lib/scene-atmosphere.ts` (veri tablosu + vakit/yer eşleme, V4'ten) ve `scene-atmosphere.tsx` (sayfa katmanı). Girdi yalnız motor alanları: `campaign_time` ve `scene.kind`; eksik alanda nötr. Efekt seviyesi ve hareketi azalt saygısı. Testler: tablo eşleme, beş vakit sınırları (5/7/12/17/20), eksik veri varsayılanı. Not: V4'teki yazı değişimi taşınmaz.
5. **Efekt kaydı.** `src/lib/effect-registry.ts` (V3b'den: merkezi kayıt, yedek zamanlayıcı, sekme gizlenince temizlik, `__effectLeftovers()`), henüz hiçbir sayfa efekti bağlanmaz. Testler gerçek zamanlayıcıyla.
6. **Denetim.** Kontrast tablosu (tüm vakit × tema), 375 px görünüm, a11y ve performans denetimi (audit-suite), efekt kapalıyken hareket yok.

## Kapılar
Hızlı katman: yeni testler + `tsc` + ilgili `tests/*.mjs`. Dilim sonu: tam `npm test`, `typecheck`, CI. Inceleme: görev 3 (büyük taşıma) için bağımsız inceleme; 1, 2, 4, 5 kısa inceleme; para/kayıt/Geri Al yüzeylerine (shop-panel, death-recovery) bölmede dokunulursa en güçlü modelle. Push/merge yalnız Kadir onayıyla, ardından CI.

## Dışarıda bırakılanlar
Yeni ekranlar (kitaplık, defter, harita...), 3B zar bileşeni, motor eklemeleri (sahne etiketi, iyileşme kaynağı, hasar türü), ses, portre. Bunlar temel biter bitmez ayrı dilim olarak planlanır.

## Riskler
- Bölme sırasında davranış sapması: her bölmeden sonra `test:ui` ve ilgili testler, tarayıcıda gözle bakış.
- Kaynak metin testlerini yeniden yazmak gevşetmeye kayabilir: eşit sıkılık ve onay listesi.
- Yeni yazı tipleri yükleme maliyeti: yalnız gerekli ağırlıklar, `font-display: swap`.
