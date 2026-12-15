# Hata sınıflandırması (2026-11-14)

Tarih: 2026-11-14. Yalnız okuma işi. Ölçütler Kadir'in ölçütleridir: KRİTİK = motor kuralı, para ya da kayıt bozuk / veri kaybı riski; YÜKSEK = oyuncuya yanlış bilgi ya da ana etkileşim bozuk; ORTA = konuşma/anlatı kalitesi, eksik özellik; DÜŞÜK = biçem, sözcük, görünüş. Hiçbir hata çalıştırılarak doğrulanmadı; sınıflar kaynak metinlerinin okunmasından çıkarıldı. Kaynak etiketi benimkinden farklıysa Not sütununda yazılı.

## Okunan kaynaklar
- Borç defteri: `origin/main` sürümü (D-001..D-093) ve açık PR #49 dalındaki dosya (`AI-DND-k2-borc/docs/agents/debt-register.md`; D-094..D-102 ekli). Satır farkı yalnız D-094..D-102.
- `UI_BILINEN_KIRIKLAR_20261111.md` (tamamı).
- `YENIDEN_TASARIM_PLANI_20261113.md`: bölüm 11 (Riskler, Çelişkiler, İtirazlar, Doğrulanmayanlar), havuz satırları ve T9 (Codex tablosu).
- Codex: `CODEX_NIHAI_DOGRULAMA_20261113.md` (tamamı) ve planın T9 tablosu.

## Okunmayan / eksik
- `CODEX_DENETIM_NIHAI_RAPOR_20261113.md`, `CODEX_DENETIM_RAPORU_20261113.md`, `CODEX_DENETIM_DOGRULAMA_20261113.md` gövdeleri açılmadı (büyük, kapsam planın T9 özetiyle karşılandı). Codex satırlarının tek cümlelik tarifleri planın özetidir.
- Plan: Riskler 1-5, 7, 8, 10-12 ve İtirazlar kusur değil risk/öneri; "Doğrulanmayanlar" bilgi eksiği. Dışarıda bırakıldı.
- Defterin kapalı satırları (tamamlandı / sha / kapandı / wontfix) sayılmadı. Satırlar kısaltılmış okundu (tam metin yalnız D-061, 062, 067, 077, 082, 086, 090).
- Açık/kapalı kararı: Durum sütunu "tamamlandı", "kapandı", sha ya da "wontfix" ile başlamıyorsa açık sayıldı ("kısmen" dahil: D-043, D-065).
- Codex bulgularının hiçbiri planda bitmiş değil (plan T9: "bitti 0"); hepsi açık sayıldı. Sonradan main'e girmiş düzeltme olup olmadığına bakılmadı.
- Kadir'in ölçütleri sıkı uygulandığı için kayıt/Geri Al/para/kural bozukluğu içeren Codex "YÜK" bulguları KRİTİK'e çıktı; etkisi yalnız geri sarılan tura bakanlar YÜKSEK kaldı.

## Sayım

| Sınıf | Toplam | yeni (defterde yok) |
|---|---|---|
| KRİTİK | 37 | 32 |
| YÜKSEK | 24 | 13 |
| ORTA | 38 | 7 |
| DÜŞÜK | 45 | 11 |
| belirsiz | 6 | 3 |
| Toplam | 150 | 66 |

"Aynı hata" çifti: 6 (birleştirilmedi, ikisi de sayıldı): D-096 / PLAN-Ç11, D-023 / PLAN-KL-D023, D-039 / PLAN-KL-D039, D-085 / ORTA-15, D-099 / D-094, D-052 / D-073.


## KRİTİK

