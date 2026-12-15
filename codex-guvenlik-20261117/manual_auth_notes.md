# Elle statik inceleme notları: kimlik, yetki ve oturum

Bu çalışma bir Codex Security Deep/Standard taraması değildir. Kaynaklar yalnız `audit_read.py` aracılığıyla `9f3fe9fac532149683e4dd181f7ba5422f7a8523` commit'inden okunmuştur. Uygulama import edilmemiş, test veya PoC çalıştırılmamış, servis/port/ağ/model/API/ödeme işlemi yapılmamıştır. Yasaklanan sır dosyaları okunmamıştır. Yöntem, HTTP girişinden doğrulayıcıya ve sahiplik denetimine kaynak-kod veri akışı izlemesidir.

## Sonuç

İncelenen AUTH/AUTHZ yüzeylerinde raporlanabilir, doğrulanmış kimlik doğrulama veya sahiplik atlatması tespit edilmedi. Bu, tüm deponun veya çalışan servisin güvenli olduğu anlamına gelmez. Bulgusuzluk yalnız aşağıdaki kısmi statik kapsama ilişkindir.

## Kaynakta doğrulanan kontroller ve karşı kanıtlar

| Yüzey | Kaynak kanıtı | Sonuç |
| --- | --- | --- |
| HTTP auth kapısı | `ai-dnd/api/main.py:590-641`, açık yollar `3205-3216` | Local modda her yol; diğer modlarda `/api` yolları açık health/katalog/logout listesi dışında doğrulanıyor. Principal istek bağlamına bağlanıp finally ile sıfırlanıyor. |
| Eksik veya yanlış auth ayarı | `ai-dnd/api/auth.py:139-170`, `263-283` | Bilinmeyen mod ve eksik doğrulayıcı erişimi kapatıyor. İstemcinin kimlik başlığı/gövdesi doğrudan principal yapmıyor. |
| Clerk bearer ayrıştırma | `ai-dnd/api/clerk_auth.py:510-553` | Tek Authorization, Bearer biçimi, 8192 karakter sınırı; eski session cookie ve istemci kimlik başlıkları reddediliyor. |
| Clerk JWT doğrulama | `ai-dnd/api/clerk_auth.py:130-219`, `222-266` | Yalnız RS256; sunucuda tanımlı anahtar ve issuer; azp allowlist; sid; tam sayı exp/iat/nbf, süre ve saat kontrolleri. Token'ın jku/jwk/x5u/x5c/crit alanları anahtar seçtiremiyor. İmzayı atlayan yol bulunmadı. |
| JWKS sınırı | `ai-dnd/api/clerk_jwks.py:206-290`, `299-318`, `425-441`, `507-543`, `592-598` | URL token'dan değil yapılandırılmış issuer'dan; tüm DNS yanıtları global IP olmalı; seçilen IP'ye bağlantı ve hostname ile TLS doğrulaması; yönlendirme reddi; tek uçuş, TTL, cevap/anahtar/boyut sınırları. Koddan key-fetch SSRF atlatması çıkarılamadı. |
| Geçici oyun oturumu sahipliği | `ai-dnd/api/session_manager.py:131-171`, `402-419` | UUID4 session id; kayıt issuer+subject ile mühürleniyor. `get` aynı çift eşleşmedikçe aynı UnknownSessionError sonucunu veriyor. Ana HTTP yolları `main.py:667-676` yardımcısından bu denetime geçiyor. |
| Kalıcı kampanya sahipliği | `ai-dnd/api/persistence/campaign_store.py:611-622`, `1649-1707` | Principal istek bağlamından; list/get/exists/delete SQL'inde ownership_state ve issuer+subject filtresi var, değerler parametreyle aktarılıyor. `SessionManager.list_campaigns/get_campaign_detail` explicit principal vermese de store istek principal'ını çözüyor; bu nedenle salt bu çağrı biçimi IDOR değildir. |
| Local play sınırı | `ai-dnd/api/local_play.py:109-139`, `142-200`, `203-230` | Gerçek loopback soketi, peer, Host, Origin, Sec-Fetch-Site ve yazma marker'ı; forwarding başlıkları reddi; üretim/hosted ayar reddi; proxy_headers=False. Sadece env değeri local principal açmıyor. |
| CSRF | `ai-dnd/api/main.py:601-607`, `781-795`; `ai-dnd/api/auth.py:218-239`; `local_play.py:128-139` | OIDC değişiklik isteklerinde ve logout'ta özel request marker; cookie HttpOnly/SameSite=Lax. Clerk kimliği cookie'den değil bearer'dan alıyor. Local mod browser-origin/fetch-site ve marker denetimini birlikte kullanıyor. Çalışan tarayıcıyla doğrulanmadı. |
| Vite proxy | `artifacts/ai-dnd-experience/vite.config.ts:28-40`, `88-113`; `local-play-vite.ts:16-30` | Normal yerel bind loopback; hosted branch ayrı. Proxy cookie'yi kaldırıyor, bearer doğrulaması Python'da kalıyor. Local-play build/preview/hosted modu reddediliyor. |
| Node API wildcard CORS | `artifacts/api-server/src/app.ts:28-32`; `routes/index.ts:6`; `routes/health.ts:6-8` | cors() bulunuyor, fakat bu router yalnız healthz/status döndürüyor; oyun/kampanya API'sine bağlı bir yetki atlatması kanıtı değil. |
| Hesap geçişi istemci önbelleği | `artifacts/ai-dnd-experience/src/lib/account-session.ts:56-65`, `133-168` | Kimlik değişiminde epoch/cache ve sahip değişiminde yerel hesap verisi temizleniyor. Bu istemci mekanizması backend yetkilendirmesi yerine kullanılmıyor. |

