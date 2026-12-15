# Güvenlik incelemesi 2 — Enjeksiyon, kayıt/dosya, model çıktısı güveni

Sürüm: 9f3fe9fac532149683e4dd181f7ba5422f7a8523 (yalnız `git show` / `git grep` ile okundu; depo klasörüne yazılmadı, sunucu/ağ/model çağrısı yok).
Yöntem notu: bazı ölçümler (regex süresi) depodan çıkardığım sabit regex metinlerini kendi geçici klasörümde, sentetik girdiyle çalıştırarak yapıldı; motor kodu çalıştırılmadı.
Çerçeve: yerel tek kişilik oyun. Oyuncunun kendi oyununu bozması açık sayılmadı. "BÜTÜNLÜK" etiketi = model çıktısının kayda geçmesiyle ilgili kalite bulgusu, güvenlik açığı değil.

Özet: 9 bulgu. Yüksek/kritik yok. SQL, dosya yolu, deserialization, anahtar sızıntısı alanları temiz.

---

## Bulgular

### G2-01 | BÜTÜNLÜK | Model "Shopkeeper" rolünde NPC önerirse 1000 bakır kese yazılıyor
- Dosya:satır: game.py:6175-6190 (dükkâncı reddi yalnız `create_shops` doluysa), game.py:4120-4158 (`validate_npc_proposal` rol süzgeci yok), game.py:4159-4220 (`create_npc_from_ai` → `give_person_purse`), equipment_economy.py:513-517 (`role == "Shopkeeper"` → 1000)
- Kaynak zinciri: model JSON `world_updates.create_npcs[].role` → `validate_world_updates` → `merge_world_updates` → `create_npc_from_ai` → `give_person_purse`
- Önkoşul: ana anlatı turunda `allow_new_npcs` açık; model rolü tam "Shopkeeper" yazar (oyuncu metniyle yönlendirilebilir: "bir dükkâncı belirir")
- Etki: sıradan NPC 5-40 bakır taşırken bu NPC 1000 bakır (10 altın) taşır; yağma/yankesicilik yolu varsa modelin ürettiği para. Sınır: konum başına en çok 6, toplam 60 NPC.
- Güven: şüphe (kod yolu doğrulandı; yağma yolunu ve modelin bu rolü gerçekten yazıp yazmadığını izlemedim)
- Karşı kanıt: `_is_shopkeeper_role` (game.py:4431) `create_shops` boş değilken devreye giriyor; istem metni ya da şema rolü kısıtlıyor olabilir (okumadım).

### G2-02 | BÜTÜNLÜK | `update_npcs` hiçbir `allow_*` bayrağına bağlı değil; var olan her NPC'nin kalıcı metni değişebilir
- Dosya:satır: game.py:6199-6218 (doğrulama), game.py:6509-6521 (`merge_world_updates`)
- Kaynak zinciri: model `world_updates.update_npcs[]` (en çok 4) → kimlik gerçek bir NPC ise `personality/appearance/backstory/relationship/knowledge` yazılır
- Önkoşul: model bu alanı doldurur; sahnede olmayan NPC'ler de hedeflenebilir (kimlik yalnız `world_state["npcs"]` içinde olmalı)
- Etki: yalnız metin (≤180-240 karakter, knowledge en çok 8 satır, kişi adı süzgeci var). Sayısal/mekanik alan yok; `relationship` yalnız istem bağlamında okunuyor (game.py:10895). Model, NPC "bilgisi" olarak kalıcı uydurma yazabilir; sonraki konuşmalarda model bunu gerçek bilgi gibi okur.
- Güven: doğrulandı (kod yolu); etki düşük
- Karşı kanıt: `is_player_world_assertion` olan turda birleştirme yapılmıyor (game.py ~14625); metin süzgeçleri var.

