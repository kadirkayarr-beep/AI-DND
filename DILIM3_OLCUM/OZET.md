# Dilim 3 ölçüm özeti (2026-11-09)
Kaynaklar: DILIM3_OLCUM (ilk koşu, 4 senaryo x 3), DILIM3_OLCUM_RC8 (rc8 yeniden koşusu, 3). Kod ucu d4107bbd. Zincir sırası gemini, haiku, local; yedeğe düşen turlar haiku.

## 42 — "dışarı çıkıyorum": TUTUYOR
- rc8b (ilk koşu): 3/3 geçti, konum fr:city:neverwinter, anlatı "Neverwinter tarafına çıkıyorsun."; rota günlüğü: front:attempt, owner exit, completed.
- rc8 yeniden koşusu adım 4: 3/3 geçti, aynı konum ve aynı anlatı; rota günlüğü front:attempt / exit / completed.
- Sınır: rota günlüğü ön okuma `places` kimliğini yazmıyor (yalnız route/owner/status); seçilen yer satırı kimliği bundan okunamadı, sonuç konum ve anlatıdan çıkarıldı. Ham ön okuma metni yalnız kırık adımlarda raporda var.
- rc8 ilk koşusu 2. koşu: model oda kartı açmadı, onay 422 aldı, ödeme olmadı (senaryo kurulumu; izinli durum kümesi düzeltildi, bkz. defter).

## 43b — sessiz tur kalıpları: ÖLÇÜLEMEDİ (eşik %10)
- "Bu sorunun peşini bırakmamaya karar veriyorsun." ve "Çevrede şimdilik belirgin bir değişiklik olmuyor." iki raporda da 0 kez görünüyor.
- Bu 0 bir oran değil: rapor her senaryonun yalnız tek koşusunun anlatı metnini saklıyor, rc9b'nin (bira, etrafa bakma, oturma) metni hiç kaydedilmemiş (hepsi geçtiği için ham kayıtta yok), rota günlüğü metin ve dal (`goal` kaydı / `_generic_no_change_response` çağıranı) taşımıyor.
- Rota günlüğünde rc9b turları: bira front:economic shop_offer; etrafıma bakıyorum front:look explore resolved (3/3); oturup dinleniyorum front:sit sit unresolved (3/3). "unresolved" turun metni bilinmiyor.
- Sonuç: "A gerekli / B yeter" kararı bu veriyle verilemez. Çözüm: rc9b'yi anlatı metni kaydedilerek yeniden koşmak (9 tur, ~3 çağrı x 3) ya da yeni koşuda metni kaydetmek; kararı Kadir verir.

## 46 — dinî selam: 3/3 NPC sözünde "Aleykümselam"
- rc9, ilk koşunun gösterilen koşusunda: Marek, Orsik ve rahip Selune'nin üçü de "Aleykümselam" dedi (rahip dahil; yani NPC rolüne göre değil, kalıp olarak).
- Hangi model: rota günlüğü rc9 turlarını front:speak_to / dialogue / experimental_attributed_speech olarak yazıyor, sağlayıcıyı yazmıyor. Gecikme tablosunda rc9 konuşma çağrıları hem gemini hem haiku görünüyor (Gemini ağır, bazı turlar haiku'ya düştü); tek tek tur-sağlayıcı eşlemesi yok.
- 45 gözlemi: replikler parantezli sahne talimatıyla geliyor ("Marek (Tezgahı silerken hafifçe gülümser): “...”", Orsik aynı; Selune'de parantez yok).
- Yalnız gösterilen 3 tur sayıldı; diğer iki koşunun metni kaydedilmedi.

## Harcama
İlk koşu 46 çağrı, rc8 yeniden koşusu 12 çağrı. Günün toplamı (kullanım günlüğü): gemini 128 çağrı ($0), haiku 65 çağrı ≈ 0,055 USD; 3 USD eşiğinin çok altında.