| id | Açıklama | Kaynak | yeni / defter id | Sahip / hat | Not |
|---|---|---|---|---|---|
| D-049 | Frost Giant yavaşlatma cezası hiç azalmıyor, Long Rest'e dek sürer | debt-register.md D-049 | D-049 | Tür özellikleri ilk dokunuş |  |
| D-062 | XP dışı ödül reddedilince görev her turda yeniden denenir ve tur reddedilir (hizip ödülü, başarısız eşya verme) | debt-register.md D-062 | D-062 | Kadir / Dilim 4 sonu | test bu davranışı sabitliyor |
| D-069 | Açık Uzun Dinlenme penceresiyle seviye adımı atılınca büyü değiştirme (swap) hakkı kaybolur | debt-register.md D-069 | D-069 | Dilim 5 |  |
| D-077 | campaign_turn_actions_archive tablosu korumasız okunur; tablo yoksa (eski dosya) yükleme ve kayıt düşer | debt-register.md D-077 | D-077 | Kadir |  |
| D-094 | Zar atılmıyor: çalma/korkutma denemesinde zar yok, sonucu anlatı yazıyor | debt-register.md D-094 | D-094 | Motor hattı | sınıf defterden (sahip etiketi) |
| KRİT-01 | Ortam olayı kaydından sonra Geri Al parmak izi hatası: eski dünya geri yüklenir, olay silinir, makbuz kalır | CODEX_DENETIM_NIHAI_RAPOR_20261113.md (plan T9 satırı) KRİT-01 | yeni | B3d | kodda doğrulandı |
| KRİT-03 | Teslimat kartı "25 altın" der, 25 bakır öder | CODEX_DENETIM_NIHAI_RAPOR_20261113.md (plan T9 satırı) KRİT-03 | yeni | B1c; Kadir K27 | kodda doğrulandı; kart mı ödeme mi yanlış belli değil |
| KRİT-04 | Tür yeteneği hasarı ödül avı hedefini düşürürse görev ödülü (XP, bakır, makbuz) yazılmaz | CODEX_DENETIM_NIHAI_RAPOR_20261113.md (plan T9 satırı) KRİT-04 | yeni | B5.3 | eski ORTA-23 |
| YÜK-01 | Model hatasından sonra eski kimlikli gecikmiş istek ile yeni gönderim iki tur oluşturabilir | CODEX_DENETIM_NIHAI_RAPOR_20261113.md (plan T9 satırı) YÜK-01 | yeni | B5.2 | kaynak etiketi: YÜK; kodda doğrulandı |
| YÜK-02 | Açık tur niyetinin önüne Geri Al, görev kabulü, tür yeteneği, büyü hazırlama geçebilir | CODEX_DENETIM_NIHAI_RAPOR_20261113.md (plan T9 satırı) YÜK-02 | yeni | B5.2 | kaynak etiketi: YÜK;  |
| YÜK-03 | Hırsızlık kaynaktan düşmeden 5-40 bakır ya da eşya üretir | CODEX_DENETIM_NIHAI_RAPOR_20261113.md (plan T9 satırı) YÜK-03 | yeni | B5.3 | kaynak etiketi: YÜK; kodda doğrulandı |
| YÜK-04 | Nötr söz yanlış model etiketi alınca iş, ilişki, envanter, suç kaydı değişir (6 dal) | CODEX_DENETIM_NIHAI_RAPOR_20261113.md (plan T9 satırı) YÜK-04 | yeni | B1a (kabul, tüketim, devir) / B5.5 | kaynak etiketi: YÜK; tüketim dalı kodda doğrulandı |
| YÜK-05 | Kaydedilmiş ödemenin Geri Al noktası depo hatasında kurulmayabilir; yanıt kaybında ekran geçerli hedefi siler | CODEX_DENETIM_NIHAI_RAPOR_20261113.md (plan T9 satırı) YÜK-05 | yeni | B5.1 | kaynak etiketi: YÜK;  |
| YÜK-06 | Tur, tür eylemi ve büyü hazırlamada işlem kimliği isteğe bağlı; kimliksiz istek iki kez işlenebilir | CODEX_DENETIM_NIHAI_RAPOR_20261113.md (plan T9 satırı) YÜK-06 | yeni | B5.2 | kaynak etiketi: YÜK;  |
| YÜK-09 | IRONMAN'ın son ölümü Geri Al ile geri alınabiliyor | CODEX_DENETIM_NIHAI_RAPOR_20261113.md (plan T9 satırı) YÜK-09 | yeni | B5.1 | kaynak etiketi: YÜK; kısmen izlendi |
| YÜK-10 | Eski v5 kayıtta ölüm noktası eski karakteri v6 biçimiyle geri yükler | CODEX_DENETIM_NIHAI_RAPOR_20261113.md (plan T9 satırı) YÜK-10 | yeni | B5.1 | kaynak etiketi: YÜK;  |
| YÜK-11 | "10 Dart" / "5 Hançer" tek eşya; ilk atışta paketin tamamı gider | CODEX_DENETIM_NIHAI_RAPOR_20261113.md (plan T9 satırı) YÜK-11 | yeni | B5.6 (ilk iş) | kaynak etiketi: YÜK; kısmen izlendi |
| YÜK-12 | Geri alınan saldırı onayı yaşar; ilgisiz "evet" eski hedefe saldırı başlatır | CODEX_DENETIM_NIHAI_RAPOR_20261113.md (plan T9 satırı) YÜK-12 | yeni | B3c (kırmızı test) | kaynak etiketi: YÜK; doğrulanmadı |
| YÜK-13 | Atılan başlangıç kalkanının +2 Zırh Sınıfı kalır; çift el hasarıyla birlikte uygulanabilir | CODEX_DENETIM_NIHAI_RAPOR_20261113.md (plan T9 satırı) YÜK-13 | yeni | B5.6 (ilk iş) | kaynak etiketi: YÜK; doğrulanmadı |
| YÜK-14 | Kayıp Kişi görevinde tutsağı öldürmek kurtarma hedefini de tamamlar; test bunu bekliyor | CODEX_DENETIM_NIHAI_RAPOR_20261113.md (plan T9 satırı) YÜK-14 | yeni | B5.3 | kaynak etiketi: YÜK; kodda doğrulandı |
| YÜK-15 | Sığınaktan "Dışarı" çıkınca kayıt oyuncuyu içeride gösterir | CODEX_DENETIM_NIHAI_RAPOR_20261113.md (plan T9 satırı) YÜK-15 | yeni | B5.4 | kaynak etiketi: YÜK;  |
| YÜK-18 | Reddedilen saldırının önizlemesi NPC mesafesini belleğe yazar; Geri Al bayatlar | CODEX_DENETIM_NIHAI_RAPOR_20261113.md (plan T9 satırı) YÜK-18 | yeni | B5.1 | kaynak etiketi: YÜK;  |
| YÜK-19 | "Mass Healing Word" kısa adla eşleşip tek hedefli şifa, yuva ve eylem harcar | CODEX_DENETIM_NIHAI_RAPOR_20261113.md (plan T9 satırı) YÜK-19 | yeni | B5.6 | kaynak etiketi: YÜK;  |
| YÜK-20 | Üç büyünün saldırı zarı yorgunluk cezasını atlar | CODEX_DENETIM_NIHAI_RAPOR_20261113.md (plan T9 satırı) YÜK-20 | yeni | B5.6 | kaynak etiketi: YÜK;  |
| YÜK-21 | Kurye işi öndeyken sığınaktaki kurtarma yanlış görevin kişisine yazılır | CODEX_DENETIM_NIHAI_RAPOR_20261113.md (plan T9 satırı) YÜK-21 | yeni | B5.4 | kaynak etiketi: YÜK;  |
| YÜK-22 | Etkin görevde özel seyahat yolu konumu doğrudan yazar; kapalı rota aşılır, süre uygulanmaz | CODEX_DENETIM_NIHAI_RAPOR_20261113.md (plan T9 satırı) YÜK-22 | yeni | B5.4 | kaynak etiketi: YÜK;  |
| ORTA-03 | İşlem tekrarında makbuzun bütünlük özeti karşılaştırılmıyor | CODEX_DENETIM_NIHAI_RAPOR_20261113.md (plan T9 satırı) ORTA-03 | yeni | B5.1 | kaynak etiketi: ORTA;  |
| ORTA-04 | Sürüm 6 eski veritabanında göç izni kapalıyken tablo eklenebilir | CODEX_DENETIM_NIHAI_RAPOR_20261113.md (plan T9 satırı) ORTA-04 | yeni | B5.1 | kaynak etiketi: ORTA;  |
| ORTA-12 | Yarıda kalan geçici yazım sağlam kaydı bozuk gibi gösterebilir | CODEX_DENETIM_NIHAI_RAPOR_20261113.md (plan T9 satırı) ORTA-12 | yeni | B5.1 | kaynak etiketi: ORTA;  |
| ORTA-20 | Geçici oturumda vazgeçilmiş Geri Al kimliği sonradan uygulanabilir | CODEX_DENETIM_NIHAI_RAPOR_20261113.md (plan T9 satırı) ORTA-20 | yeni | B5.1 | kaynak etiketi: ORTA;  |
| ORTA-21 | "Etkileşime geç" tek tıkta iki tur yazar; Geri Al yalnız konuşmayı kaldırır | CODEX_DENETIM_NIHAI_RAPOR_20261113.md (plan T9 satırı) ORTA-21 | yeni | B5.1 | kaynak etiketi: ORTA;  |
| ORTA-24 | Yangın saati, mekân özelliği ve suç kaydı ayrışabilir | CODEX_DENETIM_NIHAI_RAPOR_20261113.md (plan T9 satırı) ORTA-24 | yeni | B5.6 | kaynak etiketi: ORTA;  |
| ORTA-25 | Mesafe üç yerde tutuluyor; menzil ve hareket tutarsız | CODEX_DENETIM_NIHAI_RAPOR_20261113.md (plan T9 satırı) ORTA-25 | yeni | B5.6 | kaynak etiketi: ORTA;  |
| ORTA-26 | Yolcu'nun hızı savaş aktörüne taşınmıyor; Dodge etkisi uygulanmıyor | CODEX_DENETIM_NIHAI_RAPOR_20261113.md (plan T9 satırı) ORTA-26 | yeni | B5.6 | kaynak etiketi: ORTA;  |
| ORTA-27 | Aasimar Fighter Light kullanamıyor; Fırtına Devi itmesi hedefi oynatmıyor | CODEX_DENETIM_NIHAI_RAPOR_20261113.md (plan T9 satırı) ORTA-27 | yeni | B5.6 | kaynak etiketi: ORTA;  |
| ORTA-28 | Hedefsiz inceleme görüşülmemiş görev verenin kimliğini delile ekler; hedef ilerler | CODEX_DENETIM_NIHAI_RAPOR_20261113.md (plan T9 satırı) ORTA-28 | yeni | B5.4 | kaynak etiketi: ORTA;  |
| ORTA-29 | Görev API'sinden iptal kurye paketini oyuncuda bırakır | CODEX_DENETIM_NIHAI_RAPOR_20261113.md (plan T9 satırı) ORTA-29 | yeni | B5.3 | kaynak etiketi: ORTA;  |

## YÜKSEK

