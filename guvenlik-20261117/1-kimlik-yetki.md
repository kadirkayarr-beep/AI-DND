# 1. Kimlik, yetki, ağ yüzeyi, kaynak tüketimi (sürüm 9f3fe9fa)

Yöntem: yalnız `git show 9f3fe9fa:<yol>` ile okundu; çalıştırma, ağ isteği yok. Yol önekleri `ai-dnd/api/` = A/, `artifacts/` = X/. Codex notu (S-01, S-02) kanıt sayılmadı, kaynaktan yeniden kontrol edildi.

Özet: 8 bulgu. Kritik/yüksek yok. Kimlik kapısı, sahiplik ve yerel oyun modu sağlam. Kalanlar düşük ve bilgi düzeyi.

## Bulgular

### G1-01 | ai-dnd-web Vite sunucusu tüm arayüzlere açık, her Host kabul | Düşük
- Dosya: X/ai-dnd-web/vite.config.ts:67-80 (`host: '0.0.0.0'`, `allowedHosts: true`, preview'da aynı); X/ai-dnd-web/package.json:7,9 (`dev`/`serve` betiklerinde ayrıca `--host 0.0.0.0`).
- Zincir: LAN/DNS-rebinding istemcisi → Vite dev sunucusu (Host denetimi kapalı, fs.strict açık) → kaynak/`@assets` dosyaları okunur.
- Önkoşul: birinin bu paketi yerelde (`pnpm --filter @workspace/ai-dnd-web dev`, PORT ve BASE_PATH ile) çalıştırması veya Replit'te yayınlanması.
- Etki: yalnız kaynak kodu ve `attached_assets` okunur. Bu paketin API proxy'si YOK (config'de `proxy` bloğu yok); sır dosyası yok (ağaçta `.env`/`*.pem`/`*.key` yok, .gitignore kapatıyor; Vite varsayılan `fs.deny` `.env`'i de engeller). API'ye erişim vermez; API kendi kimlik kapısıyla korunur.
- Güven: kod doğrulandı; erişilebilirlik şüphe.
- Karşı kanıt: `start_local.ps1` yalnız `@workspace/ai-dnd-experience` başlatır (satır ~128); CI'da (`.github/workflows/ai-dnd-ci.yml`) ai-dnd-web yok; kökte betik yok. Tek çalıştırıcı: X/ai-dnd-web/.replit-artifact/artifact.toml (Replit "web" servisi, port 23540, .replit'te dış porta 3001 eşlenmiş). Yani "ölü" değil ama yerelde başlatılmıyor; Replit'te canlı olabilir. Deneyim paketi (X/ai-dnd-experience/vite.config.ts:28-40, test `tests/vite-exposure.test.mjs`) aynı sorunu çözmüş: yerelde 127.0.0.1, adlandırılmış allowedHosts. ai-dnd-web'e aynı sertleştirme taşınmamış.
- Öneri (karar sahibinde): paket kullanılmıyorsa sil; kullanılıyorsa deneyim paketindeki listeyi taşı.

### G1-02 | Kampanya oluşturmada kullanıcı başına kota yok | Düşük (hosted), yerel oyunda yok sayılır
- Dosya: A/main.py:902-946 (`create_campaign`); A/session_manager.py:190-292 (`create_campaign`, satır 289-290 `_sessions`/`_campaign_sessions` eklenir); A/persistence/campaign_store.py:649+ (`create_campaign`).
- Zincir: `POST /api/campaigns` (kimlik doğrulanmış) → `CampaignCreateRequest` (ad ≤100) → yeni oyun oturumu + `campaigns` satırı (SQLite) + bellekte `ManagedSession`.
- Önkoşul: geçerli bir Clerk token'ı (hosted) ya da yerel sahip. Saldırgan kendi hesabıyla yapar; başkasına zarar vermez, paylaşılan disk/bellek tükenir.
- Etki: sınırsız döngüyle SQLite büyür ve bellek şişer. Geçici oturumlarda (`create`) tahliye var: sahip başına 16 (session_manager.py:74, 174-188). Kampanya oturumlarında tahliye YOK (yalnız silme ve `get` içinde kaydı silinmişse düşürme: satır 402-419).
- Güven: doğrulandı (kod okuma). Boyut etkisi ölçülmedi.
- Karşı kanıt: tek kullanıcılı yerel oyunda gerçekçi değil; hosted'de kimlik şart. Hosted'in gerçekten çok kullanıcılı açılıp açılmayacağı kaynaktan belli değil (aşağıda kapsam boşlukları).

