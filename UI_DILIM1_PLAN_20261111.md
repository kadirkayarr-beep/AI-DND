# UI ilk görünür dilim planı (taslak, devam eden çalışma)

Kaynak: UI_TASARIM_BELGESI_20261111.md, UI_TEMEL_PLAN_20261111.md. Dal: temel PR #26 birleşince ondan, yoksa task/ui-foundation-20261111 üstünden yeni dal.

## Keşif (kodu okuyarak)
`EnvironmentThemeProvider` (components/environment-theme.tsx) zaten motorun `world.environment` (tavern, forest, city, village, road, wilderness, dungeon, cave, castle, temple, ruins), `world.time_of_day` (dawn, day, evening, night) ve `world.weather` (clear, rain, fog, snow, storm) alanlarını okuyup sayfayı boyuyor (index.css `.environment-theme`). Yani mekân türü ve hava motorda VAR; önceki motor raporundaki "mekân türü kısmen" `scene.kind` içindi. Atmosfer katmanı bunun yerine `world.*` alanlarını kullanmalı.

## Kararlar (Ruling)
- Birleştir, çift boyama yok: eski `.environment-theme` yıkamaları (`--theme-wash`, `--time-wash`, `--weather-wash`) yeni atmosfer katmanıyla DEĞİŞTİRİLİR. Girdi `world.environment` + `world.time_of_day` + saat (yalnız "day"ı sabah/öğleden sonra diye bölmek için) + `world.weather`. Motorun vakti esas, 5'e bölme yalnız gündüzün içinde.
- Hava (yağmur, sis, kar, fırtına) mevcut davranış olarak korunur ve veri tablosuna taşınır; küçültülmez.
- Okuma teması (gece/gündüz) bu dilimde ekrana dokunmaz: mevcut ekran kendi koyu görünümünde, jetonları tüketen ekranlar (hikâye kolonu ve çerçeve) S3'te taşınınca açılır. Çalışmayan ayar gösterilmez.

## Görevler
S1. Ayarlar altyapısı: `AppearanceProvider` (bağlam + kalıcılık, `appearance-settings.ts` üstünde), `useAppearance()`, ayarlar çekmecesi/ekranı; bu dilimde yalnız çalışan ayar: efekt seviyesi (kapalı/az/tam). Hareketi azalt ile birleşik tek yerde (`resolveEffectsLevel`). Testler. Mevcut görünüm değişmez.
S2. Atmosfer v2: veri tablosu 11 mekân ailesi × 5 vakit (+ hava) ve girdi `world.*`; katman `EnvironmentThemeProvider`'ın yerine/içine bağlanır; eski yıkamalar kaldırılır; efekt seviyesi ayara bağlı; tarayıcıda gerçek uygulamada doğrulama; kontrast hesabı. Görünür değişiklik KASITLI.
S3. Hikâye kolonu ve çerçeve jetonlara taşınır (kitap sayfası, mürekkep belirmesi, kalem ucu), gece/gündüz teması burada açılır.
