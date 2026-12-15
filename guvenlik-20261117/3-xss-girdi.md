# 3 - XSS, arayuz, girdi dogrulama (salt okuma)

Surum 9f3fe9fa (yalniz `git show` / `git grep`). Calistirma, sunucu, ag, model cagrisi yok; testler kosulmadi. Anahtar/.env dosyasi okunmadi. "Dogrulandi" = kod okunarak; calistirilarak denenmedi.
Mod: yerel tek kisilik (`ai-dnd/api/local_play.py`, Clerk yok) ve hosted (Clerk Bearer / OIDC cerez) ayri not edildi.

## Ozet
6 bulgu, hepsi dusuk/orta. Kritik ya da yuksek yok. Model/oyuncu metni hicbir HTML sink'ine ulasmiyor.

## Bulgular

### G3-01 | Arka plan puani bonusunda negatif deger kabul ediliyor, son puanda alt sinir yok | Orta (yerelde dusuk)
- Dosya: `ai-dnd/api/dnd_2024_rules.py:1256-1290` (validate_background_bonuses), `ai-dnd/api/character_creation.py:376-384`
- Kaynak zinciri: POST /api/campaigns -> `CharacterCreateInput.background_ability_bonuses: dict[str,int]` (schemas.py, sinirsiz) -> validate_background_bonuses yalniz `val > 0` olanlari denetler, negatiflere bakilmaz -> `final = base + bonus` yalniz `> 20` denetlenir (cc.py:379) -> `calculate_derived_stats` ve kayit.
- Onkosul: gecerli oturum (yerelde sahibin kendisi). Ornek govde: `{"strength":2,"dexterity":1,"wisdom":-15}` (+2/+1 kosulunu saglar).
- Etki: son puan 3'un altina/negatife inebilir; turetilmis HP/AC/modifikator bozulabilir (HP<=0 baslangic olasi, DOGRULANMADI: derived hesabi okunmadi). Kendi karakterini bozmak; baskasina etki yok.
- Guven: kod yolu dogrulandi, etki siddeti supheli.
- Karsi kanit: standart dizi/point buy/manual temel puanlari kisitliyor; arayuz bu govdeyi uretmez. Son puanda `3<=final<=20` denetimi yok.

### G3-02 | Karakter olusturmada sozluk/liste alanlari sinirsiz boyut, ek anahtar | Dusuk
- Dosya: `ai-dnd/api/schemas.py` CharacterCreateInput (ability_scores, background_ability_bonuses, proficient_skills, expertise_skills, proficient_tools, equipment_choices, cantrips, spells, languages, species_bonus_skills; max_length/max_items yok); `character_creation.py:371,693-694`
- Zincir: `base_ability_scores = dict(ability_scores)` ve `background_ability_bonuses` ham olarak kayit durumuna yaziliyor; ABILITY_KEYS disi anahtarlar atilmiyor (yalniz `final_ability_scores` ABILITY_KEYS'e indiriliyor).
- Etki: kendi kaydina rastgele anahtar/buyuk deger (kayit sismesi). Govde boyut siniri yok (G3-04). Kayit yalniz sahibine gorunur.
- Guven: dogrulandi. Not: pydantic `dict[str,int]` kati degil; `"15"`, `15.0`, `true` donusturulur (bool de int sayilir), zarar yok.
- Karsi kanit: liste ogeleri sonra izin listesine karsi denetleniyor (cc.py:388-470, 541-552); bilinmeyen deger reddediliyor.

### G3-03 | Serbest metin alanlarinda kontrol karakteri / bidi filtresi yok | Dusuk
- Dosya: `schemas.py` CampaignCreateRequest.name (max 100, strip), CharacterCreateInput.name (max 40), appearance/personality/backstory/origin.
- Zincir: oyuncu metni -> kayit -> arayuzde React metin dugumu (guvenli) ve model istemine.
- Etki: NUL, satir sonu, U+202E gibi bidi karakterleri adlarda saklanir; gorunum karisikligi, log/istem enjeksiyonu (prompt injection bu incelemenin disinda). XSS yok.
- Guven: dogrulandi (filtre yok), etki dusuk.
- Karsi kanit: `lore_authority/models.py:210` kendi alani icin kontrol karakterini reddediyor; oyuncu girdisine uygulanmiyor.

### G3-04 | Uygulama katmaninda govde boyutu siniri yok | Dusuk
- Dosya: `ai-dnd/api/main.py:575-590` (FastAPI olusturma; middleware yalniz kimlik). `clerk_jwks.py:376` yalniz JWKS yaniti icin.
- Etki: G3-02'deki sinirsiz liste/sozlukle cok buyuk JSON ayristirilir (bellek/CPU). Yerelde loopback + sahip; hosted'da kimlikli kullanici DoS'u. Onde ters vekil/uvicorn siniri varsa DOGRULANMADI (dagitim dosyasi bu incelemede yok).
- Guven: kodda yok (dogrulandi), etki hosted'a bagli.

### G3-05 | Eski arayuz (ai-dnd-web) Vite sunucusu 0.0.0.0 ve allowedHosts:true | Dusuk
- Dosya: `artifacts/ai-dnd-web/vite.config.ts:67-81`
- Etki: gelistirme/preview sunucusu LAN'a acik, Host denetimi kapali (DNS rebinding). Yeni arayuz 127.0.0.1 + izinli host listesi kullaniyor (`ai-dnd-experience/vite.config.ts`; Replit'te 0.0.0.0, REPL_ID ile). Eski arayuzde `/api` proxy tanimi yok, yani bu sunucu API'yi acmiyor; yalniz statik/dev paketini aciyor.
- Guven: ayar dogrulandi, etki supheli/dusuk.