### G1-03 | İstek gövdesi boyut sınırı yok; karakter oluşturma listeleri sınırsız | Düşük (şüphe)
- Dosya: A/schemas.py:1224-1260 (`CharacterCreateInput`: `ability_scores`, `proficient_skills`, `equipment_choices`, `spells`, `languages` vb. `max_length` yok); A/main.py: ara katman `Content-Length` bakmıyor; uvicorn başlatma satırlarında (.replit:29, artifact.toml:36-42, start_local.ps1) `--limit-*` yok.
- Zincir: kimlik doğrulanmış `POST /api/campaigns` → gövde tamamen okunup Pydantic'e → liste elemanları sonra oyun kuralı doğrulayıcılarına.
- Etki: büyük gövdeyle bellek/CPU. Metin alanları sınırlı (ad 40, geçmiş 2000, tur mesajı 4000: schemas.py:283). Hosted önünde Replit proxy'sinin kendi sınırı olabilir (doğrulamadım).
- Güven: şüphe: sonraki doğrulayıcıların uzun listeyi erken reddedip reddetmediğini incelemedim.

### G1-04 | Hosted'de `/docs`, `/redoc`, `/openapi.json` kimliksiz; sağlık yanıtı model zincirini ve PID'i veriyor | Düşük / bilgi
- Dosya: A/main.py:596 (`if not path.startswith("/api") ... return await call_next`), FastAPI(...) satır 575-579 `docs_url`/`openapi_url` kapatılmamış (yalnız test fikstürlerinde kapatılıyor: tests/c06_early_external_fixture_runtime.py:495); A/main.py:770-779 (`/api/health`: `model`, `model_chain`, `spend_warning`; başlık `X-AI-DND-Instance` = `os.getpid()`), `_PUBLIC_API_PATHS` satır 3205.
- Zincir: kimliksiz GET → şema/uç nokta listesi ve model/harcama bilgisi.
- Etki: bilgi sızıntısı (rota listesi zaten açık kaynak; model adları, harcama uyarısı, PID). Yazma/okuma yetkisi vermez.
- Güven: kod doğrulandı. Karşı kanıt: artifact.toml servis yolları (`/api/game`, `/api/health`, ... satır 32) `/docs`'u içermiyor; Replit router'ı onu dışarı yönlendirmeyebilir (doğrulamadım). Yerel oyunda her yol zaten loopback kanıtı istiyor (main.py:595-600).

