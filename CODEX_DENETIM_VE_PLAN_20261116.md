# AI-DND — Statik denetim ve onaya sunulan düzeltme planı
Tarih: 16 Kasım 2026

## Sonuç ve önemli kapsam boşluğu

Bu belge kaynak okuma ve statik analiz raporudur; üretim koduna düzeltme uygulanmamıştır. Kaynak, test, ayar ve anahtar dosyası değiştirilmemiş; commit/push/checkout yapılmamıştır. Bu rapor dosyasının oluşturulması çıktı talebinin kapsamındadır.

**GÜVENLİK DENETİMİ TAMAMLANMADI.** İstenen Codex Security Deep Scan aracı hem Dot hem Work/Codex oturumunda bulunamadı. Güvenlik taraması veya onun yerine geçen manuel güvenlik denetimi başlatılmadı. Hardcoded sır, kimlik doğrulama/yetkilendirme, SQL/NoSQL enjeksiyonu, XSS ve girdi güvenliği bakımından “açık yok” sonucu çıkarılamaz. Bu kapsam boşluğu giderilmeden bu belge eksiksiz güvenlik onayı olarak kullanılamaz.

- İncelenen sabit sürüm: `9f3fe9fac532149683e4dd181f7ba5422f7a8523`.
- Yerel klasör: `C:\Users\Kadir\Desktop\AI-DND-b01-isolated`.
- İlk kontroldeki çalışma klasörü HEAD'i `b7c2cd2e65cb882ca9dc1c762d6a440ec18dbf10` idi. Dosyalar bu değişken çalışma ağacından değil, istenen sabit commit nesnesinden `git show`/GitHub üzerinden okundu.
- Dosya:satır referansları yalnız hedef commit için geçerlidir.
- `.env`, `apikeys`, `*.pem`, `~/.aidnd-*-key` dosyaları okunmadı.
- Ürün testleri, sunucu, tarayıcı oyunu, model/API çağrısı, yük testi veya performans ölçümü çalıştırılmadı. Statik analiz betiği proje modüllerini import/execute etmedi.
- “Yüksek güven” kaynakta görülen yapının kesinliğidir; kullanıcının belirli senaryoda hata yaşadığının kanıtı değildir.
- İlk istenen ölü kod/model öncesi yollar belgesi ayrıdır; buradaki düzeltme önerileri yalnız ikinci isteğin onaya sunulan planıdır.

## Öncelik özeti

| Sınıf | Sonuç |
|---|---|
| Kritik (Hemen Düzeltilmeli) | Bu tamamlanan statik inceleme kapsamında doğrulanmış kritik bulgu yok. Güvenlik bölümü yapılmadığı için bu, kritik güvenlik açığı bulunmadığı anlamına gelmez. |
| Orta (İyileştirilmeli) | Yerel model kuyruğu ve sınırsız bekleme; kalıcı kampanya RAM cache büyümesi; tam geçmiş okuma/render; yinelenen cold resume okuması; çok büyük merkezî işlevler; yinelenen işlem güvenliği kodu; geniş classifier hata dönüşümü. |
| Düşük (Temizlik) | Doğrulanmış küçük kod tekrarları; bazı tanılama kayıpları; kullanım defterinin tam taranması; aşağıdaki ölü kod adayları ve koşullu dinleyici bulgusu. |

## 1. Ölü kod ve gereksiz dosyalar

Ayrıntılı işlev/dosya adayları ve tek tek arama kanıtları ilk raporun ölü kod tablosundadır. Bu bölüm ek ithalat/bağımlılık bulgularını ve kapsam sınırını toplar. Statik erişimsizlik runtime'da hiç kullanılmama garantisi değildir.