### G3-06 | Oyun metni localStorage'da acik metin | Cok dusuk (gizlilik)
- Dosya: `artifacts/ai-dnd-experience/src/pages/game-browser.tsx:92,482,727,745,972,1192`; temizleme `src/lib/account-session.ts:10-20`.
- Etki: kampanyasiz oturumlarin transkripti tarayicida durur; ayni tarayiciyi kullanan baskasi okur. Sifre/anahtar degil. Hesap degisince `clearAccountBrowserState` siliyor.
- Guven: dogrulandi. Karsi kanit: kayitli kampanyalar API'den geliyor (satir ~478-480), yerel onbellek yalniz metin.

## Temiz bulunan kontroller
1. HTML sink'leri: `dangerouslySetInnerHTML` yalniz `components/ui/chart.tsx:78` (iki arayuzde, shadcn kalibi); icerik sabit tema + `config` renkleri; oyuncu/model verisi girmiyor (Chart'in oyun kodunda kullanimi ayrica aranmadi, kapsam bosluguna bak). `innerHTML`, `outerHTML`, `insertAdjacentHTML`, `document.write`, `eval`, `new Function`, `srcDoc`, iframe/object/embed: yok. react-markdown, marked, DOMPurify, rehype-raw: yok. Anlatim, NPC/yer/kampanya/karakter adi React metin dugumu olarak render ediliyor.
2. href/src: `<a href>` yalniz `pages/not-found.tsx:22` (`homePath`, sabit). `window.open`, `target=_blank`, `location.assign/replace`: yok. javascript: URL yolu yok.
3. Token: Bearer yalniz bellekte, istek basina `setAuthTokenGetter` (`lib/api-client-react/src/custom-fetch.ts`), saklanmaz; 8192 sinir, bosluk reddi, sorgu dizesinde `access_token/token/jwt/id_token` siliniyor, yalniz ayni kok /api hedefine ekleniyor. localStorage/sessionStorage'da token/anahtar yok (anahtarlar: hesap sahibi kimligi, tema, ses, bekleyen eylem baglami, transkript). Cerez: kenar cubugu durumu (`ui/sidebar.tsx:85`) ve OIDC modunda HttpOnly+SameSite=Lax oturum cerezi (`auth.py:219-224`). Vite vekili `cookie` basligini kaldiriyor. `console.error` yalniz hata sinirlarinda; `diagnostics=1` yalniz `import.meta.env.DEV`.
4. Yazma isteklerinde ozel baslik isareti (`request_marker_present`) ve yerel modda Origin/Sec-Fetch-Site/Host denetimi (`local_play.py`); dogrulama hatasi govdesi gonderilen degeri yansitmiyor (`main.py` validation_error_handler).
5. SQL: degerler parametreli; iki f-string (`persistence/campaign_store.py:444,529`) yalniz kod sabiti sutun/tablo adlari. Kampanya kimligi `_is_uuid4` ile denetleniyor; dosya yolu kullanici girdisinden uretilmiyor.
6. Sunucu girdisi: `extra="forbid"` yaygin; TurnRequest.message 1-4000 + bosluk reddi; kampanya adi 1-100; karakter adi 1-40 (motor da 40 ve strip); eylem kimligi UUIDv4; sayilar `strict=True` ve sinirli; enum'lar Literal; ekonomi tutarlari `ge/le` + onay ozeti deseni; kimlik onerisi alanlari sinirli (1000/80/40, `identity_suggestion.py`). Origin/appearance/personality/backstory motorda 240/1000/1000/2000 ile ikinci kez denetleniyor; sinif/arka plan/hizalama/beceri/donanim izin listesine karsi.
7. openapi.yaml: pydantic'ten uretilmis; maxLength 40/100/4000 ve enum'lar sunucuyla ayni (satir 2327, 7045, 7283). Istemci sinirlari sunucudan siki ya da esit: appearance/personality istemci 500 (sunucu 1000), backstory istemci 1000 (sunucu 2000), mesaj 4000 ayni. Istemci dogrulayip sunucunun dogrulamadigi alan bulunamadi. Onemsiz fark: `target_id` 128 (turn) / 200 (species-actions).
8. CSP/baslik: `index.html`'de meta CSP yok; Vite'ta guvenlik basligi yok. CSP yalniz test fikstur sunucularinda (`ai-dnd/api/tests/c06_*_fixture_runtime.py`). XSS sink'i olmadigindan ek savunma eksigi sayildi, bulgu degil; hosted dagitimda onde baslik eklenip eklenmedigi DOGRULANMADI. Harici betik yok, fontlar yerel.
9. `pages/kitap-galerisi.tsx` yalniz `import.meta.env.DEV` ile yukleniyor (`app-shell.tsx`); sorgu degerleri enum'a eslestiriliyor.

