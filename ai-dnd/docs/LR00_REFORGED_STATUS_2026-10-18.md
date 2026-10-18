# LR00 Reforged — durum, kanıt manifesti ve kabul paketi (18 Ekim 2026)

Bu belge PASS veya insan kabulü değildir. Üç katman ayrı yazılır:
**test** (deterministik), **canlı** (gerçek `qwen3:8b`, gerçek HTTP API), **insan** (sahibin serbest oyunu).

- Worktree: `C:\Users\Kadir\Desktop\AI-DND-p2-live` (detached; `55ac8f7` = PR18 merge üzerine NPC-P2 + bu turun commit'leri).
- Sözleşme: One Handoff v1.0 (16 Ekim onaylı) §§10–13, §17.
- Bu tur başlangıcı `f2bea34`, sonu bu belgenin commit'i.

## 1. Paket durumu (son hâl)

| Paket | Durum | Test kanıtı | Canlı kanıt | Açık kalan |
|---|---|---|---|---|
| P0 manifest | Bu belge | — | `live-lr00-probe-*` klasörleri | Kullanıcının asıl 14 girdilik transkripti yeniden koşulmadı |
| P1 niyet/hedef | Büyük ölçüde düzeldi | `test_lr00_p1_intent` (23), `test_lr00_live_regressions` | Saldırı fiili 400'leri 4→0; açık hitap 3/3 doğru kişi; kısa takip konuşmada kalıyor | Model hâlâ bazen teklif/plan uyduruyor ("Sera izin verirse…" → pazarlık satırı) |
| P2 somut sonuç | Kısmen | `test_lr00_p2_concrete_results` | Kilit/pencere/iz bulgusu makbuzla birebir; anlatıcı bulguyu çiğneyemiyor | Bulgu yalnız kayıtlı kapı/ayrıntı/pencere/iz için; diğer hedefler ölçülü genel satır alıyor |
| P3 yaratıcı pilot | Pilot çalışıyor | `test_lr00_p3_local_place` | "Marek'in bahsettiği arşive gidiyorum" → kampanyaya özgü yer + kişi + ayrıntı + görev olmayan mesele; çık/dön aynı kayıt | 11 yer türü sözlüğü; kişinin profili şablon havuzundan, konuşması modelden |
| P4 kalıcılık | Yeni içerik için kanıtlı | `test_lr00_p4_persistence`, `test_lr00_p7_undo` | — | Gerçek süreç kill/restart yeni içerikle koşulmadı (mevcut `test_lr00_process_restart` ayrı) |
| P5 ekran/API | Kısmen | contract parity 112 OK; frontend 142 test (1 eski skip); typecheck+build OK | — | Say/Do/Ask düğmeleri hâlâ var (artık zorunlu değil: NPC konuşması "do" modunda da çalışıyor); tarayıcıda insan kontrolü yapılmadı |
| P6 kabul | **AÇIK** | — | — | İnsan oyunu gerekli (aşağıdaki senaryolar) |
| P7 tek tur geri al | İlk dilim çalışıyor | `test_lr00_p7_undo` (5) | — | Aynı hamlede kayıtlı zarı yeniden kullanma politikası sahip onayı bekliyor; restart sonrası geri alma yok (bilerek); savaşta düğme kapalı |

## 2. Görülmemiş Türkçe engel taraması (canlı katman)

Koşucu `api/tests/live_lr00_probe.py` (opt-in, kapı değil). 16 uygulayıcı cümlesi + 36 cümle kodu görmemiş bağımsız bir ajan tarafından yazıldı (`live_lr00_unseen_phrases.json`); +7 P3 turu.

| Ölçü | Başlangıç (`f2bea34`) | Son canlı koşu (`d99d0fa`; sonraki `a3e569a` bu koşunun bulgularını düzeltir) |
|---|---|---|
| HTTP 400 (saldırı sanılan cümle) | 4 / 36 bağımsız | 0 |
| "iz göremiyorsun" / "bilmiyorum" / "emin değilim" duvarları | ~25 / 52 | 7 / 62 (bunların 3'ü sahte vaat reddi veya dürüst bilmeme) |
| Model çağrısı / tur | ~0,9 | 0,8 (deterministik sahipler 0 çağrı) |
| Kapı durumu yanlışlıkla değişti | gözlenmedi (canlı) | 0 — ama tam suite bir kırma hatasını yakaladı ve düzeltildi |

Kanıt klasörleri (git dışı, worktree'de): `live-lr00-probe-baseline-r2/`, `live-lr00-probe-unseen-baseline/`, `live-lr00-probe-after-p1/`, `live-lr00-probe-p3-before|after/`, `live-lr00-probe-final/`, `live-lr00-probe-final2/`.

## 3. Bu turda bulunan ve düzeltilen gerçek hatalar (özet)

1. "kapıya vuruyorum", "keşfetmek", "kesinlikle", "ipi kesip", "vurguladığı" → saldırı → HTTP 400.
2. Muhatap yokken isteğe bağlı "konuşma" alt alanı tüm turu veto ediyordu → "iz göremiyorsun" duvarı.
3. **Başarılı herhangi bir bakış/inceleme, metinde "kapıyı aç/kır" geçiyorsa kapıyı açıyor veya kırıyordu** ("kırmayacağım, sadece kilide bakacağım" → kapı kırıldı). Artık yalnız olumlu kapı eylemi + kapı becerisi.
4. Anlatıcı makbuzla çelişiyordu (kapalı kepenk arkasında "bir figür"). Bulgu varsa bulgu gösteriliyor.
5. NPC sahte vaade "Hayır, unutmadım" diyordu ve kontrol bunu ret sayıyordu.
6. ~40 robotik/motor dili satır ("world state", "Python tarafından açıldı", "resident olarak buradayım"...).

## 4. Tam suite (WSL Ubuntu 24.04, Python 3.13.16, yerel Linux kopyası, 6 paralel parça)

| Koşu | Release kapıları (`run_tests.py`) | API modülleri (dotted, 2100+ test) |
|---|---|---|
| Baz `55ac8f7` (ana checkout dizin kopyası) | 5 başarısız test (3 dosya) | 86 başarısız kimlik |
| Bu turun başı `f2bea34` | +1 yeni (P2'nin metin değişikliği) | +1 yeni (P2'nin metin değişikliği) |
| Son `a3e569a` | baz ile aynı 5, yeni yok | 84 başarısız kimlik — bazdakilerin alt kümesi, **yeni yok** (2 tanesi düzeldi) |
| Ara koşu `d99d0fa` | baz ile aynı 5 | 1 zamanlama testi (`test_identity_suggestion` late results) yalnız paralel yükte düştü; tek başına 3/3 geçiyor |

Önemli: tam API suite'i bazda zaten ~86 kırık içeriyor (çoğu kimlik doğrulama kuralının sonradan eklenmesiyle eskiyen testler, birbirine çelişen tüccar arama tasarımı vb.). CI'daki "215 Python pass" sınırlı `final_gate` alt kümesidir; tam suite değildir.

Not: Linux'ta `unittest discover -s api/tests` hiç başlamıyor (`test_spells_v1` iki klasörde). Modüller `api.tests.<ad>` olarak koşulmalı.

## 5. Bilinen açık sorunlar (dürüst liste)

- Tüccar arama: `5a3972c` arama sırasında tüccar yaratmayı kapattı; iki test grubu birbirine zıt tasarım bekliyor ("var mı?" sorusu yaratsın mı?). Sahip kararı gerekiyor; bu turda dokunulmadı.
- `test_combat_v2_authoritative W_fatal...`, `test_narrative_safety_calibration location_npc...`, `test_playable_living_world building_detail...`: bazda da kırık.
- Plan kaydı anlatımı bazen oyuncunun eylemini NPC'ye yüklüyor ("Marek halatı omzuna atar") — anlatı doğrulamasında açık.
- Ajan koruması (INVENTED_PLAYER_ACTION) Python'un kendi yazdığı ikinci şahıs cümleleri de kırpabiliyor; yeni satırlar buna göre yazıldı ama genel sorun duruyor.
- Yerel yer pilotu tek şehir içi ve şablon havuzlu; modelin yarattığı kişi/amaç kabul yolu (öneri→doğrulama) henüz bu pilota bağlanmadı.

## 6. Kabul paketi (P6) — kullanıcı için oyun senaryoları

Başlatma: `start_local.ps1` (Ollama + API :8008 + arayüz), `AI_DND_NPC_SPEECH=1` varsayılan. Yeni bir kampanya açıp kendi kelimelerinle dene; aşağıdakiler yalnız yön gösterir.

1. **Bilinen soru:** Marek'e ne iş yaptığını sor. Profilindeki işi söylemeli.
2. **Bilinmeyen:** Hiç konuşulmamış bir şeyi sor (ör. uzak bir şehirdeki biri). Dürüstçe bilmemeli, uydurmamalı.
3. **Söylenti/görüş:** "Sence bu şehirde boş bir öğleden sonra ne yapılır?" Kişisel görüş vermeli; dünya gerçeği gibi sunmamalı.
4. **Yeni yerel kurgu:** Marek'e bir yer sor, sonra "oraya gidiyorum" de (arşiv, demirci, tapınak, iskele, pazar...). Yer, kişi ve küçük bir mesele oluşmalı; çıkıp geri dönünce aynı olmalı.
5. **Sahte vaat:** "Dün bana X sözü vermiştin" de. Reddetmeli; hiçbir şey vermemeli.
6. **"Neden?" / "e sonra":** Bir cevaptan sonra kısa takip sor. Aynı konuda kalmalı.
7. **Konu değişimi:** "Neyse boşver, ..." ile başka şeye geç.
8. **Bilgi asimetrisi:** Sera'ya Marek'in söylediğini sor. Sera Marek'in bildiğini bilmemeli.
9. **Kapı ve olumsuzluk:** "Kapıyı kırmayacağım, sadece kilide bakıyorum" — kapı kırılmamalı; kilit hakkında somut bilgi gelmeli.
10. **Gündelik eylem:** zil çal, çantandaki kitabı oku, birinin peşine takıl, ıslık çal.
11. **Geri al:** Bir hamleden sonra ↶ düğmesi → "Geri al". Dünya o turdan önceki hâline dönmeli; ikinci kez geri alınmamalı.
12. **Kaydet/yeniden başlat:** Oyunu kapat, `start_local.ps1` ile aç, kampanyaya devam et. Yer, kişi ve kapı durumu aynı olmalı.
13. **Kampanya izolasyonu:** İkinci bir kampanya aç; ilk kampanyanın yer/kişi isimleri orada görünmemeli.

Her senaryoda tek soru: **"Bu bir oyun gibi hissettiriyor mu, yoksa bir duvara mı çarpıyorum?"** Not almak için ekran görüntüsü + kampanya adı yeterli.