| ID / Öncelik | Dosya:satır / ad | Kanıt | Güven |
|---|---|---|---|
| D01 / Düşük | `ai-dnd/game.py:24`, adventure_director | Yerel AST'de Load yok; repository-wide token yalnız bu import satırında. Modül import yan etkisi ayrıca dışlanmadı. | Orta |
| D02 / Düşük | `ai-dnd/barbarian_rage.py:135`, action_economy as economy | _reason gövdesi okundu; alias hiç kullanılmıyor. | Orta; import yan etkisi sınırı var. |
| D03 / Düşük | `bounded_encounter.py:10` action_economy; `dialogue_runtime.py:10` Any; `interaction_adventure.py:18` local_dialogue; `pocket.py:11` equipment_economy | Import binding'leri için yerel AST Load görülmedi. | Orta; side-effect/reexport kesin dışlanmadı. |
| D04 / Düşük | `api/live_smoke.py:10` sys; `trace_ai_pipeline.py:6,8` contextlib, traceback | İlgili dosyalarda AST Load görülmedi. Bunlar smoke/teşhis kapsamıdır, üretim fonksiyonu gibi sunulmaz. | Orta |
| D05 / Düşük | `acceptance_test.py:104` check_contradiction; `live_integration_test.py:109` print_result | Repo genelinde ad yalnız tanımda bulundu. | Orta-yüksek statik aday; test/smoke yardımcıları. |
| D06 / Düşük | `artifacts/ai-dnd-experience/package.json:18,60,70`: @hookform/resolvers, date-fns, react-icons | Kaynak/config/test/betik/CSS tüketicisi bulunmadı; manifest kayıtları mevcut. | Orta; dışarıdan injected runtime kullanımı garanti dışı. |
| D07 / Düşük | `package.json:13`, @replit/connectors-sdk | Kaynak/config/test/betik tüketicisi bulunmadı; manifest kaydı var. | Orta |
| D08 / Düşük | `artifacts/ai-dnd-experience/src/components/ui/*` içindeki 34 dosyalık küme | İki giriş (main.tsx ve local-play-main.tsx/app-shell) üzerinden statik grafikte ulaşılmayan template kümesi. Ayrıntılı adlar ilk rapordadır. | Statik orta; dinamik/runtime kapsama testi yapılmadı. |

Kapsama dair kanıt: 2.352 tracked source/config/JSON/betik dosyasında token araması; tests, mjs/cjs ve içerik JSON'ları dahil. 4.630 Python function/class AST tanımı incelendi, parse hatası 0. Tüm TypeScript semantik denetimi, yerel değişken veri-akışı ve runtime coverage yapılmadı.

