# Elle statik inceleme — enjeksiyon, kayıt ve model çıktısı sınırları

Bu not Codex Security / Deep Scan sonucu değildir. İnceleme kısmidir; uygulama çalıştırılmamıştır.

Hedef: `9f3fe9fac532149683e4dd181f7ba5422f7a8523` (`9f3fe9fa`). Kaynaklar yalnız `git show <tam-commit>:<yol>` kullanan `audit_read.py` üzerinden okundu. Yasaklanan dosya kalıpları içerik okunmadan elendi. Ağ, model/API, canlı servis, ürün testi, import, build, kurulum veya kaynak değişikliği yapılmadı.

## Doğrulanmış güvenlik açığı

Bu dar incelemede saldırgan girdisinden SQL/komut çalıştırma, keyfi dosya yolu veya SSRF hedefine ulaşan doğrulanmış bir güvenlik açığı saptanmadı. Bu ifade bütün deponun güvenli olduğu anlamına gelmez.

## Kaynakta doğrulanan kontroller

- **SQL parametreleme:** `ai-dnd/api/persistence/campaign_store.py:189-194` içindeki dinamik tablo seçimi iki sabit tabloyla sınırlı; `campaign_id` ve `action_id` `?` yer tutucularına bağlanıyor. `:199-201` sahiplik SQL parçası sabit. `:633-635`, `:683-703`, `:1633-1635`, `:1653-1660`, `:1687-1689`, `:1702-1704` sorgularında istemci/kimlik değerleri parametreli. `:607-608` kampanya kimliğini UUID4 doğrulamasına sokuyor. Doğrulama: sorgu yapısı, argüman kaynağı ve sabit tablo/kolon listelerinin statik takibi; veritabanı açılmadı.
- **API kayıt yolu:** `ai-dnd/api/main.py:902-917` kampanya oluştururken yalnız doğrulanmış ad, karakter, başlangıç ve ölüm modu geçiriyor; `:978-982` resume ve `:1004-1006` save yalnız kampanya kimliği alıyor. `ai-dnd/api/schemas.py:1657-1663` fazladan alanları reddediyor. `ai-dnd/api/session_manager.py:484-487` sunucunun depodan okuduğu kampanyayı yüklüyor. HTTP kaynaklı keyfi dosya-yolu girdisi bu akışta bulunmadı.
- **JSON tabanlı geri yükleme:** `ai-dnd/api/persistence/campaign_store.py:1709-1714` JSON decode ve format doğrulaması yapıyor. `ai-dnd/api/persistence/campaign_validation.py:203-238` beklenen alanları, formatı, sürümü, dünya durumunu ve RNG durumunu doğruluyor. `:141-146` RNG durumu JSON/list-to-tuple ve `random.Random().setstate` kullanıyor; pickle veya eval yolu bulunmadı. Doğrulama: statik kaynak izlemesi; bozuk kayıt verilerek ürün testi yapılmadı.
- **CLI kaydet/yükle ayrımı:** `ai-dnd/game.py:2854-2868` dosya yoluna yazan `save_game` işlevi mevcut. Çağrılar `:24848-24856` yerel etkileşimli CLI komut yolunda; API save/resume akışının bu yolu kullandığına dair bağlantı bulunmadı. Bu nedenle tek başına HTTP path traversal bulgusu değildir.
- **Dış model adresleri:** `ai-dnd/api/model_chain.py:306-317` bulut sağlayıcı URL'lerini sabit oluşturuyor. `:467-468` ortam proxy/netrc kullanımını kapatıyor, yönlendirmeler varsayılan olarak izlenmiyor; `:510-518` istek sağlayıcı URL'sine gidiyor. `ai-dnd/api/ollama_adapter.py:382-396` yerel model host/token değerlerini yalnız sunucu ortamından alıyor. İstemci URL'siyle SSRF yolu bu yüzeyde doğrulanmadı. Ortam değerleri, anahtar dosyaları ve canlı yapılandırma okunmadı.
- **Model çıktısının şekli:** `ai-dnd/api/model_chain.py:348-400` şema türlerini, enum/sabitleri, min/max değerleri, alanları ve dizi/metin sınırlarını işler; `:404-433` JSON olmayan/uyumsuz yanıtı reddeder.
- **Modelin dünya yazma yetkisi:** `ai-dnd/game.py:6135-6289` whitelist ile izin verilen alanları üretir; sayısal mekanik durum keyfi birleştirilmez. Yeni yer/NPC/dükkan/özellik önerileri sunucu bayrakları ve sınırlarla kabul edilir. `:21111-21114` ile `:21157-21175` motorun `resolved_turn.allow_*` bayrakları üzerinden doğrulama/merge çağrıları yapar. Bunlar prompt yönergelerinden ayrı gerçek kod kontrolleridir; tüm oyun-mekaniği baypasları tüketici bazında incelenmedi.

## Şüphe / doğrulanmamış alan

**S-PI: Kimlik önerisi prompt'unda oyuncu metni talimat metnine doğrudan ekleniyor.**

- Konum: `ai-dnd/api/identity_suggestion.py:160-182`, özellikle `:172-181`.
- Girdi/akış: `current_text` ve izin verilen bağlam alanlarının metni prompt satırlarına birleştiriliyor.
- Olası etki: modelin yalnız istenen karakter alanını yazma yönergesinden sapması. Başka kullanıcı verisine erişim, kod çalıştırma, ek model aracı çağırma veya yetkisiz mekanik durum değişikliği doğrulanmadı.
- Karşı kanıt: giriş metinleri ve bağlam sayısı şema sınırları taşıyor (`:67-86`); çıktı `_clean` ile alan uzunluğuna kesiliyor (`:150-157`). Dünya yazımı ayrı motor kontrollerine bağlı. Bu yüzden **doğrulanmış güvenlik açığı veya önem derecesi verilmiş bulgu olarak raporlanmamalı**.
- Doğrulama yöntemi: kaynak veri akışı; model çağrısı/deney yapılmadı. Kanıt boşluğu: gerçek prompt-bypass ve güvenlik sınırı aşımı gösterilmedi.

## Kapsam boşlukları

- Tam depo denetimi yapılmadı; `game.py` 25.003 satırdır ve yalnız ilişkili kayıt/model sınırları incelendi. Diğer oyun alanları, tüm dünya güncelleme tüketicileri ve tüm model prompt'ları eksiksiz incelenmedi.
- Çalışan ortam, sır dosyaları, gerçek kayıt/veritabanları, reverse proxy, upstream model davranışı ve internet erişimi incelenmedi.
- Ürün testleri, fuzzing, uygulama importu, HTTP istekleri, model çağrıları veya saldırı denemeleri yapılmadı.
- Komut çalıştırma/deserialization pattern araması geliştirme/legacy yardımcılarında sonuçlar verdi; bunların API'den erişilebilir olduğuna dair bağlantı kurulmadı. Tarihsel yardımcılar üretim RCE bulgusu olarak sayılmadı.
- İncelenen bölüm dosyaları: `AGENTS.md`, `CLAUDE.md`, `SECURITY_POSTURE.md`; `ai-dnd/api/main.py`, `schemas.py`, `session_manager.py`, `model_chain.py`, `ollama_adapter.py`, `identity_suggestion.py`, `persistence/campaign_store.py`, `persistence/campaign_serializer.py`, `persistence/campaign_validation.py`; `ai-dnd/game.py` ilgili kayıt/model önerisi bölümleri. Dosyaların çoğu hedefli bölümlerle incelenmiştir.
- Token toplam/girdi/önbellek-girdi ölçümleri bu elle alt inceleme için mevcut değildir.