| id | Açıklama | Kaynak | yeni / defter id | Sahip / hat | Not |
|---|---|---|---|---|---|
| D-003 | Seviye duyurusu bir tur geç; Geri Al sonrası satır iki kez | debt-register.md D-003 | D-003 | Dilim 4 sonu |  |
| D-006 | Savaşta taşınan yaratık kabulü invalid_combat_target ile düşüyor | debt-register.md D-006 | D-006 | Dilim 4 sonu |  |
| D-039 | Eski (v1-3) Wizard kayıtlarında büyü kitabı yok; seviye atlama wizard_spellbook_missing ile durur | debt-register.md D-039 | D-039 | Kadir (karar bekliyor) | aynı hata: PLAN-KL-D039 |
| D-041 | Wizard yaratım beceri seçeneklerinde Nature yok (PHB'de var) | debt-register.md D-041 | D-041 | Yaratım verisi ilk dokunuş |  |
| D-061 | B1 düşürmesi sessiz ve kalıcı: oyuncuya satır yok, XP yalnız loga düşer, ValueError yutulur | debt-register.md D-061 | D-061 | Kadir (karar gerekli) | tetik nadir (elle düzenlenmiş kayıt / 10 000 makbuz) |
| D-067 | Anlatı büyüsü para/eşya iddia geçidinden geçmiyor ("kolyeyi çıkarıyorum", "keseyi getirir"); durum doğru kalır | debt-register.md D-067 | D-067 | Dilim 5 / D-057 ile |  |
| D-082 | Sonuç ayrıntısı açılınca hikâye sıçrıyor (gerçek kusur + kırılgan test) | debt-register.md D-082 | D-082 | Kadir | düzeltme yaması PR #43 var; defterde hâlâ açık |
| D-095 | "Muhafızın kesesini inceliyorum" denince oyuncunun kendi kesesi gösteriliyor | debt-register.md D-095 | D-095 | Motor hattı | sınıf defterden |
| D-096 | Bahşiş: NPC reddetti ama teklif geldi; onayda "İşlem gerçekleşmedi" nedensiz | debt-register.md D-096 | D-096 | Motor hattı | sınıf defterden; aynı hata: PLAN-Ç11 |
| YÜK-07 | Bulut zinciri açıkken oyun metnine yapıştırılan yerel belirteç dış sağlayıcıya gidebilir | CODEX_DENETIM_NIHAI_RAPOR_20261113.md (plan T9 satırı) YÜK-07 | yeni | B5.7; Kapı 3 öncesi | kodda doğrulandı; gizlilik/güvenlik ölçütlerde yok, en yakın YÜKSEK |
| YÜK-16 | Diyalog "günlükten kabul et" der; dinamik görev satırında kabul/iptal düğmesi yok | CODEX_DENETIM_NIHAI_RAPOR_20261113.md (plan T9 satırı) YÜK-16 | yeni | A2.10 + motor cümlesi | arayüz kodunda okundu |
| YÜK-17 | İç mekân yangınında tahliye edilen Yolcu yüzünden tur kaydedilemez, geri sarılır | CODEX_DENETIM_NIHAI_RAPOR_20261113.md (plan T9 satırı) YÜK-17 | yeni | B5.6 | durum güvenli (geri sarılır) |
| YÜK-23 | Zamanlanmış olayların 256 sınırını bitmiş olaylar da doldurur; yeni görev kabulü geri sarılır | CODEX_DENETIM_NIHAI_RAPOR_20261113.md (plan T9 satırı) YÜK-23 | yeni | B5.4 | durum güvenli (geri sarılır) |
| ORTA-01 | Kart iptali/Geri Al sonrası hikâye sırası ile tur numarası ayrılır; zar kartı geçmişten düşebilir | CODEX_DENETIM_NIHAI_RAPOR_20261113.md (plan T9 satırı) ORTA-01 | yeni | B5.1 | kaynak etiketi: ORTA;  |
| ORTA-02 | Geri alınan saldırı savaş günlüğünde uygulanmış görünür | CODEX_DENETIM_NIHAI_RAPOR_20261113.md (plan T9 satırı) ORTA-02 | yeni | B5.1 / A2.1 | kaynak etiketi: ORTA;  |
| ORTA-09 | İlk sağlayıcı token sınırında durunca zincir cevabı başarılı sayar; yedek denenmez | CODEX_DENETIM_NIHAI_RAPOR_20261113.md (plan T9 satırı) ORTA-09 | yeni | B5.7 | kaynak etiketi: ORTA;  |
| ORTA-10 | Anlatıcının yanlış kese cümlesi geçmişe yazılabilir | CODEX_DENETIM_NIHAI_RAPOR_20261113.md (plan T9 satırı) ORTA-10 | yeni | B2 | kaynak etiketi: ORTA;  |
| ORTA-13 | Yolcu kaydında iki anahtar eksik gelebilir; arayüz şeması zorunlu tutar | CODEX_DENETIM_NIHAI_RAPOR_20261113.md (plan T9 satırı) ORTA-13 | yeni | B5.8 | kaynak etiketi: ORTA;  |
| ORTA-14 | 4. seviyede Çeviklik artışında yaratım ekranı eski Zırh Sınıfını gösterir | CODEX_DENETIM_NIHAI_RAPOR_20261113.md (plan T9 satırı) ORTA-14 | yeni | A2.4 | kaynak etiketi: ORTA;  |
| ORTA-19 | Tür panelinden dinlenme ölümle biterse yanıt reddedilir; ölüm ve süre geri sarılır | CODEX_DENETIM_NIHAI_RAPOR_20261113.md (plan T9 satırı) ORTA-19 | yeni | B5.6 | kaynak etiketi: ORTA; durum güvenli (geri sarılır) |
| ORTA-30 | Varış kaydolurken kişisel ziyaret hedefi açık kalabilir | CODEX_DENETIM_NIHAI_RAPOR_20261113.md (plan T9 satırı) ORTA-30 | yeni | B5.4 | kaynak etiketi: ORTA;  |
| ORTA-31 | Şifa büyüsü günlükte "Saldırı eylemi çözüldü" görünür; kapanışta panel "Pasif" yazar | CODEX_DENETIM_NIHAI_RAPOR_20261113.md (plan T9 satırı) ORTA-31 | yeni | B5.8 / A2.1 | kaynak etiketi: ORTA;  |
| PLAN-Ç11 | İş ücreti hatası: ücret cümlesi bahşiş teklifi açıyor, ret nedeni gösterilmiyor (ilk iki kusur gerçek) | YENIDEN_TASARIM_PLANI Çelişki 11 (B1a H-1, H-2) | D-096 | B1a | aynı hata: D-096 |
| PLAN-KL-D039 | Eski Wizard kayıtlarında büyü kitabı yok | YENIDEN_TASARIM_PLANI havuz satırı KL-D039 | D-039 | ekranlar | aynı hata: D-039 |

## ORTA

| id | Açıklama | Kaynak | yeni / defter id | Sahip / hat | Not |
|---|---|---|---|---|---|
| D-009 | Stat bloğu CR XP tablosu dışındaysa ödül rol tablosuna düşer | debt-register.md D-009 | D-009 | Canavar eklenince | şu an erişilemez (canavar yok) |
| D-012 | Python XP satırı model mesajına girer; model yankısı CANONICAL_XP_CONTRADICTION tetikleyebilir (durum güvenli) | debt-register.md D-012 | D-012 | Dilim 4 sonu |  |
| D-014 | İngilizce iş teklifinde "?" ile biten satır teklif sayılmıyor | debt-register.md D-014 | D-014 | Kadir (dil desteği) | Kadir kararı bekliyor |
| D-016 | Savaş dışı bayıltılan düşman oyuncu kaçsa da XP öder (tasarım notu) | debt-register.md D-016 | D-016 | Dilim 4 sonu | ürün kararı niteliğinde |
| D-020 | Sokakta duyulan iş haberi senaryosu kurulamıyor; yolculuk 41'in 5 adımı known_broken | debt-register.md D-020 | D-020 | Dilim 4 sonu / Kadir | test borcu ama oyuncuya görünen bir özelliği gizliyor olabilir |
| D-021 | Gerçek modelde "I shove the guard" kavga sorusunu her zaman tetiklemiyor (motor güvenli) | debt-register.md D-021 | D-021 | Kadir / Dilim 4 sonu |  |
| D-023 | Healer's Kit yok (kod yok) | debt-register.md D-023 | D-023 | Kadir kararı | aynı hata: PLAN-KL-D023 |
| D-029 | Dodge "aynı konum" denetimi yaklaşık | debt-register.md D-029 | D-029 | Dilim 4 sonu |  |
| D-037 | Teslim olmuş yaratıktan uzaklaşan canavar rotası hâlâ fırsat saldırısı varsayar | debt-register.md D-037 | D-037 | Dilim 4 sonu |  |
| D-040 | Wizard/Cleric 2-5. başlangıç seviyeleri HTTP'de sunulmuyor | debt-register.md D-040 | D-040 | UI/yaratım dilimi | eksik özellik |
| D-042 | Wizard/Cleric bazı özellikler yalnız açıklama, motor etkisi yok | debt-register.md D-042 | D-042 | Dilim 4C.5 / Dilim 5 | eksik özellik |
| D-044 | Bard/Druid/Ranger/Warlock için "seviye atlamaz (deneysel)" etiketi yapılmadı | debt-register.md D-044 | D-044 | UI dilimi | eksik özellik |
| D-046 | Teslim olmuş yaratığa hazırlanmış saldırı (ready) sorulmaz | debt-register.md D-046 | D-046 | Dilim 4C | bugün tetiklenemez |
| D-048 | Cure Wounds/Healing Word/Bless yalnız oyuncuyu hedefler; müttefik yok | debt-register.md D-048 | D-048 | Dilim 4C.5 / müttefik dilimi | eksik özellik |
| D-050 | Bless M bileşeni (kutsal sembol) denetlenmez | debt-register.md D-050 | D-050 | Envanter/odak dilimi |  |
| D-051 | Shocking Grasp "Fırsat Saldırısı yapamaz" etkisi kaydedilir ama motorda NPC fırsat saldırısı yok | debt-register.md D-051 | D-051 | NPC Fırsat Saldırısı işi |  |
| D-052 | Konsantrasyon oyuncu panelinde ve herkese açık savaş sonucunda alan olarak yok | debt-register.md D-052 | D-052 | UI dilimi | aynı hata: D-073 |
| D-056 | Savaş dışı iyileşme büyüsü (Cure Wounds, Healing Word) yapılmadı | debt-register.md D-056 | D-056 | Kadir (4C.6/4C.7 ya da Dilim 5) | eksik özellik |
| D-057 | Anlatı büyüsü olgusu sonraki turlarda okunmaz; dünya nesnesine bağlanmaz | debt-register.md D-057 | D-057 | Anlatı belleği / Dilim 5 |  |
| D-058 | Savaşta anlatı büyüsü (Mage Hand vb.) motorda yok | debt-register.md D-058 | D-058 | Dilim 4C dalga 2 | eksik özellik |
| D-060 | Katalog görevi XP'si yükselten sınırdan geçer; kabul reddi turu reddeder (B1 sınıfı) | debt-register.md D-060 | D-060 | Katalog görevi eklenince | gizli: katalog boş, ürün yolu yok |
| D-065 | Panel büyü kitabı/hazırlık penceresi/konsantrasyonu eksik gösteriyor | debt-register.md D-065 | D-065 | UI dilimi 3 | kısmen düzeldi (5041d3e5) |
| D-071 | "I cast a glance … and command him" gibi İngilizce satırlar Command atışı okunur | debt-register.md D-071 | D-071 | Dilim 5 |  |
| D-073 | Konsantrasyon herkese açık durumda yok (serialize_session_state yansıtmaz) | debt-register.md D-073 | D-073 | Dilim 5 | aynı hata: D-052 |
| D-088 | Okur girdisi olmayan kaydırma (sayfada bul, ekran okuyucu) yine alta atılır | debt-register.md D-088 | D-088 | Hikâye sütunu işi (A2) |  |
| D-089 | Hikâye kutusu düğümü yeniden kurulursa gözlemci ve dinleyiciler eski düğümde kalır | debt-register.md D-089 | D-089 | Hikâye sütunu işi (A2) |  |
| D-090 | D-082 düzeltmesinin kapsamadığı iki durum (ResizeObserver kaydırmadan önce çalışırsa vb.) | debt-register.md D-090 | D-090 | Kadir | kod okumasıyla; koşuyla doğrulanmadı |
| D-097 | NPC ile konuşurken "10 bakır bahşiş veriyorum" -> "Kime vermek istediğini anlayamadım" | debt-register.md D-097 | D-097 | Motor hattı | sınıf defterden |
| D-098 | "Muhafızın üstünü inceliyorum" -> yalnız "Anladım." | debt-register.md D-098 | D-098 | Motor hattı | sınıf defterden |
| D-099 | "Muhafızı korkutmaya çalışıyorum" -> "Hı. Duydum."; sonuç yok | debt-register.md D-099 | D-099 | Motor hattı | sınıf defterden; defter "D-094 ile bağlı" diyor; aynı hata: D-094 |
| YÜK-08 | Her turdan sonra bütün hikâye ve makbuzlar yeniden okunuyor | CODEX_DENETIM_NIHAI_RAPOR_20261113.md (plan T9 satırı) YÜK-08 | yeni | B5.8 / A2.7 | kaynak etiketi: YÜK; gecikme ölçülmedi; performans |
| ORTA-06 | Oyuncu başına maliyet ayrımı ve kota yok | CODEX_DENETIM_NIHAI_RAPOR_20261113.md (plan T9 satırı) ORTA-06 | yeni | Aşama 3 (K24 b) | kodda doğrulandı; eksik özellik |
| ORTA-07 | Kullanımı gelmeyen cevap ya da okunamayan günlük sıfır harcama gibi görünür | CODEX_DENETIM_NIHAI_RAPOR_20261113.md (plan T9 satırı) ORTA-07 | yeni | B5.7 |  |
| ORTA-08 | Aynı aylık Haiku dosyasına yazan iki süreç bir artışı kaybedebilir | CODEX_DENETIM_NIHAI_RAPOR_20261113.md (plan T9 satırı) ORTA-08 | yeni | B5.7 | sayaç; oyun parası değil |
| ORTA-11 | Terk edilmiş geçici oturumlar ve başarılı yanıtlar bellekte kalır | CODEX_DENETIM_NIHAI_RAPOR_20261113.md (plan T9 satırı) ORTA-11 | yeni | B5.2 |  |
| ORTA-18 | Karakter yaratımında 6 seçim kutusu ve 12 artı/eksi düğmesinin erişilebilir adı yok | CODEX_DENETIM_NIHAI_RAPOR_20261113.md (plan T9 satırı) ORTA-18 | yeni | A2.15 |  |
| ORTA-22 | Kısa dinlenmede can zarı harcamanın ekranda karşılığı yok | CODEX_DENETIM_NIHAI_RAPOR_20261113.md (plan T9 satırı) ORTA-22 | yeni | A2.10 eki / B5.8 | eksik özellik |
| PLAN-KL-D023 | Healer's Kit yok | YENIDEN_TASARIM_PLANI havuz satırı KL-D023 | D-023 | dünya | aynı hata: D-023 |

## DÜŞÜK

| id | Açıklama | Kaynak | yeni / defter id | Sahip / hat | Not |
|---|---|---|---|---|---|
| D-002 | settle_session her görevde tam anlık görüntü alıyor, yavaşlığı ölçülmedi | debt-register.md D-002 | D-002 | Dilim 4 sonu | (süreç) |
| D-010 | models._identity boşluk ve 120 karakteri kabul eder, makbuz regex reddeder (INFO) | debt-register.md D-010 | D-010 | Düşük |  |
| D-011 | _trim_history(world=None) varsayılanı; _thread_gate sessiz yutma | debt-register.md D-011 | D-011 | Dilim 4 sonu | (süreç) |
| D-017 | Bilinmeyen sınıf, seviyeyi değiştirmeyen ödülde hata vermez (INFO) | debt-register.md D-017 | D-017 | Düşük |  |
| D-018 | XP=0 / CR0 notu (J-099/J-100) | debt-register.md D-018 | D-018 | Düşük | (süreç) |
| D-022 | İngilizce "shove five feet" prone sayılıyor, itme değil | debt-register.md D-022 | D-022 | Dilim 4 sonu |  |
| D-025 | him/her/them cinsiyet kontrolü yok; "guard" sözcüğü aramasız kabul | debt-register.md D-025 | D-025 | Dilim 4 sonu |  |
| D-026 | Türkçe "ok" ile başlayan satır artık İngilizce evet sayılmıyor (güvenli yön) | debt-register.md D-026 | D-026 | Dilim 4 sonu |  |
| D-027 | Fighter oluşturma longsword bırakır; Longsword senaryosu setup testini bozar | debt-register.md D-027 | D-027 | Dilim 4 sonu | (süreç) |
| D-030 | Yeniden yazılan Dodge testinin adı bayat | debt-register.md D-030 | D-030 | Dilim 4 sonu | (süreç) |
| D-031 | rc14'te muhafız HP'si doğrulanmıyor (anahtar yok) | debt-register.md D-031 | D-031 | Dilim 4 sonu | (süreç) |
| D-034 | Katip yeniden adlandırması | debt-register.md D-034 | D-034 | Yalnız Kadir |  |
| D-043 | Seviye 2/3 büyülerin Türkçe adı yok; hazırlık görünümü İngilizce kimlik gösterir | debt-register.md D-043 | D-043 | UI / Hazırlık sayfası | kısmen düzeldi (5041d3e5) |
| D-053 | rule_oracles ürün kodu test fikstürünü içe aktarır | debt-register.md D-053 | D-053 | Dilim 4 sonu (K07 sahibi) | (süreç) |
| D-059 | Konsantrasyon bırakma ayrıştırıcısı yalnız birkaç kalıbı tanır | debt-register.md D-059 | D-059 | Dilim 4C sonu |  |
| D-066 | Tasarım yolculukları 47, 48, 50 yazılmadı; rc18 gerçek zincire karşı koşulmadı | debt-register.md D-066 | D-066 | Dilim 4C sonu | (süreç) |
| D-068 | spell_concentration.validate_saved sınıf ve started_round denetlemez (yalnız sahte kayıt) | debt-register.md D-068 | D-068 | Dilim 5 |  |
| D-072 | Yetim kod: projection çağıransız; _surrender_strike_asked Geri Al'da sıfırlanmaz | debt-register.md D-072 | D-072 | Dilim 5 | (süreç) |
| D-074 | Kırılgan test, kökeni bilinmiyor: test_town_knowledge street_talk_is_newer | debt-register.md D-074 | D-074 | Kadir | (süreç) |
| D-075 | Kırılgan test, kökeni bilinmiyor: test_model_failure_never_locks RunSixReproduction | debt-register.md D-075 | D-075 | Kadir | (süreç) |
| D-076 | Zaman aşımı, kökeni bilinmiyor: test_roadmap_c06_dex_asi starting_levels_four_and_five | debt-register.md D-076 | D-076 | Kadir | (süreç) |
| D-078 | Arayüz standard setinde 6 test slotta düşer (python ENOENT, slot PATH) | debt-register.md D-078 | D-078 | Kadir | (süreç) |
| D-079 | slot.sh N ve WT argümanlarını doğrulamaz (kabuk karakteri WSL kabuğuna ulaşabilir) | debt-register.md D-079 | D-079 | Kadir | (süreç); geliştirici aracı, oyuncuya etkisi yok |
| D-080 | Eksik test: campaign_history_sources düştükten sonra Geri Al | debt-register.md D-080 | D-080 | Kadir | (süreç) |
| D-081 | Eksik test: tablo yeniden oluşunca kampanya silme (ON DELETE CASCADE) | debt-register.md D-081 | D-081 | Kadir | (süreç) |
| D-083 | Kırılgan olabilir: "approved entry art missing at 360px" görsel beklenmeden okunuyor | debt-register.md D-083 | D-083 | Kadir | (süreç) |
| D-085 | Kırılgan test, sabit kasaba kuralına aykırı: test_later_description_finds_same_person | debt-register.md D-085 | D-085 | Kadir | (süreç); tohum sabitlendi c7c893dc, kapsam sürüyor; aynı hata: ORTA-15 |
| D-086 | PR #39 geri alındı; "latest narration is outside the transcript viewport" CI'da düşüyor, tetikleyici bilinmiyor | debt-register.md D-086 | D-086 | Kadir | (süreç); okur kaydırma kusurunu gizliyor olabilir |
| D-087 | Tarayıcı testi Chrome hata ayıklama kapısını ~10 sn bekliyor (kırılgan) | debt-register.md D-087 | D-087 | Kadir | (süreç) |
| D-091 | Tarayıcı testi hikâyeyi yerleşmeden ölçüyor; açılışta içeriği neyin uzattığı bilinmiyor | debt-register.md D-091 | D-091 | Kadir | (süreç) |
| D-092 | development-infrastructure.md satır 42 eski ("10 regression_selectors", gerçek 62) | debt-register.md D-092 | D-092 | Kadir | (süreç) |
| D-093 | CI iş özeti frontend komutu düşünce test satırı yazmıyor | debt-register.md D-093 | D-093 | Kadir | (süreç) |
| D-100 | Muhafız "Aleykümselam" dedi; Forgotten Realms'e uymuyor | debt-register.md D-100 | D-100 | Motor hattı | sınıf defterden |
| D-101 | Şehri anlatma ricasına tek cümlelik yüzeysel cevap | debt-register.md D-101 | D-101 | Motor hattı | sınıf defterden |
| ORTA-15 | Kampanya oluşturan en az 64 test modülünde tohum sabit değil | CODEX_DENETIM_NIHAI_RAPOR_20261113.md (plan T9 satırı) ORTA-15 | yeni | B5.9 | kaynak etiketi: ORTA; (süreç); bir dosyası D-084 ile düzeldi; aynı hata: D-085 |
| ORTA-16 | Çevrimdışı sürücüde atlanan 83 adım konsolda geçmiş sayılıyor | CODEX_DENETIM_NIHAI_RAPOR_20261113.md (plan T9 satırı) ORTA-16 | yeni | B5.9 | kaynak etiketi: ORTA; (süreç) |
| ORTA-17 | CI seçkisinde dört yolculuk modülü yok | CODEX_DENETIM_NIHAI_RAPOR_20261113.md (plan T9 satırı) ORTA-17 | yeni | B5.9 | kaynak etiketi: ORTA; (süreç); kodda doğrulandı; yolculuk gerilemelerini gizleyebilir |
| DÜŞ-01 | Seviye yükseltme uçlarının hata yanıtları sözleşmede yok | CODEX_DENETIM_NIHAI_RAPOR_20261113.md (plan T9 satırı) DÜŞ-01 | yeni | B5.10 |  |
| DÜŞ-02 | Geçici oturum durum sorgusu geçersiz kimlikte sözleşme dışı cevap döner | CODEX_DENETIM_NIHAI_RAPOR_20261113.md (plan T9 satırı) DÜŞ-02 | yeni | B5.2 |  |
| DÜŞ-03 | Bellek testinin son doğrulaması boş liste üzerinde; her zaman doğru | CODEX_DENETIM_NIHAI_RAPOR_20261113.md (plan T9 satırı) DÜŞ-03 | yeni | B5.9 | (süreç) |
| DÜŞ-04 | Kayıt README'si ve CI belgesi eski | CODEX_DENETIM_NIHAI_RAPOR_20261113.md (plan T9 satırı) DÜŞ-04 | yeni | B5.10 | (süreç); D-092 ile ilgili olabilir, aynı belge olduğu doğrulanmadı |
| DÜŞ-05 | Geri Al kimliğinde durum yanıtı sözleşmedeki biçimde değil | CODEX_DENETIM_NIHAI_RAPOR_20261113.md (plan T9 satırı) DÜŞ-05 | yeni | B5.2 |  |
| DÜŞ-06 | Blessed Warrior açıklaması yalnız Sacred Flame diyor | CODEX_DENETIM_NIHAI_RAPOR_20261113.md (plan T9 satırı) DÜŞ-06 | yeni | B5.10 |  |
| PLAN-R6 | Eski arayüz kodu yeni tasarıma karışabilir: 59 ham select, eski CSS sınıfları | YENIDEN_TASARIM_PLANI Risk 6 | yeni | plan: sekizinci maddeler 6 ve 7 | görünüş/tutarlılık |
| PLAN-R9 | Kaynak bildirmeyen çıkışların turu narration_source boş kaydediliyor, ölçümü bozuyor | YENIDEN_TASARIM_PLANI Risk 9 / Çelişki 20 | yeni | B2.0 | (süreç); B2.0 planlı |

## belirsiz

| id | Açıklama | Kaynak | yeni / defter id | Sahip / hat | Not |
|---|---|---|---|---|---|
| D-007 | Ölü yaratık player_stable/participants_left sonunda ödenmiyor; XP verilsin mi ürün kararı | debt-register.md D-007 | D-007 | Dilim 4 sonu | belirsiz: kaynak "ürün çağrısı yok" diyor, bug mı karar mı belli değil |
| D-024 | K07 Unconscious yaprağı PHB s.376 ile doğrulanmadı | debt-register.md D-024 | D-024 | Dilim 4 sonu | belirsiz: kural yanlış mı, yalnız doğrulanmadı mı, kaynak ayırmıyor |
| D-028 | Yaşlı kayıtta no_action reddi turn_resources'a yazar | debt-register.md D-028 | D-028 | Dilim 4 sonu | belirsiz: yazımın zarar verip vermediği kaynakta yok |
| KRİT-02 | Eski NPC konuşmasında modelin önerdiği tutar NPC kesesinden oyuncuya ödenir | CODEX_DENETIM_NIHAI_RAPOR_20261113.md (plan T9 satırı) KRİT-02 | yeni | donuk; B5.3 açılırsa | kaynak etiketi: KRİT; belirsiz: bilinçli "C5" kararı, bug mu tasarım mı Kadir'in kararı (14 Kasım notu) |
| ORTA-05 | Geliştirici belgesi bütün ticarette kart gerektiğini söylüyor; doğrudan katalog ticareti destekleniyor | CODEX_DENETIM_NIHAI_RAPOR_20261113.md (plan T9 satırı) ORTA-05 | yeni | B5.10 | kaynak etiketi: ORTA; belirsiz: doğrulama notu Codex'in bunu geri çektiğini söylüyor, plan hâlâ listeliyor (plan: düşük) |
| PLAN-Ç19 | Uygulamanın içindeki araçlar sayaç dosyasının eski kopyasını gösteriyor | YENIDEN_TASARIM_PLANI Çelişki 19 (O11) | yeni | O11 | belirsiz: geliştirici aracı mı oyuncu ekranı mı belli değil |

## Kapanmış görünüyor

- UI_BILINEN_KIRIKLAR #1: `conditional-renderers.test.mjs` "Human postcommit reveal" bayat testi (Türkçe etiket). Plan Çelişki 14: main'de bf0a91dc düzeltmiş, `test:standard` içinde. Planı yazan testi koşmadı; ben de koşmadım.
- UI_BILINEN_KIRIKLAR #2: `roadmap-r02.test.mjs` "lost reply: retry reuses the same UUID" bayat harness (setCombatStartNotice). Plan Çelişki 14: bf0a91dc ile düzeldi. Koşulmadı.
- Not: D-078 aynı test dosyasının "Human postcommit reveal" testini başka bir nedenle (python ENOENT) düşürüyor; ayrı hata, açık listede.
- Codex: kapanmış bulgu yok (plan T9 "bitti 0").

## Bug değil (belge çelişkisi / tasarım havuzu), sınıfsız

- Plan Çelişki 1-10, 12-18, 20-28 (21 ve 26 planda kapandı): belgeler arası çelişkiler (sıra, tarif, tür/tema/ekran sayısı, bayat belge). Plan her birine öneri/karar yazmış.
- Havuz tablolarındaki özellik kalemleri: U-7 (ilan kâğıt kartı, görev sayfası, damga), Y14 (çok kayıt noktası), Y17 (yön bulma/harita yok), K-ses (hesaba bağlı ses ayarları). Eksik özellik ama tasarım kararı bekliyor; kusur sayılmadı (ölçüte göre ORTA olurdu).

## belirsiz

Sayıma dahil, yukarıdaki "belirsiz" tablosunda: D-007, D-024, D-028, KRİT-02, ORTA-05, PLAN-Ç19. Her birinin nedeni Not sütununda.

## Koddan doğrulama (KRİTİK, 2026-11-14)

Yöntem: dört ucuz model ajanı main 5d076da3 kodunu (`AI-DND-oynayis` worktree) salt okudu. Hiçbir test koşulmadı; "AÇIK" = kusurlu kod yolu main'de hâlâ duruyor (okumayla). `git log origin/main` (13 Kasım'dan beri) bu kimlikler için düzelten commit göstermedi. KRİT-03 ve YÜK-09'u ana oturum ayrıca koddan kontrol etti (tutuyor).