## Bulgu olarak sayılmayan doğrulanmış tasarım kısıtı

Clerk logout anında mevcut bearer token'ı iptal etmiyor. `ai-dnd/api/main.py:781-795` yalnız eski OIDC cookie'sini temizliyor; `ai-dnd/api/clerk_auth.py:63-68` bu kısıtı açıkça bildiriyor. Doğrulayıcı token'ı imza ve exp üzerinden kabul ediyor (`130-199`, `233-246`), ayrıca anlık sid revocation kontrolü görülmedi. Daha önce ele geçirilmiş, henüz süresi dolmamış token varsa kalan süre boyunca kullanılabilmesi bu tasarımın sonucudur. Token ele geçirme yolu veya kullanıcıya verilen anında iptal garantisi doğrulanmadığından bağımsız istismar bulgusu/severity sayılmadı. Kaynak üst sınırı 24 saat, gerçek Clerk token ömrü bu incelemede bilinmiyor; yorumdaki sağlayıcı varsayılanı canlı olarak doğrulanmadı.

## Local ve uzak erişim tehdit modeli

Local-play, bilgisayardaki diğer süreçleri ve işletim sistemi kullanıcılarını güvenilir kabul ediyor. Raw TCP tüneli/forwarder kimlik kanıtı sağlamaz; bu sınır `local_play.py:6-18` içinde de belirtilmiş. Bu nedenle aynı bilgisayardaki bir programın loopback istekleriyle sabit yerel principal kullanması tek başına uzaktan kimlik atlatması değildir. Uzak/hosted erişimde Clerk veya kapalı OIDC yolu ayrı değerlendirilmelidir. Çalışan dinleyicinin modu, bind'i, proxy'si ve gerçek env ayarları okunmadı veya sınanmadı.

## Kapsam ve boşluklar

- Tam/yoğun okunanlar: `AGENTS.md`, `SECURITY_POSTURE.md`, `api/auth.py`, `api/local_play.py`, Clerk JWT ve bearer denetim blokları, Vite config/local-play plugin, Node app ve iki router, account-session.ts.
- Seçili blokları izlenenler: `api/main.py` middleware/açık yollar/logout/session record; `api/session_manager.py` principal/create/get/delete/list/detail/resume sahiplik akışı; `api/persistence/campaign_store.py` owner çözümü ve list/get/delete/exists; `api/clerk_jwks.py` key cache, issuer/DNS/IP/TLS doğrulaması. Bu büyük dosyaların her satırı veya bütün oyun handler'ları eksiksiz incelendi denmemeli.
- JWT sağlayıcısı/anahtarları/gerçek token'lar, canlı proxy zinciri, güvenlik başlıklarının tarayıcı davranışı, cookie/TLS dağıtımı, Clerk dashboard ayarları, gerçek bağımlılık sürümü davranışı ve paralellik/DoS etkisi dinamik olarak doğrulanmadı.
- `SECURITY_POSTURE.md` tarihli LLM-odaklı öz rapordur; genel web güvenliği güvencesi olarak alınmadı. Yorumlar veya eski test varlığı, geçen test kanıtı sayılmadı.
- Doğrulanmış açık bulunmadığı için bu alt incelemede CVSS/severity veya başarıyla yapılmış PoC sonucu yoktur. Kapsam kısmi, yöntem yalnız statiktir.
