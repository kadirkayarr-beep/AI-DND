# Elle statik inceleme: frontend ve Node yüzeyi

Hedef commit: `9f3fe9fac532149683e4dd181f7ba5422f7a8523`.
Bu çalışma Codex Security Deep Scan sonucu değildir. Kaynaklar yalnız güvenli okuyucu üzerinden `git show <tam-commit>:<yol>` ile okundu. Uygulama, test, tarayıcı, API/model çağrısı ve servis başlatma/durdurma yapılmadı.

## Doğrulanmış güvenlik açığı

İncelenen frontend veri akışlarında doğrulanmış, raporlanabilir XSS veya token sızıntısı bulunmadı. Bu ifade tüm kod tabanının güvenli olduğunu ya da dinamik doğrulama yapıldığını göstermez.

## Koşullu gözlem / doğrulanmamış istismar

### F-ADAY-01: Eski oturum arayüzünün Vite sunucusu tüm arayüzlere ve Host değerlerine açık yapılandırılmış

- Kanıt: `artifacts/ai-dnd-web/vite.config.ts:67-79` içindeki geliştirme ve preview sunucuları `host: '0.0.0.0'` ve `allowedHosts: true` kullanıyor. `artifacts/ai-dnd-web/package.json:7` ve `:9` aynı paket için Vite dev/preview komutlarını tüm arayüzlere bağlayacak şekilde tanımlıyor.
- Olası etki: bu eski yüzey başlatılır ve ağdan erişilebilir olursa geliştirme kaynakları/arayüzü amaçlanmayan istemcilere sunulabilir; Host kısıtının kapalı olması DNS-rebinding savunmasını da kaldırır. Hassas dosya veya canlı kampanya verisi sızıntısı gösterilmedi.
- Önkoşul: eski `@workspace/ai-dnd-web` paketinin gerçekten çalıştırılması ve ağ/tarayıcı koşullarının erişime izin vermesi gerekir.
- Doğrulama yöntemi: sabit commit'teki paket komutları ile Vite yapılandırmasının karşılaştırılması; yalnız kaynak düzeyinde doğrulama.
- Karşı kanıt: `AGENTS.md:27-29`, aktif kampanya yüzeyini `artifacts/ai-dnd-experience` olarak tanımlıyor. Aktif yüzeyde `vite.config.ts:28-40,88-95` loopback/Host allowlist, `local-play-vite.ts:16-30` hosted/production/build engeli var. Eski paketin canlı olduğu görülmedi; port kontrolü yapılmadı.
- Sınıflandırma: canlı istismarı doğrulanmamış, dağıtım koşuluna bağlı şüphe/gözlem. Mevcut oynayış servisi için doğrulanmış açık olarak sunulmamalı. Koşullar sağlanırsa olası önem orta; mevcut canlı risk ölçülmedi.

## İncelenen kontroller ve karşı kanıt

1. **Oyuncu/model metninin tarayıcıya çıkışı:** `src/lib/transcript-history.ts:19-30` geçmişin oyuncu/anlatı metnini taşır. `src/components/campaign-transcript.tsx:41,46` oyuncu metnini React metin düğümüne, anlatıyı `InkText` bileşenine verir. `src/components/ink-text.tsx:30-35` metni React children olarak oluşturur; HTML yorumlamaz. Bu yol için XSS doğrulanmadı.
2. **Tehlikeli HTML kalıbı:** aktif, eski ve mockup arayüzlerindeki `src/components/ui/chart.tsx:78` CSS üretmek için `dangerouslySetInnerHTML` kullanır. Aktif ve eski uygulamaların `src` dosyalarında `ChartContainer`/`ChartStyle` araması yalnız bu tanım dosyalarında sonuç verdi. Kullanıcı/model verisinden erişilebilir bir çağrı bulunmadığı için bu sink tek başına bulgu sayılmadı.
3. **Bearer taşıma:** `lib/api-client-react/src/custom-fetch.ts:104-124,127-143,498-557` hedefi normalize eder, credential query parametrelerini çıkarır, verilen Authorization'ı temizler, yabancı API hedeflerini reddeder; protected istekte yeni token alır ve redirect'i `error` yapar. Dış istekte cookie/credentials atılır. Token sızıntısına giden somut akış bulunmadı.
4. **Hesap sınırı:** `artifacts/ai-dnd-experience/src/lib/account-session.ts:42-65,133-150` hesap geçişinde kapsamlı tarayıcı kayıtlarını/cache'i temizler; `clerk-api-session.tsx:42-63,72-84` token getter ve auth epoch'larını kullanıcı/oturum geçişleriyle ilişkilendirir. Kimlik çözülene kadar içerik saklanır (`:90`).
5. **Dönüş URL'si:** `src/lib/clerk-return-url.ts:1-12` uygulama kökünü kullanır, query/hash temizler ve beklenmeyen pathname'i reddeder. `src/main.tsx:11,23-27` ve `src/components/clerk-access.tsx:13,96,111` sabit uygulama dönüşünü kullanır. Kontrolsüz URL'den açık yönlendirme kanıtlanmadı.
6. **Aktif Vite proxy:** `artifacts/ai-dnd-experience/vite.config.ts:97-111` hedefi sunucu ortamından alır; istemcinin Replit cookie'sini Python upstream'e taşımadan çıkarır. Request-controlled hedefe SSRF kanıtı yok.
7. **Node Express yüzeyi:** `artifacts/api-server/src/app.ts:28` geniş CORS kullanır; `src/routes/index.ts:6` yalnız health router'ını bağlar ve `src/routes/health.ts:6-8` yalnız status döndürür. Hassas veriye erişim kanıtı bulunmadığı için wildcard CORS ayrı açık sayılmadı.

## Kapsam ve boşluklar

- `artifacts/**` altındaki takipli TS/TSX/JS/JSX/HTML kaynaklarında XSS/HTML/Markdown/eval/URL-navigation kalıpları arandı. Aktif/eski arayüz ve Node `src` dosyalarında chart kullanım, href/src, fetch, tarayıcı depolaması ve cookie kalıpları ayrıca arandı. Bu aramalar bütün satırların anlamsal incelemesi değildir.
- Ayrıntılı okuma: `AGENTS.md`, `CLAUDE.md`, `SECURITY_POSTURE.md`, iki uygulamanın `vite.config.ts` dosyaları, `local-play-vite.ts`, aktif arayüzün `main.tsx`, `clerk-access.tsx`, `clerk-api-session.tsx`, `account-session.ts`, `clerk-return-url.ts`, `local-play-session.ts`, `campaign-transcript.tsx`, `ink-text.tsx`, `transcript-history.ts`, `error-boundary.tsx`; `chart.tsx:1-130`, eski `game-browser.tsx:1-260`; `custom-fetch.ts:1-360,390-579`; Node `app.ts` ve iki route dosyası; root ve eski arayüz `package.json`.
- Üçüncü taraf bağımlılık kodu, Vite/Clerk/React çalışma zamanı davranışı ve CVE araştırması incelenmedi. Tarayıcı XSS deneyi, DNS-rebinding deneyi, canlı Host/CORS testi ve gerçek oturum değişimi yapılmadı.
- Hassas dosyalar hariç tutuldu. Olası gizli literal değerler okuyucu tarafından redakte edildi. Bu çalışma gizli değer taraması iddiası taşımaz.
- Frontend sonucu, backend kimlik doğrulama/yetkilendirme ve tüm oyun motoru girdilerinin doğrulandığı anlamına gelmez; bu alanlar parent/diğer inceleme görevlerinin kapsamındadır.