Sonuç: 36 AÇIK, 0 DÜZELMİŞ, 0 BELİRSİZ, 1 YANLIŞ BULGU (KRİT-04).

Notlar:
- KRİT-04: tarif edilen tür yeteneği yolu NPC canını değiştirmiyor; Codex savaş-adımı yolunu kastettiyse BELİRSİZ (o yolda ödül avı NPC'si düşünce `evaluate_quest_events` çalışıyor mu, testle bakılır).
- D-077: düşme yalnız açılıştan sonra dosyada tablo kaybolursa olur (`_initialize` eksik şemayı zaten reddediyor); önemi düşürülebilir.
- YÜK-13 ve ORTA-25: ana kusur açık, ama birer alt iddia (atma; 80 fit yay) yanlış görünüyor.
- KRİT-03: kart "altın" yazıyor, kese bakır cinsinden ve aynı sayı ödeniyor; düzeltmenin yönü (kart mı ödeme mi) Kadir'in kararı.

| id | sonuç |
|---|---|
| YÜK-14 | AÇIK |
| YÜK-15 | AÇIK |
| YÜK-21 | AÇIK |
| YÜK-22 | AÇIK |
| ORTA-24 | AÇIK |
| ORTA-28 | AÇIK |
| YÜK-01 | AÇIK |
| YÜK-02 | AÇIK |
| YÜK-06 | AÇIK |
| YÜK-10 | AÇIK |
| YÜK-18 | AÇIK |
| ORTA-03 | AÇIK |
| ORTA-04 | AÇIK |
| ORTA-12 | AÇIK |
| ORTA-20 | AÇIK |
| ORTA-21 | AÇIK |
| ORTA-29 | AÇIK |
| D-062 | AÇIK |
| D-077 | AÇIK |
| KRİT-01 | AÇIK |
| KRİT-03 | AÇIK |
| KRİT-04 | YANLIŞ BULGU |
| YÜK-03 | AÇIK |
| YÜK-04 | AÇIK |
| YÜK-05 | AÇIK |
| YÜK-09 | AÇIK |
| D-049 | AÇIK |
| D-069 | AÇIK |
| D-094 | AÇIK |
| YÜK-11 | AÇIK |
| YÜK-12 | AÇIK |
| YÜK-13 | AÇIK |
| YÜK-19 | AÇIK |
| YÜK-20 | AÇIK |
| ORTA-25 | AÇIK |
| ORTA-26 | AÇIK |
| ORTA-27 | AÇIK |

### Ajan raporları (tam metin)

YÜK-14 — AÇIK — `ai-dnd/adventure/evidence.py:apply_dynamic_evidence`. `defeated` kabul ediyor `combat_status in {"unconscious","defeated","dead"}`, sonra her yenilen NPC için `rescue_person` delili yazıyor (`quest, "rescue_person", npc.get("id"), "combat", ...`). Sağ/ölü ayrımı yok. Test `api/tests/test_adventure_session.py:test_played_attack_at_the_cell_completes_the_adventure` bunu bekliyor. Main'de düzeltme commit'i bulamadım. Koşmadım.

YÜK-15 — AÇIK — `adventure/dungeon.py:move` yalnız `state["node"]="exit"` yazıyor. `adventure/play.py:inside_hideout` ise `dungeon_discovery` kaydı varsa True dönüyor (`return _discovery(world) is not None`). Çıkışta kayıt temizlenmiyor, `world["location"]` da değişmiyor. Çağıranlar (`game.py` ~15874, 18095, 19091) oyuncuyu hâlâ içeride sayıp normal akışı atlıyor. Koşmadım.

YÜK-21 — AÇIK — `adventure/play.py:_active_bindings` ilk ACTIVE `record_kind=="dynamic"` görevin bindings'ini döndürüyor, görev şablonuna bakmıyor. `_commit_dungeon` ile `_bind_room_encounter` hedefi (`target_npc_id`) buradan alıyor. Kurye görevi listede önde ise kurtarma onun kişisine yazılır. Koşmadım.

YÜK-22 — AÇIK — `game.py:_adventure_scene_turn` → `_adventure_travel_reply` → `commit_location_change(destination)` doğrudan `world_state["location"] = location_id` yazıyor. Etkin dinamik görev varken "orman/taverna/kale/neverwinter" + "gidiyorum" bu yola giriyor. Yalnız mekân kapısı ve `authored_dungeon` kontrol ediliyor; rota kapalılığı ve yolculuk süresi uygulanmıyor. Koşmadım.

ORTA-24 — AÇIK — `bold_acts.py:_burn`. Yangın üç ayrı yere yazılıyor: `create_local_feature`, `flags.fires` (`lit_at`) ve `remember(session,"arson",...)`. Yangın kaydı `isinstance(feature, dict)` şartına bağlı. `create_local_feature` birçok durumda `None` dönüyor (game.py:4097-4121), o zaman suç kaydı yazılıyor ama yangın ve özellik yok. Aynı yerde yangın varsa yeni özellik oluşuyor ama yangın saati eklenmiyor. Koşmadım.

ORTA-28 — AÇIK — `adventure/evidence.py:_skill_targets`: `kind == "investigation"` için hedefler `[location, giver_npc_id]`, görev vereni görüşme şartı olmadan ekleniyor (`targets.append(giver)`). `game.py:_adventure_check_reply` hedefsiz `Investigation` delili gönderiyor, `_matching` giver ile eşleşirse hedef ilerliyor. `SKILL_KINDS` eşlemesini (Investigation → "investigation") satır satır doğrulamadım. Koşmadım.

Sayım: 6 AÇIK, 0 DÜZELMİŞ, 0 BELİRSİZ, 0 YANLIŞ BULGU. `graphify-out` `AI-DND-oynayis` içinde yok, doğrudan grep kullandım.

YÜK-01 — AÇIK — `api/main.py:refuse_model_failure` ve `api/persistence/campaign_store.py:release_action_intent` — niyet kaydı siliniyor, silinen kimlik için ret kaydı yok: `"DELETE FROM campaign_action_intents WHERE campaign_id = ? AND action_id = ? AND request_hash = ?"` — Docstring "this same id may run again" diyor, yani eski kimlik yeniden çalışabilir. Yeni UUID ile eski kimliğin gecikmiş kopyasının iki tur üretmesini koşmadım.

YÜK-02 — AÇIK — `api/persistence/campaign_store.py:claim_action_intent` — Açık işlem denetimi yalnız `claim_action_intent` içinde var, ve `api/main.py` bunu iki yerde çağırıyor: tur (satır 1235) ve seviye yükseltme (2889). Undo, görev kabul/iptal, tür yeteneği ve büyü hazırlama bunu çağırmıyor. Arayüzdeki alan adı uyuşmazlığını (`notice.recovery`) bakmadım. Koşmadım.

YÜK-06 — AÇIK — `api/main.py` satır 1204, 2259, 2399 — `action_id = str(request.action_id or uuid4())`. Şemada `api/schemas.py:286` `action_id: UUID | None = None`. Kimliksiz istek her teslimatta yeni kimlik alıyor. Koşmadım.

YÜK-10 — AÇIK — `game.py:_restore_combat_death_checkpoint` ve `_capture_combat_death_checkpoint` — Kontrol noktası yalnız `player`, `world_state`, anlatı ve metadata'yı tutuyor. `_persisted_engine_format` ne yakalanıyor ne geri yazılıyor (bu aralıkta geçmiyor). `game.py:_remember_xp_award` (satır 23791) 4'ten 5'e geçişte `self._persisted_engine_format = 6` yazıyor. Doğrulayıcının ölüm turunu reddetmesini koşmadım.

YÜK-18 — AÇIK — `combat_lifecycle.py:validate_request` satır 633 — `targets[0].setdefault("distance_ft", 5)` yazısı satır 642'deki `weapon_attack.preview(...)` çağrısından önce, canlı NPC sözlüğüne yapılıyor. `weapon_attack.py:preview` ise `fail("no_ammunition", ...)` ile reddedebiliyor (satır 622), geri alma yok. Koşul: savaş aktif değil ve NPC'de `distance_ft` yok. `undo_stale`'e dönüşmesini koşmadım.

ORTA-03 — AÇIK — `api/persistence/campaign_store.py:get_turn_action` — Sorgu `SELECT actions.request_hash, actions.response_json` ve `result_digest` hiç kontrol edilmiyor. Özet kontrolü yalnız `get_turn_action_receipt` içinde (satır 1551). `api/main.py` tekrar yolları `manager.get_turn_action` çağırıyor. Koşmadım.

ORTA-04 — AÇIK — `api/persistence/campaign_store.py:_initialize` — İzin denetimi yalnız `existing < _DATABASE_SCHEMA_VERSION` için. Sonrasındaki blok izne bakmadan `ALTER TABLE campaign_turn_actions ADD COLUMN {column} {kind}` yapıyor ve v6 dosyasında ek tabloları kuruyor. Koşmadım.

ORTA-12 — AÇIK — `api/persistence/campaign_validation.py:restore_campaign_session` — `temporary_path = Path(handle.name)` satır 371'de, `json.dump` bittikten sonra. `finally` bloğu `temporary_path is not None` ister, yani yazım yarıda kalırsa dosya silinmez. Koşmadım.

ORTA-20 — AÇIK — `api/main.py:undo_last_turn` satır 2037-2047 ve `api/session_manager.py:abandon_action` — Undo yalnız `get_turn_action` (başarı makbuzu) bakıyor, `get_refused_action` çağırmıyor. Geçici oturumda ret `record.refused_actions` içine yazılıyor. Kalıcı kampanyada `campaign_store.py` satır 836'da ret kontrolü var gibi görünüyor, o yolu tam okumadım. Koşmadım.

ORTA-21 — AÇIK — `artifacts/ai-dnd-experience/src/pages/game-browser.tsx` satır 805-806 — `const move = ambientFollowUpMove(...); if (move) submitTurnRef.current(move, undefined, 'do');` Olay tıklaması bitince ikinci bir tur ayrıca gönderiliyor. `ambientFollowUpMove` `ambient-event-actions.tsx` içinde ve `interact`+`APPLIED` için metin dönüyor. Koşmadım.

ORTA-29 — AÇIK — `game.py:cancel_quest` ve `adventure/play.py:abandon` — Dinamik görev için `adventure_play.abandon` çağrılıyor. `play.py` ve `director.py` içinde parcel/`transfer_now` yok. Paket iadesi yalnız `adventure/dialogue_jobs.py:abandon_thread_job` içinde (`item_transfers.transfer_now(...)`). Koşmadım.

Sayım: 11 kimlik, 11 AÇIK, 0 DÜZELMİŞ, 0 BELİRSİZ, 0 YANLIŞ BULGU. `git log origin/main` (2026-11-13'ten beri, 42 commit) bu kimlikler veya anahtar sözcükler için düzeltme commit'i göstermedi. `graphify-out/graph.json` oynayis klasöründe yok, doğrudan grep yaptım.

D-062 — AÇIK — `adventure/play.py:settle_session`: `paid = rewards.apply_plan(...)` try/except olmadan, `if quest.get("reward_application_id") is None:` altında. `rewards.apply_plan` hata verince her şeyi geri alıp `raise` ediyor (hizip dalında `raise ValueError("Hizip ödülü için kampanya bağı yok.")`). Sonuç: işaret yazılmıyor, görev her turda yeniden deneniyor. Çağrı yeri `game.py:7868` ve `play.py:96`. Koşmadım. Düzelten commit yok.

D-077 — AÇIK — `api/persistence/campaign_store.py:get_campaign`: `"SELECT ... FROM campaign_turn_actions_archive WHERE campaign_id = ? AND skill_json IS NOT NULL"` korumasız. `save_campaign` içindeki `UNION ALL SELECT request_hash FROM campaign_turn_actions_archive` de korumasız. Koruma yalnız `campaign_history_sources` (`sqlite_master` yoklaması) ve `campaign_refused_actions` için var; arşiv tablosu için yok (72f649bf kapsamıyor). Not: `_validate_schema` tablo yoksa `_initialize`'da zaten "schema is incomplete" atıyor. Düşme yalnız açılıştan sonra dosya değişirse (hot-swap) olur. Koşmadım.

KRİT-01 — AÇIK — `api/main.py:resolve_ambient_event_action`: `manager.save_campaign_locked(record, ...)`, ardından `"post_turn_fingerprint": _state_fingerprint(session),` aynı `try` içinde. `except Exception:` kolu `_rollback_session(record, session, snapshot)` çağırıyor. Kayıttan sonra parmak izi hata verirse eski dünya belleğe yüklenir, makbuz SQLite'ta kalır. Tur yolunda (`main.py:1184`, `2011`) `_raise_if_commit_unconfirmed` var, bu yolda yok. Parmak izinin gerçekte hata verip vermeyeceğini koşmadım.

KRİT-03 — AÇIK — `dialogue_commitments.py:render_cards`: `Ödül: {c['reward']['gold']} altın`. `adventure/rewards.py:apply_plan`: `wallets[pool] = wallets.get(pool, 0) + gold`, sonra `equipment_economy.pay(...)`. Kese bakır cinsinden (`equipment_economy.py:950`: `wallet // 100` altın, `wallet % 100` bakır). Kartta "25 altın" yazıyor, 25 bakır ödeniyor. Kart mı ödeme mi yanlış, Kadir'in kararı. Koşmadım.

KRİT-04 — YANLIŞ BULGU (tarif edildiği haliyle) — `game.py:resolve_species_trait_action` (4815-5160): hiçbir NPC `current_hp` değiştirmiyor. Yalnız iyileştirme, dinlenme, korkutma (`necrotic_shroud`'da `frightened_until_player_turn`) ve durum bayrakları var. `main.py:2250-2360` tür rotası da hasar yazmıyor. Bu rota `evaluate_quest_events` çağırmıyor ama düşürülecek hedef de yok. Hasarlı yetenek adımları (`action_economy.py:991` `sacred_weapon`/`radiant_damage`) savaş-adımı yolunda; onu bu raporda izlemedim. Codex'in kastettiği yol buysa BELİRSİZ; belirleyecek şey: o yolda ödül avı NPC'si düşünce `evaluate_quest_events` çalışıyor mu diye test. Koşmadım.

YÜK-03 — AÇIK — `bold_acts.py:_steal`: `coins = session.rng.randint(5, 40)` → `wallets["player"] = wallets.get("player", 0) + coins`. Kaynak NPC bakiyesi okunmuyor ya da düşülmüyor; `_coin_to_take` kişi varsa doğrudan `return True`. Eşya dalı: `world.setdefault("inventory", []).append(thing)`, kaynakta bulunma denetimi yok. Koşmadım.

YÜK-04 — AÇIK (tüketim dalı kodda görüldü; diğer 5 dal bakılmadı) — `front_proposal.py` `if kind == "consume": ... if item in [row["id"] for row in listed["bag"]]` yalnız çantada var mı diye bakıyor. `game.py:_front_consume`: `item_use.consume(session.world_state, route["item"])`. Oyuncu metnindeki eylem doğrulanmıyor; tek koruma model istemindeki cümle ("Soru, koşul... tüketim değildir"). `world_happenings.threatened`, `bold_acts` steal/burn dallarına bakmadım. Koşmadım.

YÜK-05 — AÇIK — `api/main.py:1905` ve `1945`: `adopt=lambda: manager.adopt_committed_turn(record, staged_narrative_memory, combat_history_entry)`. `session_manager.py:adopt_committed_turn` yalnız `narrative_memory` ve savaş geçmişini güncelliyor, `undo_checkpoint` kurmuyor. Checkpoint yalnız başarı yolunda kuruluyor (`main.py:2003`). Eski checkpoint kalırsa Geri Al `undo_unavailable` ya da `undo_stale` döner. Koşmadım.

YÜK-09 — AÇIK — `api/main.py:2003`: `record.undo_checkpoint = {...}` ölüm denetimi olmadan, koşulsuz. Geri Al rotasında (`main.py:2048-2056`) `terminal` bakılmıyor. `game.py:3505` `state["terminal"] = state["mode"] == "IRONMAN"` yazıyor ama `api/main.py` ve `session_manager.py` `terminal` aramasında boş. UI'da `game-browser.tsx:1397` `canUndo={Boolean(visibleLastTurn) && !state.combat.active}` `death.terminal` bakmıyor. Koşmadım.

Sayım: AÇIK 8, DÜZELMİŞ 0, BELİRSİZ 0, YANLIŞ BULGU 1 (KRİT-04, Codex başka yolu kastettiyse BELİRSİZ'e döner). Grafik dosyası (`graphify-out/graph.json`) bu çalışma kopyasında yoktu, doğrudan grep kullandım. Hiçbir id için `git log` taramasında düzelten commit çıkmadı.

D-049 — AÇIK — `game.py` Giant Ancestry kolu, satır 4692-4693: `target_npc["speed_penalty_ft"] = 10` / `["speed_penalty_turns_remaining"] = 1`. — `turns_remaining` hiçbir yerde azaltılmıyor. Yalnız Long Rest siliyor (`game.py:5115-5116`). Koşmadım. Git geçmişinde düzeltme yok.

D-069 — AÇIK — `class_progression/prepared_caster.py`, seviye adımı, satır 223-225: `window["reason"] not in spell_preparation.STANDING` → `state["prepare_window"] = {... "reason": "level_up"}`. — `STANDING = {creation, migration, level_up}` (`spell_preparation.py:39`). `long_rest` listede yok (`spell_scope.WINDOW_REASONS:85` onu tanıyor). Açık Long Rest penceresi `level_up` ile eziliyor. Koşmadım. Satır numarası 223'ten 223-225'e kaymış, mantık aynı.

D-094 — AÇIK (kısmen, uçtan uca koşmadım) — `bold_acts.py` `_STEAL`: `cal(?:iyorum|ip|ayim|dim)`; `game.py:1346`: `"onu korkutmaya"`. — "çalmak için zar atıyorum" `_STEAL`'a uymuyor (`calmak` yok). "muhafızı korkutmaya çalışıyorum" da `"onu korkutmaya"` anahtarına uymuyor. Karar verecek şey, bu iki cümleyi tur hattından geçirmek (başka bir yol zar atıyor olabilir). Git geçmişinde düzeltme yok.

YÜK-11 — AÇIK (kod düzeyinde) — `weapon_attack.py`, fırlatma kolu, satır 1057: `items.remove(item_for(session, actor, attacker, weapon, weapon["instance_id"]))`. — Miktar düşürme yok, kayıt komple silinir. `weapon_catalog.lookup("10 Dart")` Dart'a çözülüyor (`_label_core` baştaki sayıyı atıyor). Başlangıç envanterinde "10 Dart" gerçekten tek kayıt olarak durup durmadığını doğrulamadım, koşmadım.

YÜK-12 — AÇIK (kod okumasıyla, koşmadım) — `combat_lifecycle.py:answered_attack_question`, satır 377-389: `session._blow_asked`, `_blow_asked_line` ve `_attack_asked` oturum alanları. — Bu alanlar yalnız `game.py:19524-19540`'ta kuruluyor ve burada tüketilince siliniyor. Geri Al yolunda sıfırlayan bir yer bulamadım, anlık görüntüye de girmiyor ("never saved"). Sonraki "evet" `_front_strike` kuruyor. Karar verecek test: `test_undone_fight_question_does_not_answer_a_later_yes`.

YÜK-13 — AÇIK (yalnız çift el kısmı) / YANLIŞ BULGU (atma kısmı) — Atma: `equipment_economy.py:remove_item`, satır 553-554: `if is_armor_or_shield(item): fail("armor_owner_required")`. `clear_equipment` ve `/item drop` de aynı korumayı taşıyor (test `test_equipment_economy.py:206`). Kalkan atılamıyor. Çift el: `weapon_attack.py` satır 441-447, `grip == 2` yalnız `free_hands >= 1` bakıyor. Yaratım kalkanının el kaydı yok (`equipment_economy.py:487`), `off_hand` boş görünüyor. `shield_down`/`settle_shield` yalnız `/equip` iki-elli koldan çalışıyor. Kalkanlı versatile çift el hasarı AC bonusuyla birlikte uygulanabilir. Koşmadım.

YÜK-19 — AÇIK — `spells.py:classify_cast_phrase`, satır 208-210: `if _alias_in_text(folded, alias): return {"kind": "v1", "spell_id": spell_id}`. — "mass healing word" içinde "healing word" kelime sınırıyla eşleşiyor. V1 döngüsü, "unsupported" listesinden önce çalışıyor ve `spells.py` içinde "mass" kontrolü yok. Koşmadım.

YÜK-20 — AÇIK — `spell_scope.py`, büyü saldırısı kolu, satır 516-517: `resolve_attack_roll(... attack_bonus=modifier + pb + (bless or 0)`. — `weapon_attack.exhaustion` çıkarılmıyor. Silah yolunda `- 2 * exhaustion` var (`weapon_attack.py:686`). Fire Bolt, Ray of Frost ve Shocking Grasp bu kolu kullanıyor. Koşmadım.

ORTA-25 — AÇIK (alt iddia 2) — `game.py` satır 16323-16325: `sense_pair = monster_sense.observable_pair(...)` → `target_npc["distance_ft"] = sense_pair["distance_ft"]`. — Hedef kimliği kontrolü yok, Yolcu'nun mesafesi her hedefe yazılıyor. Mesafe `monster_sense.PAIRS` ve `bounded_encounter` konumlarında ayrı tutuluyor. 80 fit yay reddi: `blocks_melee` yaya zaten engel koymuyor (satır 119-120), bu alt iddia bu haliyle yanlış görünüyor. Commoner ve senaryo hareketi alt iddialarını doğrulamadım.

ORTA-26 — AÇIK — `monster_sense.py:_begin`, satır 152-171: NPC kaydında üst düzey `speed_ft` yok, hız yalnız `"statblock"` içinde. — `action_economy.speed:91` `data.get("speed_ft", 0)` okuyor, NPC için 0 dönüyor. Hız hiçbir yerde `statblock`'tan kopyalanmıyor. Dodge kısmını ayrıca izlemedim, koşmadım.

ORTA-27 — AÇIK (iki alt iddia da) — Light: `spell_scope.py:initialize`, satır 115-117: `if not definition.get("is_spellcaster"): ...pop("spellcasting_v1")`. `spell_effects.py:190` `spell_id not in state["cantrips"]` → `spell_not_available`. Fighter'da `spellcasting_v1` yok, türden büyü verilmiyor. Fırtına Devi: `game.py:4730-4741`, kol yalnız `"push_ft": 10` kaydı ekliyor, konum değiştiren kod yok. Koşmadım.

Sayım: 11 AÇIK (YÜK-13'te atma alt iddiası yanlış, ORTA-25'te 80 fit yay alt iddiası yanlış görünüyor), 0 DÜZELMİŞ, 0 BELİRSİZ, 0 tam YANLIŞ BULGU. Hiçbirini koşmadım.

Not: `graphify-out/graph.json` `AI-DND-oynayis` içinde yok, doğrudan grep kullandım. Rapor dosyaları klasör listesinde bazen kesik göründü, `CODEX_DENETIM_NIHAI_RAPOR_20261113.md` içinden satır 52 ve 85-87'yi okudum.