Yanlış alarm ayrımları:
- `__init__.py` ve character_progression reexport'ları, `class_progression/__init__.py:45` import yan etkisi ayrı tutuldu.
- typography ve tw-animate-css, `src/index.css:3–4` içinde kullanılıyor; kullanılmayan paket değildir.
- Radix/cmdk/recharts/react-hook-form gibi paketler erişimsiz UI template kümesinde import ediliyor; “hiç import edilmiyor” denmez.
- Python bağımlılık kaynağı pyproject.toml'dur. `pyproject.toml:7` bağımlılıklarının (cryptography, fastapi, httpx, ollama, pyjwt, pyyaml, uvicorn) üretim/test/başlatma kullanımları bulundu; kullanılmayan Python paketi kanıtlanmadı.
- Üç veya daha çok satır yorum içindeki def/import/assignment aramasında doğrulanmış artık-kullanılmayan kod bloğu bulunmadı. Bu, tüm yorumların doğrulandığı anlamına gelmez; /* blokları tam AST analiziyle kapsanmadı.
- Python kapsamında yinelenen def/class isim taramasında eşleşme 0; bu, farklı işlevlerde aynı gövde bulunmadığı anlamına gelmez (A06–A09).

## 2. Güvenlik açıkları

**Durum: çalıştırılmadı / kapsam boşluğu.** `start_codex_security_deep_scan` aracı Dot ve ayrı Work/Codex erişim kontrolünde mevcut değildi. Kurulum, tarama, canlı servise saldırı veya kaynak sır taraması yapılmadı.

| İstenen kontrol | Durum | Çıkarılamayacak sonuç |
|---|---|---|
| Kaynağa gömülü API anahtarı, şifre, token | Denetlenmedi; yasaklı anahtar dosyaları açılmadı | “Hardcoded sır yok” denemez. |
| Kimlik doğrulama ve yetkilendirme | Güvenlik denetimi yapılmadı | “Bütün API uçları güvenli” denemez. |
| SQL/NoSQL enjeksiyonu, XSS, girdi doğrulaması | Güvenlik denetimi yapılmadı | “Açık bulunmadı” denemez. |
| Gerçek saldırı yolu ve etki doğrulaması | Yapılmadı | Exploit edilebilirlik derecesi belirlenemez. |

Tamamlamak için gerekli koşul: güvenlik tarama yeteneği bulunan oturumda, hedef commit ve gizli dosya hariç tutmaları doğrulanmış salt-okunur tarama. Mevcut klasörü farklı sürüme çevirmek bu raporun kapsamı değildir.

## 3. Mimari ve kod tekrarı

| ID / Öncelik | Dosya:satır | Kanıt ve etki | Güven / sınır |
|---|---|---|---|
| A01 / Orta | `ai-dnd/game.py:21441–24185`; dosya 25.003 satır | `_run_player_turn_internal` yaklaşık 2.745 satır. Aynı modül sınıflandırma, ekonomi, savaş, anlatım, kayıt, CLI ve session binding taşıyor. Tek bir davranış değişikliği geniş inceleme alanına yayılıyor. | Yüksek, yapısal; dosya boyutu tek başına oyun hatası değil. |
| A02 / Orta | `ai-dnd/api/main.py:554–3190`, özellikle `1260–2120` | `create_app` içinde büyük route/transaction uygulamaları; `play_turn` yaklaşık 860 satır. Yetki, makbuz replay, anlatım, autosave ve rollback aynı fabrikada. Dosya 3.219 fiziksel satır. | Yüksek; endpoint güvenlik açığı iddiası değil. |
| A03 / Orta | `artifacts/ai-dnd-experience/src/pages/game-browser.tsx:103–1445` | GameBrowser tek bileşende açılış/kütüphane/yaratma/oyun evreleri, undo (196), mutation bloklama (349), scroll (437–461), yaratma (670), resume (735), turn (862), level-up (1113), recovery (1161) yönetiyor. | Yüksek, sorumluluk yoğunlaşması. |
| A04 / Orta | `ai-dnd/api/main.py:2394–2439` ve `2573–2612`; hata yolları `2501–2530` ve `2657–2682` | Species ve spell-prepare yollarında makbuz, hash çakışması, refusal replay, revision kontrolü, snapshot/restore ve belirsiz commit işlemleri tekrar. Species session lore kopyasını da saklıyor (2431/2439); spells farklı. | Yüksek tekrar; farkın hata olduğu kanıtlanmadı. Güvenlik sözleşmesi kopyalarının senkron tutulması riski. |
| A05 / Orta | `ai-dnd/game.py:24215–24231,24757–24785,24800–24815` | Modül işlevleri globals üzerinden toplanıp ContextVar session wrapper ile yeniden bağlanıyor; default session ve module attribute alias'ları bulunuyor. Çağrı/sahiplik grafiği düz metin aramasından daha karmaşık. | Yüksek; session sızıntısı kanıtlanmadı. Ölü kod analizinde dinamik kullanım hesaba katılmalı. |
| A06 / Düşük | `class_progression/fighter.py:98–120` ve `monk.py:120–142` | `_apply_three` işlev gövdeleri AST düzeyinde aynı: snapshot, HP, level/subclass, combat sync, save validation, rollback. | Yüksek. Modül sabitleri farklıdır; kör birleştirme veya silme gerekçesi değildir. |
| A07 / Düşük | `class_progression/fighter.py:210–218` ve `rogue.py:234–242` | `apply_level` gövdeleri AST düzeyinde aynı. | Yüksek; sınıfa özgü dispatch iskeleti olabilir. |
| A08 / Düşük | `fighter_features.py:106–114` ve `monk_features.py:374–382` | `turn_reason` / `_turn_reason`: aktif player turn, incapacitation ve reaction kontrolleri aynı AST gövdesi. | Yüksek; canlı hata gösterilmedi. |
| A09 / Düşük | `local_exploration.py:57–66` ve `monster_sense.py:35–44` | `_reply` sonuç sözlüğü kurucuları aynı AST gövdesi. Her modülün KEY değeri ayrı anlam taşıyor. | Yüksek; küçük bilinçli tekrar olabilir. |

Boyut envanteri (tamamı fiziksel satır, kalite puanı değil): game.py 25.003; grounded_action.py 3.840; api/main.py 3.219; living_world.py 2.127; world_threads.py 2.081; economic_actions.py 1.971; api/persistence/campaign_store.py 1.933; api/schemas.py 1.835; interaction_adventure.py 1.574; api/dnd_2024_rules.py 1.495; bold_acts.py 1.493; weapon_attack.py 1.363.

Adlandırma: Türkçe `components/kitap/*` ile İngilizce bileşen yolları birlikte mevcut. Bunun açık bir proje kuralını ihlal ettiği doğrulanmadı; sırf dil farklılığı hata diye işaretlenmedi.

## 4. Performans ve maliyet riskleri

| ID / Öncelik | Dosya:satır | Kanıt ve olası etki | Doğrulama sınırı |
|---|---|---|---|
| P01 / Orta | `ai-dnd/api/ollama_adapter.py:88,590–595`; timeout `95,395`; `api/main.py:1322` | Global `_LOCAL_CALL_LOCK` için timeout'lu acquire yok; 90 saniyelik provider timeout ancak kilit alındıktan sonra başlıyor. Turn lock da tutuluyor. Farklı kampanyalar yerel model sırasında HTTP worker'larını kuyrukta tutabilir; frontend abort sunucu kilit bekleyişini iptal etmiyor. | Statik yüksek güven; concurrency/latency benchmark yok. |
| P02 / Orta | `api/session_manager.py:121–123,174–188,278–290,484–511`; `api/main.py:783–796` | Kalıcı kampanya RAM cache'inde TTL/cap yok; LRU yalnız `campaign_id is None` transient session'ları kapsıyor (177). Logout cookie temizliyor. Çok kampanya açılması RAM büyümesi yaratabilir. | Silme ve stale-get temizliği mevcut; “asla temizlenmez” iddiası yok. Heap ölçümü yapılmadı. |
| P03 / Orta | `api/session_manager.py:485,532` | Cold resume aynı kampanya için iki `store.get_campaign` çağrısı yapıyor; payload/history/receipt tekrar okunuyor. | Klasik N+1 değil, aynı akışta iki tam okuma. Birinin tutarlılık için gerekip gerekmediği plan aşamasında test edilmeli. |
| P04 / Orta | `api/persistence/campaign_store.py:1725–1740,1746–1754,1803–1807`; `src/lib/transcript-history.ts:19–32`; `src/components/campaign-transcript.tsx:82`; `src/pages/game-browser.tsx:742–746` | Tüm history SELECT/fetchall; skill receipt ve archive okumaları; her tur iki transcript entry; tüm entry'ler map ile DOM'a gidiyor. Uzun kampanya payload, RAM ve render maliyetini büyütüyor. | Ölçülmüş yavaşlama eşiği veya kullanıcıda gözlenen çökme yok. |
| P05 / Düşük, ölçekle Orta | `api/usage_ledger.py:151–158,162–185,232–236`; `api/ollama_adapter.py:411–419`; `api/main.py:771–778` | Append-only kullanım logunda gün okuması tüm tarihsel logu parse ediyor. /health yolu bunu tetikliyor; aynı kilit yazıcıyı bekletebilir. | Boyut ve süre ölçülmedi. |
| P06 / Düşük, koşullu | `src/components/ui/carousel.tsx:112–116` | `reInit` ve `select` dinleyicileri ekleniyor, cleanup yalnız `select` kaldırıyor. API/onSelect değişiminde eski reInit listener kalabilir. | Embla destroy bazı unmount durumlarını temizler. Bileşen iki uygulama girişinden ulaşılmayan 34 UI dosyalık kümededir; mevcut oyunda aktif leak iddiası değil, yeniden kullanılırsa ortaya çıkabilecek gizli temizlik kusuru. |

Maliyet için doğrulanmış sınırlar: `ollama_adapter.py:35,572–576` tur başına iki mantıksal model çağrısı sınırı içeriyor; provider chain sonlu. Sonsuz retry gösterilmedi. `model_chain.py:44` tavan kaldırılmasını kullanıcı kararı olarak kaydediyor; salt tavan yokluğunu yetkisiz açık diye sunmuyoruz. `usage_ledger.py:34–41` fiyatların doğrulanmadığını belirtiyor; kayıttaki fiyatlar güncel sağlayıcı fiyatlarıyla bu incelemede karşılaştırılmadı.

Klasik döngü içi DB N+1 doğrulanmadı. Ana scroll listener cleanup'ları ve SQLite finally/close yolları mevcut. IdentitySuggestion worker'ın blocking queue içeren while True döngüsü CPU spin veya kendi başına sonsuz hata döngüsü sayılmadı.

## 5. Hata yönetimi ve dayanıklılık

| ID / Öncelik | Dosya:satır | Bulgu | Koruma / sınır |
|---|---|---|---|
| E01 / Orta | `ai-dnd/game.py:10106–10111` | Classifier, IntentInfrastructureError'ı yeniden fırlatıyor; diğer bütün exception'ları `intent: unknown` yapıyor. Provider kesintisi yanında beklenmeyen programlama hataları da aynı fallback sonucuna dönüşebilir; bu catch içinde log yok. | Fallback bilinçli tasarım. Her fallback yanlış veya durum kaybı var denmiyor. |
| E02 / Düşük | `api/main.py:3088–3096` | Level-up refusal kaydı hataları yalnız durable=False oluyor, log yok. Benzer play-turn yollarında log var (1314–1320,1376–1384,1397–1405). | not_applied kaldırılıyor; sahte kalıcılık başarısı iddiası yapılmıyor. Sorun tanılama tutarsızlığı. |
| E03 / Düşük | `class_progression/fighter.py:115–117`; `monk.py:137–139` | Her exception runtime restore sonrası genel resulting_state_invalid sonucuna dönüşüyor. Beklenen validation hatası ile programlama hatası aynılaşıyor; yerel log yok. | Rollback mevcut. Kaynak gözlemi, yeniden üretilmiş oyun hatası değil. |
| E04 / Düşük | `game.py:8385–8401` | İsteğe bağlı speech debug append bütün exception'larda sessiz dönüyor; trail dosyası oluşmayabilir. | Açıkça “never raises into a turn” tasarlanmış. Oyun durumunu bozduğu gösterilmedi. |

### Hata diye raporlanmayan savunmalar

- `main.py:2326–2328`: restore edip rethrow yapar; hata yutma değildir.
- `session_manager.py:655–678`: reconciliation için None “bilinmiyor”dur. `main.py:201–208` belirsizlikte session'ı karantinaya alır; sessiz başarı sayılmaz.
- `main.py:229–231`: undo-checkpoint hatası loglanır ve eski nokta bırakılmaz.
- `campaign_validation.py:145–146,159–160,391–394`: exception'lar güvenli public validation/storage hatalarına çevrilip yine yükseltilir.
- `game-browser.tsx:250–257,305–311`: reconciliation catch kullanıcıya uyarı verir ve yeni hamleyi bloke eder.
- `pending-action.ts:28–44`: sessionStorage hatasında memory fallback vardır; boş catch değildir. Reload kalıcılığı ayrı sınırdır.
- `game-browser.tsx:480–493`: bozuk isteğe bağlı yerel transcript cache boşaltılır; canonical campaign yolu 480'de çıkar. Kayıt kaybı iddiası kurulmadı.
- Bu kapsamda null/undefined girdiden erişilebilir canlı çökmeye kadar kanıtlanmış bir zincir kurulmadı. Denetlenmemiş uçlar için sağlamlık garantisi verilmez.

## 6. Yöntem ve kapsam sınırları

- Ana kaynaklar: sabit commit blob'ları, sınırlı satır okumaları, statik referans aramaları.
- Mimari tekrarlarda en az dokuz satırlık işlev gövdeleri `ast.dump(..., include_attributes=False)` ile karşılaştırıldı. Statik analiz betiği exit 0 ile bitti. Proje modülleri çalıştırılmadı; kaynak yazılmadı.
- AST eşitliği aynı global sabit/bağımlılık anlamını garanti etmez; tekrar adayları bu nedenle otomatik birleştirme/silme talimatı değildir.
- Yerel graphify query denendi, transport zaman aşımından kullanılabilir çıktı alınamadı. Graph güncellenmedi. Hedef commit kaynak okumasıyla devam edildi.
- Otomatik test, benchmark, browser/gerçek model ve bağımsız exploit doğrulaması yapılmadı.
- Bu rapor sistematik statik bulguları ve boşlukları verir; bütün kodun hatasızlığını veya tüm olası hataların bulunmuş olduğunu iddia etmez.

## 7. Yalnız onaya sunulan düzeltme planı

**Bu plan uygulanmadı. Kadir'in sonraki açık onayı olmadan kod, test, config, bağımlılık veya veri değiştirilmeyecek.**

| Sıra | Önerilen kapsam | Önce yazılacak/doğrulanacak test | Kabul ölçütü |
|---|---|---|---|
| 0 | Eksik güvenlik denetimini hedef commit ve yasaklı dosya sınırları korunarak tamamlamak | Scanner erişimi, gerçek hedef SHA, kapsam/hariç tutma ve rapor bütünlüğü | Doğrulanmış açıklar, reddedilmiş adaylar ve kalan boşluklar ayrı; sır değerleri rapora yok. |
| 1 | Yerel model kuyruğuna kabul sınırı/deadline; iptal ve timeout davranışı | Birden çok kampanya, bekleyen request iptali, timeout, aynı action ID tekrar; para/kayıt/undo değişmezliği | Sonsuz kilit beklemesi yok; başarısız istek belirsiz commit'i yanlış “uygulanmadı” saymıyor. |
| 2 | Kampanya cache kapasite/TTL politikası | Aktif tur, pending action, undo ve yeniden resume sırasında eviction | Bellek sınırı ölçülür; aktif iş ve kayıt bütünlüğü korunur. |
| 3 | Geçmiş sayfalama/windowing ve cold-resume tekrar okuması | Uzun geçmiş, revision yarışı, receipt replay, eski/yeni transcript sayfası, undo | Tam kayıt korunur; aynı tarihçe doğru sırada görünür; yük/RAM ölçümü iyileşir. |
| 4 | Classifier ve refusal tanılamasını netleştirmek | Provider outage, malformed JSON, beklenmeyen programlama exception'ı, DB refusal-save hatası | Beklenen fallback ile iç hata ayırt edilir; loglarda sır ve ham özel veri yok; fail-safe sözleşme aynı. |
| 5 | Transaction tekrarını küçük aşamalarla azaltmayı değerlendirmek | Species, prepare, play, stale revision, commit acknowledgement kaybı, rollback, replay | Her endpoint'in mevcut güvenlik sözleşmesi aynen korunur. Farklı semantiği tek kalıba zorlamamak. |
| 6 | Büyük modül/bileşenleri sorumluluk sınırlarında ayırmayı değerlendirmek | Mevcut davranış characterization testleri; UI route/undo/recovery; session isolation | Yalnız taşıma/ayırma, istemsiz davranış farkı yok. Her küçük adım bağımsız doğrulanır. |
| 7 | Yüksek güvenli ölü kod ve küçük tekrar temizliği | JSON/dinamik/test/betik referanslarının son kez aranması; ilgili import/type/unit kontrolleri | Silinecek öğe için erişimsizlik kanıtı güncel; kullanılmayan sanılan dinamik yollar bozulmuyor. |
| 8 | Usage log okumasını artımlı hale getirme ve koşullu carousel cleanup | Tarih dönümü, eşzamanlı read/write, bozuk satır; listener add/remove ve unmount sayımı | Muhasebe kaydı kaybolmaz; health tam tarihsel taramaya bağlı kalmaz; dinleyici dengesi sağlanır. |

Her uygulama öncesinde çalışma ağacı/sürüm yeniden doğrulanmalı. Yeni iş için salt-okunur rapor talebinden yazma, test harcaması, push/merge veya yayın yetkisi türetilmemelidir.