### G1-05 | Oran sınırı yok; GET kampanya ayrıntısı her çağrıda tam oturum kuruyor | Düşük (şüphe)
- Dosya: A/session_manager.py:449-462 (`get_campaign_detail`: `self._session_factory()` + `restore_stored_campaign` her GET'te); A/main.py:948-960; tur uç noktası A/main.py:1252-1260 (senkron `def`, model çağrısı).
- Zincir: kimlik doğrulanmış kullanıcı → çok sayıda eşzamanlı GET/turn → iş parçacığı havuzu (senkron uç noktalar) ve model çağrısı tüketimi.
- Etki: kendi hesabıyla hizmet yavaşlatma. Model harcaması: tur başına çağrı üst sınırı var (`MAX_MODEL_CALLS_PER_TURN`, main.py:73, 1766) ve Haiku günlük sayacı kapı (usage_ledger.py:4-5 başlık yorumu); istek hızı sınırı bulamadım. Kimlik doğrulama `asyncio.to_thread` ile ayrı havuzda (main.py:611), yani doğrulama senkron uç noktalarca aç bırakılmaz (çıkarım, test etmedim).
- Güven: şüphe (yük testi yok).

### G1-06 | Clerk token ömrü üst sınırı 24 saat; sunucu tarafı iptal yok | Bilgi
- Dosya: A/clerk_auth.py:72 (`MAX_TOKEN_LIFETIME_SECONDS = 24*60*60`), 241-246; A/main.py:784-785 (yorum: Clerk token'ı çıkışta iptal edilmez).
- Etki: çalınan bir bearer token `exp`'e kadar geçerli. Clerk varsayılan oturum token'ı kısa ömürlü (benim bilgim; bu repoda doğrulamadım); 24 saat yalnız yapılandırma kötü olursa gevşek.
- Güven: doğrulandı (kod); tehlikesi yapılandırmaya bağlı.

### G1-07 | Kimlik önerisi kuyruğu sunucu genelinde paylaşılıyor | Bilgi (şüphe)
- Dosya: A/identity_suggestion.py:57-59 (`MAX_QUEUE = 8`, `MAX_IN_FLIGHT = 1`, `MAX_STORED = 32`), 273 (`_jobs` anahtarı (sahip, id)), 345-350 (genel dolu/bütçe kontrolü).
- Etki: bir kullanıcı kuyruğu doldurursa diğerleri `kuyruk dolu` alabilir. Sahiplik ayrımı doğru: iş anahtarı sahibi içeriyor (satır 273, 297, 328) → başkasının işi okunamaz.
- Güven: şüphe (kuyruk sayacının sahibe göre mi genel mi olduğunu satır satır doğrulamadım).

### G1-08 | Yerel oyun modu: başlıksız yerel süreç/ham TCP yönlendirici kabul | Bilgi (kabul edilmiş risk)
- Dosya: A/local_play.py:10-18 (tehdit modeli yorumu), 116-139.
- Etki: aynı makinedeki başka program loopback'e ulaşıp sahip gibi davranabilir. Belgelenmiş, tasarım gereği; makine güvenilir varsayılıyor.

## İncelenen ve temiz bulunan kontroller

- **Kimlik kapısı, rota başına:** A/main.py:590-641 ara katmanı `/api` altındaki her yolu doğruluyor; muaf liste yalnız `_PUBLIC_API_PATHS` (main.py:3205): health ×2, character-options ×2, character-creation-catalog ×2, campaign-start-options ×2, logout ×2 (statik, kullanıcı verisi yok; logout yazma işaretini ister, main.py:786). 52 dekoratörün tamamı `/api/...`; `/api` dışı rota yok. Oturum rotalarının hepsi `get_record` → `manager.get` (main.py:667-675; kod taramasıyla 20 işleyicinin hepsi doğrudan ya da `_quest_command`/uyumluluk sarmalayıcısıyla geçiyor).
- **IDOR / sahiplik:** `SessionManager.get` sahibi (issuer, subject) karşılaştırıyor (session_manager.py:146-150, 402-419); oturum kimliği uuid4. Depo katmanında her sorgu `_OWNED_SQL` ya da `_owned_connection` ile sahip filtreli (campaign_store.py:199-200, 1234-1255, 1649-1703 ve diğerleri). Başkasının kampanyası "bulunamadı" (404) döner, varlık ayrımı sızmaz. `resume`/`delete`/`save`/`get` hepsi sahip geçiriyor.
- **Clerk (hosted):** yalnız `Authorization: Bearer`, tek başlık, ASCII, ≤8192; RS256 sabit, `jku/jwk/x5u/x5c/crit` yasak, `kid` zorunlu; `iss`, `azp` (izinli liste), `aud`, `exp/iat/nbf`, `sid`, `sts` denetleniyor; eski çerez ve kimlik başlıkları reddediliyor (clerk_auth.py:130-266, 510-553). JWKS adresi yapılandırmadan türetiliyor, yalnız küresel IP'ye sabitlenmiş HTTPS (clerk_jwks.py:293-318). Bearer-only olduğu için CSRF yok. Sır ortam değişkenleri reddediliyor (clerk_auth.py:390+, 453).
- **Zaman sabit karşılaştırma:** OIDC iskeletinde `hmac.compare_digest` (auth.py:199); Clerk RSA imzası kütüphanede. Başka paylaşılan sır karşılaştırması bulunmadı. OIDC çerez modu iskelet ("BLOCKED", auth.py:21) ve yazmalarda istek işareti istiyor (main.py:602-606).
- **Varsayılan kapalı:** `AI_DND_AUTH_MODE` yok/bilinmiyor/eksik yapılandırma → `FailClosedAuthenticator` (auth.py:139-170). `uvicorn api.main:app` ile `AUTH_MODE=local` ayarlanırsa dinleme adresi yok → kapalı (local_play.py:142-152). Modül düzeyi `app` yerel oyunda `AI_DND_DISABLE_DEFAULT_APP` ile devre dışı (main.py:3219).
- **Yerel oyun (LocalPlay):** yalnız 127.0.0.1/::1 bağlanır; bağlandıktan sonra OS'un bildirdiği adres doğrulanır, Windows'ta `SO_EXCLUSIVEADDRUSE` (local_play.py:155-172); her istekte eş adresi loopback, `Host` tam bir loopback adı, yönlendirme başlıkları yok, `Origin` yoksa/loopback http, `Sec-Fetch-Site` yalnız same-origin/none, yazmada işaret başlığı (116-139). Hosted/üretim işaretleri (REPL_ID, REPLIT_*, NODE_ENV=production, Clerk üretim) modu reddeder (65-71). `proxy_headers=False` (192-200). start_local.ps1 API'yi `--host 127.0.0.1` ile başlatıyor.
- **CORS:** `CORSMiddleware` yok (tüm api/ ağacında arandı) → tarayıcı çapraz-köken okuyamaz; yerel oyun ayrıca Origin'i denetliyor.
- **Vite proxy / dev sunucu (experience):** yerelde `127.0.0.1`, Replit'te 0.0.0.0 ama `allowedHosts` adlandırılmış liste; yerel oyunda yalnız localhost/127.0.0.1 (X/ai-dnd-experience/vite.config.ts:28-40, 88-120). `/api` proxy'si `cookie` başlığını siliyor, Replit kimliğini taşımıyor; test: tests/vite-exposure.test.mjs. Yerel oyun eklentisi derleme/önizlemede kendini reddediyor (local-play-vite.ts:16-35).
- **İstemci tarafı token:** her istekte `getToken()` ile alınıyor, depolanmıyor; `custom-fetch.ts:500` başlığı sıfırlayıp yalnız onaylı hedefe ekliyor, yabancı API hedefini reddediyor.
- **Hata yanıtı sızıntısı:** 422 gövdesi gönderilen değeri yansıtmıyor (main.py:643-658); kampanya hataları sabit Türkçe iletiye çevriliyor, depolama hatası SQLite ayrıntısı vermiyor (main.py:677-721). Kimlik reddinde günlük yalnız kategori yazıyor (main.py:619-627); yanıt sabit. `str(error)` kullanılan yerler (main.py:681, 935, 1146, 2286...) oyun alanı iletileri; iç yol/iz gözlenmedi.
- **Geçici oturum bellek tahliyesi:** sahip başına 16, devam eden turdakiler atlanır (session_manager.py:74, 174-188); makbuz sayısı sınırlı (70-75).
- **Kimlik önerisi:** sahibe bağlı, kuyruk/depo/bütçe sınırlı (identity_suggestion.py:57-59, 345-350).

## Kapsam boşlukları

- Hosted'in gerçekten çok kullanıcılı açılıp açılmayacağı ve hangi ortam değişkenleriyle (AI_DND_CLERK_*) çalıştırıldığı depoda yok (Replit sırları dışarıda); bu yüzden hosted bulguları koşullu.
- Replit router'ının hangi yolları dışarı verdiği, platform düzeyi gövde/oran sınırı: doğrulanamadı.
- `session_manager.py` 530-932 ve `main.py` tur/undo/vb. işleyici gövdeleri satır satır okunmadı; yalnız `get_record` çağrısı varlığı kontrol edildi. `campaign_store.py` yazma yolları (save_campaign 717-1005) sahip filtresi için örneklendi, tam okunmadı.
- `clerk_jwks.py` taşıma katmanı (DNS sabitleme, yönlendirme, boyut) yalnız üst fonksiyonlarıyla gözden geçirildi.
- Bağımlılık sürümleri (Vite ^7.3.2, FastAPI, PyJWT) için kilit dosyası/CVE taraması yapılmadı.
- Yük/oran testi yapılmadı (G1-03, G1-05 şüphe).
- Model/sağlayıcı anahtar yönetimi (Ollama/Gemini/Haiku adaptörleri) bu alanın dışında bırakıldı.
