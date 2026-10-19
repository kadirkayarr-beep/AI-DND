# LR00 düzeltme turu — "eylemi bir kez anla, gerçek hedefe bağla, sahibine ver"

Tarih: 19 Ekim 2026. Dal `task/lr00-fix`, worktree `C:\Users\Kadir\Desktop\AI-DND-lr00-fix`.
Taban 033edc5. Teslim edilen kod **51c0d1b** (canlı koşuların yapıldığı commit).
Merge/push yok; UI/ses entegrasyonu yok. **P6 insan kabulü açık; bu rapor kabul değildir.**

Üç katman ayrı raporlanır: (1) teknik testler, (2) canlı model ile doğal dil oynayışı,
(3) insan kabulü (yapılmadı; sahibe ait).

## 1. Ne değişti (mimari)

| Dosya | Görev |
|---|---|
| `grounded_action.py` (yeni) | Bir turu bir kez okur: cümleler → adımlar (fiil, olumsuzluk, koşul, deneme, amaç, bağımlılık). Hedefi kayıtlı dünyadan bağlar: kişiler, kapılar (ve kilit/mandal/tokmak/kol), yerler, ayrıntılar, NPC'nin yalnızca söylediği yerler. Adımı gerçek sahibine verir; her adım için makbuz: `completed / blocked(reason) / failed / declined / condition_unmet / condition_unknown / not_attempted`. Anlatı yalnız makbuzlardan kurulur. |
| `npc_statements.py` (yeni) | NPC'nin **gerçekten söylediği** sözlerin defteri: adını verdiği/kefil olduğu yerler (atfedilmiş referans, `rumor`), verdiği sözler (eşlik/göster/ver/buluş). Dünya gerçeği değildir; görev/ödül/borç doğurmaz. Eski kayıtlar konuşma günlüğünden bir kez doldurulur; okuma dünyaya yazmaz. |
| `game.py` | Ön kapı (eski sahiplerden önce) + ikinci geçiş (eski sahipler almadıysa, tek sınırlı model çağrısıyla yalnız listelenen ID'ler). Sahne planlayıcısı bu modülün alacağı turda yan etki üretmez (kuru çalıştırma). `_current_door()` oyuncunun **önünde durduğu** kapıyı tercih eder. Kapalı mekân kapısında geri çevrilen oyuncu o kapının önünde kalır. `execute_intent` sahipsiz `interact/door` için artık `resolved` değil `unresolved`. Yalın yer adı "Bulunduğun yer" demez. NPC söz iddiası yalnız NPC'nin kendi kaydıyla desteklenir. |
| `living_world.py` | `otur` kelime sınırı ("goturur musun" oturmak değil). |

İlkeler (sahibin 18 Ekim talimatından):
- Kayıtlı listede olmamak tek başına ret değildir: işaret edilen bina ("şu dükkân", "sondaki depo"), fıçı/sandık/tabela/kuyu gibi ayrıntılar, arka kapı/avlu/bodrum gibi girişler **Python'un bir kez verdiği ve kaydettiği** kararla var olur ya da olmaz. Avantaj sağlayabilecek girişler tohumlu varlık + arama zarı ister; başarısız arama aynı yerde yeniden zarla tersine çevrilmez. Sandık açmak eşya yaratmaz.
- NPC'nin söylediği yer takip edilebilir: peşine düşülünce yer bir kez yaratılır, kaydedilir; NPC'nin iddiası ("açık") kapının gerçek durumunun yerine geçmez, gerekirse yan yana söylenir.
- Gerçek söz unutulmaz ("Hemen gidelim" → eşlik sözü), uydurma söz desteklenmez ("kılıç vereceğini söylemiştin").
- Bileşik eylem sırayla işlenir; ilk adım engellenirse bağlı adımlar `not_attempted` olur ve anlatılmaz. Zincirde "gidip/varınca" önüne varmaktır, içeri ışınlanma değildir.
- Aynı `action_id` yeniden gönderilirse API kayıtlı sonucu döndürür (çift zar/işlem yok); aynı gözlemi tekrar yapmak yeniden zar atmaz, olgudan aynı sonucu kurar.
- Mevcut olgun sahiplerin sözleşmeleri korunur (giriş/çıkış kapı kontrolü, han keşfi `local_search`, adıyla anılan mekân kapısı `exploration`, bina incelemesindeki sahne-ayrıntı önerileri, çevreyi araştırma zarı). Bu modül tek adımlı turda yalnız eski sahiplerin yanlış yaptığı işleri alır; bileşik turların hepsini alır.

## 2. Testler

### 2.1 Cursor'ın bağımsız regresyon haritası
- Test dosyası `api/tests/test_lr00_human_regression_map.py` SHA-256 `ED3550C9…88BB` doğrulandı; yama (`1BFC9EF7…32E2`) yalnız bu dosyayı ekliyor, `git apply` ile alındı, üretim kodu yok.
- **Benim 033edc5 kopyamda bağımsız koşu:** 9 test, **27 başarısız alt test** (A 4, B 2, C 8, D 12, E 1) — Cursor'ın sonucuyla aynı.
- **Yarım uygulamada (WIP 2e5c6f2, yeni üretim değişikliği yapmadan):** 9/9 geçti. Her alt testin gerçek cevabı `evidence/MAP_trace_on_wip.jsonl` içinde; boş geçiş yok (kilit girişimi araçsız → somut engel, araçlı → tek Sleight of Hand zarı; Kızılhan/Gümüşhan referansla bulunuyor; gerçek söz onaylanıyor, uydurma reddediliyor).
- **Son kodda (51c0d1b):** 9/9 geçiyor. Süreçte D testi bir gerileme yakaladı (yer bir kez bulunduktan sonra adıyla aranınca eski arama sahibine düşüp Garrick'i döndürmesi); düzeltildi.
- Cursor'ın belirttiği sınırlar korunuyor: **B**'de özgün turun ham model paketi yok (fikstürde `query/location` paketi varsayımı); **D**'de 22 numaralı kişi belirsizliği fikstürde yeniden üretilemedi; **E**'de sözün NPC belleğine neden yazılmadığı satır düzeyinde izlenmedi. Benim değişikliğim E'yi bellek yerine ayrı bir söz defteriyle çözüyor; eski belleğin yazılmama nedenini kanıtlanmış saymıyorum.

### 2.2 Sahibin P6 kayıtları (kendi regresyonlarım)
`api/tests/test_lr00_grounded_human.py` + `fixtures/lr00_p6_human_world.json` (sahibin kaydedilmiş dünyası). 033edc5'te **14 başarısız + 1 hata** (`evidence/RED_033edc5_grounded_human.log`); 4 koruma testi zaten geçiyordu. 51c0d1b'de 23/23 geçiyor (5'i ilk kör canlı koşudan çıkan genel hatalar; o set artık "görülmüş").

### 2.3 Değişen eski test sözleşmeleri (gevşetme değil, sahip kararı)
- `test_lr00_p1_intent.test_compound_knock_does_the_first_step_and_keeps_the_rest`: eskiden "ilk adımı yap, kalanını plan olarak beklet" istiyordu. Sahip 18 Ekim'de bileşik eylemlerin sırayla işlenmesini istedi. Test artık her adımın sırayla raporlanmasını, hiçbirinin sessizce düşmemesini ve Marek'e sorunun bu turda sorulmuş sayılmamasını istiyor.
- Kendi testim `test_knocking_without_forcing_only_knocks`: tek vuruş eski vuruş sahibinde kaldığı için makbuz biçimi yerine davranış (vurdu, zorlama zarı yok, kapı değişmedi) kontrol ediliyor.

### 2.4 LR00 grubu ve tam suite
- LR00 grubu (10 modül, 87 test): **OK**.
- Tam suite, `base033` (033edc5, git archive kopyası) ile **fix6** (51c0d1b, dizin kopyası): kapılar **5 = 5** aynı kimlikler; API base 104 / fix 84 başarısız; **yeni kırılan yok**. "FIXED" görünen 20 kimlik (lore 1501, kaynak PDF hash, P1 selam) benim düzeltmem değil: git archive kopyasında bulunmayan izlenmeyen dosyalardan kaynaklı ortam farkı; önceki turların normal API tabanı da 84.
- Ara koşularda yakalanıp düzeltilen gerçek gerilemeler: `resolution_action_scope` boş `action_id` hatası (~100 test), tur başına 2 model çağrısı bütçesini aşma (503), han keşfi/kapı/bina incelemesi sözleşmelerine el koyma, geçmiş zaman ("kırmayı denedim") ve "X demiyorum" cümlelerini eylem sanma, "hedefim araştırmak", "İş arıyorum".
- Frontend/OpenAPI değişmedi. 19 Ekim sabahı frontend de koşuldu (5aea6a0, Windows): kökten `pnpm run typecheck` **0 hata** (tüm paketler), `artifacts/ai-dnd-experience` `pnpm run test` **142 test: 141 geçti, 1 eski skip, 0 hata**, `pnpm run build` (`PORT`/`BASE_PATH` tanımlı) **başarılı**. Not: uygulama klasöründen tek başına `typecheck` lib `dist` derlenmeden TS6305 verir; kökten çalıştırılmalı.

## 3. Canlı oynayış (qwen3:8b, yerel Ollama, NPC konuşması açık)

Koşucu: `api/tests/live_lr00_grounded_play.py` (opt-in, kapı değil). Kampanyalara hiçbir şey enjekte edilmez (Marek/Sera yok). Her tur için ekranda görülen metin, duvar saatiyle süre, her gerçek model çağrısı ve süresi, makbuz ve kayıtlı dünyadaki değişiklik kaydedilir. Kör senaryoları bu çözümü görmeyen ayrı ajanlar yazdı; dosyaları koşudan önce açmadım.

| Koşu | Kod | Set | Tur | HTTP hata | Süre medyan / en uzun | 0 / 1 / 2 çağrılı tur medyanı |
|---|---|---|---|---|---|---|
| live-1 | 0a41ad3 | 1. kör set (ilk açılış) + sahibin 11 satırı | 67 | 0 | 1,2 / 13,9 sn | 0,09 / 2,3 / 6,8 sn |
| live-2 | 51c0d1b | 2. kör set (ilk açılış) + sahibin 11 satırı | 53 | 0 | 2,3 / 10,7 sn | 0,10 / 2,6 / 7,4 sn |
| live-3 | 51c0d1b | 1. set yeniden (**görülmüş**) | 56 | 0 | 0,8 / 15,6 sn | 0,09 / 3,1 / 8,4 sn |

Hazır "duvar" cevabı içeren turlar (netleştirme, söylenti duvarı, "değişiklik olmuyor", yanlış konum, plan bekletme):

| Koşu | Duvarlı tur | Duvarı veren | Sahibin satırlarında duvar |
|---|---|---|---|
| live-1 | 23 / 67 | eski hat 21, grounded 2 | 0 / 11 |
| live-2 | 17 / 53 | eski hat 15, grounded 2 | 0 / 11 |
| live-3 | 16 / 56 | eski hat 15, grounded 1 | — |

Bu sayı **modelin durum değişikliği olmadan uydurduğu anlatıyı saymıyor**: eski anlatıcı yolunda "çatıya çıktın", "kuyunun dibinde bir şey var", "Duygusal durum: şüpheci" gibi kayda geçmeyen ve bazen kayıtlı konumla çelişen metinler canlıda sık görülüyor.

**Dürüst değerlendirme:**
- Sahibin P6 satırları canlıda düzeldi: Garrick'e yaklaşma kapının önüne getiriyor; yalın ad gerçek konumu söylüyor; kilit incelemesi tek zar, tekrarında yeniden zar yok; kilit girişimi araç eksikliğini somut engel olarak söylüyor; Kızılhan muhafızın sözüyle bulunup kaydediliyor; "başka han" yeni bir han; gezinme kayıtlı bir yer buluyor; uydurma kılıç vaadi reddediliyor.
- **Kör oynayış hâlâ hedefin altında.** Görmediği cümlelerle oynayan bir oyuncu kabaca her 3 turda bir duvara çarpıyor; duvarların çoğu bu turda dokunmadığım eski yollardan geliyor. Bu sürüm "oyuncu doğru komutu tahmin etmeden ilerler" hedefini **karşılamıyor**.

## 4. Açık sorunlar (kaynağa göre)

Eski hat (bu turda kapsam dışı; sıradaki iş):
1. **Kişiye tanımla hitap/yaklaşma**: "şu kadına yaklaşıyorum", "kapının yanındaki muhafıza", konuşma yokken soru → "Hangisini kastediyorsun / birden fazla kişi". Sahnede olmayan ama tarif edilen kişi (kuyu başındaki kadın) yaratılmıyor.
2. **Eski anlatıcı durumsuz başarı/olay uyduruyor** (tırmanma, bakma, kuyu). Anlatı makbuza bağlı değil.
3. **Model niyeti `query/location` gelince "Bulunduğun yer"** ("oraya", "baca deliğinden görünüyo mu").
4. NPC'ye "beni oraya götür" isteklerinde kalıp ret ("Bu konuda bir şey bilmiyorum, yabancı"); kabul edilen eşlik sözü kaydediliyor, birlikte yürüme yalnız söz kaydı varken çalışıyor.
5. Söylenti/lore duvarı ("Bu konuda duyduğun hiçbir söz sağlam görünmüyor") hâlâ bazı keşif/soru cümlelerinde.

Bu turdaki katman (bilinen, 51c0d1b'de düzeltilmedi):
6. "neyse" koşul sanılıyor ("Neyse, vazgeçtim... dönüyorum" → koşul belirsiz).
7. "kapının yanındaki sandığa bakarım": kapı kelimesi ayrıntının (sandık) önüne geçebiliyor.
8. "yan taraftaki küçük kapı", "bodrum kapağını kaldırıyorum", "kapıdaki yazıyı okuyorum": yan/küçük kapı, bodrum kapağı açma, yazı/kitabe ayrıntıları yok; "köprü" yer adı değil.
9. "binanın yan tarafından dolaşıp ... var mı diye bakıyorum" (`bak` ile, `ara` değil) arama yerine gezinmeye gidiyor.
10. "X'e doğru yürüyorum" tek adımda eski yaklaşma yoluna gidip yere bağlanamıyor (A tipi hata başka fiille sürüyor).
11. Anlatı Python şablonu: doğru ama tekdüze. Makbuza bağlı doğrulamalı model zenginleştirmesi yapılmadı; tur bütçesi buna bir çağrı bırakıyor.

## 5. Sahip kararı bekleyenler
- Adıyla anılan mekân kapısında araçsız kilit girişimi eski sözleşmede **400** (tur kaydedilmez); adsız "kilidi açmaya çalışıyorum" bu modülde **200 + engel**. İkisi tutarlı olmalı; hangisi?
- Tüccar arama ve geri alma sonrası zar politikası (önceki devirden).

## 6. Kanıt
- `evidence/live-1|2|3/` : `report.json` + `TRANSCRIPT_TR.md`; `evidence/RED_033edc5_grounded_human.log`; `evidence/MAP_on_base033_my_run.log`; `evidence/MAP_on_wip_2e5c6f2.log`; `evidence/MAP_trace_on_wip.jsonl`.
- Ham model çağrıları (büyük): `C:\Users\Kadir\Desktop\lr00-fix-work\live-*\raw-calls.json` (repoda değil).
- Kör senaryo dosyaları: `C:\Users\Kadir\Desktop\lr00-fix-work\unseen_scenarios.json`, `unseen_scenarios_2.json` (ikisi de artık görülmüş).
