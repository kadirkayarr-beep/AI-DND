Tarama aracı çalışmadı: Deep Scan cannot safely start a read-only worker: the parent must provide a managed filesystem permission profile.

# AI-DND — araç hatası ve ayrı elle güvenlik incelemesi

- Tarih: 17 Kasım 2026 (Europe/Istanbul).
- Kod klasörü: `C:\Users\Kadir\Desktop\AI-DND-oynayis`.
- Hedef sürüm: `9f3fe9fac532149683e4dd181f7ba5422f7a8523` (`9f3fe9fa`).
- Başlangıçta `git -C C:\Users\Kadir\Desktop\AI-DND-oynayis rev-parse HEAD` çalıştırıldı; sonuç hedef sürümle tam eşleşti.
- Kaynak okumalarının tamamında `git show 9f3fe9fac532149683e4dd181f7ba5422f7a8523:<yol>` kullanıldı. Çalışma ağacındaki değiştirilmiş veya takip edilmeyen dosyalar incelenmedi. Aşağıdaki bütün kaynak dosyası/satır atıfları bu commit'e aittir.
- Rapor: `C:\Users\Kadir\Desktop\AI-DND-b01-isolated\CODEX_GUVENLIK_TARAMASI_20261117.md`.
- Ara dosyalar: `C:\Users\Kadir\Desktop\AI-DND-b01-isolated\codex-guvenlik-20261117\`.

## 1. Codex Security Deep Scan durumu

`codex-security:deep-security-scan` becerisiyle koordinatör çağrıldı. Araç keşif/inceleme çalışanlarını başlatmadan yukarıdaki hatayı döndürdü. Başarılı bir Deep Scan, tamamlanmış bağımsız Standard tarama veya mühürlenmiş Codex Security sonuç paketi yoktur. Tamamlama çağrısı yapılmadı; bu belge eklentinin ürettiği `report.md` değildir.

Hata, ana sohbetin eklentiye yönetilen dosya sistemi izin profili sağlamamasıyla ilgilidir. Görünen oturum profili `disabled/unrestricted` idi. Kullanıcının dahili kayıt alanına yazma izni vermesi, uygulamanın teknik sandbox profilini değiştirmez. Bu çalışma sırasında Codex yapılandırması veya Windows izinleri değiştirilmedi.

## 2. Elle kaynak incelemesi — kısmi, yalnız statik

Kullanıcının araç hatası ile elle incelemeyi ayırma talebi doğrultusunda, eklentiden bağımsız kaynak incelemesi yapıldı. Kimlik/yetki, frontend/XSS ve enjeksiyon/kayıt yüzeyleri ayrı incelendi; ana incelemede girdi sınırları, kaynak tüketimi ve adayların karşı kanıtları kontrol edildi.

**Sonuç: İncelenen veri akışlarında doğrulanmış güvenlik açığı saptanmadı. İki koşullu risk aşağıda ayrı tutuldu.** Bu sonuç bütün deponun veya çalışan oyunun güvenli olduğunu göstermez; Deep Scan'in yerini tutmaz.

Doğrulama yöntemi, sabit commit'te HTTP girdisi → doğrulama/kimlik kontrolü → hassas işlem zincirinin kaynak düzeyinde izlenmesidir. Kodun veya testlerin varlığı, başarılı dinamik test kanıtı sayılmadı. `api/main.py` yalnız AST olarak ayrıştırılarak 52 route dekoratörü / 30 handler işlevi envantere alındı; bu sayılar her handler'ın tüm dallarının incelendiği anlamına gelmez.

Uygulama import edilmedi, çalıştırılmadı; ürün testi, PoC, fuzzing, tarayıcı deneyi veya canlı saldırı yapılmadı. Sunucu başlatılmadı/durdurulmadı; 8008, 8018 ve 22785 portlarına bağlantı kurulmadı. Oyun modeline/API'lerine çağrı veya ödeme yapılmadı. Kaynak dosyaları değiştirilmedi/silinmedi; checkout, reset, commit, push veya PR yapılmadı.

### 2.1. Doğrulanmış güvenlik bulguları

Bu kısmi elle incelemede raporlanabilir doğrulanmış açık: **0**. Başarıyla çalıştırılmış istismar veya dinamik güvenlik testi: **yok**. Aşağıdaki koşullu riskler bu sayıya dahil değildir.

### 2.2. Şüpheler ve koşula bağlı riskler

#### S-01 — Eski arayüzde geniş ağ ve Host kabulü

- **Konum (`9f3fe9fa`):** `artifacts/ai-dnd-web/vite.config.ts:70`, `:71`, `:78`, `:79`; başlatma komutları `artifacts/ai-dnd-web/package.json:7`, `:9`.
- **Kaynakta doğrulanan durum:** Eski arayüzün dev ve preview yapılandırmaları `host: '0.0.0.0'` ve `allowedHosts: true` kullanıyor.
- **Olası etki:** Bu paket çalıştırılır ve ağdan erişilebilirse arayüz/geliştirme kaynakları amaçlanmayan istemcilere sunulabilir. Host kontrolünün kaldırılması DNS-rebinding açısından araştırılması gereken bir yüzey oluşturur. Hassas dosya veya kampanya verisi sızıntısı gösterilmedi.
- **Önkoşul:** Eski paketin gerçekten çalıştırılması ve ağ/tarayıcı koşullarının erişime izin vermesi gerekir. Bu koşullar kontrol edilmedi.
- **Doğrulama yöntemi:** Sabit commit'teki Vite ayarları ve paket komutlarının karşılaştırılması; ana incelemede yapılandırmanın tekrar okunması. Servis veya Host denemesi yapılmadı.
- **Karşı kanıt:** `AGENTS.md:27` aktif oyun yüzeyini `artifacts/ai-dnd-experience` olarak tanımlar. Aktif yüzeyde `vite.config.ts:28-40` ve `:88-95` yerel loopback/Host allowlist kullanılır; hosted koşulu ayrıdır. Eski config'te Python API proxy'si bulunmadı; buradan Python kimlik doğrulamasını atlayan bir zincir kurulmadı.
- **Sınıflandırma:** Mevcut oynayış için doğrulanmış açık değil. Dağıtım koşulu sağlanırsa olası önem **orta**; gerçek erişilebilirlik ve etki doğrulanmadı.

#### S-02 — Kalıcı kampanya oluşturma yolunda hesap başına kaynak kotası görünmüyor

- **Konum (`9f3fe9fa`):** Giriş `ai-dnd/api/main.py:902-917`; oluşturma `ai-dnd/api/session_manager.py:190-292`, özellikle `:269-290`; kalıcı INSERT `ai-dnd/api/persistence/campaign_store.py:650-707`.
- **Kaynakta doğrulanan durum:** Başarılı her kampanya oluşturma çağrısı kalıcı kayıt üretir ve oturumu `_sessions` / `_campaign_sessions` içinde tutar. Bu incelenen yolda kampanya sayısı kotası veya otomatik tahliye görülmedi. Mevcut 16 oturum sınırı yalnız `campaign_id is None` olan geçici oturumlara uygulanır (`session_manager.py:174-188`).
- **Olası etki:** Çok sayıda başarılı kampanya oluşturulması bellek ve veritabanı kullanımını artırabilir; çok kullanıcılı dağıtımda hizmet kalitesini etkileyebilir. Kaynak tüketiminin büyüklüğü, kesinti eşiği ve gerçek hizmet reddi gösterilmedi.
- **Önkoşul:** Uzak dağıtımda geçerli kimlik/token ve kampanya oluşturma erişimi gerekir. Local-play aynı bilgisayardaki süreçleri güvenilir kabul eder. Çalışan mod, hesap politikası, ters proxy hız sınırı ve dış kota sistemi bilinmiyor.
- **Doğrulama yöntemi:** HTTP handler → session manager → parametreli SQLite INSERT ve bellek kayıt akışının statik takibi. Kampanya oluşturulmadı; disk/bellek stres testi yapılmadı.
- **Karşı kanıt:** API kimlik kapısı vardır (`main.py:590-641`); kampanya sahipliği ayrı denetlenir. Geçici oturum, kimlik önerisi kuyruğu ve tur başına model çağrısı sınırları bulunmaktadır; bu kontroller bütün sistem için sınırsız tüketim iddiasını desteklemez.
- **Sınıflandırma:** Kaynak kotasına ilişkin koşullu risk; istismar ve önem derecesi **doğrulanmadı**. Yetkisiz erişim veya mevcut canlı hizmet kesintisi bulgusu değildir.

### 2.3. İncelenen kontroller ve olumsuz adaylar

| Alan | Kaynak kanıtı (`9f3fe9fa`) | Kaynak düzeyindeki sonuç |
| --- | --- | --- |
| API kimlik doğrulama | `ai-dnd/api/main.py:590-641`; açık yollar `:3205-3216`; `ai-dnd/api/auth.py:139-170`, `:263-283` | Genel API kimlik kapısı ve eksik/yanlış yapılandırmada erişimi kapatma davranışı görüldü. |
| Clerk JWT / JWKS | `ai-dnd/api/clerk_auth.py:130-266`, `:510-553`; `ai-dnd/api/clerk_jwks.py:206-318`, `:425-441`, `:507-543`, `:592-598` | RS256, issuer, azp, zaman/sid ve bearer sınırları; anahtar URL'sini istemci token'ından almama, IP/TLS/yönlendirme kontrolleri izlendi. İmza veya key-fetch atlatması doğrulanmadı. |
| Yetkilendirme / IDOR | `ai-dnd/api/session_manager.py:131-171`, `:402-419`; `ai-dnd/api/persistence/campaign_store.py:611-622`, `:1649-1707` | Oturum/kampanya sahipliği issuer+subject ile denetleniyor; list/get/delete SQL'lerinde owner filtresi var. |
| Local-play / CSRF | `ai-dnd/api/local_play.py:109-230`; `ai-dnd/api/main.py:601-607`, `:781-795`; `ai-dnd/api/auth.py:218-239` | Loopback bind/peer, Host/Origin/fetch-site, forwarding başlıkları ve yazma marker'ı denetimleri görüldü. OIDC cookie/marker ile Clerk bearer yolları ayrıdır. |
| XSS | `artifacts/ai-dnd-experience/src/components/campaign-transcript.tsx:41`, `:46`; `src/components/ink-text.tsx:30-35` | Oyuncu/anlatı metni React metin düğümü olarak oluşturuluyor. `ui/chart.tsx:78` HTML sink'ine kullanıcı/model verisinden erişilebilir kullanım bulunmadı; tek başına açık sayılmadı. |
| İstemci token hedefi | `lib/api-client-react/src/custom-fetch.ts:104-143`, `:498-557`; `artifacts/ai-dnd-experience/src/lib/account-session.ts:42-65`, `:133-168` | Yabancı API hedefini reddetme, Authorization temizleme, korunan istekte yeni token ve redirect reddi; hesap geçişi temizliği izlendi. |
| SQL / dosya yolu | `ai-dnd/api/persistence/campaign_store.py:189-201`, `:607-608`, `:633-635`, `:683-703`; `ai-dnd/api/main.py:978-1006` | İstemci değerleri parametreli; dinamik tablo adları sabit listeye bağlı. API save/resume istemciden dosya yolu almıyor. |
| Geri yükleme | `ai-dnd/api/persistence/campaign_store.py:1709-1714`; `campaign_validation.py:141-146`, `:203-238` | JSON/şema ve RNG durum doğrulaması görüldü; bu yolda pickle/eval kullanımı bulunmadı. |
| Girdi ve kaynak sınırları | `ai-dnd/api/schemas.py:28-145`, `:1657-1673`; `ai-dnd/action_economy.py:535-549`; `ai-dnd/api/identity_suggestion.py:56-59`, `:300-367`; `ollama_adapter.py:574-575` | Alan/tür/uzunluk ve oyun hareket bütçesi kontrolleri; öneride sahip başına 4 kabul, kuyruk 8, eşzamanlı çağrı 1, saklanan iş 32; turda model çağrısı sınırı görüldü. |
| Model çıktısı ve SSRF | `ai-dnd/api/model_chain.py:306-317`, `:348-433`; `ai-dnd/api/ollama_adapter.py:382-396`; `ai-dnd/game.py:6135-6289`, `:21111-21175` | Sağlayıcı hedefleri sunucu tarafından belirleniyor; çıktı şekli ve dünya güncellemesi izin verilen alanlar/motor bayraklarıyla sınırlandırılıyor. İstemci URL'sinden SSRF veya modelden keyfi kod çalıştırma zinciri doğrulanmadı. |

Tablodaki `src/...` kısaltmaları aynı satırda belirtilen arayüz köküne; `campaign_validation.py` ve `ollama_adapter.py` kısaltmaları sırasıyla `ai-dnd/api/persistence/` ve `ai-dnd/api/` köklerine aittir. Kontrolün kodda bulunması, çalışma ortamında başarıyla sınandığı anlamına gelmez.

### 2.4. Açık olarak sayılmayan diğer gözlemler

- **Clerk logout:** `ai-dnd/api/main.py:781-795` eski OIDC cookie'sini temizler; Clerk doğrulayıcısında mevcut bearer token'ın anlık iptal edilmemesi belgelenmiş bir tasarım kısıtıdır (`clerk_auth.py:63-68`, `:130-199`). Önceden ele geçirilmiş token veya anında iptal garantisi gösterilmedi; ayrı istismar bulgusu sayılmadı. Gerçek token ömrü ve sağlayıcı revocation ayarları bilinmiyor.
- **Prompt yönergesinden sapma:** `ai-dnd/api/identity_suggestion.py:160-182` oyuncu metnini prompt'a ekler. Model çağrısı yapılmadığı ve başka kullanıcının verisine/ayrıcalıklı işleme geçiş gösterilmediği için prompt injection güvenlik açığı olarak sayılmadı. Girdi/çıktı sınırları mevcut (`:67-86`, `:150-157`); tüm dolaylı prompt yolları incelenmedi.
- **Eski güvenlik raporu:** `SECURITY_POSTURE.md` genel web güvenliği güvencesi veya güncel bulgu kanıtı olarak kullanılmadı. Oradaki iddialar bu rapora doğrulanmış açık olarak taşınmadı.

## 3. Kapsam boşlukları

1. **Deep Scan yapılmadı.** Tekrarlı bağımsız Standard taramalar, eklenti doğrulaması, birleştirmesi ve mühürlü kapsam kayıtları yoktur. Kapsam **kısmi**dir.
2. **Tam depo anlamsal incelemesi yapılmadı.** Giriş noktaları ve seçili hassas yollar incelendi. Örneğin `ai-dnd/game.py` 25.003 satırdır; yalnız ilişkili kayıt/model sınırları okundu. Bütün handler dalları, oyun mekaniği, zamanlama/paralellik ve bütün dünya güncelleme tüketicileri incelenmedi.
3. **Dinamik doğrulama yoktur.** JWT sahteleme, IDOR, CSRF, XSS, DNS-rebinding, SQL/komut enjeksiyonu, bozuk kayıt/fuzzing veya kaynak tüketimi deneyi çalıştırılmadı. Gerçek risk, erişilebilirlik ve servis etkisi ölçülmedi.
4. **Çalışan dağıtım incelenmedi.** Servis/port durumu, firewall, TLS, ters proxy, CORS/Host davranışı, Clerk dashboard, gerçek token ömrü ve ortam değişkenleri doğrulanmadı. Dosyadaki yapılandırmadan mevcut canlı servis ayarı çıkarılmadı.
5. **Hassas dosyalar dışlandı.** `.env` ve varyantları, `apikeys` dosya/dizin adlarını içeren yollar, `*.pem` ve `~/.aidnd-*-key` okunmadı. Anahtarlar, gerçek kayıtlar/veritabanları ve tarayıcı oturumları incelenmedi. Kaynak çıktı okuyucusunda olası gizli literal değerler maskelendi; bu çalışma eksiksiz sır taraması değildir.
6. **Bağımlılık/CVE denetimi yapılmadı.** React, Vite, Clerk, FastAPI, Pydantic ve diğer bağımlılıkların iç kodu veya güncel zafiyet veritabanları incelenmedi; kurulum/ağ denetimi yapılmadı.
7. **LLM davranışı sınanmadı.** Model/API çağrısı yapılmadığından prompt injection, dolaylı içerik etkisi ve sağlayıcı çıktı uyumu çalışma zamanında doğrulanmadı.
8. **Çalışma ağacı kapsam dışıdır.** Hedef commit dışındaki kirli/takipsiz dosyalar ve yalnız yerelde bulunan yapılandırma/graf dosyaları incelenmedi. Kaynağa yazacak test, graph güncellemesi veya build adımları uygulanmadı.

## 4. Kanıt ve ölçüm

- Ayrıntılı auth notu: `codex-guvenlik-20261117/manual_auth_notes.md`.
- Ayrıntılı frontend notu: `codex-guvenlik-20261117/manual_frontend_notes.md`.
- Ayrıntılı enjeksiyon/kayıt notu: `codex-guvenlik-20261117/manual_injection_notes.md`.
- Salt okunur commit okuyucusu ve çıktı maskeleyicisi: `codex-guvenlik-20261117/audit_read.py`. Bu yardımcı uygulama kodunu çalıştırmaz; `git show` çıktısını süzer. Maskeleme tek başına eksiksiz sır tespiti garantisi değildir.
- Toplam token, girdi token ve önbellekten okunan girdi token ölçümleri **mevcut değil**; sıfır veya tahmin raporlanmadı.
- Düzeltme uygulanmadı. S-01/S-02 için önerilecek doğrulama, ancak daha sonra ayrıca yetkilendirilmiş izole bir ortamda yapılabilir; bu rapor mevcut oyun servisine test izni vermez.