### G2-03 | DAYANIKLILIK | Olay önerisi kapısı (`gate.evaluate`) ProposalError dışı istisnaları yakalamıyor; saklı öneri yeniden oynatılıyor
- Dosya:satır: incidents/proposal.py:200-203 (`_tokens`: `len(set(value))` iç içe liste/sözlükte TypeError verir, ProposalError değil), incidents/proposal.py:39-47 ve :113 (≤16 KB çok derin JSON → RecursionError, `except` yalnız JSONDecodeError/ValueError), incidents/gate.py:87-100, incidents/attempts.py:214 (`evaluate` çevresinde try yok), attempts.py:~175-190 (`proposal_stored` satırı bir sonraki denemede yeniden oynatılır)
- Kaynak zinciri: model metni → `attempts.run` → `gate.evaluate` → `proposal.parse`
- Önkoşul: model şema dışı çıktı verir (üretici `format=RESPONSE_FORMAT` kullanıyor, generator.py:147-153, bu yüzden pek olası değil)
- Etki: tur `engine_error` ile geri alınır (main.py:1692-1722, anlık görüntü geri yükleniyor). Aynı tetikleyici yeniden seçilirse aynı saklı öneri aynı hatayı tekrar verebilir (kalıcı zehirli satır riski).
- Güven: şüphe (iki istisna türü kodda doğrulandı; kalıcı döngü ve tetikleyicinin yeniden seçilmesi izlenmedi)
- Karşı kanıt: şema kısıtlı üretim; geri alma çalışıyor; bozuk veri kayda geçmez.

