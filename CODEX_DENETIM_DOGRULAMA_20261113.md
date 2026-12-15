# Codex denetim raporunun doğrulaması (bulut oturumu, 2026-11-13)

Rapor: `CODEX_DENETIM_RAPORU_20261113.md` (Codex, salt okunur, temiz klon, commit 10ffd8cb; 2 kritik, 8 yüksek, 18 orta, 4 düşük; ikinci geçişte 16 aday elenmiş).
Yöntem: aşağıdaki bulguların kodu `origin/main` 10ffd8cb üzerinde okundu. Test koşulmadı, oyun çalıştırılmadı. "Okunmadı" yazanlar Codex'in iddiası olarak kalır.

## Koddan doğrulananlar

| Bulgu | Sonuç | Not |
|---|---|---|
| KRİT-01 Ortam olayı: kayıttan sonra parmak izi aynı `try` içinde | Doğru | `ai-dnd/api/main.py`, `resolve_ambient_event_action`: `save_campaign_locked(...)` sonra `_state_fingerprint(session)`; hata olursa `_rollback_session` belleği eski dünyaya döndürür, kayıt yeni kalır. Pencere dar (parmak izinin hata vermesi gerekir), sonucu ağır. Düzeltme küçük: parmak izini kayıttan önce hesapla |
| KRİT-02 Modelin seçtiği tutar NPC'den oyuncuya geçiyor | Doğru | `town_knowledge.settle_reply`: `kind == "give"` ve `proposal["amount_cp"]`; koşul yalnız "oyuncunun cümlesi paradan söz ediyor", satış değil, NPC burada ve kesesi yetiyor. `economic_actions.npc_gift` tutarı modelden alır. Para yaratılmaz (NPC'nin kesesi azalır) ama tutarı model belirler. "Motor hakem, model yazar" ilkesinin doğrudan ihlali; bilerek yazılmış (yorum "C5", testi var) |
| YÜK-03 Hırsızlık para ve eşya üretiyor | Doğru | `bold_acts._steal`: başarılı zarda oyuncuya 5-40 bakır eklenir, kurbanın kesesi okunmaz ve azalmaz; adı 13 sözcükten biri olan eşya, sahnede var mı bakılmadan çantaya eklenir. Tekrarlanabilir para kaynağı |
| YÜK-04 Model etiketi kalıcı sonuç başlatıyor (tüketim dalı) | Doğru (tüketim için) | `front_proposal`: `consume` yalnız eşyanın çantada olduğunu denetler; oyuncunun tüketmek istediğini denetlemez. `game._front_consume` eşyayı tüketir. İş kabulü, tehdit, yangın ve hırsızlık dalları okunmadı |
| YÜK-07 Maskelenmemiş mesaj anlatıcıya gidiyor | Doğru (yapı olarak) | `main.py`: `narrative_player_message = redact_sensitive_values(...)` ama `run_turn(request.message, ...)`. Pratik risk düşük (oyuncunun belirteci yapıştırması gerekir) |
| YÜK-01 Model hatasından sonra aynı niyet iki hamle | Doğru (tasarım gereği) | `refuse_model_failure` açık niyeti bırakır; yorum "this same id may run again" diyor. İki kez işlenmesi için ilk isteğin gecikmiş kopyasının sonradan ulaşması gerekir |
| ORTA-17 CI dört zorunlu yolculuk modülünü koşmuyor | Doğru | `ai-dnd/scripts/development_checks.json` içindeki Python seçicilerinde "journey" geçen yok. `CLAUDE.md` bu dört modülü "atlanamaz" sayıyor; yani yerelde koşulmazsa hiçbir yerde koşulmuyor |
| ORTA-06 Oyuncu başına ve toplam harcama sınırı yok | Doğru | Bugün aynı sonuca ayrıca varıldı (KESME_SONRASI 10.10) |

## Okunmayanlar (Codex'in iddiası olarak duruyor)
YÜK-02, YÜK-05, YÜK-06, YÜK-08; ORTA-01'den ORTA-05'e, ORTA-07'den ORTA-16'ya, ORTA-18; DÜŞ-01'den DÜŞ-04'e; ölü kod listesi.

## Önerilen yerleştirme (karar Kadir'in)

Kapı 1'den önce, motor hattına (para ya da kayıt; her biri kırmızı test ve bağımsız inceleme):
1. KRİT-02: hediye tutarını ve hediye nedenini motor belirler; model yalnız dile getirir. B1a ile aynı para kodu; onunla birlikte.
2. YÜK-03: hırsızlık kazancı kayıtlı keseden ya da sahne envanterinden aktarılır; yoktan üretilmez.
3. YÜK-04: envanter, iş, ilişki ya da suç kaydı değişecekse oyuncunun sözündeki eylem ve hedef doğrulanır; belirsizse sorulur. B3c ile aynı sınıf.
4. KRİT-01: ortam olayında Geri Al verisi kayıttan önce hazırlanır.
5. ORTA-17 ve ORTA-16: dört yolculuk modülü CI'a eklenir; hiç adımı yürümeyen 12 senaryo "geçti" sayılmaz. Küçük iş, büyük güvence.

Yakınlar bağlanmadan önce (Aşama 3): YÜK-01, YÜK-02, YÜK-05, YÜK-06 (yeniden deneme ve işlem kimliği); ORTA-06, ORTA-07, ORTA-08 (harcama); YÜK-07; ORTA-11.
Üç oturumluk oyundan önce (uzun oynayış): YÜK-08 (her turda bütün geçmişin yeniden okunması), ORTA-01, ORTA-02.
Borç defterine: kalan orta ve düşük bulgular, ölü kod listesi; ORTA-15 (en az 64 test modülü ve 64 yolculukta tohum sabit değil) D-074 ile birleştirilir.

## Raporun temiz buldukları (kapsam kaydı)
52 oyun API işleminde başka oyuncunun kampanyasına erişen yol bulunmadı. Sınırlı gizli bilgi taramasında eşleşme yok. Olağan kayıt tek işlem içinde. XP tekilliği sağlam. Bunları ben ayrıca doğrulamadım.