## Bagimlilik (yalniz dosyadan; ag sorgusu yok, hepsi "dogrulanmadi")
- `pyproject.toml`: cryptography==50.0.2, pyjwt==2.15.1 (sabit); fastapi>=0.141.1, httpx>=0.28.1, ollama>=0.6.2, pyyaml>=6.0.3, uvicorn>=0.54.0 (alt sinir, ust sinir yok; `uv.lock` var). Dosyada bilinen tehlikeli surum isareti yok; bu surumlerin guvenlik durumunu bilmiyorum: DOGRULANMADI.
- `pnpm-workspace.yaml` katalogu: react 19.1.0 sabit, vite ^7.3.2, zod ^3.25.76, recharts ^2.15.2 (experience), wouter ^3.3.5, date-fns ^3.6.0, cmdk ^1.1.1, vaul ^1.1.2, @clerk/react ^6.17.8. `minimumReleaseAge: 1440` var (iyi); `@replit/*` bu kuraldan haric (cartographer/dev-banner yalniz DEV+REPL_ID'de, runtime-error-modal dev sunucu icin).
- pnpm-lock ile karsilastirma yapilmadi.

## Kapsam bosluklari
- Render dosyalari tek tek okunmadi; sink taramasi desenle yapildi. Chart bileseninin oyun kodunda kullanilip kullanilmadigi ve ucuncu taraf kutuphane ici (recharts, cmdk, vaul) taranmadi.
- `calculate_derived_stats` ve negatif puanlarin HP/AC'ye etkisi (G3-01) okunmadi, calistirilmadi.
- Model istemine giren oyuncu metni ve model ciktisinin dogrulamasi (prompt injection, `ollama_adapter`, `narrative_*`) disarida.
- Kimlik (`auth.py`, `clerk_auth.py`, `local_play.py`) yalniz XSS/girdi acisindan; tam kimlik degerlendirmesi baska alanin.
- Uretim dagitimi (ters vekil, govde siniri, HTTPS, yanit basliklari) depoda gorunmuyor; G3-04 ve CSP maddesi buna bagli.
- Level-up, spells, species-actions govdeleri yalniz sema dosyasindan tarandi (extra=forbid, sinirli); motor tarafi okunmadi.
