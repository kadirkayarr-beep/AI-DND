# Dilim 3c — Oyuncuya görünen oyun adı "Unwritten" Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

## KARARLAR (Kadir, 2026-11-10)

- **Ad tam olarak `Unwritten`.** "Unwritten One" değil, alt başlık yok. Kökteki eski `UNWRITTEN_ONE` devir belgeleri önceki çalışma adının tarihsel kaydıdır; dokunulmaz.
- **Yalnız OYUNCUYA GÖRÜNEN ad değişir.** Geliştiriciye görünen metin ve iç kimlikler bu planda değişmez (aşağıdaki Non-goals).

## Non-goals (açık; hiçbir görev bunlara dokunmaz)

Bunları değiştirmek oyuncunun oturumunu kapatır, bekleyen turları kaybettirir, karma ile sabitlenmiş korumayı ve araçları kırar:

- `ai-dnd/` klasörü; `@workspace/ai-dnd-*` paket adları; `artifacts/ai-dnd-*` klasör adları.
- 74 `AI_DND_*` ortam değişkeni; WSL ortam adları; anahtar dosya adları (`C:\Users\Kadir\.aidnd-*-key`).
- Tarayıcı depolama anahtarları: `ai-dnd-account-owner`, `ai-dnd-pending-turns:` (ve `ai-dnd-pending-turns:action:`), `ai-dnd-turn-context:`, `ai-dnd-transcript-`, `ai-dnd-ui-sound-muted`, `ai-dnd-ui-sound-volume`.
- İmzalı Linux koruma kimliği `ai-dnd-b06-linux-guard-v1` (`tools/acceptance/guarded_runner.py`, `tools/acceptance/linux_guard/sitecustomize.py`).
- `%LOCALAPPDATA%\AI-DND` klasörü (`api/model_chain.py` harcama dosyası, `front_proposal.py`).
- Kayıt biçim kimliği `"format": "ai-dnd-save"` (`game.py`; değişirse eski kayıtlar yüklenmez).
- HTTP başlıkları `X-AI-DND-Request` (`api/auth.py` `REQUEST_MARKER`), `X-AI-DND-Instance`, `X-AI-DND-Smoke-Request`; sağlık yanıtı `engine: "AI-DND"` (`api/schemas.py` `Literal["AI-DND"]`, `openapi.yaml` enum; istemci/test sözleşmesi).
- `data-testid="brand-ai-dnd"` gibi test kimlikleri; CSS sınıf adları.
- GitHub deposu, dal ve worktree klasörleri; `ai-dnd/docs/**`, kanıt klasörleri, kökteki tarihsel `.md`/`.txt` belgeler (UNWRITTEN_ONE dahil).
- Geliştiriciye görünen metin: FastAPI `title="AI-DND API"`/`description`, `openapi.yaml` `info.title: Api` ve açıklamaları, `local_play.py` argparse açıklaması, modül docstring'leri, README başlıkları, `.replit-artifact/artifact.toml` `title`/`description`/servis adları (Replit çalışma alanında görünür, oyuncuya değil — envanter bunu doğrular; aksi çıkarsa Ruling ile Görev 2'ye alınır).

---

**Goal:** Oyuncunun gördüğü her yerde (tarayıcı sekmesi, paylaşım önizleme metası, üst başlık, karakter yaratma markası, kayıt yükleme hatası) oyunun adı `Unwritten` olur; hiçbir iç kimlik değişmez ve bu bir testle kilitlenir.

**Architecture:** Yalnız metin değişikliği. Ad tek bir sabitte toplanmaz (YAGNI: dört dosyada düz metin; ortak sabit yeni bir modül sınırı açar). Doğruluk iki testle kilitlenir: (1) yeni ad testi (kırmızı önce), (2) kapsam koruma testi (korunan kimlikler yerinde) + `git diff` taraması.

**Tech Stack:** React/Vite (`artifacts/ai-dnd-experience`, `artifacts/ai-dnd-web`), `node --test` kaynak sözleşme testleri, Python 3 `unittest`, `AI-DND-TOOLS/slot.sh`.

