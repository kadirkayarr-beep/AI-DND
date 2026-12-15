# Codex nihai raporu: bağımsız doğrulama notu (13 Kasım 2026)

Kaynak: `CODEX_DENETIM_NIHAI_RAPOR_20261113.md` (63 bulgu: 4 kritik, 23 yüksek, 29 orta, 7 düşük). Denetlenen commit `10ffd8cb`.
Bu notu yazan oturum kodu aynı commit üzerinde okudu. Test, sunucu ve model çalıştırılmadı.

## Kaç bulguya bakıldı

63 bulgunun **10'una** bakıldı. Onu da kodda görüldü. Kalan 53 bulgu **doğrulanmadı**.

| Bulgu | Hüküm | Not |
|---|---|---|
| KRİT-01 | Doğrulandı (ilk tur) | Ortam olayı: kayıt, ardından aynı `try` içinde parmak izi; hata olursa eski dünya geri yüklenir. |
| KRİT-02 | Doğrulandı (ilk tur) | `town_knowledge.settle_reply`: modelin önerdiği tutar NPC kesesinden ödenir. Bilinçli "C5" kararıdır; değiştirmek Kadir'in onayını ister. |
| KRİT-03 | Doğrulandı, **yorumu farklı** | Aşağıda. |
| YÜK-01 | Doğrulandı (ilk tur) | Model hatasında niyet bilerek serbest bırakılıyor. |
| YÜK-03 | Doğrulandı (ilk tur) | Hırsızlık: kaynaktan düşmeden 5–40 bakır; 13 addan eşya üretimi. |
| YÜK-04 (tüketim dalı) | Doğrulandı (ilk tur) | Yalnız çantada bulunma denetleniyor. |
| YÜK-07 | Doğrulandı (ilk tur) | Ana motor çağrısı maskelenmemiş mesajı alıyor. |
| YÜK-14 | Doğrulandı | `adventure/evidence.py`: yenilen her NPC için hem `defeat_entity` hem `rescue_person` delili yazılıyor. `test_played_attack_at_the_cell_completes_the_adventure` tutsağa saldırarak görevi tamamlıyor. |
| ORTA-06 | Doğrulandı (ilk tur) | Kodda harcama tavanı yok. |
| ORTA-17 | Doğrulandı (ilk tur) | CI seçkisinde dört yolculuk modülü yok. |

Kod sırası tutarlı görünen ama sonuna kadar izlenmeyen iki bulgu: **YÜK-09** (tur sonunda Geri Al noktası koşulsuz kuruluyor; ölüm denetimi o blokta yok) ve **YÜK-11** (fırlatmada envanterden tek kayıt siliniyor; "10 Dart" tek kayıtsa tamamı gider).

## KRİT-03: asıl soru ödeme mi, etiket mi

Kodda görülen:
- Teklif kartı `Ödül: {gold} altın` yazıyor (`dialogue_commitments.render_cards`); test de "25 altın" bekliyor.
- Ödül yazıcısı aynı sayıyı keseye ekliyor (`adventure/rewards.py`). Kese bakır cinsinden tutuluyor (`wallet // 100` altın, `wallet % 100` bakır).
- Sonuç: oyuncuya 25 altın söyleniyor, 25 bakır ödeniyor.

Codex bunu "2.475 bakır eksik ödeme" diye yazdı. İkinci okuma da mümkün: kasaba işi iki günde 46 bakır ödüyor; bir teslimat için 25 altın (2.500 bakır) bu ölçeğe uymuyor. Yani yanlış olan ödeme değil, karttaki "altın" sözcüğü olabilir.

**Karar Kadir'indir:** teslimat 25 altın mı ödemeli, 25 bakır mı? Hangisi seçilirse seçilsin kart ile ödeme aynı birimi söylemelidir.

## Rapor ne kadar güvenilir

Bakılan on bulgunun onu da kodda vardı; Codex kendi önceki iddialarından birini (ORTA-05) geri çekti ve birkaçını daralttı. Bu iyi işaret. Yine de 53 bulgu bağımsız doğrulanmadı ve hiçbiri çalıştırılarak üretilmedi. Her düzeltme "önce kırmızı test" ile başlamalı; kırmızı test yazılamıyorsa bulgu doğrulanmamış sayılır.
