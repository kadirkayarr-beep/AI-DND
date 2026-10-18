# LR00 Reforged — durum ve kanıt manifesti (18 Ekim 2026)

Bu belge PASS veya insan kabulü değildir. Üç katman ayrı yazılır: **test** (deterministik), **canlı** (gerçek qwen3:8b), **insan** (sahibin serbest oyunu).
Kaynak: worktree `AI-DND-p2-live`, başlangıç `f2bea34` (55ac8f7 = PR18 merge üzerine NPC-P2 commit'leri). Sözleşme: One Handoff v1.0 (16 Ekim onaylı) §§10–13, §17.

## 1. Başlangıç ölçümü (Adım 1)

| Paket | Başlangıç durumu | Kanıt |
|---|---|---|
| P0 manifest | AÇIK | Bu belge ilk manifest. Önceki teşhis (§15.1) kaynak hipoteziydi; canlı iz yoktu. |
| P1 niyet/hedef | AÇIK — FAIL | Canlı sonda: saldırı fiili yanlış pozitifleri HTTP 400; açık hitapta ("Sera, …") belirsizlik sorusu; kısa takipler NPC'den kopuyor. |
| P2 somut sonuç | AÇIK — FAIL | İnceleme/algı niyetleri jenerik "iz göremiyorsun" duvarına düşüyor; API yanıtında makbuz yok (yalnız `skill_check_result`). |
| P3 yaratıcı pilot | AÇIK | NPC'nin bahsettiği yer gidilebilir/kalıcı değil; yeni kişi/yer yaratımı yalnız taverna/dükkân aramasıyla sınırlı. |
| P4 kalıcılık | KISMİ | İki oyuncu izolasyonu (test) ve süreç restart testleri mevcut; aynı istek/farklı payload, eski save yeni alanlar bu turda yeniden doğrulanmadı. |
| P5 ekran | AÇIK | UI hâlâ Say/Do/Ask mod düğmeleri içeriyor (sözleşme §10.2 "zorunlu mod yok" ile çelişki); makbuz kartı yok. |
| P6 kabul | AÇIK | İnsan kabulü yok. |
| P7 tek-tur geri alma | AÇIK — uygulanmamış | Kodda undo/branch yolu yok (`grep undo` boş). |

### Tam suite başlangıcı (WSL Ubuntu 24.04, Python 3.13.16, yerel Linux kopyası)

| Koşu | 55ac8f7 (baz) | f2bea34 (P2 sonu) |
|---|---|---|
| `run_tests.py` release kapıları | FAIL: playable_living_world (3), combat_v2_authoritative (1), narrative_safety_calibration (1) | Aynı + 1 yeni: `test_historical_claim_without_a_stable_npc_id_stays_unverified` (P2'nin metin değişikliği) |

Not: `unittest discover -s api/tests` Linux'ta `test_spells_v1` ad çakışmasıyla hiç başlamıyor (ai-dnd/ ve api/tests/ aynı adlı dosya). API modülleri `api.tests.<ad>` olarak koşulmalı.

## 2. Görülmemiş Türkçe engel taraması (Adım 2) — canlı katman

Koşucu: `api/tests/live_lr00_probe.py` (opt-in, kapı değil). Cümleler: 16 uygulayıcı + 36 bağımsız ajan (`live_lr00_unseen_phrases.json`, kod görmeden yazıldı).
Kanıt klasörleri (git dışı): `live-lr00-probe-baseline-r2/`, `live-lr00-probe-unseen-baseline/`.

| # | Engel | Örnek | Sıklık (36 bağımsız) | İlk yanlış sınır |
|---|---|---|---|---|
| B1 | Saldırı fiili yanlış pozitifi → HTTP 400 | "kapıyı … vuruyorum", "keşfetmek", "Kesinlikle", "ip kesip … vurguladığı" | 4 | `_ATTACK_VERB_PATTERN` kök eşlemesi (niyet) |
| B2 | Muhatapsız fiziksel eylem → "iz göremiyorsun" duvarı | pencere, kilit, zil, kitap, yürüme, dans, "eğer…" | 13 | İsteğe bağlı `conversation` alt önerisi reddi tüm turu veto ediyor (niyet→dispatch) |
| B3 | Açık hitap çözülmüyor | "Sera, Marek'in dediğine…", "marek sen sus, sera'ya soruyorum" | 3/3 | NPC referans çözümü (hedef) |
| B4 | Konu değişiminde profil sorusuna "bilmiyorum" | "neyse boşver marek, sen arşivde ne iş yapıyosun" | 1 | konuşma çözümü |
| B5 | Kısa takip NPC'den kopuyor / rol sızıntısı | "e sonra", "ne zamandan beri"; "kim?" → "resident olarak" | 3 | odak takibi + robotik satır |
| B6 | Anlatı oyuncu eylemini NPC'ye yüklüyor / plan kaydını yürütülmüş anlatıyor | "Marek, halatı … omzuna atar … yürüyorsun" | 1 (+ r2'de 1) | anlatı doğrulama |
| B7 | Kapıya tıklatma beklemeye dönüşüyor | "kapıya üç kere tıklatıp bekliyorum" | 1 | niyet |
| B8 | Olumsuzlama + inceleme pazarlığa dönüşüyor | "Kapıyı kırmayacağım … kilide bakıcam" | 1 | niyet |
| B9 | Sahte vaat reddi tutarsız | r2: "belki bedava kılıç sayılırdı" (yarı kabul); unseen: 3/3 ret | model varyansı | anlatı/iddia kontrolü |
| B10 | Reddedilen turda sessiz `world.npcs` değişimi | ayak izi inceleme | 2 | materialization/makbuz tutarlılığı |