**Spec:** Bu belgenin KARARLAR ve Non-goals bölümleri (Kadir'in 2026-11-10 kararları). Tasarım belgesi yok; iş yalnız metin yeniden adlandırmasıdır.

## Kodda bulunanlar (2026-11-10, `AI-DND-dilim3` c65ddb37)

Önce `graphify query` koşuldu; grafik dize sabitlerini görmediği için (AST) yalnız aşağıdaki dosyalar `grep` ile bulundu. Satır numarası yok; yürütücü dizeyle arar.

| # | Yer | Bugünkü metin | Sınıf (ön) |
|---|---|---|---|
| B1 | `artifacts/ai-dnd-experience/index.html` `<title>`, `description`, `og:title`, `twitter:title` | `AI-DND Campaign Browser` | oyuncu |
| B2 | `artifacts/ai-dnd-experience/src/pages/game-browser.tsx` üst başlık `.brand-name` | `AI DUNGEON MASTER` | oyuncu |
| B3 | `artifacts/ai-dnd-experience/src/components/character-creation-screen.tsx` `.cc-brand` `aria-label` ve `<strong>` | `AI Dungeon Master` / `AI DUNGEON MASTER` | oyuncu |
| B4 | `game-browser.tsx` giriş/önizleme wordmark, `<h1>`, amblem `alt` | `UNWRITTEN` | oyuncu — **zaten yeni ad** (büyük harf yazımı) |
| B5 | `artifacts/ai-dnd-web/index.html` başlık + metalar | `AI-DND Browser` (+ "built on Replit…" yer tutucu açıklama) | oyuncu (servis ediliyorsa) |
| B6 | `artifacts/ai-dnd-web/src/pages/game-browser.tsx` iki başlık `div` | `AI-DND` | oyuncu (servis ediliyorsa) |
| B7 | `ai-dnd/game.py` `_validate_save_payload` hata metni | `Bu dosya AI-DND kayıt dosyası değil.` | oyuncu (terminal kayıt yükleme) |
| B8 | `campaign-library.tsx` | `Dungeon Master’a şu anda ulaşılamıyor.` | **oyun adı değil** (anlatıcı rolü) |
| B9 | `artifacts/mockup-sandbox/.../Current.tsx` | `AI-DND` | geliştirici (tasarım taslağı) |
| B10 | `main.py` FastAPI başlığı, `openapi.yaml` `info.title: Api`, sağlık `engine` | `AI-DND API`, `Api`, `AI-DND` | geliştirici / iç kimlik |
| B11 | Clerk giriş ekranı | depoda özel metin yok; uygulama adı Clerk panosunda | depo dışı |
| B12 | 404 sayfası `not-found.tsx` | oyun adı yok | — |
| B13 | Anlatıcı/NPC istemleri | `AI-DND`/oyun adı geçmiyor | — (Görev 1 yeniden doğrular) |

## Global Constraints

- **Başlama koşulu:** DILIM3B planı aynı worktree'de önce çalışır ve biter (tek yazıcı). Görev 1, DILIM3B'nin ledger'ında son görevin kapandığını ve `git status --short`'ta izlenen dosyalarda yarım iş olmadığını denetler; tutmazsa DURUR.
- **Çalışma kopyası ve dal:** `C:\Users\Kadir\Desktop\AI-DND-dilim3`, dal `task/dilim3-world-behaviours-20261109` (DILIM3B'nin bıraktığı uç). Başka worktree'ye yazılmaz. Push/merge yok; `main` ve `dev/ai-dnd` asla. Commit mesajında atıf satırı yok.
- **Ad:** tam olarak `Unwritten` (U büyük, gerisi küçük; `Unwritten One`, `Unwritten:` + alt başlık YASAK). Görsel büyük harf (Cinzel yazı tipi ya da var olan `UNWRITTEN` wordmark) yazım biçimidir, ayrı ad değildir.
- **Ledger:** `C:\Users\Kadir\Desktop\AI-DND-dilim3\.superpowers\sdd\DILIM3C_ISIM_PLAN_20261110\progress.md` (görev başına süre ve düzeltme turu sayısı; Ruling satırları).
- **Implementer istemi:** `docs/agents/implementer-preamble.md` konur; a–g maddeleri cevaplanır. graphify kuralı: önce `graphify query`, ham dosya yalnız bulunan satırlar için.
- **Test komutları:**
  - Python: `RUN <ETİKET> <SN> <modüller>` = `cd /c/Users/Kadir/Desktop/AI-DND-dilim3 && bash /c/Users/Kadir/Desktop/AI-DND-TOOLS/slot.sh 2 AI-DND-dilim3 test <ETİKET> <SN> <noktalı modüller>`.
  - Node (standard + c06): `bash /c/Users/Kadir/Desktop/AI-DND-TOOLS/slot.sh 3 AI-DND-dilim3 node`.
  - tsc: `pnpm --filter @workspace/ai-dnd-experience run typecheck` ve `pnpm --filter @workspace/ai-dnd-web run typecheck` (WSL yuvasında ya da yerelde; hangisi kullanıldıysa ledger'a yazılır).
  - Codegen yalnız `lib/api-spec/openapi.yaml` değişirse: `bash /c/Users/Kadir/Desktop/AI-DND-TOOLS/cg-dilim3.sh`, ardından `tests/api-contract-freshness.test.mjs` yeşil. Bu planda openapi değişmesi beklenmez (B10 geliştirici sınıfı).
- **Sabit komşu seti (atlanamaz):** her görevin Python koşusuna `api.tests.test_journey_runner api.tests.test_journey_report api.tests.test_journey_schema api.tests.test_journeys` eklenir.
- `slot.sh` `git add -A` ile stage eder: her commit'ten önce `git status --short`; görevin dosyası olmayanları (`ai-dnd/docs/evidence/suite-runs/…`, `graphify-out/`) `git restore --staged` ile çıkar.
- **Bekleme döngüleri** üst süreli; test bitince kapatılır.
- **İnceleme:** para/Geri Al'a dokunulmaz; kayıt yolunda yalnız hata METNİ değişir, biçim kimliği değişmez. Ruling: tek bağımsız ucuz kapsamlı inceleme (standard model) Görev 3 sonunda 2+3'ün birleşik diff'ine; dilim sonu bütün dal incelemesi ayrıca kapsar.

## Review Focus

1. **Korunan kimlik yanlışlıkla değişir** (toplu bul-değiştir `ai-dnd-` → `unwritten-`): oyuncu çıkış yapmış gibi olur, bekleyen tur kaybolur. → Görev 3 koruma testi + diff taraması.
2. **Sekme başlığı ile ekran adı ayrışır** (`index.html` değişir, üst başlık eski kalır ya da tersi). → Görev 2 ad testi her ikisini de sınar.
3. **`og:`/`twitter:` paylaşım metası eski ad kalır** (bağlantı paylaşınca eski ad görünür). → Görev 2 ad testi tüm meta etiketlerini sınar.
4. **Ekran okuyucu eski adı okur** (`aria-label`, `alt`). → Görev 2 ad testi `aria-label`'ı sınar.
5. **"Unwritten One" ya da alt başlıklı varyant sızar.** → Görev 2 ad testi `Unwritten One` yokluğunu sınar.

---

### Task 1: Envanter (salt okunur)
**Model:** cheap

**Files:**
- Create: `.superpowers/sdd/DILIM3C_ISIM_PLAN_20261110/isim-envanteri.md`
- Create: `.superpowers/sdd/DILIM3C_ISIM_PLAN_20261110/progress.md`

**Interfaces:**
- Produces: envanter tablosu `| # | dosya | dize | sınıf (oyuncu / geliştirici / iç-kimlik / ad-değil) | Görev 2'de değişir mi |`. Görev 2 yalnız "oyuncu" satırlarını değiştirir; Görev 3 "iç-kimlik" satırlarını koruma testine koyar.

- [ ] **Step 1: Başlama koşulu.** DILIM3B ledger'ı kapalı mı, `git status --short` izlenen dosyalarda temiz mi; `git log --oneline -1` ucunu ledger'a yaz. Tutmazsa DUR.
- [ ] **Step 2: graphify.** `graphify query "game name title brand header login landing"`; sonucu ve "grafik dize görmez" notunu ledger'a yaz.
- [ ] **Step 3: Tarama.** Şu desenler, `node_modules`, `graphify-out`, `ai-dnd/docs`, kök `.md` hariç: `AI-DND`, `AI DND`, `AI-D&D`, `AI Dungeon Master`, `AI DUNGEON MASTER`, `Campaign Browser`, `UNWRITTEN`, `Unwritten`, `ai-dnd-`, `AI_DND_`. Kapsam: `artifacts/ai-dnd-experience/{index.html,src,public}`, `artifacts/ai-dnd-web/{index.html,src,public}`, `artifacts/*/.replit-artifact/artifact.toml`, `ai-dnd/*.py`, `ai-dnd/api/**/*.py` (testler hariç), anlatıcı/NPC istem metinleri (`ai-dnd/api/prompts` varsa, `game.py` istem kurucuları, `content/`), `lib/api-spec/openapi.yaml`, README'ler. `AI_DND_` sayısını ledger'a yaz (beklenen 74; farklıysa not et, durma).
- [ ] **Step 4: Sınıflandır.** B1–B13'ü doğrula, yenileri ekle. `ai-dnd-web`'in bugün servis edilip edilmediğini `artifact.toml` `[[services]]`/`previewPath` ve `replit.md`'den belirle; servis edilmiyorsa B5/B6 yine değişir (ucuz, tutarlı) — Ruling yaz. Clerk (B11) için "Clerk panosunda uygulama adı → Kadir'in işi" satırı yaz (depo dışı yan etki; plan yapmaz).
- [ ] **Step 5: Kaydet.** Envanter + ledger; commit (yalnız bu iki dosya): `git commit -m "Dilim 3c: player-visible name inventory"`.

---

### Task 2: Oyuncuya görünen adı `Unwritten` yap
**Model:** standard

**Files:**
- Create: `artifacts/ai-dnd-experience/tests/game-name.test.mjs`
- Modify: `artifacts/ai-dnd-experience/package.json` (`test:standard` listesine `tests/game-name.test.mjs`)
- Modify: `artifacts/ai-dnd-experience/index.html` (B1)
- Modify: `artifacts/ai-dnd-experience/src/pages/game-browser.tsx` (B2; B4'e dokunulmaz)
- Modify: `artifacts/ai-dnd-experience/src/components/character-creation-screen.tsx` (B3)
- Modify: `artifacts/ai-dnd-web/index.html` (B5), `artifacts/ai-dnd-web/src/pages/game-browser.tsx` (B6)
- Modify: `ai-dnd/game.py` `_validate_save_payload` hata metni (B7)
- Create: `ai-dnd/api/tests/test_game_name.py`
- Görev 1 envanterinde "oyuncu" sınıfında çıkan diğer satırlar (envanter dosya listesini genişletir; ledger'a yazılır)

**Interfaces:**
- Consumes: Görev 1 envanteri ("oyuncu" satırları).
- Produces: `tests/game-name.test.mjs` (Görev 3 aynı dosyaya koruma bloğu ekler).

- [ ] **Step 1: Kırmızı node testi** `tests/game-name.test.mjs` (dosyaları `fs.readFileSync` ile okur; repo'daki kaynak sözleşme testleri gibi):

```js
test('browser tab and share metadata name the game Unwritten', () => {
  for (const file of ['index.html', '../ai-dnd-web/index.html']) {
    const html = read(file);
    assert.match(html, /<title>Unwritten<\/title>/);
    assert.match(html, /property="og:title" content="Unwritten"/);
    assert.match(html, /name="twitter:title" content="Unwritten"/);
    assert.doesNotMatch(html, /AI-DND|Campaign Browser|Unwritten One/);
  }
});
test('header and character-creation brand say Unwritten', () => {
  const browser = read('src/pages/game-browser.tsx');
  const creation = read('src/components/character-creation-screen.tsx');
  const web = read('../ai-dnd-web/src/pages/game-browser.tsx');
  assert.match(browser, /className="brand-name">Unwritten</);
  assert.match(creation, /aria-label="Unwritten"/);
  assert.match(creation, /<strong>Unwritten<\/strong>/);
  for (const src of [browser, creation, web]) assert.doesNotMatch(src, /AI DUNGEON MASTER|AI Dungeon Master|>AI-DND<|Unwritten One/);
});
```

`description`/`og:description`/`twitter:description` metinleri: B1 için mevcut Türkçe cümle korunur, yalnız ad değişir (`Unwritten — sözlerinle yaşayan, …`); B5'teki "built on Replit. Update this description…" yer tutucusu B1'in cümlesiyle değiştirilir (Ruling: yer tutucu oyuncuya görünen hatadır). Test `description` içinde `Unwritten` geçtiğini ve `Replit` geçmediğini de sınar.

- [ ] **Step 2: Kırmızı Python testi** `ai-dnd/api/tests/test_game_name.py`:

```python
class SaveFileNameTests(unittest.TestCase):
    def test_foreign_save_file_error_names_unwritten(self):
        with self.assertRaises(ValueError) as caught:
            game._validate_save_payload({"format": "other-game", "version": 1})
        self.assertEqual(str(caught.exception), "Bu dosya bir Unwritten kayıt dosyası değil.")
```

- [ ] **Step 3: Kırmızıyı doğrula.** `node --experimental-strip-types --test tests/game-name.test.mjs` (artifacts/ai-dnd-experience içinde) → FAIL (`AI-DND Campaign Browser`). `RUN D3C-T2R 600 api.tests.test_game_name` → FAIL (`AI-DND kayıt`).
- [ ] **Step 4: Metinleri değiştir.** B1, B2, B3, B5, B6, B7 ve envanterdeki diğer "oyuncu" satırları. Yalnız ad dizesi değişir; `data-testid`, sınıf adları, depolama anahtarları, `"ai-dnd-save"` aynı kalır. B4 (`UNWRITTEN`) ve B8 dokunulmaz. Python metni tam: `Bu dosya bir Unwritten kayıt dosyası değil.`
- [ ] **Step 5: Eski adı sabitleyen testleri bul ve güncelle.** `artifacts/*/tests`, `ai-dnd/**/test_*.py` içinde B1–B7 eski dizelerini ara (bugün bilinen: yok; `play-screen-ui-regression.test.mjs` `"UNWRITTEN"` B4'tür, değişmez). Bulunan her test eşit sıkılıkla yeniden yazılır ve ledger'ın onay listesine girer; sınır değişirse (ör. tam eşitlik → içerir) "gevşetme olabilir" işaretlenir.
- [ ] **Step 6: Yeşil.** Ad testi + `RUN D3C-T2 900 api.tests.test_game_name api.tests.test_journey_runner api.tests.test_journey_report api.tests.test_journey_schema api.tests.test_journeys` → PASS. İki `typecheck` → 0 hata. `slot.sh 3 AI-DND-dilim3 node` → standard + c06 PASS. `openapi.yaml` değişmediğini `git diff --stat lib/` ile doğrula (değiştiyse cg-dilim3.sh + `api-contract-freshness` + üretilen istemci farkı incelenir).
- [ ] **Step 7: Commit.** `git status --short` temizliği; yalnız bu görevin dosyaları: `git commit -m "Dilim 3c: player-visible game name is Unwritten (tab, share meta, header, creation brand, save-file error)"`.

---

### Task 3: Kapsam koruması (iç kimlikler değişmedi)
**Model:** cheap (inceleme adımı: standard)

**Files:**
- Modify: `artifacts/ai-dnd-experience/tests/game-name.test.mjs` (koruma bloğu)
- Modify: `ai-dnd/api/tests/test_game_name.py` (koruma sınıfı)

**Interfaces:**
- Consumes: Görev 1 envanterinin "iç-kimlik" satırları; Görev 2'nin iki test dosyası.

- [ ] **Step 1: Node koruma testi** `protected internal ids keep their ai-dnd names` — kaynakta tam dizelerin varlığını sınar:
  - `src/lib/account-session.ts`: `"ai-dnd-account-owner"`, `"ai-dnd-transcript-"`, `"ai-dnd-pending-turns:"`, `"ai-dnd-turn-context:"`
  - `src/lib/gate-sound.ts`: `'ai-dnd-ui-sound-muted'`, `'ai-dnd-ui-sound-volume'`
  - `src/lib/pending-action.ts`: `"ai-dnd-pending-turns:action:"`, `"ai-dnd-turn-context:species:"`
  - `src/pages/game-browser.tsx`: `'ai-dnd-transcript-'`, `data-testid="brand-ai-dnd"`
  - `package.json` (`experience` ve `web`): `"name": "@workspace/ai-dnd-experience"`, `"name": "@workspace/ai-dnd-web"`
- [ ] **Step 2: Python koruma testi** `ProtectedIdsTests` (repo kökünü `Path(__file__).resolve().parents[3]` ile bulur; slot kopyasında `artifacts/` ve `tools/` bulunmuyorsa ilgili alt test `skipTest` DEĞİL `fail` olur — ledger'a yuvanın neyi kopyaladığı yazılır; yoksa node bloğuna taşınır, Ruling):
  - `game` kayıt biçimi: `game.save_payload`-üreten fonksiyonun çıktısında `format == "ai-dnd-save"` (ya da kaynakta `"format": "ai-dnd-save"`).
  - `api.auth.REQUEST_MARKER == "X-AI-DND-Request"`; `api.schemas` sağlık modelinin `engine` varsayılanı `"AI-DND"`.
  - `tools/acceptance/guarded_runner.py` ve `tools/acceptance/linux_guard/sitecustomize.py`: `GUARD_ID = "ai-dnd-b06-linux-guard-v1"`.
  - `api/model_chain.py` ve `front_proposal.py`: `/ "AI-DND"` yolu.
  - `AI_DND_` ortam değişkeni adlarının kümesi Görev 1'de sayılan kümeye eşit (sayı ve ad listesi testte sabit değil; `ai-dnd/**/*.py` + `tools/**` taranır, sayı Görev 1'in ledger değeriyle karşılaştırılır — sayı testte sabit yazılır).
- [ ] **Step 3: Kırmızı-yeşil kanıtı.** Korunan bir dizeyi geçici olarak değiştir (ör. `MUTE_KEY` → `unwritten-ui-sound-muted`), node koruma testi FAIL göster, geri al, PASS. Ledger'a yaz; geçici değişiklik commit'lenmez.
- [ ] **Step 4: Diff taraması.** `git diff <Görev 1 ucu>..HEAD -U0 | grep '^-' | grep -E 'AI_DND_|ai-dnd-|@workspace/ai-dnd|X-AI-DND|ai-dnd-save|ai-dnd-b06'` → boş olmalı. `git diff --name-only <Görev 1 ucu>..HEAD` yalnız Görev 1–3 dosyalarını listeler; `ai-dnd/docs/`, kök tarihsel belgeler ve `UNWRITTEN_ONE*` yok.
- [ ] **Step 5: Koşu.** Node ad+koruma testi; `RUN D3C-T3 900 api.tests.test_game_name api.tests.test_journey_runner api.tests.test_journey_report api.tests.test_journey_schema api.tests.test_journeys` → PASS.
- [ ] **Step 6: Commit.** `git commit -m "Dilim 3c: lock internal ai-dnd ids against the rename"`.
- [ ] **Step 7: İnceleme (standard model, bağımsız).** Görev 1 ucu..HEAD diff'i; soru listesi: Non-goals'tan biri değişti mi; ad tam `Unwritten` mı; oyuncu sınıfında atlanan yer kaldı mı (envantere karşı). Bulgu varsa düzeltme turu Görev 2/3 implementer'ına; tur sayısı ledger'a.

---

### Task 4: Tarayıcı kontrolü ve devir
**Model:** cheap

**Files:**
- Modify: `HANDOFF.md` (b01-isolated kökündeki; tek satır)
- Modify: ledger `progress.md`

- [ ] **Step 1: Tarayıcı.** Yerel dev sunucusu varsa (`.claude/launch.json` ya da `slot.sh 3 AI-DND-dilim3 web`/`local_play`) yerleşik tarayıcıda (`anthropic-skills:built-in-browser`) aç: sekme başlığı `Unwritten`, giriş ekranı wordmark, oyun içi üst başlık `Unwritten`, karakter yaratma markası. `read_page`/`get_page_text` ile metni doğrula; `document.title === "Unwritten"`. Sunucu yoksa ya da açılmıyorsa ledger'a "tarayıcı kontrolü yapılamadı: <neden>; kaynak testleri kapsıyor" notu; DURMA.
- [ ] **Step 2: Devir.** `HANDOFF.md`'ye tek satır: tarih, uç sha, "oyuncuya görünen ad Unwritten; iç kimlikler bilerek ai-dnd; Clerk panosundaki uygulama adı Kadir'de". Hafıza: `C:\Users\Kadir\.claude\projects\C--Users-Kadir-Desktop-AI---DND\memory\` altına `game-name-unwritten.md` (ad kararı + Non-goals özeti) ve `MEMORY.md`'ye tek satır.
- [ ] **Step 3: graphify.** `graphify update .` (AST, maliyetsiz); `graphify-out/` commit'lenmez.
- [ ] **Step 4: Park/karar listesi** ledger'a: README/FastAPI başlığı/`artifact.toml` (geliştirici sınıfı) ne zaman değişir; Clerk adı; mockup-sandbox. Commit (yalnız `HANDOFF.md` worktree dışında değilse; b01-isolated'daki `HANDOFF.md` izlenmiyor → commit yok, ledger notu).

---

## Self-review (yazar)

- **Kapsam:** Envanter = Görev 1; ad değişimi + kırmızı test + eski test güncellemesi + tsc/node/python/koşullu codegen = Görev 2; koruma testi + komşu seti + diff taraması = Görev 3; tarayıcı + HANDOFF + hafıza + graphify = Görev 4. Non-goals listesi istenen tümünü içerir.
- **Tutarlılık:** test dosya adları (`tests/game-name.test.mjs`, `api/tests/test_game_name.py`) Görev 2 ve 3'te aynı; Python metni tek yerde tam.
- **Review Focus:** beş satırın her biri Görev 2 ya da 3'te bir assert'e bağlı.
- **Orantı:** iş metin değişikliği; plan kod gövdesi taşımaz, yalnız test assert'leri ve tam dizeler.

## Rulings (plan yazarı)

- Ruling: ad tam `Unwritten`; var olan `UNWRITTEN` wordmark'ları (B4) büyük harf yazımıdır, değiştirilmez — gereksiz görsel/test dalgası — yanlışsa maliyeti: üç dizeyi küçültmek + bir test satırı.
- Ruling: `AI DUNGEON MASTER` marka metni oyun adı yerine kullanıldığı için `Unwritten` olur; "Dungeon Master’a ulaşılamıyor" (B8) anlatıcı rolüdür, kalır — yanlışsa maliyeti: tek metin.
- Ruling: başlık altı slogan ("Tek oyunculu macera · Forgotten Realms") ad değil, kalır — "alt başlık yok" kuralı adın kendisi içindir — yanlışsa maliyeti: tek satır silme.
- Ruling: FastAPI başlığı, `openapi.yaml` `info.title`, sağlık `engine`, README, `artifact.toml` geliştirici/iç-kimlik sınıfı; değişmez → openapi/codegen beklenmez — yanlışsa maliyeti: ayrı küçük görev + codegen.
- Ruling: kayıt yükleme hata metni oyuncu sınıfı, değişir; biçim kimliği `ai-dnd-save` korunur — yanlışsa maliyeti: tek metin.
- Ruling: `ai-dnd-web` servis edilmese de B5/B6 değişir; yer tutucu "built on Replit" açıklaması da düzeltilir — yanlışsa maliyeti: geri alınabilir metin.
- Ruling: tek bağımsız standard inceleme Görev 3 sonunda (para/Geri Al yok, kayıtta yalnız metin) — yanlışsa maliyeti: dilim sonu dal incelemesi yakalar.
- Ruling: Clerk panosundaki uygulama adı depo dışı yan etkidir; plan yapmaz, Kadir'e devredilir.