### G2-04 | DAYANIKLILIK | `update_npcs` kimliği liste/sözlük gelirse TypeError
- Dosya:satır: game.py:6202 (`proposal.get("id") not in existing_by_id`, sözlük anahtarı araması)
- Zincir/önkoşul: model şema dışı (`id` string değil) → turda 500 `engine_error`, geri alma
- Etki: tek tur reddi. Güven: şüphe (şema `id`'yi string yazıyorsa yerel model üretemez; buluttan gelen cevap `_for_the_game` ile şemaya kırpılıyor, model_chain.py:349-400, tam okumadım)
- Karşı kanıt: main.py:1692 geri alma.

### G2-05 | YEREL DoS | 4000 karakterlik oyuncu girdisinde ikinci dereceden regex süreleri (1 sn civarı)
- Dosya:satır (ölçülen, sentetik 4000 karakter): local_dialogue.py:437 (`match`, baştaki boşluklarla ≈1.3 sn), interaction_adventure.py:921 (≈1.0 sn), pocket.py:128 (≈0.7 sn), combat_lifecycle.py:321 (≈0.6 sn), exploration.py:485/489 (≈0.5-0.6 sn), bold_acts.py:35 (≈0.6 sn), game.py:14883, front_proposal.py:358, npc_speech_boundary.py:139-309 (0.2-0.4 sn)
- Kaynak: `TurnRequest.message` (≤4000, schemas.py:283) → motor metin ayrıştırıcıları
- Önkoşul: oyuncu kasıtlı uzun, tekrarlı boşluk/kelime girer; bir turda birkaç regex üst üste biner
- Etki: tek turda birkaç saniye CPU; üstel patlama yok (1017 sabit regex literalini taradım, iç içe sınırsız niceleyici yalnız 7 yerde ve hepsi ayrık, game.py:1145/1146/1533/4108/6572/16876, clerk_jwks.py:67). Oyuncu kendi oyununu yavaşlatıyor; çoklu kullanıcı kurulumunda diğer kullanıcıların olay döngüsünü bloklar.
- Güven: doğrulandı (ölçüm), etki düşük
- Karşı kanıt: 4000 sınırı var; üstel değil.
- Kapsam notu: f-string ile kurulan ve değişkenle derlenen regexler taranmadı.

### G2-06 | SINIR | İstek gövdesi boyut sınırı yok; karakter oluşturma listeleri sınırsız
- Dosya:satır: schemas.py:1224-1250 (`race`, `species`, `background`… sınırsız `str`; `proficient_skills`, `equipment_choices`, `cantrips`, `spells`, `languages` sınırsız liste; `ability_scores: dict[str,int]`); api/main.py:590-640 (ara katman yalnız kimlik); model_chain.py:512-518 (bulut yanıtı `bytearray` ile sınırsız birikir, yalnız 240 sn süre sınırı)
- Etki: büyük gövdeyle bellek/CPU; sonradan `character_creation` katalog doğrulaması reddeder (character_creation.py:281-560)
- Güven: doğrulandı (sınır yokluğu); etki düşük, yerel
- Karşı kanıt: Pydantic `extra="forbid"`; çoğu başka alanda `max_length` var; pydantic-core iç içe derinlik sınırı var (okumadım, bilinen davranış).

### G2-07 | HARCAMA | Sunucuda sert harcama tavanı yok; tur başı 2 çağrı sınırı yalnız sayaç bağlamında işliyor
- Dosya:satır: model_chain.py:267-278 (`HaikuSpend.allows_a_call` hiçbir sınırla karşılaştırmıyor; yalnız dosya bozuksa durur; sahibi 2026-11-03'te tavanı kaldırdı, model_chain.py:44 yorumu), ollama_adapter.py:35 ve :572-575 (`calls is not None` ise sınır; sayaç bağlamı yoksa sınırsız), main.py:1583-1641, :1766 (tur yolu bağlamı kuruyor), identity_suggestion.py:56 ve :350 (sahip başına 4 öneri, bellekte; yeniden başlatmada sıfırlanır)
- Etki: bulut anahtarı etkinse betikli yerel istemci Haiku'yu tur başı 2 çağrıyla sürekli döndürebilir; aylık/günlük tavan yok, yalnız uyarı (`spend_warning`, ollama_adapter.py:410-427).
- Güven: doğrulandı (kod yolu); bu sahibin bilinçli kararı, bulgu olarak "bilgi".
- Not: bellekte "çalıştırma başına 100 çağrı koruması" yazıyor; bunu sunucu kodunda bulamadım (yalnız test aracında olabilir, doğrulamadım).
- Karşı kanıt: yerel kimlik kanıtı (LocalPlayAuthenticator, main.py:595-600) ve loopback bağlama kanıtı; tur başı 2 çağrı sınırı turn yolunda işliyor.

### G2-08 | BİLGİ | Konsol `/kaydet`/`/yükle` ve isteğe bağlı konuşma hata ayıklama günlüğü
- Dosya:satır: game.py:24845-24859 (oyuncunun yazdığı yol doğrudan `save_game`/`load_game`; CLI, API'ye bağlı değil, yol içeri aktarma/dışa aktarma rotası yok), game.py:8385-8400 ve dialogue_runtime.py:323 (`AI_DND_SPEECH_DEBUG` ayarlıysa oyuncu metni + bağlam + ham model çıktısı dosyaya eklenir)
- Etki: yerel konsol kullanıcısı kendi makinesinde istediği yola yazar (açık değil). Günlükte anahtar yok; yalnız ortam değişkeniyle açılıyor.
- Güven: doğrulandı.

### G2-09 | BÜTÜNLÜK (düşük) | Anlatıcının `item_claims` içindeki `parcel:` kalemi, oyuncu/anlatı cümlesi aramadan paketi teslim ettirebilir
- Dosya:satır: pocket.py:408-413 (`_committed` içinde `parcel:` dalı `_says_it` ve `line` kontrolünden önce döner), game.py:21289-21297 (çağıran)
- Zincir: model `item_claims[].item = "parcel:<id>"` → `settle_claim` → `dialogue_jobs.hand_over`
- Önkoşul: iş kabul edilmiş (`status == accepted`) ve konuşulan kişi paketin sahibi. Teslim gerçek iş durumuna bağlı, para/eşya uydurulmuyor.
- Etki: paket oyuncunun "ver" demesinden önce geçebilir (zamanlama). Güven: şüphe.

---

## Temiz bulunan kontroller

1. SQL: `api/persistence/campaign_store.py` içindeki bütün `execute` çağrıları AST ile tarandı. Enterpolasyon yalnız sabitler: `_OWNED_SQL`, sabit tablo/sütun tuple'ları (campaign_store.py:192, 444, 529, 1024), `update_emergence_attempt` alanları sabit `allowed` kümesiyle sınırlı (:1050-1058), `IN (?,?)` yer tutucuları. Kimlikler/değerler parametreli. Tek `executescript` sabit DDL (:300). Başka sqlite kullanan üretim modülü yok. Kampanya kimliği UUIDv4 doğrulanıyor (`_validate_campaign_id`, :607).
2. Dosya yolu: API'de kayıt adı/dışa-içe aktarma rotası yok; kampanya SQLite içinde ve UUID anahtarlı. Günlük yolları ortam değişkeninden (`AI_DND_ROUTE_LOG`, `AI_DND_SPEECH_DEBUG`), oyuncu girdisinden değil. `save_migration.py` hiçbir üretim modülünden çağrılmıyor.
3. Dosya yükleme/deserialization: `pickle`, `marshal`, `yaml.load`, `eval`, `shell=True`, `os.system` üretim kodunda yok (yalnız testlerde `yaml.load` özel Loader ile, `subprocess.Popen` liste argümanıyla). `exec(compile(...))` yalnız `ai-dnd/legacy_debug/` içinde (kullanılmıyor). `__import__`/`importlib` yalnız sabit modül adlarıyla.
4. Kayıt dosyası doğrulaması: `_validate_save_payload` (game.py:2485-2850) alan kümelerini, türleri, sınırları (görev hedefi, sayılar, listeler) denetliyor; `load_game` hata olursa önceki durumu geri yüklüyor (game.py:2953+). Kayıt yazımı geçici dosya + `os.fsync` + `replace`, `allow_nan=False`.
5. Ön okuma (front_proposal): şema kapalı (`additionalProperties: False`), her kimlik o turun `listed` listesinde aranıyor (front_proposal.py:555-632); olmayan kimlik "unclear"/None; kalıcı eylemler yalnızca `acts_now` ise; para tutarını model değil oyuncunun satırı belirliyor (`coin_in`, :479-499; belirtilmemiş tutar `UNNAMED_COIN_CP=10` ile sınırlı); negatif tutar reddi.
6. NPC konuşması (dialogue_runtime): ham cevap kesin alan kümesi, uzunluk ≤3000/1200, yer ≤2, iş ≤1 (dialogue_runtime.py:116-132); yer/iş önerisi motorda doğrulanıp kimlikler Python'da üretiliyor (:135-170, dialogue_jobs.py:464-499); ödül sabit şablondan, modelden değil.
7. Varış anlatısı (arrival_narration.py:96-170): model `world_updates`/`lore_claims` önerirse tüm cevap atılıyor; dünya hiç değişmiyor; tur çağrı bütçesi `model_calls_left` ile kontrol.
8. Olay önerisi şeması (incidents/proposal.py, gate.py): kesin alan kümesi, uzunluk/sayı sınırları, 16 KB sınırı, mekanik anahtar yasağı (özyinelemeli), zarf (envelope) izinli liste kontrolleri. (Yalnız G2-03'teki istisna türleri açık.)
9. Ana anlatı JSON'u (game.py:14520-14600): yalnızca sözlük kabul, `world_updates` beyaz listeden geçiyor ("mekanik durum burada kabul edilmez", game.py:6143), yeni NPC/yer/özellik sayıları ve metin uzunlukları sınırlı, NPC için gövde/çanta/kese Python'da türetiliyor, olay metninde para/eşya/zar kelimeleri reddi (game.py:6277-6282). `item_claims` yalnız `pocket.settle_claim` yolundan; değerli eşya yalnız sahibinin kendi yoluyla (pocket.py:423-427).
10. Anahtarlar: anahtarlar `~/.aidnd-*-key` dosyalarından okunuyor, ortamda/depoda yok; HTTP başlığıyla gidiyor (URL'de değil); `Provider.headers` `repr=False`; `httpx.Client(trust_env=False)` ve yönlendirme yok (model_chain.py:466-467); hata günlüğü yalnız sağlayıcı adı + `type(error).__name__`/sabit neden (model_chain.py:546-556); yanıt hatası `_Skipped` sabit neden; istemciye giden hata `engine_error` genel mesaj (main.py:1722); sağlayıcıya giden istemden Ollama ana makinesi/belirteç maskeleniyor (`redact_sensitive_values`, model_chain.py:91-102). `route-log.jsonl` yalnız tur no, rota adı, bayraklar, kontrol adları (front_proposal.py:684-714) ve token sayıları; oyuncu sözü yok. İstemde/depoda anahtar deseni (`sk-`, `AIza`) taramasında gerçek değer görmedim.
11. Tur başına model çağrısı sınırı: `MAX_MODEL_CALLS_PER_TURN = 2`, tur yolunda sayaç bağlamı kurulu (main.py:1583-1641) ve tur sonunda aşım kontrolü (main.py:1766); model çağrısı yapan dalların hepsi `game.ollama` bağdaştırıcısından geçiyor. Kimlik önerisi servisi kendi kuyruğu/bütçesiyle sınırlı (identity_suggestion.py:56-60, 252-285).
12. Regex: üstel/iç içe sınırsız niceleyici yok (bkz. G2-05); `TurnRequest.message` ≤4000, `extra="forbid"`, eylem kimliği UUIDv4, `target_id` ≤128; ekonomik tutarlar `strict int` ve ≤999 999 999 (schemas.py:166-190); büyü listesi ≤32×64 (schemas.py:833+).
13. Çok oturumlu bellek: geçici oturum sayısı sahip başına 16 (session_manager.py:74), makbuz/ret sayıları sınırlı (:70, :75).

## Kapsam boşlukları (okumadım / doğrulamadım)

- game.py (25 000 satır) tamamı okunmadı; yalnız model-JSON ayrıştırma, `validate_world_updates`/`merge_world_updates`, NPC üretimi, kayıt doğrulaması ve ilgili çağıranlar izlendi.
- f-string ile ya da değişkenle derlenen regexler (ör. `re.escape(...)` ile kurulanlar) taranmadı; yalnız sabit regex literalleri.
- `npc_speech_boundary.py`, `local_dialogue.py`, `grounded_action.py` içindeki model çıktısı süzgeçleri ve `_for_the_game` şema kırpması (model_chain.py:349-400) tam okunmadı.
- `adventure/` (play.py, director) ve `incidents/commit.py`, `props.py`, `npcs.py` (modelin öneri verdiği olay yaratımının kayda geçişi) okunmadı; yalnız `dialogue_jobs.prepare` okundu.
- G2-01'de yağma/yankesicilik yolunun kese parasını gerçekten verip vermediği izlenmedi.
- G2-03'te aynı tetikleyicinin zehirli satırla yeniden seçilip seçilmediği izlenmedi.
- Kimlik doğrulama (Clerk/OIDC/JWKS), SSRF (`clerk_jwks.py`), sahiplik izolasyonu ve ön yüz (`artifacts/`) başka alan.
- İsteğe bağlı `usage_ledger.py` dosya kilidi, `lore_authority/pack_loader.py`, `freeze_admission.py` okunmadı.
- Hiçbir şey çalıştırılmadı (testler dahil); davranış iddiaları kod okumasına dayanıyor, regex süreleri hariç.
